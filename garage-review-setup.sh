#!/bin/bash
# garage-review-setup.sh, Kit v1.7 r2. Gives Review its own Linux login and its own copy of the kit, in one run.
# This is the kit's one admin step, and you run it yourself, once, from the kit folder:
#   sudo bash garage-review-setup.sh --name YOURNAME --sums KIT_HASH [--board SHEET_LINK]
#   bash garage-review-setup.sh --dry-run --name YOURNAME --sums KIT_HASH   (checks the kit, prints the plan; no sudo)
# KIT_HASH is the kit's fingerprint (the sha256 of its SHA256SUMS file), typed by you. It is published OUTSIDE the
# kit, on the release page and the printed card, never in a kit file (a file inside would change the hash it names).
# What it does, and nothing else:
#   1 copies the kit into a fresh folder only root can open, and checks it THERE: SHA256SUMS must have the hash you
#     typed, every file must match SHA256SUMS, and nothing else may be in it (no extra file, no link). Else STOP.
#   2 makes the Linux login 'review' with no password (you reach it with: sudo -iu review), unless it exists already.
#     If it exists and anything is running as review, STOP: close Review's terminals first.
#   3 copies the checked kit to /home/review/garage-kit, owned by review (Review can't read your home folder);
#   4 runs the checked garage-setup.sh AS review, so Review's rules are its own copy, which your login can't edit.
#   5 (c9, cold read 2 G14) makes the hail drop /srv/garage-hails: yours to write, Review's to read, nobody else's.
#     The Chief copies every hailed file there; Review reads and hashes it there. Review can't write in it.
# Then, by hand: sudo -iu review; install Claude Code and sign in (K1 step 0); then
# bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_ID.
# No network. Never overwrites: if /home/review/garage-kit or /home/review/garage exists, it stops.
# Undo (your own acts): sudo deluser --remove-home review; then remove the folder /srv/garage-hails as admin
set -euo pipefail
NAME=""; BOARD=""; SUMS=""; DRY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="${2:-}"; shift 2 ;;
    --board) BOARD="${2:-}"; shift 2 ;;
    --sums) SUMS="${2:-}"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "STOP: unknown option $1 (use --name, --sums, --board, --dry-run)"; exit 2 ;;
  esac
done
[[ "$NAME" =~ ^[A-Za-z][A-Za-z\ \'-]{0,29}$ ]] || { echo "STOP: --name must be your first name (letters, 1-30)"; exit 2; }
[[ "$SUMS" =~ ^[0-9a-f]{64}$ ]] || { echo "STOP: --sums must be the kit's 64-letter fingerprint from its release page or printed card, typed by you"; exit 2; }
KIT="$(cd "$(dirname "$0")" && pwd)"
H=/home/review
ARGS=(--name "$NAME"); [ -z "$BOARD" ] || ARGS+=(--board "$BOARD")
DROP=/srv/garage-hails

if [ -z "$DRY" ]; then
  [ "$(id -u)" = 0 ] || { echo "STOP: this one step needs admin: sudo bash garage-review-setup.sh --name $NAME --sums ..."; exit 2; }
  [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] || { echo "STOP: run it with sudo from your own login, not from a root shell"; exit 2; }
  [ "$SUDO_USER" != review ] || { echo "STOP: run it from your own login, not from review"; exit 2; }
fi

# 1 stage and check (r2, Crew Chief 4134 F1): the checks run on root's own copy, never on the folder seats can write
umask 077
STAGE="$(mktemp -d)"
trap 'rm -rf --one-file-system -- "$STAGE"' EXIT
S="$STAGE/kit"
mkdir "$S"
# r4 (Press 4142 F1): a kit that was git-cloned holds .git; it is left out of the staged copy (never checked, never
# copied to Review), so a clone and a zip stage the same files. Everything else must still match SHA256SUMS exactly.
tar -C "$KIT" --exclude=./.git -cf - . | tar -C "$S" --no-same-owner --no-same-permissions -xf -
[ -z "$(find "$S" ! -type f ! -type d -print -quit)" ] || { echo "STOP: the kit folder holds a link or another special file; unpack a fresh copy of the kit"; exit 1; }
[ -f "$S/SHA256SUMS" ] || { echo "STOP: the kit has no SHA256SUMS; unpack a fresh copy of the kit"; exit 1; }
[ "$(sha256sum < "$S/SHA256SUMS" | cut -c1-64)" = "$SUMS" ] || { echo "STOP: the kit's SHA256SUMS is not the one whose fingerprint you typed; unpack a fresh copy"; exit 1; }
(cd "$S" && sha256sum --quiet --strict -c SHA256SUMS >/dev/null 2>&1) || { echo "STOP: a kit file does not match SHA256SUMS; unpack a fresh copy"; exit 1; }
LISTED="$(cut -c67- "$S/SHA256SUMS" | sort)"
HAVE="$(cd "$S" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | sort)"
[ "$LISTED" = "$HAVE" ] || { echo "STOP: the kit folder holds a file SHA256SUMS does not list, or lacks one it does; unpack a fresh copy"; exit 1; }
echo "1 kit checked: SHA256SUMS has your fingerprint and every file matches it"

if [ -n "$DRY" ]; then
  echo "DRY RUN: nothing changed. As root this would:"
  if id review >/dev/null 2>&1; then echo "  2 use the login 'review' (it exists; STOP if anything runs as review)"; else echo "  2 adduser --disabled-password --gecos '' review"; fi
  echo "  3 copy the checked kit to $H/garage-kit, owned by review"
  echo "  4 as review: bash $H/garage-kit/garage-setup.sh ${ARGS[*]}"
  echo "  5 make the hail drop $DROP (you write, review reads, nobody else)"
  exit 0
fi

# 2 the login (r2, Crew Chief 4134 F2: nothing under /home/review is written while review runs anything)
[ ! -e "$H/garage-kit" ] && [ ! -L "$H/garage-kit" ] || { echo "STOP: $H/garage-kit exists; nothing changed"; exit 1; }
[ ! -e "$H/garage" ] && [ ! -L "$H/garage" ] || { echo "STOP: $H/garage exists; nothing changed"; exit 1; }
[ ! -e "$DROP" ] && [ ! -L "$DROP" ] || { echo "STOP: $DROP exists; nothing changed"; exit 1; }
if id review >/dev/null 2>&1; then
  ! pgrep -u review >/dev/null || { echo "STOP: something is running as review; close Review's terminals and run this again"; exit 1; }
  echo "2 login 'review': exists, nothing running as it"
else
  adduser --disabled-password --gecos "" review >/dev/null
  echo "2 login 'review': made, no password (reach it with: sudo -iu review)"
fi
[ -d "$H" ] && [ ! -L "$H" ] || { echo "STOP: $H is not a plain folder"; exit 1; }

# 3 copy the checked kit
mkdir -m 0700 "$H/garage-kit"
cp -R --no-preserve=ownership "$S/." "$H/garage-kit/"
chown -R -P review:review "$H/garage-kit"
echo "3 checked kit copied to $H/garage-kit"

# 4 setup as review
runuser -u review -- env -i HOME="$H" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$H/garage-kit/garage-setup.sh" "${ARGS[@]}" >/dev/null
[ -f "$H/garage/root.md" ] || { echo "STOP: garage-setup.sh as review did not make $H/garage"; exit 1; }
echo "4 Review's garage made: $H/garage (its own copy; your login can't edit it)"
# 5 the hail drop: the Racer writes, group review reads (setgid keeps new files in the group), others nothing
mkdir -m 2750 "$DROP"
chown "$SUDO_USER:review" "$DROP"
chmod 2750 "$DROP"
echo "5 hail drop made: $DROP (you write, Review reads; Review can't write there)"
echo "RESULT: REVIEW SETUP PASS. Next, by hand: sudo -iu review, then K1 step 0 (Claude Code + sign-in), then"
echo "        bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_ID"
