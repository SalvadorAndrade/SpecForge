"""Shared schema, serialization and filesystem safety primitives."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.resources
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import tempfile
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from specforge.uri import is_uri


class ContextError(RuntimeError):
    """A context contract or persistence operation could not be completed."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def valid_date_time(value: Any) -> bool:
    """Assert RFC3339 date-time shape with the standard library, without extras."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})", value):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def format_checker() -> FormatChecker:
    checker = FormatChecker()
    checker.checks("date-time")(valid_date_time)
    checker.checks("uri")(is_uri)
    return checker


def schema_formats(schema: Any) -> set[str]:
    """Collect formats recursively so unsupported format annotations fail closed."""
    formats: set[str] = set()
    if isinstance(schema, dict):
        value = schema.get("format")
        if isinstance(value, str):
            formats.add(value)
        for child in schema.values():
            formats.update(schema_formats(child))
    elif isinstance(schema, list):
        for child in schema:
            formats.update(schema_formats(child))
    return formats


def load_schema(name: str) -> dict[str, Any]:
    resource = importlib.resources.files("specforge").joinpath("schemas", name)
    try:
        return json.loads(resource.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContextError(f"could not load packaged schema {name}") from exc


def validate_instance(schema_name: str, value: Any) -> list[str]:
    schema = load_schema(schema_name)
    try:
        Draft202012Validator.check_schema(schema)
        checker = format_checker()
        unsupported = schema_formats(schema) - set(checker.checkers)
        if unsupported:
            raise ContextError("schema uses unsupported format(s): " + ", ".join(sorted(unsupported)))
        validator = Draft202012Validator(schema, format_checker=checker)
    except Exception as exc:
        raise ContextError(f"invalid packaged schema {schema_name}: {exc}") from exc
    errors = sorted(validator.iter_errors(value), key=lambda item: list(map(str, item.absolute_path)))
    return [f"/{'/'.join(map(str, error.absolute_path))}: {error.message}" for error in errors]


def require_valid(schema_name: str, value: Any) -> None:
    errors = validate_instance(schema_name, value)
    if errors:
        raise ContextError(f"{schema_name} validation failed: " + "; ".join(errors[:8]))


def safe_repo_path(root: Path, relative: str, *, must_exist: bool = False, allow_final_missing: bool = True) -> Path:
    """Resolve a repository-relative POSIX path, rejecting traversal and symlinks."""
    if not isinstance(relative, str) or not relative or "\x00" in relative or "\\" in relative:
        raise ContextError("repository path must be a non-empty POSIX relative path")
    pure = PurePosixPath(relative)
    windows = PureWindowsPath(relative)
    if pure.is_absolute() or windows.is_absolute() or windows.drive or relative.startswith("//") or not pure.parts or any(part in {"", ".", ".."} for part in relative.split("/")) or any(part in {"", ".", ".."} for part in pure.parts):
        raise ContextError("absolute paths, dot segments and traversal are rejected")
    root = root.resolve(strict=True)
    candidate = root
    for index, part in enumerate(pure.parts):
        candidate = candidate / part
        try:
            info = candidate.lstat()
        except FileNotFoundError:
            if must_exist or (index < len(pure.parts) - 1 and not allow_final_missing):
                raise ContextError(f"referenced repository path is missing: {relative}")
            continue
        if is_link(candidate):
            raise ContextError(f"symlink in controlled repository path is rejected: {relative}")
    resolved = candidate.resolve(strict=False)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ContextError("repository path escapes the authorized root") from exc
    if must_exist and not candidate.is_file():
        raise ContextError(f"referenced repository path is not a regular file: {relative}")
    return candidate


def ensure_directory(root: Path, relative: str) -> Path:
    """Create controlled directories one component at a time without following links."""
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
        raise ContextError("unsafe controlled directory path")
    current = root.resolve(strict=True)
    for part in pure.parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            try:
                current.mkdir(mode=0o700)
            except FileExistsError:
                pass
            info = current.lstat()
        if is_link(current) or not current.is_dir():
            raise ContextError(f"controlled directory is not a real directory: {relative}")
    try:
        current.resolve(strict=True).relative_to(root.resolve(strict=True))
    except ValueError as exc:
        raise ContextError("controlled directory escapes repository root") from exc
    return current


def write_atomic(path: Path, data: bytes, *, mode: int = 0o600) -> None:
    """Replace one file atomically within its directory where supported."""
    if is_link(path):
        raise ContextError(f"refusing to replace symlink: {path.name}")
    fd, temp_name = tempfile.mkstemp(prefix=".specforge-tmp-", dir=path.parent)
    temp = Path(temp_name)
    try:
        os.fchmod(fd, mode)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if is_link(path):
            raise ContextError(f"refusing to replace symlink: {path.name}")
        os.replace(temp, path)
        try:
            directory_fd = os.open(path.parent, os.O_RDONLY)
        except OSError:
            return
        try:
            os.fsync(directory_fd)
        except OSError:
            pass
        finally:
            os.close(directory_fd)
    except BaseException:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def write_immutable(path: Path, data: bytes) -> None:
    """Install immutable content with an exclusive same-directory hard link."""
    if path.exists() or is_link(path):
        raise ContextError(f"immutable artifact already exists: {path.name}")
    fd, temp_name = tempfile.mkstemp(prefix=".specforge-history-", dir=path.parent)
    temp = Path(temp_name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temp, path, follow_symlinks=False)
        try:
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError:
            pass
    except FileExistsError as exc:
        raise ContextError(f"immutable artifact already exists: {path.name}") from exc
    except OSError as exc:
        raise ContextError(f"filesystem cannot safely install immutable artifact: {exc.__class__.__name__}") from exc
    finally:
        temp.unlink(missing_ok=True)


class StoreLock:
    """Exclusive cooperative lock; stale locks are diagnosed, never auto-removed."""
    def __init__(self, path: Path):
        self.path = path
        self.owned = False
        self.inode: tuple[int, int] | None = None

    def __enter__(self) -> "StoreLock":
        if is_link(self.path):
            raise ContextError("storage lock path is a symlink")
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise ContextError("context storage is locked; inspect the lock before retrying") from exc
        self.owned = True
        stat = os.fstat(fd)
        self.inode = (stat.st_dev, stat.st_ino)
        try:
            with os.fdopen(fd, "w", encoding="ascii") as handle:
                handle.write(f"pid={os.getpid()}\n")
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            try:
                self.path.unlink(missing_ok=True)
            except OSError:
                pass
            self.owned = False
            raise
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        if self.owned:
            try:
                stat = self.path.lstat()
                if self.inode == (stat.st_dev, stat.st_ino) and not is_link(self.path):
                    self.path.unlink()
            except FileNotFoundError:
                pass
            self.owned = False


def storage_paths(root: Path, *, create: bool = False) -> dict[str, Path]:
    if create:
        base = ensure_directory(root, ".specforge/context")
        checkpoints = ensure_directory(root, ".specforge/context/checkpoints")
        handoffs = ensure_directory(root, ".specforge/context/handoffs")
        operations = ensure_directory(root, ".specforge/context/operations")
    else:
        base = safe_repo_path(root, ".specforge/context", allow_final_missing=True)
        checkpoints = safe_repo_path(root, ".specforge/context/checkpoints", allow_final_missing=True)
        handoffs = safe_repo_path(root, ".specforge/context/handoffs", allow_final_missing=True)
        operations = safe_repo_path(root, ".specforge/context/operations", allow_final_missing=True)
    return {
        "base": base,
        "checkpoints": checkpoints,
        "handoffs": handoffs,
        "operations": operations,
        "current": base / "current.json",
        "lock": base / ".lock",
        "markdown": safe_repo_path(root, "docs/operations/checkpoint.md", allow_final_missing=False),
    }


def is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction and is_junction())
