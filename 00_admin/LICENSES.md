# License Log

One line per asset. No license line = the file does not belong in the vault.

```
- name — path — source — license — date
```

- `name` — the file as filed, e.g. `inter_sans_ofl.woff2`
- `path` — relative to the vault root, e.g. `10_fonts/sans/inter_sans_ofl.woff2`
- `source` — the URL the file came from, not the site's name
- `license` — the licence as the source states it (`SIL OFL 1.1`, `CC0 1.0`, `MIT`, `own work`)
- `date` — the day it was filed, `YYYY-MM-DD`

## Rules

- One line per file. A set is one line only where every file in it shares the licence; otherwise one line per folder, licence stated once with the file count.
- Own work is logged too: source `own work`, licence as you grant it (`own work — personal, all rights reserved`).
- A licence that cannot be named is a licence that was not found. Delete the file; do not guess. "Probably free" is not a licence.
- The trail matters more than the tidiness: when a file leaves, strike the line out rather than deleting it.

## Export

`00_admin/licences.json` is generated from this file — never edit it by hand:

```
node 00_admin/export-licences.mjs          # rewrite the JSON
node 00_admin/export-licences.mjs --check  # exit 1 if it is stale
```

The exporter reads entries below the `---` rule, so new lines go under it.
A struck-through line stays in the export as `retired: true`.

---


- _example: inter_sans_ofl.woff2 — 10_fonts/sans/inter_sans_ofl.woff2 — https://github.com/rsms/inter — SIL OFL 1.1 — 2026-11-28_
