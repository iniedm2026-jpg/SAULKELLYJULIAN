import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
o = m3f.load_objects("orig/3D/Objects/object_20.model")['3']
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
fn, area = geom.face_normals(v,t)
cen = v[t].mean(1)
W = lab==2
wv = v[np.unique(t[W])]
m = 0.6
x0,x1 = wv[:,0].min()-m, wv[:,0].max()+m
z0,z1 = wv[:,2].min()-m, wv[:,2].max()+m
# vértices de la cara frontal (azul) dentro de la huella ampliada
fp = (lab==1)
fv = np.unique(t[fp])
P = v[fv]
inside = (P[:,0]>x0-0.5)&(P[:,0]<x1+0.5)&(P[:,2]>z0-0.5)&(P[:,2]<z1+0.5)
print("front face verts in footprint:", inside.sum(), "y min %.5f max %.5f" % (P[inside,1].min(), P[inside,1].max()))
yfront = P[inside,1].min()
ycut = yfront - 0.003
print("cut plane y =", ycut, " bracket end y =", wv[:,1].min())
piece = geom.to_mf(v,t)
box = mf.Manifold.cube([x1-x0, 30, z1-z0]).translate([x0, ycut-30, z0])
white = piece ^ box
blue = piece - box
for nm,mm in [("piece",piece),("white",white),("blue",blue)]:
    comps = mm.decompose()
    print(nm, mm.status(), "vol", round(mm.volume(),4), "area", round(mm.surface_area(),3), "comps", len(comps), [round(x.volume(),4) for x in comps][:6])
print("vol check", white.volume()+blue.volume()-piece.volume())
S_I = (white.surface_area()+blue.surface_area()-piece.surface_area())/2
print("interface", round(S_I,3), "ext white", round(white.surface_area()-S_I,3), "| paint white", round(area[W].sum(),3), "+ end face", round(area[(lab==0)&(fn[:,1]<-0.99)].sum(),3))
pickle.dump({"white":geom.from_mf(white), "blue":geom.from_mf(blue)}, open("work/head_split.pkl","wb"))
