#!/bin/sh
# Get this machine ready for the hooks, or say what it still needs.
#
# Usage: sh setup.sh [--check] [--tools] [--vale]
#
#   (none)   fetch the packages each locked script needs
#   --tools  first install uv and Python 3.12 where they are missing
#   --vale   install Vale last
#   --check  install nothing, and exit 1 where the hooks cannot run. With
#            --vale, a missing or untested Vale fails too
#
# The hooks run offline, so they fail until this has run. `--locked` installs
# only the versions in each lock file, and `uv` checks every one by its hash.

hooks=$(cd "$(dirname "$0")" && pwd)
. "$hooks/uv.sh"
root=$(dirname "$hooks")
vale_release=3.31.0
uv_release=0.14.0

say() {
	printf 'say-less: %s\n' "$1"
}

has_packages() {
	for lock in "$root"/hooks/*.py.lock "$root"/skills/*/scripts/*.py.lock; do
		uv sync $isolated --locked --offline --quiet \
			--script "${lock%.lock}" >/dev/null 2>&1 || return 1
	done
}

# Hand the hook a file with a dash in it, as Claude Code would.
hook_reports() {
	dir=$(mktemp -d) || return 1
	# `pr.md` gets a report in a skipped folder too, see the plugin README.
	printf 'One \342\200\224 two.\n' >"$dir/pr.md"
	report=$(printf '{"tool_name":"Write","tool_input":{"file_path":"%s/pr.md"},"cwd":"%s"}' "$dir" "$dir" |
		CLAUDE_PROJECT_DIR=$dir CLAUDE_PLUGIN_ROOT=$root \
			CLAUDE_PLUGIN_OPTION_HOOK_MODE=advise CLAUDE_PLUGIN_OPTION_VALE=false \
			CLAUDE_PLUGIN_OPTION_EXCLUDE='' sh "$hooks/gate.sh" PostToolUse 2>&1)
	status=$?
	rm -rf "$dir"
	[ "$status" -eq 0 ] && [ -n "$report" ]
}

check() {
	ready=0
	if has_packages; then
		say "packages: ok"
		if hook_reports; then
			say "test write: ok, the hook reported the fault"
		else
			say "test write: FAILED, the hook reported nothing"
			ready=1
		fi
	else
		say "packages: MISSING. Run: sh '$hooks/setup.sh'"
		ready=1
	fi
	found=$(vale --version 2>/dev/null | head -n 1)
	case $found in
	*" ${vale_release%.*}."*) say "Vale: ok, $found" ;;
	*)
		say "Vale: ${found:-not installed}. The \`vale\` option needs $vale_release. Run: sh '$hooks/setup.sh' --vale"
		[ -z "$want_vale" ] || ready=1
		;;
	esac
	return "$ready"
}

want_vale=
want_check=
want_tools=
for arg; do
	case $arg in
	--check) want_check=1 ;;
	--tools) want_tools=1 ;;
	--vale) want_vale=1 ;;
	*)
		say "unknown option $arg. Use --check, --tools or --vale." >&2
		exit 2
		;;
	esac
done
# Claude Code gives a hook the saved options, so `claude --init-only` needs no flag.
case ${CLAUDE_PLUGIN_OPTION_VALE:-} in
true | 1) want_vale=1 ;;
esac

has_python() {
	uv python find --no-config --no-python-downloads "$python" >/dev/null 2>&1
}

# Into a file first, so a download cut short never runs.
install_uv() {
	installer=$(mktemp) || return 1
	url=https://astral.sh/uv/$uv_release/install.sh
	if command -v curl >/dev/null 2>&1; then
		curl -LsSf "$url" -o "$installer"
	else
		wget -qO "$installer" "$url"
	fi && sh "$installer"
	status=$?
	rm -f "$installer"
	return "$status"
}

if [ -n "$want_tools" ] && [ -z "$want_check" ]; then
	command -v uv >/dev/null 2>&1 || install_uv
	if command -v uv >/dev/null 2>&1 && ! has_python; then
		uv python install --no-config 3.12
	fi
fi
if ! command -v uv >/dev/null 2>&1; then
	say "uv: MISSING. Run: sh '$hooks/setup.sh' --tools" >&2
	exit 1
fi
if ! has_python; then
	say "Python 3.12 or later: MISSING. Run: sh '$hooks/setup.sh' --tools" >&2
	exit 1
fi

if [ -n "$want_check" ]; then
	say "uv and Python: ok"
	check
	exit
fi

for lock in "$root"/hooks/*.py.lock "$root"/skills/*/scripts/*.py.lock; do
	if ! uv sync $isolated --locked --quiet --script "${lock%.lock}"; then
		say "could not fetch the packages for ${lock%.lock}. The error from uv is above." >&2
		exit 1
	fi
done
say "the hook packages are ready."

# The first `vale --version` downloads the binary, so a hook never waits for it.
if [ -n "$want_vale" ]; then
	if ! uv tool install --no-config --quiet "vale==$vale_release" || ! "$(uv tool dir --bin)/vale" --version; then
		say "could not install Vale. The error is above." >&2
		exit 1
	fi
	command -v vale >/dev/null 2>&1 ||
		say "Vale is in $(uv tool dir --bin), which is not on PATH. Run: uv tool update-shell" >&2
fi
