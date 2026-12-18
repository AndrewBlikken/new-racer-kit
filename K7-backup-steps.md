# Backup steps: lock a copy of your Garage
About 15 minutes, in your first week. You do the phrase steps yourself, in your own terminal. Never ask an office to do them for you.

Your Garage is small: your rules, each office's file, your items and your notes. `garage-backup` locks a copy of it in a folder or on a drive you name. What opens a locked copy is a recovery phrase: eight plain words the tool makes for you. It runs as you, with no admin rights and no network. The installer put it at `~/garage/bin/garage-backup`.

**What goes in:** the `~/garage` folder, plus your Claude Code settings file and instructions file if you have them.

**One backup covers every office.** Each office with its own login (Review, and the Chief and Navi after the office setup) seals its own Garage to your key when it starts, into its own folder of the backup spool, `/srv/garage-backup`. You can ask one to do it again: `garage-backup seal`. Your backup run takes your Garage and their newest seals onto your drive. Your eight words open all of it.

**What stays out, because it isn't in `~/garage`:** your Sheet (Board, Ledger, Work Order) lives in your Google account; File > Download makes a copy of it.

**What never goes in:** your bot tokens, your Claude sign-in, anything named like a token, a key, a password store or `.env`, photos, video and audio, and any file over 64 MB.

## 1. Make your recovery phrase, once
Open a terminal yourself. Don't use an office's window, and don't ask an office to do this. The tool is built to refuse this step in an office's window. That stops a slip; it can't stop an office that is set on it, because your offices run as you.

    ~/garage/bin/garage-backup keygen

It shows eight words, once, and keeps them nowhere on the computer. It also puts your public key (the half that only locks) in the backup spool, so your offices can seal to it.

**If it says a backup key exists already and you never made one, stop.** Something else made that key, and whoever made it may hold what opens it. Don't back up to it. Move it aside (`mv ~/garage/backup-key ~/garage/backup-key-old`), run `keygen` again yourself, and tell whoever helps you with your Garage.

**Made a backup key with kit v1.7?** It was a long key block, not words, and it still works: `run` still locks to it, and `test-restore` and `restore` still ask you to paste the block. To move to a phrase, move that key aside (`mv ~/garage/backup-key ~/garage/backup-key-v1.7`), then start this section again. Keep the old block in your password manager for as long as you keep the backups made with it.

1. Put the eight words in your password manager now, on one line, as a note named "garage backup phrase".
2. The tool asks for the words back. Copy them from the note you just saved and paste them at the prompt, then press Enter. Nothing shows as you paste. Capitals and extra spaces don't matter. This proves your note is right before anything depends on it.
3. The screen clears. Copy the last line into the same note. It starts `RESULT: recovery phrase set` and holds your key's fingerprint.
4. Copy any ordinary word, so the phrase is off the clipboard.

Without those eight words, no backup can be opened. Never put them in a chat, a file or an office's window.

If the words you give back are wrong three times, the tool clears the screen, stops and makes nothing. Run it again. It makes new words, so replace the ones in your note.

## 2. Make a backup
Plug in the drive, or pick the folder, that the backup should go to. It can't be inside `~/garage` or `~/.claude`. On Ubuntu a plugged-in drive shows up under `/media/` and your login name: type `ls /media/$USER` to see its name. YOUR_DRIVE is then `/media/`, your login name, a slash and that name: for a login called sam and a drive called BACKUP, `/media/sam/BACKUP`. If the name has a space in it, put the whole path in quotes. A plain folder works too, but it must exist already.

    ~/garage/bin/garage-backup run --to YOUR_DRIVE

It makes `YOUR_DRIVE/garage-backup/run-<time>/` with the locked file, a short summary and what it takes to open the backup anywhere with your words, and ends with `RESULT: backup run-... locked`. It never asks for your words. The summary's `recipient` line should show the fingerprint in your note. If it doesn't, stop and don't trust that backup: something changed your key file.

The run also takes each office's newest seal into `offices/` in the run folder, after checking it was sealed to your key and hasn't changed since. It lists each office in the summary, and it still finishes if one has a problem:
- `OLD: navi, sealed <date>`: that seal is over 7 days old. Ask that office to run `garage-backup seal`, then run again.
- `MISSING: review`: that office has no seal yet. The same fix: ask it to run `garage-backup seal`, then run again.
- `REFUSED: chief, not sealed to your key` (or "changed since it was sealed"): that seal was not copied. Ask the office to seal again; if it says this again, ask for help.

Nothing runs this for you. Make a backup whenever your Garage has changed in a way you'd hate to redo. You may ask an office to run this one step, because it needs no secret.

## 3. Check your phrase, in seconds
In your own terminal again:

Put the folder name the run printed in place of `run-<time>`: the run's last lines give it in full. Typed as shown, `<time>` makes the terminal say "No such file or directory".

    ~/garage/bin/garage-backup check-phrase YOUR_DRIVE/garage-backup/run-<time>

Paste the words from your note when it asks. Look for `PHRASE OK`, and a line for each office whose seal the run took. It takes seconds, and you can do it any time you wonder whether your note still works.

A backup made with a kit v1.7 key block has no phrase, so this check stops on it and says so. `PHRASE WRONG` means the words in your note don't open that backup. Nothing was shown and nothing changed. Don't rely on that note: see "If you lose the phrase".

## 4. Test the backup, in week one
In your own terminal again. The backup's last line, which starts "Next, in your own terminal:", gives this command in full with the real folder name, so you can copy it from there:

    ~/garage/bin/garage-backup test-restore YOUR_DRIVE/garage-backup/run-<time>

Paste the words when it asks. It opens the backup in memory, checks every file against the list locked inside it and writes nothing to disk. Look for `RESTORE PASS`. With office seals in the run it reads like `RESTORE PASS: his 40 of 40; chief 12 of 12; navi 9 of 9; review 15 of 15`. A backup that has never been tested is a hope.

A pass proves two things: the backup opens with your words, and its files match its own list. It does not prove who made the backup. Locking needs no secret, so anything running as you could write a backup that passes. That is why the copy to trust is one on a drive you unplugged right after you made it (see "Know this").

## Getting your files back
In your own terminal:

To find the name, `ls YOUR_DRIVE/garage-backup` lists your backups; use the newest `run-` name in place of `run-<time>`.

    ~/garage/bin/garage-backup restore YOUR_DRIVE/garage-backup/run-<time> --into ~/garage-restored

Paste your words when asked. It checks the whole backup first, and writes nothing if the check fails. Then it writes every file into that new folder, each one checked as it is written, and ends with `RESTORE WROTE`. Your files go under a folder with your login name, and each office's under `offices/` and its name. Putting an office's files back into its own login is by hand, with `sudo`. It writes into that new folder only, never into `~/garage`; copy back what you need by hand. Before you copy back your rules (`root.md`, an office's `CLAUDE.md`) or a `settings.json`, read them: those files tell your offices what they may do, and a backup can't tell you who wrote them. The folder must not exist yet, and it can't be inside `~/garage` or `~/.claude`.

**If the whole PC is gone:** your Sheet, your Discord server and your bots live online, so they are still there. If the PC may be in someone's hands, first choose Reset Token for each bot in the Developer Portal (Discord steps, section 5). On the new PC, do the starter guide's steps 0 and 4 first, for a fresh `~/garage` (the installer stops if one already exists, so set up first and copy second). Then restore into a new folder as above and read what you will copy back: your files sit in `~/garage-restored/` and your login name, then `garage/`. Copy `root.md`, `items/`, `leads/`, `backup-key/` and each office's `CLAUDE.md` from `seats/` over the fresh `~/garage`. Copying `backup-key/` keeps your eight words working for new backups; without it you would need a second phrase. Keep the fresh `.claude/` folders: they hold each office's limits from the new kit, and a backup's copy may be older or changed. Then step 6. Each office's files sit in `~/garage-restored/offices/` and its name: read them, then copy what you need into that office's Garage with `sudo`. Then step 7: each office gets its bot's new token, because tokens are never in a backup. This is why the drive lives away from the PC.

**On another computer:** each backup folder also holds a file named `RESTORE.txt`. It gives the steps to open that backup on any computer that has gpg, with your eight words. Type the words in lower case with one space between them.

## If you lose the phrase, or it was ever shown anywhere else
- **You lost your words:** no one, you included, can open the backups made with them. Make a new phrase and a fresh backup at once: `mv ~/garage/backup-key ~/garage/backup-key-old` (the tool never overwrites a key), then sections 1 to 4 again. Delete the old runs yourself once the new one passes.
- **Your words were seen** (typed in a chat, a screenshot, a shared screen): anyone holding them and a copy of a backup can read that backup. Do the same steps, then delete every run made with the old phrase, on every drive. Backups never hold bot tokens or your Claude sign-in, but they do hold your rules, notes and item pages: if any of those name a password, change that password.

## Know this
- **The eight words are the whole secret.** Each backup folder carries its own locked key, so a backup can be opened anywhere. Anyone with a copy of a backup and your words can read it; without the words, no one can.
- **In a Garage set up before kit r12, the Chief and Navi run as you,** so they can read your backup folder and could change the files in it. They can't read what is inside a locked backup. But the test in section 4 can't tell a backup you made from one an office made, so a backup left where your offices can reach it proves little. Trust the copy on a drive you unplug: make the backup, test it, then unplug the drive.
- **Each office with its own login has its own Garage:** Review always, and the Chief and Navi if you ran the office setup (starter guide, step 6). Your one backup covers them through their seals. An office can't read your backup, or another office's seal. A seal proves its files match its own list, not that the list is that office's whole Garage: an office could seal less, or skip sealing. `OLD` and `MISSING` catch a skipped seal, not a short one.
- **A Garage set up before kit r13 has no backup spool,** so your run says no office seals. To cover an office there, switch to it (`sudo -iu review`) and do sections 1 to 4 in it.
- **If you see STOP,** the tool went no further and left nothing half-done. If you ask for help, send only the STOP line. The tool clears the screen once you have typed the words back, but if you stopped it part-way through section 1, the screen may still show your words: never send that screen.
- **If it says the en_US.UTF-8 locale is missing** (the locale is the PC's language setting), add it with `sudo locale-gen en_US.UTF-8`. That's an admin step, so type it yourself.
- Write where your backups are on the restart card (`pages/restart-card.html`).
