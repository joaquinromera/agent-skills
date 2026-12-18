# Review folder formats

Every agent writes JSON into the review folder (`$F`). `build_report.py` assembles it, checks it
and renders the page. This file is the contract. Give its path to every subagent that writes JSON.

## Contents

- Folder layout
- Evidence and reasoning steps (shared by everything below)
- `raw/code-review.json`, `raw/deep-<D#>.json`, `raw/sources.json`
- `candidates.json`
- `validations/<F#>.json`
- `assessment.json`
- What the checks enforce

## Folder layout

| Path | Written by | Holds |
|---|---|---|
| `target.json`, `diff.patch` | `prepare_target.py` | commits, changed files, the diff from merge-base to head |
| `worktree/` | `prepare_target.py` | detached checkout of head; read-only for everyone |
| `context.md` | context subagent | intent, criteria, epic, links, docs, in prose |
| `raw/sources.json` | context subagent | sources it read or couldn't read |
| `raw/codex.json` | `codex_review.py` | Codex's payload, or the failure |
| `raw/code-review.json` | code-review subagent | first-pass findings |
| `raw/deep-<D#>.json` | deep-dive subagents | findings and areas found sound |
| `candidates.json` | you | merged findings to validate |
| `validations/<F#>.json` | validators | one validated finding each |
| `diagrams/*.mmd` | validators, deep dives | Mermaid sources |
| `worktrees/<F#>/` | validators | scratch checkouts for reproductions |
| `assessment.json` | you | verdict, goal, criteria, your sources, reviewers |
| `review.json`, `index.html` | `build_report.py` | the assembled review and the page |

## Evidence and reasoning steps

A claim is a list of `evidence` items plus reasoning steps that cite them by id.

```json
"evidence": [
  {"id": "E1", "kind": "code", "file": "app/settle.py", "lines": [12, 18], "at": "head",
   "quote": "pay(transfer)\ntransfer.done = True", "note": "pay happens before the flag"},
  {"id": "E2", "kind": "command", "command": "git blame -L 12,18 HEAD -- app/settle.py",
   "output": "a1b2c3d4 (Ana 2026-10-02 12) pay(transfer)", "exit_code": 0},
  {"id": "E3", "kind": "test", "file": "tests/test_verified_review_F1.py",
   "code": "def test_settle_twice_pays_once(): ...", "command": "pytest tests/test_verified_review_F1.py -q",
   "output": "1 failed ... assert 2 == 1", "exit_code": 1, "note": "fails at head, passes at merge-base"},
  {"id": "E4", "kind": "doc", "source": "https://docs.celeryq.dev/en/stable/userguide/tasks.html",
   "quote": "the task may be executed more than once"}
],
"logic": [
  {"text": "`settle()` pays before it sets `done`, with no lock.", "cites": ["E1"]},
  {"text": "Celery redelivers on worker loss, so `settle()` can run twice for one transfer.", "cites": ["E4"]},
  {"text": "Running it twice pays twice.", "cites": ["E3"]}
]
```

- **code**: `file`, `lines` (`[first, last]`, 1-based, inclusive), `quote`, optional `at`. `at` is
  `head` (default), `merge-base`, `base` or a commit SHA. The quote is copied from those lines;
  indentation and blank lines don't matter, but every other character does. The page shows the
  real lines from git and highlights the quoted ones. Keep ranges tight: up to about 25 lines.
- **command**: what you ran and its output, trimmed to the part that matters. Use it for `git
  blame`, `git log -L`, `git grep`, query plans and searches. An empty output is valid evidence
  of absence, so say what an empty result means in `note`.
- **test**: a reproduction you wrote and ran, with its code, command and output.
- **doc**: a quote from a URL, or from a file in the repo (`source` is the path; `at` applies).
- `note` is optional on every kind. Use it to say what the item shows.

Reasoning steps:

- Each step is one statement and cites at least one evidence id from the same claim.
- Mark a step `"inference": true` when it goes beyond what the cited evidence shows directly,
  for example "the queue redelivers, so two workers can hold the same transfer". Mark it honestly:
  the reader weighs inferences differently.
- Formatting in text fields: `code`, **bold**, [label](https://url), blank lines between
  paragraphs, `- ` lists. `F12` becomes a link to that finding.

## `raw/code-review.json`

```json
{"status": "ok", "findings": [
  {"title": "...", "file": "app/settle.py", "line": 14, "summary": "...", "failure_scenario": "...",
   "category": "correctness"}
]}
```

On failure: `{"status": "failed", "note": "why", "findings": []}`.

## `raw/deep-<D#>.json`

```json
{"spot": {"id": "D1", "area": "Settlement retries and concurrency",
          "why": "Correctness depends on queue delivery guarantees outside the diff."},
 "findings": [
   {"title": "...", "claim": "...", "locations": [{"file": "...", "lines": [12, 18]}],
    "impact": "...", "severity_claimed": "high", "pointers": "file:line hops, commands that show it"}
 ],
 "examined": [
   {"title": "Lock ordering in TransferService", "conclusion": "Sound: both paths take account locks in id order.",
    "evidence": [...], "logic": [...], "diagrams": [{"source": "@diagrams/D1-locks.mmd", "caption": "..."}]}
 ]}
```

`findings` are leads for validators, so pointers are enough. `examined` entries are claims that
something is sound. Nobody validates them later, so they need full evidence and logic now, and the
build checks them like findings.

## `raw/sources.json`

```json
[{"kind": "link", "title": "Settlement design", "ref": "https://notion.so/...", "status": "unreadable",
  "note": "Needs a Notion login; no connector available."},
 {"kind": "repo-doc", "title": "Architecture", "ref": "docs/architecture.md", "status": "read",
  "note": "Settlement must be idempotent (section 3)."}]
```

`kind` is one of `pr`, `issue`, `epic`, `project`, `milestone`, `link`, `repo-doc`,
`public-doc` or `other`. `note` says what the source told us, or why it couldn't be read.

## `candidates.json`

```json
[{"id": "F1", "title": "...", "claim": "...", "locations": [{"file": "...", "lines": [12, 18]}],
  "raised_by": ["codex", "D1"], "severity_claimed": "high", "spot": "D1",
  "notes": "Codex finding 2 and D1 finding 1 describe the same race."},
 {"id": "F2", "title": "...", "claim": "...", "locations": [{"file": "...", "lines": [40, 44]}],
  "raised_by": ["previous-review"], "severity_claimed": "medium", "survived": ["55aa12f0c1", "9c03e1b7d2"]}]
```

`survived` belongs to `previous-review` candidates. It lists the folders (the reviewed heads) of
every earlier review of this change that confirmed the finding or left it unresolved, oldest
first. With two or more, the finding is a survivor (`references/validation.md`). The build checks
each entry is an earlier review folder next to this one.

`raised_by` uses reviewer ids: `code-review`, `codex`, `D1`… (deep dives), `intent-check` (your
own gaps against the PR, issue or epic) and `previous-review` (a finding from an earlier run).

## `validations/<F#>.json`

```json
{"id": "F1", "title": "Two workers can settle the same transfer", "severity": "high",
 "verdict": "confirmed", "origin": "introduced",
 "raised_by": ["codex", "D1"],
 "claim": "the claim as the reviewer raised it",
 "restated_claim": "optional: the narrower version that actually holds",
 "locations": [{"file": "app/settle.py", "lines": [12, 18]}],
 "impact": "who or what is hurt, how badly, how likely",
 "evidence": [...],
 "logic": [...],
 "origin_logic": [{"text": "At the merge-base settle() held a row lock.", "cites": ["E5"]}],
 "diagrams": [{"source": "@diagrams/F1-interleaving.mmd", "caption": "Worker B pays before A sets done."}],
 "recommendation": "concrete change that fixes it",
 "missing": "for unresolved: the evidence that would settle it",
 "attempts": [{"model": "sonnet", "effort": "high", "verdict": "unresolved"},
              {"model": "opus", "effort": "high", "verdict": "confirmed"}]}
```

- `verdict`: `confirmed`, `refuted` or `unresolved`.
- `origin`: `introduced` (this change created it), `worsened` (it existed, and this change makes
  it likelier, reachable from a new path or more harmful), `pre-existing` (it's the same at the
  merge-base and this change doesn't affect it), `unknown` (only for unresolved). A refuted
  finding has no origin.
- `severity`: `critical` (data loss or corruption, money moved wrongly, security breach or
  outage, likely in normal use), `high` (wrong behaviour users or operators will realistically
  hit), `medium` (edge cases, degraded behaviour, real but limited impact), `low` (minor or
  unlikely, but still wrong). For a refuted finding, keep the severity the reviewer claimed.
- `attempts`: one entry per validator that worked on the finding, in order, with the `model` and
  `effort` it ran on (leave out what the profile doesn't set) and its `verdict`.
- `logic` proves the verdict: why it holds, why it doesn't, or what was established.
- `origin_logic` proves the origin. Required whenever origin isn't `unknown`.
- `locations` must exist at their commit (`at` works here too).

## `assessment.json`

```json
{"profile": "balanced",
 "pr": {"number": 412, "title": "...", "url": "https://github.com/o/r/pull/412"},
 "verdict": "ship-after-fixes",
 "summary": "Two or three short paragraphs: the verdict and why, citing finding ids.",
 "goal": "what the change is meant to achieve, from the PR, issue and epic",
 "goal_met": "partly",
 "goal_notes": "where it falls short or overreaches, citing finding ids and sources",
 "criteria": [
   {"text": "Settling twice pays once", "source": "issue #7", "status": "missing", "finding": "F1",
    "evidence": [...]},
   {"text": "Retries are logged", "source": "issue #7", "status": "unclear",
    "note": "Logging config lives in the infra repo, which wasn't readable."}
 ],
 "sources": [{"kind": "pr", "title": "PR #412", "ref": "https://...", "status": "read", "note": "..."}],
 "reviewers": [
   {"id": "code-review", "kind": "code-review", "status": "ok", "effort": "high", "found": 3},
   {"id": "codex", "kind": "codex", "status": "failed", "model": "gpt-6.2-astra", "note": "Not logged in: run /codex:setup"},
   {"id": "D1", "kind": "deep-dive", "status": "ok", "effort": "high", "found": 1, "focus": "settlement races"}
 ]}
```

- `profile`: the profile the run used. Required. Each `code-review`, `codex` and `deep-dive`
  reviewer records the `model` and `effort` it ran on.
- `verdict`: `ship`, `ship-after-fixes` or `do-not-ship`. `goal_met`: `yes`, `partly`, `no` or
  `unclear`.
- `criteria[].status`: `met`, `partly`, `missing` or `unclear`. All but `unclear` need evidence.
  `partly` and `missing` name the validated finding for the gap in `finding`. `unclear` needs a
  `note`.
- `sources` lists what you read yourself (PR, issues, epic). The context subagent's list in
  `raw/sources.json` is added to it.
- `reviewers` lists every reviewer that was meant to run, including those that failed or were
  skipped, each with a `note` saying why.

## What the checks enforce

`build_report.py` refuses to build, and `check_review.py` reports, when:

- a candidate has no `validations/<id>.json`;
- a code quote isn't in the cited lines at the cited commit, or a cited file or range doesn't
  exist;
- a reasoning step cites nothing or cites an id that isn't in the evidence;
- a confirmed finding lacks impact, recommendation, origin or origin proof, or an unresolved
  one lacks `missing`;
- an area found sound has no evidence or logic;
- the verdict is `ship` while a confirmed critical or high finding is introduced or worsened;
- an unreadable source has no note, or `code-review` or `codex` is missing from `reviewers`;
- a referenced diagram file doesn't exist, or a diagram doesn't start with a Mermaid type.

Warnings (evidence nobody cites, a gap criterion without a finding, unknown `raised_by`) don't
block the build, but fix them unless there's a reason not to.
