# tour.json format

`tour.json` sits in the walkthrough folder next to `changes.json`. `build_site.py` checks it against
the collected change and turns it into `index.html`. All prose fields are Markdown unless noted.

## Contents

- Top level
- Steps
- Code references
- Diagrams
- Criteria, traceability, risks, questions
- Includes, cross-links and glossary hints
- What the build checks
- A compact example

## Top level

| Key | Needed | Holds |
|---|---|---|
| `meta.title` | yes | The change as a person would name it: "Retry transient bank errors". Plain text. |
| `meta.issue`, `meta.pr` | no | `{"number": 42, "title": "...", "url": "..."}` |
| `meta.sources` | no | What you actually read: any of `diff`, `issue`, `pr`, `session`. |
| `summary.one_liner` | yes | One sentence on what is different afterwards, for users or callers. Plain text. |
| `summary.problem` | yes | What was wrong or missing, for whom, and how we know. |
| `summary.solution` | yes | The approach in one paragraph, naming the main pieces. |
| `summary.story` | no | How it was built, from the session: request, plan, dead ends. |
| `context.intro` | yes | The system before the change, for someone who has never seen it. |
| `context.glossary` | no | `[{"term": "...", "definition": "..."}]` |
| `context.diagrams` | no | The old world. Use single-source diagrams (`"diagram"`). |
| `goal.text` | no | Constraints and non-goals. |
| `goal.criteria` | warned | `[{"id": "AC1", "text": "...", "source": "issue"}]`; source is `issue`, `pr`, `session` or `inferred`. |
| `big_picture.text` | no | The change seen from far away. |
| `big_picture.diagrams` | warned | Module-level before/after pairs, plus a sequence pair when runtime behaviour changes. |
| `core` | yes | Steps that implement the goal, in reading order. |
| `supporting` | no | Steps the core needed, plus unrelated changes. The page groups them by kind. |
| `verification` | warned | `{"text": "...", "how_to_run": "make test", "traceability": [...]}` |
| `risks` | warned | `[{"title", "kind", "severity", "text", "refs"}]` |
| `questions` | no | Self-check about the whole change: `[{"q": "...", "a": "..."}]` |

"warned" means the build runs without it but warns, because the reader expects it.

## Steps

Core and supporting steps share one shape:

```json
{
  "id": "core-2",
  "kind": "core",
  "title": "Retry a call while its error is transient",
  "why": "One or two sentences: what this step achieves and why the change needs it.",
  "explanation": "How it works now, in short paragraphs. Required.",
  "builds_on": ["core-1"],
  "needed_by": ["core-3"],
  "diagrams": [],
  "code": [],
  "session": "What the implementation session says about this step (optional).",
  "checks": [{"q": "A question the reader should be able to answer", "a": "The answer, grounded in the code"}]
}
```

- `id`: lowercase letters, digits and dashes; unique; not a chapter name (`overview`, `context`,
  `goal`, `glance`, `verification`, `risks`, `self-check`, `inventory`). Use `core-1`… for core steps
  and the kind for supporting ones (`plumbing-1`, `tests-1`).
- `kind`: core steps may leave it out. Supporting steps need one of `enabling-refactor`, `plumbing`,
  `data-model`, `config`, `tests`, `docs`, `mechanical`, `unrelated`.
- `builds_on`: earlier steps this one needs in mind. The tour map draws these; without it, core
  steps chain in order.
- `needed_by`: for supporting steps, the steps they serve. The build warns when an
  enabling-refactor, plumbing, data-model, config or tests step lacks it.

## Code references

```json
{"file": "payouts/transfers.py", "hunks": [1], "lines": [22, 23],
 "caption": "Shown above the code.",
 "notes": [{"line": 23, "text": "Shown under that line."}, {"line": 19, "side": "old", "text": "On a deleted line."}]}
```

- `file`: a path exactly as listed in `index.md`. On its own, it means the whole file. This is the
  only way to cover binary or mode-only files.
- `hunks`: hunk numbers from `index.md`. Leave it out to mean all of them.
- `lines`: one new-side range `[first, last]` inside those hunks. A deleted line counts as sitting at
  the new line that follows it, so a range around a replacement also shows what it replaced. Use
  ranges to split a hunk that mixes kinds. Use several refs for several ranges.
- `notes`: comments pinned under one line. `line` is a new-side number, or old-side with
  `"side": "old"`. That line must be inside what the ref shows.
- The same lines may appear in more than one step. Coverage only needs each changed line shown
  somewhere.

## Diagrams

```json
{"title": "submit() with retries", "kind": "sequence",
 "before": "@diagrams/submit-before.mmd", "after": "@diagrams/submit-after.mmd",
 "caption": "What to notice: the bank call now sits in a loop."}
```

- `kind` is one of `module`, `class`, `sequence`, `flow`, `state`, `er`, `data-flow`, `other`.
- Give `before` and `after` for a change. If something is new, give only `after`; the page says
  "nothing like it before". If something is removed, give only `before`. For unchanged context, give
  only `diagram`.
- `caption` tells the reader what to look at.
- Highlight syntax is in `diagrams.md`.

## Criteria, traceability, risks, questions

```json
"verification": {
  "text": "How the change is proven, and what the tests can't show.",
  "how_to_run": "python -m unittest discover -s tests",
  "traceability": [
    {"criterion": "AC1", "implemented_in": ["core-1", "core-2"],
     "tests": ["tests/test_retry.py::test_retries_transient_errors"],
     "status": "partial", "note": "429 and 502 aren't exercised."}
  ]
},
"risks": [
  {"title": "submit() can block for 30 s", "kind": "risk", "severity": "medium",
   "text": "Concrete scenario, consequence, what to check.", "refs": ["core-2"]}
]
```

- `status` is one of `covered`, `partial`, `untested`, `missing` (not implemented). Every criterion
  should have a row.
- Risk `kind` is one of `risk`, `edge-case`, `trade-off`, `alternative` (an approach not taken) or
  `question` (an open point for the author or a reviewer). `severity` is `high`, `medium` or `low`.

## Includes, cross-links and glossary hints

- **Includes.** Any string of the form `"@diagrams/x.mmd"` or `"@notes/x.md"` is replaced by that
  file's text, resolved inside the walkthrough folder. Use includes for every Mermaid source, so you
  don't have to escape it as JSON.
- **Cross-links.** `[[core-2]]` in Markdown becomes a link labelled "Core 2: <title>".
- **Glossary hints.** `{{idempotency key}}` becomes the term with its glossary definition on hover.
  The text must match a glossary term exactly.

## What the build checks

**Errors** (no page is built):

- Required fields are missing.
- A step has a bad kind or id.
- A link doesn't resolve: `builds_on`, `needed_by`, `implemented_in`, risk `refs`, traceability
  criteria.
- A ref names an unknown file or hunk, or has a bad range.
- A note sits outside what its ref shows.
- A diagram has no source, or doesn't start with a Mermaid type.
- **Any changed line that no step shows.** The message names the file, the hunk and the lines.

**Warnings**:

- There is no before/after pair anywhere.
- A core step has no diagram.
- A step points at no code.
- A supporting step has no `needed_by`.
- There are no criteria, or a criterion has no traceability row.
- There are fewer questions than core steps.
- There are no risks.

## A compact example

```json
{
  "meta": {"title": "Retry transient bank errors", "issue": {"number": 42, "url": "https://github.com/acme/payouts/issues/42"}, "sources": ["diff", "issue"]},
  "summary": {
    "one_liner": "A payout that hits a timeout or a 5xx gateway error is retried up to 3 times instead of failing at once.",
    "problem": "One failed bank call marked a transfer `FAILED`; ops resubmitted about 2% of payouts by hand.",
    "solution": "Errors say whether they are worth retrying (`is_transient`), and `submit()` sends through a new `call_with_retry()` loop."
  },
  "context": {
    "intro": "`TransferService.submit()` validates a transfer, calls `BankClient.post_transfer()` once and saves the result.",
    "glossary": [{"term": "idempotency key", "definition": "A value the bank uses to recognise a repeated request."}],
    "diagrams": [{"title": "submit() today", "kind": "sequence", "diagram": "@diagrams/context-submit.mmd"}]
  },
  "goal": {"criteria": [{"id": "AC1", "text": "Timeouts, 429 and 5xx gateway errors are retried.", "source": "issue"}]},
  "big_picture": {"diagrams": [{"title": "Modules", "kind": "module", "before": "@diagrams/modules-before.mmd", "after": "@diagrams/modules-after.mmd"}]},
  "core": [{
    "id": "core-1", "title": "Retry while the error is transient",
    "why": "This is what the issue asks for.",
    "explanation": "`call_with_retry()` runs the call up to `max_attempts` times; see [[plumbing-1]] for where the limit comes from.",
    "diagrams": [{"title": "The loop", "kind": "flow", "after": "@diagrams/loop.mmd"}],
    "code": [{"file": "payouts/retry.py"}, {"file": "payouts/transfers.py", "lines": [22, 23]}],
    "checks": [{"q": "Why is sending twice safe?", "a": "Every attempt repeats the {{idempotency key}}."}]
  }],
  "supporting": [{
    "id": "plumbing-1", "kind": "plumbing", "title": "Carry the limit from settings", "needed_by": ["core-1"],
    "explanation": "`Settings` reads `PAYOUTS_BANK_MAX_ATTEMPTS`; `build_service()` passes it on.",
    "code": [{"file": "payouts/config.py"}, {"file": "payouts/transfers.py", "lines": [13, 16]}]
  }],
  "verification": {"how_to_run": "python -m unittest", "traceability": [{"criterion": "AC1", "implemented_in": ["core-1"], "tests": ["tests/test_retry.py::test_retries"], "status": "covered"}]},
  "risks": [{"title": "A timeout after the bank already paid", "kind": "edge-case", "severity": "medium", "text": "Safe only if the bank deduplicates on the idempotency key.", "refs": ["core-1"]}],
  "questions": [{"q": "What does this change do, in one sentence?", "a": "..."}]
}
```
