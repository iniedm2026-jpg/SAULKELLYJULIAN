# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys, os, re, glob, numpy as np
sys.path.insert(0,'scripts'); from stlio import *
rows=[]
for p in sorted(glob.glob('stl/*.stl'), key=lambda s:(int(re.search(r'c(\d+)',s).group(1)),int(re.search(r'r(\d+)',s).group(1)))):
    tri,hdr,_=read_stl(p)
    v=tri.reshape(-1,3); mn=v.min(0); mx=v.max(0)
    # unique verts
    u,inv=np.unique(v.round(5),axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
    _,cnt=np.unique(e,axis=0,return_counts=True)
    nonman=(cnt!=2).sum()
    # volume
    a,b,c=tri[:,0],tri[:,1],tri[:,2]
    vol=np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6
    print(os.path.basename(p), len(tri), 'min',mn.round(3),'max',mx.round(3),'size',(mx-mn).round(3),'nonmanifold_edges',nonman,'vol',round(vol,1), hdr[:40])
