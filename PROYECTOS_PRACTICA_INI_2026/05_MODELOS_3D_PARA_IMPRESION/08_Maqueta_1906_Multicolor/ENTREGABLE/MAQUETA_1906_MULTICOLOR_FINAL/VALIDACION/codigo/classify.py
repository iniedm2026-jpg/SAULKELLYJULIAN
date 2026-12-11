# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import numpy as np,cv2
P=cv2.imread('an/pano_reg2.png')
hsv=cv2.cvtColor(P,cv2.COLOR_BGR2HSV).astype(np.int32)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
lab=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.int32); L,a,b=lab[...,0],lab[...,1]-128,lab[...,2]-128
cls=np.zeros(H.shape,np.uint8)  # 0 cream,1 red,2 blue,3 green,4 dark line,5 white label/glare,6 yellow/ochre
cls[(L<70)]=4
cls[(S<35)&(V>190)]=5
red=(a>=14)&(a>=b-1)&(L>=55)&(S>60)
blue=(H>=92)&(H<=128)&(S>50)&(V>55)&(b<-4)
green=(H>=38)&(H<92)&(S>40)&(V>45)&(a<-5)
yellow=(b>=32)&(a<12)&(L>110)&~red
cls[yellow]=6; cls[green]=3; cls[blue]=2; cls[red]=1
np.save('an/cls.npy',cls)
pal=np.array([[200,220,235],[40,40,200],[200,90,30],[60,150,60],[30,30,30],[255,255,255],[60,200,230]],np.uint8)
cv2.imwrite('an/cls_vis.png',pal[cls])
for k,n in enumerate(['cream','red','blue','green','dark','white','yellow']): print(n, round((cls==k).mean()*100,2),'%')
