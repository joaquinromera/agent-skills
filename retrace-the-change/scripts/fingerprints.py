"""Fingerprint each step's code so the page notices when it changed after review.

The reader marks steps as understood; when a rebuild changes the code a step
shows, its fingerprint changes and the page asks for another look. Only the
code counts: rewording an explanation shouldn't reset the reader's progress.
"""
import hashlib
import json

import ref_selection
import tour_walk


def for_steps(tour, changes):
    files = {record["path"]: record for record in changes["files"]}
    return {step["id"]: fingerprint(step, files) for _, step in tour_walk.steps(tour) if step.get("id")}


def fingerprint(step, files):
    refs = [ref for ref in tour_walk.as_list(step.get("code")) if isinstance(ref, dict) and ref.get("file") in files]
    material = [shown_lines(ref, files[ref["file"]]) for ref in refs] or [step.get("explanation")]
    return hashlib.sha1(json.dumps(material, sort_keys=True).encode()).hexdigest()[:12]


def shown_lines(ref, record):
    hunks = {hunk["index"]: hunk for hunk in record["hunks"]}
    lines = [hunks[index]["lines"][first:last + 1] for index, first, last in ref_selection.selected_rows(record, ref)]
    return [record["path"], lines]
