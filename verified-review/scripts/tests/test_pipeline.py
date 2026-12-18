"""prepare_target -> build_report -> cleanup_worktrees on a throwaway repository."""
import contextlib
import io
import re
import tempfile
import unittest
from unittest import mock

import build_report
import cleanup_worktrees
import git_cli
import json_files
from tests import samples


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = samples.make_repo(self.tmp.name)
        self.folder = samples.prepare(self.repo, self.tmp.name)

    def tearDown(self):
        git_cli.prune_worktrees(self.repo)
        self.tmp.cleanup()

    def test_prepare_pins_commits_and_checks_out_head(self):
        target = json_files.read(self.folder.target)
        self.assertEqual(target["base_ref"], "main")
        self.assertEqual(target["label"], "feature/drop-guard")
        self.assertEqual([entry["path"] for entry in target["changed_files"]], ["app/settle.py"])
        self.assertEqual((self.folder.worktree / "app" / "settle.py").read_text(), samples.HEAD_CODE)
        self.assertIn("-    if transfer.done:", self.folder.diff.read_text())
        self.assertEqual(self.folder.path.parts[-3:-1], ("repo", "feature-drop-guard"))

    def test_build_writes_a_page_with_the_real_code(self):
        (self.folder.diagrams).mkdir()
        (self.folder.diagrams / "F1.mmd").write_text("sequenceDiagram\n  rect bad\n    A->>B: pay\n  end\n")
        finding = samples.finding(title="<b>pays</b> twice", diagrams=[{"source": "@diagrams/F1.mmd", "caption": "Two calls."}])
        json_files.write(self.folder.validations / "F1.json", finding)
        json_files.write(self.folder.assessment, samples.assessment())
        json_files.write(self.folder.candidates, [{"id": "F1"}])
        self.assertEqual(self.run_quietly(build_report.main, [str(self.folder.path)]), 0)
        page = self.folder.page.read_text()
        self.assertIn('id="F1"', page)
        self.assertIn("&lt;b&gt;pays&lt;/b&gt;", page)
        self.assertIn('<span class="ln">2</span>    pay(transfer)', page)
        self.assertIn('class="mermaid-src"', page)
        self.assertTrue(self.folder.review.exists())

    def test_build_writes_a_sidebar_that_reaches_every_chapter(self):
        json_files.write(self.folder.validations / "F1.json", samples.finding(title="Pays `twice` per F2"))
        json_files.write(self.folder.assessment, samples.assessment())
        json_files.write(self.folder.candidates, [{"id": "F1"}])
        self.run_quietly(build_report.main, [str(self.folder.path)])
        page = self.folder.page.read_text()
        linked = re.findall(r'<a href="#([^"]+)" class="nav-link"', page)
        self.assertEqual(linked, ["assessment", "map", "F1", "coverage", "sources"])
        for anchor in linked:
            self.assertIn(f'id="{anchor}"', page)
        self.assertEqual(re.findall(r'<div class="chapter" data-chapter="([^"]+)"', page), linked)
        self.assertIn("F1</span>Pays twice per F2</span></a>", page)
        self.assertIn('<span class="count status-refuted">0 refuted</span>', page)
        self.assertIn('<a class="count status-introduced" href="#introduced">1 introduced</a>', page)

    def test_build_refuses_while_checks_fail(self):
        json_files.write(self.folder.candidates, [{"id": "F1"}])
        self.assertEqual(self.run_quietly(build_report.main, [str(self.folder.path)]), 1)
        self.assertFalse(self.folder.page.exists())

    def cleanup_on_a_machine_with(self, commands):
        """Runs the cleanup where only these commands are on the path. Returns what it ran and pruned."""
        found = lambda name: f"/usr/bin/{name}" if name in commands else None
        with mock.patch("cleanup_worktrees.shutil.which", found), \
                mock.patch("cleanup_worktrees.subprocess.run") as run, \
                mock.patch("cleanup_worktrees.git_cli.prune_worktrees") as prune:
            try:
                self.run_quietly(cleanup_worktrees.main, [str(self.folder.path)])
            except SystemExit as stopped:
                return run, prune, str(stopped)
        return run, prune, None

    def test_cleanup_trashes_the_worktrees_and_prunes(self):
        run, prune, stopped = self.cleanup_on_a_machine_with({"trash", "gio"})
        run.assert_called_once_with(["trash", str(self.folder.worktree)], check=True)
        prune.assert_called_once()
        self.assertIsNone(stopped)

    def test_cleanup_uses_gio_where_there_is_no_trash_command(self):
        run, prune, _ = self.cleanup_on_a_machine_with({"gio"})
        run.assert_called_once_with(["gio", "trash", str(self.folder.worktree)], check=True)
        prune.assert_called_once()

    def test_cleanup_with_no_way_to_trash_stops_and_leaves_everything(self):
        run, prune, stopped = self.cleanup_on_a_machine_with(set())
        self.assertIn("Nothing was removed", stopped)
        run.assert_not_called()
        prune.assert_not_called()
        self.assertTrue(self.folder.worktree.exists())

    @staticmethod
    def run_quietly(entry, argv):
        with contextlib.redirect_stdout(io.StringIO()):
            return entry(argv)


if __name__ == "__main__":
    unittest.main()
