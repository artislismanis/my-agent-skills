#!/bin/sh
set -eu

plugin_root=$(cd -P "$(dirname "$0")/.." && pwd)
sync=$plugin_root/bin/sync-claude-config
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export CLAUDE_CONFIG_DIR="$tmp/config"
failed=0

fail() {
  echo "FAIL: $*"
  failed=1
}

marked() {
  "$sync" --list | sed -n 's/^  \[x\] \([^ ]*\).*/\1/p'
}

installed() {
  for f in "$CLAUDE_CONFIG_DIR"/rules/my-claude/*.md; do
    basename "$f" .md
  done
}

names=""
for f in "$plugin_root"/rules/*.md; do
  names="$names $(basename "$f" .md)"
done

mkdir "$CLAUDE_CONFIG_DIR"
first=$("$sync" --list)
second=$("$sync" --list)
[ "$first" = "$second" ] || fail "no choice: a second --list differs"
[ -z "$(ls -A "$CLAUDE_CONFIG_DIR")" ] || fail "no choice: --list wrote to the config folder"

listed=$(marked)
expected=$(echo "$names" | tr ' ' '\n' | grep -vx -e '' -e master-prompt)
[ "$listed" = "$expected" ] || fail "no choice: marked $listed"
heading=$(echo "$first" | head -n 1)
[ "$heading" = "Selected rules (no selection saved, so every default rule):" ] ||
  fail "no choice: heading is '$heading'"

"$sync" >/dev/null
[ "$listed" = "$(installed)" ] || fail "no choice: marks differ from a plain run"

# Saved choices: every rule, then a seeded sample. Bit i of n picks rule i.
set -- $names
last=$(((1 << $#) - 1))
sample=$(awk -v last="$last" 'BEGIN { srand(60); for (i = 0; i < 30; i++) print 1 + int(rand() * last) }')
for n in $last $sample; do
  choice=""
  i=0
  for name in $names; do
    [ $((n >> i & 1)) -eq 0 ] || choice="$choice${choice:+,}$name"
    i=$((i + 1))
  done
  rm -rf "$CLAUDE_CONFIG_DIR"
  "$sync" --only "$choice" >/dev/null
  saved=$(ls -lAR "$CLAUDE_CONFIG_DIR")
  first=$("$sync" --list)
  second=$("$sync" --list)
  [ "$first" = "$second" ] || fail "$choice: a second --list differs"
  [ "$saved" = "$(ls -lAR "$CLAUDE_CONFIG_DIR")" ] || fail "$choice: --list wrote to the config folder"
  listed=$(marked)
  [ "$listed" = "$(echo "$choice" | tr ',' '\n')" ] || fail "$choice: marked $listed"
  rm -rf "$CLAUDE_CONFIG_DIR/rules"
  "$sync" >/dev/null
  [ "$listed" = "$(installed)" ] || fail "$choice: marks differ from a plain run"
done

[ "$failed" -eq 0 ] && echo "PASS: --list, with and without a saved choice"
exit "$failed"
