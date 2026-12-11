# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
g0=cv2.cvtColor(cv2.imread('an/pano_w0.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32)
bad=np.load('an/badcols.npy')[::2][:2861]
R1=np.load('an/R1.npy'); Hh,Ww=R1.shape
def wmedfield(pts,vals,wts,radius,step=25):
    gi=np.arange(0,Hh+step,step); gj=np.arange(0,Ww+step,step)
    F=np.zeros((len(gi),len(gj),2),np.float32)
    for a,i in enumerate(gi):
        for b,j in enumerate(gj):
            d2=(pts[:,0]-i)**2+(pts[:,1]-j)**2
            w=wts*np.exp(-d2/(2*radius**2))
            for c in range(2):
                o=np.argsort(vals[:,c]); cw=np.cumsum(w[o]); F[a,b,c]=vals[o[np.searchsorted(cw,cw[-1]/2)],c]
    full=cv2.resize(F,(Ww,Hh),interpolation=cv2.INTER_CUBIC) if False else None
    # bilinear upsample with exact node alignment
    yy,xx=np.mgrid[0:Hh,0:Ww].astype(np.float32)
    di=cv2.remap(F[:,:,0],xx/step,yy/step,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    dj=cv2.remap(F[:,:,1],xx/step,yy/step,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return di,dj
def match(A,B,win,srch,stepi,stepj,thr):
    Ap=cv2.copyMakeBorder(A,srch,srch,srch,srch,cv2.BORDER_REFLECT)
    out=[]
    for ci in range(win//2,Hh-win//2+1,stepi):
      for cj in range(win//2,Ww-win//2+1,stepj):
        i0,i1,j0,j1=ci-win//2,ci+win//2,cj-win//2,cj+win//2
        if bad_w[i0:i1,j0:j1].mean()>0.25: continue
        t=B[i0:i1,j0:j1]
        r=cv2.matchTemplate(Ap[i0:i1+2*srch,j0:j1+2*srch],t,cv2.TM_CCOEFF_NORMED)
        _,mx,_,loc=cv2.minMaxLoc(r)
        if mx<thr or loc[0] in (0,2*srch) or loc[1] in (0,2*srch): continue
        # subpixel
        x,y=loc
        def sp(m1,c,p1): d=(m1-2*c+p1); return 0 if d==0 else 0.5*(m1-p1)/d
        dx=sp(r[y,x-1],r[y,x],r[y,x+1]) if 0<x<r.shape[1]-1 else 0
        dy=sp(r[y-1,x],r[y,x],r[y+1,x]) if 0<y<r.shape[0]-1 else 0
        out.append((ci,cj,y+dy-srch,x+dx-srch,mx))
    return np.array(out)
s=3
B=-cv2.GaussianBlur(R1,(0,0),s)
badmask=np.zeros_like(g0,bool); badmask[:,bad[:Ww]]=True
# stage 0: coarse from reg5
r=np.load('an/reg5.npy'); gm=r[(r[:,4]>0.55)&(np.abs(r[:,2])<69)&(np.abs(r[:,3])<69)]
di,dj=wmedfield(gm[:,:2],gm[:,2:4],gm[:,4],250)
yy,xx=np.mgrid[0:Hh,0:Ww].astype(np.float32)
tot_i,tot_j=di.copy(),dj.copy()
for stage,(win,srch,rad,thr) in enumerate([(120,30,150,0.5),(90,15,90,0.5),(70,8,60,0.5)]):
    gw=cv2.remap(g0,xx+tot_j,yy+tot_i,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    bad_w=cv2.remap(badmask.astype(np.float32),xx+tot_j,yy+tot_i,cv2.INTER_NEAREST)>0.5
    A=cv2.GaussianBlur(gw,(0,0),s)
    m=match(A,B,win,srch,win//3,win//3,thr)
    # robust: remove outliers vs local median
    ri,rj=wmedfield(m[:,:2],m[:,2:4],m[:,4],rad)
    print('stage',stage,'matches',len(m),'mean ncc',m[:,4].mean().round(3),'resid med abs',np.median(np.abs(m[:,2:4]),0))
    # compose: new total = total + residual (approx, small)
    tot_i=tot_i+cv2.remap(ri,xx,yy,cv2.INTER_LINEAR); tot_j=tot_j+rj
np.save('an/field_di.npy',tot_i.astype(np.float32)); np.save('an/field_dj.npy',tot_j.astype(np.float32))
gw=cv2.remap(g0,xx+tot_j,yy+tot_i,cv2.INTER_LINEAR)
A=cv2.GaussianBlur(gw,(0,0),s)
bad_w=cv2.remap(badmask.astype(np.float32),xx+tot_j,yy+tot_i,cv2.INTER_NEAREST)>0.5
m=match(A,B,100,10,50,50,-1)
print('final check: windows',len(m),'ncc mean',m[:,4].mean().round(3),'resid |d| median',np.median(np.hypot(m[:,2],m[:,3])).round(2),'p90',np.percentile(np.hypot(m[:,2],m[:,3]),90).round(2))
np.save('an/final_check.npy',m)
print('field ranges di',tot_i.min(),tot_i.max(),'dj',tot_j.min(),tot_j.max())
