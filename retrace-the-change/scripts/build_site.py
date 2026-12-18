#!/usr/bin/env python3
"""Build index.html for a walkthrough folder from its tour.json and changes.json.

  build_site.py ~/.claude/walkthroughs/<repo>/<branch>

Errors (unexplained hunks, broken references, malformed parts) stop the build;
warnings are printed and the page is built anyway.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import coverage
import diagram_checks
import fingerprints
import link_checks
import page_assembler
import quality_nudges
import ref_selection
import tour_checks
import tour_loader

# Run once tour_checks passes; they assume steps and refs are well-formed.
DETAIL_CHECKS = (link_checks.check, diagram_checks.check, quality_nudges.check)


def main(argv=None):
    args = parse_args(argv)
    folder = Path(args.folder).expanduser().resolve()
    try:
        tour = tour_loader.load_tour(folder / "tour.json")
        changes = tour_loader.load_json(folder / "changes.json")
    except tour_loader.TourFileError as exc:
        return fail(str(exc))
    problems = find_problems(tour, changes)
    print("\n".join(str(problem) for problem in problems) or "No problems found.")
    errors = [problem for problem in problems if problem.level == "error"]
    if errors and not args.force:
        return fail(f"Not built: fix the {len(errors)} error(s) above and run again.")
    return write_page(folder, tour, changes)


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="walkthrough folder with tour.json and changes.json")
    parser.add_argument("--force", action="store_true", help="build even when there are errors")
    return parser.parse_args(argv)


def find_problems(tour, changes):
    shape = tour_checks.check(tour)
    if any(problem.level == "error" for problem in shape):
        return shape
    details = [problem for check in DETAIL_CHECKS for problem in check(tour)]
    return shape + details + coverage.check(tour, changes)


def write_page(folder, tour, changes):
    page = folder / "index.html"
    page.write_text(page_assembler.assemble(payload(folder, tour, changes)), encoding="utf-8")
    print(f"Built {page}")
    return 0


def payload(folder, tour, changes):
    return {"tour": ref_selection.annotate(tour, changes), "changes": changes,
            "fingerprints": fingerprints.for_steps(tour, changes),
            "built_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "storage_key": str(folder)}


def fail(message):
    print(message, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
