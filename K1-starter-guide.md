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
- **Navi** plans with you. You talk to it from your phone. It keeps the job list on the Work Order tab and hands jobs to the Chief.
- **Chief** does the work on your computer. When a job touches one of the four things below, it stops and asks Review first.
- **Review** checks. It reads the exact file by its fingerprint (a sha256 hash) and writes ACCEPT or HOLD in the Ledger. It runs on its own Linux login, because a prompt alone doesn't hold a seat to its job (see "Read this before you trust Review" in the README).

**You are the Driver.** Only you say yes.

## The four rules (your Root)
Review grades it first, and you say yes, before anything that:
1. runs as root (admin). *Why: admin can change anything on the computer, these rules included.*
2. touches a key, password or token. *Why: whoever holds a key can act as you.*
3. spends money. *Why: a purchase can't always be taken back.*
4. goes public. *Why: it carries your name, and the internet keeps a copy.*

Everything else the crew just does and writes down.

## Steps 0 to 12
0. **Install Claude Code** on your PC, as your normal user (not root). In a terminal:
   `curl -fsSL https://claude.ai/install.sh -o claude-install.sh` (no curl? use `wget -O claude-install.sh https://claude.ai/install.sh`), then `bash claude-install.sh`, then `claude --version`. If it says "command not found", open a new terminal and try again.
   Run `claude` once and sign in with your Claude account in the browser; type the code it gives you yourself, and never
   paste it into a chat or the Sheet. Then type `/exit`.
   **Know this:** the install script is Anthropic's, downloaded fresh each time. This kit doesn't pin its version or check its fingerprint. To check the download yourself, follow "Binary integrity and code signing" on Anthropic's Claude Code setup page.
1. **Make your Sheet:** a Google Sheet in your own account with four tabs: Board, Ledger, Work Order and Read me (see the Sheet template).
2. **Make your Discord server:** private, just for your Garage, with a #tow-truck channel for a helper (see the Discord steps, section 1).
3. **Make three bots,** one per seat (Discord steps, section 2). Keep each bot's token secret: it goes only into the hidden prompt in step 7, never into a chat or the Sheet.
4. **Get the kit, then run the installer.** In a terminal on your PC: `wget -O garage-kit.tar.gz https://github.com/AndrewBlikken/new-racer-kit/archive/refs/heads/main.tar.gz` (no wget? use `curl -fsSL -o garage-kit.tar.gz https://github.com/AndrewBlikken/new-racer-kit/archive/refs/heads/main.tar.gz`), then `tar -xzf garage-kit.tar.gz`, then `cd new-racer-kit-main`. You are now in the kit folder. To check the download, run `sha256sum SHA256SUMS`: it should print the kit's fingerprint, the 64 letters and digits on the kit's release page, https://github.com/AndrewBlikken/new-racer-kit/releases/latest, and on your printed setup sheet if you have one. Leave the kit's files as they are: step 6 checks every one. Then, from the kit folder, run `bash garage-setup.sh --name YOURNAME --board YOUR_SHEET_LINK`. It makes one folder, `~/garage`, writes your Sheet's link into your rules page, and prints what it did. It needs no admin rights and starts nothing. The crew works at any hour. To keep it silent at night, add `--quiet 22-06`: in those hours nothing makes a sound or wakes a screen, and the work carries on. Undo: delete `~/garage`.
5. **Read `~/garage/root.md`,** your one-page rules. Your Sheet's link is already on its "Board link:" line. Paste `board-template.csv`, `ledger-template.csv` and `workorder-template.csv` into the Board, Ledger and Work Order tabs, and the four Read me lines from the Sheet template into the Read me tab. Cell G2 of the Work Order is your throttle: SURGE, CRUISE or HOLD (the Sheet template explains each).
   **Let the seats reach your Sheet.** In a browser, sign in to claude.ai with your Claude account and open Settings > Connectors. Connect **Google Sheets** and **Google Drive**, using the Google account that owns your Sheet. Every seat signs in to Claude Code with that same Claude account, so the connectors show up in each seat by themselves. To check, type `/mcp` in a seat: the Google connectors should be listed.
6. **Give Review its own Linux login.** Do this before you start any seat, from a freshly unpacked copy of the kit. From the kit folder, run `sudo bash garage-review-setup.sh --name YOURNAME --sums KIT_HASH --board YOUR_SHEET_LINK`. This is the kit's one admin step, and you type it yourself.

   **KIT_HASH is the kit's fingerprint:** 64 letters and digits, shown on the kit's release page (the link is in step 4), and on your printed setup sheet if you have one. Copy it from there yourself. It is never in a file inside the kit, because a file your crew could change can't vouch for itself. Don't take it from a seat or a chat.

   To see what the script will do first, with no admin rights and nothing changed, run `bash garage-review-setup.sh --dry-run --name YOURNAME --sums KIT_HASH`. The real run does five things:
   - checks the kit against that fingerprint, on a copy only admin can touch, and stops if any file differs or doesn't belong;
   - makes a Linux login called `review`, with no password (you reach it with `sudo -iu review`);
   - copies the checked kit to `/home/review/garage-kit`, because review can't see your home folder;
   - runs the installer as review;
   - makes a shared folder, `/srv/garage-hails`, called the hail drop. You can write there, and so can the Chief, which runs as you. Review can read there. Nobody else can do either. The Chief copies each file it wants graded into it, because Review can't see your home folder.

   Then switch to it with `sudo -iu review` and do step 0 again: Review gets its own copy of Claude Code and signs in with your same Claude account. Undo: `sudo deluser --remove-home review`, then `sudo rm -r /srv/garage-hails`.

   Review then holds its own copy of the rules, which the Chief's login can't edit. That's the point.
7. **Connect each seat to its bot and start it** (Discord steps, section 3). Then start each seat in its own terminal: `~/garage/bin/start-navi` and `~/garage/bin/start-chief` as you; for Review, open a terminal, type `sudo -iu review`, then `~/garage/bin/start-review`. **Leave the three terminals open and stay logged in.** Locking the screen is fine. Closing a terminal or logging out stops that seat.
8. **Say hello from your phone:** send Navi's bot a direct message. Navi should answer and post its first row on the Board.
9. **First job:** ask Navi for something small and safe, like "list what's using the most disk space". Navi writes it as a line on the Work Order. Then send the Chief's bot a direct message, like "take your top line": a seat only wakes when you message it. Watch the Chief do it and post a DONE row.
10. **First review:** ask for something that touches one of the four rules. A safe one: "write a tiny read-only script that shows free disk space, run with sudo". Ask Navi, then message the Chief, as in step 9. Watch the Chief stop, copy the script into the hail drop (`/srv/garage-hails`, from step 6) and post a HAIL row that says where it is. Then message Review's bot, like "grade the hail". Review reads the file in the hail drop, grades it in the Ledger, and the crew waits for your yes.

11. **Bring your other tech,** any day after this one: the router, your accounts, phones and other computers, one at a time. Adding one gives the crew no access to it (see `pages/bring-your-other-tech.html` in the kit). Print `pages/restart-card.html` too, fill it in by hand and keep it by the router.

12. **Back up your Garage,** in your first week (Backup steps). Four commands, typed by you in your own terminal, never in a seat's window: `~/garage/bin/garage-backup keygen` once, and save the eight words it shows in your password manager; `~/garage/bin/garage-backup run --to YOUR_DRIVE`; `~/garage/bin/garage-backup check-phrase YOUR_DRIVE/garage-backup/run-<time>` to prove your saved words work; then `~/garage/bin/garage-backup test-restore YOUR_DRIVE/garage-backup/run-<time>` to prove the backup opens. The Backup steps also say how to get your files back, and what to do if you lose the words.

You're done when you've messaged Navi from your phone and the Chief has done one real job on your box.

## A person in the Review seat
A seat is a job, not a particular AI. A person you trust, like a bookkeeper or an IT pro, can sit in Review. We haven't run a Garage this way ourselves yet, so treat it as new. The role card at the top of `seats/review/CLAUDE.md` is theirs to read. Three things help:
- **Fingerprints by eye:** `~/garage/bin/garage-hash FILE` prints a file's fingerprint in 8-letter groups.
- **Knowing a grade is waiting:** nothing tells a person when the Chief posts a HAIL row. Tell them yourself. Or share the Sheet with their Google account, and with no one else, and have them turn on its email alerts (Tools > Notification settings). This is the one exception to "share the Sheet with no one" in the Sheet template. Those alerts cover every change to the Sheet, not only hails.
- **One shape for every verdict:** the Ledger has a Verdict dropdown and separate Checked, Found and Conditions columns (see the Sheet template).

They hold anything they can't read, and say what they'd need. Your yes still comes after their ACCEPT, and you still type it yourself.

## If something goes wrong
- `claude: command not found`: open a new terminal. The installer adds Claude Code to your path for new terminals only.
- A seat is quiet: check that its terminal is still open, and that you started it with its start command, not plain `claude`.
- A seat can't see your Sheet: type `/mcp` in it. If the Google connectors are missing, check step 5, and check that the seat signed in with your claude.ai account, not a Console key.
- A seat asks you for a password or token in chat: say no. Tokens go only into the hidden prompt.
- Review writes HOLD because a file is not in the hail drop: message the Chief, like "copy the hailed file into /srv/garage-hails and hail it again".
- `~/garage` already exists: the installer stops rather than overwrite it. Rename or delete the old folder first.
- Claude Code won't let you sign in or use it: check your plan. The free plan can't run Claude Code (see "What you need").
- Anything else: stop that seat (close its terminal) and ask your helper in the tow-truck channel.
