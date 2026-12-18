"""Tests for the checks that read only tour.json: shape, links, diagrams, nudges."""
import unittest

import diagram_checks
import link_checks
import quality_nudges
import tour_checks
from tests import samples


def all_problems(tour):
    return [p for check in (tour_checks.check, link_checks.check, diagram_checks.check,
                            quality_nudges.check) for p in check(tour)]


class SampleTourTest(unittest.TestCase):
    def test_sample_has_no_problems_at_all(self):
        self.assertEqual([str(p) for p in all_problems(samples.tour())], [])


class ShapeTest(unittest.TestCase):
    def setUp(self):
        self.tour = samples.tour()

    def errors(self):
        return samples.messages(tour_checks.check(self.tour))

    def test_requires_the_summary_and_a_core_step(self):
        del self.tour["summary"]["problem"]
        self.tour["core"] = []
        self.assertEqual(self.errors(), ["summary.problem: is required",
                                         "core: needs at least one step: the change that does the job"])

    def test_supporting_steps_need_a_known_kind(self):
        self.tour["supporting"][0]["kind"] = "refactor"
        self.assertTrue(self.errors()[0].endswith("kind 'refactor' must be one of: enabling-refactor, "
                                                  "plumbing, data-model, config, tests, docs, mechanical, unrelated"))

    def test_ids_are_unique_and_not_chapter_names(self):
        self.tour["supporting"][0]["id"] = "core-1"
        self.tour["supporting"].append(dict(self.tour["supporting"][0], id="overview"))
        self.assertEqual(len(self.errors()), 2)

    def test_steps_must_be_objects(self):
        self.tour["supporting"].append("forgot the braces")
        self.assertIn("supporting[1]: must be an object", self.errors())


class LinksTest(unittest.TestCase):
    def setUp(self):
        self.tour = samples.tour()

    def errors(self):
        return samples.messages(link_checks.check(self.tour))

    def test_step_links_must_resolve(self):
        self.tour["supporting"][0]["needed_by"] = ["core-9"]
        self.assertEqual(self.errors(), ["supporting[0] config-1 needed_by: 'core-9' isn't a step id"])

    def test_traceability_rows_need_known_criteria_and_statuses(self):
        self.tour["verification"]["traceability"][0].update(criterion="AC9", status="done")
        self.assertEqual(len(self.errors()), 2)

    def test_risks_need_known_kinds(self):
        self.tour["risks"][0]["kind"] = "worry"
        self.assertEqual(len(self.errors()), 1)


class DiagramTest(unittest.TestCase):
    def errors(self, **diagram):
        tour = samples.tour()
        tour["core"][0]["diagrams"] = [dict({"title": "t", "kind": "flow"}, **diagram)]
        return samples.messages(diagram_checks.check(tour))

    def test_needs_a_source(self):
        self.assertEqual(len(self.errors()), 1)

    def test_single_diagram_and_before_after_dont_mix(self):
        self.assertEqual(len(self.errors(diagram="flowchart LR\n A", before="flowchart LR\n A")), 1)

    def test_sources_must_name_a_mermaid_type(self):
        self.assertEqual(len(self.errors(after="A --> B")), 1)
        self.assertEqual(self.errors(after="%% note\nflowchart LR\n A --> B"), [])


class NudgesTest(unittest.TestCase):
    def warnings(self, tour):
        return samples.messages(quality_nudges.check(tour), level="warning")

    def test_asks_for_before_after_pairs_and_core_diagrams(self):
        tour = samples.tour()
        tour["big_picture"]["diagrams"] = []
        tour["core"][0]["diagrams"] = []
        self.assertEqual(len(self.warnings(tour)), 2)

    def test_asks_which_step_a_supporting_change_serves(self):
        tour = samples.tour()
        del tour["supporting"][0]["needed_by"]
        self.assertEqual(len(self.warnings(tour)), 1)


if __name__ == "__main__":
    unittest.main()
