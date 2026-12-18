#!/usr/bin/env python3
"""Pin down what is being reviewed and give the review its own checkout of it.

  prepare_target.py --repo PATH [--base REF] [--head REF] [--label NAME] [--root DIR]

Resolves head and base to commits, finds the merge-base, adds a detached git
worktree at the head commit inside the review folder, and writes target.json
and diff.patch there. It never fetches: fetch PR refs before calling it.
Prints the review folder on stdout; notes go to stderr.
"""
import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import base_ref
import change_stats
import git_cli
import json_files
from review_folder import ROOT, ReviewFolder

LOOKS_LIKE_SHA = re.compile(r"^[0-9a-f]{7,40}$")


def main(argv=None):
    args = parse_args(argv)
    repo = git_cli.toplevel(args.repo)
    target = resolve_target(repo, args)
    folder = ReviewFolder.for_change(target["repo"], target["label"], target["head_sha"], args.root)
    complete_target(folder, repo, target)
    json_files.write(folder.target, target)
    print(folder.path)
    print_notes(repo, args.head, target)
    return 0


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".", help="any path inside the repository")
    parser.add_argument("--base", help="the branch the change targets (default: guessed)")
    parser.add_argument("--head", default="HEAD", help="the commit or branch to review")
    parser.add_argument("--label", help="folder name, e.g. pr-412 (default: branch name)")
    parser.add_argument("--root", default=str(ROOT), help="where review folders live")
    return parser.parse_args(argv)


def resolve_target(repo, args):
    head_sha = git_cli.commit_sha(repo, args.head)
    base = args.base or base_ref.detect_base(repo, head_sha)
    if base is None:
        raise SystemExit("Could not guess the base branch. Pass --base.")
    return {"repo_path": repo, "repo": git_cli.origin_slug(repo) or Path(repo).name,
            "web_url": web_url(repo), "label": args.label or label_for(repo, args.head),
            "head_ref": args.head, "head_sha": head_sha,
            "base_ref": base, "base_sha": git_cli.commit_sha(repo, base),
            "merge_base": git_cli.merge_base(repo, base, head_sha),
            "head_on_remote": git_cli.is_on_a_remote(repo, head_sha),
            "prepared_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def web_url(repo):
    """https://github.com/owner/name when origin is on GitHub, for linking cited code."""
    slug = git_cli.origin_slug(repo)
    return f"https://github.com/{slug}" if slug and "github.com" in (git_cli.origin_url(repo) or "") else None


def label_for(repo, head):
    if head == "HEAD":
        return git_cli.current_branch(repo) or "detached"
    return f"commit-{head[:10]}" if LOOKS_LIKE_SHA.match(head) else head


def complete_target(folder, repo, target):
    base, head = target["merge_base"], target["head_sha"]
    folder.path.mkdir(parents=True, exist_ok=True)
    target["worktree"] = str(ensure_worktree(repo, folder.worktree, head))
    target["commits"] = git_cli.commit_log(repo, base, head)
    target["changed_files"] = change_stats.parse_numstat(git_cli.numstat(repo, base, head))
    folder.diff.write_text(git_cli.diff(repo, base, head), encoding="utf-8")


def ensure_worktree(repo, path, sha):
    if not path.exists():
        git_cli.add_worktree(repo, path, sha)
    elif git_cli.commit_sha(path, "HEAD") != sha:
        raise SystemExit(f"{path} is at another commit. Run cleanup_worktrees.py on this folder first.")
    return path


def print_notes(repo, head, target):
    files, added, deleted = change_stats.totals(target["changed_files"])
    note(f"{len(target['commits'])} commits, {files} files, +{added} -{deleted} "
         f"({target['base_ref']} @ {target['merge_base'][:10]} -> {target['head_sha'][:10]})")
    if head == "HEAD" and git_cli.has_uncommitted_changes(repo):
        note("Uncommitted changes in the repository are not part of this review.")
    if files == 0:
        note("The diff is empty: head adds nothing on top of the base.")


def note(message):
    print(message, file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
