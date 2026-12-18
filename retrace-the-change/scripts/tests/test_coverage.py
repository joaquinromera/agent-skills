import unittest

import coverage
from tests import samples


class CoverageTest(unittest.TestCase):
    def setUp(self):
        self.tour, self.changes = samples.tour(), samples.changes()
        self.service_ref = self.tour["core"][0]["code"][1]

    def errors(self):
        return samples.messages(coverage.check(self.tour, self.changes))

    def test_sample_shows_every_changed_line(self):
        self.assertEqual(self.errors(), [])

    def test_reports_hunks_no_step_shows(self):
        self.tour["supporting"][0]["code"][0]["hunks"] = [1]
        self.assertEqual(self.errors(), ["coverage: app/service.py hunk #2: changed lines -30, +31 "
                                         "aren't shown by any step"])

    def test_a_line_range_covers_only_its_lines(self):
        self.service_ref.update(lines=[11, 11], notes=[])
        self.assertEqual(self.errors(), ["coverage: app/service.py hunk #1: changed lines +12 "
                                         "aren't shown by any step"])

    def test_reports_files_hunks_and_ranges_that_dont_exist(self):
        code = self.tour["core"][0]["code"]
        code += [{"file": "app/ghost.py"}, {"file": "app/retry.py", "hunks": [4]},
                 {"file": "app/retry.py", "lines": [50, 60]}, {"file": "app/retry.py", "lines": [3]}]
        found = [e for e in self.errors() if "code[" in e]
        self.assertEqual(len(found), 4, found)

    def test_a_file_without_text_hunks_needs_a_whole_file_ref(self):
        self.tour["supporting"][0]["code"].pop()
        self.assertTrue(any("img/logo.png has no text hunks" in e for e in self.errors()))

    def test_notes_must_point_at_a_shown_line(self):
        self.service_ref["notes"] = [{"line": 99, "text": "?"}, {"line": 11, "side": "old", "text": "ok"}]
        self.assertEqual(len([e for e in self.errors() if "notes[" in e]), 1)


if __name__ == "__main__":
    unittest.main()
