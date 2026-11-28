import pathlib, sys

p = pathlib.Path("tools/store.html")
s = p.read_text(encoding="utf-8")

if "max-width:560px" in s:
    print("already done")
    sys.exit(0)

old_css = (
    "  footer .footlinks{display:block;margin-top:5px}\n"
    "  footer a{color:inherit;text-decoration:none;border-bottom:1px dotted currentColor}\n"
    "  footer a:hover{color:var(--text)}"
)
if old_css not in s:
    sys.exit("css anchor missing")

new_css = (
    "  footer .footlinks{display:block;margin-top:5px}\n"
    "  footer a{color:inherit;text-decoration:none;border-bottom:1px dotted currentColor}\n"
    "  footer a:hover{color:var(--text)}\n"
    "  footer .footlinks a{display:inline-block}\n"
    "  footer .footlinks a+a::before{content:\\\"\u00b7\\\";margin:0 .45em;border:0}\n"
    "  @media (max-width:560px){\n"
    "    footer{padding-right:74px}\n"
    "    footer .footlinks a{display:block;margin-top:4px}\n"
    "    footer .footlinks a+a::before{content:\\\"\\\";margin:0}\n"
    "  }"
)
s = s.replace(old_css, new_css, 1)

start = s.find('<span class="footlinks">')
if start == -1:
    sys.exit("span anchor missing")
end = s.find("</span>", start)
if end == -1:
    sys.exit("span close missing")
chunk = s[start:end]
s = s[:start] + chunk.replace("</a> \u00b7 <a href=", "</a><a href=") + s[end:]

p.write_text(s, encoding="utf-8")
print("patched")
