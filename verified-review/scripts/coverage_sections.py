"""The bottom of the report: who reviewed what, areas examined and found sound, and sources."""
import proof_view
from chapters import Chapter, Group
from html_bits import badge, esc, inline, prose, section, tag

REVIEWER_COLUMNS = ("Reviewer", "Kind", "Model and effort", "Status", "Found", "Focus / note")
SOURCE_COLUMNS = ("Kind", "Source", "Status", "What it told us / why unread")
URL_PREFIXES = ("http://", "https://")


def coverage_groups(review, ctx):
    reviewers = table(REVIEWER_COLUMNS, [reviewer_row(item) for item in review["assessment"].get("reviewers") or []])
    overview = section("coverage", "Coverage", reviewers, "Who reviewed what. Areas found sound carry their proof too.")
    groups = [Group("coverage", "Coverage", (Chapter("coverage", "Reviewers", overview),))]
    spots = tuple(spot_chapter(spot, review["examined"], ctx) for spot in review["spots"])
    if spots:
        groups.append(Group("spots", "Hard spots examined", spots, eyebrow="Hard spot examined in depth",
                            heading=tag("h3", "Hard spots examined in depth")))
    return groups


def spot_chapter(spot, examined, ctx):
    return Chapter(spot.get("id"), spot.get("area") or spot.get("id"), spot_block(spot, examined, ctx),
                   short=spot.get("id"))


def reviewer_row(reviewer):
    status = reviewer.get("status", "?")
    note = " ".join(filter(None, [reviewer.get("focus"), reviewer.get("note")]))
    return [esc(reviewer.get("id")), esc(reviewer.get("kind")), esc(model_and_effort(reviewer)),
            badge(status, f"run-{status}"), esc(reviewer.get("found", "")), inline(note)]



def model_and_effort(reviewer):
    return " ".join(filter(None, [reviewer.get("model"), reviewer.get("effort")]))


def spot_block(spot, examined, ctx):
    items = [item for item in examined if item.get("spot") == spot.get("id")]
    head = tag("h4", esc(f"{spot.get('id')} · {spot.get('area', '')}")) + prose(spot.get("why"))
    body = "".join(examined_item(item, ctx) for item in items) or tag("p", "No areas recorded as sound.", class_="meta")
    return tag("div", head + body, class_="spot", id=spot.get("id"))


def examined_item(item, ctx):
    head = tag("h5", inline(item.get("title"))) + tag("p", inline(item.get("conclusion")), class_="conclusion")
    proof = (proof_view.steps(item["id"], item.get("logic")) + proof_view.figures(item["id"], item.get("diagrams"), ctx)
             + proof_view.evidence(item["id"], item.get("evidence"), ctx, False))
    return tag("div", head + proof, class_="examined", id=item["id"])


def sources_section(sources):
    rows = [source_row(source) for source in sources]
    return section("sources", "Sources", table(SOURCE_COLUMNS, rows),
                   "Everything read to understand the intent of the change, and what couldn't be read.")


def source_row(source):
    status = source.get("status", "?")
    return [esc(source.get("kind")), source_link(source), badge(status, f"src-{status}"), inline(source.get("note"))]


def source_link(source):
    ref = str(source.get("ref", ""))
    if ref.startswith(URL_PREFIXES):
        return tag("a", esc(source.get("title") or ref), href=ref)
    title = esc(source.get("title", ""))
    return (title + " " if title else "") + tag("code", esc(ref))


def table(columns, rows):
    head = tag("tr", "".join(tag("th", esc(column)) for column in columns))
    body = "".join(tag("tr", "".join(tag("td", cell) for cell in row)) for row in rows)
    return tag("div", tag("table", tag("thead", head) + tag("tbody", body)), class_="table-wrap")
