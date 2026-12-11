import json,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
defn=d.get('definition',d)
LIM=int(sys.argv[2]) if len(sys.argv)>2 else 400
def show(v,ind):
    s=json.dumps(v,ensure_ascii=False)
    if len(s)>LIM: s=s[:LIM]+'...'
    return s
def walk(acts,ind=0):
    for n,a in (acts or {}).items():
        print(' '*ind+f"- {n} [{a.get('type')}] runAfter={a.get('runAfter')}")
        if a.get('type') in ('If',):
            print(' '*ind+'  expr: '+show(a.get('expression'),ind))
        if a.get('type')=='Foreach':
            print(' '*ind+'  foreach: '+show(a.get('foreach'),ind))
        inp=a.get('inputs')
        if inp is not None and a.get('type') not in ('If','Foreach','Scope','Switch'):
            p=inp.get('parameters') if isinstance(inp,dict) else None
            if p:
                for k,v in p.items():
                    print(' '*ind+f'    {k} = '+show(v,ind))
            else:
                print(' '*ind+'    inputs = '+show(inp,ind))
        walk(a.get('actions'),ind+4)
        if a.get('else'):
            print(' '*ind+'  ELSE:')
            walk(a['else'].get('actions'),ind+4)
        for c,v in (a.get('cases') or {}).items():
            print(' '*ind+f'  CASE {c}: '+show(v.get('case'),ind))
            walk(v.get('actions'),ind+4)
        if a.get('default'):
            print(' '*ind+'  DEFAULT:')
            walk(a['default'].get('actions'),ind+4)
print('TRIGGERS:')
for n,t in defn['triggers'].items():
    print(n, show(t, 0))
print('ACTIONS:')
walk(defn['actions'])
