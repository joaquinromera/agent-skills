"""Walk the parts of a tour that several checks share.

Walkers skip entries that aren't objects; tour_checks reports those, so the
other checks can assume they get dicts.
"""


def as_list(value):
    return value if isinstance(value, list) else []


def section(tour, key):
    value = tour.get(key)
    return value if isinstance(value, dict) else {}


def steps(tour):
    """(where, step) for each core step, then each supporting step."""
    for group in ("core", "supporting"):
        for i, step in enumerate(as_list(tour.get(group))):
            if isinstance(step, dict):
                yield f"{group}[{i}] {step.get('id', '?')}", step


def is_core(where):
    return where.startswith("core[")


def code_refs(tour):
    for where, step in steps(tour):
        for i, ref in enumerate(as_list(step.get("code"))):
            if isinstance(ref, dict):
                yield f"{where} code[{i}]", ref


def diagrams(tour):
    holders = [("context", section(tour, "context")), ("big_picture", section(tour, "big_picture"))]
    for where, holder in holders + list(steps(tour)):
        for i, diagram in enumerate(as_list(holder.get("diagrams"))):
            if isinstance(diagram, dict):
                yield f"{where} diagrams[{i}]", diagram
