# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
def blobs(mask,minL,maxL,maxW,minAR,fill):
    n,lab,st,cen=cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<minL*2: continue
        ys,xs=np.where(lab[y:y+h,x:x+w]==i)
        (cx,cy),(rw,rh),ang=cv2.minAreaRect(np.c_[xs,ys].astype(np.float32))
        L,Wd=max(rw,rh),max(min(rw,rh),1)
        if minL<L<maxL and Wd<maxW and L/Wd>minAR and a/(L*Wd)>fill:
            if rw<rh: ang+=90
            out.append((cx+x,cy+y,L,Wd,ang%180))
    return np.array(out)
# pano at full-res -> work in 2px/mm warped grid
P=cv2.imread('ref/1906/20260930_110318.jpg')
A=np.float32([[4.96/2,0,742],[0,4.86/2,283]])
Pw=cv2.warpAffine(P,A,(5722,1250),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA)
cv2.imwrite('an/pano_w2.jpg',Pw,[cv2.IMWRITE_JPEG_QUALITY,92])
hsv=cv2.cvtColor(Pw,cv2.COLOR_BGR2HSV)
m=(hsv[...,1]<50)&(hsv[...,2]>165)
m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
pl=blobs(m,30,140,22,2.5,0.5)
pl=pl[(pl[:,0]>8)&(pl[:,0]<5714)]
print('pano labels',len(pl)); np.save('an/pano_labels.npy',pl)
R=np.load('an/T.npy')[::-1,::-1].copy()
op=cv2.morphologyEx(R,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
th=R-op
dm=th>0.8
dl=blobs(dm,30,140,20,3,0.55)
print('dig labels',len(dl)); np.save('an/dig_labels.npy',dl)
vis=Pw.copy()
for x,y,L,W,a in pl: cv2.circle(vis,(int(x),int(y)),int(L/2)+4,(0,255,0),3)
for x,y,L,W,a in dl: cv2.circle(vis,(int(x),int(y)),int(L/2)+8,(0,0,255),3)
cv2.imwrite('an/labels_vis.jpg',cv2.resize(vis,None,fx=0.5,fy=0.5))
