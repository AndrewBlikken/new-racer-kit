#!/bin/bash
# s6-seats.sh, Remote Install v0 step S6 (Garage kit, 2026-12-10). Writes one start command per seat this login
# owns, into ~/garage/bin, after Kit v1's garage-setup.sh has made ~/garage. Run by the seat's own login:
#   bash s6-seats.sh            (an office's own login, chief, navi or review: makes its one start command;
#                                before r12, yourself: makes start-chief and start-navi)
# r13: in an office's own login, its start command also runs 'garage-backup seal' once before Claude Code opens.
# Each start command opens that seat in its own folder with its own Discord bot (S5) and nothing else. No sudo, no
# network, nothing started by this script. Undo: delete ~/garage/bin.
set -euo pipefail
[ "$(id -u)" != 0 ] || { echo "STOP: run as yourself, not with sudo"; exit 2; }
G="$HOME/garage"
[ -d "$G/seats" ] || { echo "STOP: $G/seats missing; run Kit v1 garage-setup.sh first"; exit 1; }
case "$(id -un)" in chief|navi|review) SEATS="$(id -un)"; OWN=1 ;; *) SEATS="chief navi"; OWN="" ;; esac
mkdir -p "$G/bin"
for s in $SEATS; do
  [ -d "$G/seats/$s" ] || { echo "STOP: $G/seats/$s missing"; exit 1; }
  [ -s "$HOME/.claude/channels/discord-$s/.env" ] || { echo "STOP: no bot token for $s yet; run s5-radio.sh --seat $s"; exit 1; }
  f="$G/bin/start-$s"
  [ -e "$f" ] && { echo "STOP: $f exists already"; exit 1; }
  cat > "$f" <<EOF
#!/bin/bash
# start-$s: open the $s seat with its own Discord bot. Made by s6-seats.sh (Remote Install v0).
cd "\$HOME/garage/seats/$s" || exit 1
export DISCORD_STATE_DIR="\$HOME/.claude/channels/discord-$s"
# static: the access list is read once at start, so nothing said in a chat can change who may talk to this seat
export DISCORD_ACCESS_MODE=static
EOF
  if [ -n "$OWN" ]; then   # r13 (spec f9c8b230 item 7): an office in its own login seals its Garage for your backup at start
    cat >> "$f" <<'EOF'
# r13: seal this office's Garage to your backup key (no secret, no drive; one RESULT or STOP line in seal.log)
"$HOME/garage/bin/garage-backup" seal >> "$HOME/garage/seal.log" 2>&1 || true
EOF
  fi
  echo 'exec claude --channels plugin:discord@claude-plugins-official' >> "$f"
  chmod 755 "$f"
  echo "made: $f"
done
echo "RESULT: S6 PASS. Start each office in its own terminal window: $(for s in $SEATS; do printf '~/garage/bin/start-%s  ' "$s"; done)"
