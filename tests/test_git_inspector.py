from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from specforge.git.inspector import GitInspector, sanitize_remote
from tests.helpers import git, init_repo


class GitInspectorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")

    def tearDown(self):
        self.temp.cleanup()

    def test_root_branch_commit_and_clean_state(self):
        snapshot = GitInspector(self.root).inspect()
        self.assertEqual(self.root.resolve(), snapshot.root)
        self.assertEqual("main", snapshot.branch)
        self.assertEqual(git(self.root, "rev-parse", "HEAD"), snapshot.commit)
        self.assertFalse(snapshot.detached)
        self.assertEqual("clean", snapshot.working_tree)
        self.assertTrue(snapshot.repository_identity.startswith("git-local:"))

    def test_nul_delimited_status_tracks_staged_unstaged_and_odd_paths(self):
        git(self.root, "remote", "add", "origin", "https://example.invalid/org/repo.git")
        (self.root / "README.md").write_text("staged\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        (self.root / "README.md").write_text("staged and unstaged\n", encoding="utf-8")
        odd = "untracked space\nñ.txt"
        (self.root / odd).write_text("synthetic\n", encoding="utf-8")
        snapshot = GitInspector(self.root).inspect()
        by_path = {item.path: item for item in snapshot.changes}
        self.assertTrue(by_path["README.md"].staged)
        self.assertTrue(by_path["README.md"].unstaged)
        self.assertTrue(by_path[odd].untracked)

    def test_detached_head_is_reported(self):
        commit = git(self.root, "rev-parse", "HEAD")
        git(self.root, "switch", "--detach", commit)
        snapshot = GitInspector(self.root).inspect()
        self.assertTrue(snapshot.detached)
        self.assertIsNone(snapshot.branch)

    def test_rename_status_retains_both_paths(self):
        (self.root / "old-name.txt").write_text("rename me\n", encoding="utf-8")
        git(self.root, "add", "old-name.txt")
        git(self.root, "commit", "-m", "test: add rename source")
        git(self.root, "mv", "old-name.txt", "new-name.txt")
        snapshot = GitInspector(self.root).inspect()
        renamed = next(item for item in snapshot.changes if item.path == "new-name.txt")
        self.assertEqual("old-name.txt", renamed.original_path)

    def test_remote_identity_redacts_user_password_query_and_fragment(self):
        git(self.root, "remote", "add", "origin", "https://alice:fake-pass@example.invalid/SpecForge.git?token=not-real#frag")
        identity = GitInspector(self.root).inspect().repository_identity
        self.assertEqual("https://example.invalid/SpecForge.git", identity)
        self.assertNotIn("alice", identity)
        self.assertNotIn("fake-pass", identity)
        self.assertNotIn("not-real", identity)
        self.assertNotIn("frag", identity)

    def test_scp_remote_identity_omits_username(self):
        self.assertEqual("ssh://github.com/owner/repo.git", sanitize_remote("git@github.com:owner/repo.git"))

    def test_commit_verification_and_ancestry(self):
        first = git(self.root, "rev-parse", "HEAD")
        (self.root / "README.md").write_text("second\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "-m", "test: second commit")
        inspector = GitInspector(self.root)
        second = inspector.inspect().commit
        self.assertTrue(inspector.commit_exists(first))
        self.assertFalse(inspector.commit_exists("f" * 40))
        self.assertTrue(inspector.is_ancestor(first, second))
        self.assertFalse(inspector.is_ancestor(second, first))
        self.assertEqual(second, inspector.commit_containing_artifact("README.md"))

    def test_invalid_artifact_path_has_no_containing_commit(self):
        inspector = GitInspector(self.root)
        self.assertIsNone(inspector.commit_containing_artifact("../README.md"))
        self.assertIsNone(inspector.commit_containing_artifact("/etc/passwd"))

    def test_repository_path_rejects_drive_and_unc_paths(self):
        from specforge.context.common import ContextError, safe_repo_path
        for path in ("C:/outside.txt", "//server/share/file.txt"):
            with self.subTest(path=path), self.assertRaises(ContextError):
                safe_repo_path(self.root, path)


if __name__ == "__main__":
    unittest.main()
