# Diagrams

Diagrams carry the structure; the prose carries the reasons. For a reader new to the code, a
before/after pair at the right zoom level explains more than paragraphs of description. This file
covers choosing a diagram, drawing comparable pairs, highlighting differences, and avoiding the
Mermaid mistakes that break rendering.

## Contents

- Pick by the reader's question
- Where diagrams go
- Before/after pairs
- Highlighting what changed
- Size and labels
- Mermaid pitfalls
- Examples by kind

## Pick by the reader's question

| The reader asks | Draw | `kind` | Mermaid |
|---|---|---|---|
| What are the pieces and who depends on whom? | module diagram | `module` | `flowchart LR` with `subgraph` per package or service |
| What are the types, their fields and relations? | class diagram | `class` | `classDiagram` |
| What happens at runtime, in what order, across components? | sequence diagram | `sequence` | `sequenceDiagram` |
| What does this function decide? | flowchart | `flow` | `flowchart TD` with `{decision}` nodes |
| What states can this thing be in, and what moves it? | state diagram | `state` | `stateDiagram-v2` |
| What is stored, and how is it related? | data model | `er` | `erDiagram` |
| Where does this value come from and go to? | data flow | `data-flow` | `flowchart LR` |

Choose the diagram that answers the question the step raises. A step that adds a retry loop needs a
flowchart of the loop and a sequence diagram of the call path. A class diagram would only show that
a method was added.

## Where diagrams go

- **Context** (`context.diagrams`, single `diagram` sources): the old world. Show the modules around
  the change and the main runtime flow it will alter. This is the reader's map before anything
  moves.
- **At a glance** (`big_picture.diagrams`): one module-level before/after pair, plus a sequence pair
  when runtime behaviour changes. The page adds a generated map of the walkthrough itself, so don't
  draw one.
- **Core steps**: a before/after pair whenever the step changes structure or behaviour, zoomed in to
  that step's concern. Steps that only add code can show the new thing alone (`after`).
- **Supporting steps**: only when they help, typically a data-flow for plumbing, or an ER pair for a
  migration.

## Before/after pairs

The reader compares the two by eye, by flipping between them or by looking at both together, so
make them comparable:

- Use the same diagram type, the same direction (`LR`/`TD`), and the same node ids and labels for
  unchanged elements.
- Keep the same scope. Don't add unrelated nodes to one side.
- Put unchanged elements in both, so the reader can orient. Draw them plainly and let the
  highlights carry the difference.
- The "before" must describe the old code. Draw it from `git show <merge-base>:<path>`, not from
  memory of the new code.
- When nothing like it existed before, give only `after`. Don't draw an empty "before".

## Highlighting what changed

The page defines four highlight classes and adds a legend for those you use:

| Class | Meaning | Use in |
|---|---|---|
| `added` (green) | new in this change | after |
| `removed` (red, dashed) | gone after this change | before |
| `changed` (amber) | exists in both, behaves or looks different | both |
| `focus` (blue outline) | "look here", without saying it changed | either |

The syntax depends on the diagram type:

- **flowchart / classDiagram / stateDiagram-v2**: append `:::added` to a node, as in
  `retry["call_with_retry()"]:::added`. You can also add a separate line `class A,B added`
  (flowchart, state) or `class RetryPolicy:::added` (class diagram). Don't write `classDef` lines; the
  page adds them.
- **sequenceDiagram**: wrap new or changed messages in a block:

  ```
  rect added
    Service->>Retry: call_with_retry(...)
  end
  ```

  The block can also be `rect removed`, `rect changed` or `rect focus`. Blocks can contain `loop`,
  `alt` and other blocks.
- **erDiagram**: there are no highlight classes. Say what changed in the caption, or mark attributes
  with a comment string: `int attempts "NEW"`.

You can't highlight individual members inside a class box. Mark the class `changed` and name the new
members in the caption.

## Size and labels

- Use about 12 nodes or participants per diagram at most. Split by concern rather than cramming.
  Wide diagrams are stacked automatically, and the reader can enlarge any diagram.
- Use the real identifiers in labels (`TransferService.submit()`), so the diagram and the code read
  the same.
- Add a caption that starts with what to notice. Don't describe the diagram back to the reader.

## Mermaid pitfalls

These are the usual causes of a red "failed to render" box. `check_render.py` reports the
diagram and Mermaid's parse error; the line it names is in the `.mmd` file.

- **Quote labels that contain punctuation**: `A["submit(transfer)"]`, `D{"retry? (n < 3)"}`. Inside
  quotes, write `#quot;` for a double quote. Unquoted parentheses, brackets, braces, `|`, `:` or `;`
  in a label break the parser.
- **Node ids** should be plain words: `letters`, `digits`, `_`. Avoid the reserved ids `end`,
  `graph`, `subgraph`, `class`, `style`, `click`. `start --> end` fails to parse; use `done` instead.
- **Edge labels**: `A -->|"label"| B` or `A -- label --> B`. Quote labels that contain punctuation.
- **Line breaks** in labels use `<br/>`.
- **classDiagram**:
  - Members go `+name: type` or `+method(arg) ReturnType`.
  - Generics use tildes: `List~Transfer~`, never `<>`.
  - Relations are `A --> B : label`, `A <|-- B` (inheritance) and `A *-- B` (composition).
  - Don't start a class name with a digit.
- **sequenceDiagram**:
  - Declare a participant with a long name as `participant S as TransferService`.
  - A message is `A->>B: text`. Avoid `;` and `#` in the text.
  - Every `loop`, `alt`, `opt`, `par` and `rect` needs a closing `end`.
- **stateDiagram-v2**:
  - States with spaces need `state "On hold" as OnHold`.
  - Use `[*]` for start and end.
  - Transition labels go after a colon: `Pending --> Sent: bank accepted`.
- **erDiagram**:
  - Relationships look like `ORDER ||--o{ ORDER_LINE : contains`.
  - Attributes are `type name`, with optional `PK`, `FK` and a quoted comment.
  - Types are single words.
- Don't put `%%{init: ...}%%` directives or front matter in sources. The page sets the theme so
  diagrams follow light and dark mode.

## Examples by kind

**Module** (before/after share ids; the after highlights the difference):

```
flowchart LR
  subgraph api["api/"]
    handler["orders_handler"]
  end
  subgraph domain["domain/"]
    service["OrderService"]:::changed
    hold["HoldPolicy"]:::added
  end
  handler --> service
  service --> hold
  service --> repo[("orders table")]
```

**Class:**

```
classDiagram
  class Order {
    +id: UUID
    +status: OrderStatus
    +hold(reason) None
  }
  class OrderStatus {
    <<enumeration>>
    PENDING
    ON_HOLD
    SHIPPED
  }
  Order --> OrderStatus
  class Order:::changed
  class OrderStatus:::changed
```

**Sequence:**

```
sequenceDiagram
  participant C as Client
  participant S as OrderService
  participant DB as orders table
  C->>S: hold(order_id, reason)
  rect added
  S->>S: check status is PENDING
  S->>DB: UPDATE status = ON_HOLD
  end
  S-->>C: 200 OK
```

**Flow:**

```
flowchart TD
  start(["hold(order)"]) --> pending{"status is PENDING?"}:::changed
  pending -->|yes| save["status = ON_HOLD"]:::added
  pending -->|no| reject["raise InvalidTransition"]
```

**State:**

```
stateDiagram-v2
  [*] --> Pending
  Pending --> OnHold: hold()
  OnHold --> Pending: release()
  Pending --> Shipped: ship()
  state "On hold" as OnHold
  class OnHold added
```

**Data model:**

```
erDiagram
  ORDERS ||--o{ ORDER_HOLDS : has
  ORDER_HOLDS {
    uuid id PK
    uuid order_id FK
    text reason "NEW"
    timestamptz created_at "NEW"
  }
```
