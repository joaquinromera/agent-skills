"""Check diagram entries: their kind, which sources they carry, and the Mermaid header.

This only catches the obvious mistakes early. check_render.py is what proves
a diagram actually renders.
"""
import re

import tour_vocabulary as vocab
import tour_walk
from problems import error, warning

SOURCE_KEYS = ("before", "after", "diagram")
MERMAID_TYPE = re.compile(
    r"^\s*(?:%%[^\n]*\n\s*)*(flowchart|graph|classDiagram|sequenceDiagram|stateDiagram(?:-v2)?"
    r"|erDiagram|journey|gantt|mindmap|timeline|block-beta|architecture-beta|C4\w+)\b")


def check(tour):
    return [problem for where, diagram in tour_walk.diagrams(tour)
            for problem in diagram_problems(where, diagram)]


def diagram_problems(where, diagram):
    found = [] if diagram.get("kind") in vocab.DIAGRAM_KINDS else [
        error(where, f"kind '{diagram.get('kind')}' must be one of: {', '.join(vocab.DIAGRAM_KINDS)}")]
    found += source_problems(where, {k: diagram[k] for k in SOURCE_KEYS if diagram.get(k)})
    return found + ([] if diagram.get("title") else [warning(where, "has no title")])


def source_problems(where, sources):
    if not sources:
        return [error(where, "needs 'before'/'after' (a change) or 'diagram' (unchanged context)")]
    found = [error(where, "use 'diagram' on its own, or 'before'/'after'")] if "diagram" in sources and len(sources) > 1 else []
    return found + [error(f"{where} {key}", "doesn't start with a Mermaid diagram type such as flowchart or classDiagram")
                    for key, source in sources.items() if not (isinstance(source, str) and MERMAID_TYPE.match(source))]
