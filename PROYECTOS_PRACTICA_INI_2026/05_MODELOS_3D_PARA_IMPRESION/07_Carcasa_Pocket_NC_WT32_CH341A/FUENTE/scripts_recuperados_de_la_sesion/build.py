import numpy as np, stlio, manifold3d as m3
M=m3.Manifold
def box(x0,x1,y0,y1,z0,z1):
    return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def widen(S, xc, dw):
    L=S.trim_by_plane((-1,0,0),-xc)
    R=S.trim_by_plane((1,0,0),xc).translate((dw,0,0))
    T=[[0,1,0,0],[0,0,1,0],[1,0,0,0]]
    cs=S.transform(T).slice(xc)
    slab=M.extrude(cs,dw+1.0).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]]).translate((xc-0.5,0,0))
    return L+slab+R
DW=9.0
# ---------- CASE ----------
C=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Case (1).stl'))
C=C-box(32.0,49.5,38.0,61.5,1.5,8.5)        # quitar bandeja/canal original
C=C+box(35.0,47.0,61.5,63.0,1.4,8.5)        # tapar ranura ovalada de pared trasera
C=widen(C,40.0,DW)
# CH341A: PCB 25.8 x 45.2, borde USB en y=61.0, PCB inferior z=4.1 (como WT32)
X0=33.5; PCBW=25.8; PCBL=45.2; YU=61.0; YF=YU-PCBL; ZB=4.1; ZT=ZB+1.6
cx=X0+13.4                                   # centro del USB-A
ZP=ZT+4.5                                    # techo del USB
IW=1.5+53+DW-3.0                             # cara interna pared derecha = 60.5
FIT=12.1; UP=12.5
C=C-box(cx-FIT/2,cx+FIT/2,60.9,63.5,ZT,10.0)                      # zona a presión
C=C-M.batch_hull([box(cx-FIT/2,cx+FIT/2,60.9,63.5,9.99,10.0),box(cx-UP/2,cx+UP/2,60.9,63.5,10.2,10.21)])
C=C-box(cx-UP/2,cx+UP/2,60.9,63.5,10.2,23.0)                      # ranura abierta arriba (lengüeta tapa)
C=C+box(X0+5.5,X0+22.0,60.0,61.6,1.4,ZB)                          # repisa bajo borde PCB (lado USB)
C=C+box(X0-0.8,X0+1.2,YF-1.8,52.5,1.4,ZB)                         # riel -x
C=C+box(X0+24.6,IW+0.1,YF-1.8,52.5,1.4,ZB)                        # riel +x
C=C+box(X0-0.8,IW+0.1,YF-1.8,YF-0.3,1.4,ZT+1.0)                   # tope trasero
C=C+box(X0-1.8,X0-0.4,YF-1.8,YF+6.2,1.4,ZT+1.0)                   # guía lateral -x
C=C+box(X0+PCBW+0.4,IW+0.1,YF-1.8,YF+6.2,1.4,ZT+1.0)              # guía lateral +x
print('case',C.status(),C.volume(),C.genus(),C.bounding_box())
stlio.save('D:/carcasa pocket NC/Case WT32+CH341A.stl',stlio.from_manifold(C))
# ---------- COVER ----------
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover.stl'))
K=widen(K,101.5,DW)
XM=75+53+DW   # x_cover = XM - x_case ; y_cover = y_case+75 ; z_cover = 45.75 - z_case
tw=12.1; zbot=ZP+0.1
K=K+box(XM-(cx+tw/2),XM-(cx-tw/2),59.0+75,62.95+75,23.0,45.75-zbot)
print('cover',K.status(),K.volume(),K.genus(),K.bounding_box())
stlio.save('D:/carcasa pocket NC/Top Cover WT32+CH341A.stl',stlio.from_manifold(K))
np.save('params.npy',np.array([X0,PCBW,PCBL,YU,ZB,cx,XM]))
