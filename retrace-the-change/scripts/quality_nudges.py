"""Warnings that steer a tour toward what its reader needs. They never block the build."""
import tour_vocabulary as vocab
import tour_walk
from problems import warning


def check(tour):
    return [problem for rule in RULES for problem in rule(tour)]


def no_before_after_pair(tour):
    pairs = [d for _, d in tour_walk.diagrams(tour) if d.get("before") and d.get("after")]
    return [] if pairs else [warning("diagrams", "no before/after pair anywhere: show what changed, not only the result")]


def core_steps_without_diagrams(tour):
    return [warning(where, "core step has no diagram") for where, step in tour_walk.steps(tour)
            if tour_walk.is_core(where) and not tour_walk.as_list(step.get("diagrams"))]


def steps_without_code(tour):
    return [warning(where, "step points at no code") for where, step in tour_walk.steps(tour)
            if not tour_walk.as_list(step.get("code"))]


def unlinked_support(tour):
    return [warning(where, f"say which step needs this {step.get('kind')} change (needed_by)")
            for where, step in tour_walk.steps(tour)
            if step.get("kind") in vocab.LINKED_KINDS and not tour_walk.as_list(step.get("needed_by"))]


def no_criteria(tour):
    found = tour_walk.as_list(tour_walk.section(tour, "goal").get("criteria"))
    return [] if found else [warning("goal.criteria", "no acceptance criteria: infer them and mark source 'inferred'")]


def untraced_criteria(tour):
    rows = tour_walk.as_list(tour_walk.section(tour, "verification").get("traceability"))
    traced = {row.get("criterion") for row in rows if isinstance(row, dict)}
    criteria = tour_walk.as_list(tour_walk.section(tour, "goal").get("criteria"))
    return [warning("verification.traceability", f"criterion '{c.get('id')}' has no traceability row")
            for c in criteria if isinstance(c, dict) and c.get("id") not in traced]


def few_questions(tour):
    count = len(tour_walk.as_list(tour.get("questions"))) + sum(
        len(tour_walk.as_list(step.get("checks"))) for _, step in tour_walk.steps(tour))
    core = len(tour_walk.as_list(tour.get("core")))
    return [] if count >= core else [warning("questions", f"{count} self-check questions for {core} core steps")]


def no_risks(tour):
    return [] if tour_walk.as_list(tour.get("risks")) else [warning("risks", "no risks or open questions listed")]


RULES = (no_before_after_pair, core_steps_without_diagrams, steps_without_code, unlinked_support,
         no_criteria, untraced_criteria, few_questions, no_risks)
