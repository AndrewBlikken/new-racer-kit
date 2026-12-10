# Garage kit

A human-gated AI crew you can set up in an evening: three Claude Code seats on your own Linux PC, a Google Sheet as the record, Discord as your remote, and four kinds of action that always wait for your yes.

## What's here
| File | What it is |
|---|---|
| K1-starter-guide.md | Start here: what you need, the three seats, ten steps |
| garage-setup.sh | Makes one folder, `~/garage`: your one-page Root, three seat files, the Sheet's header rows |
| K5-sheet-template.md | The Board and Ledger columns for your Sheet |
| K6-discord-steps.md | One server, one bot per seat, owner-only access |
| LICENSE | MIT licence for the script |

## Start
Read K1-starter-guide.md, then run `bash garage-setup.sh --name YOURNAME`.

The installer needs no admin rights, uses no network, installs nothing, makes no accounts or keys, never overwrites a folder, and starts nothing. Undo: delete `~/garage`.

## Read this before you trust Review
Review's rules are words in a file. A prompt alone doesn't hold a seat to its job: if Review runs on the same account as the Chief, it can read and change everything the Chief can, and its rules are only a request.

So run Review on its own account: a separate user on the PC (K1 step 6 shows how), or a separate machine. Your home folder is private to your account, so Review gets its own copy of the rules that the Chief can't edit. Give that account write access to the Ledger tab only, and read access to the Board. Give the Chief and Navi write access to the Board and read access to the Ledger.

## Licence
- Script (garage-setup.sh): MIT. See LICENSE.
- Guides (the .md files): Creative Commons Attribution 4.0 (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/

## No warranty
The kit is provided as is (see LICENSE). You are the Driver: you decide what runs on your box.
