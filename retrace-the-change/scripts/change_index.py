"""Render index.md, the map of a change that Claude reads before the diffs."""

REF_HINT = ('Point at code in tour.json as {"file": "<path>", "hunks": [<n>, ...]}; '
            'leave out "hunks" to mean the whole file.')


def render_index(changes, diff_names):
    sections = (header_lines(changes), commit_lines(changes["commits"]),
                file_table(changes["files"], diff_names), hunk_lines(changes["files"]))
    return "\n".join(line for section in sections for line in section) + "\n"


def header_lines(changes):
    base, head, stats = changes["base"], changes["head"], changes["stats"]
    branch = f" on `{head['branch']}`" if head["branch"] else ""
    worktree = " plus the working tree (uncommitted and untracked files)" if head["worktree"] else ""
    return [f"# Change index: {changes['repo']['remote'] or changes['repo']['name']}", "",
            f"- Base: `{base['ref']}` (merge-base `{base['short']}`)",
            f"- Head: `{head['short']}`{branch}{worktree}",
            f"- {stats['files']} files, +{stats['additions']} −{stats['deletions']}, "
            f"{stats['hunks']} hunks", "", REF_HINT, ""]


def commit_lines(commits):
    rows = [f"- `{c['short']}` {c['date']} {c['subject']}" for c in commits]
    return [f"## Commits ({len(commits)}, oldest first)", ""] + (rows or ["- none"]) + [""]


def file_table(files, diff_names):
    rows = [f"| {n} | `{f['path']}` | {status_text(f)} | +{f['additions']} −{f['deletions']} "
            f"| {len(f['hunks'])} | diffs/{name} |"
            for n, (f, name) in enumerate(zip(files, diff_names), 1)]
    head = ["## Files", "", "| # | File | Status | +/− | Hunks | Diff |", "|---|---|---|---|---|---|"]
    return head + rows + [""]


def hunk_lines(files):
    lines = ["## Hunks", ""]
    for record in files:
        listed = [f"- #{h['index']} {hunk_label(h)}" for h in record["hunks"]]
        lines += [f"### `{record['path']}`"] + (listed or ["- no text hunks: reference the whole file"]) + [""]
    return lines


def hunk_label(hunk):
    kinds = [kind for kind, _ in hunk["lines"]]
    span = f"`-{hunk['old_start']},{hunk['old_lines']} +{hunk['new_start']},{hunk['new_lines']}`"
    section = f" in `{hunk['section']}`" if hunk["section"] else ""
    return f"{span}{section}: +{kinds.count('+')} −{kinds.count('-')}{first_change(hunk)}"


def first_change(hunk):
    text = next((t.strip() for k, t in hunk["lines"] if k in ("+", "-") and t.strip()), "")
    return f" — `{text[:70].replace('`', chr(39))}`" if text else ""


def status_text(record):
    status = record["status"]
    if record.get("old_path"):
        status += f" from `{record['old_path']}`"
    if record.get("old_mode") or record.get("new_mode"):
        status += f", mode {record.get('old_mode', '?')} → {record.get('new_mode', '?')}"
    extras = [label for key, label in (("binary", "binary"), ("generated", "generated")) if record.get(key)]
    return ", ".join([status] + extras)
