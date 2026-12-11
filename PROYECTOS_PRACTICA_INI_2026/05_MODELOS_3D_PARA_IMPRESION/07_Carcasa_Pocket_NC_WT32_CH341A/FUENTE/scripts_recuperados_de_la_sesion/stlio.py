import numpy as np, struct
def load(p):
    d=open(p,'rb').read()
    n=struct.unpack('<I',d[80:84])[0]
    if 84+n*50==len(d):
        a=np.frombuffer(d[84:84+n*50],dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))
        return a['v'].astype(np.float64)
    raise Exception('ascii?')
def save(p,tris):
    tris=np.asarray(tris,dtype=np.float32)
    n=len(tris)
    a=np.zeros(n,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))
    a['v']=tris
    nn=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]); l=np.linalg.norm(nn,axis=1,keepdims=True); l[l==0]=1
    a['n']=nn/l
    with open(p,'wb') as f:
        f.write(b'binary stl'.ljust(80,b' ')); f.write(struct.pack('<I',n)); f.write(a.tobytes())
def to_manifold(tris):
    import manifold3d as m3
    v=tris.reshape(-1,3)
    # weld
    r=np.round(v,4)
    u,inv=np.unique(r,axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    mesh=m3.Mesh(vert_properties=u.astype(np.float32),tri_verts=f.astype(np.uint32))
    return m3.Manifold(mesh)
def from_manifold(M):
    m=M.to_mesh()
    v=np.asarray(m.vert_properties)[:,:3]; f=np.asarray(m.tri_verts)
    return v[f]
