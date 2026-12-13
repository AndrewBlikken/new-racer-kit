# Your Garage: starter guide
An AI crew that works on your computer, plans with you from your phone, and can't do anything that matters without your yes.
One evening to set up. Three seats. Four rules.

## What you need
- A Linux PC (Ubuntu works best) that can stay on.
- A paid Claude plan: Pro, Max, Ultra, Team or Enterprise. The free plan doesn't include Claude Code. A Claude Console (API) account can run Claude Code, but it doesn't bring your claude.ai connectors with it, so the seats couldn't reach your Sheet. On Team or Enterprise, your admin must turn on Discord channels and the Google connectors.
- A Google account (for your Sheet).
- A Discord account with two-factor sign-in turned on, and Discord on your phone.
- About three hours.

**Two kinds of account, don't mix them up.** A *Linux login* is a user on your PC. A *Claude account* is what you sign in to Claude with. Review gets its own Linux login (step 6), but every seat signs in with your one Claude account.

**One plan covers all three seats.** Anthropic's docs don't ask for a second subscription. But every seat and your own claude.ai chats share one plan's usage limits, so a busy crew uses them up faster. If you hit the limit, close Review's terminal while no grade is waiting, and open it again when one is.

## The three seats
- **Navi** plans with you. You talk to it from your phone. It keeps the to-do list on the Board and hands jobs to the Chief.
- **Chief** does the work on your computer. When a job touches one of the four things below, it stops and asks Review first.
- **Review** checks. It reads the exact file by its fingerprint (a sha256 hash) and writes ACCEPT or HOLD in the Ledger. It runs on its own Linux login, because a prompt alone doesn't hold a seat to its job (see "Read this before you trust Review" in the README).

**You are the Driver.** Only you say yes.

## The four rules (your Root)
Review grades it first, and you say yes, before anything that:
1. runs as root (admin),
2. touches a key, password or token,
3. spends money,
4. goes public.

Everything else the crew just does and writes down. At night the crew stays silent but keeps working.

## Steps 0 to 10
0. **Install Claude Code** on your PC, as your normal user (not root). In a terminal:
   `curl -fsSL https://claude.ai/install.sh -o claude-install.sh` (no curl? use `wget -O claude-install.sh https://claude.ai/install.sh`), then `bash claude-install.sh`, then `claude --version`. If it says "command not found", open a new terminal and try again.
   Run `claude` once and sign in with your Claude account in the browser; type the code it gives you yourself, and never
   paste it into a chat or the Sheet. Then type `/exit`.
   **Know this:** the install script is Anthropic's, downloaded fresh each time. This kit doesn't pin its version or check its fingerprint. To check the download yourself, follow "Binary integrity and code signing" on Anthropic's Claude Code setup page.
1. **Make your Sheet:** a Google Sheet in your own account with three tabs: Board, Ledger and Read me (see the Sheet template).
2. **Make your Discord server:** private, just for your Garage, with a #tow-truck channel for a helper (see the Discord steps, section 1).
3. **Make three bots,** one per seat (Discord steps, section 2). Keep each bot's token secret: it goes only into the hidden prompt in step 7, never into a chat or the Sheet.
4. **Run the installer** on your PC: `bash garage-setup.sh --name YOURNAME`. It makes one folder, `~/garage`, and prints what it did. It needs no admin rights and starts nothing. Quiet hours default to 22-06; add `--quiet 23-07` to change them. Undo: delete `~/garage`.
5. **Read `~/garage/root.md`,** your one-page rules, and paste your Sheet's link on its "Board link:" line. Paste the header rows from `board-template.csv` and `ledger-template.csv` into the Board and Ledger tabs, and the four Read me lines from the Sheet template into the Read me tab.
   **Let the seats reach your Sheet.** In a browser, sign in to claude.ai with your Claude account and open Settings > Connectors. Connect **Google Sheets** and **Google Drive**, using the Google account that owns your Sheet. Every seat signs in to Claude Code with that same Claude account, so the connectors show up in each seat by themselves. To check, type `/mcp` in a seat: the Google connectors should be listed.
6. **Give Review its own Linux login.** Make it yourself with `sudo adduser review`, then switch to it in a terminal with `sudo -iu review`. As review:
   - do step 0 again (Review gets its own copy of Claude Code and signs in with your same Claude account);
   - download the kit again, the same way you did the first time (review can't see your home folder, so it can't use your copy);
   - run `bash garage-setup.sh --name YOURNAME` from that copy.

   Review then holds its own copy of the rules, which the Chief's login can't edit. That's the point.
7. **Connect each seat to its bot and start it** (Discord steps, section 3). Then start each seat in its own terminal: `~/garage/bin/start-navi` and `~/garage/bin/start-chief` as you; for Review, open a terminal, type `sudo -iu review`, then `~/garage/bin/start-review`. **Leave the three terminals open and stay logged in.** Locking the screen is fine. Closing a terminal or logging out stops that seat.
8. **Say hello from your phone:** send Navi's bot a direct message. Navi should answer and post its first row on the Board.
9. **First job:** ask Navi for something small and safe, like "list what's using the most disk space". Watch the Chief do it and post a DONE row.
10. **First review:** ask for something that touches one of the four rules. A safe one: "write a tiny read-only script that shows free disk space, run with sudo". Watch the Chief stop, Review grade it in the Ledger, and wait for your yes.

You're done when you've messaged Navi from your phone and the Chief has done one real job on your box.

## If something goes wrong
- `claude: command not found`: open a new terminal. The installer adds Claude Code to your path for new terminals only.
- A seat is quiet: check that its terminal is still open, and that you started it with its start command, not plain `claude`.
- A seat can't see your Sheet: type `/mcp` in it. If the Google connectors are missing, check step 5, and check that the seat signed in with your claude.ai account, not a Console key.
- A seat asks you for a password or token in chat: say no. Tokens go only into the hidden prompt.
- `~/garage` already exists: the installer stops rather than overwrite it. Rename or delete the old folder first.
- Claude Code won't let you sign in or use it: check your plan. The free plan can't run Claude Code (see "What you need").
- Anything else: stop that seat (close its terminal) and ask your helper in the tow-truck channel.
