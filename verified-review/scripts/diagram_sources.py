"""Mermaid diagrams attached to findings: inline source or "@diagrams/<file>.mmd"."""
from pathlib import Path

KNOWN = ("flowchart", "graph", "sequenceDiagram", "stateDiagram", "stateDiagram-v2",
         "classDiagram", "erDiagram", "timeline")
FILE_PREFIX = "@diagrams/"


class DiagramSources:
    def __init__(self, directory):
        self.root = Path(directory)

    def text(self, source):
        """The Mermaid text, or None when a referenced file doesn't exist."""
        if not source.startswith(FILE_PREFIX):
            return source
        path = self.root / source[len(FILE_PREFIX):]
        return path.read_text(encoding="utf-8") if path.is_file() else None

    def check(self, where, diagrams, problems):
        for number, diagram in enumerate(diagrams, 1):
            self.check_one(f"{where} diagram {number}", diagram, problems)

    def check_one(self, label, diagram, problems):
        text = self.text(diagram.get("source") or "")
        if text is None:
            return problems.error(label, f"{diagram.get('source')} does not exist")
        kind = diagram_type(text)
        if kind not in KNOWN:
            problems.error(label, f"doesn't start with a Mermaid diagram type (found {kind!r})")
        if not diagram.get("caption"):
            problems.warn(label, "has no caption saying what to notice")


def diagram_type(text):
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("%%"):
            return stripped.split()[0]
    return ""
