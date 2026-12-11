# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
Pw=cv2.imread('an/pano_w0.jpg'); g=cv2.cvtColor(Pw,cv2.COLOR_BGR2GRAY).astype(np.float32)
bad=np.load('an/badcols.npy')[::2][:2861]
R1=np.load('an/R1.npy')
s=3
A=cv2.GaussianBlur(g,(0,0),s); B=-cv2.GaussianBlur(R1,(0,0),s)
# mask aluminium bars in A by inpainting with local mean
A[:,bad[:A.shape[1]]]=np.nan
A=np.where(np.isnan(A),np.nanmean(A),A).astype(np.float32)
srch=70; win=160
Ap=cv2.copyMakeBorder(A,srch,srch,srch,srch,cv2.BORDER_REFLECT)
res=[]
for ci in range(80,625-79,40):
  for cj in range(80,2861-79,50):
    i0,i1=max(ci-win//2,0),min(ci+win//2,625); j0,j1=max(cj-win//2,0),min(cj+win//2,2861)
    if bad[j0:j1].mean()>0.3: continue
    t=B[i0:i1,j0:j1]
    area=Ap[i0:i1+2*srch,j0:j1+2*srch]
    r=cv2.matchTemplate(area,t,cv2.TM_CCOEFF_NORMED)
    _,mx,_,loc=cv2.minMaxLoc(r)
    r2=r.copy(); cv2.circle(r2,loc,12,-1,-1); sec=r2.max()
    res.append(((i0+i1)/2,(j0+j1)/2,loc[1]-srch,loc[0]-srch,mx,mx-sec))
res=np.array(res); np.save('an/reg5.npy',res)
print(len(res),'ncc median',np.median(res[:,4]))
good=res[(res[:,4]>0.5)&(res[:,5]>0.05)]
print('good',len(good))
import collections
for row in range(0,len(res),9): print(res[row].round(2))
