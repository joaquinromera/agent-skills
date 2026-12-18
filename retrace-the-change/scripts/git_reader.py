"""Read-only git queries used to collect a change.

Every function runs git inside the repository and returns plain Python values.
Nothing here writes to the repository.
"""
import re
import subprocess

DIFF_ARGS = ("-c", "core.quotepath=off", "diff", "--no-color", "--no-ext-diff",
             "--no-textconv", "--find-renames", "--src-prefix=a/", "--dst-prefix=b/")
LOG_FORMAT = "%H%x1f%h%x1f%an%x1f%ad%x1f%s%x1e"
REMOTE_SLUG = re.compile(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$")


class GitError(RuntimeError):
    """A git command failed; the message carries git's stderr."""


def run_git(repo, *args, ok_codes=(0,)):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode not in ok_codes:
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


def origin_slug(repo):
    """'owner/name' of the origin remote, or None when there isn't one."""
    try:
        url = run_git(repo, "remote", "get-url", "origin").strip()
    except GitError:
        return None
    match = REMOTE_SLUG.search(url)
    return f"{match.group(1)}/{match.group(2)}" if match else None


def diff(repo, base, head=None):
    """Unified diff from base to head, or to the working tree when head is None."""
    return run_git(repo, *DIFF_ARGS, *([base] if head is None else [base, head]), "--")


def untracked_paths(repo):
    listing = run_git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    return [path for path in listing.split("\0") if path]


def untracked_diff(repo, path):
    """A diff that adds an untracked file, so it reads like a committed new file."""
    return run_git(repo, *DIFF_ARGS, "--no-index", "/dev/null", path, ok_codes=(0, 1))


def has_uncommitted_changes(repo):
    return bool(run_git(repo, "status", "--porcelain").strip())


def commit_log(repo, since, until):
    """Commits in since..until, oldest first."""
    out = run_git(repo, "log", "--no-show-signature", "--reverse", "--date=short",
                  f"--format={LOG_FORMAT}", f"{since}..{until}")
    return [commit_record(entry) for entry in out.split("\x1e") if entry.strip()]


def commit_record(entry):
    sha, short, author, date, subject = entry.strip("\n").split("\x1f")
    return {"sha": sha, "short": short, "author": author, "date": date, "subject": subject}


def paths_with_attribute(repo, attribute, paths):
    """The subset of paths where a git attribute (e.g. linguist-generated) is set."""
    if not paths:
        return set()
    fields = run_git(repo, "check-attr", "-z", attribute, "--", *paths).split("\0")
    triples = zip(fields[0::3], fields[2::3])
    return {path for path, value in triples if value in ("set", "true")}
