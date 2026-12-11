import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
depth = float(sys.argv[2])
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
fn, area = geom.face_normals(v,t)
piece = geom.to_mf(v,t)
T, n = geom.thicken_patch_face(v, t, lab==3, lab==0, depth)
print("prisms", n, "union time", round(time.time()-t0,1), "T status", T.status(), "tris", T.num_tri())
red = piece ^ T
blue = piece - T
print("bool time", round(time.time()-t0,1))
for nm,mm in [("piece",piece),("red",red),("blue",blue)]:
    comps = mm.decompose()
    vols = sorted([x.volume() for x in comps], reverse=True)
    print(nm, mm.status(), "vol", round(mm.volume(),4), "area", round(mm.surface_area(),3), "tris", mm.num_tri(), "comps", len(comps), [round(x,5) for x in vols[:8]])
print("vol check", red.volume()+blue.volume()-piece.volume())
S_I = (red.surface_area()+blue.surface_area()-piece.surface_area())/2
print("interface", round(S_I,3), "ext red", round(red.surface_area()-S_I,3), "| paint red", round(area[lab==3].sum(),3))
pickle.dump({"red":geom.from_mf(red), "blue":geom.from_mf(blue)}, open(f"work/column_split_{depth}.pkl","wb"))
# limpieza: azul = componente principal; rojo = pieza - azul (las micro-burbujas pasan a rojo)
comps = blue.decompose()
blue_main = max(comps, key=lambda x: x.volume())
red2 = piece - blue_main
print("clean: blue comps 1 vol", round(blue_main.volume(),4), "| red comps", len(red2.decompose()), "vol", round(red2.volume(),4), "status", red2.status())
print("vol check2", red2.volume()+blue_main.volume()-piece.volume())
# área exterior roja por orientación (cara de corte inferior = normal -z)
rv, rt = geom.from_mf(red2)
rfn, rarea = geom.face_normals(rv, rt)
rc = rv[rt].mean(1)
bot = (rfn[:,2] < -0.999) & (np.abs(rc[:,2]-v[:,2].min()) < 1e-3)
print("red area on bottom cut face:", round(rarea[bot].sum(),3))
# caras rojas sobre las caras azules visibles de la columna (planos y=14.6 / y=33.4 fuera de la banda)
colface = (np.abs(rfn[:,1]) > 0.999) & (((rc[:,1] > 14.3) & (rc[:,1] < 14.75)) | ((rc[:,1] > 33.25) & (rc[:,1] < 33.6)))
print("red faces lying on column-face planes (could be interface or exterior):", round(rarea[colface].sum(),3))
pickle.dump({"red":(rv,rt), "blue":geom.from_mf(blue_main)}, open(f"work/column_split_{depth}.pkl","wb"))
