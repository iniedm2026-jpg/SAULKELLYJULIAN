import numpy as np, stlio, manifold3d as m3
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
PIN_Y0,PIN_Y1=59.6,61.0
YU=63.0+12.0-15.8          # borde PCB lado USB -> USB sobresale 12 mm
YF=YU-PCBL
cx=X0+13.4; IW=60.5; FIT=12.1
C=C-box(cx-6.3,cx+6.3,61.0,63.5,ZT,11.0)                          # ventana USB (base al nivel del RJ45)
for s in (-1,1):                                                  # 2 pines a presión desde la base
    xi=cx+s*FIT/2; xo=cx+s*(FIT/2+1.6); a,b=min(xi,xo),max(xi,xo)
    ia=a if s<0 else a+0.5; ib=b-0.5 if s<0 else b
    C=C+box(a,b,PIN_Y0+0.5,PIN_Y1,1.4,ZP)
    C=C+M.batch_hull([box(ia,ib,PIN_Y0,PIN_Y0+0.01,1.4,ZP),box(a,b,PIN_Y0+0.5,PIN_Y0+0.51,1.4,ZP)])
C=C+box(X0-0.8,IW+0.1,YF-1.5,YF-0.3,1.4,ZT+1.0)                   # tope SOLO al final de la placa
C=C+box(X0-0.8,X0+1.2,YF-1.5,YU-8.5,1.4,ZB)                       # riel -x
C=C+box(X0+24.6,IW+0.1,YF-1.5,YU-8.5,1.4,ZB)                      # riel +x
# ---------------- MÁS ALTO: +8 mm (cables Dupont sobre los headers) ----------------
DH=8.0; ZC=15.0
L=C.trim_by_plane((0,0,-1),-ZC); U=C.trim_by_plane((0,0,1),ZC).translate((0,0,DH))
slab=M.extrude(C.slice(ZC),DH+1.0).translate((0,0,ZC-0.5))
C=L+slab+U
C=C+box(9.5,27.0,61.5,63.0,19.8,19.8+DH)        # ventana RJ45 vuelve a 5.7-19.8
# ---------------- WT32: 2 pines a presión en los costados del RJ45 ----------------
JX=18.25; JG=15.9                                  # centro ventana RJ45 / separación (RJ45 16.0)
for s in (-1,1):
    xi=JX+s*JG/2; xo=JX+s*(JG/2+1.6); a,b=min(xi,xo),max(xi,xo)
    ia=a if s<0 else a+0.5; ib=b-0.5 if s<0 else b
    C=C+box(a,b,PIN_Y0+0.5,PIN_Y1,1.4,13.0)
    C=C+M.batch_hull([box(ia,ib,PIN_Y0,PIN_Y0+0.01,1.4,13.0),box(a,b,PIN_Y0+0.5,PIN_Y0+0.51,1.4,13.0)])
# ---------------- VERIFICACIÓN ----------------
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover.stl')); K=widen(K,101.5,DW)
XM=75+53+DW; Ka=K.transform([[-1,0,0,XM],[0,1,0,-75],[0,0,-1,45.75+DH]])
pcb=box(X0,X0+PCBW,YF,YU,ZB,ZT); plug=box(cx-6.0,cx+6.0,YU-3.6,YU+15.8,ZT,ZP)
hdr=box(X0+1.8,X0+23.1,YF+0.5,YF+6.7,ZB-2.0,ZT+8.5)
dup=box(X0+1.8,X0+23.1,YF+0.5,YF+6.7,ZT+2.5,ZT+2.5+14.0+5.0)     # Dupont hembra + curva del cable
jR=box(X0-1.45,X0+4.9,YU-7.6,YU+0.4,ZT,ZT+8.5); jL=box(X0+22.7,X0+24.5,YU-7.3,YU,ZB-2.0,ZT+8.5)
ch=pcb+plug+hdr+jR+jL
wt=box(5.5,30.5,3.7,58.9,4.1,5.7)+box(JX-7.95,JX+7.95,41.0,63.5,5.7,19.1)
for n,A in [('CH341A',ch),('Dupont CH341A',dup),('WT32',wt)]:
    print(n,'vs caja',round((A^C).volume(),3),' vs tapa',round((A^Ka).volume(),3))
print('caja vs tapa',round((C^Ka).volume(),3))
g=box(0,62,60.49,60.51,9.0,9.01)-C
print('huecos entre pines a y=60.5, z=9:',sorted([(round(min(p[0] for p in q),2),round(max(p[0] for p in q),2)) for q in g.slice(9.005).to_polygons()]))
g=box(5,35,62.19,62.21,0,35)-C
print('ventana RJ45 z:',[round(v,2) for v in (g.bounding_box()[2],g.bounding_box()[5])] )
print('caja',C.status(),C.genus(),C.bounding_box())
stlio.save('D:/carcasa pocket NC/Caja Pocket NC WT32+CH341A.stl',stlio.from_manifold(C))
