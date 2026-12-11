import yaml,sys,glob,os
SRC=r'D:\ClaudeTemp\OPPS-final\app_actual\20261201T160949Z\Src'
pant, ctrl, props = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
d=yaml.load(open(os.path.join(SRC,pant+'.pa.yaml'),encoding='utf-8'),Loader=yaml.BaseLoader)
def buscar(nodos):
    for n in nodos or []:
        for k,c in n.items():
            if k==ctrl: return c
            r=buscar(c.get('Children'))
            if r: return r
sc=d['Screens'][pant]
c = sc if ctrl==pant else buscar(sc.get('Children'))
for p in props:
    print(f'##### {ctrl}.{p}'); print((c.get('Properties') or {}).get(p))
