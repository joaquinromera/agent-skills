"""Checks one validated finding: identity, verdict, origin, locations and proof."""
import re

import proof_checks

SEVERITIES = ("critical", "high", "medium", "low")
VERDICTS = ("confirmed", "refuted", "unresolved")
ORIGINS = ("introduced", "worsened", "pre-existing", "unknown")
FINDING_ID = re.compile(r"^F\d+$")
NEEDS = {"confirmed": ("impact", "recommendation"), "unresolved": ("missing",), "refuted": ()}


def check_finding(finding, code, diagrams, problems):
    where = str(finding.get("id") or "finding ?")
    if finding.get("load_error"):
        return problems.error(where, finding["load_error"])
    check_identity(where, finding, problems)
    check_verdict(where, finding, problems)
    check_locations(where, finding.get("locations"), code, problems)
    proof_checks.check_proof(where, finding, code, problems, logic_fields(finding))
    diagrams.check(where, finding.get("diagrams") or [], problems)


def check_identity(where, finding, problems):
    if not FINDING_ID.match(str(finding.get("id", ""))):
        problems.error(where, "id must look like F12")
    for field in ("title", "claim", "raised_by"):
        if not finding.get(field):
            problems.error(where, f"lacks {field}")
    if finding.get("severity") not in SEVERITIES:
        problems.error(where, f"severity must be one of {', '.join(SEVERITIES)}")


def check_verdict(where, finding, problems):
    verdict = finding.get("verdict")
    if verdict not in VERDICTS:
        return problems.error(where, f"verdict must be one of {', '.join(VERDICTS)}")
    for field in NEEDS[verdict]:
        if not finding.get(field):
            problems.error(where, f"a {verdict} finding needs {field}")
    check_origin(where, verdict, finding.get("origin"), problems)


def check_origin(where, verdict, origin, problems):
    if verdict == "refuted":
        return
    allowed = ORIGINS[:3] if verdict == "confirmed" else ORIGINS
    if origin not in allowed:
        problems.error(where, f"a {verdict} finding needs origin, one of {', '.join(allowed)}")


def logic_fields(finding):
    """Origin needs its own proof whenever the finding claims one."""
    claims_origin = finding.get("verdict") != "refuted" and finding.get("origin") not in (None, "unknown")
    return ("logic", "origin_logic") if claims_origin else ("logic",)


def check_locations(where, locations, code, problems):
    if not locations:
        return problems.error(where, "lacks locations")
    for location in locations:
        check_location(where, location, code, problems)


def check_location(where, location, code, problems):
    span = proof_checks.line_range(location.get("lines"))
    if not location.get("file") or span is None:
        return problems.error(where, f"location needs file and lines [first, last]: {location}")
    if code.excerpt(location.get("at"), location["file"], *span) is None:
        problems.error(where, f"location {location['file']}:{span[0]}-{span[1]} "
                              f"does not exist at {code.sha(location.get('at'))[:10]}")
