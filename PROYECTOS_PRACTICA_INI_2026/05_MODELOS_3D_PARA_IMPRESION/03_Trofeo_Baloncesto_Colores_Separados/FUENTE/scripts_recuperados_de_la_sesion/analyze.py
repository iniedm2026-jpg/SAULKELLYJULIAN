import sys, pickle, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import manifold3d as mf

def fit_sphere(P):
    A = np.c_[2*P, np.ones(len(P))]
    b = (P**2).sum(1)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    c = x[:3]; r = np.sqrt(x[3] + c@c)
    d = np.linalg.norm(P-c,axis=1)-r
    return c, r, d

def components(t, nv):
    parent = np.arange(nv)
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for a,b,c in t:
        ra,rb,rc=find(a),find(b),find(c)
        parent[rb]=ra; parent[find(rc)]=ra
    roots = np.array([find(i) for i in range(nv)])
    return roots

for name in ['B','A_B_B','A_B_A','A_A_A','A_A_B']:
    v,t,l = pickle.load(open(f"renders/{name}.pkl","rb"))
    roots = components(t, len(v))
    tri_root = roots[t[:,0]]
    comps = collections.Counter(tri_root)
    # manifold check
    try:
        m = mf.Manifold(mf.Mesh(vert_properties=v.astype(np.float32), tri_verts=t.astype(np.uint32)))
        st = m.status(); vol = m.volume(); gen = m.genus()
    except Exception as e:
        st, vol, gen = str(e), None, None
    print(f"{name}: comps={len(comps)} sizes={[ (n, dict(collections.Counter(l[tri_root==r]))) for r,n in comps.most_common(8)]} manifold={st} vol={vol} genus={gen}")
    for col in (4,):
        P = v[np.unique(t[l==col])]
        if len(P) > 100:
            c, r, d = fit_sphere(P)
            print(f"   sphere fit col{col}: c={np.round(c,3)} r={r:.3f} resid mean={np.abs(d).mean():.3f} p95={np.percentile(np.abs(d),95):.3f} max={np.abs(d).max():.3f}")
