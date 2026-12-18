"""Spot files whose changes come from tools: lockfiles, generated code, snapshots."""
from fnmatch import fnmatch
from pathlib import PurePosixPath

LOCKFILES = frozenset({
    "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock",
    "bun.lockb", "poetry.lock", "Pipfile.lock", "uv.lock", "pdm.lock", "Cargo.lock", "go.sum",
    "composer.lock", "Gemfile.lock", "mix.lock", "pubspec.lock", "Podfile.lock",
    "Package.resolved", "flake.lock", "packages.lock.json",
})
GENERATED_NAMES = ("*.min.js", "*.min.css", "*.map", "*_pb2.py", "*_pb2_grpc.py", "*_pb2.pyi",
                   "*.pb.go", "*.pb.cc", "*.pb.h", "*.g.dart", "*.generated.*", "*.snap")
GENERATED_DIRS = frozenset({"node_modules", "vendor", "__snapshots__", ".yarn"})
OMIT_ABOVE_LINES = 400


def looks_generated(path):
    parts = PurePosixPath(path).parts
    name = parts[-1] if parts else path
    return (name in LOCKFILES or any(fnmatch(name, pattern) for pattern in GENERATED_NAMES)
            or bool(GENERATED_DIRS.intersection(parts[:-1])))


def mark_generated(files, flagged=frozenset()):
    """Set record["generated"]; big generated diffs keep their hunks but drop the lines."""
    for record in files:
        record["generated"] = record["path"] in flagged or looks_generated(record["path"])
        if record["generated"]:
            drop_lines_if_large(record)
    return files


def drop_lines_if_large(record, limit=OMIT_ABOVE_LINES):
    size = sum(len(hunk["lines"]) for hunk in record["hunks"])
    if size > limit:
        for hunk in record["hunks"]:
            hunk["lines"] = []
        record["omitted_lines"] = size
