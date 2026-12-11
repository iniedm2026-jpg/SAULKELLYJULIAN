import sys, pickle
sys.path.insert(0, sys.argv[1])
import numpy as np, manifold3d as mf, geom
sp = pickle.load(open(sys.argv[2],"rb"))
out = {}
for k,(v,t) in sp.items():
    m = geom.to_mf(v,t)
    cc = m.decompose(); main = max(cc, key=lambda x: x.volume())
    print(k, "comps", len(cc), "vol all", round(m.volume(),5), "main", round(main.volume(),5), "status", main.status(), "genus", main.genus(), "tris", main.num_tri())
    out[k] = geom.from_mf(main)
pickle.dump(out, open(sys.argv[3],"wb"))
