import numpy as np, stlio, manifold3d as m3
from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
M=m3.Manifold
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def widen(S, xc, dw):
    L=S.trim_by_plane((-1,0,0),-xc); R=S.trim_by_plane((1,0,0),xc).translate((dw,0,0))
    cs=S.transform([[0,1,0,0],[0,0,1,0],[1,0,0,0]]).slice(xc)
    slab=M.extrude(cs,dw+1.0).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]]).translate((xc-0.5,0,0))
    return L+slab+R
DW=9.0
# ---------------- CASE ----------------
C=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Case (1).stl'))
C=C-box(32.0,49.5,38.0,61.5,1.5,8.5)          # quitar bandeja/canal original
C=C+box(35.0,47.0,61.5,63.0,1.4,8.5)          # tapar ranura ovalada
C=widen(C,40.0,DW)
X0=33.5; PCBW=25.8; PCBL=45.2; ZB=4.1; ZT=ZB+1.6; ZP=ZT+4.5
PIN_Y0,PIN_Y1=59.6,61.0                        # pines del USB (entre borde PCB y pared)
YU=PIN_Y0-0.4; YF=YU-PCBL                      # borde PCB lado USB / extremo opuesto
cx=X0+13.4; IW=60.5
FIT=12.1                                       # separación entre pines = ajuste a presión del USB (12.0)
# Ventana USB cerrada, base al mismo nivel que la del RJ45 (z=5.7)
C=C-box(cx-6.3,cx+6.3,61.0,63.5,ZT,11.0)
# 2 pines desde la base que aprietan los costados del USB (con chaflán de entrada)
for s in (-1,1):
    xi=cx+s*FIT/2; xo=cx+s*(FIT/2+1.6)
    a,b=min(xi,xo),max(xi,xo)
    p=box(a,b,PIN_Y0+0.5,PIN_Y1,1.4,ZP)
    # chaflán 0.5 en la arista interior del lado de la PCB
    ia=a if s<0 else a+0.5; ib=b-0.5 if s<0 else b
    p=p+box(ia,ib,PIN_Y0,PIN_Y0+0.6,1.4,ZP)
    p=M.batch_hull([p]) if False else p
    p=p+M.batch_hull([box(ia,ib,PIN_Y0,PIN_Y0+0.01,1.4,ZP),box(a,b,PIN_Y0+0.5,PIN_Y0+0.51,1.4,ZP)])
    C=C+p
C=C+box(X0+5.5,X0+22.0,YU-1.3,YU+0.2,1.4,ZB)                      # repisa bajo borde PCB
C=C+box(X0-0.8,X0+1.2,YF-1.8,YU-8.5,1.4,ZB)                       # riel -x
C=C+box(X0+24.6,IW+0.1,YF-1.8,YU-8.5,1.4,ZB)                      # riel +x
C=C+box(X0-0.8,IW+0.1,YF-1.8,YF-0.3,1.4,ZT+1.0)                   # tope extremo
C=C+box(X0-1.8,X0-0.4,YF-1.8,YF+6.2,1.4,ZT+1.0)                   # guía -x
C=C+box(X0+PCBW+0.4,IW+0.1,YF-1.8,YF+6.2,1.4,ZT+1.0)              # guía +x
print('case',C.status(),round(C.volume(),1),C.genus(),C.bounding_box())
stlio.save('D:/carcasa pocket NC/Case WT32+CH341A.stl',stlio.from_manifold(C))
# ---------------- COVER ----------------
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover.stl'))
K=widen(K,101.5,DW)
XM=75+53+DW            # x_cover = XM - x_case  (tapa se voltea sobre el eje Y)
tp=TextPath((0,0),'POCKET NC',size=10,prop=FontProperties(family='DejaVu Sans',weight='bold'))
polys=[np.asarray(p) for p in tp.to_polygons() if len(p)>2]
e=tp.get_extents(); W=48.0; sc=W/(e.x1-e.x0)
cxw=(53+DW)/2; cyw=31.5
P=[]
for p in polys:
    q=(p-[(e.x0+e.x1)/2,(e.y0+e.y1)/2])*sc+[cxw,cyw]   # coords de la carcasa (vista desde arriba)
    q[:,0]=XM-q[:,0]; q[:,1]+=75                        # espejo -> coords de impresión de la tapa
    P.append(q[::-1].tolist())
cs=m3.CrossSection(P,m3.FillRule.EvenOdd)
DEPTH=0.6
txt=M.extrude(cs,DEPTH+0.5).translate((0,0,21.75-0.5))
K=K-txt
print('cover',K.status(),round(K.volume(),1),K.genus(),K.bounding_box(),'text h',round((e.y1-e.y0)*sc,2))
stlio.save('D:/carcasa pocket NC/Top Cover WT32+CH341A.stl',stlio.from_manifold(K))
np.save('params.npy',np.array([X0,PCBW,PCBL,YU,ZB,cx,XM]))
