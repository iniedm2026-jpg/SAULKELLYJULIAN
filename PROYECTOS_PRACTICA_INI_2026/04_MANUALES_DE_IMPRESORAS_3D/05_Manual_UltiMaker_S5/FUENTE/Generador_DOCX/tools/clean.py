import sys,re
sys.stdout.reconfigure(encoding="utf-8")
for p in sys.argv[1:]:
    t=open(p,encoding='utf-8').read()
    title=re.search(r'TITLE: (.*)',t).group(1)
    i=t.find('Answer'); body=t[i+6:] if i>=0 else t
    body=body.replace('Powered by','')
    lines=[l.strip(' |').strip() for l in body.splitlines()]
    out=[]
    for l in lines:
        if not l: continue
        out.append(l)
    print('=== '+title+' ('+p.split('/')[-2]+')')
    print('\n'.join(out))
