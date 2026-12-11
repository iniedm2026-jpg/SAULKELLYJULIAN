# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
import sys,re,zipfile,numpy as np, itertools
sys.path.insert(0,'scripts'); from paint_codec import *
z=zipfile.ZipFile(r'C:/Users/FABLAB/Downloads/OPPS/maqueta/piece_c3_r9_bandas.3mf')
x=z.read('3D/3dmodel.model').decode()
V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',x),float)
T=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"(?: paint_color="([0-9A-F]+)")?',x)
S=[(decode(t[3]),V[[int(t[0]),int(t[1]),int(t[2])]]) for t in T if t[3] and len(t[3])>2]
S=S[:3000]
def run(rots):
    def kids(v0,v1,v2):
        m01,m12,m20=(v0+v1)/2,(v1+v2)/2,(v2+v0)/2
        base=[(v0,m01,m20),(m01,v1,m12),(m12,v2,m20),(m01,m12,m20)]
        return [tuple(b[(r+j)%3] for j in range(3)) for b,r in zip(base,rots)]
    zs=[];ss=[]
    def leaves(n,tri):
        if n[0]=='leaf': zs.append((tri[0][2]+tri[1][2]+tri[2][2])/3); ss.append(n[1]); return
        for c,k in zip(n[3],kids(*tri)): leaves(c,k)
    for n,tri in S: leaves(n,tuple(tri))
    zs=np.array(zs); ss=np.array(ss)
    b=np.floor((zs-zs.min())/0.02).astype(int)
    c3=np.bincount(b,weights=(ss==3)); ct=np.bincount(b)
    return np.maximum(c3,ct-c3).sum()/ct.sum()
res=sorted(((run(r),r) for r in itertools.product(range(3),repeat=4)),reverse=True)
for p,r in res[:6]: print(r,'%.4f'%p)
print('worst',res[-1])
# leaf-level check against inferred band edges
def kids(v0,v1,v2):
    m01,m12,m20=(v0+v1)/2,(v1+v2)/2,(v2+v0)/2
    return [(v0,m01,m20),(m01,v1,m12),(m12,v2,m20),(m01,m12,m20)]
L=[]
def leaves(n,tri):
    if n[0]=='leaf': L.append((min(p[2] for p in tri),max(p[2] for p in tri),n[1])); return
    for c,k in zip(n[3],kids(*tri)): leaves(c,k)
S2=[(decode(t[3]),V[[int(t[0]),int(t[1]),int(t[2])]]) for t in T if t[3]]
for n,tri in S2: leaves(n,tuple(tri))
L=np.array(L)
in3=L[L[:,2]==3]; print('state3 leaves',len(in3),'z range of state3 leaves: min of mins %.3f max of maxs %.3f'%(in3[:,0].min(),in3[:,1].max()))
o=L[L[:,2]!=3]
inside=(o[:,0]>11.2)&(o[:,1]<11.75)
print('non-3 leaves fully inside [11.2,11.75]:',inside.sum(),'of',len(o))
st=np.unique(L[:,2],return_counts=True); print('states',st)
# per-state z histogram of state-3 leaf centroids
c=(in3[:,0]+in3[:,1])/2; print(np.histogram(c,bins=np.arange(-15,15.5,1.0)))
