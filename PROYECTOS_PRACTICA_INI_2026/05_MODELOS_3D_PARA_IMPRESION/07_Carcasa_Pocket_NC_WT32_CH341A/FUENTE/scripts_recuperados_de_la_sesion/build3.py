import numpy as np, stlio, manifold3d as m3
M=m3.Manifold
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def widen(S, xc, dw):
    L=S.trim_by_plane((-1,0,0),-xc); R=S.trim_by_plane((1,0,0),xc).translate((dw,0,0))
    cs=S.transform([[0,1,0,0],[0,0,1,0],[1,0,0,0]]).slice(xc)
    slab=M.extrude(cs,dw+1.0).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]]).translate((xc-0.5,0,0))
    return L+slab+R
def prism_yz(pts,x0,x1):
    cs=m3.CrossSection([pts])
    return M.extrude(cs,x1-x0).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]]).translate((x0,0,0))
DW=9.0
# ---------------- CASE ----------------
C=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Case (1).stl'))
C=C-box(32.0,49.5,38.0,61.5,1.5,8.5)          # quitar bandeja/canal original
C=C+box(35.0,47.0,61.5,63.0,1.4,8.5)          # tapar ranura ovalada
C=widen(C,40.0,DW)
X0=33.5; PCBW=25.8; PCBL=45.2; ZB=4.1; ZT=ZB+1.6; ZP=ZT+4.5
YF=2.7                      # extremo de la PCB contra el tope delantero (igual que el WT32)
YU=YF+PCBL                  # borde PCB lado USB -> punta USB en YU+15.8
cx=X0+13.4; IW=60.5
FIT=12.1
# Ventana USB cerrada, base al nivel de la del RJ45 (z=5.7)
C=C-box(cx-6.3,cx+6.3,61.0,63.5,ZT,11.0)
# 2 pines desde la base que aprietan los costados del USB (chaflán de entrada)
PIN_Y0,PIN_Y1=59.6,61.0
for s in (-1,1):
    xi=cx+s*FIT/2; xo=cx+s*(FIT/2+1.6); a,b=min(xi,xo),max(xi,xo)
    ia=a if s<0 else a+0.5; ib=b-0.5 if s<0 else b
    C=C+box(a,b,PIN_Y0+0.5,PIN_Y1,1.4,ZP)
    C=C+M.batch_hull([box(ia,ib,PIN_Y0,PIN_Y0+0.01,1.4,ZP),box(a,b,PIN_Y0+0.5,PIN_Y0+0.51,1.4,ZP)])
# Tope SOLO al final (mismo perfil que el del WT32): escalón y=1.5..2.7 hasta z=8.1
C=C+box(X0-0.8,IW+0.1,1.4,YF,1.4,8.1)
lip=[(1.4,ZT+0.4),(YF,ZT+0.4),(YF+2.0,8.1),(1.4,8.1)]               # pestaña 45° (como WT32)
C=C+prism_yz(lip,X0-0.8,X0+1.4)                                       # solo en esquinas (libre del header 2x8)
C=C+prism_yz(lip,X0+23.5,IW+0.1)
# Rieles de apoyo bajo los bordes largos (desde el tope hasta antes de los jumpers)
C=C+box(X0-0.8,X0+1.2,1.4,YU-8.5,1.4,ZB)
C=C+box(X0+24.6,IW+0.1,1.4,YU-8.5,1.4,ZB)
print('case',C.status(),round(C.volume(),1),C.genus(),C.bounding_box())
stlio.save('D:/carcasa pocket NC/Case WT32+CH341A.stl',stlio.from_manifold(C))
# ---------------- COVER (sin texto) ----------------
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover.stl'))
K=widen(K,101.5,DW)
XM=75+53+DW
print('cover',K.status(),round(K.volume(),1),K.genus(),K.bounding_box())
stlio.save('D:/carcasa pocket NC/Top Cover WT32+CH341A.stl',stlio.from_manifold(K))
np.save('params.npy',np.array([X0,PCBW,PCBL,YU,ZB,cx,XM]))
print('punta USB y=',round(YU+15.8,2),' (pared exterior y=63)')
