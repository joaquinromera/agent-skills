# Writing the walkthrough

The reader is a capable engineer who has never seen this code, this part of the system or this
problem. Write for that person: someone who needs the model in their head, not a summary of the
diff.

## Contents

- Voice
- Grounding
- The chapters
- A step, from top to bottom
- Self-check questions
- Risks and open questions
- Verification
- Length

## Voice

- **Plain and direct.** Use short sentences and concrete nouns: the real identifiers, in backticks.
  Prefer "`submit()` now calls the bank through `call_with_retry()`" to "the submission flow
  leverages a resilient invocation strategy".
- **Explain the why before the what.** Lead each step with what it achieves and why the change
  needs it, then how it works.
- **Don't sell.** Words like "robust", "elegant", "clean" or "comprehensive" are judgements. Leave
  judgements to the reader and the Risks chapter.
- **Don't condescend.** Words like "simply", "just" or "obviously" signal that you skipped a step.
  Write the step out instead.
- **Define before use.** Put domain words and acronyms in the glossary the first time they matter,
  and refer to them with `{{term}}` so the definition is a hover away.

## Grounding

The page is only useful if the reader can trust it.

- Every claim about behaviour should trace to code the reader can see in that step, or to a cited
  file and line. If a claim comes from the issue or the session rather than the code, say where it
  comes from.
- Say "the diff doesn't show whether..." rather than guessing about production configuration,
  callers in other repositories, or the bank's behaviour. Unknowns become risks of kind `question`.
- When the session, the PR description or a commit message disagrees with the code, the code wins.
  Add the disagreement as a `question`.
- Show consequences, not just mechanics. Explain what a caller now sees, what happens on failure,
  and what changes in the logs, the data or the API.

## The chapters

- **Overview.**
  - `one_liner`: what is different afterwards, from the outside.
  - `problem`: concrete, with the evidence the issue gives (numbers, incidents, who was affected).
  - `solution`: one paragraph naming the main pieces, which the reader will meet again as steps.
- **Context.** The system as it was. In order:
  1. where this code sits and what it is for;
  2. the entry points that matter;
  3. the flow the change will alter;
  4. any existing mechanism the change relies on, such as an idempotency key or a transaction
     boundary.

  End with whatever the reader must keep in mind later.
- **Goal.** The acceptance criteria, numbered `AC1`… so other chapters can refer to them. Rewrite
  vague criteria into checkable ones, keeping the meaning, and mark rewritten or inferred ones
  `inferred`.
- **At a glance.** The change from far away. Name the new things and the changed things, and
  describe the rest as scaffolding. The module pair does most of the work.
- **Steps.** The bulk of the page; see below.
- **Verification, Risks, Self-check.** See below.

## A step, from top to bottom

1. **`why`**: one or two sentences on what this step achieves and why the change needs it. For a
   supporting step, say what it enables.
2. **`explanation`**: how it works now, in two to four short paragraphs.
   - Name the moving parts.
   - Walk through the behaviour.
   - Call out the non-obvious: ordering, defaults, failure paths, invariants.
   - Link related steps with `[[id]]`.
3. **`diagrams`**: the before/after pair that makes the change visible (see `diagrams.md`).
4. **`code`**: the lines, split with `lines` ranges so each ref shows one idea.
   - Use a `caption` to say what the reader is looking at.
   - Add `notes` on the two or three lines that carry the weight: the condition, the default, the
     call that moved.
   - Don't annotate every line.
5. **`session`** (optional): what the implementation session adds, such as why this approach, or
   what was tried first.
6. **`checks`**: one to three self-check questions.

## Self-check questions

Good questions test the model in the reader's head, not their memory of the page:

- Mechanism: "What happens when the third attempt also times out?"
- Reason: "Why does `submit()` pass a lambda instead of calling `_send()`?"
- Counterfactual: "Which test fails if you remove the `is_transient` check?"
- Boundary: "A 409 comes back. Is it retried?"
- Explaining it to others: "In one sentence, what does this change do for ops?"

Answers are short and grounded: name the function, the condition or the test. Add three to five
whole-change questions in `questions`, including "which part would you ask to split out?" when there
are unrelated changes.

## Risks and open questions

Every entry should be concrete enough to act on. State the scenario, the consequence and what to
check:

- **`risk`**: something that could go wrong in production. "Three 10 s timeouts plus waits block
  `submit()` for about 31 s; check callers with deadlines."
- **`edge-case`**: an input or timing the code may mishandle. "A timeout after the bank processed
  the request: safe only if the bank deduplicates on the idempotency key."
- **`trade-off`**: what this approach gives up.
- **`alternative`**: a reasonable approach not taken, and what it would have changed. Say whether
  the session shows it was considered.
- **`question`**: an open point for the author, a reviewer or a domain expert.

Use severity sparingly. `high` means it could hurt users or data, or it is an unrelated behaviour
change. Unrelated changes always get a risk entry when they change behaviour. Don't pad the list:
three real risks beat ten generic ones like "could have bugs".

## Verification

- Map every criterion to the steps that implement it and the tests that prove it. Use the test's
  real path and name.
- Be strict about status. `covered` means a test fails if the criterion breaks. `partial` means
  some cases or layers are tested. `untested` means it is implemented without a test. `missing`
  means it is not implemented.
- In `text`, say what the tests can't show, such as real network behaviour or concurrency.
- `how_to_run` is the command a reader can paste.

## Length

- Prefer more, smaller steps over long ones. A step explanation over about 250 words usually holds
  two ideas.
- Let diagrams carry structure, so the prose doesn't repeat what a diagram shows.
- Context should be as long as it needs to be for a newcomer, and no longer. Most of the time that
  is three to six short paragraphs.
- For a small change, keep the whole tour small. A one-line fix still gets context, a goal, a core
  step with a before/after flow, tests and a risk or two. It does not need ten chapters of prose.
