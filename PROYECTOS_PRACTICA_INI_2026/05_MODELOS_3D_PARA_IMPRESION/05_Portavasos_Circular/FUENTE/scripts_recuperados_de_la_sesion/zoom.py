import runpy, numpy as np, cv2, sys
g = runpy.run_path('build.py', run_name='x')
x0,x1,y0,y1 = map(float, sys.argv[1:5]); P=40
W,H=int((x1-x0)*P),int((y1-y0)*P)
img=np.full((H,W,3),245,np.uint8)
for cs,col in ((g['red_all'],(60,60,230)),(g['blue_all'],(110,50,20))):
    pts=[np.round(np.column_stack([(p[:,0]-x0)*P,(y1-p[:,1])*P])*16).astype(np.int32) for p in cs.to_polygons()]
    mk=np.zeros((H,W),np.uint8); cv2.fillPoly(mk,pts,1,shift=4); img[mk>0]=col
for k in np.arange(np.ceil(x0),x1,1): cv2.line(img,(int((k-x0)*P),0),(int((k-x0)*P),5),(0,150,0),1)
cv2.imwrite(sys.argv[5], img)
