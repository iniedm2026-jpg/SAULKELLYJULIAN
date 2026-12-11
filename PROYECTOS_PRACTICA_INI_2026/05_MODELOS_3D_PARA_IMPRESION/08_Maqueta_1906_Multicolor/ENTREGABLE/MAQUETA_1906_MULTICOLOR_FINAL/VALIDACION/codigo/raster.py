# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np
def rasterize_top(tri, x0, y0, res, W, H, zbuf=None, idbuf=None, pid=0):
    """Z-buffer rasterize triangles (max Z) into grid. pixel (i,j) center at x0+(j+0.5)*res, y0+(i+0.5)*res"""
    if zbuf is None: zbuf=np.full((H,W),-np.inf)
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    tri=tri[n[:,2]>1e-9]
    P=(tri[:,:,:2]-[x0,y0])/res-0.5  # pixel coords (col,row) float
    Z=tri[:,:,2]
    jmin=np.ceil(P[:,:,0].min(1)).astype(int); jmax=np.floor(P[:,:,0].max(1)).astype(int)
    imin=np.ceil(P[:,:,1].min(1)).astype(int); imax=np.floor(P[:,:,1].max(1)).astype(int)
    jmin=np.clip(jmin,0,W-1); imin=np.clip(imin,0,H-1); jmax=np.clip(jmax,-1,W-1); imax=np.clip(imax,-1,H-1)
    w=jmax-jmin+1; h=imax-imin+1
    ok=(w>0)&(h>0)
    a=P[:,0];b=P[:,1];c=P[:,2]
    den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    ok&=np.abs(den)>1e-12
    for (ww,hh) in set(zip(w[ok],h[ok])):
        sel=np.where(ok&(w==ww)&(h==hh))[0]
        dj,di=np.meshgrid(np.arange(ww),np.arange(hh)); dj=dj.ravel(); di=di.ravel()
        J=jmin[sel][:,None]+dj[None]; I=imin[sel][:,None]+di[None]
        px=J.astype(float); py=I.astype(float)
        A=a[sel];B=b[sel];C=c[sel];D=den[sel][:,None]
        l1=((B[:,1]-C[:,1])[:,None]*(px-C[:,0][:,None])+(C[:,0]-B[:,0])[:,None]*(py-C[:,1][:,None]))/D
        l2=((C[:,1]-A[:,1])[:,None]*(px-C[:,0][:,None])+(A[:,0]-C[:,0])[:,None]*(py-C[:,1][:,None]))/D
        l3=1-l1-l2
        e=-1e-7
        inside=(l1>=e)&(l2>=e)&(l3>=e)
        zz=l1*Z[sel,0][:,None]+l2*Z[sel,1][:,None]+l3*Z[sel,2][:,None]
        I=I[inside];J=J[inside];zz=zz[inside]
        if len(zz)==0: continue
        # max reduce
        flat=I*W+J
        order=np.lexsort((zz,flat))
        flat=flat[order]; zz=zz[order]
        last=np.r_[flat[1:]!=flat[:-1],True]
        flat=flat[last]; zz=zz[last]
        zb=zbuf.ravel()
        upd=zz>zb[flat]
        zb[flat[upd]]=zz[upd]
        if idbuf is not None:
            idbuf.ravel()[flat[upd]]=pid
    return zbuf
