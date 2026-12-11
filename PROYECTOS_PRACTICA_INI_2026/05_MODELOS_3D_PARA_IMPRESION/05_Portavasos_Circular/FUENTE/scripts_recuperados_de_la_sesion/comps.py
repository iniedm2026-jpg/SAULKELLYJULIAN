import cv2, numpy as np
red=np.load('m_red.npy'); blue=np.load('m_blue.npy'); N=red.shape[0]
def mmx(u): return (u-N/2)/20
def mmy(v): return -(v-N/2)/20
for name,m in [('blue',blue),('red',red)]:
    n,lab,st,cen = cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    print('==',name)
    for i in range(1,n):
        x,y,w,h,a = st[i]
        if a < 30: continue
        print(f"x {mmx(x):6.2f}..{mmx(x+w):6.2f}  y_up {mmy(y+h):6.2f}..{mmy(y):6.2f}  w={w/20:5.2f} h={h/20:5.2f} area={a/400:7.2f}mm2")
