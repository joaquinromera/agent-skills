"""Which rows of which hunks a code ref shows.

A ref names a file and optionally some of its hunks ("hunks": [2, 3]) and one
new-side line range ("lines": [18, 30]). A deleted row sits where the next
new-side line is, so a range around a replacement picks up the lines it
replaced. The selection is contiguous inside each hunk.
"""
import hunks as hunk_model


def selected_rows(record, ref):
    """[(hunk index, first row, last row)] for every hunk the ref shows any of."""
    wanted = set(ref.get("hunks") or [hunk["index"] for hunk in record["hunks"]])
    picked = [(hunk["index"], rows_in_span(hunk, ref.get("lines")))
              for hunk in record["hunks"] if hunk["index"] in wanted]
    return [(index, rows[0], rows[-1]) for index, rows in picked if rows]


def rows_in_span(hunk, span):
    count = len(hunk["lines"])
    if not span:
        return list(range(count))
    first, last = span
    return [i for i, anchor in enumerate(anchors(hunk)) if first <= anchor <= last]


def anchors(hunk):
    """The new-side line number each row sits at."""
    rows = hunk_model.numbered_lines(hunk)
    following = max((new for _, _, new, _ in rows if new is not None), default=0) + 1
    placed = []
    for _, _, new, _ in reversed(rows):
        following = new if new is not None else following
        placed.append(following)
    return placed[::-1]


def changed_rows(hunk):
    return [i for i, (kind, _) in enumerate(hunk["lines"]) if kind in ("+", "-")]


def annotate(tour, changes):
    """Copy of the tour where each code ref carries "shown", for the page to render."""
    files = {record["path"]: record for record in changes["files"]}
    return {**tour, **{group: [annotated_step(step, files) for step in tour.get(group) or []]
                       for group in ("core", "supporting")}}


def annotated_step(step, files):
    refs = [dict(ref, shown=selected_rows(files[ref["file"]], ref) if ref.get("file") in files else [])
            for ref in step.get("code") or []]
    return dict(step, code=refs)
