"""Git queries for a review, plus the two writes it needs: adding and pruning worktrees.

Every function runs git in the given directory and returns plain Python values.
"""
import re
import subprocess

REMOTE_SLUG = re.compile(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$")
DIFF_ARGS = ("-c", "core.quotepath=off", "diff", "--no-color", "--no-ext-diff", "--find-renames")
LOG_FORMAT = "%H%x1f%an%x1f%ad%x1f%s%x1e"


class GitError(RuntimeError):
    """A git command failed; the message carries git's stderr."""


def run_git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def toplevel(path):
    return run_git(path, "rev-parse", "--show-toplevel").strip()


def ref_exists(repo, ref):
    try:
        run_git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    except GitError:
        return False
    return True


def commit_sha(repo, ref):
    return run_git(repo, "rev-parse", f"{ref}^{{commit}}").strip()


def merge_base(repo, base, head):
    return run_git(repo, "merge-base", base, head).strip()


def commits_between(repo, since, until):
    return int(run_git(repo, "rev-list", "--count", f"{since}..{until}").strip())


def current_branch(repo):
    name = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    return None if name == "HEAD" else name


def default_remote_branch(repo):
    """origin's default branch as 'origin/<name>', or None when origin/HEAD isn't set."""
    try:
        return run_git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip() or None
    except GitError:
        return None


def origin_url(repo):
    try:
        return run_git(repo, "remote", "get-url", "origin").strip()
    except GitError:
        return None


def origin_slug(repo):
    """'owner/name' of the origin remote, or None when there isn't one."""
    match = REMOTE_SLUG.search(origin_url(repo) or "")
    return f"{match.group(1)}/{match.group(2)}" if match else None


def is_on_a_remote(repo, sha):
    return bool(run_git(repo, "branch", "-r", "--contains", sha).strip())


def has_uncommitted_changes(repo):
    return bool(run_git(repo, "status", "--porcelain").strip())


def diff(repo, base, head):
    return run_git(repo, *DIFF_ARGS, base, head, "--")


def numstat(repo, base, head):
    return run_git(repo, *DIFF_ARGS, "--numstat", "-z", base, head, "--")


def commit_log(repo, since, until):
    """Commits in since..until, oldest first."""
    out = run_git(repo, "log", "--no-show-signature", "--reverse", "--date=short",
                  f"--format={LOG_FORMAT}", f"{since}..{until}")
    return [commit_record(entry) for entry in out.split("\x1e") if entry.strip()]


def commit_record(entry):
    sha, author, date, subject = entry.strip("\n").split("\x1f")
    return {"sha": sha, "author": author, "date": date, "subject": subject}


def show_file(repo, sha, path):
    """A file's text at a commit, or None when it doesn't exist there."""
    try:
        return run_git(repo, "show", f"{sha}:{path}")
    except GitError:
        return None


def add_worktree(repo, path, sha):
    run_git(repo, "worktree", "add", "--detach", str(path), sha)


def prune_worktrees(repo):
    run_git(repo, "worktree", "prune")
