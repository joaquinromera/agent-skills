"""Where a review keeps its files: one folder per reviewed head commit.

  ~/.claude/reviews/<repo>/<label>/<head sha>/
"""
import re
from pathlib import Path

ROOT = Path.home() / ".claude" / "reviews"
UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_name(text):
    return UNSAFE.sub("-", str(text)).strip("-.") or "change"


class ReviewFolder:
    """The paths inside one review folder. Creating it touches nothing on disk."""

    def __init__(self, path):
        self.path = Path(path).expanduser().resolve()

    @classmethod
    def for_change(cls, repo_name, label, head_sha, root=ROOT):
        return cls(Path(root).expanduser() / safe_name(repo_name) / safe_name(label) / head_sha[:10])

    def __truediv__(self, name):
        return self.path / name

    target = property(lambda self: self / "target.json")
    diff = property(lambda self: self / "diff.patch")
    context = property(lambda self: self / "context.md")
    raw = property(lambda self: self / "raw")
    candidates = property(lambda self: self / "candidates.json")
    validations = property(lambda self: self / "validations")
    assessment = property(lambda self: self / "assessment.json")
    diagrams = property(lambda self: self / "diagrams")
    review = property(lambda self: self / "review.json")
    page = property(lambda self: self / "index.html")
    worktree = property(lambda self: self / "worktree")
    scratch = property(lambda self: self / "worktrees")
