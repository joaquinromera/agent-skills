"""Write a change bundle to disk: changes.json, index.md and diffs/NNN-<file>.diff."""
import datetime
import json
import re
import shutil
import subprocess

import change_index
import hunks


def write_bundle(out_dir, changes):
    out_dir.mkdir(parents=True, exist_ok=True)
    write_text(out_dir / "changes.json", json.dumps(changes, indent=1, ensure_ascii=False))
    names = [diff_name(n, record["path"]) for n, record in enumerate(changes["files"], 1)]
    diff_dir = fresh_dir(out_dir / "diffs")
    for name, record in zip(names, changes["files"]):
        write_text(diff_dir / name, render_file_diff(record))
    write_text(out_dir / "index.md", change_index.render_index(changes, names))


def fresh_dir(path):
    """An empty folder at path; an older one is retired so stale diffs don't linger."""
    if path.exists():
        retire(path)
    path.mkdir()
    return path


def retire(path):
    """Move a folder to the Trash, or rename it aside when there's no trash command."""
    if shutil.which("trash") and subprocess.run(["trash", str(path)]).returncode == 0:
        return
    path.rename(path.with_name(f"{path.name}.{datetime.datetime.now():%Y%m%d-%H%M%S}"))


def diff_name(number, path):
    return f"{number:03d}-{re.sub(r'[^A-Za-z0-9._-]+', '-', path).strip('-')[:80]}.diff"


DIFF_LEGEND = ("Columns: old line, new line, then the diff line. Use new-side numbers for "
               '"lines" ranges and notes; a note on a deleted line needs "side": "old".')


def render_file_diff(record):
    summary = f"{change_index.status_text(record)}, +{record['additions']} −{record['deletions']}"
    lines = [f"# {record['path']} ({summary})", DIFF_LEGEND]
    if record.get("omitted_lines"):
        lines.append(f"(diff omitted: {record['omitted_lines']} lines of generated content)")
    for hunk in record["hunks"]:
        lines += ["", f"### hunk {hunk['index']}  {hunk_header(hunk)}"]
        lines += [numbered_row(*row) for row in hunks.numbered_lines(hunk)]
    return "\n".join(lines) + "\n"


def hunk_header(hunk):
    span = f"-{hunk['old_start']},{hunk['old_lines']} +{hunk['new_start']},{hunk['new_lines']}"
    return f"@@ {span} @@ {hunk['section']}".rstrip()


def numbered_row(kind, old, new, text):
    return f"{'' if old is None else old:>5} {'' if new is None else new:>5} {kind}{text}"


def write_text(path, text):
    path.write_text(text, encoding="utf-8")
