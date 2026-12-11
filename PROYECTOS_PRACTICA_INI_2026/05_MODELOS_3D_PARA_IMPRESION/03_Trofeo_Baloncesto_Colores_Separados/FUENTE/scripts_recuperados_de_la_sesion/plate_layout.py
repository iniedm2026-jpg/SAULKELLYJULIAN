import sys, re
sys.path.insert(0, sys.argv[1])
import numpy as np, m3f
from lxml import etree
base = sys.argv[2]
NS={"m":"http://schemas.microsoft.com/3dmanufacturing/core/2015/02","p":"http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}
root = etree.parse(f"{base}/3D/3dmodel.model").getroot()
def mat(s):
    a=[float(x) for x in s.split()]
    M=np.eye(4); M[:3,:3]=np.array(a[:9]).reshape(3,3).T; M[:3,3]=a[9:12]; return M  # 3MF: fila = imagen de eje
cache={}
settings = etree.parse(f"{base}/Metadata/model_settings.config").getroot()
neg = {}
for ob in settings.iterfind("object"):
    for part in ob.iterfind("part"):
        neg[(ob.get("id"),part.get("id"))] = part.get("subtype")
names = {ob.get("id"): ob.find("metadata[@key='name']").get("value") for ob in settings.iterfind("object")}
items = {it.get("objectid"): mat(it.get("transform")) for it in root.find("m:build",NS)}
res={}
for ob in root.find("m:resources",NS).iterfind("m:object",NS):
    oid=ob.get("id"); W=items[oid]; pts=[]
    for c in ob.find("m:components",NS):
        path=c.get("{%s}path"%NS["p"]).lstrip("/"); cid=c.get("objectid")
        if neg.get((oid,cid))=="negative_part": continue
        if path not in cache: cache[path]=m3f.load_objects(f"{base}/{path}")
        v=cache[path][cid]["verts"]; C=mat(c.get("transform"))
        M=W@C; pts.append(v@M[:3,:3].T+M[:3,3])
    P=np.vstack(pts); res[oid]=P
    print(f"obj {oid:>3} {names[oid][:40]:40s} x[{P[:,0].min():7.1f},{P[:,0].max():7.1f}] y[{P[:,1].min():7.1f},{P[:,1].max():7.1f}] z[{P[:,2].min():6.2f},{P[:,2].max():6.2f}] H={P[:,2].max()-P[:,2].min():.1f}")
import pickle; pickle.dump(res, open("work/layout_pts.pkl","wb"))
