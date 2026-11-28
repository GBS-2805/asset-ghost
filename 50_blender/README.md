# 50_blender — 3D and Grease Pencil

The Asset Browser is the database: a file that is not marked as an Asset is not in the library.

| Folder | What goes in it | Keep a copy? |
|---|---|---|
| `libraries/materials/` | `.blend` asset libraries, materials catalogs | yes |
| `libraries/models/` | `.blend` model libraries, catalogs | yes |
| `addons/` | add-on ZIPs and installers | only the ones you install — re-downloadable, so `SOURCES.md` carries the URL |
| `hdri/` | `.hdr` / `.exr` environment maps | the skies you actually light with — they are large and Syncthing copies them to both machines |

## Setup

File → Preferences → File Paths → Asset Libraries → point at `50_blender/libraries/`. Catalogs are **Materials** and **Models**.

## Rules

- An add-on is not an asset: the ZIP is re-downloadable, so what you keep is its URL in `SOURCES.md`.
- HDRIs are big. Keep the few you light with in `hdri/` and delete the rest after the job — `SOURCES.md` says where to get them again, `WISHLIST.md` is the queue.
- One travel format per model: `.blend` where shaders must survive, glTF only when the file has to leave Blender.

## Where to get more

`GRAB-LIST.md` → BLENDER (matcaps, Kenney CC0 packs, brushes); `SOURCES.md` → Blender (nijiGPen, Grease Pencil Tools, Malt, Poly Haven, BlenderKit).
