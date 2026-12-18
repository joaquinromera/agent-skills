#!/usr/bin/env python3
"""Move a review's worktrees to the Trash and tell git they are gone.

  cleanup_worktrees.py <review-folder>

Handles the review checkout (worktree/) and the validators' scratch
checkouts (worktrees/). Uses the machine's trash command, `trash` on macOS
and `gio trash` on a Linux desktop, so a mistake is recoverable.
The report, evidence and JSON files stay where they are.
"""
import argparse
import shutil
import subprocess
import sys

import git_cli
import json_files
from review_folder import ReviewFolder


def trash_command():
    """How this machine moves a folder to its trash, or stop: nothing here deletes for good."""
    if shutil.which("trash"):
        return ["trash"]
    if shutil.which("gio"):
        return ["gio", "trash"]
    sys.exit("No trash command on this machine (looked for `trash` and `gio`). Nothing was removed.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="the review folder printed by prepare_target.py")
    folder = ReviewFolder(parser.parse_args(argv).folder)
    target = json_files.read(folder.target) or {}
    moved = [path for path in (folder.worktree, folder.scratch) if path.exists()]
    trash = trash_command() if moved else []
    for path in moved:
        subprocess.run([*trash, str(path)], check=True)
    if target.get("repo_path"):
        git_cli.prune_worktrees(target["repo_path"])
    print("\n".join(f"Moved to Trash: {path}" for path in moved) or "No worktrees to clean up.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
