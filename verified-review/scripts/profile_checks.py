"""Checks every agent ran on the model and effort its role gets in the review's profile
(profiles.json, next to SKILL.md), and that `survived` names real earlier reviews."""
import json
from pathlib import Path

PROFILES = json.loads((Path(__file__).resolve().parent.parent / "profiles.json").read_text())
ROUNDS_TO_SURVIVE = 2
REVIEWER_ROLES = {"code-review": "first-pass", "deep-dive": "deep-dive", "codex": "codex"}


def check_profile(review, folder, problems):
    assessment = review["assessment"] or {}
    name = assessment.get("profile")
    if name not in PROFILES["profiles"]:
        return problems.error("assessment.json", f"profile {name!r} is not in profiles.json")
    expected = Expected(name, PROFILES["profiles"][name], problems)
    for reviewer in assessment.get("reviewers") or []:
        expected.check_reviewer(reviewer)
    survived = {candidate.get("id"): candidate.get("survived") or [] for candidate in review["candidates"]}
    for finding in review["findings"]:
        check_survived(str(finding.get("id")), survived.get(finding.get("id"), []), folder, problems)
        expected.check_attempts(finding, survived.get(finding.get("id"), []))


def check_survived(where, survived, folder, problems):
    """Each entry names an earlier review of this change, by its folder (the head it reviewed)."""
    for head in survived:
        if head == folder.path.name or not (folder.path.parent / str(head)).is_dir():
            problems.error(where, f"survived names {head!r}, but no earlier review of this change has that folder")


def attempt_roles(survived):
    first = "survivor" if len(survived) >= ROUNDS_TO_SURVIVE else "validator"
    return first, f"{first}-retry"


class Expected:
    """One profile: what each role must run on."""

    def __init__(self, name, profile, problems):
        self.name, self.profile, self.problems = name, profile, problems

    def check_reviewer(self, reviewer):
        role = REVIEWER_ROLES.get(reviewer.get("kind"))
        if role and reviewer.get("status") != "skipped":
            self.check(f"reviewer {reviewer.get('id')}", role, reviewer)

    def check_attempts(self, finding, survived):
        for role, attempt in zip(attempt_roles(survived), finding.get("attempts") or []):
            self.check(str(finding.get("id")), role, attempt)

    def check(self, where, role, ran):
        for key, value in self.profile[role].items():
            if ran.get(key) != value:
                self.problems.error(where, f"ran with {key} {ran.get(key)!r}, but profile "
                                           f"{self.name} runs {role} with {value!r}")
