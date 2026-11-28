# 50_blender — 3D and Grease Pencil

The Asset Browser is the database: a file that is not marked as an Asset is not in the library.

| Folder | What goes in it | In git? |
|---|---|---|
| `libraries/materials/` | `.blend` asset libraries, materials catalogs | yes |
| `libraries/models/` | `.blend` model libraries, catalogs | yes |
| `addons/` | add-on ZIPs and installers | **no** — re-downloadable, recorded in `SOURCES.md` |
| `hdri/` | `.hdr` / `.exr` environment maps | **no** — too large |

## Setup

File → Preferences → File Paths → Asset Libraries → point at `50_blender/libraries/`. Catalogs are **Materials** and **Models**.

## Rules

- An add-on is not an asset: the ZIP never enters git, its source URL does.
- HDRIs are re-downloaded from Poly Haven; `SOURCES.md` is the record, `WISHLIST.md` is the queue.
- One travel format per model: `.blend` where shaders must survive, glTF only when the file has to leave Blender.

## Where to get more

`GRAB-LIST.md` → BLENDER (matcaps, Kenney CC0 packs, brushes); `SOURCES.md` → Blender (nijiGPen, Grease Pencil Tools, Malt, Poly Haven, BlenderKit).
