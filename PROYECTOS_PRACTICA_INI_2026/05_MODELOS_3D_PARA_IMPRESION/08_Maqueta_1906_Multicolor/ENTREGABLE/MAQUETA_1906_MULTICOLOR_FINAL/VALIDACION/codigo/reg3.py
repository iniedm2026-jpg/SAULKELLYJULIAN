# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
Pw=cv2.imread('an/pano_w2.jpg')
hsv=cv2.cvtColor(Pw,cv2.COLOR_BGR2HSV).astype(np.float32)
Hh,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
bad=np.load('an/badcols.npy')
blue=((Hh>88)&(Hh<130)&(S>35)&(V>40)).astype(np.float32)
white=np.clip((V-140)/80,0,1)*np.clip((70-S)/40,0,1)
wt=white-cv2.morphologyEx(white,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
R=np.load('an/T.npy')[::-1,::-1].copy(); R=cv2.resize(R,(5722,1250))
th=np.clip(R-cv2.morphologyEx(R,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))),0,3)
bh=np.clip(cv2.morphologyEx(R,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))-R,0,2)
A=cv2.GaussianBlur(wt/ (wt.std()+1e-6) + blue/(blue.std()+1e-6),(0,0),4)
B=cv2.GaussianBlur(th/(th.std()+1e-6) + bh/(bh.std()+1e-6),(0,0),4)
A[:,bad]=0
cv2.imwrite('an/featA.jpg',cv2.resize(np.clip(A*60,0,255).astype(np.uint8),None,fx=0.35,fy=0.35))
cv2.imwrite('an/featB.jpg',cv2.resize(np.clip(B*60,0,255).astype(np.uint8),None,fx=0.35,fy=0.35))
np.save('an/featA.npy',A.astype(np.float32)); np.save('an/featB.npy',B.astype(np.float32))
res=[]
win=440; srch=110
Ap=np.pad(A,srch)
for ci in range(220,1250-200,100):
  for cj in range(240,5722-240,120):
    i0,i1=max(ci-win//2,0),min(ci+win//2,1250); j0,j1=cj-win//2,cj+win//2
    if bad[j0:j1].mean()>0.25: continue
    t=B[i0:i1,j0:j1]
    area=Ap[i0:i1+2*srch,j0:j1+2*srch]
    r=cv2.matchTemplate(area,t,cv2.TM_CCOEFF_NORMED)
    _,mx,_,loc=cv2.minMaxLoc(r)
    r2=r.copy(); cv2.circle(r2,loc,24,-1,-1); second=r2.max()
    res.append(((i0+i1)/4,cj/2,(loc[1]-srch)/2,(loc[0]-srch)/2,mx,mx-second))
res=np.array(res); np.save('an/reg3_res.npy',res)
good=res[(res[:,4]>0.25)&(res[:,5]>0.04)]
print(len(res),len(good))
for r in good: print(r.round(2))
