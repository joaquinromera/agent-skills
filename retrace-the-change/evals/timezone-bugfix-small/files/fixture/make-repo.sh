#!/usr/bin/env bash
# Build this fixture as a git repository at <target>:
#   base/ becomes the first commit on main (also recorded as origin/main),
#   develop/files/ (if present) becomes one commit on develop (also origin/develop),
#   each commits/NN-*/files/ overlay becomes one commit on the BRANCH branch,
#   commits/NN-*/DELETE lists paths that commit removes,
#   uncommitted/ (if present) is copied over and left uncommitted.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
target="${1:?usage: make-repo.sh <target-dir>}"
mkdir -p "$target"
cd "$target"

export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME="Fixture Dev" GIT_AUTHOR_EMAIL="dev@example.com"
export GIT_COMMITTER_NAME="Fixture Dev" GIT_COMMITTER_EMAIL="dev@example.com"

day=19
commit() {
  day=$((day + 1))
  export GIT_AUTHOR_DATE="2026-10-${day}T10:00:00" GIT_COMMITTER_DATE="2026-10-${day}T10:00:00"
  git add -A
  git commit -qm "$1"
}

git init -q -b main
cp -R "$here/base/." .
commit "$(cat "$here/base.MESSAGE")"
git remote add origin "git@github.com:$(cat "$here/REMOTE").git"
git update-ref refs/remotes/origin/main main

if [ -d "$here/develop" ]; then
  git checkout -qb develop
  cp -R "$here/develop/files/." .
  commit "$(cat "$here/develop/MESSAGE")"
  git update-ref refs/remotes/origin/develop develop
fi

git checkout -qb "$(cat "$here/BRANCH")"
for step in "$here"/commits/*/; do
  if [ -d "$step/files" ]; then cp -R "$step/files/." .; fi
  if [ -f "$step/DELETE" ]; then xargs git rm -q < "$step/DELETE"; fi
  commit "$(cat "$step/MESSAGE")"
done

if [ -d "$here/uncommitted" ]; then cp -R "$here/uncommitted/." .; fi
echo "Built $(pwd) on branch $(git rev-parse --abbrev-ref HEAD)"
