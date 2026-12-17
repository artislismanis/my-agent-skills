#!/bin/sh
# Fetch the packages each locked script needs, once per machine.
#
# Usage: sh setup.sh
#
# The hooks run offline, so they fail until this has run. `--locked` installs
# only the versions in each lock file, and `uv` checks every one by its hash.

set -e
hooks=$(cd "$(dirname "$0")" && pwd)
. "$hooks/uv.sh"
root=$(dirname "$hooks")
for lock in "$root"/hooks/*.py.lock "$root"/skills/*/scripts/*.py.lock; do
	uv sync $isolated --locked --quiet --script "${lock%.lock}"
done
echo "say-less: the hook packages are ready."
