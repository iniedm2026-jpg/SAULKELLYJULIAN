# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import json, numpy as np
meta=json.load(open('clitest/split12_meta.json'))
pred={
 'S1_s0':[(-10,0),(10,0),(10,10)], 'S1_s1':[(10,0),(10,20),(0,10)], 'S1_s2':[(10,20),(-10,0),(0,0)],
 'S2_k0':[(0,0),(10,0),(0,10)],   'S2_k1':[(10,10),(10,20),(0,0)], 'S2_k2':[(0,10),(-10,0),(10,10)]}
def yint(tri,z):
    pts=[]
    for (y1,z1),(y2,z2) in zip(tri,tri[1:]+tri[:1]):
        if (z1-z)*(z2-z)<=0 and z1!=z2:
            t=(z-z1)/(z2-z1); pts.append(y1+t*(y2-y1))
        elif z1==z2==z: pts+= [y1,y2]
    return (min(pts),max(pts)) if pts else None
tool=0; layer=-1; zs=[]; x=y=0; feat=''
red={nm:{} for nm,_ in meta}
for line in open('clitest/out_split12/plate_1.gcode',errors='ignore'):
    if line.startswith('; CHANGE_LAYER'): layer+=1; continue
    if line.startswith('; Z_HEIGHT:'): zs.append(float(line[11:])); continue
    if line.startswith('; FEATURE:'): feat=line[10:].strip(); continue
    if line[0]=='T':
        t=line[1:].split()[0]
        if t.isdigit() and int(t)<255: tool=int(t)
        continue
    if line[:2] in ('G1','G0'):
        nx,ny,e=x,y,None
        for tk in line.split(';')[0].split()[1:]:
            try:
                if tk[0]=='X': nx=float(tk[1:])
                elif tk[0]=='Y': ny=float(tk[1:])
                elif tk[0]=='E': e=float(tk[1:])
            except ValueError: pass
        if e and e>0 and tool==1 and feat=='Outer wall':
            for nm,(tx,ty,tz) in meta:
                if abs(nx-(tx+10))<0.6 and abs(x-(tx+10))<0.6 and abs(ny-ty)<11:
                    red[nm].setdefault(layer,[]).extend([y-ty,ny-ty])
        x,y=nx,ny
for nm,_ in meta:
    errs=[];nl=0
    for L,ys in sorted(red[nm].items()):
        z=zs[L]-0.1; p=yint(pred[nm],z)
        lo,hi=min(ys),max(ys); nl+=1
        if p: errs.append(max(abs(lo-p[0]),abs(hi-p[1])))
    # layers where prediction has red (width>0.8) but observed none
    miss=sum(1 for L in range(len(zs)) if (lambda p:(p and p[1]-p[0]>0.8))(yint(pred[nm],zs[L]-0.1)) and L not in red[nm])
    print(nm,'capas con rojo',nl,'error max borde (mm) %.2f'%(max(errs) if errs else -1),'p50 %.2f'%(np.median(errs) if errs else -1),'capas previstas sin rojo',miss)

print('--- candidatos para divisiones de 1 lado ---')
V=[(-10,0),(10,0),(10,20)]
mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
for nm in ('S1_s0','S1_s1','S1_s2'):
    best=[]
    for e in range(3):          # arista dividida opuesta al vertice e: (V[e+1],V[e+2])
        a,b,c=V[e],V[(e+1)%3],V[(e+2)%3]; m=mid(b,c)
        for half,tri in (('con_'+str((e+1)%3),[a,b,m]),('con_'+str((e+2)%3),[a,m,c])):
            errs=[];miss=0
            for L in range(len(zs)):
                z=zs[L]-0.1; p=yint(tri,z); obs=red[nm].get(L)
                if p and p[1]-p[0]>0.8:
                    if obs: errs.append(max(abs(min(obs)-p[0]),abs(max(obs)-p[1])))
                    else: miss+=1
            extra=sum(1 for L in red[nm] if not (lambda p:(p and p[1]-p[0]>0.3))(yint(tri,zs[L]-0.1)))
            best.append((np.median(errs) if errs else 99, miss, extra, 'arista opuesta a v%d, mitad que contiene v%s'%(e,half[4:])))
    best.sort()
    print(nm, best[:2])
