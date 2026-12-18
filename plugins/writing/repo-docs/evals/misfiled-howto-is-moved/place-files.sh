#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q && git config user.email jdoe@example.com && git config user.name "Jane Doe" && git add -A && git commit -qm init
