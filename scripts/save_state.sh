#!/usr/bin/env bash
# Speichert PAPER_DIR (Standard: paper) als einzelnen Commit auf den Branch paper-state.
set -e
D=$(mktemp -d)
cp -r "${PAPER_DIR:-paper}"/. "$D"/
W=$(mktemp -d)
git init -q "$W"
cp -r "$D"/. "$W"/
cd "$W"
git config user.name "github-actions"
git config user.email "github-actions@users.noreply.github.com"
git checkout -q -b paper-state
git add -A
git commit -q -m "Nachtbetrieb $(date -u +%FT%H:%M) [skip ci]"
git push -q --force "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" HEAD:refs/heads/paper-state
