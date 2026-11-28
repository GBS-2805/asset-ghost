# 20_vector — SVG, icons, illustration

| Folder | What goes in it |
|---|---|
| `icons/` | icon sets, one SVG per glyph |
| `illustrations/` | spot art, characters, scenes |
| `logos/` | brand marks and wordmarks, with each brand's rules noted |
| `textures/` | vector patterns, grain, halftone, mesh gradients |

## Rules

- An icon set is filed as a set, in its own folder (`lucide/`, `tabler/`) — never exploded into one flat folder.
- One travel format: SVG. An `.ai` or `.eps` master stays with the source, not here.
- Optimise before filing, but never strip a `<title>` or a licence comment the set ships with.
- Logos: the *file* is CC0 or OFL; the *trademark* is not. Put the brand's usage rule on the `00_admin/LICENSES.md` line.
- **Pin the set's release** on that line (`Lucide 1.75.0`, `simple-icons 14.2`). Icon sets add, rename and retire glyphs every few months; without the version, "the icons I use" stops meaning anything the first time you update.

## Where to get more

`00_admin/GRAB-LIST.md` → ICONS (Lucide, ISC; Tabler, MIT; SuperTinyIcons) and VECTOR (simple-icons). Tabler's repo is 1 GB — browse the `icons/` tree, take the set you need.
