"""Parse `git diff` output into file records with numbered hunks.

Walkthroughs point at code as (file path, hunk number), so hunks keep the
order git prints them in and are numbered from 1.
"""
import codecs
import re

HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@ ?(.*)$")
HUNK_LINE_KINDS = (" ", "+", "-", "\\")
QUOTED = re.compile(r'^"(?:[^"\\]|\\.)*"')


class DiffParseError(ValueError):
    """A line in the diff doesn't fit where it appears."""


def parse_diff(text):
    """One record per file in text, in the order git printed them."""
    records = []
    for line in text.split("\n"):
        feed(records, line.rstrip("\r"))
    return [finish(record) for record in records]


def feed(records, line):
    current = records[-1] if records else None
    if line.startswith("diff --git "):
        records.append(new_record(line[len("diff --git "):]))
    elif current and current["hunks"] and line[:1] in HUNK_LINE_KINDS:
        current["hunks"][-1]["lines"].append([line[0], line[1:]])
    elif line.startswith("@@ "):
        open_hunk(current, line)
    elif current:
        apply_metadata(current, line)


def new_record(header):
    return {"path": header_path(header), "old_path": None, "status": "modified",
            "binary": False, "hunks": []}


def header_path(header):
    """The path in 'a/P b/P' when both sides match; None when they differ."""
    quoted = QUOTED.match(header)
    if quoted:
        return without_prefix(unquote(quoted.group(0)))
    half = (len(header) - 1) // 2
    first, second = header[:half], header[half + 1:]
    same = first.startswith("a/") and second.startswith("b/") and first[2:] == second[2:]
    return first[2:] if same else None


def open_hunk(record, line):
    if record is None:
        raise DiffParseError(f"hunk before any file header: {line!r}")
    record["hunks"].append(parse_hunk_header(line, len(record["hunks"]) + 1))


def parse_hunk_header(line, index):
    match = HUNK_HEADER.match(line)
    if not match:
        raise DiffParseError(f"unreadable hunk header: {line!r}")
    old_start, old_count, new_start, new_count, section = match.groups()
    return {"index": index, "old_start": int(old_start), "old_lines": line_count(old_count),
            "new_start": int(new_start), "new_lines": line_count(new_count),
            "section": section.strip(), "lines": []}


def line_count(group):
    return 1 if group is None else int(group)


METADATA = (
    ("new file mode ", lambda r, v: r.update(status="added")),
    ("deleted file mode ", lambda r, v: r.update(status="deleted")),
    ("rename from ", lambda r, v: r.update(status="renamed", old_path=unquote(v))),
    ("rename to ", lambda r, v: r.update(path=unquote(v))),
    ("copy from ", lambda r, v: r.update(status="copied", old_path=unquote(v))),
    ("copy to ", lambda r, v: r.update(path=unquote(v))),
    ("old mode ", lambda r, v: r.update(old_mode=v)),
    ("new mode ", lambda r, v: r.update(new_mode=v)),
    ("--- ", lambda r, v: take_side_path(r, v, new_side=False)),
    ("+++ ", lambda r, v: take_side_path(r, v, new_side=True)),
    ("Binary files ", lambda r, v: r.update(binary=True)),
    ("GIT binary patch", lambda r, v: r.update(binary=True)),
)


def apply_metadata(record, line):
    for prefix, apply in METADATA:
        if line.startswith(prefix):
            apply(record, line[len(prefix):])
            return


def take_side_path(record, raw, new_side):
    # git appends a tab to ---/+++ paths that contain spaces
    path = without_prefix(unquote(raw.rstrip("\t")))
    if path is not None and (new_side or record["path"] is None):
        record["path"] = path


def without_prefix(path):
    if path == "/dev/null":
        return None
    return path[2:] if path[:2] in ("a/", "b/") else path


def unquote(path):
    if len(path) >= 2 and path[0] == path[-1] == '"':
        raw = codecs.escape_decode(path[1:-1].encode("utf-8"))[0]
        return raw.decode("utf-8", "replace")
    return path


def finish(record):
    if record["path"] is None:
        raise DiffParseError("a file header without a usable path")
    kinds = [kind for hunk in record["hunks"] for kind, _ in hunk["lines"]]
    record.update(additions=kinds.count("+"), deletions=kinds.count("-"))
    return record
