#!/usr/bin/env python3
"""Assemble, check and render a review into <review-folder>/index.html.

  build_report.py <review-folder>

Reads target.json, assessment.json, candidates.json, validations/F*.json,
raw/deep-*.json, raw/sources.json and diagrams/. Refuses to build while
check_review.py finds errors: missing validations, quotes that don't match
the code, reasoning steps without evidence. Writes review.json (everything
assembled) and index.html, then prints the page path.
"""
import argparse
import sys

import json_files
import report_page
import review_checks
import review_loader
from review_folder import ReviewFolder


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="the review folder printed by prepare_target.py")
    folder = ReviewFolder(parser.parse_args(argv).folder)
    review = review_loader.load_review(folder)
    problems = review_checks.check(review, folder)
    print(problems.report())
    if not problems.ok:
        return 1
    json_files.write(folder.review, review)
    folder.page.write_text(report_page.render(review, folder), encoding="utf-8")
    print(folder.page)
    return 0


if __name__ == "__main__":
    sys.exit(main())
