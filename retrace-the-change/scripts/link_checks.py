"""Check that references between parts of a tour point at things that exist."""
import tour_vocabulary as vocab
import tour_walk
from problems import error


def check(tour):
    ids = {step.get("id") for _, step in tour_walk.steps(tour)}
    return step_links(tour, ids) + criteria_problems(tour) + trace_problems(tour, ids) + risk_problems(tour, ids)


def step_links(tour, ids):
    return [problem for where, step in tour_walk.steps(tour) for key in ("builds_on", "needed_by")
            for problem in dangling(f"{where} {key}", step.get(key), ids)]


def dangling(where, refs, ids):
    return [error(where, f"'{ref}' isn't a step id") for ref in tour_walk.as_list(refs) if ref not in ids]


def criteria(tour):
    entries = tour_walk.as_list(tour_walk.section(tour, "goal").get("criteria"))
    return [entry for entry in entries if isinstance(entry, dict)]


def criteria_problems(tour):
    found = []
    for i, criterion in enumerate(criteria(tour)):
        where = f"goal.criteria[{i}]"
        if not (criterion.get("id") and criterion.get("text")):
            found.append(error(where, "needs 'id' and 'text'"))
        found += choice(where, "source", criterion.get("source", "inferred"), vocab.CRITERION_SOURCES)
    return found


def trace_problems(tour, ids):
    known, found = {c.get("id") for c in criteria(tour)}, []
    rows = tour_walk.as_list(tour_walk.section(tour, "verification").get("traceability"))
    for i, row in enumerate(r for r in rows if isinstance(r, dict)):
        where = f"verification.traceability[{i}]"
        if row.get("criterion") not in known:
            found.append(error(where, f"criterion '{row.get('criterion')}' isn't in goal.criteria"))
        found += choice(where, "status", row.get("status"), vocab.TRACE_STATUSES)
        found += dangling(f"{where} implemented_in", row.get("implemented_in"), ids)
    return found


def risk_problems(tour, ids):
    found = []
    for i, risk in enumerate(r for r in tour_walk.as_list(tour.get("risks")) if isinstance(r, dict)):
        where = f"risks[{i}]"
        found += choice(where, "kind", risk.get("kind"), vocab.RISK_KINDS)
        found += choice(where, "severity", risk.get("severity", "low"), vocab.SEVERITIES)
        found += dangling(f"{where} refs", risk.get("refs"), ids)
    return found


def choice(where, key, value, allowed):
    return [] if value in allowed else [error(where, f"{key} '{value}' must be one of: {', '.join(allowed)}")]
