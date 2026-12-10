# Your Garage: starter guide
An AI crew that works on your computer, plans with you from your phone, and can't do anything that matters without your yes.
One evening to set up. Three seats. Four rules.

## What you need
- A Linux PC (Ubuntu works best) that can stay on.
- Claude Code installed on it and signed in.
- A Google account (for your Sheet).
- A Discord account, with Discord on your phone.
- About three hours.

## The three seats
- **Navi** plans with you. You talk to it from your phone. It keeps the to-do list on the Board and hands jobs to the Chief.
- **Chief** does the work on your computer. When a job touches one of the four things below, it stops and asks Review first.
- **Review** checks. It reads the exact file by its fingerprint (a sha256 hash) and writes ACCEPT or HOLD in the Ledger. Run it on its own account: a prompt alone doesn't hold a seat to its job (see "Read this before you trust Review" in the README).

**You are the Driver.** Only you say yes.

## The four rules (your Root)
Review grades it first, and you say yes, before anything that:
1. runs as root (admin),
2. touches a key, password or token,
3. spends money,
4. goes public.

Everything else the crew just does and writes down. At night the crew stays silent but keeps working.

## 10 steps
1. **Make your Sheet:** a Google Sheet in your own account with two tabs, Board and Ledger (see the Sheet template).
2. **Make your Discord server:** private, with one channel per seat (see the Discord steps).
3. **Make three bots,** one per seat. Keep each bot's token secret: paste it only into that seat's setup, never into a chat or the Sheet.
4. **Run the installer** on your PC: `bash garage-setup.sh --name YOURNAME`. It makes one folder, `~/garage`, and prints what it did. It needs no admin rights and starts nothing. Quiet hours default to 22-06; add `--quiet 23-07` to change them. Undo: delete `~/garage`.
5. **Read `~/garage/root.md`,** your one-page rules, and paste your Sheet's link on its "Board link:" line. Paste the header rows from `board-template.csv` and `ledger-template.csv` into the two tabs.
6. **Start Navi and the Chief,** each in its own terminal: `cd ~/garage/seats/navi && claude`, then the same for `chief`.
   **Give Review its own account:** make it yourself with `sudo adduser review`, log in as review, run the same `bash garage-setup.sh --name YOURNAME`, then start only `cd ~/garage/seats/review && claude`. Review then holds its own copy of the rules, which the Chief's account can't edit. That's the point.
7. **Connect each seat to its channel** and lock access to your Discord account only.
8. **Say hello from your phone** in your Navi channel. Navi should answer and post its first row on the Board.
9. **First job:** ask Navi for something small and safe, like "list what's using the most disk space". Watch the Chief do it and post a DONE row.
10. **First review:** ask for something that touches one of the four rules. Watch the Chief stop, Review grade it in the Ledger, and wait for your yes.

You're done when you've typed to Navi from your phone and the Chief has done one real job on your box.

## If something goes wrong
- A seat is quiet: check its terminal is still open.
- A seat asks you for a password or token in chat: say no. Tokens go only into setup screens.
- `~/garage` already exists: the installer stops rather than overwrite it. Rename or delete the old folder first.
- Anything else: stop that seat (close its terminal) and ask your helper in the tow-truck channel.
