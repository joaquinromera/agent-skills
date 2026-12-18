"""Checks that a claim's evidence is real and that every reasoning step rests on it.

Shared by findings, examined areas and acceptance criteria. Code quotes are
compared with the actual lines at the cited commit, so a misremembered or
invented snippet is an error, not a style issue.
"""
import re

from code_at_commit import contains_quote

REQUIRED = {"code": ("file", "lines", "quote"), "command": ("command", "output"),
            "test": ("file", "code", "command", "output"), "doc": ("source", "quote")}
MAY_BE_EMPTY = {("command", "output")}
URL = re.compile(r"^https?://")


def check_proof(where, owner, code, problems, logic_fields=("logic",)):
    evidence = owner.get("evidence") or []
    check_evidence(where, evidence, code, problems)
    cited = set()
    for field in logic_fields:
        cited |= check_logic(where, field, owner.get(field), evidence, problems)
    for unused in sorted({item.get("id") for item in evidence} - cited - {None}):
        problems.warn(where, f"{unused} is never cited by a reasoning step")


def check_evidence(where, evidence, code, problems):
    if not evidence:
        problems.error(where, "has no evidence")
    seen = set()
    for item in evidence or []:
        check_item(f"{where} {item.get('id', '?')}", item, seen, code, problems)


def check_item(label, item, seen, code, problems):
    if not item.get("id") or item["id"] in seen:
        problems.error(label, "evidence needs a unique id, like E3")
    seen.add(item.get("id"))
    kind = item.get("kind")
    if kind not in REQUIRED:
        return problems.error(label, f"unknown evidence kind {kind!r}; use {', '.join(REQUIRED)}")
    missing = [field for field in REQUIRED[kind] if is_missing(kind, field, item)]
    if missing:
        return problems.error(label, f"{kind} evidence lacks {', '.join(missing)}")
    VERIFIERS.get(kind, lambda *args: None)(label, item, code, problems)


def is_missing(kind, field, item):
    if (kind, field) in MAY_BE_EMPTY:
        return field not in item
    return item.get(field) in (None, "", [])


def verify_code(label, item, code, problems):
    span = line_range(item["lines"])
    if span is None:
        return problems.error(label, f"lines must be [first, last], got {item['lines']!r}")
    lines = code.excerpt(item.get("at"), item["file"], *span)
    place = f"{item['file']}:{span[0]}-{span[1]} at {code.sha(item.get('at'))[:10]}"
    if lines is None:
        problems.error(label, f"{place} does not exist (check the file, commit and line range)")
    elif not contains_quote(lines, item["quote"]):
        problems.error(label, f"the quote is not in {place}. Those lines read:\n" + indented(lines))


def verify_doc(label, item, code, problems):
    if URL.match(item["source"]):
        return
    lines = code.lines(item.get("at"), item["source"])
    if lines is None:
        problems.error(label, f"{item['source']} does not exist at {code.sha(item.get('at'))[:10]}")
    elif not contains_quote(lines, item["quote"]):
        problems.error(label, f"the quote is not in {item['source']}")


VERIFIERS = {"code": verify_code, "doc": verify_doc}


def check_logic(where, field, steps, evidence, problems):
    if not steps:
        problems.error(where, f"{field} has no steps")
        return set()
    known = {item.get("id") for item in evidence}
    cited = set()
    for number, step in enumerate(steps, 1):
        cited |= check_step(f"{where} {field} step {number}", step, known, problems)
    return cited


def check_step(label, step, known, problems):
    cites = set(step.get("cites") or [])
    if not step.get("text"):
        problems.error(label, "is empty")
    if not cites:
        problems.error(label, "cites no evidence. Every step needs at least one")
    for unknown in sorted(cites - known):
        problems.error(label, f"cites {unknown}, which isn't in the evidence list")
    return cites


def line_range(lines):
    """(first, last) from [first, last], [line] or line; None when it isn't a valid range."""
    values = lines if isinstance(lines, list) else [lines]
    if not values or len(values) > 2 or not all(isinstance(v, int) and v > 0 for v in values):
        return None
    first, last = values[0], values[-1]
    return (first, last) if first <= last else None


def indented(lines):
    return "\n".join(f"    {line}" for line in lines[:15])
