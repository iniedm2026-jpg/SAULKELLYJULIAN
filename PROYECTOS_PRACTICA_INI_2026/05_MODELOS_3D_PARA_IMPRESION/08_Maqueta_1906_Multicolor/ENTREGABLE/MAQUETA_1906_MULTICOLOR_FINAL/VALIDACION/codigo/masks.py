# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
P=cv2.imread('an/pano_reg2.png'); cls=np.load('an/cls.npy'); bad=np.load('an/badcols.npy')
_h=cv2.cvtColor(P,cv2.COLOR_BGR2HSV)
_w=((_h[...,1]<55)&(_h[...,2]>140)).astype(np.uint8)
_w=cv2.morphologyEx(_w,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(9,121)))
_n,_l,_st,_=cv2.connectedComponentsWithStats(_w)
barmask=np.zeros(_w.shape,bool)
for _k in range(1,_n):
    if _st[_k,3]>700: barmask|=(_l==_k)
barmask=cv2.dilate(barmask.astype(np.uint8),np.ones((5,25),np.uint8))>0
np.save('an/barmask.npy',barmask)
lab=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32); a=lab[...,1]-128; b=lab[...,2]-128; L=lab[...,0]
hsv=cv2.cvtColor(P,cv2.COLOR_BGR2HSV).astype(np.int32)
white=(hsv[...,1]<35)&(hsv[...,2]>190)
score=-a*10+(10-b)*4
water=(score>80)&~white&(L>60)
water[:,bad]=False; water[barmask]=False
def clean(m,close_px,min_area_px):
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close_px,close_px)))
    n,lab_,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=min_area_px
    return keep[lab_]
JG=4930  # pano-frame column (2px/mm) separating blue canal line from green Pacific estuary (from 110642 + video f17-18 + pano)
blue_raw=(cls==2)|(water&(np.arange(P.shape[1])[None,:]<JG))
green_raw=(cls==3)|(water&(np.arange(P.shape[1])[None,:]>=JG))
R=np.load('an/T.npy')[::-1,::-1].copy(); R=cv2.resize(R,(P.shape[1],P.shape[0]))
groove=(cv2.morphologyEx(R,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))-R)>0.25
np.save('an/groove.npy',groove)
cols=np.arange(P.shape[1])[None,:]
green_raw|=(score>55)&~white&(L>60)&(cols>=JG)
def snap(m,r_px):
    near=cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r_px+1,2*r_px+1)))>0
    return m|(near&groove)
blue=clean(snap(blue_raw,10),7,60)     # snap to mesh grooves within 5 mm; keep >=15 mm2
green_raw&=~barmask
green=clean(snap(green_raw,10),7,80)   # >=20 mm2
_n,_l,_st,_=cv2.connectedComponentsWithStats(green.astype(np.uint8))
_hasg=np.zeros(_n,bool); _hasg[np.unique(_l[(cls==3)&green])]=True
_keep=(_st[:,4]>=600)|_hasg; _keep[0]=False
green=_keep[_l]
red_cls=(cls==1)
red_ev=cv2.GaussianBlur(red_cls.astype(np.float32),(0,0),6)>0.12
red_ev=clean(red_ev,3,100)
red_ev&=~blue&~green&~barmask
blue&=~barmask
# bridge masks across the aluminium bars (hidden strip): horizontal closing restricted to bar zone
def bridge(m):
    c=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,81),np.uint8))>0
    return m|(c&barmask)
_bd=cv2.dilate(barmask.astype(np.uint8),np.ones((1,31),np.uint8))>0
_n,_l,_st,_=cv2.connectedComponentsWithStats(green.astype(np.uint8))
for _k in range(1,_n):
    _c=_l==_k
    if (_c&_bd).sum()>0.3*_st[_k,4]: green[_c]=False
blue=bridge(blue); green=bridge(green)
# fill aluminium bar columns by nearest-neighbour from both sides (unknown zone, documented)
np.savez_compressed('an/masks.npz',blue=blue,green=green,red_ev=red_ev,bad=bad)
for n,m in [('blue',blue),('green',green),('red_ev',red_ev)]: print(n,round(m.mean()*100,2),'% area')
vis=(P*0.55).astype(np.uint8)
vis[red_ev]=(40,40,220); vis[blue]=(230,120,20); vis[green]=(60,190,60)
cv2.imwrite('an/masks_vis.jpg',cv2.resize(vis,None,fx=0.35,fy=0.35))
cv2.imwrite('an/masks_vis_full.jpg',vis)
