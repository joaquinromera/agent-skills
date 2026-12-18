---
name: walk-the-change
description: >
  Walk the person through a code change live, in the conversation, one atomic step at a time: open
  the app and reproduce the problem or explore the feature, follow the code from the entry point to
  the lines that matter ("open this file, find this function, see this line? this is what it does"),
  then build up the fix the way it was reasoned out, then verify it. Every step is one action, waits
  for the person, and re-checks its claim against the code before it is shown, so wrong assumptions
  surface while walking. It builds on a retrace-the-change walkthrough (tour.json) when one exists. Use
  it when someone wants an interactive or step-by-step guided session on a diff, branch or PR, wants
  to understand the reasoning behind a change rather than read a page, or wants to be guided to
  reproduce an issue and find it in the code. Trigger on "walk me through it step by step", "guide
  me through this change", "interactive walkthrough", "show me how you got there", "pair with me
  through this fix", or /walk-the-change. Not for the static HTML page (retrace-the-change) or for
  hunting bugs (code-review).
---

# Walk the change

retrace-the-change builds a page to read. This skill teaches the same change live: you guide, the person
acts, one atomic step per message. The goal is the same, a full understanding of the change, plus one
more: they followed the reasoning from symptom to fix, and saw every claim hold against the real
code and the running app.

## Ground rules

- **One step, one action.** Open one file, run one command, click one thing, read one function, look
  at one line range. If a step needs "and then", split it.
- **Stop after every step.** End the message and wait for the person. Never run ahead.
- **Re-check before you show.** Before a step that claims something about the code or the app,
  verify it now: re-read the exact lines at the current checkout, grep for callers and other
  writers, run the command if it is read-only and fast. The tour, your earlier notes and your memory
  of the session are hypotheses until checked.
- **Report the check.** One line per step: what you checked, how, and the result. When a check fails,
  follow "When a check fails" below.
- **Show the thinking, not only the facts.** Say what you are looking for, why here, what you expect
  to see, and what would prove you wrong. Show a dead end when it teaches something.
- **Be honest about where the reasoning comes from.** If this session wrote the change, tell what
  happened, including what was tried and dropped. If not, say once, at the start, that the path is
  reconstructed from the code, history, issue and PR, not a record of how it was written.
- **The person drives the app and the editor.** You run read-only checks and fast tests yourself.
  Anything that changes state (installs, migrations, database writes, switching their checkout) you
  hand over as a command for them to run, or ask before running it.

## 1. Pick up the change

- Look for a retrace-the-change folder: `~/.claude/walkthroughs/<repo>/<branch>/`, or the folder the
  project's instructions name. If it has `tour.json`, that is your map: problem, context, criteria,
  core steps in order, supporting steps, risks, questions. Compare `head.sha` in `changes.json` with
  the current head. If commits landed since, say so and either collect again or mark the steps
  they touch as unverified.
- If there is no tour, ask once: build the retrace-the-change page first (a better map, slower;
  recommended past a handful of files), or walk straight from the diff. To walk from the diff, run
  retrace-the-change's `scripts/collect_changes.py` for the hunk index, and follow its steps 1, 3, 4
  and 5 (pin down, gather intent, study, classify) without writing the page.

## 2. Plan the walk

Plan the steps privately, in these phases. Show the person only a short outline: the phases, a rough
step count for each, and how to steer (see Steering).

1. **Orient.** The problem in one sentence, who hits it, and what done looks like (the criteria).
2. **Set up.** Get the version before the change running. A separate worktree on the merge base
   leaves their branch alone: `git worktree add ../<repo>-before <merge-base>`. Find how to run it
   in the project's run skill, CLAUDE.md, README, Makefile, package.json scripts or compose file,
   and check the command exists before handing it over.
3. **Observe.** Reproduce the bug, or visit where the feature will live: which screen, which
   input, what they see, what should happen instead. When there is nothing to run (a library, a
   refactor), observe through a test, a REPL or a log line, and say why.
4. **Trace.** From what they saw to the code. Start where the user's action enters (route, handler,
   CLI command, UI event) and follow the calls down to where the behaviour comes from, one hop per
   step, naming the hypothesis at each hop.
5. **Diagnose.** The cause in one sentence, pointing at lines. For a feature: what is missing and
   where it has to plug in. Then what the fix must do, before showing how it does it.
6. **Change.** Core steps in tour order, then supporting steps, each named by what it enables. For
   each: "what we need here is something that…", then the diff for that step, then a walk through
   the new code. Name the alternatives that were weighed, when there were any.
7. **Verify.** Run the tests that cover the change, then repeat the observe steps on the changed
   version and see the difference. Go over untested criteria and the risks.
8. **Close.** Self-check questions, one per message, then the summary (see Finish).

## 3. Write each step

```
**Step 9 · Trace** (9 of ~24)
**Do:** open `src/payouts/transfers.py:42`, the function `submit()`.
**Look at:** lines 42–51.
<the lines, at most ~15, read from the file as it is now>
**What it does:** …
**Why we're here:** the transfer showed FAILED after one timeout; this is where the status is set.
**Checked just now:** `submit()` calls `post_transfer()` once, at line 48; nothing else sets
FAILED (grep: 1 hit). ✓
Say "next", ask anything, or tell me what you see.
```

- Write paths as `path:line` so they are clickable.
- Quote code from the file as it is now, never from memory or from the tour.
- Every few steps, ask for a prediction before you show the answer: "What happens if
  `max_attempts` is 0?" Wait for it. Wrong predictions show you where the gaps are.
- When a retrace-the-change page exists, say which step this is there ("Core 2 on the page"), so
  they can open the diagram.
- In change steps, show only that step's hunks: `git diff <merge-base> <head> -- <file>`, cut to
  the lines the step covers.

## 4. Steering

Read plain replies:

- **"next", "ok"**: the next step.
- **A question**: answer it from the code. If the answer needs more than a short reply, make it a
  detour of atomic steps, then return to where you were.
- **"deeper"**: split the current step into smaller ones.
- **"faster", "skip to <phase>"**: merge steps or jump ahead, and say what was skipped.
- **"back"**: repeat or explain the step another way.
- **What they saw**: compare it with what you predicted. A mismatch is a failed check.
- **"pause"**: save state and stop.

## 5. When a check fails

1. Stop and say it plainly: "I assumed X. `path:line` says Y."
2. Decide what it breaks: only this step, the plan, or the change itself (a real defect).
3. Re-plan the remaining steps if needed, and tell the person what changed.
4. A defect in the change is a finding. Log it; don't fix it mid-walk unless they ask.
5. Write it to the corrections log.

## 6. Keep state

Keep `walk.md` in the walkthrough folder and update it after every step, so a walk can resume in a
new session:

```markdown
# Walk: <title>
head: <sha>  merge-base: <sha>  before-worktree: ../<repo>-before
## Steps
- [x] 1 Orient: …
- [ ] 9 Trace: `TransferService.submit()` sets FAILED
## Corrections
- Step 9: assumed `submit()` was the only writer of FAILED; `reconcile.py:77` also sets it. Added step 10.
## Findings
## Open questions
```

To resume: read `walk.md`, check the head sha again, recap the last step in one line, continue.

## 7. Finish

- Offer to remove the before-worktree (`git worktree remove ../<repo>-before`).
- If corrections or findings contradict the tour, offer to update `tour.json` and rebuild the page,
  following retrace-the-change's "Updating a walkthrough", keeping step ids.
- Reply briefly: steps walked, each correction in one line, findings, questions still open.
