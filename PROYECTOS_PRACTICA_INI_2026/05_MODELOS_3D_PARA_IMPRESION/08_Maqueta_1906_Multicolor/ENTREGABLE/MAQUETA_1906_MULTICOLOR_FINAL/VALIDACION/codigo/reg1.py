# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
P=cv2.imread('ref/1906/20260930_110318.jpg')
T=np.load('an/T.npy'); R=T[::-1,::-1].copy()
R1=cv2.resize(R,(2861,625),interpolation=cv2.INTER_AREA)   # 1mm grid, rows i: X=312.5-i, cols j: Y=2860.5-j
A=np.float32([[4.96,0,742],[0,4.86,283]])
Pw=cv2.warpAffine(P,A,(2861,625),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA)
cv2.imwrite('an/pano_w0.jpg',Pw)
g=cv2.cvtColor(Pw,cv2.COLOR_BGR2GRAY).astype(np.float32)
lap=np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),0.8),cv2.CV_32F))
Pf=cv2.GaussianBlur(lap,(0,0),4)
gy,gx=np.gradient(R1); sl=np.hypot(gx,gy)
Df=cv2.GaussianBlur(sl,(0,0),4)
np.save('an/Pf.npy',Pf); np.save('an/Df.npy',Df); np.save('an/R1.npy',R1)
def z(a): return (a-a.mean())/(a.std()+1e-9)
print('global corr',(z(Pf)*z(Df)).mean())
# local search
win=120; srch=50; res=[]
for ci in range(60,625-60,40):
  for cj in range(70,2861-70,60):
    i0,i1=max(ci-win//2,0),min(ci+win//2,625); j0,j1=cj-win//2,cj+win//2
    tmpl=Pf[i0:i1,j0:j1]
    D=np.pad(Df,srch,mode='reflect')
    area=D[i0:i1+2*srch, j0:j1+2*srch]
    r=cv2.matchTemplate(area.astype(np.float32),tmpl.astype(np.float32),cv2.TM_CCOEFF_NORMED)
    _,mx,_,loc=cv2.minMaxLoc(r)
    res.append((ci,cj,loc[1]-srch,loc[0]-srch,mx))
res=np.array(res); np.save('an/reg1_res.npy',res)
print('median shift di,dj',np.median(res[:,2]),np.median(res[:,3]),'median ncc',np.median(res[:,4]))
for r in res[::7]: print(r.round(2))
