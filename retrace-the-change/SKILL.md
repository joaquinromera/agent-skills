---
name: retrace-the-change
description: >
  Build an interactive local HTML walkthrough of a code change. It covers the problem and the
  system before the change, then the core change step by step, kept apart from the supporting changes
  it needed, with before/after module, class, sequence, flow and state diagrams, acceptance-criteria
  traceability, risks and open questions, self-check questions and a progress tracker. It serves a
  reviewer, a teammate taking over the work, or the author going back over a change, whoever or
  whatever wrote it. Use it whenever someone wants a walkthrough, tour or explanation of a diff,
  branch or pull request, before or after opening the PR. Trigger on requests like "help me
  understand these changes", "walk me through what you did", "explain this PR to me", "write a
  walkthrough of this branch", or /retrace-the-change. Not for hunting bugs (that is code-review), a live
  step-by-step guided session (that is walk-the-change) or writing a PR description.
---

# Retrace the change

This skill turns a code change into a guided, local web page that explains it end to end: the
problem, how the system worked before, what the change does and why each line is there. Write it for
a reader who is new to this codebase, this part of the system and this problem: a reviewer, a
teammate picking up the work, or the author coming back to it later. The page is finished when,
after reading it, the reader can:

- say what the change does and why, in a sentence;
- point at the part that does the job, and see what every other change is there for;
- tell why each changed line exists;
- name what could go wrong and what is still open.

You write the content. The bundled scripts collect the change, check your content against it, and
build the page.

## What you produce

The output is a folder, by default `~/.claude/walkthroughs/<repo>/<branch>/`. When the project's
instructions say where work records or walkthroughs belong, write it there instead with `--out` (see
Collect), and use that same folder when updating it. The folder holds:

- `index.html` is the page you open in the browser. It is a single file and the code stays on this
  machine. Its libraries (Mermaid, marked, DOMPurify, highlight.js) load from jsdelivr, so the
  first view needs internet access.
- `tour.json` and `diagrams/*.mmd` hold your content.
- `changes.json`, `index.md` and `diffs/` are the collected change, written by the scripts.

The page's chapters are:

1. Overview, context and goal, then the change at a glance.
2. One chapter per core step, then one per supporting step.
3. Verification, risks, a self-check, and an inventory of every file and hunk.

Each step can be marked "understood". A rebuild flags any step whose code has changed since.

Scripts live in this skill's `scripts/` folder; below, `$S` stands for that path.

## Workflow

### 1. Pin down the change

- **A PR is named** (number or URL). Run `gh` from inside the repository, because the user's shell
  wrapper picks the GitHub account by directory:
  `gh pr view <n> --json number,title,body,url,state,baseRefName,headRefOid,mergeCommit,closingIssuesReferences,reviews`.
  Fetch `origin/<baseRefName>`. If `git cat-file -e <headRefOid>` fails, fetch `pull/<n>/head`.
  Then collect with `--base origin/<baseRefName> --head <headRefOid> --name pr-<n>`.
  For a merged PR, use `--base <mergeCommit>^1 --head <mergeCommit>`.
- **No PR is named.** Explain the current branch against its base. The base is detected among
  origin/develop, origin/main and origin/master. Pass `--base` if the user names another. Still run
  `gh pr view` without a number: if the branch has a PR, its body and linked issue are worth
  reading.
- **Uncommitted work.** If `git status --porcelain` shows changes, ask once whether they belong to
  this change. If they do, collect with `--worktree`, which adds uncommitted and untracked files.

### 2. Collect

```bash
python3 $S/collect_changes.py --repo <repo> [--base REF] [--head REF] [--worktree] [--name NAME] [--out DIR]
```

`--out` sets the exact folder, overriding the default; pass it whenever the project's instructions
name one. The script prints the walkthrough folder. Read `index.md` first: it lists commits, files and
numbered hunks. Then read every file in `diffs/`, which have old and new line numbers on each line.
In `tour.json` you point at code as `{"file": ..., "hunks": [...], "lines": [first, last]}`.

### 3. Gather the intent

- **Issue.** Find it through the PR's `closingIssuesReferences`, "Closes #N" in the PR body, a
  number in the branch name (`feature/210-...`) or commit messages. Read it with
  `gh issue view <n> --json number,title,body,url,labels,comments`. Lift the acceptance criteria. When
  none are written down, infer them from the issue and PR, and mark them `"source": "inferred"`.
- **PR.** Read its description and review comments; reviewers' questions are risks and self-checks
  in waiting.
- **This session.** If this conversation produced the change, you know what the diff can't show:
  the original request, the plan, what was tried and dropped, shortcuts taken, problems hit. Put that
  in `summary.story`, in step `session` notes, and in risks of kind `alternative` or `question`. Trust
  the code over the conversation. Plans drift, so when the two disagree, say so as a `question`.
- **Sources.** List in `meta.sources` only what you actually read.

### 4. Study before you write

The reader will trust this page, so understand the change completely before explaining it.

- Read every diff. For generated files (lockfiles, snapshots), say what changed and why rather than
  reading every line.
- The context chapter describes the system as it was, so read the old code:
  `git show <merge-base>:<path>`. Don't describe the old world from the new code.
- Follow the change outward. Find who calls the changed functions, what depends on changed types
  or settings, and what a caller would notice. Consequences matter more than lines.
- If the project has a fast local test command, you may run it to report facts in Verification.
  Skip anything that needs external services or changes state.
- **Large changes** (roughly 40 files or 2,000 changed lines and up). Tell the user the size. You
  may split reading across subagents by area, but write the tour yourself so it tells one story. If
  the change bundles unrelated work, say so plainly.

### 5. Classify every change

Read `references/classifying-changes.md`. Every changed line ends up in a **core** step (it does what
was asked) or a **supporting** step of a named kind. The kinds are enabling-refactor, plumbing,
data-model, config, tests, docs, mechanical, and **unrelated**, which flags changes the goal didn't
need. When one hunk mixes kinds, split it with `lines` ranges.

### 6. Plan the tour

Order core steps so that each one makes sense with only the earlier ones in mind. Usually that means
new concepts first, then the logic, then where it plugs in, or else following the runtime path. Give
each step one idea. Most changes have 2–6 core steps; a three-line fix can be one. Each supporting
step names the step that needs it (`needed_by`).

### 7. Draw the diagrams

Read `references/diagrams.md`. Diagrams carry the structure and the prose carries the reasons.

- The at-a-glance chapter gets a module-level before/after pair.
- Each core step that changes structure or behaviour gets a before/after pair of the right kind:
  class, sequence, flow, state or data model.
- The context chapter shows the old world.

Write each Mermaid source to `diagrams/<name>.mmd` and reference it as `"@diagrams/<name>.mmd"`.

### 8. Write tour.json

Read `references/tour-format.md` for the schema and `references/writing.md` for voice, depth,
questions and risks. Save the result as `tour.json` in the walkthrough folder.

### 9. Build and check

```bash
python3 $S/build_site.py <folder>
python3 $S/check_render.py <folder>/index.html
```

`build_site.py` stops on errors, such as changed lines no step shows or references that don't
resolve. It prints warnings for things the reader will miss, like a core step without a diagram or a
criterion without a test. Fix the errors. Fix the warnings too, unless there's a real reason not to.
`check_render.py` opens the page in headless Chrome and lists any diagram that failed to render.
Fix those using the pitfalls in `references/diagrams.md`, then rebuild and check again until it
prints OK.

### 10. Hand it over

Run `open <folder>/index.html`, then reply briefly:

- the path to the page;
- the core change in one or two sentences;
- the counts of core and supporting steps;
- every unrelated change, by name;
- the criteria that are untested, partial or missing;
- the one thing to look at first.
- an offer to walk the change live, step by step, with `/walk-the-change`.

Keep the reply short; the page is the deliverable.

## Updating a walkthrough

When a branch gets new commits, for example after review, the folder may already hold a
`tour.json`. Collect again into that same folder (the same `--out`, if the first run used one), then read the old tour and update it rather than starting over. Keep
the step ids, because the reader's "understood" marks are stored by id. A step whose code changed
is flagged for another look automatically.

## What matters most

- **Nothing is skipped.** The build refuses a tour that leaves a changed line unexplained, because
  the line nobody explained is often the one that matters.
- **Essence first.** The core steps should read as the smallest story that delivers the goal.
  Everything else is explained by what it enables.
- **Before, then after.** People understand change as a difference. Show both states at the same
  zoom, with the difference highlighted.
- **Grounded and honest.** Every claim traces to code the reader can see. Inferences are labelled.
  Gaps, risks and unrelated changes are stated plainly. Don't sell the change.
