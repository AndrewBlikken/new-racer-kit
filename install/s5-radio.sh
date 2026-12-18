#!/bin/bash
# s5-radio.sh, Remote Install v0 step S5 (Garage kit, 2026-12-10). Gives ONE seat its own Discord bot.
# Run by the login that owns the seat (yourself for chief and navi; Review's login for review):
#   bash s5-radio.sh --seat chief|navi|review --owner YOUR_DISCORD_USER_ID
# It asks for that seat's bot token with a HIDDEN prompt (nothing shows on screen) and writes it only to
#   ~/.claude/channels/discord-SEAT/.env          (mode 600)
#   ~/.claude/channels/discord-SEAT/access.json   (mode 600): direct messages from YOUR Discord id only, no channels
# The token never passes through an AI seat, is never printed, and nothing is sent anywhere. Refuses to overwrite.
# Undo: delete the folder ~/.claude/channels/discord-SEAT (your own choice; this script never deletes).
set -euo pipefail
SEAT=""; OWNER=""
while [ $# -gt 0 ]; do
  case "$1" in
    --seat) SEAT="${2:-}"; shift 2 ;;
    --owner) OWNER="${2:-}"; shift 2 ;;
    *) echo "STOP: unknown option $1"; exit 2 ;;
  esac
done
[[ "$SEAT" =~ ^(chief|navi|review)$ ]] || { echo "STOP: --seat must be chief, navi or review"; exit 2; }
[[ "$OWNER" =~ ^[0-9]{17,20}$ ]] || { echo "STOP: --owner must be your Discord user id (17-20 digits)"; exit 2; }
[ "$(id -u)" != 0 ] || { echo "STOP: run as the office's own login, not with sudo"; exit 2; }
if [ "$SEAT" = review ] && [ "$(id -un)" != review ]; then echo "STOP: run the review office from Review's login"; exit 2; fi
if [ "$SEAT" != review ] && [ "$(id -un)" = review ]; then echo "STOP: Review's login runs only the review office"; exit 2; fi

D="$HOME/.claude/channels/discord-$SEAT"
[ -e "$D/.env" ] && { echo "STOP: $D/.env exists already; nothing changed"; exit 1; }
umask 077
mkdir -p "$D"
chmod 700 "$D"

printf 'Paste the %s bot token, then press Enter (it will not show): ' "$SEAT"
IFS= read -rs TOKEN
echo
[[ "$TOKEN" =~ ^[A-Za-z0-9._-]{50,100}$ ]] || { unset TOKEN; echo "STOP: that does not look like a bot token; nothing written"; exit 1; }
printf 'DISCORD_BOT_TOKEN=%s\n' "$TOKEN" > "$D/.env"
unset TOKEN
chmod 600 "$D/.env"

cat > "$D/access.json" <<EOF
{
  "dmPolicy": "allowlist",
  "allowFrom": ["$OWNER"],
  "groups": {},
  "pending": {}
}
EOF
chmod 600 "$D/access.json"
echo "wrote: $D/.env (mode $(stat -c %a "$D/.env"), token not shown) and $D/access.json (owner only)"
echo "RESULT: S5 PASS for $SEAT"
