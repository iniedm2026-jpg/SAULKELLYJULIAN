# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Compara la vista laminada (G-code de validacion) con el color previsto sobre la superficie superior de la malla.
import sys, json, numpy as np, cv2
sys.path.insert(0,'scripts')
from colormodel import color
from build_piece import load_piece,best_rotation,placement
g,name=sys.argv[1],sys.argv[2]
d=np.load(g+'.top.npz'); tl=d['layer']; tt=d['tool']
cell=0.25
V,F=load_piece(name); m,th,w,h=best_rotation(V); M=placement(V,th); Mi=np.linalg.inv(M)
iy,ix=np.where(tl>=0)
X=(ix+0.5)*cell; Y=(iy+0.5)*cell
q=(Mi@np.c_[X,Y,np.zeros(len(X)),np.ones(len(X))].T).T
hm=np.load('an/heightmap_0.5.npz'); Z=hm['z']
r=np.clip(np.rint(q[:,1]/0.5-0.5).astype(int),0,Z.shape[0]-1); c=np.clip(np.rint((q[:,0]+312.5)/0.5-0.5).astype(int),0,Z.shape[1]-1)
zt=Z[r,c]
ok=np.isfinite(zt)
exp=np.ones(len(X),np.uint8); exp[ok]=color(q[ok,0],q[ok,1],zt[ok])
from colormodel import RED_BANDS, Z0
hz=zt-Z0; inb=np.zeros(len(X),bool)
for a_,b_ in RED_BANDS: inb|=(hz>=a_)&(hz<b_)
exp[inb&ok]=2   # v3: rojo de capa completa con prioridad sobre las zonas locales
got=tt[iy,ix]+1
# interior only (lejos del borde de la pieza 1.5 mm) para evitar efectos de contorno
inside=cv2.erode((tl>=0).astype(np.uint8),np.ones((13,13),np.uint8))[iy,ix]>0
sel=inside&ok
conf=np.zeros((4,4),int)
for a in range(1,5):
    for b in range(1,5): conf[a-1,b-1]=int(((exp[sel]==a)&(got[sel]==b)).sum())
agree=np.trace(conf)/conf.sum()
print('celdas comparadas',int(sel.sum()),'coincidencia %.4f'%agree)
print('matriz [previsto filas F1..F4 x laminado columnas F1..F4]:'); print(conf)
for a in range(4):
    if conf[a].sum(): print('F%d previsto: recuperado %.3f'%(a+1,conf[a,a]/conf[a].sum()))
json.dump(dict(n=int(sel.sum()),agree=float(agree),conf=conf.tolist()),open(g+'.cmp.json','w'))
