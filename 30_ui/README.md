# 30_ui — app and web UI

The vault touches UI only where files have to travel; live kits stay in Figma.

| Folder | What goes in it |
|---|---|
| `exports/` | `.fig` exports, component packs, design-token files |
| `plugins/` | plugin installers and notes, only where the plugin is load-bearing |

## Rules

- A UI kit is one file — the `.fig` or the token JSON, not a folder of screenshots of the kit.
- **A paid kit keeps its proof.** File the order confirmation and the licence text (or a PDF of the licence page) beside the kit in `exports/`; the `00_admin/LICENSES.md` line names the licence and the kit version (`Untitled UI v4`), because kits renumber their components between releases — and this is what you produce if a client or an auditor asks.
- Design tokens (`tokens.json`, `.ase`) are the travel format between Figma, code and the shelves above; they live here, not in `40_raster/palettes/`.
- Carbon's kit is 400 MB: download, open in Figma, file the `.fig` — the ZIP does not belong in the vault.

## Where to get more

`00_admin/SOURCES.md` → Figma (Community, Untitled UI, Iconify, Blush); `00_admin/GRAB-LIST.md` → FIGMA (Carbon Design Kit).
