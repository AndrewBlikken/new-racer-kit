# RallyReady Garage kit

You race. AI works.

An AI crew that works on your own computer and never does anything big without your yes.

Three Claude Code seats run on your Linux PC. A Google Sheet keeps the record. Discord is your remote, so you can talk to the crew from your phone. Four kinds of action always wait for you.

## New here? Read this first
- **Who it's for:** anyone comfortable typing a few commands into a terminal. You don't need to write code.
- **What you need:** a Linux PC that can stay on (Ubuntu works best), a paid Claude plan (Pro or higher; the free plan doesn't include Claude Code, and a Console API account can't reach your Sheet), a Google account, and a Discord account with two-factor sign-in on. One plan covers all three seats. The full list is in K1.
- **How long:** one evening, about three hours.
- **Start here:** open **K1-starter-guide.md** and follow its steps, 0 to 12, in order. Step 0 installs Claude Code.

## Words you'll see
| Word | Means |
|---|---|
| Seat | One AI helper with one job: **Navi** plans, **Chief** does the work, **Review** checks it |
| Driver | You. Only you say yes |
| Root | Your one page of rules (`~/garage/root.md`) |
| Board | The Sheet tab where the crew writes what it is doing |
| Ledger | The Sheet tab where Review writes ACCEPT or HOLD |
| Hash | A file's fingerprint (sha256). Review checks the exact file by it, so nothing can change after it is checked |
| Hail drop | The folder `/srv/garage-hails`. The Chief copies a file there so that Review, on its own login, can read it |

## The four things that wait for your yes
Anything that:
1. runs as root (admin),
2. touches a key, password or token,
3. spends money,
4. goes public.

Review checks it first, then you say yes. Everything else the crew just does and writes down.

## What's here
| File | What it is |
|---|---|
| K1-starter-guide.md | **Start here:** what you need, the three seats, steps 0 to 12 |
| garage-setup.sh | Makes one folder, `~/garage`: your Root, three seat files, the Sheet's header rows, the Work Order's RULES row and a small fingerprint helper |
| K5-sheet-template.md | Your Sheet's four tabs: Board, Ledger, Work Order and Read me |
| K6-discord-steps.md | One private server, one bot per seat, and how to connect each seat so only you can message it |
| garage-review-setup.sh | The kit's one admin step, run by you: checks the kit against its fingerprint, then gives Review its own Linux login, its own copy of the kit, and the hail drop where the Chief leaves files for Review to read |
| SHA256SUMS | The fingerprint of every file in the kit. The kit's own fingerprint, which you type in K1 step 6, is on the release page, not in here |
| garage-connect | Connects a login's seats to their bots: Bun and the Discord plugin if they're missing, each token at a hidden prompt, then the start commands |
| garage-add-item | Asks 12 questions about a device or an account and writes one page about it. It gives the crew no access |
| K7-backup-steps.md | How to seal a copy of your Garage, make the eight-word recovery phrase that opens it, test it, and get your files back |
| garage-backup | The backup tool. The installer copies it to `~/garage/bin`. You make the recovery phrase, check it, test a backup and restore one in your own terminal. The tool is built to refuse those steps in a seat's window: that stops a slip, not a seat set on it |
| garage-backup-words.txt | The 8,192 plain words your recovery phrase is drawn from. The installer copies it to `~/garage/bin`, beside the tool |
| test_*.py | The kit's own tests. You don't need them to use the kit |
| pages/ | Two pages to open in a browser and print: `bring-your-other-tech.html` and `restart-card.html` |
| install/ | Small helper scripts. garage-connect runs two of them for you: `s5-radio.sh` takes each bot's token at a hidden prompt, and `s6-seats.sh` makes each seat's start command. The other three are for a guided install, when someone sets the kit up with you step by step |
| CHANGELOG.md | What changed in each version |
| LICENSE | MIT licence for the scripts |

## Start
Read K1-starter-guide.md, then run:

    bash garage-setup.sh --name YOURNAME --board YOUR_SHEET_LINK

garage-setup.sh needs no admin rights and no network. It installs nothing, makes no accounts or keys, never overwrites a folder and starts nothing. To undo it, delete `~/garage`.

## Read this before you trust Review
Review's rules are words in a file. A prompt alone doesn't hold a seat to its job: if Review runs on the same Linux login as the Chief, it can read and change everything the Chief can, and its rules are only a request.

So run Review on its own Linux login: a separate user on the PC (K1 step 6 shows how) or a separate machine. Your home folder is private to your login, so Review gets its own copy of the rules, which the Chief can't edit.

One gap remains, and you should know it. All three seats reach your Sheet through the same Google connection (K1 step 5), so the Sheet can't tell them apart. "Only Review writes the Ledger" is a rule the seats follow, not a lock. The same goes for Review sharing your Claude account. The rules still catch honest mistakes. They just can't stop a seat that ignores them.

## Stuck?
Write down the step number and what you saw on the screen, then ask whoever gave you the kit. Every snag helps make the next version clearer.

## Licence
- Scripts (garage-setup.sh and every script in install/): MIT. See LICENSE.
- Guides (the .md files): Creative Commons Attribution 4.0 (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/

## No warranty
The kit is provided as is (see LICENSE). You are the Driver: you decide what runs on your box.
