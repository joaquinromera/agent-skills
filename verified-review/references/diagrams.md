# Diagrams that carry proof

A diagram earns its place when the mechanism is hard to hold in your head from prose: two
timelines interleaving, a call chain across five modules, a state that can be reached when it
shouldn't be. Draw the mechanism the logic steps describe, with the same names, so the reader can
check one against the other. Skip diagrams for single-function bugs; the code evidence is enough.

## Pick by what the proof needs

| The proof says | Draw | Mermaid |
|---|---|---|
| Two actors interleave badly (race, double delivery) | interleaving timeline | `sequenceDiagram`, one participant per worker plus the shared resource |
| A value or call travels through many hops | call chain | `sequenceDiagram`, or `flowchart LR` with `file:line` in the labels |
| A guard blocks the path (refutation) | flow with the guard | `flowchart TD` with a decision node, the blocked edge marked `ok` |
| Something reaches a state it shouldn't | state machine | `stateDiagram-v2`, the bad transition marked `bad` |
| Data reaches a sink without a check | data flow | `flowchart LR`, from source to sink |

## Highlighting

The page defines three highlight classes:

- `bad` (red): the step, node or transition where things go wrong.
- `ok` (green): the guard or check that makes it safe, often in a refutation.
- `focus` (blue outline): "look here", without judging it.

In a flowchart or state diagram, append `:::bad` to a node (`pay["pay()"]:::bad`), or add a line
`class A,B bad`. Don't write `classDef` lines; the page adds them. In a sequence diagram, wrap
messages in a block:

```
rect bad
  B->>DB: UPDATE transfers SET done = true
end
```

## Example: a race, as an interleaving

```
sequenceDiagram
  participant A as Worker A
  participant B as Worker B
  participant DB as transfers table
  A->>DB: SELECT done FROM transfers WHERE id = 42
  DB-->>A: false
  B->>DB: SELECT done FROM transfers WHERE id = 42
  DB-->>B: false
  A->>A: pay(42)
  rect bad
    B->>B: pay(42) again
  end
  A->>DB: UPDATE done = true
  B->>DB: UPDATE done = true
```

Caption: "Both workers read `done = false` before either writes it; nothing serialises the read
and the write (E2, E4)."

## Rules

- Use the real identifiers (`TransferService.settle()`, `transfers.done`).
- About 12 nodes or participants at most. Split by concern rather than cramming.
- Every diagram gets a caption that starts with what to notice, and cites evidence ids.
- Before/after pairs only when the origin is the point. Draw the "before" from merge-base code.

## Mermaid pitfalls

These are what usually produces a "failed to render" box. `check_render.py` reports the diagram and
Mermaid's parse error.

- Quote labels that contain punctuation: `A["settle(transfer)"]`, `D{"done? (n < 3)"}`. Inside
  quotes, write `#quot;` for a double quote.
- Node ids are plain words. Don't use the reserved ids `end`, `graph`, `subgraph`, `class`,
  `style` or `click`: `start --> end` fails, so use `done` instead.
- Edge labels: `A -->|"label"| B`.
- Line breaks in labels: `<br/>`.
- Sequence messages: `A->>B: text`. Avoid `;` and `#` in the text. Every `rect`, `loop`, `alt`,
  `opt` and `par` needs a closing `end`.
- State names with spaces: `state "On hold" as OnHold`. Transitions: `Pending --> Sent: accepted`.
- Don't add `%%{init}%%` directives or front matter. The page sets the theme for light and dark
  mode.
