# 01_inbox — the loading dock

Small things land here first. Big downloads get triaged in `~/Downloads` and only the keeper comes in — see **Big downloads skip the inbox** below.

## Weekly triage (ten minutes)

1. Open the file. No licence, no place in the vault — delete it, or settle the licence at the source first.
2. Rename it: `source-name_variant_license.ext` (`inter_sans_ofl.woff2`, `lucide_icons_isc.svg`) — no `: ? * " < > |`, no names differing only in case (README rule 4).
3. Log one line in `00_admin/LICENSES.md`, using the schema at the top of that file.
4. Move it into the shelf that owns it, into the subfolder named in that shelf's README.
5. One travel format per asset — no `.otf` beside the `.woff2`, no `.zip` beside the unpacked folder.

This folder syncs to your other machine like everything else: an inbox is a work surface, not a backup.
Anything here that matters gets filed — filing is what makes it part of the vault.

## Big downloads skip the inbox

Anything over roughly **200 MB** — an HDRI set, a `.blend` library, a texture pack, a 400 MB `.fig` — stays in `~/Downloads` until you have unpacked it and know which files you actually want.

This folder syncs to both machines, so a 9 GB download that lands here crosses the network twice and takes two disks' worth of space before you have decided it is worth keeping. Unzip it in `~/Downloads`, move only the keepers into the shelf, delete the download. The inbox stays for things that need a decision, and the weekly triage stays ten minutes instead of an hour.
