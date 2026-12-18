"""Inline the page assets and the walkthrough data into one HTML file.

CSS and JS files are concatenated in filename order, so their numeric prefixes
(10-, 20-, ...) set the load order.
"""
import html
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SLOT = re.compile(r"\{\{OTC_(TITLE|CSS|JS|DATA)\}\}")
SCRIPT_UNSAFE = {"<": "\\u003c", ">": "\\u003e", "&": "\\u0026", " ": "\\u2028", " ": "\\u2029"}


def assemble(payload, assets=ASSETS):
    slots = {"TITLE": html.escape(payload["tour"]["meta"]["title"]),
             "CSS": joined(assets / "css", "*.css"),
             "JS": joined(assets / "js", "*.js"),
             "DATA": script_safe_json(payload)}
    template = (assets / "template.html").read_text(encoding="utf-8")
    return SLOT.sub(lambda match: slots[match.group(1)], template)


def joined(directory, pattern):
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted(directory.glob(pattern)))


def script_safe_json(value):
    """JSON that can sit inside <script> without closing it or breaking the parser."""
    text = json.dumps(value, ensure_ascii=False)
    return re.sub("[<>&  ]", lambda match: SCRIPT_UNSAFE[match.group(0)], text)
