import yaml,sys,re
sys.stdout.reconfigure(encoding='utf-8')
f=sys.argv[1]; want=set(sys.argv[2].split(',')) if len(sys.argv)>2 and sys.argv[2] else None
props=set((sys.argv[3] if len(sys.argv)>3 else 'OnSelect,OnVisible,Items,OnSuccess,OnChange,DataSource,Visible,Default,DisplayMode').split(','))
lim=int(sys.argv[4]) if len(sys.argv)>4 else 1200
yaml.SafeLoader.add_constructor('tag:yaml.org,2002:value', lambda l,n: l.construct_scalar(n))
d=yaml.safe_load(open(f,encoding='utf-8'))
def walk(name,node,dep):
    if not isinstance(node,dict): return
    ctl=node.get('Control',''); p=node.get('Properties') or {}
    show = want is None or name in want
    if show:
        for k,v in p.items():
            if k in props:
                s=re.sub(r'\s+',' ',str(v))
                print(f"{'  '*dep}{name} [{ctl}] {k}: {s[:lim]}")
    for ch in node.get('Children') or []:
        for n,c in ch.items(): walk(n,c,dep+1)
for scr,node in (d.get('Screens') or {}).items():
    walk(scr,node,0)
