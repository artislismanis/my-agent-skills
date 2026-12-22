#!/usr/bin/env bash
set -eu
case=$(cd "$(dirname "$0")" && pwd)
git init -q
cp "$case/files/README.md" "$case/files/checker.txt" .
git apply -R "$case/files/change.diff"
git -c user.email=t@example.com -c user.name=t add README.md
git -c user.email=t@example.com -c user.name=t commit -qm base
cp "$case/files/README.md" .
