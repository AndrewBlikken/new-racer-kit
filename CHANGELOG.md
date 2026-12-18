# What's new in the RallyReady Garage kit

Releases add and update files, but never delete any. If a file stops being part of the kit, these notes will say so.

## v1.8.1 (changes since v1.8)

- One backup covers every office. Each office with its own login seals its Garage to your backup key when it
  starts (new: `garage-backup seal`, which needs no secret), into its own folder of a new backup spool,
  `/srv/garage-backup`, made by the setup scripts. Your `garage-backup run` takes your Garage and each office's
  newest seal onto your drive, after checking each was sealed to your key and is unchanged; it says OLD or MISSING
  for an office, with the fix, and still finishes. Your eight words open all of it: one phrase, not four.
- Every office's home folder is now private (Review's was readable by its own group).
- Each way back now says to close that login's terminals first; the printed undo lines do it for you.
- After Claude Code installs in an office's login, the guide says to log in to it again before typing `claude`.
- Review's way back now says what removing the Depot deletes.
- An office login that existed before the office setup gets an undo line for its home folder's old mode.
- garage-backup's help now matches office logins.
- How long: about three and a half hours (a guess until a timed install).

## v1.8 (changes since v1.7.1)

- Each office gets its own Linux login. New `garage-office-setup.sh` (run once with sudo, right after
  `garage-review-setup.sh`) makes the logins `chief` and `navi`, each with its own checked kit and its own Garage,
  and hands the Depot to the Chief's login. No office can read another's home. All offices still sign in with your
  one Claude account. `garage-connect` and the start commands now work per login. A Garage set up before this keeps
  working as it was.
- Setup's closing notes now say which backup steps an office may run for you.
- No more quiet hours. The `--quiet` option is gone from `garage-setup.sh` and `garage-review-setup.sh`, and your
  rules page no longer has a quiet-hours line. Your crew works at any hour, and nothing in the kit sets a night mode.
  If you pass `--quiet`, setup stops at once and changes nothing.
- Lead intake (v0, paste only). Setup now makes `leads/RULES.md` (your trade, your towns and the score, in words you
  edit) and `leads/LEADS.md` (the list). Paste text to NAVI and say "leads": it scores each possible lead by your
  rules, shows the points and the words they came from, skips ones already listed, and keeps the list in your
  Garage. No program fetches anything, and nothing is ever sent to a lead: contacting one is your own hand.
- New words in the guides and pages: a "seat" is now an "office", the "hail drop" is now the "Depot", and a "sealed"
  backup, copy or list is now "locked". Only the words change; every command, file name and folder stays as it was.
- First-timer help in the guides: at the key steps (a STOP, a dry run, a PASS) they now quote what your screen
  prints and say what to do next.
- You download the release itself. The starter guide's step 4 now fetches `v1.8.tar.gz`, the same release whose page
  shows the fingerprint, so the two always match (it used to fetch the newest files, which could be ahead of the
  release). The folder it unpacks is `new-racer-kit-1.8`. If the fingerprint check stops anyway, its STOP line now
  says to copy the fingerprint from the same release.
- A row that asks Review to grade a file is now a RADIO row (it was a HAIL row), in the guides and in the office
  files setup writes.
- Clearer STOPs: when `garage-connect` can't download or install Bun or the Discord plugin, it says to check the
  internet and run it again; `garage-review-setup.sh` names what it found running as review.
- `leads/RULES.md` now says LEADS.md holds other people's names from public posts: keep it private, and delete what
  you won't use.

## v1.7.1 (changes since v1.7)

One change: a backup opens with eight words, not a key block.

- **A recovery phrase in place of the key block.** `garage-backup keygen` now makes eight plain words, shows them once and asks for them back, so you know your note is right before anything depends on it. Press Ctrl-C while the words are on screen and the tool clears them and keeps nothing. In v1.7 it showed a long private key block to copy into your password manager, and one lost line broke it. The words are the whole secret. Each backup folder now carries its own locked key and a `RESTORE.txt`, so a backup opens on any computer that has gpg and your words.
- **New: `garage-backup check-phrase`.** It proves in seconds that your saved words open a backup.
- **New file: `garage-backup-words.txt`,** the 8,192 words the phrase is drawn from. The list was checked by hand and against a deny list. The installer copies it to `~/garage/bin`. The tool checks the list's fingerprint and stops if it isn't the kit's.
- Each seat's settings now deny `check-phrase` too, beside `keygen` and the restore steps. As before, that stops a slip, not a seat set on it.
- The Backup steps (K7) are rewritten for the phrase and have four sections. The starter guide's step 12, the README's file table and the restart card's backup line now say "recovery phrase".
- Two new test files: `test_garage-backup-v0.2.py` and `test_kit-v1.7.1.py`. `test_kit-v1.7.py` now holds the same test as `test_kit-v1.7.1.py`, so no test in the kit is out of date.
- K5, K6, install/, `garage-connect`, `garage-add-item`, `garage-review-setup.sh`, `bring-your-other-tech.html` and LICENSE are unchanged.

### Already running v1.7?
The installer never touches a Garage that exists, so the new backup takes steps of your own.

1. From the new kit folder, make a second Garage beside yours: `bash garage-setup.sh --name YOURNAME --dir ~/garage-new`. It changes nothing in `~/garage`.
2. Copy the tool and its word list across: `cp ~/garage-new/bin/garage-backup ~/garage-new/bin/garage-backup-words.txt ~/garage/bin/`
3. Give each seat the new deny line. In `~/garage/seats/chief/.claude/settings.json`, add `"Bash(*garage-backup*check-phrase*)"` beside the two lines that are there. Do the same for `navi` and `review`. If you never changed those files, you can copy each one from `~/garage-new/seats/` in place of editing it.
4. **If you made a backup key under v1.7,** it still works, and so does every backup made with it: `run` still seals to it, and `test-restore` and `restore` still ask for the pasted key block. To move to a phrase, move the old key aside (`mv ~/garage/backup-key ~/garage/backup-key-v1.7`), then follow K7-backup-steps.md from section 1. Keep the old key block in your password manager for as long as you keep the old backups.

If you never made a backup key, do steps 1 to 3, then follow K7-backup-steps.md.

## v1.7 (changes since v1.6.1)

Fewer steps by hand, a way to bring your other devices on, a backup for your Garage, and no quiet hours unless you ask for them.

- **Three new scripts.** `garage-review-setup.sh` gives Review its own Linux login, its own copy of the kit and the hail drop in one run (the kit's one admin step, typed by you). It first checks every kit file against the kit's fingerprint, which you copy from the release page. `garage-connect` connects a login's seats to their bots: Bun and the Discord plugin if they're missing, each token at a hidden prompt, then the start commands. `garage-add-item` writes one page about a device or an account.
- **A backup for your Garage.** `garage-backup` seals a copy of `~/garage` to a backup key you make yourself, on a drive you name, tests that the copy opens, and gets your files back into a new folder. You make the key yourself, in your own terminal. The tool is built to refuse that step, the test and the restore in a seat's window; that stops a slip, not a seat set on it. The test proves a backup opens and matches its own list, not who made it, so keep the copy you trust on a drive you unplug. See K7-backup-steps.md and the starter guide's new step 12. The kit's own tests now ship with it (`test_*.py`).
- **A hail drop, so Review can read what it grades.** Review runs on its own login and can't see your home folder, where the Chief's files are. The admin step now makes one shared folder, `/srv/garage-hails`: you and the Chief write there, Review reads there, and nobody else can do either. The Chief copies each file it hails into it, and Review reads and fingerprints the file there. `garage-hash` now refuses a link. v1.6.1 had no such folder: see the note below if you run it.
- **The installer takes your Sheet's link.** `--board YOUR_SHEET_LINK` writes it into your rules page.
- **No quiet hours by default.** The crew works at any hour. Add `--quiet 22-06` to the installer if you want silence at night.
- **A why under each of the four rules,** in the starter guide and on your rules page.
- **Two new pages to print,** in `pages/`: bring-your-other-tech.html (starter guide step 11) and restart-card.html, a card you fill in by hand.
- The starter guide's steps 9 and 10 now say to message the Chief, and then Review: a seat only wakes when you message it.
- The starter guide's steps 4 to 7 and the Discord steps, section 3, now use the new scripts. K5, install/ and LICENSE are unchanged.
- The starter guide's step 4 now says how to get the kit onto your PC, and the Discord steps have you check for `unzip` as well as `curl` before the connect command.

### Already running v1.6.1?
One thing to do, and then two that are up to you.

**Make the hail drop by hand,** if Review runs on its own login called `review`. The admin step can't do it for you: it never touches a Review login that already has a Garage. In your own terminal, as you (not as review), type these three lines. They are admin steps, so you type them yourself:

    sudo mkdir -m 2750 /srv/garage-hails
    sudo chown "$USER:review" /srv/garage-hails
    sudo chmod 2750 /srv/garage-hails

To check, type `ls -ld /srv/garage-hails`: the line should start `drwxr-s---` and show your login name, then `review`.

Then tell the two seats about it. Add this line to the Chief's file, `~/garage/seats/chief/CLAUDE.md`, under its HAIL SHAPE line:

    - HAIL DROP: Review can't read your home folder. Copy every hailed file into /srv/garage-hails/ first (plain files, never a link), and name that path in the hail.

And as review (`sudo -iu review`), open Review's file, `~/garage/seats/review/CLAUDE.md`, and change step 1 under "What you grade" to read:

    1. Fetch the exact file from the hail drop, /srv/garage-hails/, and compute its sha256 yourself. A hash typed in a row or a chat is a claim, not a fact. A file that is a link, or that is not in the drop: HOLD.

Restart both seats so they read the new line.

Your rules page keeps its quiet hours until you change it. For `garage-add-item`, run `bash garage-add-item` from the new kit folder; it makes `~/garage/items` itself. 

The backup takes three steps of your own, because the installer never touches a Garage that exists:
1. From the new kit folder, make a second Garage beside yours: `bash garage-setup.sh --name YOURNAME --dir ~/garage-new`. It changes nothing in `~/garage`.
2. Copy the tool across: `cp ~/garage-new/bin/garage-backup ~/garage/bin/`
3. Copy each seat's deny lines across, so a seat doesn't run the key steps by a slip. For the Chief: `mkdir -p ~/garage/seats/chief/.claude`, then `cp ~/garage-new/seats/chief/.claude/settings.json ~/garage/seats/chief/.claude/`. Do the same with `navi` and `review` in place of `chief`. If a seat already has a `settings.json` there, don't copy over it: add the two deny lines to it by hand.

Review's login needs nothing for backups: it runs as its own user and can't reach your Garage, your backups or your key. Until step 3 is done, the deny lines aren't there; the tool itself is still built to refuse the key steps in a seat's window. Neither stops a seat that is set on it. Then follow K7-backup-steps.md.

## v1.6.1 (changes since v1.6)

Four small fixes.

- **The starter guide and the Sheet template now agree on sharing.** Share the Sheet with no one. The one exception is a person in the Review seat.
- The starter guide's "The three seats" now says where Navi keeps the job list: the Work Order tab.
- `garage-hash` now prints a clean fingerprint for a file whose name holds a backslash or a line break.
- LICENSE now names the RallyReady authors.
- README, K6 and install/ are unchanged.

### Already running v1.6?
Nothing to do. If you want the new `garage-hash`, take it from a fresh run of garage-setup.sh with `--dir ~/garage-new`.

## v1.6 (changes since v1.5r2)

Three new parts from our own garage, and three changes so that a person can sit in the Review seat.

- **A Work Order tab.** Navi keeps the jobs here, ranked, one line each. A seat with nothing to do takes its top Ready line. When it's stuck, it marks the line Blocked and says who can clear it. The tab's first row under the header is a RULES row; the installer writes it for you (`workorder-template.csv`).
- **A throttle: the Mode cell, G2 on the Work Order.** Type SURGE (the default: the crew keeps going), CRUISE (one job at a time, then it waits for you, which uses less of your Claude plan) or HOLD (each seat finishes what it's doing, then stops). Each seat reads it when it wakes. It's a rule the seats follow; no program enforces it.
- **A role card at the top of each seat file.** Ten lines: the seat's job, what it may and may never do, what it reads and writes, and what to do when unsure. The installer writes them.
- Root, Navi's file and the Chief's file now say how to use the Work Order and the Mode cell.
- Your Sheet now has four tabs. K1 steps 1 and 5, K5 and the README say so.
- **`~/garage/bin/garage-hash FILE`** prints a file's fingerprint in 8-letter groups, easy to compare by eye. The installer writes it. It reads one file and changes nothing.
- **The Ledger's columns changed.** "Reasons or conditions" is now three columns: Checked, Found and Conditions. K5 also shows how to make Verdict a dropdown.
- **K1 has a new section, "A person in the Review seat":** what helps when a bookkeeper or an IT pro grades in place of an AI. We haven't run a Garage this way ourselves yet.
- **The kit has a name: RallyReady.** It's on the README. Nothing in your garage is renamed: the folder, the seats, the files and the commands are the same.
- LICENSE, K6 and install/ are unchanged.

### Already running v1.5?
You don't need to start again.
1. Add a Work Order tab to your Sheet. Paste in its header and RULES row from K5, and check that G2 reads SURGE.
2. On the Ledger, rename "Reasons or conditions" to "Checked" and insert two columns after it, "Found" and "Conditions". Old rows stay as they are.
3. The new Root, seat files and helper come only from a fresh run of garage-setup.sh. It never overwrites, so run it with `--dir ~/garage-new` and compare. Changing your Root is one of the four rules: Review grades it and you say yes.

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

