#!/bin/sh
# Copies SRC/DEST into DEST on the ci-results branch and pushes it.
# Usage: publish-results.sh SRC DEST MESSAGE, with GH_TOKEN and GITHUB_REPOSITORY set.
set -eu
src="$1"; dest="$2"; msg="$3"
export GIT_AUTHOR_NAME=bench-ci GIT_COMMITTER_NAME=bench-ci
export GIT_AUTHOR_EMAIL=bench-ci@users.noreply.github.com GIT_COMMITTER_EMAIL=bench-ci@users.noreply.github.com
for attempt in 1 2 3; do
  rm -rf /tmp/results && mkdir /tmp/results && cd /tmp/results
  git init -q && git remote add origin "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
  if git fetch -q --depth 1 origin ci-results; then git checkout -q FETCH_HEAD -b ci-results; else git checkout -q --orphan ci-results; fi
  rm -rf "$dest" && mkdir -p "$(dirname "$dest")" && cp -r "$src/$dest" "$dest"
  git add -A
  git diff --cached --quiet && exit 0
  git commit -q -m "$msg"
  git push -q origin ci-results && exit 0
  sleep 5
done
exit 1
