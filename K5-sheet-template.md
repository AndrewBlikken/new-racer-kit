# Board + Ledger: Sheet template
Make one Google Sheet in your own account, with four tabs. Row 1 of each tab is the header below; everything else starts empty.
Freeze row 1. Turn on text wrap. Share the Sheet with no one. Your seats reach it through your own Google account. The one exception is a person in the Review seat: see "A person in the Review seat" in the starter guide.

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
| Updated | Verdict | Item | Full sha256 | Checked | Found | Conditions | Driver's yes (typed words) |
|---|---|---|---|---|---|---|---|

- **Verdict:** ACCEPT, ACCEPT with conditions, HOLD (not yet: fix it and send a new file), REJECT (no: don't do it) or NOTE.
- **Item:** file name and version, and the Board row of the HAIL it answers.
- **Full sha256:** the whole fingerprint Review computed itself, never one copied from the Board.
- **Checked:** what Review fetched, hashed and read.
- **Found:** problems or risks, numbered. "None" if there are none.
- **Conditions:** what must happen before or after, or what would turn a HOLD into an ACCEPT.
- **Driver's yes (typed words):** your exact words and the time, or blank.
- **Make Verdict a dropdown,** so it's always one of the five. Select column B from row 2 down, choose Insert > Dropdown and enter the five verdicts. Under Advanced options pick "Show a warning", so a slip is flagged, not blocked.
- Only Review writes here. All seats reach the Sheet through your one Google connection, so the Sheet can't tell them apart. This is a rule the seats follow, not a lock (see "Read this before you trust Review" in the README).

## Tab 3: Work Order (Navi ranks the jobs; each seat takes its top Ready line)
| Seat | Rank | Item | Product | Done when | Gate | Status | Row |
|---|---|---|---|---|---|---|---|
| RULES | - | Navi writes and ranks the lines. Seats change only the Status of their own lines. No job? Take your top Ready line and set it Doing. Post a Board row. Blocked? Set Blocked and say why and who clears it. Take your next line. Done? Set Done and post a DONE row. | - | - | - | SURGE | - |

- Row 2 is the RULES row above: paste it as is. Its Status cell, **G2, is the Mode cell** (see below).
- **Seat:** Navi, Chief or Review. **Rank:** 1 is the top. **Item:** the job, in one or two lines.
- **Product:** what ships when it's done. **Done when:** how anyone can tell it's finished.
- **Gate:** "none", or "Review + your yes" for anything on Root's list (root, keys, money, public).
- **Status:** Ready, Doing, Blocked (and why), or Done. **Row:** the Board row it came from, if any.

### The Mode cell (G2): your throttle
Type one word in G2. Each seat reads it every time it wakes.
- **SURGE** (the default): when a seat finishes a line, it takes its next Ready line straight away.
- **CRUISE:** a seat works one line, posts its DONE row, and waits for you or Navi before starting another. It uses less of your Claude plan.
- **HOLD:** each seat finishes the line in hand, posts a row, and stops until G2 changes.
Only you change G2, or Navi when you tell it to. "Hold" or "stop" said to any seat still stops it at once, whatever G2 says.

## Tab 4: Read me
Paste these four lines in cell A1:
1. The Board is the record. Chat is for talking.
2. Only the Ledger is a source of fingerprints. A Board row is a summary anyone can type.
3. Re-hash the file yourself before you compare.
4. No passwords, tokens, keys or account numbers anywhere in this Sheet.

## Header rows
The installer writes these as `~/garage/board-template.csv`, `~/garage/ledger-template.csv` and `~/garage/workorder-template.csv`; paste each into its tab (the Work Order file holds row 1 and the RULES row; after pasting, check that G2 reads SURGE).
Board: `Updated,Seat,Where,Working on,Status,Next,Waiting on`
Ledger: `Updated,Verdict,Item,Full sha256,Checked,Found,Conditions,Driver's yes (typed words)`
Work Order: `Seat,Rank,Item,Product,Done when,Gate,Status,Row`
