# 🥇 FIRST TEN — the downloads that make this a vault

> **One command instead of ten clicks:** `python 00_admin/fetch.py`, run from the vault folder — it fetches 1, 2, 3, 5, 6, 7 and 10 into their shelves, prints 4, 8 and 9 as manual, and carries the licensed one-click extras from `GRAB-LIST.md`, and appends each fetched set's ledger line to `LICENSES.md` itself (`--queue` on the laptop queues the lines in `LAPTOP-QUEUE.md` instead; `--dry-run` previews, `--serial` fetches one at a time with progress bars; a bare shelf word fetches just that shelf: `fetch.py fonts`, `fetch.py cad`, and `--list` shows what every shelf holds).
>
> Appendix to the [store page](https://gbs-2805.github.io/asset-ghost/). [`GRAB-LIST.md`](GRAB-LIST.md) has about forty things in it; these ten come first, in this order, in one sitting. After the tenth is filed, the folder works — every shelf has something in it and you have run the download → name → log → file loop ten times.

**Licence-first still applies.** Each line says the licence; log one line in [`LICENSES.md`](LICENSES.md) as you file it. Big ones (over ~200 MB) get unzipped in `~/Downloads` first — only the keeper comes into the vault.

| # | Get | Licence | Lands in | Why this one first |
|---|---|---|---|---|
| 1 | [Inter 4.1](https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip) — zip of the whole family | OFL | `10_fonts/sans/` | the UI font; install it once and Figma stops falling back to a default |
| 2 | [JetBrains Mono 2.304](https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip) | OFL | `10_fonts/mono/` | a second mono proves the mono shelf is worth existing |
| 3 | [Overused Grotesk](https://github.com/RandomMaerks/Overused-Grotesk/archive/refs/heads/main.zip) | OFL | `10_fonts/display/` | Black → ExtraLight in one family: the poster workhorse |
| 4 | [Fraunces on Google Fonts](https://fonts.google.com/specimen/Fraunces) — "Download family" | OFL | `10_fonts/serif/` | a display serif with optical sizes; take the family zip, not the 3 GB `google/fonts` repo |
| 5 | [Lucide icons 1.75.0](https://github.com/lucide-icons/lucide/releases/download/1.75.0/lucide-icons-1.75.0.zip) | ISC | `20_vector/icons/` | 1,500 stroke icons that match each other — stop mixing icon styles |
| 6 | [Fluent Emoji](https://github.com/microsoft/fluentui-emoji/archive/refs/heads/main.zip) — the `assets/*/Color` SVG folders | MIT | `20_vector/illustrations/` | glossy 3D stickers that read as illustration, not chat |
| 7 | [Carbon Design Kit](https://github.com/carbon-design-system/carbon-design-kit/archive/refs/heads/master.zip) — 400 MB, so unzip in `~/Downloads` | Apache-2.0 | `30_ui/exports/` | a complete `.fig` UI library open in Figma: components, tokens, spacing |
| 8 | [ambientCG](https://ambientcg.com/) — one material, 2K | CC0 | `40_raster/textures/` | one PBR set is enough to learn what the texture shelf is for |
| 9 | [Poly Haven HDRI](https://polyhaven.com/hdris) — one 1K–2K studio | CC0 | `50_blender/hdri/` | the lighting test, and proof that a big `.exr` really crosses the sync |
| 10 | [Kenney assets](https://github.com/shorepine/kenney/archive/refs/heads/main.zip) — the 3D packs | CC0 | `50_blender/libraries/models/` | instant props, and the first thing you mark as an Asset in Blender |

**Nothing for CAD or posters yet, on purpose.** `GRAB-LIST.md` has real CAD (Keychron keyboards, KiCad's 3D library, the PAROL6 arm) but each needs its licence read before a single `.step` can enter — read one, then add the first `60_cad/step-library/` file. Poster templates start from your own work, not a download.

**After the ten:** open `00_admin/LICENSES.md`. Ten lines. Every file has a line, every line has a file — that is the whole loop, and the rest of `GRAB-LIST.md` is just more of the same.
