#!/usr/bin/env bash
# Cases for SayLess.Negations and SayLess.HiddenClause. Exits non-zero if any
# case mismatches.
set -uo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

run_cases() {
  local rule=$1
  shift
  local -a cases=("$@")
  : >"$tmp/cases.md"
  for case in "${cases[@]}"; do
    printf '%s\n\n' "${case#*|}" >>"$tmp/cases.md"
  done
  local flagged
  flagged=$(uvx --from vale==3.31.0 vale --config="$root/.vale.ini" \
    --filter=".Name == \"$rule\"" --output=line "$tmp/cases.md" |
    cut -d: -f2 | sort -u)
  local line=1
  for case in "${cases[@]}"; do
    local want=${case%%|*}
    local got=pass
    grep -qx "$line" <<<"$flagged" && got=flag
    if [[ $got != "$want" ]]; then
      printf 'FAIL %s want=%s got=%s  %s\n' "$rule" "$want" "$got" "${case#*|}"
      fail=1
    fi
    line=$((line + 2))
  done
}

# A second negative makes a reader hold the first one open.
negations=(
  "flag|A preference it does not state is not a finding."
  "flag|A reply gets no checker and the pointer is not enough."
  "flag|An account holding no dealer_id has nothing to attribute."
  "flag|A request naming no account fails and writes nothing."
  # A repeated negative joined by and or or is one idea.
  "pass|The app needs no Spark and no Databricks Connect."
  "pass|The job never rounds such a value and never ignores it."
  "pass|The screen has no page edges and no print margins."
  # Two clauses carrying a negative each still make a reader hold one.
  "flag|No view matched the order, or the shipped order carries no region."
  # A sentence-initial negative counts, whatever its case.
  "flag|No diff holds the content and the run is not enough."
  "flag|Nothing joins them and the job is not told."
  "flag|Neither fault shows and the run is not blocked."
  # "neither ... nor" is one construction, so it counts once.
  "pass|Neither the checker nor you read a terminal reply."
  "pass|Neither fault shows in the diff or in CI."
  # One negative states the fact in the fewest words.
  "pass|The review changes nothing."
  "pass|These tests need no Databricks and take seconds."
  "pass|The app keeps no state in memory."
  "pass|Write no code comment."
)

# A relative clause with no "that" reads as the subject of the first verb.
hidden=(
  "flag|The job drops an event on a device no session row holds."
  "flag|The reader drops a column no field claims."
  "flag|The rules no checker reads take judgement."
  "pass|The job drops an event on a device that no session row holds."
  "pass|The review changes nothing."
  "pass|A request for an earlier month finds no session."
  "pass|The app keeps no state in memory."
)

run_cases SayLess.Negations "${negations[@]}"
run_cases SayLess.HiddenClause "${hidden[@]}"

exit "$fail"
