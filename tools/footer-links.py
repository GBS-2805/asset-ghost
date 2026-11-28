import pathlib, sys

p = pathlib.Path("tools/store.html")
s = p.read_text(encoding="utf-8")

if "footlinks" in s:
    print("already patched")
    sys.exit(0)

css = "  footer{padding:8px 18px;border-top:1px solid var(--line);color:var(--dim);font-size:11px}"
if css not in s:
    sys.exit("css anchor missing")

s = s.replace(
    css,
    css
    + "\n  footer .footlinks{display:block;margin-top:5px}"
    + "\n  footer a{color:inherit;text-decoration:none;border-bottom:1px dotted currentColor}"
    + "\n  footer a:hover{color:var(--text)}",
    1,
)

old = (
    "  <footer>Results via GitHub's public API — ⚖ pill = license check (no license → don't take). "
    "★ saves to Favorites. Never paste a token into this file.</footer>"
)
if old not in s:
    sys.exit("footer anchor missing")

base = "https://github.com/GBS-2805/asset-ghost/blob/main/00_admin/"
new = (
    "  <footer>Results via GitHub's public API — ⚖ pill = license check (no license → don't take). "
    "★ saves to Favorites. Never paste a token into this file.\n"
    '    <span class="footlinks">The vault\'s own lists: '
    f'<a href="{base}SOURCES.md" target="_blank" rel="noopener">sources — curated per app</a> · '
    f'<a href="{base}GRAB-LIST.md" target="_blank" rel="noopener">downloads — tested links and sizes</a> · '
    f'<a href="{base}GITHUB-MINES.md" target="_blank" rel="noopener">searches — recipes for the rest</a></span>\n'
    "  </footer>"
)

s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("patched")
