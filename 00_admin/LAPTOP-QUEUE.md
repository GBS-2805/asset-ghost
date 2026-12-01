# Laptop queue

Lines waiting to go into `LICENSES.md`. The laptop writes here; the desktop does
the appending. That keeps one writer on the ledger, which is the only file in the
vault edited from both machines.

## Waiting

<!-- Add lines under this line. The desktop copies them into LICENSES.md and deletes them here. -->

- _nothing waiting_

## How it works

1. On the laptop, after filing an asset, add its line below **Waiting** — the same
   six fields as the ledger (`name — path — source — license — version — date`). `fetch.py --queue` appends the lines for the sets it fetches on its own.
2. Next time you are at the desktop, paste each line into `00_admin/LICENSES.md`
   under its `---` rule, then delete it from this file.
3. Empty queue means the ledger is current.

A conflict in this file costs a queue entry, not a ledger line — which is the
whole reason the queue exists instead of the laptop editing the ledger directly.
