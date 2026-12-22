#!/usr/bin/env bash
set -eu
git init -q
mkdir -p .claude
echo '{"reviewer": true}' > .claude/say-less.json
