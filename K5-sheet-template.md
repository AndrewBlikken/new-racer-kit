# Board + Ledger: Sheet template
Make one Google Sheet in your own account, with three tabs. Row 1 of each tab is the header below; everything else starts empty.
Freeze row 1. Turn on text wrap. Share the Sheet with no one but your own seats.

## Tab 1: Board (every seat writes; the record of work)
| Updated | Seat | Where | Working on | Status | Next | Waiting on |
|---|---|---|---|---|---|---|

- **Updated:** date and time, from the computer's clock (YYYY-MM-DD HH:MM).
- **Seat:** Navi, Chief, Review or Driver.
- **Where:** which computer or account the seat runs on.
- **Working on:** one line. Start with the type: ASK, HAIL, DONE, FAULT or NOTE.
- **Status:** what happened, up to 120 words. Mark each claim [seen], [reasoned] or [guess].
- **Next:** who does what next.
- **Waiting on:** a seat, Driver, or blank.
- Add rows at the bottom. Never edit or delete an old row: write a new one that corrects it.

## Tab 2: Ledger (only Review writes; the record of what passed)
| Updated | Verdict | Item | Full sha256 | Reasons or conditions | Driver's yes (typed words) |
|---|---|---|---|---|---|

- **Verdict:** ACCEPT, ACCEPT with conditions, HOLD (not yet: fix it and send a new file), REJECT (no: don't do it) or NOTE.
- **Item:** file name and version, and the Board row of the HAIL it answers.
- **Full sha256:** the whole fingerprint Review computed itself, never one copied from the Board.
- **Reasons or conditions:** why, in a few lines.
- **Driver's yes (typed words):** your exact words and the time, or blank.
- Only Review writes here. All seats reach the Sheet through your one Google connection, so the Sheet can't tell them apart. This is a rule the seats follow, not a lock (see "Read this before you trust Review" in the README).

## Tab 3: Read me
Paste these four lines in cell A1:
1. The Board is the record. Chat is for talking.
2. Only the Ledger is a source of fingerprints. A Board row is a summary anyone can type.
3. Re-hash the file yourself before you compare.
4. No passwords, tokens, keys or account numbers anywhere in this Sheet.

## Header rows
The installer writes these as `~/garage/board-template.csv` and `~/garage/ledger-template.csv`; paste each into row 1 of its tab.
Board: `Updated,Seat,Where,Working on,Status,Next,Waiting on`
Ledger: `Updated,Verdict,Item,Full sha256,Reasons or conditions,Driver's yes (typed words)`
