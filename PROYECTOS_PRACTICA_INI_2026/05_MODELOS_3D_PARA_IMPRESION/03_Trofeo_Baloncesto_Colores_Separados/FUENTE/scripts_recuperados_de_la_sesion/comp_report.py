import sys, collections, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom
f, oid = sys.argv[2], sys.argv[3]
o = m3f.load_objects(f"orig/3D/Objects/{f}.model")[oid]
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
fn, area = geom.face_normals(v,t)
a,b,e = geom.edge_adjacency(t)
parent=np.arange(len(t))
def find(x):
    r=x
    while parent[r]!=r: r=parent[r]
    while parent[x]!=r: parent[x],x=r,parent[x]
    return r
for i,j in zip(a,b):
    if lab[i]==lab[j]:
        ri,rj=find(i),find(j)
        if ri!=rj: parent[rj]=ri
roots=np.array([find(i) for i in range(len(t))])
ca=collections.defaultdict(float); cl={}
for r,ar,L in zip(roots,area,lab): ca[r]+=ar; cl[r]=L
by=collections.defaultdict(list)
for r,ar in ca.items(): by[cl[r]].append(ar)
for L,lst in sorted(by.items()):
    lst=sorted(lst,reverse=True)
    print(f"label {L}: comps={len(lst)} top={[round(x,2) for x in lst[:5]]} small(<5mm2) n={sum(1 for x in lst if x<5)} area={sum(x for x in lst if x<5):.3f}")
lab2 = geom.cleanup_labels(v,t,lab,min_area=5.0)
print("after cleanup:", {int(k):int(c) for k,c in zip(*np.unique(lab2,return_counts=True))}, "changed tris:", int((lab2!=lab).sum()), "area changed:", round(area[lab2!=lab].sum(),3))
for L in np.unique(lab2): print("  area", L, round(area[lab2==L].sum(),2))
pickle.dump(lab2, open(f"work/{f}_{oid}_clean.pkl","wb"))
