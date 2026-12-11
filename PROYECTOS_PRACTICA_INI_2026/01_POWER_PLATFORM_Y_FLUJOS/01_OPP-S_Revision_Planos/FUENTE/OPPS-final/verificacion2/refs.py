import json,sys,re
d=json.load(open(sys.argv[1],encoding='utf-8'))
acts={}
def walk(a, parent=None):
    for n,x in (a or {}).items():
        acts[n]=x
        walk(x.get('actions'), n)
        if x.get('else'): walk(x['else'].get('actions'), n)
        for c,v in (x.get('cases') or {}).items(): walk(v.get('actions'), n)
        if x.get('default'): walk(x['default'].get('actions'), n)
walk(d['definition']['actions'])
s=json.dumps(d['definition'],ensure_ascii=False)
refs=set(re.findall(r"(?:outputs|body|actions|items|result)\('([^']+)'\)", s))
missing=[r for r in refs if r not in acts]
print('acciones:', len(acts)); print('referencias:', sorted(refs)); print('FALTAN:', missing)
for n,x in acts.items():
    for dep in (x.get('runAfter') or {}):
        if dep not in acts: print('runAfter roto', n, dep)
