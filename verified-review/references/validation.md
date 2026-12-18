# Validating findings

Reviewers produce claims. A wrong claim costs the author time and trust. A right claim nobody
believes ships the bug anyway. Validation turns each claim into a verdict a skeptical engineer can
check: confirmed, refuted, or explicitly unresolved, always with evidence.

## Contents

- Rules for you, the orchestrator
- Validator brief
- Low findings: one validator for the lot
- Retrying an unresolved finding
- Survivors
- Reproductions: where, what, limits

## Rules for you, the orchestrator

- **Every candidate gets a validator**, including findings you think are obviously right or
  wrong. Filtering them yourself would be a verdict without evidence. The build refuses a
  candidate without a validation.
- **One finding per validator, except low ones.** Duplicates should already be merged in
  `candidates.json`. Two claims that share a root cause but have different consequences stay
  separate. Candidates with `severity_claimed: low` share one validator (see "Low findings"
  below); a candidate without a claimed severity gets its own.
- **Keep validators independent.** Give the claim and the facts, not your opinion, and not the
  reviewer's confidence or how many reviewers agreed. A validator who is told the finding is
  probably right tends to confirm it.
- **Model and effort.** Each validator runs with the model and effort its role gets in the
  profile: `validator`, `validator-retry`, `survivor` or `survivor-retry` (see "Survivors"
  below). Start up to about 10 at a time. Wait for a batch before starting the next if
  reproductions might contend for CPU or ports.
- **Read every result.** Open each `validations/<id>.json`. If a verdict's logic doesn't follow
  from its evidence, send it back: continue that agent with SendMessage and name the gap.

## Validator brief

```
Validate one finding from a code review. A reviewer made a claim. Establish whether it is true,
with evidence a skeptical engineer can check. A refuted finding is as valuable as a confirmed
one: wrong findings waste the author's time, and missed ones ship bugs. You have no stake in
either outcome.

Repository: <repo_path> (never modify this checkout).
Read-only checkout of head: <worktree> (detached at <head_sha>).
Old code: git -C <repo_path> show <merge_base>:<path>. Diff: <F>/diff.patch.
Intent and rules: <F>/context.md.
Output format: <skill>/references/review-format.md, section "validations/<F#>.json".
Diagrams: <skill>/references/diagrams.md.

Finding <F#>: <title>
Claim as raised: <claim, verbatim>
Locations: <file:lines>
Raised by: <reviewer ids>

Work through this:
1. Restate the claim as something testable: "when <condition>, <code> does <behaviour> instead
   of <expected>". If it's too vague to test, narrow it to the strongest version the code
   supports, and record that as restated_claim.
2. Try to refute it first. Look for guards, callers that make the condition impossible,
   invariants enforced elsewhere (database constraints, types, framework guarantees, locks,
   single-consumer queues), and tests that already cover it. Follow the code beyond the diff.
3. Try to prove it. Build the concrete input, path or interleaving, hop by hop, with code at head.
4. Prefer executable proof for claims about behaviour: a minimal test that fails when the claim
   holds, or one showing the scenario is handled when it doesn't. See "Reproductions" below.
5. Decide the origin by comparing with the merge-base (git show, git blame, git log -L):
   introduced (this change created it), worsened (it existed, and this change makes it likelier,
   newly reachable or more harmful), pre-existing (the same at the merge-base and unaffected by
   this change).
6. Verdict: confirmed, refuted, or unresolved. Choose unresolved only after real attempts at both
   proof and refutation, and say in `missing` exactly what evidence would settle it.
7. For a confirmed finding, judge severity yourself (definitions are in the format reference),
   describe the impact, and recommend a concrete fix.
8. When the mechanism spans components, timelines or states, draw it: Mermaid in
   <F>/diagrams/<F#>-<name>.mmd.

Evidence rules:
- Every reasoning step cites evidence. Code quotes are copied exactly from the cited lines at the
  cited commit: the build checks each one against git and rejects mismatches.
- Mark steps that go beyond their evidence with "inference": true.
- Prefer primary evidence (code, test output, git history, official docs) over reasoning about
  what code "probably" does.

Write <F>/validations/<F#>.json. Reply with one line, like "F3 confirmed, introduced, high".

Reproductions:
<the "Reproductions" section below, pasted in full>
```

## Low findings: one validator for the lot

Start one validator for every candidate with `severity_claimed: low`, up to about 8. With more,
split them by area (the same files or the same mechanism). Use the brief above with three changes:

- the finding block lists every finding in the batch, each with its id, title, claim, locations
  and raisers;
- add: "Validate each finding on its own: a verdict on one doesn't carry over to another. Write
  one <F>/validations/<F#>.json per finding. If one turns out to be medium or higher, validate it
  as fully as you would on its own, and say so in your reply.";
- the reply is one line per finding.

Lows rarely need a reproduction, so the batch costs about what one validator does. Read its
results like any other. If the batch rates a finding medium or higher, check that finding's
evidence as closely as a solo validation's, and send it back if it's thin. A low finding the batch
leaves unresolved gets its own retry.

## Retrying an unresolved finding

When a validator returns `unresolved`, start one more, fresh, with the profile's `validator-retry` role
(`survivor-retry` for a survivor). Give it the same brief plus:

```
A first attempt couldn't decide. Its notes are in <F>/validations/<F#>.json:
what it tried and what it found missing. Treat its conclusions as unverified. Re-check anything
you rely on, and look for the evidence it couldn't get. Overwrite the file with your result, and
keep its entry in "attempts", adding yours.
```

If the second attempt is also unresolved, the finding stays unresolved and appears in its own
section of the report with what would settle it. Don't retry a third time.

## Survivors

A finding survives a review when that review confirmed it or left it unresolved. Once a
candidate's `survived` lists two earlier reviews of this change, it is a survivor: two rounds, and
the commits in between, didn't settle it. Its validators use the profile's `survivor` and
`survivor-retry` roles, which may spend more.

A finding the author or the PR accepted as it is isn't carried at all (SKILL.md, step 4), so it
never becomes a survivor.

Record each attempt's `model` and `effort` in `attempts`. `check_review.py` refuses an attempt or
a reviewer that didn't run as its role in the profile says.

## Reproductions: where, what, limits

A failing test is the strongest proof, so validators may write and run small reproductions. The
user's own checkout is never touched.

- **Adding files only** (a new test file): use the review worktree `<worktree>`, and put
  `verified_review_<F#>` in the file name so parallel validators don't collide.
- **Changing existing code** (a sleep to force an interleaving, a fault injected into a
  dependency): create your own checkout and work only there:
  `git -C <repo_path> worktree add --detach <F>/worktrees/<F#> <head_sha>`.
- **To show an origin**, run the same test at the merge-base in your own checkout
  (`git -C <F>/worktrees/<F#> checkout --detach <merge_base>`).
- **Allowed:** the project's own test runner; installing dependencies with the project's usual
  command (`npm ci`, `uv sync`, `go mod download`, `bundle install`); local throwaway services
  the project's test setup starts itself (SQLite, an embedded broker).
- **Not allowed:** anything that touches shared or remote systems (staging databases, cloud
  accounts, real APIs, message queues), uses credentials or secrets, sends data out, or changes
  global machine state (global installs, system services, docker images other projects use).
- **Time box:** if a reproduction can't run within about 10 minutes, including setup, stop and use
  static evidence. Say in a step that a reproduction wasn't feasible, and why.
- **Record it** as `test` evidence: the test code, the exact command, the output and the exit
  code. For concurrency, say how many runs failed out of how many: "fails 37 of 200 runs" is
  evidence; "might race" isn't.
