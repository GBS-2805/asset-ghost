# ASSET VAULT 🛒 → [**Open the live asset store**](https://gbs-2805.github.io/asset-ghost/)

> Live GitHub-mining store with sidebar categories → [tools/store.html](https://gbs-2805.github.io/asset-ghost/tools/store.html) (the .html file also works locally by double-clicking it — favorites then live in that browser only; the shared `tools/favorites.json` backup auto-loads from the live page)

Single source of truth for design assets across four apps:
**Figma** (app/web UI) · **Illustrator** (vector/posters) · **Plasticity** (personal CAD) · **Blender** (3D illustration).

## The rules

1. **Apps are databases for what they manage.** Figma cloud holds UI kits/components/plugins. Blender's Asset Browser catalogs 3D. Only files apps can't manage live here.
2. **License-first:** no license → doesn't enter the vault. Log every addition in `00_admin/LICENSES.md`.
3. **Inbox triage:** downloads land in `01_inbox/` and are sorted or deleted weekly. Weekly, no exceptions.
4. **Naming:** `source-name_variant_license.ext` (e.g. `blush_outline-woman_cc0.svg`). A name has to survive both machines: no `: ? * " < > |`, no trailing dots or spaces, no two names differing only in case (`Inter.otf` / `inter.otf` collide and one gets renamed), and keep the whole path under ~200 characters so Explorer and Illustrator can open it.
5. **One format, one copy:** store the travel format (SVG / OTF / PNG / blend / STEP), never per-app duplicates.
6. **Asset Browser test:** a 3D asset that isn't marked/cataloged in Blender's Asset Browser isn't in the library.
7. **Secrets stay private:** tokens/keys live only in `80_private/`. That folder syncs between your two machines and is never published. Never paste tokens, keys, or passwords into chats, issues, or READMEs.

## Map

| Folder | Feeds | Holds |
|---|---|---|
| `01_inbox/` | (you) | the loading dock — unsorted downloads, emptied every week |
| `10_fonts/` | Figma, Illustrator | .otf/.ttf + license.txt per family, grouped display/serif/sans/mono |
| `20_vector/` | Illustrator, Figma, Blender | .svg only: illustrations, icons, logos, textures |
| `30_ui/` | Figma (cloud-first) | exported kit bits + plugin reinstallers not kept in Figma |
| `40_raster/` | all | photos, textures, mockups, palettes |
| `50_blender/` | Blender | addons (.zip), asset libraries (.blend, marked as assets), HDRI, brushes |
| `60_cad/` | Plasticity (later: NX Student) | STEP exports (`step-library/`) + read-only `.f3d` Fusion archive (`fusion/`) |
| `70_poster/` | Illustrator | poster templates, print presets, final exports |
| `80_private/` | (you) | tokens, license keys, installer copies — **never published** |
| `tools/` | your browser | `store.html`, the online asset store, and its saved favourites — a source catalogue, not part of the library |

## Sources, and which list to open

The **[store page](https://gbs-2805.github.io/asset-ghost/)** is the front door: browse, filter, favourite, from a phone or the laptop. The three files behind it answer the same question in other shapes, and each says so at its own top — `00_admin/SOURCES.md` (curated per app), `00_admin/GRAB-LIST.md` (one-click downloads with sizes), `00_admin/GITHUB-MINES.md` (search recipes). Nothing in any of them is an inventory of this folder.

## Admin files

- `00_admin/LICENSES.md` — one line per asset: name, source, license. This is the only record; nothing generates from it.
- `00_admin/SOURCES.md` — stores, kit pages, GitHub repos you buy/download from
- `00_admin/FIRST-TEN.md` — the ten downloads to start the vault with, in order
- `00_admin/fetch.py` — downloads first-ten and the licensed one-click extras straight into their shelves: `python 00_admin/fetch.py`, run from the vault folder
- `00_admin/shelf-audit.ps1` — read-only: every folder in every shelf with its file count, plus an automatic check against this ledger — folders with no line, lines with nothing on disk, and lines whose stated file count no longer matches. `powershell -ExecutionPolicy Bypass -File 00_admin\shelf-audit.ps1`
- `00_admin/WISHLIST.md` — future purchases/downloads with priority
- `00_admin/LAPTOP-QUEUE.md` — ledger lines the laptop queued; the desktop appends them and clears the queue
- `00_admin/SYNC.md` — how this one folder reaches both machines (Syncthing; no repo needed)

## Weekly, monthly and yearly checklist

- [ ] `01_inbox/` empty
- [ ] every new file named `source-name_variant_license.ext`
- [ ] new assets logged in `00_admin/LICENSES.md`
- [ ] run `powershell -ExecutionPolicy Bypass -File 00_admin\shelf-audit.ps1` and fix what it names — it walks all seven shelves, so there is nothing to rotate: a folder with no line gets a line (with its licence) or the bin, a line with nothing on disk gets struck or fetched again, and a file count that has drifted gets corrected
- [ ] Blender: new materials/models marked as assets + cataloged
- [ ] Figma: new kits/components published to team library, local copies deleted
- [ ] **monthly:** paste `00_admin/LICENSES.md` onto github.com, plus the other two admin docs if they changed — the off-site copy; the how is in `00_admin/SYNC.md`
- [ ] **yearly:** restore drill — pull one file back from `.stversions`, copy one file off the backup drive, and read `00_admin/LICENSES.md` from GitHub rather than from the folder. Whatever fails is the layer to fix; the steps are in `00_admin/SYNC.md`, **The yearly restore drill**.

## Blender wiring (once)

`Preferences → File Paths → Asset Libraries` → add `50_blender/libraries/`.
Asset Browser catalogs mirror that folder: `Materials`, `Models`.
