import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_18.model")['19']
v,t = o['verts'], o['tris']
c,r = pickle.load(open("work/hoop_sphere.pkl","rb"))
piece = geom.to_mf(v,t)
delta = 0.01
sph = mf.Manifold.sphere(r+delta, 512).translate(c)
orange = piece ^ sph
white = piece - sph
print("time", round(time.time()-t0,1))
for nm,m in [("piece",piece),("orange",orange),("white",white)]:
    comps = m.decompose()
    vols = sorted([x.volume() for x in comps], reverse=True)
    print(nm, "status", m.status(), "vol", round(m.volume(),4), "area", round(m.surface_area(),3), "tris", m.num_tri(), "genus", m.genus(), "comps", len(comps), "small comps vols", [round(x,5) for x in vols[1:12]])
print("vol check: orange+white-piece =", orange.volume()+white.volume()-piece.volume())
pickle.dump({"orange":geom.from_mf(orange), "white":geom.from_mf(white)}, open("work/hoop_split.pkl","wb"))
