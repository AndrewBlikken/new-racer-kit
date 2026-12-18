# Board + Ledger: Sheet template
Make one Google Sheet in your own account, with four tabs. Row 1 of the Board, Ledger and Work Order tabs is the header below. The Work Order also has a RULES row in row 2. The Read me tab has no header. Everything else starts empty. You don't type the headers: step 5 of the starter guide imports them from files the installer makes.
After the import in step 5, do three small jobs. They are part of setup. On each of the first three tabs, freeze row 1 (View > Freeze > 1 row) and turn on text wrap (select the whole tab, then Format > Wrapping > Wrap). Then make the Ledger's Verdict column a dropdown (see Tab 2). Share the Sheet with no one. Your offices reach it through your own Google account. The one exception is a person in the Review office: see "A person in the Review office" in the starter guide.

## Tab 1: Board (every office writes; the record of work)
| Updated | Office | Where | Working on | Status | Next | Waiting on |
|---|---|---|---|---|---|---|

- **Updated:** date and time, from the computer's clock (YYYY-MM-DD HH:MM).
- **Office:** the office that wrote the row: Navi, Chief, Review or Driver.
- **Where:** which computer or account the office runs on.
- **Working on:** one line. Start with the type: ASK (a question), RADIO (the Chief asks Review to grade a file), DONE (a job is finished), FAULT (something went wrong) or NOTE.
- **Status:** what happened, up to 120 words. Mark each claim [seen], [reasoned] or [guess].
- **Next:** who does what next.
- **Waiting on:** an office, Driver, or blank.
- Add rows at the bottom. Never edit or delete an old row: write a new one that corrects it.

## Tab 2: Ledger (only Review writes; the record of what passed)
| Updated | Verdict | Item | Full sha256 | Checked | Found | Conditions | Driver's yes (typed words) |
|---|---|---|---|---|---|---|---|

- **Verdict:** ACCEPT, ACCEPT with conditions, HOLD (not yet: fix it and send a new file), REJECT (no: don't do it) or NOTE.
- **Item:** file name and version, and the Board row of the RADIO it answers.
- **Full sha256:** the whole fingerprint Review computed itself, never one copied from the Board.
- **Checked:** what Review fetched, hashed and read.
- **Found:** problems or risks, numbered. "None" if there are none.
- **Conditions:** what must happen before or after, or what would turn a HOLD into an ACCEPT.
- **Driver's yes (typed words):** your exact words and the time, or blank.
- **Make Verdict a dropdown,** so it's always one of the five. Select column B from row 2 down, choose Insert > Dropdown and enter the five verdicts. Under Advanced options pick "Show a warning", so a slip is flagged, not blocked.
- Only Review writes here. All offices reach the Sheet through your one Google connection, so the Sheet can't tell them apart. This is a rule the offices follow, not a lock (see "Read this before you trust Review" in the README).

## Tab 3: Work Order (Navi ranks the jobs; each office takes its top Ready line)
| Office | Rank | Item | Product | Done when | Gate | Status | Row |
|---|---|---|---|---|---|---|---|
| RULES | - | Navi writes and ranks the lines. Offices change only the Status of their own lines. No job? Take your top Ready line and set it Doing. Post a Board row. Blocked? Set Blocked and say why and who clears it. Take your next line. Done? Set Done and post a DONE row. | - | - | - | SURGE | - |

- Row 2 is the RULES row above. The import in step 5 brings it in with the header: don't retype it or change it. Its Status cell, **G2, is the throttle** (see below).
- **Office:** the office the line is for: Navi, Chief or Review. **Rank:** 1 is the top. **Item:** the job, in one or two lines.
- **Product:** what ships when it's done. **Done when:** how anyone can tell it's finished.
- **Gate:** "none", or "Review + your Ignition" for anything on Root's list (root, keys, money, public).
- **Status:** Ready, Doing, Blocked (and why), or Done. **Row:** the Board row it came from, if any.

### The throttle (G2)
Type one word in G2. Each office reads it every time it wakes.
- **SURGE** (the default): when an office finishes a line, it takes its next Ready line straight away.
- **CRUISE:** an office works one line, posts its DONE row, and waits for you or Navi before starting another. It uses less of your Claude plan.
- **HOLD:** each office finishes the line in hand, posts a row, and stops until G2 changes.
Only you change G2, or Navi when you tell it to. "Hold" or "stop" said to any office still stops it at once, whatever G2 says.

## Tab 4: Read me
Type these four lines into cells A1 to A4, one line in each cell:
1. The Board is the record. Chat is for talking.
2. Only the Ledger is a source of fingerprints. A Board row is a summary anyone can type.
3. Work out a file's fingerprint yourself (re-hash it) before you compare.
4. No passwords, tokens, keys or account numbers anywhere in this Sheet.

## Header rows
The installer writes these as `~/garage/board-template.csv`, `~/garage/ledger-template.csv` and `~/garage/workorder-template.csv`; import each into its tab: open the tab, click cell A1, choose File > Import > Upload, pick the file, and choose "Replace current sheet". The Work Order file holds row 1 and the RULES row; after importing, check that G2 reads SURGE. If G2 is empty, the file landed in one column: import it again, and this time set "Separator type" in the import box to Comma.
Board: `Updated,Office,Where,Working on,Status,Next,Waiting on`
Ledger: `Updated,Verdict,Item,Full sha256,Checked,Found,Conditions,Driver's yes (typed words)`
Work Order: `Office,Rank,Item,Product,Done when,Gate,Status,Row`
