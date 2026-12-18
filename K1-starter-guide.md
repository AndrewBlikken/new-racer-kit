# Your Garage: starter guide
An AI crew that works on your computer, plans with you from your phone, and waits for your Ignition before anything that matters.
One evening to set up. Three offices. Four rules.

A word you don't know? The README has a list, "Words you'll see".

## What you need
- A Linux PC (Ubuntu works best) that can stay on.
- A paid Claude plan: Pro, Max, Ultra, Team or Enterprise. The free plan doesn't include Claude Code, Anthropic's program that lets Claude work in a terminal on your PC. A Claude Console (API) account, the pay-as-you-go kind developers use, can run Claude Code, but it doesn't bring your claude.ai connectors with it (the links that let Claude reach Google Sheets and Drive), so the offices couldn't reach your Sheet. On Team or Enterprise, your admin must allow Claude Code's Discord plugin and the Google connectors.
- A Google account (for your Sheet).
- A Discord account with two-factor sign-in turned on, and Discord on both your phone and this PC (the desktop program, or discord.com in a browser). Two-factor sign-in means Discord asks for a six-digit code from an app on your phone each time you sign in. Put an authenticator app on the phone first (Google Authenticator and Authy are two), then in Discord: User Settings > My Account > Enable Authenticator App; the button's name can differ a little.
- A password manager: an app that keeps your passwords and secret notes behind one main password (Bitwarden and 1Password are two). It holds the backup key in step 12. Any one will do.
- A spare USB drive, or a second disk, for the backup in step 12.
- About three and a half hours.

**Two kinds of account, don't mix them up.** A *Linux login* is a user on your PC. A *Claude account* is what you sign in to Claude with. Review gets its own Linux login (step 6), but every office signs in with your one Claude account.

**One plan covers all three offices.** Anthropic's docs don't ask for a second subscription. But every office and your own claude.ai chats share one plan's usage limits, so a busy crew uses them up faster. If you hit the limit, close Review's terminal while nothing is waiting for it to check, and open it again when something is.

## The three offices
An office is one AI helper with one job, running in its own terminal window.
- **Navi** plans with you. You talk to it from your phone. It keeps the job list on the Work Order tab and hands jobs to the Chief.
- **Chief** does the work on your computer. When a job touches one of the four things below, it stops and asks Review first.
- **Review** checks. It reads the exact file by its fingerprint (a sha256 hash) and writes its verdict, most often ACCEPT or HOLD, in the Ledger, a tab of your Sheet. That check is called a grade. Review runs on its own Linux login, because written instructions alone don't hold an office to its job (see "Read this before you trust Review" in the README).

**You are the Driver.** Only you say yes.

## The four rules (your Root: your one page of rules, with a capital R)
Review grades it first, and you say yes, before anything that:
1. runs as admin (with `sudo`; Linux calls that running "as root", small r). *Why: admin can change anything on the computer, these rules included.*
2. touches a key, password or token (a token is a password that a program uses). *Why: whoever holds a key can act as you.*
3. spends money. *Why: a purchase can't always be taken back.*
4. goes public. *Why: it carries your name, and the internet keeps a copy.*

Everything else the crew just does and writes down.

This is the short form. Your rules page, `~/garage/root.md` (step 5), spells each rule out in full, and adds one line: "Also: deleting anything, and restarting a computer."

## Steps 0 to 12
0. **Install Claude Code** on your PC, as your normal user (not root). Open a new terminal. It starts in your home folder: stay there for these three lines. (If you ever run them inside the kit folder, step 6 will stop on the extra file.) Type three lines, one at a time, with Enter after each:
   - `curl -fsSL https://claude.ai/install.sh -o claude-install.sh`
   - `bash claude-install.sh`
   - `claude --version`

   If the first line answers "curl: command not found", type `wget -O claude-install.sh https://claude.ai/install.sh` in its place. The third line should print a version number. If it says "command not found", open a new terminal and type the third line again.
   Run `claude` once. If it asks how you want to sign in, pick your Claude subscription (your claude.ai account), not the Console (API) one: an office signed in the Console way can't reach your Sheet. It then opens your browser: sign in there with your Claude account. If the browser then shows a code, copy it into the terminal where Claude Code is waiting, and nowhere else: never into a chat or the Sheet. Then type `/exit` inside Claude Code to leave it.
   **Know this:** the install script is Anthropic's, downloaded fresh each time. This kit doesn't hold it to one known version or check its fingerprint. To check the download yourself, follow "Binary integrity and code signing" on Anthropic's Claude Code setup page, https://code.claude.com/docs/en/setup.
1. **Make your Sheet:** go to sheets.google.com, signed in to your own Google account, and choose Blank spreadsheet. Click the title at the top left to name it. A tab is one of the sheets listed along the bottom: the + at the bottom left adds one, and a double-click on a tab's name renames it. Make four tabs, named Board, Ledger, Work Order and Read me. Leave them empty for now: you fill them in step 5. Keep the Sheet open in your browser; step 4 needs its link.
2. **Make your Discord server:** private, just for your Garage, with a #tow-truck channel for a helper (see the Discord steps, section 1). A helper is whoever gave you the kit, or a friend who knows computers. If you downloaded the kit and have no one, the channel can stay empty.
3. **Make three bots,** one per office (Discord steps, section 2). Leave each bot's token for step 7: you'll copy it then, straight into a hidden prompt, so it never has to sit anywhere in between. A token never goes into a chat, the Sheet or a file.
4. **Get the kit, then run the installer.** In a terminal on your PC, type these one at a time:
   - `wget -O garage-kit.tar.gz https://github.com/AndrewBlikken/new-racer-kit/archive/refs/tags/v1.8.1.tar.gz` (no wget? use `curl -fsSL -o garage-kit.tar.gz https://github.com/AndrewBlikken/new-racer-kit/archive/refs/tags/v1.8.1.tar.gz`)
   - `tar -xzf garage-kit.tar.gz`
   - `cd new-racer-kit-1.8.1`

   You are now in the kit folder. To check the download, run `sha256sum SHA256SUMS`: it should print the kit's fingerprint, the 64 letters and digits on the kit's v1.8.1 release page, https://github.com/AndrewBlikken/new-racer-kit/releases/tag/v1.8.1, and on your printed setup sheet if you have one. The download and the fingerprint both come from that one release, v1.8.1, so they always match. Leave the kit's files as they are: step 6 checks every one. Then run `bash garage-setup.sh --name YOURNAME --board YOUR_SHEET_LINK`.
   - YOURNAME is your first name, one word (a hyphen or an apostrophe in it is fine). With a second word it says `STOP: --name takes your first name only, one word (it also got 'Smith')`. With a digit or a symbol it says `STOP: --name must be your first name (letters, 1-30)`.
   - YOUR_SHEET_LINK is the address in your browser's address bar while your Sheet is open. The Share button's "Copy link" works too.

   It makes one folder, `~/garage` (`~` is short for your home folder), writes your Sheet's link into your rules page, and prints what it did. It needs no admin rights and starts nothing. It ends with a short list, "Next steps", that uses this guide's step numbers. The crew works at any hour. Way back: delete `~/garage`.
5. **Read `~/garage/root.md`,** your one-page rules. Your Sheet's link is near the bottom, on the line that starts "Board link:". Then fill the Sheet's tabs from the three files the installer made in `~/garage`: `board-template.csv` for the Board tab, `ledger-template.csv` for the Ledger and `workorder-template.csv` for the Work Order. For each one: open its tab, click cell A1, choose File > Import > Upload, pick the file, and choose "Replace current sheet". Type the four Read me lines from the Sheet template into the Read me tab. The Sheet template also asks for three small jobs on those tabs, and they are part of setup: freeze the top row, wrap the text, and make the Ledger's Verdict column a dropdown. Then check that cell G2 of the Work Order reads SURGE. G2 is your throttle: SURGE lets the crew keep working once you've messaged it, and HOLD stops it; CRUISE is in between (the Sheet template explains each).
   **Let the offices reach your Sheet.** In a browser, sign in to claude.ai with your Claude account and open Settings > Connectors. Connect **Google Sheets** and **Google Drive**, using the Google account that owns your Sheet. Every office signs in to Claude Code with that same Claude account, so the connectors show up in each office by themselves. You'll check this in step 7, once an office is running.
6. **Give Review its own Linux login.** Do this before you start any office, from a copy of the kit you haven't changed. If you edited or added anything in the kit folder, unpack your download again: the check stops on any difference. From the kit folder, run `sudo bash garage-review-setup.sh --name YOURNAME --sums KIT_HASH --board YOUR_SHEET_LINK`. This and the office setup below are the only kit scripts that run as admin, and you type them yourself. `sudo` asks for your own login password, the one that unlocks this PC. Nothing shows as you type it. The installer's "Next steps" print this same line with your name and your Sheet's link already in it, so you can copy it from there and put the fingerprint in place of KIT_HASH.

   **KIT_HASH is the kit's fingerprint:** 64 letters and digits, shown on the kit's release page (the link is in step 4), and on your printed setup sheet or card if you have one. Copy it from there yourself; copy and paste is fine. If the script answers `STOP: --sums must be the kit's fingerprint (64 letters and digits) from its release page or printed card, typed by you`, a character went missing in the copy: "typed by you" means it has to come from you, not that pasting is wrong. What matters is where it comes from: it is never in a file inside the kit, because a file your crew could change can't vouch for itself. Don't take it from an office or a chat.

   To see what the script will do first, with no admin rights and nothing changed, run `bash garage-review-setup.sh --dry-run --name YOURNAME --sums KIT_HASH --board YOUR_SHEET_LINK`. It prints six numbered lines, with `DRY RUN: nothing changed. As root this would:` after the first. The real run does six things, and ends with `RESULT: REVIEW SETUP PASS`:
   - checks the kit against that fingerprint, on a copy only admin can touch, and stops if any file differs or doesn't belong;
   - makes a Linux login called `review`, with no password (you reach it with `sudo -iu review`, which asks for your own password, not one for review); its home folder is private: only review can open it;
   - copies the checked kit to `/home/review/garage-kit`, because review can't see your home folder;
   - runs the installer as review;
   - makes a shared folder, `/srv/garage-hails`, called the Depot. You can write there until the office setup below hands it to the Chief's login. Review can read there. Nobody else can do either. The Chief copies each file it wants graded into it, because Review can't see your home folder.
   - makes the backup spool, `/srv/garage-backup`: yours, with a folder in it where Review seals its Garage for your backup (K7). Only you can read what is sealed there.

   Then switch to it with `sudo -iu review` and do step 0 again: Review gets its own copy of Claude Code and signs in with your same Claude account. If no browser opens from Review's terminal, `claude` prints a link: open it in your usual browser, sign in, and copy the code it gives you back into Review's terminal.

   While a terminal is in Review's login, each of its lines starts with `review@`. Type `exit` to come back to your own. If `claude --version` says "command not found" there, don't open a new terminal, because a new one starts in your own login: type `exit`, then `sudo -iu review` again.

   Way back: if you ran the office setup below, undo it first (its way back). Close every terminal in Review's login (type `exit` until the lines no longer start with `review@`). Then `sudo deluser --remove-home review`. Last, `sudo rm -r /srv/garage-hails` deletes the Depot and every file waiting in it: copy out any you want to keep first. `sudo rm -r /srv/garage-backup` deletes the backup spool and the offices' seals in it.

   Review then holds its own copy of the rules, which the Chief's login can't edit. That's the point.

   **Then give the Chief and Navi their own logins too,** the same way, from the same kit folder: `sudo bash garage-office-setup.sh --name YOURNAME --sums KIT_HASH --board YOUR_SHEET_LINK` (add `--dry-run` and leave out `sudo` to see the plan first). It checks the kit the same way, makes the Linux logins `chief` and `navi` with no password, gives each its own checked copy of the kit and its own `~/garage`, and hands the Depot to the Chief's login: from then on the Chief writes there, Review reads, and nobody else can do either. It ends with `RESULT: OFFICE SETUP PASS`. Every office still signs in with your one Claude account; no new Claude account is needed. Then, for `chief` and then `navi`: `sudo -iu chief` and do step 0 again in it. After `bash claude-install.sh`, type `exit`, then `sudo -iu chief` again, before `claude --version`: the new command only works in a fresh login. Type `exit` when done. It also makes each office's home folder private (only that login can open it) and the backup spool, `/srv/garage-backup`, where each office seals its Garage for your backup (K7). You make no login by hand: both scripts make them.

   Way back: first close every terminal in the chief and navi logins (type `exit` in each until its lines no longer start with `chief@` or `navi@`): an office's login can't be removed while one of its terminals is open. Then `sudo deluser --remove-home chief` and `sudo deluser --remove-home navi`. If one still says the user is in use, type `sudo loginctl terminate-user chief` (or `navi`) and try again. Last, `sudo chown YOURLOGIN:review /srv/garage-hails` gives the Depot back to your own login, and `sudo rm -r /srv/garage-backup/chief /srv/garage-backup/navi` removes their backup folders.
7. **Connect each office to its bot and start it** (Discord steps, section 3). This is where each bot's token goes in. Run it in each office's own login, and start each office in its own terminal: open a terminal, type `sudo -iu chief`, then `~/garage/bin/start-chief`; the same with `navi` and `review`. (A Garage set up before kit r12 has no `chief` or `navi` login: there, start Navi and the Chief as you.) A started office shows Claude Code and waits: it does nothing until you message its bot. In one office's terminal, type `/mcp` (a Claude Code command that lists what the office can reach): the Google connectors should be listed. **Leave the three terminals open and stay logged in.** Locking the screen is fine. Closing a terminal or logging out stops that office.
8. **Say hello from your phone:** send Navi's bot a direct message. In Discord, open your Garage server, tap the bot's name in the member list, then Message. Navi should answer and post its first row on the Board.
9. **First job:** ask Navi for something small and safe, like "list what's using the most disk space". Navi writes it as a line on the Work Order and tells you: "Now message the Chief: take your top line." Send the Chief's bot that direct message: an office only wakes when you message it. Watch the Chief do it and post a DONE row.
10. **First review:** ask for something that touches one of the four rules. A safe one: "write a tiny read-only script that shows free disk space, run with sudo". Ask Navi, then message the Chief, as in step 9. Watch the Chief stop, copy the script into the Depot (`/srv/garage-hails`, from step 6) and post a RADIO row: a row that asks Review to grade a file and says where it is. Then message Review's bot, like "grade the Chief's file". Review reads the file in the Depot, grades it in the Ledger, and the crew waits for your Ignition.
    **Your Ignition** goes to Review's bot, typed by you: the word yes, the item's name and its full fingerprint, like "yes, free-space.sh" and then the 64 characters. Copy the fingerprint from Review's row in the Ledger and paste it; nobody types 64 characters by hand. Review writes your Ignition on the Ledger. Then message the Chief. It sends you the command, and you paste it into your own terminal and type your password there. No office ever types `sudo` or sees your password.
    **If Review writes HOLD,** there is nothing for you to say yes to. Its row says what it needs. Message the Chief, like "read Review's row and fix it". The Chief radios a new file to Review, and you message Review again.

11. **Bring your other tech,** any day after this one: the router, your accounts, phones and other computers, one at a time, with `~/garage/bin/garage-add-item`. Adding one gives the crew no access to it (see `pages/bring-your-other-tech.html` in the kit). Print `pages/restart-card.html` too, fill it in by hand and keep it by the router.

12. **Back up your Garage,** in your first week (Backup steps). Four commands. Three handle your words, so you type them yourself in your own terminal, never in an office's window; the run step needs no secret, so an office may do that one for you. `~/garage/bin/garage-backup keygen` once, and save the eight words it shows in your password manager; `~/garage/bin/garage-backup run --to YOUR_DRIVE`, which prints the new folder's name and the next command in full, so copy them from there; `~/garage/bin/garage-backup check-phrase YOUR_DRIVE/garage-backup/run-<time>` to prove your saved words work; then `~/garage/bin/garage-backup test-restore YOUR_DRIVE/garage-backup/run-<time>` to prove the backup opens. The Backup steps also say how to get your files back, and what to do if you lose the words.

You're done when you've messaged Navi from your phone and the Chief has done one real job on your computer.

## A person in the Review office
An office is a job, not a particular AI. A person you trust, like a bookkeeper or an IT pro, can sit in Review. We haven't run a Garage this way ourselves yet, so treat it as new. The role card at the top of Review's own office file is theirs to read. It lives under Review's login. To give it to them, type `sudo -iu review`, then `cat ~/garage/seats/review/CLAUDE.md`, which shows it in the terminal. Select the text, copy it (Ctrl+Shift+C in a terminal), paste it into a document and print that. Three things help:
- **Fingerprints by eye:** `~/garage/bin/garage-hash FILE` prints a file's fingerprint in 8-letter groups.
- **Knowing a grade is waiting:** nothing tells a person when the Chief posts a RADIO row. Tell them yourself. Or share the Sheet with their Google account, and with no one else, and have them turn on its email alerts (Tools > Notification settings). This is the one exception to "share the Sheet with no one" in the Sheet template. Those alerts cover every change to the Sheet, not only RADIO rows.
- **One shape for every verdict:** the Ledger has a Verdict dropdown and separate Checked, Found and Conditions columns (see the Sheet template).

They hold anything they can't read, and say what they'd need. Your Ignition still comes after their ACCEPT, and you still type it yourself.

## If something goes wrong
- `claude: command not found`: open a new terminal. Anthropic's install script (step 0) makes the `claude` command work in new terminals only. In an office's login (review, chief or navi), type `exit`, then `sudo -iu` with its name again.
- Removing an office's login says "user ... is currently used by process": a terminal in that login is still open. Type `exit` in it, or `sudo loginctl terminate-user chief` (its name in place of chief), then try the way back again.
- An office is quiet: check that its terminal is still open, and that you started it with its start command, not plain `claude`. Look at its terminal too: it may be waiting for you to allow a command. And remember that an office only wakes when you message its bot.
- An office can't see your Sheet: type `/mcp` in it. If the Google connectors are missing, check step 5, and check that the office signed in with your claude.ai account, not a Console key.
- An office asks you for a password or token in chat: say no. Tokens go only into the hidden prompt.
- Step 6 says `STOP: the kit's SHA256SUMS is not the one whose fingerprint you typed`: the fingerprint and the download came from different releases. Copy the fingerprint again from the v1.8.1 release page (step 4's link), and check that you downloaded `v1.8.1.tar.gz`.
- Step 6 says `STOP: the kit folder holds a file SHA256SUMS does not list, or lacks one it does; unpack a fresh copy`: something was added to the kit folder, often `claude-install.sh` from step 0. Unpack your download again into a new folder and run step 6 from there.
- Review writes HOLD because a file is not in the Depot: message the Chief, like "copy the file into /srv/garage-hails and radio it again".
- `~/garage` already exists: the kit's installer (garage-setup.sh) stops rather than overwrite it, and says "move it aside or pick --dir". Rename the old folder first. (`--dir` puts the new Garage in another folder, but the backup tool only covers `~/garage`.)
- Claude Code won't let you sign in or use it: check your plan. The free plan can't run Claude Code (see "What you need").
- Anything else: stop that office (close its terminal) and ask your helper in the tow-truck channel, if you have one.
