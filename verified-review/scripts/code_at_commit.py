"""File contents at the commits a review cites, read from git once each.

Evidence names its commit with `at`: "head" (default), "merge-base", "base",
or a full or abbreviated SHA.
"""
import git_cli


class CodeAtCommit:
    def __init__(self, target):
        self.repo = target["repo_path"]
        self.aliases = {"head": target["head_sha"], "merge-base": target["merge_base"],
                        "base": target["base_sha"]}
        self.cache = {}

    def sha(self, at):
        return self.aliases.get(at or "head", at)

    def lines(self, at, path):
        """The file's lines at a commit, or None when it doesn't exist there."""
        key = (self.sha(at), path)
        if key not in self.cache:
            text = git_cli.show_file(self.repo, *key)
            self.cache[key] = None if text is None else text.splitlines()
        return self.cache[key]

    def excerpt(self, at, path, first, last):
        """Lines first..last (1-based, inclusive), or None when the range isn't there."""
        lines = self.lines(at, path)
        if lines is None or not 1 <= first <= last <= len(lines):
            return None
        return lines[first - 1:last]


def normalized(lines):
    return [" ".join(line.split()) for line in lines if line.strip()]


def contains_quote(lines, quote):
    """True when the quote appears in the lines, ignoring indentation and blank lines."""
    wanted = "\n".join(normalized(str(quote).splitlines()))
    return bool(wanted) and wanted in "\n".join(normalized(lines))


def quoted_line_numbers(lines, quote, first):
    """Numbers of the lines whose text is part of the quote, for highlighting."""
    wanted = set(normalized(str(quote).splitlines()))
    return {first + offset for offset, line in enumerate(lines)
            if line.strip() and " ".join(line.split()) in wanted}
