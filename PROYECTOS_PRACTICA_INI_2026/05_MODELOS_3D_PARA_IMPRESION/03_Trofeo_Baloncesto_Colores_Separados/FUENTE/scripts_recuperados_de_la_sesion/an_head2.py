import sys, collections
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom
o = m3f.load_objects("orig/3D/Objects/object_20.model")['3']
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
fn, area = geom.face_normals(v,t)
cen = v[t].mean(1)
a,b,e = geom.edge_adjacency(t)
nb = collections.Counter()
for i,j in zip(a,b):
    if lab[i]==2 and lab[j]!=2: nb[(lab[j], tuple(np.round(fn[j],2)), round(cen[j][1],3))]+=1
    if lab[j]==2 and lab[i]!=2: nb[(lab[i], tuple(np.round(fn[i],2)), round(cen[i][1],3))]+=1
for k,c in nb.most_common(20): print(k,c)
# vertices de la frontera blanca/azul
bverts=set()
for (i,j,ed) in zip(a,b,e):
    if (lab[i]==2)!=(lab[j]==2) and 0 not in (lab[i],lab[j]): bverts.update(ed.tolist())
bv=v[list(bverts)]
print("boundary verts", len(bv), "y range", bv[:,1].min(), bv[:,1].max())
# superficie cerca de la pestaña: caras con y<-8 fuera de pestaña
m=(cen[:,1]<-7.5)&(lab!=2)
q=collections.Counter()
for L,nn,c,ar in zip(lab[m],fn[m],cen[m],area[m]): q[(L,tuple(np.round(nn,1)))]+=ar
print([(k,round(x,2)) for k,x in q.most_common(10)])
mm=m&(lab==1)
print("blue y<-7.5: x", cen[mm][:,0].min(), cen[mm][:,0].max(), "z", cen[mm][:,2].min(), cen[mm][:,2].max(), "y", cen[mm][:,1].min(), cen[mm][:,1].max())
