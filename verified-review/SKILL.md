---
name: verified-review
description: >
  Thorough code review of a PR or branch in which every finding is validated by an independent
  subagent and comes back confirmed or refuted with evidence: code at exact commits, reproduction
  tests, git history, docs. It reads the PR description, every link in it, linked issues and their
  epic or project, the repo's docs and public docs for intent; runs the built-in code-review, an
  optional Codex adversarial review, and deep dives into the hard parts (concurrency, threading,
  transactions, retries, long call flows across modules); separates problems the change
  introduces from pre-existing ones; and writes a local HTML report with diagrams and the
  reasoning behind each verdict. Use it whenever someone wants a deep, rigorous, evidence-backed,
  "prove it" or second-opinion review of a PR or branch, wants Claude and Codex to review
  together, asks whether a PR is safe to merge and wants proof, or types /verified-review. Not for
  a quick review (code-review) or for learning what a change does (retrace-the-change). Takes
  `--profile deep|balanced|cheap` to trade cost for depth.
---

# Verified review

Review findings are claims, and unchecked claims cost twice: false alarms waste the author's
time, and real bugs nobody believes still ship. This skill collects claims from three reviewers,
then has an independent validator prove or disprove each one. The report contains only what
survived that, with the evidence and the reasoning on the page.

The run is review-only. It never edits the user's checkout, never commits or pushes, and never
posts to the PR. Reproductions run in throwaway git worktrees, which end up in the Trash.

`$S` below is this skill's `scripts/` folder. `<skill>` is this skill's folder; subagent briefs
point at files in it. `$F` is the review folder.

## What you produce

`~/.claude/reviews/<repo>/<pr-or-branch>/<head-sha>/index.html`, a local page that opens in the
browser. Mermaid loads from a CDN to draw diagrams; everything else stays on this machine. The page
has:

- the verdict (ship, ship after fixes, don't ship);
- the goal, and whether the change meets it and each acceptance criterion;
- a map of the changed files coloured by their findings;
- findings grouped as introduced (or worsened), pre-existing, unresolved and refuted, each with
  the claim, the proof steps, the evidence (real code from git, commands, tests, docs), the
  origin and diagrams;
- coverage: which reviewers ran, what the deep dives found sound and why;
- every source read, and every one that couldn't be.

A sidebar links every finding, hard spot and section. The page shows one chapter at a time, with
previous and next links and the arrow keys; "One page" in the top bar shows everything at once,
and the browser remembers the choice.

## Workflow

Arguments: a PR number or URL, or a branch (default: the current branch), plus optional
`--base REF`, `--profile NAME` and focus text. Focus text goes to every reviewer.

### Profiles

`<skill>/profiles.json` says which model and effort each subagent role runs on: `context`,
`first-pass`, `deep-dive`, `validator`, `validator-retry`, `survivor`, `survivor-retry`, plus
`codex`, the model `codex_review.py` gets with `--model`. Read it
once at the start. If the user named a profile, use it. Otherwise ask with AskUserQuestion
before pinning the target: one single-select question, one option per profile, the profile's
name as the label and its `about` as the description, in the file's order. Don't ask about
individual models or efforts: the profile answers that. Say in one line which profile the run
uses.

Then ask, with AskUserQuestion, whether to run the Codex adversarial review: one single-select
question, options `Run Codex` and `Skip Codex`. If the user already said so in the request, don't
ask. When skipped, don't start `codex_review.py`; record Codex in `reviewers` as `skipped` with
the note "Skipped by the user".

Start each subagent with exactly its role's `model` and `effort`; a key the role leaves out means
no override. Record the profile in `assessment.json` and what each agent ran on in `reviewers`
and `attempts`: the build refuses a mismatch. To change a budget, edit `profiles.json`, not this
file.

### 1. Pin the target

Run `gh` from inside the repository: the user's `gh` wrapper picks the account by directory and
refuses to run outside `~/Dev/...`. If you're not in the repo and got a PR URL, find the local
clone, for example under `~/Dev`, by matching `git remote get-url origin`. If there isn't one,
ask.

- **PR.** Run `gh pr view <n> --json number,title,url,baseRefName,headRefOid,mergeCommit,state`.
  Then `git fetch origin <baseRefName>`, and `git fetch origin pull/<n>/head` if
  `git cat-file -e <headRefOid>` fails. Prepare with
  `--base origin/<baseRefName> --head <headRefOid> --label pr-<n>`. For a merged PR, use
  `--base <mergeCommit>^1 --head <mergeCommit>`.
- **Branch or nothing.** Run `gh pr view [<branch>]`. If it finds an open PR, use the PR case:
  the PR's base wins. Otherwise prepare with `--head <branch>` (default `HEAD`) and `--base` if
  given.

```bash
python3 $S/prepare_target.py --repo <repo> [--base REF] [--head REF] [--label NAME]
```

It prints `$F`, along with notes: the size of the change, and whether uncommitted changes were
left out. Mention uncommitted changes to the user; the review covers commits only. It writes
`target.json` and `diff.patch`, and creates `$F/worktree`, a detached checkout of head that every
agent reads.

If the diff is large (roughly 50+ files or 3,000+ lines), tell the user its size and roughly how
many agents you expect to start, then continue.

### 2. Gather the intent

Read `references/context.md`. Read the PR, its comments, the linked issues and the epic, project
or milestone yourself. Then start the context subagent in the background to read every link,
the repo docs and public docs. It writes `context.md` and `raw/sources.json`.

### 3. Triage, then start the three reviews

Read `references/reviewers.md`, then read `diff.patch` in full. Decide the hard spots, the
places where correctness can't be judged from the hunk. Also compare the criteria and the
epic's expectations with the diff: gaps become `intent-check` candidates. Then, in one message,
start:

- the first-pass subagent (`first-pass` role) that runs the built-in `code-review` at `high`;
- unless Codex was skipped, `codex_review.py --model <codex role's model>` with Bash
  `run_in_background: true`. If Codex fails for any reason, record it as failed and go on: it
  never blocks the review;
- one deep-dive subagent per hard spot (`deep-dive` role).

Wait for all of them, and the context subagent. Don't poll: you're notified as each finishes.

### 4. Merge into candidates

Read `raw/code-review.json`, `raw/codex.json` if Codex ran (findings under
`payload.result.findings`), every `raw/deep-*.json` and your intent-check notes. Merge findings with the same root cause, even when
they're at different lines, and keep every reviewer in `raised_by`. Keep everything else, low
severity included: dropping a finding yourself is a verdict without evidence. Number them
`F1…Fn` and write `candidates.json` (format in `references/review-format.md`).

If a previous review of this branch exists (`~/.claude/reviews/<repo>/<label>/<older-sha>/`),
add its confirmed and unresolved findings as candidates raised by `previous-review`. Give each
one `survived`: the folders of every earlier review that confirmed it or left it unresolved. Their
validation then shows whether the new commits fixed them.

Don't carry a finding the author or the PR accepted as it is, such as a design decision or a
documented follow-up. Validating it again costs a validator and can't change its verdict. Name
each one in the assessment summary instead, with the earlier review's finding id and where it was
accepted (the PR body, a comment, a commit).

### 5. Validate every candidate

Read `references/validation.md`. Start one validator per candidate (`general-purpose`,
`validator` role, or `survivor` for a finding two earlier reviews kept, up to about 10 at a
time), except for low ones: every candidate with `severity_claimed: low` goes to one shared
validator. Each finding still gets its own `validations/<F#>.json`. A finding left unresolved
gets one fresh retry of its own (`validator-retry` or `survivor-retry`). Read every result. Send back any
whose logic doesn't follow from its evidence.

### 6. Assess

Write `assessment.json`: the verdict, a short summary that cites finding ids, the goal and
whether it's met, each acceptance criterion with evidence, the sources you read, and every
reviewer with its status. The verdict follows from the validated findings:

- **do-not-ship**: a confirmed critical or high problem the change introduces or worsens.
- **ship-after-fixes**: confirmed introduced problems that are medium or low, or a goal only
  partly met.
- **ship**: nothing confirmed that this change introduces. Pre-existing findings don't block, but
  name them. Unresolved critical or high findings need a sentence on why shipping is still
  reasonable, or they change the verdict.

### 7. Build and check

```bash
python3 $S/build_report.py $F
python3 $S/check_render.py $F/index.html
```

`build_report.py` refuses to build while any check fails. The checks catch a candidate without a
validation, a code quote that doesn't match the lines at its commit, a step without evidence, a
confirmed finding without an origin proof, and the like. A quote mismatch means the evidence is
wrong, not the checker. Re-read the code and fix the evidence. If that changes the conclusion,
send the finding back to its validator. `check_render.py` lists diagrams that failed to render
and sidebar links that lead nowhere; fix diagrams with `references/diagrams.md`, then rebuild.

### 8. Clean up and hand over

```bash
python3 $S/cleanup_worktrees.py $F
open $F/index.html
```

This moves the review checkout and the validators' scratch checkouts to the Trash and prunes
them from git. If the project's instructions say where work records belong, copy `$F` there now,
without any `worktree/` or `worktrees/` left in it: the review runs here because it keeps git
checkouts in `$F` while it works. Then reply briefly:

- the verdict and the page path (and the copy's path, if you made one);
- each confirmed problem the change introduces or worsens: id, severity, one line, `file:line`;
- the number of pre-existing, unresolved and refuted findings, naming the unresolved ones;
- any reviewer that didn't run and how to fix it (for example `/codex:setup`);
- sources that couldn't be read.

Don't offer to fix anything in the same breath. If the user asks for fixes, that's a new task.

## What matters most

- **Evidence or it isn't in the report.** Every claim the page makes, a finding, a refutation, an
  area found sound, a criterion met, rests on evidence the reader can check, and the build checks
  quotes against git.
- **Independent validators.** They get the claim and the facts, not anyone's confidence. Refuting
  is as valuable as confirming.
- **Introduced versus pre-existing.** Compare with the merge-base every time. Blaming the change
  for old problems erodes trust in the rest of the review.
- **Spend where it can change something.** The profile sets the budget; low findings share a
  validator, and findings the author already accepted aren't validated again.
- **Honest unresolved.** "We couldn't tell, and here is what would settle it" beats a guess either
  way.
- **The intent is part of the review.** A change can be bug-free and still wrong for its issue or
  its epic.
