# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys,glob,re,os,numpy as np,time
sys.path.insert(0,'scripts'); from stlio import *; from raster import *
res=float(sys.argv[1]) if len(sys.argv)>1 else 0.5
x0,y0=-312.5,0.0; W=int(round(625/res)); H=int(round(2860.5/res))+1
zb=np.full((H,W),-np.inf); ib=np.full((H,W),-1,np.int16)
names=[]
t=time.time()
for k,p in enumerate(sorted(glob.glob('stl/*.stl'), key=lambda s:(int(re.search(r'c(\d+)',s).group(1)),int(re.search(r'r(\d+)',s).group(1))))):
    tri,_,_=read_stl(p); names.append(os.path.basename(p)[:-4])
    rasterize_top(tri,x0,y0,res,W,H,zb,ib,k)
print('time',time.time()-t, 'holes',np.isinf(zb).sum(), 'zmin',zb[~np.isinf(zb)].min(),'zmax',zb.max())
np.savez_compressed(f'an/heightmap_{res}.npz',z=zb,id=ib,names=np.array(names),x0=x0,y0=y0,res=res)
