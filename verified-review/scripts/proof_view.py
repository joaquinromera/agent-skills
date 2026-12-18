"""Render a claim's proof: reasoning steps, the evidence they cite, and diagrams.

`ctx` carries code (CodeAtCommit), links (SourceLinks) and diagrams (DiagramSources).
Code evidence shows the real lines read from git, not the quote the agent typed.
"""
import proof_checks
from code_at_commit import quoted_line_numbers
from html_bits import badge, esc, inline, tag

URL_PREFIXES = ("http://", "https://")


def steps(owner, logic):
    return tag("ol", "".join(step(owner, item) for item in logic or []), class_="proof") if logic else ""


def step(owner, item):
    cites = "".join(tag("a", esc(cite), href=f"#{owner}-{cite}", class_="cite") for cite in item.get("cites") or [])
    mark = badge("inference", "inference") if item.get("inference") else ""
    return tag("li", inline(item.get("text")) + mark + tag("span", cites, class_="cites"))


def evidence(owner, items, ctx, open_=True):
    if not items:
        return ""
    body = tag("ol", "".join(evidence_item(owner, item, ctx) for item in items), class_="evidence")
    return tag("details", tag("summary", f"Evidence ({len(items)})") + body, open="" if open_ else None)


def evidence_item(owner, item, ctx):
    render = RENDERERS.get(item.get("kind"), lambda *args: "")
    head = tag("span", esc(item.get("id")), class_="ev-id") + badge(item.get("kind"), "kind")
    note = tag("p", inline(item.get("note")), class_="ev-note") if item.get("note") else ""
    return tag("li", head + note + render(item, ctx), id=f"{owner}-{item.get('id')}", class_="ev")


def code_evidence(item, ctx):
    first, last = proof_checks.line_range(item["lines"])
    sha = ctx.code.sha(item.get("at"))
    lines = ctx.code.excerpt(item.get("at"), item["file"], first, last) or []
    hits = quoted_line_numbers(lines, item["quote"], first)
    return location(item["file"], first, last, sha, ctx, item.get("at") or "head") + numbered(lines, first, hits)


def location(path, first, last, sha, ctx, at="head"):
    url = ctx.links.code(sha, path, first, last)
    where = esc(f"{path}:{first}-{last}")
    label = tag("a", where, href=url) if url else where
    return tag("div", tag("code", label) + tag("span", esc(f"at {at} {sha[:10]}"), class_="at"), class_="ev-head")


def numbered(lines, first, hits):
    rows = (tag("span", tag("span", str(first + offset), class_="ln") + esc(line),
                class_="row hit" if first + offset in hits else "row")
            for offset, line in enumerate(lines))
    return tag("pre", "".join(rows), class_="code")


def command_evidence(item, ctx):
    exit_code = item.get("exit_code")
    label = "output" + (f" (exit {exit_code})" if exit_code is not None else "")
    output = esc(item.get("output")) or "(no output)"
    return tag("pre", "$ " + esc(item["command"]), class_="cmd") + tag("div", label, class_="ev-label") \
        + tag("pre", output, class_="out")


def test_evidence(item, ctx):
    head = tag("div", tag("code", esc(item["file"])) + tag("span", "reproduction test", class_="at"), class_="ev-head")
    return head + tag("pre", esc(item["code"]), class_="code plain") + command_evidence(item, ctx)


def doc_evidence(item, ctx):
    source = item["source"]
    link = tag("a", esc(source), href=source) if source.startswith(URL_PREFIXES) else tag("code", esc(source))
    return tag("div", link, class_="ev-head") + tag("blockquote", esc(item["quote"]))


RENDERERS = {"code": code_evidence, "command": command_evidence, "test": test_evidence, "doc": doc_evidence}


def figures(owner, diagrams, ctx):
    return "".join(figure(owner, number, diagram, ctx) for number, diagram in enumerate(diagrams or [], 1))


def figure(owner, number, diagram, ctx):
    source = ctx.diagrams.text(diagram.get("source") or "") or ""
    caption = diagram.get("caption") or ""
    body = tag("pre", esc(source), class_="mermaid-src", data_label=f"{owner} diagram {number}")
    return tag("figure", body + (tag("figcaption", inline(caption)) if caption else ""), class_="diagram-card")
