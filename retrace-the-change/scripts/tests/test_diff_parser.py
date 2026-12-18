import unittest

import diff_parser
from tests import samples


class ParseDiffTest(unittest.TestCase):
    def setUp(self):
        self.files = {record["path"]: record for record in diff_parser.parse_diff(samples.DIFF)}

    def test_keeps_files_in_diff_order(self):
        paths = [record["path"] for record in diff_parser.parse_diff(samples.DIFF)]
        self.assertEqual(paths, ["app/service.py", "app/new.py", "old.txt", "docs/b.md",
                                 "img/logo.png", "run.sh", "my file.txt", "café.txt"])

    def test_numbers_hunks_from_one_with_their_ranges(self):
        first, second = self.files["app/service.py"]["hunks"]
        self.assertEqual((first["index"], first["old_start"], first["new_lines"]), (1, 1, 5))
        self.assertEqual((second["index"], second["new_start"], second["section"]), (2, 11, "def stop():"))

    def test_keeps_blank_context_and_no_newline_markers(self):
        first, second = self.files["app/service.py"]["hunks"]
        self.assertEqual(first["lines"][2], [" ", ""])
        self.assertEqual(second["lines"][-1], ["\\", " No newline at end of file"])

    def test_counts_additions_and_deletions(self):
        record = self.files["app/service.py"]
        self.assertEqual((record["additions"], record["deletions"]), (2, 1))

    def test_reads_added_deleted_and_renamed_files(self):
        self.assertEqual(self.files["app/new.py"]["status"], "added")
        self.assertEqual(self.files["old.txt"]["status"], "deleted")
        self.assertEqual((self.files["docs/b.md"]["status"], self.files["docs/b.md"]["old_path"]),
                         ("renamed", "docs/a.md"))

    def test_binary_and_mode_only_files_have_no_hunks(self):
        self.assertTrue(self.files["img/logo.png"]["binary"])
        self.assertEqual(self.files["img/logo.png"]["hunks"], [])
        self.assertEqual(self.files["run.sh"]["new_mode"], "100755")

    def test_hunk_header_without_counts_means_one_line(self):
        only = self.files["my file.txt"]["hunks"][0]
        self.assertEqual((only["old_lines"], only["new_lines"]), (1, 1))

    def test_rejects_unreadable_hunk_header(self):
        with self.assertRaises(diff_parser.DiffParseError):
            diff_parser.parse_diff("diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ nonsense @@\n")


if __name__ == "__main__":
    unittest.main()
