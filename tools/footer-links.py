import pathlib, sys

q = chr(34)

p = pathlib.Path('tools/store.html')
s = p.read_text(encoding='utf-8')
a = s.find('<span class=' + q + 'footlinks' + q + '>')
b = s.find('</span>', a)
if a == -1 or b == -1:
    sys.exit('footer span missing')
chunk = s[a:b]
new = chunk
for name in ('SOURCES.md', 'GRAB-LIST.md', 'GITHUB-MINES.md'):
    new = new.replace(name + q, name + '?plain=1' + q)
if new == chunk:
    print('footer already plain')
else:
    s = s[:a] + new + s[b:]
    p.write_text(s, encoding='utf-8')
    print('footer updated')

line = ('Not sure which list you want? '
        '[Back to the store page](https://gbs-2805.github.io/asset-ghost/) and browse.')

for f in ('00_admin/SOURCES.md', '00_admin/GRAB-LIST.md', '00_admin/GITHUB-MINES.md'):
    doc = pathlib.Path(f)
    t = doc.read_text(encoding='utf-8')
    if line in t:
        print(f, 'already has it')
        continue
    i = t.find('> Appendix to the [' + 'store page]')
    if i == -1:
        sys.exit(f + ': appendix line missing')
    j = t.find('\n', i)
    if j == -1:
        sys.exit(f + ': line end missing')
    j += 1
    t = t[:j] + '\n' + line + '\n' + t[j:]
    doc.write_text(t, encoding='utf-8')
    print(f, 'updated')
