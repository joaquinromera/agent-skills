#!/usr/bin/env python3
"""Open a built review in headless Chrome and report what failed to render.

  check_render.py <review-folder>/index.html

The page writes a JSON report into <pre id="render-report"> once every
diagram has been tried; this reads it back from the dumped DOM. Exit code 1
means something broke: a diagram, a script error, Mermaid didn't load, or a
sidebar link leads nowhere.
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

CHROMES = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
REPORT = re.compile(r'<pre id="render-report"[^>]*>(.*?)</pre>', re.S)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", help="the built index.html")
    page = Path(parser.parse_args(argv).page).expanduser().resolve()
    chrome = find_chrome()
    if chrome is None:
        print("SKIPPED: no Chrome or Chromium found. Open the page and look for red diagram boxes.")
        return 0
    report = read_report(dump_dom(chrome, page))
    print(describe(report))
    return 0 if healthy(report) else 1


def find_chrome():
    return next((found for found in map(locate, CHROMES) if found), None)


def locate(candidate):
    return candidate if Path(candidate).is_file() else shutil.which(candidate)


def dump_dom(chrome, page):
    command = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--virtual-time-budget=30000", "--dump-dom", page.as_uri()]
    return subprocess.run(command, capture_output=True, text=True, timeout=180).stdout


def read_report(dom):
    match = REPORT.search(dom)
    if not match or not match.group(1).strip():
        return {"done": False}
    return json.loads(html.unescape(match.group(1)))


def healthy(report):
    diagrams = report.get("diagrams") or {}
    return bool(report.get("done") and not report.get("errors") and not diagrams.get("failed")
                and all(report.get("libraries", {}).values()) and not navigation_problems(report))


def navigation_problems(report):
    nav = report.get("nav") or {}
    problems = [f"sidebar link {href} leads nowhere" for href in nav.get("broken", [])]
    if not nav.get("chapters"):
        problems.append("the page has no chapters")
    elif nav.get("current") != 1:
        problems.append(f"{nav.get('current')} chapters are marked as current, expected 1")
    elif not nav.get("onePage") and nav.get("visible") != 1:
        problems.append(f"{nav.get('visible')} chapters show at once, expected 1")
    return problems


def describe(report):
    if not report.get("done"):
        return "FAILED: the page never finished rendering (a script crashed or timed out)."
    diagrams = report.get("diagrams") or {}
    lines = [f"Diagrams: {diagrams.get('ok', 0)}/{diagrams.get('total', 0)} rendered"]
    lines += [f"  FAILED {item['where']}: {item['error']}" for item in diagrams.get("failed", [])]
    lines += [f"  MISSING library {name} (offline?)" for name, ok in report.get("libraries", {}).items() if not ok]
    lines += [f"  SCRIPT ERROR {message}" for message in report.get("errors", [])]
    lines += [f"  NAVIGATION {problem}" for problem in navigation_problems(report)]
    nav = report.get("nav") or {}
    lines.append(f"Navigation: {nav.get('links', 0)} sidebar links, {nav.get('chapters', 0)} chapters")
    return "\n".join(lines + ["OK" if healthy(report) else "Fix the problems above, rebuild, check again."])


if __name__ == "__main__":
    sys.exit(main())
