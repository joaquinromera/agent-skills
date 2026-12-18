"""Assemble one review from the files the agents wrote into the review folder."""
import json_files
from finding_groups import id_number


def load_review(folder):
    assessment = json_files.read(folder.assessment, {}) or {}
    dives = load_dives(folder.raw)
    return {"target": json_files.read(folder.target),
            "assessment": assessment,
            "sources": (assessment.get("sources") or []) + (json_files.read(folder.raw / "sources.json", []) or []),
            "criteria": numbered(assessment.get("criteria") or [], "C"),
            "candidates": json_files.read(folder.candidates, []) or [],
            "findings": [read_or_flag(path) for path in finding_files(folder.validations)],
            "spots": [dive.get("spot") or {"id": dive["id"]} for dive in dives],
            "examined": [item for dive in dives for item in examined_items(dive)]}


def finding_files(directory):
    return sorted(directory.glob("F*.json"), key=lambda path: id_number(path.stem))


def load_dives(raw):
    dives = [read_or_flag(path) for path in sorted(raw.glob("deep-*.json"))]
    return [{**dive, "id": (dive.get("spot") or {}).get("id") or dive["id"]} for dive in dives]


def examined_items(dive):
    if dive.get("load_error"):
        return [{"id": f"{dive['id']}.0", "spot": dive["id"], "load_error": dive["load_error"]}]
    return [{**item, "id": f"{dive['id']}.{number}", "spot": dive["id"]}
            for number, item in enumerate(dive.get("examined") or [], 1)]


def read_or_flag(path):
    """The file's JSON with its stem as fallback id, or a stub carrying the parse error."""
    stem = path.stem.removeprefix("deep-")
    try:
        return {"id": stem, **json_files.read(path)}
    except (ValueError, TypeError) as error:
        return {"id": stem, "load_error": f"{path.name} is not a valid JSON object: {error}"}


def numbered(items, prefix):
    return [{**item, "id": f"{prefix}{number}"} for number, item in enumerate(items, 1)]
