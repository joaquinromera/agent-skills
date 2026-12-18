"""Tests for the small helpers: hunk numbering, base detection, generated files."""
import unittest

import base_detection
import generated_files
import hunks
from tests import samples


class NumberedLinesTest(unittest.TestCase):
    hunk = samples.hunk(1, 10, 10, [(" ", "a"), ("-", "b"), ("+", "c"), ("+", "d"), (" ", "e")])

    def test_counts_each_side_separately(self):
        rows = [(kind, old, new) for kind, old, new, _ in hunks.numbered_lines(self.hunk)]
        self.assertEqual(rows, [(" ", 10, 10), ("-", 11, None), ("+", None, 11), ("+", None, 12),
                                (" ", 12, 13)])

    def test_has_line_looks_at_the_requested_side(self):
        self.assertTrue(hunks.has_line(self.hunk, "new", 13))
        self.assertFalse(hunks.has_line(self.hunk, "old", 13))


class ClosestBaseTest(unittest.TestCase):
    def test_prefers_the_fewest_commits_ahead(self):
        self.assertEqual(base_detection.closest_base({"origin/develop": 9, "origin/main": 3}), "origin/main")

    def test_ties_go_to_the_earlier_candidate(self):
        self.assertEqual(base_detection.closest_base({"origin/develop": 3, "origin/main": 3}), "origin/develop")

    def test_skips_refs_already_containing_head_unless_working_tree(self):
        self.assertIsNone(base_detection.closest_base({"origin/main": 0}))
        self.assertEqual(base_detection.closest_base({"origin/main": 0}, allow_same=True), "origin/main")


class GeneratedFilesTest(unittest.TestCase):
    def test_recognises_tool_output(self):
        for path in ("package-lock.json", "web/app.min.js", "vendor/lib/x.go", "a/__snapshots__/t.snap"):
            self.assertTrue(generated_files.looks_generated(path), path)
        self.assertFalse(generated_files.looks_generated("src/vendor_api.py"))

    def test_honours_flagged_paths(self):
        files = generated_files.mark_generated(samples.changes()["files"], {"app/retry.py"})
        self.assertEqual([f["generated"] for f in files], [True, False, False])

    def test_drops_lines_of_large_generated_diffs_but_keeps_counts(self):
        record = samples.file_record("yarn.lock", "modified", [samples.hunk(1, 1, 1, [("+", "x")] * 500)])
        generated_files.mark_generated([record])
        self.assertEqual((record["hunks"][0]["lines"], record["omitted_lines"], record["additions"]),
                         ([], 500, 500))


if __name__ == "__main__":
    unittest.main()
