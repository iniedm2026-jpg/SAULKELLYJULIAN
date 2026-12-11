import sys, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
o = m3f.load_objects("orig/3D/Objects/object_21.model")['15']
v,t = o['verts'], o['tris']
lab = pickle.load(open("work/object_21_15_clean.pkl","rb"))
fn, area = geom.face_normals(v,t)
painted = lab>0; cut = lab==0
vn, ok = geom.vertex_normals(v, t, painted.astype(float))
q = np.array([-3.46, -9.64, -7.62])
qs = [np.array(x) for x in [(-3.46,-9.64,-7.62),(0.64,-9.55,-3.61),(13.27,-9.52,-8.08),(-10.78,-9.55,-14.91)]]
cen = v[t].mean(1)
for q in qs:
    # triángulo original más cercano
    d = np.linalg.norm(cen-q,axis=1); f0 = np.argmin(d)
    print("\nq",q,"nearest tri",f0,"lab",lab[f0],"normal",fn[f0].round(3),"area",round(area[f0],3))
    probe = mf.Manifold.cube([0.02,0.02,0.02],True).translate(q - 0.03*fn[f0])
    hits=[]
    for f in np.nonzero((lab==3) & (d<6))[0]:
        ids=t[f]; P=v[ids]; nv=vn[ids].copy(); nv[~ok[ids]]=fn[f]
        h=mf.Manifold.hull_points(np.vstack([P+0.02*nv, P-2.4*nv]))
        if (h ^ probe).volume()>0:
            hits.append(f)
            ang = np.degrees(np.arccos(np.clip(vn[ids]@fn[f],-1,1)))
            print("  covered by red tri",f,"area",round(area[f],4),"fn",fn[f].round(3),"vert-normal dev deg",ang.round(1),"verts",P.round(2).tolist())
    print("  n hits", len(hits))
