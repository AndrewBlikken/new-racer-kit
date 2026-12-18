#!/bin/bash
# garage-office-setup.sh, Kit v1.8 r13. Gives the Chief and Navi their own Linux logins and their own copies of the
# kit, in one run, after garage-review-setup.sh (K1 step 7). Every office still signs in with your one Claude account.
#   sudo bash garage-office-setup.sh --name YOURNAME --sums KIT_HASH [--board SHEET_LINK]
#   bash garage-office-setup.sh --dry-run --name YOURNAME --sums KIT_HASH   (checks the kit, prints the plan; no sudo)
# In order, stopping at the first thing that fails:
#   1 copies the kit to a folder only root can read and checks it there: SHA256SUMS must have the fingerprint you
#     typed (from the release page), and every kit file must match it.
#   2 for each of chief and navi: makes the Linux login with no password (you reach it with: sudo -iu chief), unless
#     it exists already; if it exists and anything is running as it, STOP: close that office's terminals first.
#   3 copies the checked kit to /home/<office>/garage-kit, owned by that login (no office can read another's home);
#   4 runs the checked garage-setup.sh AS that login, so each office's rules are its own copy.
#   5 hands the Depot /srv/garage-hails to the Chief's login: the Chief writes, Review reads, nobody else.
#   6 (r13) the backup spool /srv/garage-backup: yours, 0755, with one folder per office (chief, navi, review), each
#     owned by that office and your group, 2750: each office writes its own seals there, only you read them. Every
#     office home is 0700 (r13, Ledger 815 FOUND 1).
# Review's login and the Depot must exist first (garage-review-setup.sh). No network. Never overwrites: if
# /home/<office>/garage-kit or /home/<office>/garage exists, or the spool is there with other owners or modes, it
# stops before changing anything.
# Then, by hand, for each of chief and navi: sudo -iu <office>; install Claude Code (K1 step 0); type exit, then
# sudo -iu <office> again (a fresh login finds claude), and sign in with your one Claude account; then
# bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_USER_ID
# Undo (your own acts): close each office's terminal first (or: sudo loginctl terminate-user chief navi), else the
#   delete stops with 'currently used by process'; then sudo deluser --remove-home chief; sudo deluser --remove-home navi;
#   sudo chown YOURLOGIN:review /srv/garage-hails (the Depot goes back to your own login);
#   sudo rm -r /srv/garage-backup/chief /srv/garage-backup/navi (their seals go with them)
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
[[ "$SUMS" =~ ^[0-9a-f]{64}$ ]] || { echo "STOP: --sums must be the kit's fingerprint (64 letters and digits) from its release page or printed card, typed by you"; exit 2; }
[ -z "$BOARD" ] || [[ "$BOARD" =~ ^https://docs\.google\.com/spreadsheets/d/[A-Za-z0-9_-]{20,80}(/[A-Za-z0-9_/#=?\&.-]{0,120})?$ ]] || { echo "STOP: --board must be your Sheet's link (https://docs.google.com/spreadsheets/d/...)"; exit 2; }
KIT="$(cd "$(dirname "$0")" && pwd)"
OFFICES="chief navi"
ARGS=(--name "$NAME"); [ -z "$BOARD" ] || ARGS+=(--board "$BOARD")
DROP=/srv/garage-hails
SPOOL=/srv/garage-backup

if [ -z "$DRY" ]; then
  [ "$(id -u)" = 0 ] || { echo "STOP: this one step needs admin: sudo bash garage-office-setup.sh --name $NAME --sums ..."; exit 2; }
  [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] || { echo "STOP: run it with sudo from your own login, not from a root shell"; exit 2; }
  case "$SUDO_USER" in chief|navi|review) echo "STOP: run it from your own login, not from an office's"; exit 2 ;; esac
  DG="$(id -gn "$SUDO_USER")"
fi

# r13: the backup spool. spool_ok runs before anything changes: a spool already there must be exactly what this
# script makes (yours 755; each office's folder office:your group 2750), else STOP. spool_make makes what is missing.
spool_ok() {
  if [ -e "$SPOOL" ] || [ -L "$SPOOL" ]; then
    [ -d "$SPOOL" ] && [ ! -L "$SPOOL" ] && [ "$(stat -c '%U:%G %a' "$SPOOL")" = "$SUDO_USER:$DG 755" ] || { echo "STOP: $SPOOL exists but is not a folder of yours with mode 755; nothing changed"; exit 1; }
  fi
  for o in "$@"; do
    p="$SPOOL/$o"
    if [ -e "$p" ] || [ -L "$p" ]; then
      [ -d "$p" ] && [ ! -L "$p" ] && [ "$(stat -c '%U:%G %a' "$p")" = "$o:$DG 2750" ] || { echo "STOP: $p exists but is not $o:$DG with mode 2750; nothing changed"; exit 1; }
    fi
  done
}
spool_make() {
  if [ ! -d "$SPOOL" ]; then
    mkdir -m 0755 "$SPOOL"; chown "$SUDO_USER:$DG" "$SPOOL"; chmod 0755 "$SPOOL"
    UNDO="${UNDO}  sudo rm -r $SPOOL\n"
  fi
  for o in "$@"; do
    p="$SPOOL/$o"
    if [ ! -d "$p" ]; then
      mkdir -m 2750 "$p"; chown "$o:$DG" "$p"; chmod 2750 "$p"
      case "$UNDO" in *"rm -r $SPOOL\n"*) ;; *) UNDO="${UNDO}  sudo rm -r $p\n" ;; esac
    fi
  done
}

# 1 stage and check: the checks run on root's own copy, never on a folder an office can write
umask 077
STAGE="$(mktemp -d)"
UNDO=""   # what this run made, as the lines that undo it (Crew 5932 MUST 2)
finish() {
  rc=$?
  rm -rf --one-file-system -- "$STAGE"
  if [ "$rc" != 0 ] && [ -n "$UNDO" ]; then
    echo "STOP came after changes. This run made the items below; to undo them, run these lines, then run this script again:"
    printf '%b' "$UNDO"
  fi
}
trap finish EXIT
S="$STAGE/kit"
mkdir "$S"
tar -C "$KIT" --exclude=./.git -cf - . | tar -C "$S" --no-same-owner --no-same-permissions -xf -
[ -z "$(find "$S" ! -type f ! -type d -print -quit)" ] || { echo "STOP: the kit folder holds a link or another special file; unpack a fresh copy of the kit"; exit 1; }
[ -f "$S/SHA256SUMS" ] || { echo "STOP: the kit has no SHA256SUMS; unpack a fresh copy of the kit"; exit 1; }
[ "$(sha256sum < "$S/SHA256SUMS" | cut -c1-64)" = "$SUMS" ] || { echo "STOP: the kit's SHA256SUMS is not the one whose fingerprint you typed; check you copied the fingerprint from the same release you downloaded (K1 step 4), or unpack a fresh copy"; exit 1; }
(cd "$S" && sha256sum --quiet --strict -c SHA256SUMS >/dev/null 2>&1) || { echo "STOP: a kit file does not match SHA256SUMS; unpack a fresh copy"; exit 1; }
LISTED="$(cut -c67- "$S/SHA256SUMS" | sort)"
HAVE="$(cd "$S" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | sort)"
[ "$LISTED" = "$HAVE" ] || { echo "STOP: the kit folder holds a file SHA256SUMS does not list, or lacks one it does; unpack a fresh copy"; exit 1; }
echo "1 kit checked: SHA256SUMS has your fingerprint and every file matches it"

if [ -n "$DRY" ]; then
  echo "DRY RUN: nothing changed. As root this would:"
  for o in $OFFICES; do
    if id "$o" >/dev/null 2>&1; then echo "  2 use the login '$o' (it exists; STOP if anything runs as $o)"; else echo "  2 adduser --disabled-password --gecos '' $o"; fi
    echo "  3 copy the checked kit to /home/$o/garage-kit, owned by $o"
    echo "  4 as $o: bash /home/$o/garage-kit/garage-setup.sh ${ARGS[*]}"
  done
  echo "  5 hand the Depot $DROP to the login 'chief' (the Chief writes, Review reads, nobody else)"
  echo "  6 make the backup spool $SPOOL (yours, 755) and a folder in it for chief, navi and review (each office's, your group, 2750)"
  exit 0
fi

# 2 before anything changes: Review and the Depot are there, and no office's folders are
id review >/dev/null 2>&1 && [ -f /home/review/garage/root.md ] || { echo "STOP: Review's login is not set up; run garage-review-setup.sh first (K1 step 6); nothing changed"; exit 1; }
[ -d "$DROP" ] && [ ! -L "$DROP" ] || { echo "STOP: the Depot $DROP is missing; run garage-review-setup.sh first (K1 step 6); nothing changed"; exit 1; }
for o in $OFFICES; do
  for p in "/home/$o/garage-kit" "/home/$o/garage"; do
    [ ! -e "$p" ] && [ ! -L "$p" ] || { echo "STOP: $p exists; nothing changed"; exit 1; }
  done
  if id "$o" >/dev/null 2>&1; then
    RUN=$(pgrep -u "$o" -l | head -n 5 | tr '\n' ' ' || true)  # pgrep finding nothing exits 1: pipefail must not end the run
    [ -z "$RUN" ] || { echo "STOP: something is running as $o: $RUN(process id and name); close that office's terminals and run this again"; exit 1; }
    # Crew 5932 SHOULD: an existing login is used only if it is no admin and its home is a plain folder
    ! id -nG "$o" | tr ' ' '\n' | grep -qx -E 'sudo|admin|wheel|root' || { echo "STOP: the login '$o' is an admin (in the sudo group); an office must not be; nothing changed"; exit 1; }
    [ -d "/home/$o" ] && [ ! -L "/home/$o" ] || { echo "STOP: /home/$o is not a plain folder; nothing changed"; exit 1; }
  fi
done
spool_ok chief navi review

for o in $OFFICES; do
  H="/home/$o"
  if id "$o" >/dev/null 2>&1; then
    echo "2 login '$o': exists, nothing running as it"
    WAS="$(stat -c '%a' "$H")"   # 813 nit 1: an existing home's mode gets its own undo line
    [ "$WAS" = 700 ] || UNDO="${UNDO}  sudo chmod $WAS $H\n"
  else
    adduser --disabled-password --gecos "" "$o" >/dev/null
    # way back for a login made here: close that office's terminal first, else deluser stops (Ledger 815 FOUND 2)
    UNDO="${UNDO}  sudo loginctl terminate-user $o; sudo deluser --remove-home $o\n"
    echo "2 login '$o': made, no password (reach it with: sudo -iu $o)"
  fi
  [ -d "$H" ] && [ ! -L "$H" ] || { echo "STOP: $H is not a plain folder"; exit 1; }
  chmod 0700 "$H"
  # 3 copy the checked kit
  mkdir -m 0700 "$H/garage-kit"
  case "$UNDO" in *"--remove-home $o\n"*) ;; *) UNDO="${UNDO}  sudo rm -r $H/garage-kit $H/garage\n" ;; esac
  cp -R --no-preserve=ownership "$S/." "$H/garage-kit/"
  chown -R -P "$o:$o" "$H/garage-kit"
  echo "3 checked kit copied to $H/garage-kit"
  # 4 setup as the office's own login
  SRC_RC=0
  SOUT=$(runuser -u "$o" -- env -i HOME="$H" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$H/garage-kit/garage-setup.sh" "${ARGS[@]}" 2>&1) || SRC_RC=$?
  if [ "$SRC_RC" != 0 ] || [ ! -f "$H/garage/root.md" ]; then
    STOPS=$(grep -E '^STOP' <<<"$SOUT" || true)
    if [ -n "$STOPS" ]; then head -n 3 <<<"$STOPS"; else tail -n 3 <<<"$SOUT"; fi
    echo "STOP: garage-setup.sh as $o did not make $H/garage (its line is above)"; exit 1
  fi
  echo "4 $o's garage made: $H/garage (its own copy; no other login can edit it)"
done

# 5 the Depot: the Chief's login writes, group review reads (setgid keeps new files in the group), others nothing
chown chief:review "$DROP"
chmod 2750 "$DROP"
echo "5 Depot handed to the Chief: $DROP (the Chief writes, Review reads; Review can't write there)"
spool_make chief navi review
echo "6 backup spool ready: $SPOOL, a folder each for chief, navi and review (each office seals there; only you read)"
echo "RESULT: OFFICE SETUP PASS. Next, by hand, for chief and then navi: sudo -iu chief, then K1 step 0 (install Claude"
echo "        Code; type exit and sudo -iu chief again; sign in with your one Claude account), then"
echo "        bash ~/garage-kit/garage-connect --owner YOUR_DISCORD_USER_ID"
