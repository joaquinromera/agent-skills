"""End-to-end test of collect_changes.py against a throwaway git repository."""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import collect_changes

# Keep the user's git config (signing, prefixes, colours) out of the test.
CLEAN_GIT = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
             "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
             "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


class CollectChangesTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, CLEAN_GIT)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.repo = Path(self.folder.name) / "repo"
        self.make_repo()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def make_repo(self):
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        (self.repo / "app.py").write_text("def run():\n    return 1\n")
        self.git("add", "."), self.git("commit", "-qm", "start")
        self.git("checkout", "-qb", "feature/7-retry")
        (self.repo / "app.py").write_text("def run():\n    return retry(1)\n")
        (self.repo / "retry.py").write_text("def retry(x):\n    return x\n")
        self.git("add", "."), self.git("commit", "-qm", "Retry runs")
        (self.repo / "scratch.py").write_text("print('wip')\n")

    def collect(self, *args):
        out = Path(self.folder.name) / f"out{len(list(Path(self.folder.name).glob('out*')))}"
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            collect_changes.main(["--repo", str(self.repo), "--out", str(out), *args])
        return json.loads((out / "changes.json").read_text()), out, printed.getvalue()

    def test_collects_the_branch_against_the_detected_base(self):
        changes, out, printed = self.collect()
        self.assertEqual(changes["base"]["ref"], "main")
        self.assertEqual([f["path"] for f in changes["files"]], ["app.py", "retry.py"])
        self.assertEqual([c["subject"] for c in changes["commits"]], ["Retry runs"])
        self.assertEqual(len(list((out / "diffs").iterdir())), 2)
        self.assertIn("NOT included", printed)

    def test_worktree_mode_adds_untracked_files(self):
        changes, out, _ = self.collect("--worktree")
        self.assertEqual([f["path"] for f in changes["files"]], ["app.py", "retry.py", "scratch.py"])
        self.assertIn("### `scratch.py`", (out / "index.md").read_text())


if __name__ == "__main__":
    unittest.main()
