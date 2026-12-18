"""A small valid change and tour that tests copy and then break on purpose."""
import copy

DIFF = "\n".join([
    "diff --git a/app/service.py b/app/service.py",
    "index 1111111..2222222 100644",
    "--- a/app/service.py",
    "+++ b/app/service.py",
    "@@ -1,4 +1,5 @@",
    " import os",
    "+import time",
    " ",
    " def run():",
    "     return 1",
    "@@ -10,2 +11,2 @@ def stop():",
    "-    pass",
    "+    return None",
    " # end",
    "\\ No newline at end of file",
    "diff --git a/app/new.py b/app/new.py",
    "new file mode 100644",
    "index 0000000..3333333",
    "--- /dev/null",
    "+++ b/app/new.py",
    "@@ -0,0 +1,2 @@",
    "+def new():",
    "+    return 2",
    "diff --git a/old.txt b/old.txt",
    "deleted file mode 100644",
    "index 4444444..0000000",
    "--- a/old.txt",
    "+++ /dev/null",
    "@@ -1 +0,0 @@",
    "-bye",
    "diff --git a/docs/a.md b/docs/b.md",
    "similarity index 90%",
    "rename from docs/a.md",
    "rename to docs/b.md",
    "index 5555555..6666666 100644",
    "--- a/docs/a.md",
    "+++ b/docs/b.md",
    "@@ -1,2 +1,2 @@",
    " # Title",
    "-old line",
    "+new line",
    "diff --git a/img/logo.png b/img/logo.png",
    "new file mode 100644",
    "index 0000000..7777777",
    "Binary files /dev/null and b/img/logo.png differ",
    "diff --git a/run.sh b/run.sh",
    "old mode 100644",
    "new mode 100755",
    "diff --git a/my file.txt b/my file.txt",
    "index 8888888..9999999 100644",
    "--- a/my file.txt\t",
    "+++ b/my file.txt\t",
    "@@ -1 +1 @@",
    "-a",
    "+b",
    'diff --git "a/caf\\303\\251.txt" "b/caf\\303\\251.txt"',
    "index aaaaaaa..bbbbbbb 100644",
    '--- "a/caf\\303\\251.txt"',
    '+++ "b/caf\\303\\251.txt"',
    "@@ -1 +1 @@",
    "-x",
    "+y",
    "",
])


def hunk(index, old_start, new_start, lines, section=""):
    old = sum(kind in (" ", "-") for kind, _ in lines)
    new = sum(kind in (" ", "+") for kind, _ in lines)
    return {"index": index, "old_start": old_start, "old_lines": old, "new_start": new_start,
            "new_lines": new, "section": section, "lines": [list(line) for line in lines]}


def file_record(path, status, hunks, binary=False):
    kinds = [kind for h in hunks for kind, _ in h["lines"]]
    return {"path": path, "old_path": None, "status": status, "binary": binary, "generated": False,
            "additions": kinds.count("+"), "deletions": kinds.count("-"), "hunks": hunks}


CHANGES = {
    "version": 1,
    "repo": {"toplevel": "/tmp/payments", "remote": "acme/payments", "name": "payments"},
    "base": {"ref": "origin/main", "merge_base": "a" * 40, "short": "aaaaaaaa"},
    "head": {"ref": "HEAD", "sha": "b" * 40, "short": "bbbbbbbb", "branch": "feature/7-retry",
             "worktree": False},
    "collected_at": "2026-10-31T10:00:00", "uncommitted": False, "commits": [],
    "stats": {"files": 3, "additions": 6, "deletions": 2, "hunks": 3},
    "files": [
        file_record("app/retry.py", "added", [hunk(1, 0, 1, [
            ("+", "def retry(fn, attempts=3):"), ("+", "    for _ in range(attempts):"),
            ("+", "        return fn()")])]),
        file_record("app/service.py", "modified", [
            hunk(1, 10, 10, [(" ", "def send():"), ("-", "    return post()"),
                             ("+", "    return retry(post)"), ("+", "    # retried")], "def send():"),
            hunk(2, 30, 31, [("-", "TIMEOUT = 5"), ("+", "TIMEOUT = 10")])]),
        file_record("img/logo.png", "added", [], binary=True),
    ],
}

TOUR = {
    "meta": {"title": "Retry failed sends"},
    "summary": {"one_liner": "Sends are retried up to three times.",
                "problem": "Sends fail on network blips.", "solution": "Wrap the send in retry()."},
    "context": {"intro": "The service posts payments to a bank.",
                "glossary": [{"term": "send", "definition": "One POST to the bank."}],
                "diagrams": [{"title": "Today", "kind": "flow", "diagram": "flowchart LR\n  A --> B"}]},
    "goal": {"criteria": [{"id": "AC1", "text": "Retry up to 3 times", "source": "issue"}]},
    "big_picture": {"diagrams": [{"title": "Send path", "kind": "sequence",
                                  "before": "sequenceDiagram\n  A->>B: post",
                                  "after": "sequenceDiagram\n  A->>B: post\n  A->>B: retry"}]},
    "core": [{
        "id": "core-1", "title": "Retry the send", "explanation": "send() now goes through retry().",
        "diagrams": [{"title": "Retry", "kind": "flow", "before": "flowchart TD\n  S --> P",
                      "after": "flowchart TD\n  S --> R:::added --> P"}],
        "code": [{"file": "app/retry.py"},
                 {"file": "app/service.py", "hunks": [1], "notes": [{"line": 11, "text": "here"}]}],
        "checks": [{"q": "How many attempts?", "a": "Three."}],
    }],
    "supporting": [{
        "id": "config-1", "kind": "config", "title": "Longer timeout", "explanation": "Ten seconds.",
        "needed_by": ["core-1"],
        "code": [{"file": "app/service.py", "hunks": [2]}, {"file": "img/logo.png"}],
    }],
    "verification": {"traceability": [{"criterion": "AC1", "implemented_in": ["core-1"],
                                       "tests": [], "status": "untested"}]},
    "risks": [{"title": "Retries can hide outages", "kind": "risk", "severity": "medium",
               "text": "Three slow attempts look like one slow send.", "refs": ["core-1"]}],
    "questions": [{"q": "Why retry at all?", "a": "Blips are common and harmless to repeat."}],
}


def changes():
    return copy.deepcopy(CHANGES)


def tour():
    return copy.deepcopy(TOUR)


def messages(problems, level="error"):
    return [f"{p.where}: {p.message}" for p in problems if p.level == level]
