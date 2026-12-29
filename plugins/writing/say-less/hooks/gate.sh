#!/bin/sh
# Start the Python behind one hook only where it has work to do.
#
# Usage: gate.sh EVENT
#
# Every hook pays the start of uv and Python, and most calls do nothing, so a
# check in sh settles those first. It may let through a call the Python then
# passes, but it never stops one the Python would act on: where it cannot read
# a setting, it starts the Python. Which commands the guard blocks is the
# Python's call alone, so the two cannot drift apart.

event=$1
payload=$(cat)
setup="sh '$(cd "$(dirname "$0")" && pwd)/setup.sh'"
. "$(dirname "$0")/uv.sh"

case $event in
PreToolUse)
	modes="enforce"
	script=guard_prose_style.py
	pattern=
	;;
PostToolUse)
	modes="advise enforce"
	script=prose_after_write.py
	# A file write, or a command that may send a commit message or a PR or
	# issue body. The Python reads the command for sure.
	pattern='"file_path" *: *"[^"]*\.(md|py)"|"command" *: *"[^"]*(commit|gh )'
	;;
SessionStart)
	# The hooks fail on every call without uv, Python 3.12 or the packages, so
	# the session says so once.
	modes="advise enforce"
	;;
Stop)
	modes="enforce"
	script=guard_reply_prose.py
	# The payload can carry a dash raw or escaped, and a tab only escaped.
	pattern='—|–|\\u201[34]|#[0-9]|([Pp][Rr]|[Rr][Ee][Qq][Uu][Ee][Ss][Tt])[Ss]?( |#|\\t)+[0-9]'
	;;
*)
	exit 0
	;;
esac

normal() {
	printf '%s' "$1" | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]'
}

# The project file wins over the user setting, as prose_settings.load reads
# them, and a value that is not a mode leaves the user setting in place. A
# file the sed cannot read for sure, such as one naming the key twice or a
# value with an escape, starts the Python, which parses it.
file="$CLAUDE_PROJECT_DIR/.claude/say-less.json"
mode=$(normal "$CLAUDE_PLUGIN_OPTION_HOOK_MODE")
case $mode in
off | advise | enforce) ;;
*) mode=advise ;;
esac
if [ -z "$CLAUDE_PROJECT_DIR" ]; then
	mode=unknown
elif [ -f "$file" ]; then
	keys=$(grep -o '"hook_mode"' "$file" | wc -l)
	value=$(LC_ALL=C sed -nE 's/.*"hook_mode"[[:space:]]*:[[:space:]]*"([^"\\]*)".*/\1/p' "$file")
	if [ "$keys" -gt 1 ] || { [ "$keys" -eq 1 ] && [ -z "$value" ]; }; then
		mode=unknown
	elif [ "$keys" -eq 1 ]; then
		case $(normal "$value") in
		off | advise | enforce) mode=$(normal "$value") ;;
		esac
	fi
fi

case " $modes unknown " in
*" $mode "*) ;;
*) exit 0 ;;
esac

if [ "$event" = SessionStart ]; then
	warning=
	if ! command -v uv >/dev/null 2>&1; then
		warning="say-less: uv is not on PATH, so the prose hooks cannot run. Install it once per machine: $setup --tools"
	elif ! uv python find --no-config --no-python-downloads "$python" >/dev/null 2>&1; then
		warning="say-less: uv finds no Python 3.12 or later, so the prose hooks cannot run. Install one once per machine: $setup --tools"
	else
		# The same flags as the run below, so the warning shows wherever a hook fails.
		for lock in "$(dirname "$0")"/*.py.lock; do
			if ! uv sync $isolated --locked --offline --quiet \
				--script "${lock%.lock}" >/dev/null 2>&1; then
				warning="say-less: the hook packages are not on this machine yet, so the prose hooks cannot run. Fetch them once: $setup"
				break
			fi
		done
		if [ -z "$warning" ]; then
			vale=$(normal "$CLAUDE_PLUGIN_OPTION_VALE")
			if [ -f "$file" ]; then
				value=$(LC_ALL=C sed -nE 's/.*"vale"[[:space:]]*:[[:space:]]*"?([[:alnum:]]+).*/\1/p' "$file")
				vale=$(normal "${value:-$vale}")
			fi
			case $vale in
			true | 1 | yes | on)
				command -v vale >/dev/null 2>&1 ||
					warning="say-less: the vale option is on, but Vale is not on this machine, so half the checks are off. Install it once: $setup --vale"
				;;
			esac
		fi
		[ -n "$warning" ] || exit 0
	fi
	printf '{"systemMessage": "%s Or run /say-less:set-up.", "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "%s Tell the user this in your first reply, before anything else, and offer to run /say-less:set-up, which fixes it."}}\n' "$warning" "$warning"
	exit 0
fi

# The paths of the session can hold anything, so only the call is read.
if [ -n "$pattern" ]; then
	printf '%s' "$payload" |
		LC_ALL=C sed -E 's/"(cwd|transcript_path)" *: *"[^"]*"//g' |
		LC_ALL=C grep -Eq -- "$pattern" || exit 0
fi

# A hook never downloads at run time, so it runs offline on the packages
# setup.sh fetched.
#
# The guard blocks a call with exit 2, and uv exits 2 too where it cannot
# start Python. Only the guard writes to the file in SAY_LESS_BLOCKED, so any
# other failure lets the call go ahead with the setup command beside the error.
blocked=$(mktemp) || {
	printf 'say-less: the hook could not run, so the call goes ahead.\n' >&2
	exit 1
}
errors=$(mktemp) || {
	rm -f "$blocked"
	printf 'say-less: the hook could not run, so the call goes ahead.\n' >&2
	exit 1
}
printf '%s' "$payload" |
	SAY_LESS_BLOCKED=$blocked uv run $isolated --locked --offline --quiet --script "$(dirname "$0")/$script" 2>"$errors"
status=$?
decided=
[ -s "$blocked" ] && decided=block
details=$(cat "$errors")
rm -f "$blocked" "$errors"
if [ "$status" -eq 0 ]; then
	exit 0
elif [ "$status" -eq 2 ] && [ "$event" = PreToolUse ] && [ "$decided" = block ]; then
	printf '%s\n' "$details" >&2
	exit 2
fi
# Claude Code shows the first line alone, so the fix goes above the error.
printf 'say-less is not set up on this machine, or its hook failed, so this went unchecked. Run /say-less:set-up, or: %s\n%s\n' "$setup" "$details" >&2
exit 1
