"""Check that every changed line is shown by some step, and every code ref is real.

A walkthrough accounts for the whole change, so a changed line no step shows
blocks the build. Coverage is tracked per row as (path, hunk, row); a file without
text hunks is covered by a whole-file ref, recorded as (path, 0, 0).
"""
import hunks as hunk_model
import ref_selection
import tour_walk
from problems import error


def check(tour, changes):
    files = {record["path"]: record for record in changes["files"]}
    shown, found = set(), []
    for where, ref in tour_walk.code_refs(tour):
        rows, problems = shown_rows(where, ref, files)
        shown |= rows
        found += problems
    return found + unshown(files, shown)


def shown_rows(where, ref, files):
    record = files.get(ref.get("file"))
    if record is None:
        return set(), [error(where, f"'{ref.get('file')}' isn't part of this change")]
    found = hunk_problems(where, ref, record) + span_problems(where, ref)
    selection = [] if found else ref_selection.selected_rows(record, ref)
    if not found and record["hunks"] and not selection:
        found.append(error(where, f"lines {ref.get('lines')} fall outside the hunks it names"))
    found += note_problems(where, ref, record, selection)
    rows = {(record["path"], index, row) for index, first, last in selection for row in range(first, last + 1)}
    whole = set() if ref.get("hunks") or ref.get("lines") else {(record["path"], 0, 0)}
    return rows | whole, found


def hunk_problems(where, ref, record):
    known = {hunk["index"] for hunk in record["hunks"]}
    return [error(where, f"{record['path']} has no hunk #{n} (it has {len(known)})")
            for n in tour_walk.as_list(ref.get("hunks")) if n not in known]


def span_problems(where, ref):
    span = ref.get("lines")
    if span is None or (isinstance(span, list) and len(span) == 2 and all(isinstance(n, int) for n in span)
                        and span[0] <= span[1]):
        return []
    return [error(where, f"lines must be [first, last] new-side line numbers, got {span!r}")]


def note_problems(where, ref, record, selection):
    hunks = {hunk["index"]: hunk for hunk in record["hunks"]}
    visible = {(side, number) for index, first, last in selection
               for _, old, new, _ in hunk_model.numbered_lines(hunks[index])[first:last + 1]
               for side, number in (("old", old), ("new", new)) if number is not None}
    notes = [note for note in tour_walk.as_list(ref.get("notes")) if isinstance(note, dict)]
    return [error(f"{where} notes[{i}]", f"line {note.get('line')} ({note.get('side', 'new')} side) isn't shown by this ref")
            for i, note in enumerate(notes) if (note.get("side", "new"), note.get("line")) not in visible]


def unshown(files, shown):
    found = []
    for path, record in files.items():
        for hunk in record["hunks"]:
            missing = [row for row in ref_selection.changed_rows(hunk) if (path, hunk["index"], row) not in shown]
            if missing:
                found.append(error("coverage", f"{path} hunk #{hunk['index']}: changed lines "
                                               f"{describe_rows(hunk, missing)} aren't shown by any step"))
        if not record["hunks"] and (path, 0, 0) not in shown:
            found.append(error("coverage", f'{path} has no text hunks; explain it with {{"file": "{path}"}} in some step'))
    return found


def describe_rows(hunk, rows):
    """'+19-23, -14' style labels for changed rows, using each row's own side."""
    numbered = hunk_model.numbered_lines(hunk)
    labels = [("+", new) if kind == "+" else ("-", old) for kind, old, new, _ in (numbered[r] for r in rows)]
    return ", ".join(f"{sign}{first}" if first == last else f"{sign}{first}-{last}" for sign, first, last in runs(labels))


def runs(labels):
    grouped = []
    for sign, number in labels:
        if grouped and grouped[-1][0] == sign and grouped[-1][2] == number - 1:
            grouped[-1][2] = number
        else:
            grouped.append([sign, number, number])
    return grouped
