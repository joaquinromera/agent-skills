"""Sort findings into the report's groups, most severe first."""
import re

SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
GROUPS = ("introduced", "pre-existing", "unresolved", "refuted")
DIGITS = re.compile(r"\d+")


def status_of(finding):
    """introduced (or made worse), pre-existing, unresolved or refuted."""
    verdict = finding.get("verdict")
    if verdict != "confirmed":
        return verdict
    return "pre-existing" if finding.get("origin") == "pre-existing" else "introduced"


def grouped(findings):
    groups = {name: [] for name in GROUPS}
    for finding in sorted(findings, key=sort_key):
        groups.setdefault(status_of(finding), []).append(finding)
    return groups


def sort_key(finding):
    return SEVERITY_RANK.get(finding.get("severity"), 9), id_number(finding.get("id"))


def id_number(text):
    match = DIGITS.search(str(text or ""))
    return int(match.group()) if match else 0
