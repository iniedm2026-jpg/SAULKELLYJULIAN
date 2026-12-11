import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f
objs = m3f.load_objects("orig/3D/Objects/object_20.model")
o = objs['3']; v=o['verts']; t=o['tris']
lab=np.array([collections.Counter(m3f.leaf_states(m3f.decode(s))).most_common(1)[0][0] if s else 0 for s in o['paint']])
tri=v[t]; cen=tri.mean(1)
n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); a=np.linalg.norm(n,axis=1)/2; n/=(2*a[:,None]+1e-12)
print("local bbox", v.min(0).round(2), v.max(0).round(2))
for L in (2,0):
    m=lab==L
    print("label",L,"n",m.sum(),"area",a[m].sum().round(2),"bbox",cen[m].min(0).round(2),cen[m].max(0).round(2))
    q=collections.Counter()
    for k,ar in zip(map(tuple,np.round(n[m]*2)/2),a[m]): q[k]+=ar
    print("   normals", [(k,round(x,1)) for k,x in q.most_common(8)])
# white bracket region: where is it? find the face it protrudes from
m=lab==2
lo,hi=cen[m].min(0),cen[m].max(0)
print("white extent", lo.round(3), hi.round(3))
# blue tris near the bracket base with normal -z? check: neighborhood
near = (lab==1)&np.all((cen>lo-3)&(cen<hi+3),axis=1)
q=collections.Counter()
for k,ar in zip(map(tuple,np.round(n[near]*2)/2),a[near]): q[k]+=ar
print("blue near bracket normals", [(k,round(x,1)) for k,x in q.most_common(6)])
# connectors location in local coords of the main part: connectors in object frame
for oid,name in [('4','conector-3'),('5','conector-4')]:
    c=objs[oid]['verts']
    print(name, "local bbox", c.min(0).round(3), c.max(0).round(3))
