"""Checks the orchestrator's part of the review: verdict, goal, criteria, sources,
reviewers, and that every candidate finding went through validation."""
import proof_checks
from finding_groups import status_of

SHIP = ("ship", "ship-after-fixes", "do-not-ship")
GOAL = ("yes", "partly", "no", "unclear")
CRITERION = ("met", "partly", "missing", "unclear")
SOURCE_STATUS = ("read", "unreadable")
REVIEWER_STATUS = ("ok", "failed", "skipped")
BLOCKING = ("critical", "high")
BUILT_IN_RAISERS = {"intent-check", "previous-review"}


def check_assessment(review, code, problems):
    assessment = review["assessment"]
    if not assessment:
        return problems.error("assessment.json", "is missing")
    check_choices(assessment, problems)
    check_verdict_consistency(assessment.get("verdict"), review["findings"], problems)
    check_criteria(review["criteria"], review["findings"], code, problems)
    check_sources(review["sources"], problems)
    check_reviewers(assessment.get("reviewers") or [], problems)
    check_raisers(review["findings"], assessment.get("reviewers") or [], problems)
    check_all_validated(review["candidates"], review["findings"], problems)


def check_choices(assessment, problems):
    for field, allowed in (("verdict", SHIP), ("goal_met", GOAL)):
        if assessment.get(field) not in allowed:
            problems.error("assessment", f"{field} must be one of {', '.join(allowed)}")
    for field in ("summary", "goal"):
        if not assessment.get(field):
            problems.error("assessment", f"lacks {field}")


def check_verdict_consistency(verdict, findings, problems):
    def ids(status):
        return [f["id"] for f in findings if status_of(f) == status and f.get("severity") in BLOCKING]
    if verdict == "ship" and ids("introduced"):
        problems.error("assessment", f"verdict is ship, but {', '.join(ids('introduced'))} are confirmed "
                                     "critical/high problems this change introduces or worsens")
    if verdict == "ship" and ids("unresolved"):
        problems.warn("assessment", f"verdict is ship with unresolved critical/high {', '.join(ids('unresolved'))}")


def check_criteria(criteria, findings, code, problems):
    finding_ids = {finding.get("id") for finding in findings}
    for criterion in criteria:
        check_criterion(f"criterion {criterion['id']}", criterion, finding_ids, code, problems)


def check_criterion(where, criterion, finding_ids, code, problems):
    status = criterion.get("status")
    if status not in CRITERION:
        return problems.error(where, f"status must be one of {', '.join(CRITERION)}")
    if not criterion.get("text") or not criterion.get("source"):
        problems.error(where, "needs text and source")
    if status == "unclear":
        if not criterion.get("note"):
            problems.error(where, "unclear needs a note saying why")
        return
    proof_checks.check_evidence(where, criterion.get("evidence"), code, problems)
    if status != "met" and criterion.get("finding") not in finding_ids:
        problems.warn(where, f"{status} should name the validated finding for the gap in `finding`")


def check_sources(sources, problems):
    if not sources:
        problems.error("sources", "none listed. List what you read, PR and issues included")
    for source in sources:
        where = f"source {source.get('title') or source.get('ref')}"
        if source.get("status") not in SOURCE_STATUS or not source.get("ref"):
            problems.error(where, "needs ref and status read or unreadable")
        if source.get("status") == "unreadable" and not source.get("note"):
            problems.error(where, "unreadable needs a note saying why")


def check_reviewers(reviewers, problems):
    kinds = {reviewer.get("kind") for reviewer in reviewers}
    for kind in ("code-review", "codex"):
        if kind not in kinds:
            problems.error("reviewers", f"no {kind} entry. If it didn't run, list it as failed or skipped with a note")
    for reviewer in reviewers:
        if reviewer.get("status") not in REVIEWER_STATUS:
            problems.error(f"reviewer {reviewer.get('id')}", f"status must be one of {', '.join(REVIEWER_STATUS)}")
        elif reviewer["status"] != "ok" and not reviewer.get("note"):
            problems.error(f"reviewer {reviewer.get('id')}", "a reviewer that didn't run needs a note saying why")


def check_raisers(findings, reviewers, problems):
    known = {reviewer.get("id") for reviewer in reviewers} | BUILT_IN_RAISERS
    for finding in findings:
        for raiser in sorted(set(finding.get("raised_by") or []) - known):
            problems.warn(str(finding.get("id")), f"raised_by {raiser!r} isn't a listed reviewer")


def check_all_validated(candidates, findings, problems):
    validated = {finding.get("id") for finding in findings}
    for candidate in candidates:
        if candidate.get("id") not in validated:
            problems.error(str(candidate.get("id")), "was never validated: its validations/<id>.json is missing")
