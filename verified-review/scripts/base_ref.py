"""Guess which branch a change started from when nobody names it."""
import git_cli

FALLBACKS = ("origin/develop", "origin/main", "origin/master", "develop", "main", "master")


def detect_base(repo, head):
    distances = {ref: distance(repo, ref, head) for ref in candidates(repo)}
    return closest_base(distances)


def candidates(repo):
    """origin's default branch first, then the usual names, keeping only refs that exist."""
    default = git_cli.default_remote_branch(repo)
    ordered = ([default] if default else []) + [ref for ref in FALLBACKS if ref != default]
    return [ref for ref in ordered if git_cli.ref_exists(repo, ref)]


def closest_base(distances):
    """The ref whose merge-base leaves the fewest commits before head.

    A ref with 0 commits ahead already contains head, so the change can't have
    started there. Ties go to the earlier ref, so the default branch wins.
    """
    viable = {ref: count for ref, count in distances.items() if count >= 1}
    return min(viable, key=viable.get) if viable else None


def distance(repo, ref, head):
    return git_cli.commits_between(repo, git_cli.merge_base(repo, ref, head), head)
