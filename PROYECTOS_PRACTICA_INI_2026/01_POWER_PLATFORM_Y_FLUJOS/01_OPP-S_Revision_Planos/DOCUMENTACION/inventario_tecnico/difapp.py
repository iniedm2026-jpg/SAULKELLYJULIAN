import yaml,sys,os,glob
def ctrls(src):
    out={}
    for f in glob.glob(os.path.join(src,'*.pa.yaml')):
        d=yaml.load(open(f,encoding='utf-8'),Loader=yaml.BaseLoader)
        if 'Screens' not in d: 
            if 'App' in d: out[('App','App')]=d['App'].get('Properties',{})
            continue
        for sn,sc in d['Screens'].items():
            out[(sn,sn)]=sc.get('Properties',{}) or {}
            def rec(nodos):
                for n in nodos or []:
                    for k,c in n.items():
                        out[(sn,k)]=c.get('Properties',{}) or {}
                        rec(c.get('Children'))
            rec(sc.get('Children'))
    return out
A=ctrls(sys.argv[1]); B=ctrls(sys.argv[2])
scr=set(s for s,_ in A)|set(s for s,_ in B)
for s in sorted(scr):
    a={k:v for k,v in A.items() if k[0]==s}; b={k:v for k,v in B.items() if k[0]==s}
    nuevos=sorted(k[1] for k in set(b)-set(a)); quit=sorted(k[1] for k in set(a)-set(b))
    camb=[]
    for k in set(a)&set(b):
        for p in set(a[k])|set(b[k]):
            if a[k].get(p)!=b[k].get(p): camb.append(f"{k[1]}.{p}")
    if nuevos or quit or camb:
        print(f"== {s}: +{len(nuevos)} -{len(quit)} ~{len(camb)}")
        if nuevos: print('  +', ', '.join(nuevos)[:1500])
        if quit: print('  -', ', '.join(quit)[:800])
        print('  ~', ', '.join(sorted(camb))[:1500])
