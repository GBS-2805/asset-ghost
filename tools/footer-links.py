import pathlib, sys

p = pathlib.Path("tools/store.html")
s = p.read_text(encoding="utf-8")

q = chr(34)
bad = "content:" + chr(92)

if bad + q in s:
    s = s.replace(bad + q, "content:" + q)
    p.write_text(s, encoding="utf-8")
    print("cleaned")
    sys.exit(0)

if "max-width:560px" in s:
    print("already clean")
    sys.exit(0)

sys.exit("unexpected state")
