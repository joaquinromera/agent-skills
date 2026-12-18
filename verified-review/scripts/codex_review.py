#!/usr/bin/env python3
"""Run the Codex adversarial review on the review's worktree and save the result.

  codex_review.py <review-folder> [--model MODEL] [--focus TEXT]

Uses the newest installed codex plugin's companion script. Always writes
raw/codex.json: {"status": "ok", "payload": ...} with Codex's JSON payload
(findings are under payload.result.findings), or {"status": "failed", "note": ...}.
Codex's stderr goes to raw/codex.stderr.txt. Exit code 0 only when Codex returned
a parsed review. Run it in the background: a review takes minutes. Any failure,
a timeout or a crash included, still writes raw/codex.json, so the review goes on.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import json_files
from review_folder import ReviewFolder


def config_home(environ=os.environ):
    """The config folder of the session in use: a second profile names its own, else ~/.claude."""
    return Path(environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


PLUGIN_HOME = config_home() / "plugins"
CACHED = "cache/openai-codex/codex/*/scripts/codex-companion.mjs"
MARKETPLACE = "marketplaces/openai-codex/plugins/codex/scripts/codex-companion.mjs"
PLUGIN_DATA = PLUGIN_HOME / "data" / "codex-openai-codex"
TIMEOUT_SECONDS = 30 * 60


def main(argv=None):
    args = parse_args(argv)
    folder = ReviewFolder(args.folder)
    try:
        return review(folder, args)
    except subprocess.TimeoutExpired:
        return save_failure(folder, f"Codex didn't finish in {TIMEOUT_SECONDS // 60} minutes "
                                    "(out of quota or stuck?).")
    except Exception as error:  # Codex is optional: never let it stop the review
        return save_failure(folder, f"Codex review crashed: {type(error).__name__}: {error}")


def review(folder, args):
    target = json_files.read(folder.target)
    companion = find_companion(PLUGIN_HOME)
    if companion is None:
        return save_failure(folder, "The codex plugin isn't installed. Run /codex:setup.")
    why_not = readiness_problem(companion, target["worktree"])
    if why_not:
        return save_failure(folder, why_not)
    return save_review(folder, run_review(companion, target, args.model, args.focus))


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="the review folder printed by prepare_target.py")
    parser.add_argument("--model", default="", help="the Codex model; empty means Codex's own default")
    parser.add_argument("--focus", default="", help="what Codex should weigh: goal and hard spots")
    return parser.parse_args(argv)


def find_companion(plugin_home):
    """The companion script of the newest cached plugin version, else the marketplace copy."""
    cached = sorted(plugin_home.glob(CACHED), key=lambda path: version_key(path.parts[-3]))
    if cached:
        return cached[-1]
    fallback = plugin_home / MARKETPLACE
    return fallback if fallback.exists() else None


def version_key(text):
    return tuple(int(part) if part.isdigit() else 0 for part in text.split("."))


def readiness_problem(companion, cwd):
    """None when Codex is installed and logged in, else what the user should do."""
    result = node(companion, "setup", "--json", "--cwd", cwd)
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError:
        return f"Codex setup check failed: {result.stderr.strip()[:300]}"
    if report.get("ready"):
        return None
    return "Codex isn't ready: " + " ".join(report.get("nextSteps") or ["run /codex:setup"])


def review_args(target, model, focus):
    args = ["adversarial-review", "--json", "--cwd", target["worktree"], "--base", target["merge_base"]]
    return args + (["--model", model] if model else []) + ([focus] if focus.strip() else [])


def run_review(companion, target, model, focus):
    return node(companion, *review_args(target, model, focus))


def node(companion, *args):
    env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(PLUGIN_DATA)}
    return subprocess.run(["node", str(companion), *args], capture_output=True, text=True, env=env,
                          timeout=TIMEOUT_SECONDS)


def save_review(folder, result):
    (folder.raw).mkdir(parents=True, exist_ok=True)
    (folder.raw / "codex.stderr.txt").write_text(result.stderr, encoding="utf-8")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return save_failure(folder, f"Codex exited {result.returncode} without JSON: {result.stderr.strip()[-400:]}")
    if not payload.get("result"):
        return save_failure(folder, f"Codex returned no parsed review: {payload.get('parseError')}", payload)
    json_files.write(folder.raw / "codex.json", {"status": "ok", "payload": payload})
    print(summary(payload["result"]))
    return 0


def save_failure(folder, note, payload=None):
    folder.raw.mkdir(parents=True, exist_ok=True)
    json_files.write(folder.raw / "codex.json", {"status": "failed", "note": note, "payload": payload})
    print(f"Codex review failed: {note}")
    return 1


def summary(result):
    return f"Codex: {result.get('verdict')}, {len(result.get('findings') or [])} findings. {result.get('summary', '')}"


if __name__ == "__main__":
    sys.exit(main())
