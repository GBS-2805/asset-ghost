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

- **One machine writes this file.** Append lines on the desktop. (`fetch.py --queue` follows the same rule: on the laptop it writes the queue, not the ledger). On the laptop, put the lines in `00_admin/LAPTOP-QUEUE.md` instead and move them here the next time you are at the desktop — the laptop reads this file fine, it just does not write it. This is the one file in the vault edited from both sides, which makes it the likeliest `.sync-conflict`, and a conflict here loses a line rather than a file.
- One line per file. A set is one line only where every file in it shares the licence; otherwise one line per folder, licence stated once with the file count.
- **Pin the version.** Copy it from the download URL (`…/releases/download/1.75.0/…`), the foundry's release notes, or the family name. The source URL says where a file came from; only the version says *which* one — and a set that updates its glyphs, weights or terms is a different asset with the same name.
- Own work is logged too: source `own work`, licence as you grant it (`own work — personal, all rights reserved`).
- A licence that cannot be named is a licence that was not found. Delete the file; do not guess. "Probably free" is not a licence.
- The trail matters more than the tidiness: when a file leaves, strike the line out rather than deleting it.

## Keeping it honest

This file is the record. `00_admin/fetch.py` appends one line per set it
fetches (`--queue` on the laptop queues the line instead), and the one thing that
checks it is `00_admin/shelf-audit.ps1`: each run compares these lines with the
folders on disk and names a folder with no line, a line with nothing on disk,
and a line whose stated file count no longer matches. So the counts are checked
automatically — a set that gains or loses files is a line to update, not one to
leave. These three habits do the rest:

- every asset in the folder has a line here
- every line here points at a file that is actually in the folder
- a struck-through line (`~~…~~`) is a retired asset, kept so the source and date
  are not lost

---

New lines go below this rule.

- _example: inter_sans_ofl.woff2 — 10_fonts/sans/inter_sans_ofl.woff2 — https://github.com/rsms/inter — SIL OFL 1.1 — 4.1 — 2026-11-28_
- Inter-4.1/ (152 files) — 10_fonts/sans/ — https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip — SIL OFL 1.1 — 4.1 — 2026-11-29
- JetBrainsMono-2.304/ (52 files) — 10_fonts/mono/ — https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip — SIL OFL 1.1 — 2.304 — 2026-11-29
- Overused-Grotesk-main/ (110 files) — 10_fonts/display/ — https://github.com/RandomMaerks/Overused-Grotesk/archive/refs/heads/main.zip — SIL OFL 1.1 — n/a, branch main — 2026-11-29
- 20_vector/icons/icons/ from lucide-icons-1.75.0.zip (4,182 files: 2,091 svg + 2,091 json) — 20_vector/icons/ — https://github.com/lucide-icons/lucide/releases/download/1.75.0/lucide-icons-1.75.0.zip — ISC — 1.75.0 — 2026-11-29
- fluentui-emoji-main/ (12,637 files) — 20_vector/illustrations/ — https://github.com/microsoft/fluentui-emoji/archive/refs/heads/main.zip — MIT — n/a, branch main — 2026-11-29
- carbon-design-kit-master/ (81 files, 65 .sketch) — 30_ui/exports/ — https://github.com/carbon-design-system/carbon-design-kit/archive/refs/heads/master.zip — Apache-2.0 — n/a, branch master — 2026-11-29
- kenney-main/ (53,098 files: 48,281 png, 4,812 glb) — 50_blender/libraries/models/ — https://github.com/shorepine/kenney/archive/refs/heads/main.zip — CC0 1.0, stated in its README — n/a, branch main — 2026-11-29
- SuperTinyIcons-master/ (1,941 files: 775 svg, 483 .url) — 20_vector/logos/ — https://github.com/edent/SuperTinyIcons/archive/refs/heads/master.zip — MIT — n/a, branch master — 2026-11-29
- simple-icons-develop/ (3,539 files: 3,476 svg) — 20_vector/logos/ — https://github.com/simple-icons/simple-icons/archive/refs/heads/develop.zip — CC0 1.0 copyright with brand trademarks excluded, see DISCLAIMER.md — n/a, branch develop — 2026-11-29
- sticker-mockup-freebie-master/ (8 files, 52.5 MB .psd + 3 .psb) — 40_raster/mockups/ — https://github.com/dennisreimers/sticker-mockup-freebie/archive/refs/heads/master.zip — GraphicBurger royalty-free freebie, no redistribution; the repo's MIT covers only the repo — n/a, branch master — 2026-11-29
- gridfinity_extended_openscad-main/ (193 files: 116 .scad, 26 .stl) — 60_cad/step-library/ — https://github.com/ostat/gridfinity_extended_openscad/archive/refs/heads/main.zip — GPL-3.0 — n/a, branch main — 2026-11-29
