"""The names tour.json may use. The page's display labels live in assets/js."""

SUPPORTING_KINDS = ("enabling-refactor", "plumbing", "data-model", "config", "tests", "docs",
                    "mechanical", "unrelated")
# Supporting kinds that only make sense next to the step they serve.
LINKED_KINDS = ("enabling-refactor", "plumbing", "data-model", "config", "tests")
DIAGRAM_KINDS = ("module", "class", "sequence", "flow", "state", "er", "data-flow", "other")
CRITERION_SOURCES = ("issue", "pr", "session", "inferred")
TRACE_STATUSES = ("covered", "partial", "untested", "missing")
RISK_KINDS = ("risk", "trade-off", "alternative", "edge-case", "question")
SEVERITIES = ("high", "medium", "low")
# Chapter ids the page uses itself; steps can't take them.
RESERVED_IDS = ("overview", "context", "goal", "glance", "verification", "risks", "self-check",
                "inventory")
