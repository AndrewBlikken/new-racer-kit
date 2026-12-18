#!/bin/bash
# s2-accounts.sh, Remote Install v0 step S2 (Garage kit, 2026-12-10). The ONE root step. Run by the owner:
#   sudo bash s2-accounts.sh
# Makes the separate Review login 'review' (no password; the owner opens it with 'sudo -u review -i'), with a private
# home (750), so the builder's account cannot read or edit Review's copy of the rules. Nothing else: no packages, no
# services, no network, no keys. Stops if 'review' exists. Undo: sudo bash s2-undo.sh (keeps the home folder).
set -euo pipefail
stop() { echo "STOP: $*"; echo "RESULT: S2 STOP, nothing changed after this line"; exit 1; }
[ "$(id -u)" = 0 ] || stop "run it with sudo"
OWNER="${SUDO_USER:-}"
[ -n "$OWNER" ] && [ "$OWNER" != root ] || stop "run it as 'sudo bash s2-accounts.sh' from your own login"
id review >/dev/null 2>&1 && stop "a user named review exists already"
[ -e /home/review ] && stop "/home/review exists already"

adduser --disabled-password --gecos "Garage Review office" review >/dev/null
chmod 750 /home/review
echo "made: user review (uid $(id -u review)), home /home/review mode $(stat -c %a /home/review)"
echo "RESULT: S2 PASS. Open Review's login with:  sudo -u review -i"
