import sys, collections, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, cv2
import m3f, render
base = sys.argv[2]; outdir = sys.argv[3]
# (archivo, objectid malla, matriz de la parte, nombre)
def M(s):
    a = [float(x) for x in s.split()]
    m = np.eye(4); m[:3,:3] = np.array(a[:9]).reshape(3,3); m[:3,3] = a[9:12]
    return m
pieces = {
 'B (28)':     ('object_11','27', M('1 0 0 0 1 0 0 0 1 0 19.4932609 -56.1749887')),
 'A_B_B (18)': ('object_21','15', M('1 0 0 0 1 0 0 0 1 8.48250055 23.9759521 -7.55625296')),
 'A_B_A (8)':  ('object_20','3',  M('1 0 0 0 1 0 0 0 1 7.05564499 22.8164673 36.202415')),
 'A_A_A (26)': ('object_18','19', M('1 0 0 0 1 0 0 0 1 2.16247858 35.4943609 18.5060969')),
 'A_A_B (14)': ('object_19','9',  M('1 0 0 0 1 0 0 0 1 3.20030212 73.9914761 19.4296007')),
}
cache = {}
allv=[]; allt=[]; alll=[]; off=0
for name,(f,oid,mat) in pieces.items():
    if f not in cache: cache[f] = m3f.load_objects(f"{base}/3D/Objects/{f}.model")
    o = cache[f][oid]
    v = o['verts'] @ mat[:3,:3].T + mat[:3,3]
    lab = []
    for s in o['paint']:
        n = m3f.decode(s)
        if n is None: lab.append(0); continue
        ls = m3f.leaf_states(n)
        lab.append(collections.Counter(ls).most_common(1)[0][0])
    lab = np.array(lab)
    pickle.dump((v, o['tris'], lab), open(f"{outdir}/{name.split()[0]}.pkl","wb"))
    print(name, 'bbox', np.round(v.min(0),1), np.round(v.max(0),1))
    allv.append(v); allt.append(o['tris']+off); alll.append(lab); off+=len(v)
V=np.vstack(allv); T=np.vstack(allt); L=np.concatenate(alll)
c = (V.min(0)+V.max(0))/2
imgs=[render.render(V-c,T,L,azim=a,elev=e,size=700) for a,e in [(-90,10),(0,10),(90,10),(180,10),(-60,40),(-90,-60)]]
cv2.imwrite(f"{outdir}/assembled.png", render.grid(imgs,3))
