import re,sys
o=open(sys.argv[1],encoding='utf-8',newline='').read().split('\r\n'); n=open(sys.argv[2],encoding='utf-8',newline='').read().split('\r\n')
dx,dy,dz=float(sys.argv[3]),float(sys.argv[4]),63.0
oi=o.index(';LAYER:420'); ni=n.index(';LAYER:0')
mo=[l for l in o[oi:] if re.match(r'^G[01] ',l)]; mn=[l for l in n[ni:] if re.match(r'^G[01] ',l)]
pass
assert len(mo)==len(mn),(len(mo),len(mn))
def P(l): return dict((t[0],float(t[1:])) for t in l.split(';')[0].split()[1:])
bad=0; layer=-1; li=0
lay_o=[]
for a,b in zip(mo,mn):
    pa,pb=P(a),P(b)
    for k in 'XYZ':
        if (k in pa)!=(k in pb): bad+=1; continue
    if 'X' in pa and abs(pa['X']+dx-pb['X'])>1e-6: bad+=1
    if 'Y' in pa and abs(pa['Y']+dy-pb['Y'])>1e-6: bad+=1
    if 'Z' in pa and abs(pa['Z']-dz-pb['Z'])>1e-6: bad+=1
print('lineas de movimiento comparadas:',len(mo),' errores de coordenadas:',bad)
# E por capa: capa 0 debe ser x1.333 (extrusiones), resto igual
def esum(lines,a,b):
    s=0;L=None
    for l in lines:
        pass
eo=en=0;
cnt=0
for a,b in zip(mo,mn):
    pa,pb=P(a),P(b)
    if 'E' in pa: eo+=pa['E']; en+=pb['E']
print('E total original %.3f  nuevo %.3f (diferencia = 1a capa mas gruesa)'%(eo,en))
