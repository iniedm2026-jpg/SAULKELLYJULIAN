import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
depth = float(sys.argv[2]); skin = float(sys.argv[3])
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
piece = geom.to_mf(v,t)
T, n1 = geom.thicken_patch(v, t, lab==3, lab>0, lab==0, depth)
Pb, n2 = geom.thicken_patch(v, t, lab==1, lab>0, lab==0, skin)
print("prisms red", n1, "blue-skin", n2, "time", round(time.time()-t0,1), T.status(), Pb.status())
R = (piece ^ T) - Pb
blue = piece - R
comps = blue.decompose(); blue_main = max(comps, key=lambda x: x.volume())
red = piece - blue_main
rc = red.decompose(); red_main = max(rc, key=lambda x: x.volume())
print("bool time", round(time.time()-t0,1))
print("blue dropped comps", len(comps)-1, "vol", round(sum(x.volume() for x in comps)-blue_main.volume(),6))
print("red comps", len(rc), "small vols", sorted([round(x.volume(),6) for x in rc], reverse=True)[1:8])
for nm,mm in [("piece",piece),("red",red),("blue",blue_main)]:
    print(nm, mm.status(), "vol", round(mm.volume(),4), "area", round(mm.surface_area(),3), "tris", mm.num_tri(), "genus", mm.genus())
print("vol check", red.volume()+blue_main.volume()-piece.volume())
pickle.dump({"red":geom.from_mf(red), "blue":geom.from_mf(blue_main)}, open(f"work/column_split_p{depth}_{skin}.pkl","wb"))
