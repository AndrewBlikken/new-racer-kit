# Backup steps: seal a copy of your Garage
About 15 minutes, in your first week. You do the phrase steps yourself, in your own terminal. Never ask a seat to do them for you.

Your Garage is small: your rules, each seat's file, your items and your notes. `garage-backup` seals a copy of it in a folder or on a drive you name. What opens a sealed copy is a recovery phrase: eight plain words the tool makes for you. It runs as you, with no admin rights and no network. The installer put it at `~/garage/bin/garage-backup`.

**What goes in:** the `~/garage` folder, plus your Claude Code settings file and instructions file if you have them.

**What never goes in:** your bot tokens, your Claude sign-in, anything named like a token, a key, a password store or `.env`, photos, video and audio, and any file over 64 MB.

## 1. Make your recovery phrase, once
Open a terminal yourself. Don't use a seat's window, and don't ask a seat to do this. The tool is built to refuse this step in a seat's window. That stops a slip; it can't stop a seat that is set on it, because your seats run as you.

    ~/garage/bin/garage-backup keygen

It shows eight words, once, and keeps them nowhere on the computer.

**If it says a backup key exists already and you never made one, stop.** Something else made that key, and whoever made it may hold what opens it. Don't back up to it. Move it aside (`mv ~/garage/backup-key ~/garage/backup-key-old`), run `keygen` again yourself, and tell whoever helps you with your Garage.

**Made a backup key with kit v1.7?** It was a long key block, not words, and it still works: `run` still seals to it, and `test-restore` and `restore` still ask you to paste the block. To move to a phrase, move that key aside (`mv ~/garage/backup-key ~/garage/backup-key-v1.7`), then start this section again. Keep the old block in your password manager for as long as you keep the backups made with it.

1. Put the eight words in your password manager now, on one line, as a note named "garage backup phrase".
2. The tool asks for the words back. Copy them from the note you just saved and paste them at the prompt, then press Enter. Nothing shows as you paste. Capitals and extra spaces don't matter. This proves your note is right before anything depends on it.
3. The screen clears. Copy the last line into the same note. It starts `RESULT: recovery phrase set` and holds your key's fingerprint.
4. Copy any ordinary word, so the phrase is off the clipboard.

Without those eight words, no backup can be opened. Never put them in a chat, a file or a seat's window.

If the words you give back are wrong three times, the tool clears the screen, stops and makes nothing. Run it again. It makes new words, so replace the ones in your note.

## 2. Make a backup
Plug in the drive, or pick the folder, that the backup should go to. It can't be inside `~/garage` or `~/.claude`.

    ~/garage/bin/garage-backup run --to YOUR_DRIVE

It makes `YOUR_DRIVE/garage-backup/run-<time>/` with the sealed file, a short summary and what it takes to open the backup anywhere with your words, and ends with `RESULT: backup run-... sealed`. It never asks for your words. The summary's `recipient` line should show the fingerprint in your note. If it doesn't, stop and don't trust that backup: something changed your key file.

Nothing runs this for you. Make a backup whenever your Garage has changed in a way you'd hate to redo. You may ask a seat to run this one step, because it needs no secret.

## 3. Check your phrase, in seconds
In your own terminal again:

    ~/garage/bin/garage-backup check-phrase YOUR_DRIVE/garage-backup/run-<time>

Paste the words from your note when it asks. Look for `PHRASE OK`. It takes seconds, and you can do it any time you wonder whether your note still works.

A backup made with a kit v1.7 key block has no phrase, so this check stops on it and says so. `PHRASE WRONG` means the words in your note don't open that backup. Nothing was shown and nothing changed. Don't rely on that note: see "If you lose the phrase".

## 4. Test the backup, in week one

    ~/garage/bin/garage-backup test-restore YOUR_DRIVE/garage-backup/run-<time>

Paste the words when it asks. It opens the backup in memory, checks every file against the list sealed inside it and writes nothing to disk. Look for `RESTORE PASS`. A backup that has never been tested is a hope.

A pass proves two things: the backup opens with your words, and its files match its own list. It does not prove who made the backup. Sealing needs no secret, so anything running as you could write a backup that passes. That is why the copy to trust is one on a drive you unplugged right after you made it (see "Know this").

## Getting your files back
In your own terminal:

    ~/garage/bin/garage-backup restore YOUR_DRIVE/garage-backup/run-<time> --into ~/garage-restored

Paste your words when asked. It checks the whole backup first, and writes nothing if the check fails. Then it writes every file into that new folder, each one checked as it is written, and ends with `RESTORE WROTE`. It writes into that new folder only, never into `~/garage`; copy back what you need by hand. Before you copy back your rules (`root.md`, a seat's `CLAUDE.md`) or a `settings.json`, read them: those files tell your seats what they may do, and a backup can't tell you who wrote them. The folder must not exist yet, and it can't be inside `~/garage` or `~/.claude`.

**On another computer:** each backup folder also holds a file named `RESTORE.txt`. It gives the steps to open that backup on any computer that has gpg, with your eight words. Type the words in lower case with one space between them.

## If you lose the phrase, or it was ever shown anywhere else
- **You lost your words:** no one, you included, can open the backups made with them. Make a new phrase and a fresh backup at once: `mv ~/garage/backup-key ~/garage/backup-key-old` (the tool never overwrites a key), then sections 1 to 4 again. Delete the old runs yourself once the new one passes.
- **Your words were seen** (typed in a chat, a screenshot, a shared screen): anyone holding them and a copy of a backup can read that backup. Do the same steps, then delete every run made with the old phrase, on every drive. Backups never hold bot tokens or your Claude sign-in, but they do hold your rules, notes and item pages: if any of those name a password, change that password.

## Know this
- **The eight words are the whole secret.** Each backup folder carries its own locked key, so a backup can be opened anywhere. Anyone with a copy of a backup and your words can read it; without the words, no one can.
- **Your seats run as you,** so they can read your backup folder and could change the files in it. They can't read what is inside a sealed backup. But the test in section 4 can't tell a backup you made from one a seat made, so a backup left where your seats can reach it proves little. Trust the copy on a drive you unplug: make the backup, test it, then unplug the drive.
- **Review has its own Garage** under its own login. This backup covers yours. To cover Review's too, switch to it (`sudo -iu review`) and do sections 1 to 4 there, with its own phrase note.
- **If you see STOP,** the tool went no further and left nothing half-done. If you ask for help, send only the STOP line. The tool clears the screen once you have typed the words back, but if you stopped it part-way through section 1, the screen may still show your words: never send that screen.
- **If it says the en_US.UTF-8 locale is missing,** add it with `sudo locale-gen en_US.UTF-8`. That's an admin step, so type it yourself.
- Write where your backups are on the restart card (`pages/restart-card.html`).
