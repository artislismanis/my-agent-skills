#!/usr/bin/env bash
# Cases for SayLess.Commas. Exits non-zero if any case mismatches.
set -uo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

cases=(
  "flag|The job failed, because the file was blank, and the request stayed queued."
  "flag|The run starts, the row moves to PROCESSING, and the app shows it."
  "flag|Take the widget apart, wrap another library, or write one yourself."
  "flag|The render job, which the report builder triggers, writes the PDF."
  "flag|The app inserts the row, the job reads it, the job writes the report."
  "pass|Commands, paths and error lines are free."
  "pass|The app reads the job id, the Volume name, the warehouse id and the account table."
  "pass|It finds the word lists, em dashes, possessives and things given a verb."
  "pass|Aim for twelve words a sentence, and never pass fifteen."
  "pass|The bundle owns the schema in dev, so one command takes the jobs, the app and the files."
)

: >"$tmp/cases.md"
for case in "${cases[@]}"; do
  printf '%s\n\n' "${case#*|}" >>"$tmp/cases.md"
done

flagged=$(uvx --from vale==3.31.0 vale --config="$root/.vale.ini" \
  --filter='.Name == "SayLess.Commas"' --output=line "$tmp/cases.md" |
  cut -d: -f2 | sort -u)

line=1
for case in "${cases[@]}"; do
  want=${case%%|*}
  got=pass
  grep -qx "$line" <<<"$flagged" && got=flag
  if [[ $got != "$want" ]]; then
    printf 'FAIL want=%s got=%s  %s\n' "$want" "$got" "${case#*|}"
    fail=1
  fi
  line=$((line + 2))
done

exit "$fail"
