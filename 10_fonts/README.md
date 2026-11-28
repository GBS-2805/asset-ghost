# 10_fonts — type

One face, one file, one licence line. Subfolders are by role, not by foundry.

| Folder | What goes in it |
|---|---|
| `display/` | poster and headline faces — large sizes, strong personality |
| `serif/` | text serifs, old-style through didone |
| `sans/` | grotesk, neo-grotesk, geometric and humanist sans |
| `mono/` | monospaced faces, screen and code |

## Rules

- Travel format is **woff2** for anything that may go on the web. Keep the foundry's original only where conversion is forbidden — the licence wins over the format rule.
- The licence file sits beside the face as `source-name_license.txt` where the foundry ships one; where it does not, the `00_admin/LICENSES.md` line carries the terms and the URL.
- **Keep the evidence, not just the link.** Where the terms live only on a page, save that page as a PDF in the family folder on the day you download. URLs rot and foundries rewrite terms; a dated PDF from the download day is what the ledger line points at.
- **Pin the version** on the ledger line — the family version or release the files came from (`4.1`, `v3.2`). Foundries rename weights and re-cut glyphs between releases, so "the Inter I installed" needs a number.
- A variable face is one file, not one file per weight.
- Subsetting is a licence question before it is a size question; note the answer on the `00_admin/LICENSES.md` line.

## Where to get more

`00_admin/GRAB-LIST.md` → FONTS: Inter, JetBrains Mono and Overused Grotesk are one-click and OFL. Google Fonts' `ofl/` tree is 3 GB — browse it, never download the repo.
