"""A map of the changed files, grouped by folder and coloured by their worst finding.

Files that only pre-existing findings point at, outside the diff, get their own group.
"""
from collections import defaultdict
from pathlib import PurePosixPath

from finding_groups import status_of
from html_bits import esc, tag

WORST_FIRST = ("introduced", "unresolved", "pre-existing", "refuted")
LEGEND = (("introduced", "introduced or worsened"), ("unresolved", "unresolved"),
          ("pre-existing", "pre-existing"), ("refuted", "refuted only"), ("clean", "no findings"))


def file_map(changed_files, findings):
    by_file = findings_by_file(findings)
    changed = {entry["path"] for entry in changed_files}
    blocks = [folder_block(folder, entries, by_file) for folder, entries in folder_groups(changed_files)]
    outside = [{"path": path} for path in sorted(set(by_file) - changed)]
    if outside:
        blocks.append(folder_block("Outside this change", outside, by_file, "folder outside"))
    return tag("div", "".join(blocks), class_="file-map") + legend()


def findings_by_file(findings):
    result = defaultdict(list)
    for finding in findings:
        for path in sorted({item.get("file") for item in finding.get("locations") or []} - {None}):
            result[path].append(finding)
    return result


def folder_groups(entries):
    groups = defaultdict(list)
    for entry in entries:
        groups[str(PurePosixPath(entry["path"]).parent)].append(entry)
    return sorted(groups.items())


def folder_block(folder, entries, by_file, css="folder"):
    tiles = "".join(file_tile(entry, by_file.get(entry["path"], []))
                    for entry in sorted(entries, key=lambda item: item["path"]))
    name = "(repository root)" if folder == "." else folder
    return tag("div", tag("div", esc(name), class_="folder-name") + tag("div", tiles, class_="tiles"), class_=css)


def file_tile(entry, findings):
    chips = "".join(tag("a", esc(finding["id"]), href=f"#{finding['id']}",
                        class_=f"chip status-{status_of(finding)}") for finding in findings)
    name = tag("div", esc(PurePosixPath(entry["path"]).name), class_="file-name", title=entry["path"])
    return tag("div", name + churn(entry) + tag("div", chips, class_="chips"),
               class_=f"tile status-{worst_status(findings)}")


def worst_status(findings):
    statuses = {status_of(finding) for finding in findings}
    return next((status for status in WORST_FIRST if status in statuses), "clean")


def churn(entry):
    if "added" not in entry:
        return ""
    if entry["added"] is None:
        return tag("div", "binary", class_="churn")
    counts = tag("span", f"+{entry['added']}", class_="add") + " " + tag("span", f"-{entry['deleted']}", class_="del")
    return tag("div", counts, class_="churn")


def legend():
    keys = "".join(tag("span", esc(label), class_=f"key status-{status}") for status, label in LEGEND)
    return tag("div", keys, class_="legend")
