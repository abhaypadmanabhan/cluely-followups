#!/bin/sh
# Use with the real CLI once signed in:
#   cluely sessions watch --on end --exec ./watch-hook.sh
# CLUELY_SESSION_ID is set by `cluely sessions watch` (see cluely-cli README).
set -eu
: "${CLUELY_SESSION_ID:?run via: cluely sessions watch --on end --exec ./watch-hook.sh}"
mkdir -p out
cluely sessions get "$CLUELY_SESSION_ID" --json | python3 -I "$(dirname "$0")/followups.py" > "out/$CLUELY_SESSION_ID.md"
echo "wrote out/$CLUELY_SESSION_ID.md"
