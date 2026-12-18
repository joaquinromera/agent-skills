"""The checks against a real repository: evidence must match the code at its commit."""
import tempfile
import unittest

import json_files
import review_checks
import review_loader
from tests import samples


class ReviewChecksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = samples.prepare(samples.make_repo(self.tmp.name), self.tmp.name)
        self.write_review(samples.finding(), samples.assessment())

    def tearDown(self):
        self.tmp.cleanup()

    def write_review(self, finding, assessment, candidates=({"id": "F1"},)):
        json_files.write(self.folder.validations / "F1.json", finding)
        json_files.write(self.folder.assessment, assessment)
        json_files.write(self.folder.candidates, list(candidates))

    def errors(self):
        return review_checks.check(review_loader.load_review(self.folder), self.folder).errors

    def assertErrorMentions(self, text):
        self.assertTrue(any(text in error for error in self.errors()), self.errors())

    def test_a_proven_finding_passes(self):
        self.assertEqual(self.errors(), [])

    def test_a_quote_that_is_not_in_the_cited_lines_fails(self):
        finding = samples.finding()
        finding["evidence"][0]["quote"] = "if transfer.done:"
        self.write_review(finding, samples.assessment())
        self.assertErrorMentions("the quote is not in app/settle.py:1-3")

    def test_old_code_is_read_at_the_merge_base(self):
        finding = samples.finding()
        finding["evidence"][1].pop("at")
        self.write_review(finding, samples.assessment())
        self.assertErrorMentions("the quote is not in app/settle.py:2-3")

    def test_every_step_needs_evidence_that_exists(self):
        finding = samples.finding(logic=[{"text": "trust me", "cites": []}, {"text": "see", "cites": ["E9"]}])
        self.write_review(finding, samples.assessment())
        self.assertErrorMentions("cites no evidence")
        self.assertErrorMentions("cites E9")

    def test_confirmed_needs_a_recommendation_and_unresolved_says_what_is_missing(self):
        self.write_review(samples.finding(recommendation=""), samples.assessment())
        self.assertErrorMentions("needs recommendation")
        self.write_review(samples.finding(verdict="unresolved", origin="unknown"), samples.assessment())
        self.assertErrorMentions("needs missing")

    def test_a_claimed_origin_needs_its_own_proof(self):
        self.write_review(samples.finding(origin_logic=[]), samples.assessment())
        self.assertErrorMentions("origin_logic has no steps")

    def test_every_candidate_must_be_validated(self):
        self.write_review(samples.finding(), samples.assessment(), [{"id": "F1"}, {"id": "F2"}])
        self.assertErrorMentions("F2: was never validated")

    def test_cannot_ship_with_a_confirmed_high_problem_it_introduces(self):
        self.write_review(samples.finding(), samples.assessment(verdict="ship"))
        self.assertErrorMentions("verdict is ship")

    def test_unreadable_sources_and_missing_reviewers_are_explained(self):
        sources = [{"kind": "link", "ref": "https://notion.so/x", "status": "unreadable"}]
        self.write_review(samples.finding(), samples.assessment(sources=sources, reviewers=[]))
        self.assertErrorMentions("unreadable needs a note")
        self.assertErrorMentions("no codex entry")

    def test_areas_found_sound_need_proof_too(self):
        json_files.write(self.folder.raw / "deep-D1.json",
                         {"spot": {"id": "D1", "area": "settlement"}, "examined": [{"title": "Locks", "conclusion": "fine"}]})
        self.assertErrorMentions("examined D1.1: has no evidence")

    def test_referenced_diagram_files_must_exist(self):
        finding = samples.finding(diagrams=[{"source": "@diagrams/F1.mmd", "caption": "x"}])
        self.write_review(finding, samples.assessment())
        self.assertErrorMentions("@diagrams/F1.mmd does not exist")

    def test_broken_json_is_reported_not_crashed_on(self):
        (self.folder.validations / "F2.json").write_text("{nope")
        self.assertErrorMentions("F2.json is not a valid JSON object")

    def test_agents_run_as_the_profile_says(self):
        reviewers = samples.assessment()["reviewers"] + [{"id": "D1", "kind": "deep-dive", "status": "ok", "effort": "max"}]
        finding = samples.finding(attempts=[{"effort": "high", "verdict": "unresolved"}, {"effort": "max", "verdict": "confirmed"}])
        self.write_review(finding, samples.assessment(reviewers=reviewers))
        self.assertErrorMentions("reviewer D1: ran with effort 'max', but profile balanced runs deep-dive with 'high'")
        self.assertErrorMentions("profile balanced runs validator-retry with 'high'")
        self.write_review(finding, samples.assessment(reviewers=reviewers, profile="deep"))
        self.assertEqual(self.errors(), [])

    def test_codex_runs_on_the_profile_model(self):
        cheap_reviewers = [{**reviewer, "model": "sonnet"} if reviewer["kind"] == "code-review" else reviewer
                           for reviewer in samples.assessment()["reviewers"]]
        self.write_review(samples.finding(), samples.assessment(profile="cheap", reviewers=cheap_reviewers))
        self.assertErrorMentions("reviewer codex: ran with model 'gpt-6.2-astra', but profile cheap runs codex with 'gpt-6.2-sol'")

    def test_a_survivor_gets_its_own_role(self):
        self.earlier_reviews("aaa", "bbb")
        finding = samples.finding(attempts=[{"model": "opus", "effort": "high", "verdict": "confirmed"}])
        cheap = samples.assessment(profile="cheap", reviewers=[{"id": "code-review", "kind": "code-review", "status": "ok",
                                                                 "model": "sonnet", "effort": "high"},
                                                                {"id": "codex", "kind": "codex", "status": "ok",
                                                                 "model": "gpt-6.2-sol"}])
        self.write_review(finding, cheap, [{"id": "F1", "survived": ["aaa"]}])
        self.assertErrorMentions("profile cheap runs validator with 'sonnet'")
        self.write_review(finding, cheap, [{"id": "F1", "survived": ["aaa", "bbb"]}])
        self.assertEqual(self.errors(), [])

    def test_an_unknown_profile_fails(self):
        self.write_review(samples.finding(), samples.assessment(profile="turbo"))
        self.assertErrorMentions("profile 'turbo' is not in profiles.json")
        assessment = samples.assessment()
        del assessment["profile"]
        self.write_review(samples.finding(), assessment)
        self.assertErrorMentions("profile None is not in profiles.json")

    def test_survived_names_earlier_reviews_that_exist(self):
        self.earlier_reviews("aaa")
        self.write_review(samples.finding(), samples.assessment(), [{"id": "F1", "survived": ["aaa", "zzz", self.folder.path.name]}])
        self.assertErrorMentions("survived names 'zzz'")
        self.assertErrorMentions(f"survived names {self.folder.path.name!r}")
        self.assertFalse(any("'aaa'" in error for error in self.errors()), self.errors())

    def earlier_reviews(self, *heads):
        for head in heads:
            (self.folder.path.parent / head).mkdir()


if __name__ == "__main__":
    unittest.main()
