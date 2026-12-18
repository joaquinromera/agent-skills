"""The sidebar, the chapters and the links between them."""
import re
import unittest

import report_nav
from chapters import Chapter, Group, in_reading_order


def sample_groups():
    pays = Chapter("F1", "Pays <twice>", '<article id="F1"></article>', short="F1", marker="dot-red")
    leaks = Chapter("F2", "Leaks", '<article id="F2"></article>', short="F2")
    return [
        Group("start", "Start here", (Chapter("assessment", "Verdict", '<section id="assessment"></section>'),)),
        Group("introduced", "Introduced (2)", (pays, leaks), heading="<h2>Introduced</h2>", eyebrow="Problems"),
        Group("refuted", "Refuted (1)", (Chapter("F3", "Fine", '<article id="F3"></article>', short="F3"),),
              heading="<h2>Refuted</h2>", eyebrow="Refuted", fold_summary="Show 1 refuted finding"),
    ]


def chapter_html(page, anchor):
    return re.search(rf'<div class="chapter" data-chapter="{anchor}">(.*?)</footer></div>', page, re.S)[1]


class SidebarTest(unittest.TestCase):
    def setUp(self):
        self.groups = sample_groups()
        self.sidebar = report_nav.sidebar(self.groups)
        self.page = report_nav.chapters_html(self.groups)

    def test_every_sidebar_link_leads_to_its_chapter_in_reading_order(self):
        linked = re.findall(r'<a href="#([^"]+)" class="nav-link"', self.sidebar)
        shown = re.findall(r'<div class="chapter" data-chapter="([^"]+)"', self.page)
        self.assertEqual(linked, ["assessment", "F1", "F2", "F3"])
        self.assertEqual(shown, linked)
        self.assertEqual([chapter.anchor for chapter in in_reading_order(self.groups)], linked)

    def test_labels_are_escaped_and_carry_the_marker(self):
        self.assertIn("Pays &lt;twice&gt;", self.sidebar)
        self.assertIn('<span class="nav-dot dot-red"></span>', self.sidebar)
        self.assertIn('<span class="nav-dot"></span>', self.sidebar)

    def test_only_the_folded_group_sits_in_a_details_element(self):
        self.assertEqual(self.sidebar.count("<details"), 1)
        self.assertEqual(self.page.count('<details class="fold">'), 1)
        self.assertIn("<summary>Show 1 refuted finding</summary>", self.page)

    def test_group_headings_carry_the_group_key_as_their_id(self):
        self.assertIn('<div id="introduced" class="group-head"><h2>Introduced</h2></div>', self.page)
        self.assertNotIn('id="start"', self.page)


class ChapterFooterTest(unittest.TestCase):
    def setUp(self):
        self.page = report_nav.chapters_html(sample_groups())

    def test_first_chapter_has_only_a_next_link(self):
        foot = chapter_html(self.page, "assessment")
        self.assertNotIn('rel="prev"', foot)
        self.assertIn('<a href="#F1" rel="next" class="btn">F1 Pays &lt;twice&gt; →</a>', foot)

    def test_middle_chapter_links_both_ways(self):
        foot = chapter_html(self.page, "F1")
        self.assertIn('href="#assessment" rel="prev"', foot)
        self.assertIn('href="#F2" rel="next"', foot)

    def test_last_chapter_has_only_a_previous_link(self):
        foot = chapter_html(self.page, "F3")
        self.assertIn('href="#F2" rel="prev"', foot)
        self.assertNotIn('rel="next"', foot)

    def test_eyebrow_counts_chapters_within_a_group_of_several(self):
        self.assertIn('<div class="chapter-eyebrow">Problems · 2 of 2</div>', chapter_html(self.page, "F2"))
        self.assertIn('<div class="chapter-eyebrow">Refuted</div>', chapter_html(self.page, "F3"))
        self.assertNotIn("chapter-eyebrow", chapter_html(self.page, "assessment"))


class TopbarTest(unittest.TestCase):
    def test_shows_the_title_the_verdict_and_both_buttons(self):
        bar = report_nav.topbar('<a href="https://x.y/1">PR 1</a>', "Verified review · o/r <x>", "verdict-ship", "Ship")
        self.assertIn('<a href="https://x.y/1">PR 1</a>', bar)
        self.assertIn("Verified review · o/r &lt;x&gt;", bar)
        self.assertIn('<span class="verdict verdict-ship">Ship</span>', bar)
        self.assertIn('id="menu-toggle"', bar)
        self.assertIn('id="layout-toggle"', bar)


if __name__ == "__main__":
    unittest.main()
