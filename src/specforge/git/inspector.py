"""Read-only, timeout-bound Git inspection with NUL-safe status parsing."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit, urlunsplit


class GitInspectionError(RuntimeError):
    """The requested repository information could not be verified."""


@dataclass(frozen=True)
class GitChange:
    path: str
    staged: bool
    unstaged: bool
    untracked: bool = False
    conflicted: bool = False
    original_path: str | None = None


@dataclass(frozen=True)
class GitSnapshot:
    root: Path
    repository_identity: str
    branch: str | None
    commit: str
    detached: bool
    changes: tuple[GitChange, ...]
    remote_tracking_refs: dict[str, str]

    @property
    def working_tree(self) -> str:
        return "dirty" if self.changes else "clean"


def sanitize_remote(value: str) -> str:
    """Return a remote identity without username, password, query or fragment."""
    raw = value.strip()
    scp = re.fullmatch(r"(?:[^@/]+@)?([^:/]+):(.+)", raw)
    if scp and "://" not in raw:
        return f"ssh://{scp.group(1).lower()}/{scp.group(2).lstrip('/')}"
    try:
        parsed = urlsplit(raw)
        if parsed.scheme in {"https", "http", "ssh", "git"} and parsed.hostname:
            host = parsed.hostname.lower()
            if parsed.port:
                host += f":{parsed.port}"
            return urlunsplit((parsed.scheme.lower(), host, parsed.path, "", ""))
    except ValueError:
        pass
    return ""


class GitInspector:
    def __init__(self, start: str | os.PathLike[str] | None = None, timeout: float = 10.0):
        self.start = Path(start or Path.cwd()).resolve()
        self.timeout = timeout
        self._root: Path | None = None
        self._known_commits: set[str] = set()
        self._commit_exists_cache: dict[str, bool] = {}

    def _run(self, *args: str, cwd: Path | None = None, allow_failure: bool = False) -> bytes:
        env = os.environ.copy()
        env["GIT_OPTIONAL_LOCKS"] = "0"
        env["GIT_TERMINAL_PROMPT"] = "0"
        try:
            result = subprocess.run(
                ["git", "-C", str(cwd or self.start), *args],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
                timeout=self.timeout,
                env=env,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise GitInspectionError(f"git command unavailable or timed out: {args[0]}") from exc
        if result.returncode and not allow_failure:
            # Do not echo Git's stderr: a configured URL may contain credentials.
            raise GitInspectionError(f"git {args[0]} failed (exit {result.returncode})")
        return result.stdout

    @property
    def root(self) -> Path:
        if self._root is None:
            raw = self._run("rev-parse", "--show-toplevel").decode("utf-8", "strict").strip()
            self._root = Path(raw).resolve(strict=True)
        return self._root

    def inspect(self) -> GitSnapshot:
        commit = self._run("rev-parse", "--verify", "HEAD^{commit}").decode("ascii", "strict").strip()
        self._known_commits.add(commit)
        self._commit_exists_cache[commit] = True
        branch_raw = self._run("branch", "--show-current").decode("utf-8", "strict").strip()
        changes = self._parse_status(self._run("status", "--porcelain=v2", "-z", "--untracked-files=all"))
        remote_refs = self._read_remote_refs()
        identity = self._repository_identity()
        return GitSnapshot(
            root=self.root,
            repository_identity=identity,
            branch=branch_raw or None,
            commit=commit,
            detached=not bool(branch_raw),
            changes=tuple(changes),
            remote_tracking_refs=remote_refs,
        )

    @staticmethod
    def _parse_status(data: bytes) -> list[GitChange]:
        fields = data.split(b"\0")
        result: list[GitChange] = []
        index = 0
        while index < len(fields):
            record = fields[index]
            index += 1
            if not record:
                continue
            kind = record[:1]
            if kind == b"?":
                if not record.startswith(b"? "):
                    raise GitInspectionError("unrecognized untracked status record")
                result.append(GitChange(os.fsdecode(record[2:]), False, False, untracked=True))
                continue
            if kind == b"u":
                parts = record.split(b" ", 10)
                if len(parts) < 11:
                    raise GitInspectionError("malformed unmerged status record")
                result.append(GitChange(os.fsdecode(parts[10]), True, True, conflicted=True))
                continue
            if kind in {b"1", b"2"}:
                parts = record.split(b" ", 9 if kind == b"2" else 8)
                expected = 10 if kind == b"2" else 9
                if len(parts) < expected:
                    raise GitInspectionError("malformed tracked status record")
                xy = parts[1].decode("ascii", "replace")
                path_field = parts[9] if kind == b"2" else parts[8]
                original = None
                if kind == b"2":
                    # Porcelain v2 rename/copy records are followed by the old path NUL field.
                    if index >= len(fields):
                        raise GitInspectionError("rename status is missing its source path")
                    original = os.fsdecode(fields[index])
                    index += 1
                result.append(GitChange(os.fsdecode(path_field), xy[0] != ".", xy[1] != ".", original_path=original))
                continue
            raise GitInspectionError("unrecognized git status record")
        return result

    def _read_remote_refs(self) -> dict[str, str]:
        data = self._run("for-each-ref", "--format=%(refname)%00%(objectname)", "refs/remotes/")
        refs: dict[str, str] = {}
        for line in data.splitlines():
            if not line:
                continue
            parts = line.split(b"\0", 1)
            if len(parts) == 2:
                refs[parts[0].decode("utf-8", "replace")] = parts[1].decode("ascii", "replace")
        return refs

    def _repository_identity(self) -> str:
        remote = self._run("remote", "get-url", "origin", allow_failure=True)
        if remote:
            identity = sanitize_remote(remote.decode("utf-8", "replace").splitlines()[0])
            if identity:
                return identity
        roots = self._run("rev-list", "--max-parents=0", "HEAD").decode("ascii", "replace").splitlines()
        if roots:
            digest = hashlib.sha256("\n".join(sorted(roots)).encode("ascii")).hexdigest()
            return f"git-local:{digest}"
        raise GitInspectionError("repository identity cannot be established before the first commit")

    def _probe(self, *args: str) -> bool:
        env = os.environ.copy()
        env["GIT_OPTIONAL_LOCKS"] = "0"
        env["GIT_TERMINAL_PROMPT"] = "0"
        try:
            result = subprocess.run(["git", "-C", str(self.root), *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False, timeout=self.timeout, env=env)
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0

    def commit_exists(self, revision: str) -> bool:
        if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", revision):
            return False
        if revision not in self._commit_exists_cache:
            self._commit_exists_cache[revision] = self._probe("cat-file", "-e", f"{revision}^{{commit}}")
        return self._commit_exists_cache[revision]

    def is_ancestor(self, ancestor: str, descendant: str) -> bool | None:
        if not self.commit_exists(ancestor) or (descendant not in self._known_commits and not self.commit_exists(descendant)):
            return None
        env = os.environ.copy()
        env["GIT_OPTIONAL_LOCKS"] = "0"
        try:
            result = subprocess.run(["git", "-C", str(self.root), "merge-base", "--is-ancestor", ancestor, descendant], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False, timeout=self.timeout, env=env)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return result.returncode == 0 if result.returncode in {0, 1} else None

    def read_blob_at_commit(self, revision: str, relative: str) -> bytes:
        """Read exact blob bytes at a full commit ID without a shell or worktree writes."""
        if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", revision):
            raise GitInspectionError("source commit is not a full Git object ID")
        if not relative or relative.startswith("/") or "\\" in relative or "\x00" in relative or any(part in {"", ".", ".."} for part in relative.split("/")):
            raise GitInspectionError("artifact path is not a safe repository-relative path")
        return self._run("cat-file", "blob", f"{revision}:{relative}")

    def commit_containing_artifact(self, relative: str) -> str | None:
        """Return the latest local commit containing the exact clean working file."""
        pure = Path(relative)
        if pure.is_absolute() or ".." in pure.parts or "\\" in relative or not relative:
            return None
        target = (self.root / pure).resolve(strict=False)
        try:
            target.relative_to(self.root)
        except ValueError:
            return None
        artifact = self.root / pure
        is_junction = getattr(artifact, "is_junction", None)
        if artifact.is_symlink() or (is_junction and is_junction()) or not target.is_file():
            return None
        status = self._run("status", "--porcelain=v2", "-z", "--", relative)
        if status:
            return None
        stored = self._run("show", f"HEAD:{relative}", allow_failure=True)
        if not stored or stored != target.read_bytes():
            return None
        log = self._run("log", "-1", "--format=%H", "--", relative, allow_failure=True).decode("ascii", "replace").strip()
        return log or None
