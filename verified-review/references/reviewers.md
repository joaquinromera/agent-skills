# The three reviews

Three reviewers look at the change from different angles, because each one misses different
things. The built-in code-review is broad. Codex is adversarial and has different blind spots.
The deep dives spend their time only where a diff-level read can't judge correctness. Start all
three in one message so they run at the same time.

## Contents

- First pass: the built-in code-review
- Codex adversarial review
- Triage: finding the hard spots
- Deep-dive brief

## First pass: the built-in code-review

Run it in a `general-purpose` subagent with the profile's `first-pass` model and effort. That keeps its instructions and
output out of your context, and lets it run alongside the others.

```
Run the first-pass review for a verified review. You report findings; you don't fix or post anything.

Repository: <repo_path>. Run gh only from inside it: the user's gh wrapper refuses other directories.
The change: <PR #n (url) | branch <name>>, base <base_ref>, merge-base <merge_base>, head <head_sha>.
A detached checkout of head is at <worktree>; don't edit it.

1. cd <repo_path>, then invoke the Skill tool with skill "code-review" and args "high <PR number,
   or branch name>". Don't pass --fix or --comment. If it asks for a base, use <base_ref>.
2. Let it finish. If it reports findings with a tool, also keep them for step 3.
3. Write every finding it reported to <F>/raw/code-review.json in the format in
   <skill>/references/review-format.md ("raw/code-review.json"). Include them all, even ones you
   doubt: validators judge them later. If the skill failed, write status "failed" and the reason.
4. Reply with one line: the number of findings, or why it failed.
```

## Codex adversarial review

```bash
python3 $S/codex_review.py $F --model "<the profile's codex model>" --focus "<goal in one sentence>. Weigh: <hard spots, comma-separated>."
```

Skip this when the user chose `Skip Codex`. Otherwise run it with Bash
`run_in_background: true`. It takes minutes, and you're notified when it exits.
The script runs the codex plugin's adversarial review on the review's worktree against the
merge-base, and always writes `raw/codex.json`:

- `status: "ok"`: findings are in `payload.result.findings`, each with `severity`, `title`,
  `body`, `file`, `line_start`, `line_end`, `confidence` and `recommendation`. Its verdict and
  summary are in `payload.result`.
- `status: "failed"`: `note` says why. When Codex isn't installed or logged in, the note names
  the fix (`/codex:setup`, `!codex login`). Don't try to fix auth yourself. Record Codex as a
  failed reviewer, carry on, and tell the user at the end.

Codex is optional: whatever happens to it, the review continues. Running out of quota, a
timeout (the script gives up after 30 minutes), a crash or a missing `raw/codex.json` all mean
the same thing: record Codex as `failed` with a note saying what happened, don't retry it, and
go on with the other reviewers' findings.

Codex's `confidence` is its own opinion. It doesn't replace validation.

## Triage: finding the hard spots

While the first pass and Codex run, read `diff.patch` in full and decide where a deep dive pays
off. A spot is hard when its correctness can't be judged from the hunk: you need to hold several
places, several timelines or several states in mind at once. Typical signs:

- **Concurrency and threading.** Shared mutable state, locks, atomics, goroutines, channels,
  async/await, thread pools, callbacks, event loops, signal handlers.
- **Transactions and the database.** Isolation levels, `SELECT … FOR UPDATE`, upserts, unique
  constraints doing the real work, read-modify-write across statements, migrations that run while
  old code still serves traffic.
- **Retries and delivery.** At-least-once queues, webhooks, idempotency keys, outbox patterns,
  compensation, partial failure halfway through a multi-step operation.
- **Long call flows.** Behaviour that depends on code several hops away, in other modules or
  services: dependency injection, middleware order, config wiring, event handlers, generated or
  meta-programmed code.
- **State machines and lifecycles.** Status fields, allowed transitions, cleanup and
  cancellation paths.
- **Money, units and time.** Decimal precision and rounding, currencies, unit conversions, time
  zones, DST, clock skew, ordering by timestamp.
- **Trust boundaries.** Authorisation checks, tenant isolation, input that crosses from outside,
  secrets.
- **Caches.** Invalidation, TTLs, stale reads after writes.

Use judgment beyond the list. Anything where a confident reviewer could be quietly wrong
qualifies.

Group related hunks into one spot, so there's one deep dive per concern rather than one per file.
Most changes have zero to four spots. A small, local change may have none: then say so in
`reviewers` (no deep-dive entries) and in the summary. Name the spots `D1`, `D2`, and so on.

## Deep-dive brief

One `general-purpose` agent per spot, with the profile's `deep-dive` model and effort:

```
Deep dive into one hard part of a change, as part of a verified review. This spot was chosen
because its correctness can't be judged from the diff alone. Take the time to trace it fully.

The change: <goal in 1-2 sentences>. Repository: <repo_path>.
Read the new code in <worktree> (detached at head <head_sha>; don't edit it). Read the old code
with `git -C <repo_path> show <merge_base>:<path>`. Diff: <F>/diff.patch. Context: <F>/context.md.

Spot <D#>: <area>
Code: <files, functions, hunks>
Why it's hard: <one or two sentences>
Questions: <the specific things to establish>

How:
- Follow the whole path, including code the diff doesn't touch: callers, callees, config, schema,
  other modules and services, framework and library semantics. Check docs when behaviour depends
  on a library.
- Concurrency: list the shared state, who reads and writes it, and what protects it (lock,
  transaction and isolation level, atomic, single consumer). Build concrete interleavings that
  would break an invariant, and check each against what actually protects the state.
- Long flows: write the call chain down hop by hop, with file:line for each hop.
- Compare with the merge-base to tell what this change introduced from what was already there.
  Report pre-existing problems too, labelled as such.
- Don't edit any checkout. Read-only commands only (git, grep, reading files, docs).

Write <F>/raw/deep-<D#>.json in the format in <skill>/references/review-format.md
("raw/deep-<D#>.json"):
- findings: problems you believe exist, with locations and pointers (file:line hops, commands
  that show it). Validators will prove or refute them, so pointers are enough.
- examined: parts you checked and found sound. These are claims too, and nobody re-checks them,
  so give each full evidence and logic: code quotes copied exactly from the cited lines, and
  steps that cite them.
- Diagrams help the reader with flows, interleavings and state: write Mermaid to
  <F>/diagrams/<D#>-<name>.mmd and read <skill>/references/diagrams.md first.

Reply with one line: the number of findings and of areas found sound.
```
