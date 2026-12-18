"""Load tour.json, replacing "@file.md" and "@file.mmd" strings with that file's text.

Includes keep Mermaid sources and long Markdown out of JSON escaping. They're
resolved relative to the walkthrough folder and can't point outside it.
"""
import json
import re
from pathlib import Path

INCLUDE = re.compile(r"^@([\w./-]+\.(?:md|mmd))$")


class TourFileError(ValueError):
    """tour.json, or a file it includes, can't be read."""


def load_tour(path):
    path = Path(path)
    return resolve_includes(load_json(path), path.parent.resolve())


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise TourFileError(f"{path} doesn't exist") from None
    except json.JSONDecodeError as exc:
        raise TourFileError(f"{path}:{exc.lineno}:{exc.colno}: {exc.msg}") from None


def resolve_includes(node, base_dir):
    if isinstance(node, dict):
        return {key: resolve_includes(value, base_dir) for key, value in node.items()}
    if isinstance(node, list):
        return [resolve_includes(item, base_dir) for item in node]
    match = INCLUDE.match(node) if isinstance(node, str) else None
    return read_include(match.group(1), base_dir) if match else node


def read_include(relative, base_dir):
    path = (base_dir / relative).resolve()
    if not path.is_relative_to(base_dir):
        raise TourFileError(f"@{relative} points outside the walkthrough folder")
    if not path.is_file():
        raise TourFileError(f"@{relative} doesn't exist in {base_dir}")
    return path.read_text(encoding="utf-8")
