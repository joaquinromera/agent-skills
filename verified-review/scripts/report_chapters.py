"""Turn a checked review into the chapters of its page, in reading order."""
import coverage_sections
import file_map
import finding_card
import report_sections
from chapters import Chapter, Group
from finding_groups import status_of
from html_bits import esc, inline, plain_text, section, tag

NAV_TITLE = {"introduced": "Introduced by this change", "pre-existing": "Pre-existing",
             "unresolved": "Unresolved", "refuted": "Refuted"}
SEVERITY_DOT = {"critical": "red", "high": "red", "medium": "amber", "low": "grey"}
STATUS_DOT = {"unresolved": "violet", "refuted": "grey"}
VERDICT_DOT = {"ship": "green", "ship-after-fixes": "amber", "do-not-ship": "red"}


def build(review, groups, ctx):
    return [start_group(review, groups, ctx), *finding_groups(groups, ctx),
            *coverage_sections.coverage_groups(review, ctx), sources_group(review)]


def start_group(review, groups, ctx):
    verdict = review["assessment"].get("verdict", "")
    assessment = report_sections.page_header(review, groups) + report_sections.assessment_section(review, ctx)
    chapters = (Chapter("assessment", "Verdict and assessment", assessment, marker=dot(VERDICT_DOT.get(verdict))),
                Chapter("map", "Where the findings are", map_section(review)))
    return Group("start", "Start here", chapters)


def map_section(review):
    changed = review["target"].get("changed_files") or []
    return section("map", "Where the findings are", file_map.file_map(changed, review["findings"]),
                   "Changed files by folder. Each tile takes the colour of its worst finding; chips link to them.")


def finding_groups(groups, ctx):
    return [findings_group(name, items, ctx) for name, items in groups.items() if items]


def findings_group(name, findings, ctx):
    title, intro = report_sections.GROUP_TEXT[name]
    heading = tag("h2", esc(f"{title} ({len(findings)})")) + tag("p", inline(intro), class_="intro")
    fold = f"Show {len(findings)} refuted findings" if name == "refuted" else ""
    return Group(name, f"{NAV_TITLE[name]} ({len(findings)})", tuple(finding_chapter(item, ctx) for item in findings),
                 heading=heading, eyebrow=title, fold_summary=fold)


def finding_chapter(finding, ctx):
    status = status_of(finding)
    colour = STATUS_DOT.get(status) or SEVERITY_DOT.get(finding.get("severity"))
    return Chapter(finding["id"], plain_text(finding["title"]), finding_card.finding_card(finding, ctx),
                   short=finding["id"], marker=dot(colour))


def sources_group(review):
    body = coverage_sections.sources_section(review["sources"])
    return Group("sources", "Sources", (Chapter("sources", "Sources read", body),))


def dot(colour):
    return f"dot-{colour or 'grey'}"
