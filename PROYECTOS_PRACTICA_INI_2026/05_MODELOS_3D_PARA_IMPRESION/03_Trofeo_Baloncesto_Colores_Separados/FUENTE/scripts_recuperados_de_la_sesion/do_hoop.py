import sys, time, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, m3f, geom
t0=time.time()
o = m3f.load_objects("orig/3D/Objects/object_18.model")['19']
v,t = o['verts'], o['tris']
lab = geom.labels_from_paint(o['paint'])
print("labels", np.unique(lab, return_counts=True), time.time()-t0)
fn, area = geom.face_normals(v,t)
P = v[np.unique(t[lab==4])]
c, r = geom.fit_sphere(P)
d = np.linalg.norm(v-c,axis=1)-r
print("sphere c", c, "r", r)
# distribución de distancia de vértices naranja
dor = d[np.unique(t[lab==4])]
print("orange vert d: pcts", np.percentile(dor,[0,1,50,99,99.9,100]).round(4))
# naranja fuera de la esfera
for thr in (0.005,0.01,0.02,0.05):
    print(f"  orange verts with d>{thr}:", (dor>thr).sum())
# triángulos blancos cuyo centroide está dentro de la esfera (se volverían naranja)
cen = v[t].mean(1); dc = np.linalg.norm(cen-c,axis=1)-r
for thr in (0.0,-0.02,-0.05,-0.2):
    m=(lab==2)&(dc<thr); print(f"  white tris centroid d<{thr}: n={m.sum()} area={area[m].sum():.3f}")
m=(lab==4)&(dc>0.03); print("  orange tris centroid d>0.03:", m.sum(), area[m].sum().round(3))
pickle.dump((c,r), open("work/hoop_sphere.pkl","wb"))
