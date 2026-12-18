"""Put a checked review together into one HTML page.

The page inlines its CSS and JS; only Mermaid loads from a CDN to draw diagrams.
"""
import re
from pathlib import Path
from types import SimpleNamespace

import report_chapters
import report_nav
import report_sections
from code_at_commit import CodeAtCommit
from diagram_sources import DiagramSources
from finding_groups import grouped
from html_bits import esc
from source_links import SourceLinks

ASSETS = Path(__file__).resolve().parent.parent / "assets"
PLACEHOLDER = re.compile(r"\{\{(TITLE|CSS|NAV_JS|JS|BODY)\}\}")
STYLESHEETS = ("report.css", "layout.css")


def render(review, folder):
    ctx = SimpleNamespace(code=CodeAtCommit(review["target"]), links=SourceLinks(review["target"]),
                          diagrams=DiagramSources(folder.diagrams))
    groups = grouped(review["findings"])
    parts = {"TITLE": esc(report_sections.page_title(review)), "CSS": "\n".join(map(asset, STYLESHEETS)),
             "NAV_JS": asset("nav.js"), "JS": asset("report.js"), "BODY": body(review, groups, ctx)}
    return PLACEHOLDER.sub(lambda match: parts[match[1]], asset("template.html"))


def body(review, groups, ctx):
    return top_bar(review) + report_nav.layout(report_chapters.build(review, groups, ctx))


def top_bar(review):
    verdict = review["assessment"].get("verdict", "")
    return report_nav.topbar(report_sections.title_html(review), f"Verified review · {review['target']['repo']}",
                             f"verdict-{verdict}", report_sections.VERDICT_LABEL.get(verdict, verdict))


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")
