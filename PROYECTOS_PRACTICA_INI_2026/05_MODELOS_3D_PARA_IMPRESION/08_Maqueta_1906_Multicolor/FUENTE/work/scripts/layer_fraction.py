# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Fraccion de longitud extruida por filamento en cada capa (G-code de validacion).
import sys, json, numpy as np
def run(path):
    tool=0; layer=-1; feat=''; x=y=0.0; L={}
    for line in open(path,errors='ignore'):
        c0=line[0]
        if c0==';':
            if line.startswith('; CHANGE_LAYER'): layer+=1
            elif line.startswith('; FEATURE:'): feat=line[10:].strip()
            continue
        if c0=='T':
            t=line[1:].split()[0] if len(line)>1 else ''
            if t.isdigit() and int(t)<255: tool=int(t)
            continue
        if c0=='G' and line[1] in '0123':
            nx,ny,e=x,y,None
            for tk in line.split(';')[0].split()[1:]:
                try:
                    if tk[0]=='X': nx=float(tk[1:])
                    elif tk[0]=='Y': ny=float(tk[1:])
                    elif tk[0]=='E': e=float(tk[1:])
                except ValueError: pass
            if e and e>0 and layer>=0 and feat not in ('Flush','Prime tower','Custom'):
                d=L.setdefault(layer,{}); d[tool]=d.get(tool,0)+np.hypot(nx-x,ny-y)
            x,y=nx,ny
    return L
if __name__=='__main__':
    L=run(sys.argv[1]); out={}
    for l in sorted(L):
        tot=sum(L[l].values()); out[l+1]={'F%d'%(t+1):round(v/tot,4) for t,v in L[l].items()}
    for l in list(out)[85:127]: print(l, out[l])
    if len(sys.argv)>2: json.dump(out,open(sys.argv[2],'w'))
