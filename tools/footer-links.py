import pathlib, sys

p = pathlib.Path('tools/store.html')
s = p.read_text(encoding='utf-8')

start = s.find('  footer{padding:8px 18px')
end = s.find('  #shelfbtn{')

if start == -1 or end == -1 or end < start:
    sys.exit('anchors missing')

block = '\n'.join([
    '  footer{padding:8px 18px;border-top:1px solid var(--line);color:var(--dim);font-size:11px}',
    '  footer .footlinks{display:block;margin-top:5px}',
    '  footer a{color:inherit;text-decoration:none;border-bottom:1px dotted currentColor}',
    '  footer a:hover{color:var(--text)}',
    '  footer .footlinks a{display:inline-block;margin-right:1em}',
    '  @media (max-width:560px){',
    '    footer{padding-right:74px}',
    '    footer .footlinks a{display:block;margin:4px 0 0}',
    '  }',
]) + '\n'

new = s[:start] + block + s[end:]

if new == s:
    print('nothing to do')
    sys.exit(0)

p.write_text(new, encoding='utf-8')
print('rewritten')
