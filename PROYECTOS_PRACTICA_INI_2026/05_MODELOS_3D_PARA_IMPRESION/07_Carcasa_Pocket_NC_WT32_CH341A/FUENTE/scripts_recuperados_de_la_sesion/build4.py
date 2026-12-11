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
# ---------------- COVER ----------------
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover.stl'))
K=widen(K,101.5,DW)
XM=75+53+DW
Ka=K.transform([[-1,0,0,XM],[0,1,0,-75],[0,0,-1,45.75]])          # tapa montada (para verificar)
# ---------------- VERIFICACIÓN ----------------
pcb=box(X0,X0+PCBW,YF,YU,ZB,ZT); plug=box(cx-6.0,cx+6.0,YU-3.6,YU+15.8,ZT,ZP)
hdr=box(X0+1.8,X0+23.1,YF+0.5,YF+6.7,ZB-2.0,ZT+8.5)
jR=box(X0-1.45,X0+4.9,YU-7.6,YU+0.4,ZT,ZT+8.5)+box(X0+0.5,X0+4.0,YU-7.0,YU-0.8,ZB-2.0,ZB)
jL=box(X0+22.7,X0+24.5,YU-7.3,YU,ZB-2.0,ZT+8.5)
tabs=box(X0+7.0,X0+9.0,YU-3.9,YU-1.9,ZB-2.0,ZB)+box(X0+19.0,X0+21.0,YU-3.9,YU-1.9,ZB-2.0,ZB)+box(X0+9.4,X0+16.5,YU-5.5,YU-3.5,ZB-2.0,ZB)
xtal=box(X0+3.5,X0+6.5,YF+11.5,YF+18.0,ZB-2.0,ZT+4.0); chips=box(X0+3,X0+22,YF+8,YU-8,ZT,ZT+4)
ch=pcb+plug+hdr+jR+jL+tabs+xtal+chips
wt=box(5.3,30.7,3.6,61.0,4.1,5.7)+box(10.3,26.2,44,66,5.7,19.4)
print('CH341A vs caja/tapa:',round((ch^C).volume(),3),round((ch^Ka).volume(),3),' WT32 vs caja/tapa:',round((wt^C).volume(),3),round((wt^Ka).volume(),3),' caja vs tapa:',round((C^Ka).volume(),3),' CH vs WT:',round((ch^wt).volume(),3))
g=box(30,60,60.49,60.51,8.0,8.01)-C
print('hueco entre pines a y=60.5:',[ (round(min(p[0] for p in q),2),round(max(p[0] for p in q),2)) for q in g.slice(8.005).to_polygons()])
print('USB sobresale:',round(YU+15.8-63,2),'mm;  extremo PCB y=',round(YF,2))
# ---------------- UN SOLO STL (posición de impresión) ----------------
Kp=K.translate((-75+72,-75,-21.75))           # tapa al lado, plancha sobre la cama
A=C+Kp
print('final',A.status(),A.bounding_box(),'cuerpos:',len(A.decompose()))
stlio.save('D:/carcasa pocket NC/Carcasa Pocket NC WT32+CH341A.stl',stlio.from_manifold(A))
