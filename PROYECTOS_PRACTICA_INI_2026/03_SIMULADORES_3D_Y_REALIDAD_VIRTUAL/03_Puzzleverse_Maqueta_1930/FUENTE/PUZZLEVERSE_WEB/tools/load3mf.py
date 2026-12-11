import re, sys, zipfile, numpy as np

V_RE = re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"')
T_RE = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"')


def parse_mesh(data):
    v = np.array(V_RE.findall(data), dtype=np.float64)
    t = np.array(T_RE.findall(data), dtype=np.int64)
    return v, t


def load(path):
    z = zipfile.ZipFile(path)
    main = z.read('3D/3dmodel.model').decode('utf-8')
    # object id -> (path, component transform)
    comps = {}
    for m in re.finditer(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)" objectid="\d+"[^>]*transform="([^"]+)"', main):
        comps[m.group(1)] = (m.group(2).lstrip('/'), m.group(3))
    names = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"',
                            z.read('Metadata/model_settings.config').decode('utf-8')))
    build = re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', main)

    def mat(s):
        a = np.array(s.split(), dtype=np.float64).reshape(4, 3)
        M = np.eye(4)
        M[:3, :3] = a[:3].T
        M[:3, 3] = a[3]
        return M

    parts = []
    for oid, tr in build:
        p, ctr = comps[oid]
        v, t = parse_mesh(z.read(p))
        M = mat(tr) @ mat(ctr)
        v = v @ M[:3, :3].T + M[:3, 3]
        parts.append((names.get(oid, oid), v, t))
    return parts
