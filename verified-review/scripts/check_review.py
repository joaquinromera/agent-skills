#!/usr/bin/env python3
"""Check a review folder without building the page.

  check_review.py <review-folder>

Prints every error and warning, then OK or the error count. Exit code 1 when
there are errors. build_report.py runs the same checks before it writes.
"""
import argparse
import sys

import review_checks
import review_loader
from review_folder import ReviewFolder


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="the review folder printed by prepare_target.py")
    folder = ReviewFolder(parser.parse_args(argv).folder)
    problems = review_checks.check(review_loader.load_review(folder), folder)
    print(problems.report())
    return 0 if problems.ok else 1


if __name__ == "__main__":
    sys.exit(main())
