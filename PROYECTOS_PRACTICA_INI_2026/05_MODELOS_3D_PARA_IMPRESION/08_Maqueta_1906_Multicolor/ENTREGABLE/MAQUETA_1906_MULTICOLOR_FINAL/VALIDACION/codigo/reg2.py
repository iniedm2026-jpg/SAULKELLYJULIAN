# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
Pw=cv2.imread('an/pano_w2.jpg')
hsv=cv2.cvtColor(Pw,cv2.COLOR_BGR2HSV).astype(np.float32)
V=hsv[...,2]; S=hsv[...,1]
white=np.clip((V-140)/80,0,1)*np.clip((70-S)/40,0,1)
wt=white-cv2.morphologyEx(white,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
# remove aluminium bars: columns where white fraction very high
colfrac=(white>0.5).mean(0); bad=colfrac>0.5
bad=cv2.dilate(bad.astype(np.uint8)[None],np.ones((1,40),np.uint8))[0]>0
wt[:,bad]=0
R=np.load('an/T.npy')[::-1,::-1].copy(); R=cv2.resize(R,(5722,1250))
th=R-cv2.morphologyEx(R,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
th=np.clip(th,0,3)
A=cv2.GaussianBlur(wt,(0,0),3); B=cv2.GaussianBlur(th,(0,0),3)
np.save('an/badcols.npy',bad)
res=[]
win=360; srch=70
for ci in range(180,1250-150,120):
  for cj in range(200,5722-200,160):
    i0,i1=max(ci-win//2,0),min(ci+win//2,1250); j0,j1=cj-win//2,cj+win//2
    if bad[j0:j1].mean()>0.3: continue
    t=B[i0:i1,j0:j1]
    if t.std()<1e-3: continue
    Ap=np.pad(A,srch); area=Ap[i0:i1+2*srch,j0:j1+2*srch]
    r=cv2.matchTemplate(area,t,cv2.TM_CCOEFF_NORMED)
    _,mx,_,loc=cv2.minMaxLoc(r)
    r2=r.copy(); cv2.circle(r2,loc,20,-1,-1); second=r2.max()
    res.append((ci/2,cj/2,(loc[1]-srch)/2,(loc[0]-srch)/2,mx,mx-second))
res=np.array(res); np.save('an/reg2_res.npy',res)
good=res[(res[:,4]>0.3)&(res[:,5]>0.05)]
print(len(res),len(good))
for r in good: print(r.round(2))
