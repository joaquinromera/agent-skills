"""Per-file line counts of a change, parsed from `git diff --numstat -z`."""


def parse_numstat(raw):
    """[{path, old_path, added, deleted}] from -z numstat output.

    A plain entry is "added\\tdeleted\\tpath\\0". A rename leaves the path empty
    and follows with "old\\0new\\0". Binary files count "-", kept as None.
    """
    tokens, files, index = raw.split("\0"), [], 0
    while index < len(tokens) and tokens[index]:
        added, deleted, path = tokens[index].split("\t", 2)
        old_path = None
        if not path:
            old_path, path = tokens[index + 1], tokens[index + 2]
            index += 2
        files.append({"path": path, "old_path": old_path, "added": count(added), "deleted": count(deleted)})
        index += 1
    return files


def count(text):
    return None if text == "-" else int(text)


def totals(files):
    added = sum(entry["added"] or 0 for entry in files)
    deleted = sum(entry["deleted"] or 0 for entry in files)
    return len(files), added, deleted
