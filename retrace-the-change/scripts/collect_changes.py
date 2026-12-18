#!/usr/bin/env python3
"""Collect a change into a walkthrough folder: changes.json, index.md and diffs/.

  collect_changes.py                         current branch vs. the detected base
  collect_changes.py --worktree              ...plus uncommitted and untracked files
  collect_changes.py --base origin/develop --head <sha> --name pr-412

The folder defaults to ~/.claude/walkthroughs/<repo>/<branch or name>/.
"""
import argparse
import re
import sys
from pathlib import Path

import base_detection
import bundle_writer
import change_record
import diff_parser
import generated_files
import git_reader

WALKTHROUGHS = Path.home() / ".claude" / "walkthroughs"


def main(argv=None):
    args = parse_args(argv)
    repo = git_reader.toplevel(args.repo)
    target = resolve_target(repo, args)
    changes = change_record.describe(repo, target, collect_files(repo, target))
    if not changes["files"]:
        sys.exit(f"No changes between {target['base']} and {target['head']}.")
    out_dir = Path(args.out).expanduser() if args.out else default_out_dir(changes, args.name)
    bundle_writer.write_bundle(out_dir, changes)
    print(summary(out_dir, changes))
    return 0


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".", help="a path inside the repository")
    parser.add_argument("--base", help="branch or commit the change started from")
    parser.add_argument("--head", help="commit that has the change (default: HEAD)")
    parser.add_argument("--worktree", action="store_true",
                        help="compare against the working tree, untracked files included")
    parser.add_argument("--name", help="folder name for this walkthrough (default: branch)")
    parser.add_argument("--out", help="exact output folder, overriding the default")
    return parser.parse_args(argv)


def resolve_target(repo, args):
    if args.worktree and args.head:
        sys.exit("--worktree compares the working tree, so it can't be combined with --head")
    head = args.head or "HEAD"
    base = args.base or base_detection.detect_base(repo, head, allow_same=args.worktree)
    if base is None:
        sys.exit(f"No base found among {', '.join(base_detection.CANDIDATES)}; pass --base.")
    return {"base": base, "head": head, "worktree": args.worktree,
            "merge_base": git_reader.merge_base(repo, base, head)}


def collect_files(repo, target):
    text = git_reader.diff(repo, target["merge_base"], None if target["worktree"] else target["head"])
    if target["worktree"]:
        text += "".join(git_reader.untracked_diff(repo, p) for p in git_reader.untracked_paths(repo))
    files = diff_parser.parse_diff(text)
    flagged = git_reader.paths_with_attribute(repo, "linguist-generated", [f["path"] for f in files])
    return generated_files.mark_generated(files, flagged)


def default_out_dir(changes, name):
    label = name or changes["head"]["branch"] or changes["head"]["short"]
    return WALKTHROUGHS / slug(changes["repo"]["name"]) / slug(label)


def slug(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-") or "change"


def summary(out_dir, changes):
    stats, head = changes["stats"], changes["head"]
    lines = [f"Collected {stats['files']} files (+{stats['additions']} −{stats['deletions']}, "
             f"{stats['hunks']} hunks): {changes['base']['ref']} (merge-base "
             f"{changes['base']['short']}) → {head['short']}{' + working tree' if head['worktree'] else ''}",
             f"Walkthrough folder: {out_dir}", "Read index.md first; per-file diffs are in diffs/."]
    if changes["uncommitted"] and not head["worktree"]:
        lines.append("WARNING: uncommitted or untracked changes exist and are NOT included; "
                     "re-run with --worktree if they belong to this change.")
    generated = [f["path"] for f in changes["files"] if f["generated"]]
    if generated:
        lines.append(f"Generated files ({len(generated)}): {', '.join(generated[:5])}")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
