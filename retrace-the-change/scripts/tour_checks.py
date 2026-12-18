"""Check the shape of a tour: required parts, step fields, kinds and ids."""
import re

import tour_vocabulary as vocab
import tour_walk
from problems import error

REQUIRED = (("meta", "title"), ("summary", "one_liner"), ("summary", "problem"),
            ("summary", "solution"), ("context", "intro"))
STEP_FIELDS = ("id", "title", "explanation")
STEP_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def check(tour):
    return missing_parts(tour) + non_objects(tour) + step_problems(tour) + id_problems(tour)


def missing_parts(tour):
    found = [error(f"{part}.{key}", "is required") for part, key in REQUIRED
             if not tour_walk.section(tour, part).get(key)]
    if not tour_walk.as_list(tour.get("core")):
        found.append(error("core", "needs at least one step: the change that does the job"))
    return found


def non_objects(tour):
    return [error(f"{group}[{i}]", "must be an object")
            for group in ("core", "supporting")
            for i, step in enumerate(tour_walk.as_list(tour.get(group))) if not isinstance(step, dict)]


def step_problems(tour):
    found = []
    for where, step in tour_walk.steps(tour):
        found += [error(where, f"needs '{key}'") for key in STEP_FIELDS if not step.get(key)]
        found += kind_problems(where, step)
    return found


def kind_problems(where, step):
    core = tour_walk.is_core(where)
    allowed = ("core",) if core else vocab.SUPPORTING_KINDS
    kind = step.get("kind", "core" if core else None)
    return [] if kind in allowed else [error(where, f"kind '{kind}' must be one of: {', '.join(allowed)}")]


def id_problems(tour):
    found, seen = [], set()
    for where, step in tour_walk.steps(tour):
        step_id = step.get("id")
        if step_id in seen:
            found.append(error(where, f"id '{step_id}' is used twice"))
        elif step_id and not valid_id(step_id):
            found.append(error(where, f"id '{step_id}' needs lowercase letters, digits and dashes, "
                                      f"and can't be one of: {', '.join(vocab.RESERVED_IDS)}"))
        seen.add(step_id)
    return found


def valid_id(step_id):
    return isinstance(step_id, str) and bool(STEP_ID.match(step_id)) and step_id not in vocab.RESERVED_IDS
