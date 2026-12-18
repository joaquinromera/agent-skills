"""Tests for loading a tour from disk, fingerprinting steps and assembling the page."""
import json
import tempfile
import unittest
from pathlib import Path

import fingerprints
import page_assembler
import tour_loader
from tests import samples


class TourLoaderTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        (self.root / "diagrams").mkdir()
        (self.root / "diagrams" / "flow.mmd").write_text("flowchart LR\n  A --> B\n")

    def tearDown(self):
        self.folder.cleanup()

    def load(self, data):
        (self.root / "tour.json").write_text(data if isinstance(data, str) else json.dumps(data))
        return tour_loader.load_tour(self.root / "tour.json")

    def test_replaces_includes_and_leaves_other_strings(self):
        tour = self.load({"a": ["@diagrams/flow.mmd"], "b": "@dataclass", "c": "@notes.txt"})
        self.assertEqual(tour, {"a": ["flowchart LR\n  A --> B\n"], "b": "@dataclass", "c": "@notes.txt"})

    def test_missing_or_escaping_includes_fail(self):
        for include in ("@diagrams/nope.mmd", "@../outside.md"):
            with self.assertRaises(tour_loader.TourFileError):
                self.load({"a": include})

    def test_json_errors_say_where(self):
        with self.assertRaisesRegex(tour_loader.TourFileError, r"tour.json:2:"):
            self.load('{"a": 1,\n "b": }')


class FingerprintTest(unittest.TestCase):
    def test_changes_only_when_the_shown_code_changes(self):
        tour, changes = samples.tour(), samples.changes()
        before = fingerprints.for_steps(tour, changes)
        tour["core"][0]["explanation"] = "Reworded."
        self.assertEqual(fingerprints.for_steps(tour, changes), before)
        changes["files"][0]["hunks"][0]["lines"][0][1] = "def retry(fn, attempts=5):"
        after = fingerprints.for_steps(tour, changes)
        self.assertNotEqual(after["core-1"], before["core-1"])
        self.assertEqual(after["config-1"], before["config-1"])


class PageAssemblerTest(unittest.TestCase):
    def test_json_cannot_close_the_script_tag(self):
        text = page_assembler.script_safe_json({"code": "</script><b>&"})
        self.assertNotIn("<", text)
        self.assertEqual(json.loads(text), {"code": "</script><b>&"})

    def test_fills_every_slot_with_assets_in_filename_order(self):
        with tempfile.TemporaryDirectory() as folder:
            assets = Path(folder)
            (assets / "css").mkdir(), (assets / "js").mkdir()
            (assets / "template.html").write_text("{{OTC_TITLE}}|{{OTC_CSS}}|{{OTC_JS}}|{{OTC_DATA}}")
            (assets / "css" / "10-a.css").write_text("a{}")
            (assets / "js" / "20-b.js").write_text("b();")
            (assets / "js" / "10-a.js").write_text("a();")
            page = page_assembler.assemble({"tour": {"meta": {"title": "x < y"}}}, assets)
        self.assertEqual(page.split("|")[:3], ["x &lt; y", "a{}", "a();\nb();"])


if __name__ == "__main__":
    unittest.main()
