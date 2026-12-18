import unittest

import ref_selection
from tests import samples


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.changes = samples.changes()
        self.service = self.changes["files"][1]
        self.first_hunk = self.service["hunks"][0]

    def test_a_deleted_row_sits_at_the_line_that_replaced_it(self):
        self.assertEqual(ref_selection.anchors(self.first_hunk), [10, 11, 11, 12])

    def test_a_range_picks_the_replacement_and_what_it_replaced(self):
        self.assertEqual(ref_selection.rows_in_span(self.first_hunk, [11, 11]), [1, 2])

    def test_whole_file_refs_show_every_hunk_in_full(self):
        self.assertEqual(ref_selection.selected_rows(self.service, {"file": "app/service.py"}),
                         [(1, 0, 3), (2, 0, 1)])

    def test_hunks_and_lines_combine(self):
        ref = {"file": "app/service.py", "hunks": [1], "lines": [12, 40]}
        self.assertEqual(ref_selection.selected_rows(self.service, ref), [(1, 3, 3)])

    def test_annotate_adds_what_each_ref_shows(self):
        tour = ref_selection.annotate(samples.tour(), self.changes)
        self.assertEqual(tour["supporting"][0]["code"][0]["shown"], [(2, 0, 1)])
        self.assertNotIn("shown", samples.TOUR["supporting"][0]["code"][0])


if __name__ == "__main__":
    unittest.main()
