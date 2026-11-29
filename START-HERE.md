# 🚀 START HERE — read once a week for a month, then never again

This is the idiot-proof version. The serious docs (README.md, 00_admin/) can wait until this feels natural.

**Ten files to start with:** [`00_admin/FIRST-TEN.md`](00_admin/FIRST-TEN.md) — one sitting, and the folder already works.

## The whole system in 20 seconds

> One folder. When you download something for design work, the keepers go here instead of `Downloads/`.
> Sorted folders so you can find things later. One clean-up day per week. That's it.
> Anything over ~200 MB gets unzipped in `Downloads/` first — only the files you want ride the sync.

## "I downloaded something. Where does it go?"

| I downloaded... | Matches when you say... | Drop it in |
|---|---|---|
| a font | "letters / typography" | `10_fonts/` → pick display · serif · sans · mono |
| an icon, illustration, logo, shape (SVG) | "flat picture that scales" | `20_vector/icons/` or `.../illustrations/` etc. |
| a photo, texture, mockup | "flat picture that's a real image" | `40_raster/photos/` or `.../textures/` etc. |
| a Blender add-on zip | "a thing I install INSIDE Blender" | `50_blender/addons/` |
| a Blender material or model I like | "3D stuff" | `50_blender/libraries/materials/` or `.../models/` (then mark as Asset in Blender) |
| an HDRI sky | "the 360° lighting thing" | `50_blender/hdri/` (these `.exr` files are big; Syncthing carries them to both machines) |
| a CAD file (.step / .stl) | "a 3D printable / measurable thing" | `60_cad/step-library/` |
| a poster template | "something I edit in Illustrator" | `70_poster/templates/` |
| a license key or token | "a password-like secret" | `80_private/` — 🚫 never uploaded, never shared |
| don't know / in a hurry | "whatever" | `01_inbox/` — deal with it later |

**Still unsure?** Inbox it. Never let "hmm, which folder?" block a download.

## Real-life examples

**"I got a free font from Fontshare."**
Unzip → put the `.otf` files in `10_fonts/sans/` (or the right style) → keep the `license.txt` next to them → double-click the .otf → **Install** so it appears in Illustrator → one line in `00_admin/LICENSES.md`. Done.

**"I saved 10 icons from Iconify."**
They export as .svg → `20_vector/icons/iconify_whatitshows_open.svg` → one line in `00_admin/LICENSES.md`. Done.

**"Poly Haven gave me a kitchen HDRI (.exr)."**
→ `50_blender/hdri/`. They are big, so the only copies are your two machines and the backup drive — Syncthing puts them on both. See `00_admin/SYNC.md`.

**"Plasticity emailed me a license token."**
Copy it into `80_private/plasticity-academic_token.txt` AND into your password manager as a secure note. Keep the installer in `80_private/` too. Never publish it, never paste it into chats.

## Do this once, in the first week: Syncthing, then Billfish (free)

**Before Billfish, set up Syncthing** — it is what puts this folder on both machines; the steps start at step 1 of `00_admin/SYNC.md`.

Billfish is a free app (Windows/Mac) that puts a visual browser on top of this folder — thumbnails, search, tags, drag-drop filing, browser clipper. It doesn't copy or move anything: it looks at these same folders.

1. Download from **billfish.cn** (the .cn domain — NOT billfish.org, that's a fishing charity) → install → create a library.
2. Point it at the vault's folders — **add 10–70 folders, NEVER `80_private/`** (secrets) or `01_inbox/` (unsorted junk doesn't need thumbnails).
3. From then on: download → drag into Billfish → it lands in the right vault folder with a thumbnail. The "manual" part mostly disappears.
4. Figma/Illustrator/Blender/Plasticity never see the difference — folders unchanged.

And if Billfish ever gets discontinued: folders are still exactly as organized as before. Nothing to migrate.

## The weekly cleanup (15 minutes, once a week)

1. Open `01_inbox/`.
2. For each file: move it home (table above) **or delete it**. Can't decide? Ask once per file type, then you know forever.
3. Spot a file with no license info anywhere in the vault? Delete it or find its license.
4. **Spot-check one shelf** — pick the next one on the list (fonts → vector → ui → raster → blender → cad → poster): every file has a line in `00_admin/LICENSES.md`, every line has a file. One shelf a week is the whole audit.
5. Close. Done. That is the entire maintenance cost.

Skipped a month? No disaster — the inbox just has 40 files. One long coffee, triage, back to normal.

## Rules of thumb (only 3)

- 🏷️ **No license = not kept.** (Check the download page for "free" / CC0 — 10 seconds.)
- 📛 **Name for future-you:** `source-name_variant_license.ext` (e.g. `blush_outline-woman_cc0.svg`). Too lazy? Fine — the folder already says a lot.
- 🚫 **`80_private/` is never published**, and nothing carries it off your machines automatically — it has two deliberate copies of its own (see `80_private/README.md`).

## What this folder does NOT do (so nobody's disappointed)

- No app auto-scans it — **one exception:** Blender's Asset Browser, pointed at `50_blender/libraries/` once. Then materials/models really do appear inside Blender automatically.
- Syncthing is not a backup. Three layers cover that: versioning for the last 30 days, a drive or a third machine for the assets, and the monthly paste of `00_admin/` to GitHub for the ledger. All three are written down in `00_admin/SYNC.md`.
- Nothing replaces the apps. It's just the tidy shelf they all reach into.
