"""Everything that must hold before the review page is built."""
import assessment_checks
import finding_checks
import proof_checks
import profile_checks
from code_at_commit import CodeAtCommit
from diagram_sources import DiagramSources
from problems import Problems


def check(review, folder):
    problems = Problems()
    if not review["target"]:
        problems.error("target.json", "is missing. Run prepare_target.py first")
        return problems
    code = CodeAtCommit(review["target"])
    diagrams = DiagramSources(folder.diagrams)
    for finding in review["findings"]:
        finding_checks.check_finding(finding, code, diagrams, problems)
    for item in review["examined"]:
        check_examined(item, code, diagrams, problems)
    assessment_checks.check_assessment(review, code, problems)
    profile_checks.check_profile(review, folder, problems)
    return problems


def check_examined(item, code, diagrams, problems):
    """An area a deep dive found sound: still a claim, so it needs proof too."""
    where = f"examined {item['id']}"
    if item.get("load_error"):
        return problems.error(where, item["load_error"])
    for field in ("title", "conclusion"):
        if not item.get(field):
            problems.error(where, f"lacks {field}")
    proof_checks.check_proof(where, item, code, problems)
    diagrams.check(where, item.get("diagrams") or [], problems)
