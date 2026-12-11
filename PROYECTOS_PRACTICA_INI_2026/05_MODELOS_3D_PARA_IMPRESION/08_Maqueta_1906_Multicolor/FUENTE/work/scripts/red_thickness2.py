# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Espesor vertical del rojo laminado por columna fina (0.25 mm), descontando el desnivel propio de la celda por pendiente.
import sys, json, numpy as np
sys.path.insert(0,'scripts')
from red_thickness import columns
from build_piece import load_piece, best_rotation, placement
g, name = sys.argv[1], sys.argv[2]
cell=0.25
cnt=columns(g,1,cell=cell)
V,F=load_piece(name); m,th,w,h=best_rotation(V); M=placement(V,th); Mi=np.linalg.inv(M)
d=np.load('an/heightmap_0.5.npz'); Z=d['z']; Z=np.where(np.isinf(Z),np.nan,Z)
gy,gx=np.gradient(np.nan_to_num(Z,nan=-24.39),0.5); S=np.hypot(gx,gy)
iy,ix=np.where(cnt.any(2))
X=(ix+0.5)*cell; Y=(iy+0.5)*cell
q=(Mi@np.c_[X,Y,np.zeros(len(X)),np.ones(len(X))].T).T
r=np.clip(np.rint(q[:,1]/0.5-0.5).astype(int),0,Z.shape[0]-1); c=np.clip(np.rint((q[:,0]+312.5)/0.5-0.5).astype(int),0,Z.shape[1]-1)
sl=S[r,c]
raw=[];corr=[]
for k,(a,b) in enumerate(zip(iy,ix)):
    ls=np.where(cnt[a,b])[0]
    best=run=1
    for u,v in zip(ls[:-1],ls[1:]):
        run=run+1 if v==u+1 else 1; best=max(best,run)
    t=best*0.2; raw.append(t); corr.append(max(0.2,t-sl[k]*(cell+0.42)))   # 0.42 = ancho de extrusion
raw=np.array(raw); corr=np.array(corr)
for nm,a in (('bruto',raw),('corregido por pendiente',corr)):
    print(nm,'celdas',len(a),'p50 %.2f p90 %.2f p99 %.2f p99.9 %.2f max %.2f'%tuple(np.percentile(a,[50,90,99,99.9]).tolist()+[a.max()]),' >1.0mm: %d (%.2f%%)'%((a>1.0001).sum(),100*(a>1.0001).mean()))
json.dump(dict(raw=np.percentile(raw,[50,90,99,99.9,100]).tolist(),corr=np.percentile(corr,[50,90,99,99.9,100]).tolist(),
               n=int(len(raw)),over_raw=int((raw>1.0001).sum()),over_corr=int((corr>1.0001).sum())),open(g+'.redthick.json','w'))
