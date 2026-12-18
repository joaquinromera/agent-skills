"""Tests for the pure helpers: numstat parsing, base choice, quotes, HTML, grouping."""
import tempfile
import unittest
from pathlib import Path

import base_ref
import change_stats
import check_render
import codex_review
import file_map
import finding_groups
import proof_checks
from code_at_commit import contains_quote, quoted_line_numbers
from html_bits import inline, plain_text, prose


class NumstatTest(unittest.TestCase):
    def test_reads_plain_renamed_and_binary_entries(self):
        raw = "3\t1\tapp/a.py\0" "2\t0\t\0old/b.py\0new/b.py\0" "-\t-\tlogo.png\0"
        files = change_stats.parse_numstat(raw)
        self.assertEqual([entry["path"] for entry in files], ["app/a.py", "new/b.py", "logo.png"])
        self.assertEqual(files[1]["old_path"], "old/b.py")
        self.assertIsNone(files[2]["added"])
        self.assertEqual(change_stats.totals(files), (3, 5, 1))

    def test_empty_diff_has_no_files(self):
        self.assertEqual(change_stats.parse_numstat(""), [])


class ClosestBaseTest(unittest.TestCase):
    def test_prefers_fewest_commits_and_keeps_order_on_ties(self):
        self.assertEqual(base_ref.closest_base({"origin/develop": 9, "origin/main": 3}), "origin/main")
        self.assertEqual(base_ref.closest_base({"origin/develop": 3, "origin/main": 3}), "origin/develop")

    def test_skips_refs_that_already_contain_head(self):
        self.assertIsNone(base_ref.closest_base({"origin/main": 0}))


class QuoteTest(unittest.TestCase):
    lines = ["def settle(transfer):", "    pay(transfer)", "", "    transfer.done = True"]

    def test_ignores_indentation_and_blank_lines(self):
        self.assertTrue(contains_quote(self.lines, "pay(transfer)\ntransfer.done = True"))

    def test_rejects_text_that_is_not_there(self):
        self.assertFalse(contains_quote(self.lines, "if transfer.done:"))
        self.assertFalse(contains_quote(self.lines, "   "))

    def test_marks_the_quoted_lines(self):
        self.assertEqual(quoted_line_numbers(self.lines, "pay(transfer)", 10), {11})

    def test_line_range_accepts_pairs_and_single_lines_only(self):
        self.assertEqual(proof_checks.line_range([4, 9]), (4, 9))
        self.assertEqual(proof_checks.line_range(7), (7, 7))
        for bad in ([9, 4], [0, 2], ["1", 2], [], [1, 2, 3]):
            self.assertIsNone(proof_checks.line_range(bad), bad)


class HtmlTest(unittest.TestCase):
    def test_escapes_markup_from_agents(self):
        self.assertEqual(inline("<script>x</script>"), "&lt;script&gt;x&lt;/script&gt;")

    def test_renders_code_bold_links_and_finding_refs(self):
        html = inline("see `a<b`, **F2** and [docs](https://x.dev/F3?a=1&b=2)")
        self.assertIn("<code>a&lt;b</code>", html)
        self.assertIn("<strong>F2</strong>", html)
        self.assertIn('<a href="https://x.dev/F3?a=1&amp;b=2">docs</a>', html)
        self.assertIn('<a class="ref" href="#F7">F7</a>', inline("as F7 shows"))

    def test_quotes_in_urls_cannot_break_out_of_the_attribute(self):
        self.assertNotIn('" onmouseover', inline('[x](https://a.dev/"onmouseover=1)'))

    def test_plain_text_keeps_the_words_and_drops_the_markers(self):
        self.assertEqual(plain_text("`lock()` is **racy** per [the PR](https://x.y/1), see F3"),
                         "lock() is racy per the PR, see F3")
        self.assertEqual(plain_text(None), "")

    def test_prose_makes_paragraphs_and_lists(self):
        self.assertEqual(prose("one\n\n- a\n- b"), "<p>one</p><ul><li>a</li><li>b</li></ul>")


class GroupingTest(unittest.TestCase):
    findings = [{"id": "F3", "verdict": "confirmed", "origin": "pre-existing", "severity": "high"},
                {"id": "F1", "verdict": "confirmed", "origin": "worsened", "severity": "low"},
                {"id": "F2", "verdict": "confirmed", "origin": "introduced", "severity": "critical"},
                {"id": "F4", "verdict": "refuted", "severity": "high"}]

    def test_worsened_counts_as_introduced_and_severity_orders(self):
        groups = finding_groups.grouped(self.findings)
        self.assertEqual([f["id"] for f in groups["introduced"]], ["F2", "F1"])
        self.assertEqual([f["id"] for f in groups["pre-existing"]], ["F3"])
        self.assertEqual([f["id"] for f in groups["refuted"]], ["F4"])

    def test_a_file_takes_its_worst_status(self):
        self.assertEqual(file_map.worst_status(self.findings[2:]), "introduced")
        self.assertEqual(file_map.worst_status([]), "clean")


class CodexArgsTest(unittest.TestCase):
    TARGET = {"worktree": "/w", "merge_base": "abc"}

    def test_passes_the_model_before_the_focus(self):
        args = codex_review.review_args(self.TARGET, "gpt-6.2-sol", "races")
        self.assertEqual(args[-3:], ["--model", "gpt-6.2-sol", "races"])

    def test_no_model_leaves_codex_default(self):
        self.assertNotIn("--model", codex_review.review_args(self.TARGET, "", ""))


class CompanionLookupTest(unittest.TestCase):
    def test_picks_the_newest_cached_version(self):
        with tempfile.TemporaryDirectory() as home:
            for version in ("1.0.9", "1.0.10", "1.0.4"):
                script = Path(home) / f"cache/openai-codex/codex/{version}/scripts/codex-companion.mjs"
                script.parent.mkdir(parents=True)
                script.write_text("")
            self.assertIn("1.0.10", str(codex_review.find_companion(Path(home))))

    def test_none_when_the_plugin_is_missing(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertIsNone(codex_review.find_companion(Path(home)))


class ConfigHomeTest(unittest.TestCase):
    def test_a_second_profile_has_its_plugins_in_its_own_folder(self):
        home = codex_review.config_home({"CLAUDE_CONFIG_DIR": "/home/me/.claude-personal"})
        self.assertEqual(home, Path("/home/me/.claude-personal"))

    def test_with_no_profile_named_it_is_the_default_folder(self):
        self.assertEqual(codex_review.config_home({}), Path.home() / ".claude")
        self.assertEqual(codex_review.config_home({"CLAUDE_CONFIG_DIR": ""}), Path.home() / ".claude")


class NavigationCheckTest(unittest.TestCase):
    NAV = {"links": 4, "chapters": 4, "broken": [], "current": 1, "visible": 1, "onePage": False}

    def test_a_healthy_page_has_no_navigation_problems(self):
        self.assertEqual(check_render.navigation_problems({"nav": self.NAV}), [])

    def test_reports_dead_links_and_chapters_that_all_show_at_once(self):
        broken = {**self.NAV, "broken": ["#F9"], "visible": 4}
        self.assertEqual(check_render.navigation_problems({"nav": broken}),
                         ["sidebar link #F9 leads nowhere", "4 chapters show at once, expected 1"])

    def test_whole_page_mode_may_show_every_chapter(self):
        self.assertEqual(check_render.navigation_problems({"nav": {**self.NAV, "visible": 4, "onePage": True}}), [])

    def test_a_page_without_chapters_is_a_problem(self):
        self.assertEqual(check_render.navigation_problems({}), ["the page has no chapters"])


if __name__ == "__main__":
    unittest.main()
