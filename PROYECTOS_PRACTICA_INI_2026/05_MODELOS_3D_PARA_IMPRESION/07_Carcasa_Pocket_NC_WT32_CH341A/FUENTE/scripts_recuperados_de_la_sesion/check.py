import numpy as np, stlio, manifold3d as m3
M=m3.Manifold
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
X0,PCBW,PCBL,YU,ZB,cx,XM=np.load('params.npy'); ZT=ZB+1.6; YF=YU-PCBL
C=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Case WT32+CH341A.stl'))
K=stlio.to_manifold(stlio.load('D:/carcasa pocket NC/Top Cover WT32+CH341A.stl'))
# cover to assembled position: x=XM-xc, y=yc-75, z=45.75-zc  (rotation 180 about y)
Ka=K.transform([[-1,0,0,XM],[0,1,0,-75],[0,0,-1,45.75]])
# CH341A model (case coords)
pcb=box(X0,X0+PCBW,YF,YU,ZB,ZT)
plug=box(cx-6.0,cx+6.0,YU-3.6,YU+15.8,ZT,ZT+4.5)
hdr=box(X0+1.8,X0+23.1,YF+0.5,YF+6.7,ZT,ZT+8.5)                 # 2x8 header + pines
hdr_tails=box(X0+1.8,X0+23.1,YF+0.5,YF+6.7,ZB-2.0,ZB)
jR=box(X0-1.45,X0+4.9,YU-7.6,YU+0.4,ZT,ZT+8.5); jRt=box(X0+0.5,X0+4.0,YU-7.0,YU-0.8,ZB-2.0,ZB)
jL=box(X0+22.7,X0+24.5,YU-7.3,YU,ZT,ZT+8.5); jLt=jL.translate((0,0,-(ZT+8.5-ZB)-0.0)).trim_by_plane((0,0,-1),-ZB)
tabs=box(X0+7.0,X0+9.0,YU-3.9,YU-1.9,ZB-2.0,ZB)+box(X0+19.0,X0+21.0,YU-3.9,YU-1.9,ZB-2.0,ZB)+box(X0+9.4,X0+16.5,YU-5.5,YU-3.5,ZB-2.0,ZB)
xtal=box(X0+3.5,X0+6.5,YF+11.5,YF+18.0,ZB-2.0,ZT+4.0)
chips=box(X0+3,X0+22,YF+8,YU-8,ZT,ZT+4)
ch=pcb+plug+hdr+hdr_tails+jR+jRt+jL+tabs+xtal+chips
# WT32 approx: PCB x5.3-30.7, y3.6-61.0, z4.1-5.7 ; RJ45 x10.3-26.2 y44-66 z5.7-19.4
wt=box(5.3,30.7,3.6,61.0,4.1,5.7)+box(10.3,26.2,44,66,5.7,19.4)
for name,A in [('CH341A',ch),('WT32',wt)]:
    print(name,'vs case',round((A^C).volume(),3),' vs cover',round((A^Ka).volume(),3))
print('CH341A vs WT32',round((ch^wt).volume(),3))
print('case vs cover',round((C^Ka).volume(),3))
# fit checks: slot width at plug height, clearance plug top vs tongue
cs=C.transform([[1,0,0,0],[0,0,1,0],[0,1,0,0]]).slice(62.2)  # y=62.2 -> (x,z)
for z in [6.0,8.0,9.9,10.5,15]:
    seg=C.slice(z)
    # sample along x at y=62.2
    xs=np.arange(35,60,0.01); 
    # use ray: intersect thin box line
    line=box(35,60,62.19,62.21,z-0.005,z+0.005)
    I=(C^line).bounding_box()
    gap=(line-C)
    print('z',z,'hueco x en pared trasera:',[round(v,2) for v in gap.bounding_box()[0:1]+gap.bounding_box()[3:4]])
pl=box(cx-6,cx+6,61.5,63,ZT,ZT+4.5)
print('USB plug vs case (interferencia a presion) vol:',round((pl^C).volume(),4))
print('Tongue bottom z:', Ka.trim_by_plane((0,1,0),61.6).bounding_box()[2] if True else 0)
for n,A in [('pcb',pcb),('plug',plug),('hdr',hdr),('tails',hdr_tails),('jR',jR),('jRt',jRt),('jL',jL),('tabs',tabs),('xtal',xtal),('chips',chips)]:
    v=(A^C).volume()
    if v>1e-6: print(n,round(v,3),[round(t,2) for t in (A^C).bounding_box()])
