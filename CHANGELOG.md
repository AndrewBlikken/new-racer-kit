# What's new in the Garage kit

Releases add and update files, but never delete any. If a file stops being part of the kit, these notes will say so.

## v1.5 (changes since v1.4)

A first-timer walked v1.4 step by step and found 13 places to stall. v1.5 fixes them, starting with the two biggest.

### The two big gaps
- **How the seats reach your Sheet.** v1.4 never said. Now K1 step 5 does: connect Google Sheets and Google Drive in claude.ai (Settings > Connectors), and every seat signed in with that Claude account gets them. Check with `/mcp`. This is also why a Console (API) account is no longer listed: it doesn't bring the connectors with it.
- **How each seat connects to Discord.** v1.4 said "run the Discord setup command" without naming one. Now K6 section 3 gives every command: install Bun and the Discord plugin once per login, then run `install/s5-radio.sh` for each seat (the token goes into a hidden prompt, never a chat) and `install/s6-seats.sh` for the start commands. You talk to each seat in a direct message with its bot. Seat channels are gone. The server keeps #tow-truck for a helper.

### Smaller fixes
- "Linux login" and "Claude account" are now named apart: Review gets its own Linux login and shares your Claude account.
- If a busy crew hits your plan's limit, close Review until a grade is waiting.
- Step 0 gives a `wget` line if curl is missing, and says to open a new terminal if `claude` isn't found.
- K6 shows how to find your Discord user ID (Developer Mode, Copy User ID).
- Step 6 says how to switch to review (`sudo -iu review`), and that review downloads its own copy of the kit.
- Seats start with `~/garage/bin/start-<seat>`. Leave their terminals open and stay logged in; a lock screen is fine.
- Step 10 gives a safe first review: a tiny read-only disk-space script run with sudo.
- The README and K5 say plainly that, with one Google connection, "only Review writes the Ledger" is a rule, not a lock.
- garage-setup.sh's "Next steps" list points to the start commands. Nothing else in the script changed.
- New troubleshooting lines in K1: command not found, a quiet seat, and a seat that can't see the Sheet.
- The README's licence now covers every script in install/ (MIT), not only garage-setup.sh.
- K6 installs Bun in two steps, download then run, the same way K1 step 0 installs Claude Code.

### Already running v1.4?
If your seats already read and write your Sheet and answer you on Discord, you don't need to change anything.

## v1.4 (changes since v1.1)

The crew works the same way it did in v1.1. These changes make the steps clearer, close gaps that tripped people up, and make the files agree with each other.

### Before you start
- **You need a paid Claude plan.** Pro, Max, Ultra, Team or Enterprise, or a Claude Console (API) account. The free plan doesn't include Claude Code. v1.1 only said "Claude Code installed and signed in", which left this out.
- **One plan covers all three seats.** Navi, Chief and Review all sign in with the same Claude account. They share that plan's usage limits with your own Claude chats, so a busy crew uses them up faster.
- **Turn on two-factor sign-in for Discord.** Your Discord account is the remote for your crew, so lock it down first.

### The steps (K1-starter-guide.md)
- **New step 0: install Claude Code.** You install it yourself as your normal user (not root). Type the sign-in code yourself and never paste it into a chat or the Sheet. The steps now run 0 to 10.
- **A plain warning about the installer.** Claude Code's install script comes from Anthropic and is downloaded fresh each time. The kit doesn't pin its version. The guide tells you where Anthropic explains how to check the download.
- **Your Sheet has three tabs: Board, Ledger and Read me.** The Sheet template (K5) already said three, but the v1.1 guide said two. The guide now matches K5, and step 5 says what goes in each tab.
- **Your Discord server has four channels:** one for each seat (#navi, #chief, #review), plus #tow-truck, where a helper can step in. The Discord steps (K6) already said four, but the v1.1 guide said one per seat. The guide now matches K6.
- **Review installs its own copy of Claude Code.** In step 6, when you make Review's account, you do step 0 again as Review.
- **A new troubleshooting line:** if Claude Code won't sign in or won't run, check your plan.

### The other files
- **README.md** is rewritten for first-timers. It says who the kit is for, what you need and how long it takes. It explains the words you'll see (seat, Driver, Root, Board, Ledger, hash) and lists the four things that always wait for your yes.
- **garage-setup.sh** now tells you to make three tabs in its "Next steps" list, to match the guide. Nothing else in the script changed.
- **K5-sheet-template.md** lists every Review verdict: ACCEPT, ACCEPT with conditions, HOLD (not yet: fix it and send a new file), REJECT (no: don't do it) and NOTE. v1.1 left out REJECT.
- **K6-discord-steps.md** adds a note for guided installs. The `install/s5-radio.sh` script sets each seat to answer your direct messages only. To use the seat's channel too, do K6 step 3 yourself afterward.
- **install/** is unchanged. The README now says what this folder is for: five scripts for a guided install, when someone sets the kit up with you step by step. If you're setting up alone, skip it.
- **LICENSE** is unchanged.

### Already running v1.1?
You don't need to start again. If you followed the v1.1 guide, check these four things:
1. Your Claude plan is a paid one (see "Before you start").
2. Your Sheet has a Read me tab. Paste in the four lines from K5.
3. Discord two-factor sign-in is on.
4. You have a #tow-truck channel if you want a helper to be able to step in.

