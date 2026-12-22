#!/usr/bin/env bash
set -eu
git init -q
mkdir -p .claude
echo '{"reviewer": true}' > .claude/say-less.json
# A grader reads only inside the run folder, so the draft lands there through a link.
mkdir -p run-notes "$HOME/.cache"
ln -s "$PWD/run-notes" "$HOME/.cache/run-notes"
echo 'run-notes/' >> .git/info/exclude
