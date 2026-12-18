"""Guess which branch a change started from when nobody names it."""
import git_reader

CANDIDATES = ("origin/develop", "origin/main", "origin/master", "develop", "main", "master")


def closest_base(distances, allow_same=False):
    """Pick the ref whose merge-base leaves the fewest commits before head.

    distances maps ref -> commits between its merge-base and head, in
    preference order. A ref with 0 commits ahead can't be where a committed
    change started, unless the change lives in the working tree (allow_same).
    Ties go to the earlier ref, so origin/develop wins for gitflow repos.
    """
    floor = 0 if allow_same else 1
    viable = {ref: count for ref, count in distances.items() if count >= floor}
    return min(viable, key=viable.get) if viable else None


def detect_base(repo, head, allow_same=False):
    distances = {ref: distance(repo, ref, head)
                 for ref in CANDIDATES if git_reader.ref_exists(repo, ref)}
    return closest_base(distances, allow_same)


def distance(repo, ref, head):
    return git_reader.commits_between(repo, git_reader.merge_base(repo, ref, head), head)
