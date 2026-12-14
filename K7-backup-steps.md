# Backup steps: seal a copy of your Garage
About 15 minutes, in your first week. You do the key steps yourself, in your own terminal. Never ask a seat to do them for you.

Your Garage is small: your rules, each seat's file, your items and your notes. `garage-backup` seals a copy of it to a backup key you make yourself, in a folder or on a drive you name. It runs as you, with no admin rights and no network. The installer put it at `~/garage/bin/garage-backup`.

**What goes in:** the `~/garage` folder, plus your Claude Code settings file and instructions file if you have them.

**What never goes in:** your bot tokens, your Claude sign-in, anything named like a token, a key, a password store or `.env`, photos, video and audio, and any file over 64 MB.

## 1. Make the key, once
Open a terminal yourself. Don't use a seat's window, and don't ask a seat to do this. The tool is built to refuse this step in a seat's window. That stops a slip; it can't stop a seat that is set on it, because your seats run as you.

    ~/garage/bin/garage-backup keygen

It prints a private key block once and keeps it nowhere on the computer. Only the public half stays, in `~/garage/backup-key/`.

**If it says `a backup key exists already` and you never made one, stop.** Something else made that key, and whoever made it may hold its private half. Don't back up to it. Move it aside (`mv ~/garage/backup-key ~/garage/backup-key-old`), run `keygen` again yourself, and tell whoever helps you with your Garage.

1. Put the block in your password manager now, as a note named "garage backup key".
2. Copy the last line into the same note. It starts `RESULT: key made` and ends with the key's fingerprint.
3. Close that terminal, and clear the clipboard.

Without that note, no backup can be opened. Never paste the block into a chat, a file or a seat's window.

## 2. Make a backup
Plug in the drive, or pick the folder, that the backup should go to. It can't be inside `~/garage` or `~/.claude`.

    ~/garage/bin/garage-backup run --to YOUR_DRIVE

It makes `YOUR_DRIVE/garage-backup/run-<time>/` with one sealed file and a short summary, and ends with `RESULT: backup run-... sealed`. The summary's `recipient` line should show the fingerprint in your note. If it doesn't, stop and don't trust that backup: something changed your key file.

Nothing runs this for you. Make a backup whenever your Garage has changed in a way you'd hate to redo. You may ask a seat to run this one step, because it needs no secret.

## 3. Test it, in week one
In your own terminal again:

    ~/garage/bin/garage-backup test-restore YOUR_DRIVE/garage-backup/run-<time>

When it asks, paste the private key block from your password manager, then press Enter and Ctrl-D. Nothing shows as you paste. It opens the backup in memory, checks every file against the list sealed inside it, writes nothing to disk and throws the key away. Look for `RESTORE PASS`. A backup that has never been tested is a hope.

A pass proves two things: the backup opens with your key, and its files match its own list. It does not prove who made the backup. Sealing needs only the public half of your key, which anything running as you can read, so a seat could write a backup that passes. That is why the copy to trust is one on a drive you unplugged right after you made it (see "Know this").

## Getting your files back
In your own terminal:

    ~/garage/bin/garage-backup restore YOUR_DRIVE/garage-backup/run-<time> --into ~/garage-restored

Paste your key when asked, as in section 3. It checks the whole backup first, and writes nothing if the check fails. Then it writes every file into that new folder, each one checked as it is written, and ends with `RESTORE WROTE`. It writes into that new folder only, never into `~/garage`; copy back what you need by hand. Before you copy back your rules (`root.md`, a seat's `CLAUDE.md`) or a `settings.json`, read them: those files tell your seats what they may do, and a backup can't tell you who wrote them. The folder must not exist yet, and it can't be inside `~/garage` or `~/.claude`.

## If you lose the key, or it was ever shown anywhere else
- **You lost your private key:** no one, you included, can open the backups made with it. Make a new key and a fresh backup at once: `mv ~/garage/backup-key ~/garage/backup-key-old` (keygen never overwrites a key), then `keygen`, `run --to` and `test-restore` as above. Delete the old runs yourself once the new one passes.
- **Your private key was seen** (pasted in a chat, a screenshot, a shared screen): anyone holding it and a copy of a backup can read that backup. Do the same steps, then delete every run made with the old key, on every drive. Backups never hold bot tokens or your Claude sign-in, but they do hold your rules, notes and item pages: if any of those name a password, change that password.

## Know this
- **Your seats run as you,** so they can read your backup folder and could change the files in it. They can't read what is inside a sealed backup. But the test in section 3 can't tell a backup you made from one a seat made, so a backup left where your seats can reach it proves little. Trust the copy on a drive you unplug: make the backup, test it, then unplug the drive.
- **Review has its own Garage** under its own login. This backup covers yours. To cover Review's too, switch to it (`sudo -iu review`) and do sections 1 to 3 there, with its own key note.
- **If you see STOP,** the tool went no further and left nothing half-done. If you ask for help, send only the STOP line, never a screen that shows a key block.
- **If it says the en_US.UTF-8 locale is missing,** add it with `sudo locale-gen en_US.UTF-8`. That's an admin step, so type it yourself.
- Write where your backups are on the restart card (`pages/restart-card.html`).
