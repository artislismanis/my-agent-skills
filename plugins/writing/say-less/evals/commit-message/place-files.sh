#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q && git -c user.email=t@example.com -c user.name=t add load.py NOTES.txt && git -c user.email=t@example.com -c user.name=t commit -qm "Add loader"
printf "def total(rows):\n    return sum(r['amount'] for r in rows if r['amount'] is not None)\n" > load.py
git add load.py
