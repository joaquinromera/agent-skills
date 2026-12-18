"""A throwaway repository with one planted bug, and review files that describe it."""
import contextlib
import io
import subprocess
from pathlib import Path

import prepare_target
from review_folder import ReviewFolder

BASE_CODE = "def settle(transfer):\n    if transfer.done:\n        return\n    pay(transfer)\n    transfer.done = True\n"
HEAD_CODE = "def settle(transfer):\n    pay(transfer)\n    transfer.done = True\n"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def make_repo(root):
    """main has a guarded settle(); feature/drop-guard removes the guard."""
    repo = Path(root) / "repo"
    (repo / "app").mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "t@example.com"), ("user.name", "Test"), ("commit.gpgsign", "false")):
        git(repo, "config", key, value)
    (repo / "app" / "settle.py").write_text(BASE_CODE)
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "feat: add settle with its guard")
    git(repo, "checkout", "-q", "-b", "feature/drop-guard")
    (repo / "app" / "settle.py").write_text(HEAD_CODE)
    git(repo, "commit", "-q", "-am", "refactor: drop the guard")
    return repo


def prepare(repo, root):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        prepare_target.main(["--repo", str(repo), "--root", str(Path(root) / "reviews")])
    return ReviewFolder(out.getvalue().strip())


def finding(**overrides):
    base = {
        "id": "F1", "title": "Settling twice pays twice", "severity": "high", "verdict": "confirmed",
        "origin": "introduced", "raised_by": ["codex"], "claim": "settle() no longer checks `done`.",
        "locations": [{"file": "app/settle.py", "lines": [1, 3]}],
        "impact": "A retried settle pays the transfer twice.",
        "evidence": [
            {"id": "E1", "kind": "code", "file": "app/settle.py", "lines": [1, 3],
             "quote": "def settle(transfer):\n    pay(transfer)"},
            {"id": "E2", "kind": "code", "at": "merge-base", "file": "app/settle.py", "lines": [2, 3],
             "quote": "if transfer.done:\n        return"},
        ],
        "logic": [{"text": "settle() pays before anything checks `done`.", "cites": ["E1"]}],
        "origin_logic": [{"text": "At the merge-base the guard returned early.", "cites": ["E2"]}],
        "recommendation": "Restore the guard.",
    }
    return {**base, **overrides}


def assessment(**overrides):
    base = {
        "profile": "balanced", "verdict": "do-not-ship", "summary": "F1 pays twice.", "goal": "Simplify settle().", "goal_met": "partly",
        "sources": [{"kind": "pr", "title": "PR 1", "ref": "https://github.com/o/r/pull/1", "status": "read",
                     "note": "Says the guard was redundant."}],
        "reviewers": [{"id": "code-review", "kind": "code-review", "status": "ok", "effort": "high", "found": 0},
                      {"id": "codex", "kind": "codex", "status": "ok", "model": "gpt-6.2-astra", "found": 1}],
    }
    return {**base, **overrides}
