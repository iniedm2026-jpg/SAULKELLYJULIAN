# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np, sys
sys.path.insert(0,'scripts')
from colormodel import color, RED_BANDS, Z0
from paint_codec import encode
from colormodel import RED_INSET
BOUNDS=np.array([])   # v2: el rojo ya no se pinta (va por rango de altura); la pintura solo lleva zonas locales azul/verde
MAXDEPTH=6
def paint_faces(V,F):
    """V float64 (n,3) original coords, F (m,3). returns list of paint strings ('' = default filament 1)"""
    tri=V[F]
    nrm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    nn=np.linalg.norm(nrm,axis=1)+1e-30
    down=nrm[:,2]<-1e-9*nn          # caras de la base: sin pintura
    wall=np.abs(nrm[:,2])/nn<0.05   # paredes verticales de contorno/encajes: sin pintura local (quedan ocultas o en el borde)
    down|=wall
    # fast path: sample vertices+centroid+mids for every face
    def samples(t):
        m01=(t[:,0]+t[:,1])/2; m12=(t[:,1]+t[:,2])/2; m20=(t[:,2]+t[:,0])/2; c=t.mean(1)
        return np.stack([t[:,0],t[:,1],t[:,2],m01,m12,m20,c],1)
    S=samples(tri); st=color(S[...,0],S[...,1],S[...,2])
    zmin=tri[:,:,2].min(1); zmax=tri[:,:,2].max(1)
    cross=np.zeros(len(F),bool)
    for b in BOUNDS: cross|=(zmin<b)&(zmax>b)
    uniform=(st==st[:,:1]).all(1)
    # a face crossing a band boundary needs refinement only if a red zone touches it
    from colormodel import REDEV, mask_idx
    i,j=mask_idx(S[...,0],S[...,1]); redzone=REDEV[i,j].any(1)
    need=(~uniform)|(cross&redzone)
    need&=~down
    out=['']*len(F)
    for k in np.where(~need&~down)[0]:
        s=int(st[k,6]); out[k]='' if s==1 else encode(('leaf',s))
    for k in np.where(need)[0]:
        t_=refine(tri[k],0)
        out[k]='' if t_==('leaf',0) else encode(t_)
    return out,int(need.sum())
def refine(t,depth):
    v0,v1,v2=t
    m01,m12,m20=(v0+v1)/2,(v1+v2)/2,(v2+v0)/2
    c=(v0+v1+v2)/3
    P=np.array([v0,v1,v2,m01,m12,m20,c])
    s=color(P[:,0],P[:,1],P[:,2])
    zmin,zmax=t[:,2].min(),t[:,2].max()
    crosses=((BOUNDS>zmin)&(BOUNDS<zmax)).any()
    edge=max(np.linalg.norm(v0-v1),np.linalg.norm(v1-v2),np.linalg.norm(v2-v0))
    if depth>=MAXDEPTH or edge<0.15 or ((s==s[0]).all() and not (crosses and (s!=1).any() or crosses and _redzone(P))):
        st=int(s[6])
        if st==2 and crosses:      # criterio conservador: una hoja que cruza un limite de franja nunca es roja
            st=1
        if st==1: st=0             # v2: crema = sin pintar (hereda el filamento del objeto o del rango de altura)
        return ('leaf',st)
    kids=[(v0,m01,m20),(m01,v1,m12),(m12,v2,m20),(m01,m12,m20)]
    ch=[refine(np.array(k),depth+1) for k in kids]
    if all(c_[0]=='leaf' and c_[1]==ch[0][1] for c_ in ch): return ch[0]
    return ('split',3,0,ch)
def _redzone(P):
    from colormodel import REDEV, mask_idx
    i,j=mask_idx(P[:,0],P[:,1]); return REDEV[i,j].any()
