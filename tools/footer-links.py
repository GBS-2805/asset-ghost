import pathlib, sys

p = pathlib.Path('tools/store.html')
s = p.read_text(encoding='utf-8')
a = s.find('<span class=' + chr(34) + 'footlinks' + chr(34) + '>')
b = s.find('</span>', a)
if a == -1 or b == -1:
    sys.exit('footer span missing')
chunk = s[a:b]
new = chunk.replace('?plain=1', '')
if new == chunk:
    print('already on the rendered view')
else:
    p.write_text(s[:a] + new + s[b:], encoding='utf-8')
    print('footer reverted to rendered links')
