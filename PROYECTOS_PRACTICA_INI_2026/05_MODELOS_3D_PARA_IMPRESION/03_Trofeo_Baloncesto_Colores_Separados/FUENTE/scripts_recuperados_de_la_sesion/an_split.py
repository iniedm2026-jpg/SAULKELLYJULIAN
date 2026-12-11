import sys, collections, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f, geom
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t,p = o['verts'], o['tris'], o['paint']
fn, area = geom.face_normals(v,t)
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
def leaf_area(node, frac, acc):
    if node.split_sides==0:
        acc[node.state]+=frac; return
    k=node.split_sides
    fr = {1:[0.5,0.5], 2:[0.5,0.25,0.25], 3:[0.25,0.25,0.25,0.25]}[k]
    for c,f in zip(node.children, fr): leaf_area(c, frac*f, acc)
rows=[]
for i,s in enumerate(p):
    n=m3f.decode(s)
    if n is None or n.split_sides==0: continue
    acc=collections.Counter(); leaf_area(n,1.0,acc)
    cnt=collections.Counter(m3f.leaf_states(n))
    rows.append((i, area[i], dict(acc), cnt.most_common(1)[0][0], max(acc,key=acc.get), lab[i]))
print("split tris", len(rows))
diff=[r for r in rows if r[3]!=r[4]]
print("count-majority != area-majority:", len(diff), "area of those tris:", round(sum(r[1] for r in diff),2))
big=sorted(rows,key=lambda r:-r[1])[:15]
for r in big: print(round(r[1],3), {k:round(x,3) for k,x in r[2].items()}, "countmaj",r[3],"areamaj",r[4],"lab",r[5], "cen", np.round(v[t[r[0]]].mean(0),2))
