# License Log

One line per asset. No licence line = the file does not belong in the vault.

```
- name — path — source — license — version — date
```

- `name` — the file as filed, e.g. `inter_sans_ofl.woff2`
- `path` — relative to the vault root, e.g. `10_fonts/sans/inter_sans_ofl.woff2`
- `source` — the URL the file came from, not the site's name
- `license` — the licence as the source states it (`SIL OFL 1.1`, `CC0 1.0`, `MIT`, `own work`); where the source ships the text, keep that copy beside the asset
- `version` — the release the file came from (`1.75.0`, `v4`, the foundry's family version), or `n/a` when the source has no releases and `own work` for your own files
- `date` — the day it was filed, `YYYY-MM-DD`

## Rules

- **One machine writes this file.** Append lines on the desktop. On the laptop, put the lines in `00_admin/LAPTOP-QUEUE.md` instead and move them here the next time you are at the desktop — the laptop reads this file fine, it just does not write it. This is the one file in the vault edited from both sides, which makes it the likeliest `.sync-conflict`, and a conflict here loses a line rather than a file.
- One line per file. A set is one line only where every file in it shares the licence; otherwise one line per folder, licence stated once with the file count.
- **Pin the version.** Copy it from the download URL (`…/releases/download/1.75.0/…`), the foundry's release notes, or the family name. The source URL says where a file came from; only the version says *which* one — and a set that updates its glyphs, weights or terms is a different asset with the same name.
- Own work is logged too: source `own work`, licence as you grant it (`own work — personal, all rights reserved`).
- A licence that cannot be named is a licence that was not found. Delete the file; do not guess. "Probably free" is not a licence.
- The trail matters more than the tidiness: when a file leaves, strike the line out rather than deleting it.

## Keeping it honest

This file is the record. Nothing generates from it and nothing checks it, so
these are the three habits that keep it true:

- every asset in the folder has a line here
- every line here points at a file that is actually in the folder
- a struck-through line (`~~…~~`) is a retired asset, kept so the source and date
  are not lost

---

New lines go below this rule.

- _example: inter_sans_ofl.woff2 — 10_fonts/sans/inter_sans_ofl.woff2 — https://github.com/rsms/inter — SIL OFL 1.1 — 4.1 — 2026-11-28_
