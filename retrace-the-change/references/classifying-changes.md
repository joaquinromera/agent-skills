# Classifying changes: core versus supporting

The reader has to review every line, but understanding builds faster when they first see the small
part that does the job, and then each other change as something that part needed. This file is how
to draw that line honestly.

## Contents

- Core
- Supporting kinds
- Unrelated changes
- Hard cases
- Mixed hunks
- Ordering and sizing steps

## Core

A change is core when it implements what was asked: the feature's behaviour, the fix, the
acceptance criteria. Ask two questions:

1. **The revert test.** If you undid only this change and kept everything else, would a criterion
   fail or the bug come back? If yes, it is core.
2. **Where does the decision live?** The condition that changed, the new rule, the new state, the
   new calculation. That is core even when it is three lines next to two hundred lines of
   scaffolding.

Core steps together should read as the smallest story that delivers the goal. If you can't tell
that story without a change, the change is core. If the story stands without it, it is supporting.

## Supporting kinds

| Kind | It is | Typical examples | Explain it by |
|---|---|---|---|
| `enabling-refactor` | A restructuring, behaviour-neutral on its own, that makes room for the core change | extract a method so it can be repeated; move a class; generalise a function; rename for clarity | what the core change needed from it, and a check that behaviour didn't change |
| `plumbing` | Wiring that carries something new from where it is known to where it is used | a new parameter passed through layers; dependency injection; route or handler registration; exports | the path, ideally as a data-flow diagram |
| `data-model` | Schema, migration or model changes the core logic stores or reads | a new column and its migration; a new field on a DTO; a new enum value used by the logic | what gets stored and when; migration safety |
| `config` | Settings, flags, environment variables, defaults | `PAYOUTS_BANK_MAX_ATTEMPTS`; feature flags; YAML defaults | default value, where it is read, who sets it per environment |
| `tests` | Tests proving the change | new and updated tests; fixtures; fakes | which criterion and step each test pins down, and what stays untested |
| `docs` | Words for humans | README, changelog, docstrings, API docs | one or two lines |
| `mechanical` | Changes produced by tools or formatting | lockfiles, generated clients, snapshots, formatter-only churn, import sorting | what produced them and why they changed |
| `unrelated` | Not needed for the goal at all | drive-by refactors; "while I was here" fixes; behaviour changes in other features | see below |

Data-model changes are sometimes core. If storing the new thing *is* the feature ("record how many
attempts a transfer took"), keep the field with the core step that uses it. If storage only serves
the logic, it is supporting.

## Unrelated changes

AI agents often touch code the task didn't need: a rounding tweak in a report, a renamed variable in
another module, a "fixed" test. These are the changes a reviewer most needs to see, because nobody
asked for them and nobody is watching them.

- Put each in its own step with `"kind": "unrelated"`. The page flags it and asks the reader to
  decide: keep it, move it to its own PR, or drop it.
- Say concretely what behaviour changes (old versus new outputs) and whether any test covers it.
- Add a risk entry when it changes behaviour.
- Formatting churn in files the change otherwise touches is `mechanical`, not unrelated. A
  behaviour change elsewhere is unrelated even when it is small.

## Hard cases

- **The refactor is the fix.** When the bug came from the structure (a shared mutable default, a
  missing abstraction), the restructuring is core. The revert test decides.
- **Pure refactor PRs.** The goal is "same behaviour, better structure", so the structural change is
  core and the criteria are about unchanged behaviour plus the stated improvement. Tests that prove
  behaviour didn't change belong in the traceability.
- **Dependency upgrades.** The version bump is core. Code adapted to the new API is plumbing.
  Lockfile churn is mechanical.
- **Tests that define behaviour.** For a bug fix, the regression test is supporting `tests`, but
  mention it in the core step. It is the best evidence the fix works.
- **Logging and metrics added for the feature.** Keep them with the core step they observe when a
  criterion asks for visibility. Otherwise they are supporting `plumbing`.
- **Reverted experiments.** Lines added and then removed within the branch don't appear in the
  final diff. If the session shows a significant abandoned approach, mention it as a risk of kind
  `alternative`.

## Mixed hunks

Git groups nearby changes into one hunk. A hunk can hold an extracted method (enabling refactor),
the new call (core) and a changed constructor (plumbing). Split it with refs that select new-side
`lines` ranges, one per step. The build then checks that the ranges together cover every changed
line, and its error names any that are left over.

When a single line serves two purposes, show it in both steps. Add a note in the less obvious one,
such as "this line came in a later commit; it belongs to [[core-4]]".

## Ordering and sizing steps

- **One idea per step.** The reader should be able to say what a step does in a sentence. Split a
  step that needs "and also"; merge two steps that only make sense together.
- **Order core steps so each one needs only what came before.** Usually that means:
  1. new concepts and data (types, errors, states);
  2. the logic that uses them;
  3. where it plugs into the existing flow;
  4. what it records or exposes.

  Alternatively, follow the runtime path from the entry point inward. Pick one ordering and keep
  it.
- **Size.** Most changes have 2–6 core steps. A small bug fix can be one core step plus tests.
  Changes needing more than about 8 core steps may be several changes: say so in the overview.
- **Supporting steps.** Group them by kind (the page orders kinds for you). Within a kind, follow the
  order of the core steps they serve.
