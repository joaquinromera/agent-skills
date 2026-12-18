"""Assemble changes.json: the description of one change that the page and checks read."""
import datetime
from pathlib import Path

import git_reader


def describe(repo, target, files):
    return {
        "version": 1,
        "repo": repo_info(repo),
        "base": {"ref": target["base"], "merge_base": target["merge_base"],
                 "short": target["merge_base"][:8]},
        "head": head_info(repo, target),
        "collected_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "uncommitted": git_reader.has_uncommitted_changes(repo),
        "commits": git_reader.commit_log(repo, target["merge_base"], target["head"]),
        "stats": totals(files),
        "files": files,
    }


def repo_info(repo):
    slug = git_reader.origin_slug(repo)
    return {"toplevel": str(repo), "remote": slug,
            "name": slug.split("/")[-1] if slug else Path(repo).name}


def head_info(repo, target):
    sha = git_reader.commit_sha(repo, target["head"])
    branch = git_reader.current_branch(repo) if target["head"] == "HEAD" else None
    return {"ref": target["head"], "sha": sha, "short": sha[:8], "branch": branch,
            "worktree": target["worktree"]}


def totals(files):
    return {"files": len(files),
            "additions": sum(record["additions"] for record in files),
            "deletions": sum(record["deletions"] for record in files),
            "hunks": sum(len(record["hunks"]) for record in files)}
