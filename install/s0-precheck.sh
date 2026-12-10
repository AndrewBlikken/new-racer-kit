#!/bin/bash
# s0-precheck.sh, Remote Install v0 step S0 (Garage kit, 2026-12-10). Changes NOTHING: reads only and runs nothing as
# root (it asks sudo, with -n, whether a password is needed, after 'sudo -k' forgets any cached sudo login); no network
# beyond one DNS lookup and one HTTPS HEAD to the AI service's API. Prints one PASS/FAIL line per check and a RESULT.
#   bash s0-precheck.sh [--dir ~/garage]
set -u
DIR="$HOME/garage"
[ "${1:-}" = "--dir" ] && DIR="${2:-$DIR}"
fails=0
ok()  { echo "PASS  $1"; }
bad() { echo "FAIL  $1"; fails=$((fails + 1)); }

[ "$(id -u)" != 0 ] && ok "running as yourself ($(id -un)), not root" || bad "run this as yourself, not with sudo"

# The Review login is only separate if sudo needs YOUR password, which no AI seat knows.
if id -nG | tr ' ' '\n' | grep -qx sudo; then
  sudo -k 2>/dev/null
  if sudo -n true 2>/dev/null; then bad "sudo runs without asking your password; turn that off first (Review's separation depends on it)"
  else ok "sudo asks for your password"; fi
else bad "your login cannot use sudo (needed once, for step S2)"; fi

if [ -r /etc/os-release ]; then
  . /etc/os-release
  major="${VERSION_ID%%.*}"
  if [ "${ID:-}" = ubuntu ] && [ "${major:-0}" -ge 24 ] 2>/dev/null; then ok "Ubuntu ${VERSION_ID}"
  else bad "needs Ubuntu 24.04 or newer (found ${PRETTY_NAME:-unknown})"; fi
else bad "cannot tell which system this is (/etc/os-release missing)"; fi

free_gb=$(df -Pk "$HOME" | awk 'NR==2 {print int($4/1048576)}')
[ "${free_gb:-0}" -ge 5 ] && ok "${free_gb} GB free in your home folder" || bad "only ${free_gb:-0} GB free; needs 5"

if command -v timedatectl >/dev/null 2>&1; then
  [ "$(timedatectl show -p NTPSynchronized --value 2>/dev/null)" = yes ] && ok "clock is synced" \
    || bad "clock is not synced (turn on automatic date and time)"
else bad "cannot check the clock (timedatectl missing)"; fi

if getent hosts claude.ai >/dev/null 2>&1; then ok "internet name lookup works"; else bad "no internet name lookup"; fi
if command -v curl >/dev/null 2>&1; then
  # any HTTP answer at all proves the route (the API answers 404 to a bare HEAD; claude.ai answers 403 to curl)
  code=$(curl -sI -o /dev/null -w '%{http_code}' --max-time 8 https://api.anthropic.com 2>/dev/null)
  [ "${code:-000}" != 000 ] && ok "can reach the AI service (HTTP $code)" || bad "cannot reach api.anthropic.com"
else bad "curl is not installed"; fi

if command -v tailscale >/dev/null 2>&1; then
  tailscale status >/dev/null 2>&1 && ok "Tailscale is installed and up" || bad "Tailscale is installed but not up"
else bad "Tailscale is not installed"; fi

command -v claude >/dev/null 2>&1 && ok "Claude Code is installed" || echo "NOTE  Claude Code not installed yet (step S3 installs it)"

[ -e "$DIR" ] && bad "$DIR already exists (the kit never overwrites)" || ok "$DIR is free"

if [ "$fails" -eq 0 ]; then echo "RESULT: S0 PASS, ready for S1"
else echo "RESULT: S0 FAIL ($fails); fix the FAIL lines, then run this again"; exit 1; fi
