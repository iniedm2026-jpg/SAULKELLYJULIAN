import cv2, numpy as np
im = cv2.imread(r'D:\portavasos\Portavaso.png')
for (x,y) in [(100,100),(1400,1000),(700,250),(1100,300),(500,800),(1200,700),(900,80),(1265,430),(800,1060),(350,600)]:
    print((x,y), im[y,x][::-1])
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
print('V face', hsv[250,700], 'bg', hsv[100,100])
