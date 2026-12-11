import sys, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, cv2, render
name = sys.argv[2]; out = sys.argv[3]
views = [tuple(map(float, x.split(','))) for x in sys.argv[4].split(';')]
size = int(sys.argv[5]) if len(sys.argv)>5 else 600
v,t,l = pickle.load(open(f"renders/{name}.pkl","rb"))
c=(v.min(0)+v.max(0))/2
imgs=[render.render(v-c,t,l,azim=a,elev=e,size=size) for a,e in views]
cv2.imwrite(out, render.grid(imgs, min(3,len(imgs))))
