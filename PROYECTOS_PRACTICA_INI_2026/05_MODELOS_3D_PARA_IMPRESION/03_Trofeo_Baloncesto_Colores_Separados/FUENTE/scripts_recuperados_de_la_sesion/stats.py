import sys, collections
sys.path.insert(0, sys.argv[1])
import numpy as np
import m3f
base = sys.argv[2]
for f in ["object_7","object_11","object_18","object_19","object_20","object_21"]:
    objs = m3f.load_objects(f"{base}/3D/Objects/{f}.model")
    for oid, o in objs.items():
        v, t, p = o["verts"], o["tris"], o["paint"]
        cnt = collections.Counter()
        split = 0
        uniq = collections.Counter(p)
        area = m3f.tri_area(v, t)
        area_by = collections.Counter()
        for i, s in enumerate(p):
            n = m3f.decode(s)
            if n is None:
                cnt[0]+=1; area_by[0]+=area[i]; continue
            if n.split_sides: split += 1
            ls = m3f.leaf_states(n)
            for st in set(ls): cnt[st]+=1
            if len(set(ls))==1: area_by[ls[0]]+=area[i]
            else: area_by['mixed']+=area[i]
        bb = v.min(0), v.max(0)
        print(f"{f} obj{oid}: V={len(v)} T={len(t)} split={split} states={dict(cnt)} area={ {k:round(a,1) for k,a in area_by.items()} } bbox={np.round(bb[0],2)}..{np.round(bb[1],2)} uniq_strings={len(uniq)} top={uniq.most_common(6)}")
