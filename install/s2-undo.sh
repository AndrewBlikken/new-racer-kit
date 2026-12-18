#!/bin/bash
# s2-undo.sh, Remote Install v0: undo S2. Run by the owner: sudo bash s2-undo.sh
# Removes the login 'review' but KEEPS /home/review (deleting it is the owner's own separate choice).
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "STOP: run it with sudo"; exit 1; }
id review >/dev/null 2>&1 || { echo "RESULT: no way back needed (no user review)"; exit 0; }
pkill -u review 2>/dev/null || true
deluser review >/dev/null
echo "RESULT: S2 undone: user review removed; /home/review kept"
