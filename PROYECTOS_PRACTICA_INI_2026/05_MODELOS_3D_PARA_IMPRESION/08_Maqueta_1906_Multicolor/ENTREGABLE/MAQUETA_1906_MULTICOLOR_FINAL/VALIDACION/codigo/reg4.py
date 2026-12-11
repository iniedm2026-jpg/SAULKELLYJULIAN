# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
Pw=cv2.imread('an/pano_w2.jpg')
hsv=cv2.cvtColor(Pw,cv2.COLOR_BGR2HSV).astype(np.float32)
S,V=hsv[...,1],hsv[...,2]
white=np.clip((V-120)/80,0,1)*np.clip((80-S)/50,0,1)
bad=np.load('an/badcols.npy'); white[:,bad]=0
W0=white-cv2.GaussianBlur(white,(0,0),12)
dl=np.load('an/dig_labels.npy')
out=[]
srch=180  # px (90mm)
for x,y,L,Wd,a in dl:
    if L<36: continue
    Lp=int(L); w=max(int(Wd),6)
    sz=int(L*1.6)+20
    t=np.zeros((sz,sz),np.float32)
    box=cv2.boxPoints(((sz/2,sz/2),(L,w),a)).astype(np.int32)
    cv2.fillPoly(t,[box],1.0); t-=t.mean()
    i0=int(y-sz/2-srch); j0=int(x-sz/2-srch)
    if i0<0 or j0<0 or i0+sz+2*srch>1250 or j0+sz+2*srch>5722: continue
    area=W0[i0:i0+sz+2*srch, j0:j0+sz+2*srch]
    r=cv2.matchTemplate(area,t,cv2.TM_CCOEFF_NORMED)
    _,mx,_,loc=cv2.minMaxLoc(r)
    r2=r.copy(); cv2.circle(r2,loc,15,-1,-1); sec=r2.max()
    dx=(loc[0]-srch)/2; dy=(loc[1]-srch)/2
    out.append((x/2,y/2,dx,dy,mx,mx-sec,L/2,a))
out=np.array(out); np.save('an/reg4.npy',out)
print(len(out))
g=out[(out[:,4]>0.35)]
print('n good',len(g))
for r in g[np.argsort(g[:,0])]: print(r.round(1))
