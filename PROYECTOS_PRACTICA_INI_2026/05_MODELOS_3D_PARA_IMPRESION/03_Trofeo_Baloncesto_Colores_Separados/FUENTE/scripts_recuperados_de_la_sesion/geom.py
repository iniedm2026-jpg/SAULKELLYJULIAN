"""Operaciones geométricas para separar por color (manifold3d)."""
import collections
import numpy as np
import manifold3d as mf
import m3f


def labels_from_paint(paint):
    lab = np.zeros(len(paint), dtype=np.int64)
    for i, s in enumerate(paint):
        n = m3f.decode(s)
        if n is None:
            lab[i] = 0
        else:
            lab[i] = collections.Counter(m3f.leaf_states(n)).most_common(1)[0][0]
    return lab


def face_normals(v, t):
    tri = v[t]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a = np.linalg.norm(n, axis=1)
    return n / (a[:, None] + 1e-300), 0.5 * a


def edge_adjacency(t):
    """Devuelve lista de pares (tri_i, tri_j, longitud_arista_idx) para aristas compartidas."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    fid = np.concatenate([np.arange(len(t))] * 3)
    es = np.sort(e, axis=1)
    key = es[:, 0] * (int(es.max()) + 1) + es[:, 1]
    order = np.argsort(key, kind="stable")
    k = key[order]
    same = np.nonzero(k[1:] == k[:-1])[0]
    a = fid[order][same]
    b = fid[order][same + 1]
    edges = es[order][same]
    return a, b, edges


def cleanup_labels(v, t, lab, min_area, protect=(0,), max_iter=20):
    """Reasigna islas pequeñas de color (ruido) al color vecino dominante.
    'protect': etiquetas que no participan (p.ej. 0 = caras de corte sin pintar)."""
    lab = lab.copy()
    _, area = face_normals(v, t)
    a, b, edges = edge_adjacency(t)
    elen = np.linalg.norm(v[edges[:, 0]] - v[edges[:, 1]], axis=1)
    nT = len(t)
    for it in range(max_iter):
        # componentes conexas de mismo color
        parent = np.arange(nT)

        def find(x):
            root = x
            while parent[root] != root:
                root = parent[root]
            while parent[x] != root:
                parent[x], x = root, parent[x]
            return root

        same = lab[a] == lab[b]
        for i, j in zip(a[same], b[same]):
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[rj] = ri
        roots = np.array([find(i) for i in range(nT)])
        comp_area = collections.defaultdict(float)
        for r, ar in zip(roots, area):
            comp_area[r] += ar
        small = {r for r, ar in comp_area.items() if ar < min_area}
        changed = 0
        # longitud de frontera con cada color vecino por componente
        border = collections.defaultdict(lambda: collections.Counter())
        diff = ~same
        for i, j, L in zip(a[diff], b[diff], elen[diff]):
            ri, rj = roots[i], roots[j]
            if ri in small and lab[j] not in protect:
                border[ri][lab[j]] += L
            if rj in small and lab[i] not in protect:
                border[rj][lab[i]] += L
        newlab = lab.copy()
        for r in small:
            if not border[r]:
                continue
            memb = roots == r
            if lab[memb][0] in protect:
                continue
            best = border[r].most_common(1)[0][0]
            if best != lab[memb][0]:
                newlab[memb] = best
                changed += 1
        lab = newlab
        if changed == 0:
            break
    return lab


def to_mf(v, t):
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(v, dtype=np.float32), tri_verts=np.asarray(t, dtype=np.uint32)))
    if m.status() != mf.Error.NoError:
        raise RuntimeError(f"malla no manifold: {m.status()}")
    return m


def from_mf(m):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    t = np.asarray(mesh.tri_verts, dtype=np.int64)
    return v, t


def vertex_normals(v, t, face_mask):
    """Normales de vértice ponderadas por ángulo usando solo las caras face_mask."""
    fn, _ = face_normals(v, t)
    vn = np.zeros_like(v)
    tri = v[t]
    for k in range(3):
        p0 = tri[:, k]
        p1 = tri[:, (k + 1) % 3]
        p2 = tri[:, (k + 2) % 3]
        e1 = p1 - p0
        e2 = p2 - p0
        cosang = (e1 * e2).sum(1) / (np.linalg.norm(e1, axis=1) * np.linalg.norm(e2, axis=1) + 1e-300)
        ang = np.arccos(np.clip(cosang, -1, 1))
        w = (ang * face_mask)[:, None] * fn
        np.add.at(vn, t[:, k], w)
    nrm = np.linalg.norm(vn, axis=1)
    ok = nrm > 1e-12
    vn[ok] /= nrm[ok][:, None]
    return vn, ok


def thicken_patch(v, t, patch_mask, painted_mask, cut_mask, depth, eps_out=0.02, eps_cut=0.05):
    """Unión de prismas convexos: cada triángulo del parche se extruye hacia adentro 'depth' mm
    siguiendo normales de vértice (calculadas con caras pintadas), y 'eps_out' hacia afuera.
    Los vértices que tocan caras de corte (sin pintar) se desplazan 'eps_cut' a través del plano de corte
    para evitar caras coplanares."""
    vn, ok = vertex_normals(v, t, painted_mask.astype(float))
    cn, okc = vertex_normals(v, t, cut_mask.astype(float))
    touches_cut = np.zeros(len(v), bool)
    touches_cut[np.unique(t[cut_mask])] = True
    shift = np.where(touches_cut[:, None] & okc[:, None], cn * eps_cut, 0.0)
    fn, area = face_normals(v, t)
    prisms = []
    for f in np.nonzero(patch_mask)[0]:
        if area[f] < 1e-9:
            continue
        ids = t[f]
        nv = vn[ids]
        bad = ~ok[ids]
        nv[bad] = fn[f]
        # evita normales de vértice muy desviadas de la normal de la cara
        P = v[ids]
        outer = P + eps_out * nv + shift[ids]
        inner = P - depth * nv + shift[ids]
        h = mf.Manifold.hull_points(np.vstack([outer, inner]))
        if not h.is_empty():
            prisms.append(h)
    return mf.Manifold.batch_boolean(prisms, mf.OpType.Add), len(prisms)


def fit_sphere(P):
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    c = x[:3]
    r = np.sqrt(x[3] + c @ c)
    return c, r


def thicken_patch_face(v, t, patch_mask, cut_mask, depth, eps_out=0.02, eps_cut=0.05):
    """Unión de prismas RECTOS (normal de cara) - convexos y sin abultamiento.
    Vértices en contacto con caras de corte se desplazan eps_cut a través del plano de corte."""
    cn, okc = vertex_normals(v, t, cut_mask.astype(float))
    touches_cut = np.zeros(len(v), bool)
    if cut_mask.any():
        touches_cut[np.unique(t[cut_mask])] = True
    shift = np.where((touches_cut & okc)[:, None], cn * eps_cut, 0.0)
    fn, area = face_normals(v, t)
    prisms = []
    for f in np.nonzero(patch_mask)[0]:
        if area[f] < 1e-7:
            continue
        ids = t[f]
        P = v[ids] + shift[ids]
        n = fn[f]
        h = mf.Manifold.hull_points(np.vstack([P + eps_out * n, P - depth * n]))
        if not h.is_empty():
            prisms.append(h)
    return mf.Manifold.batch_boolean(prisms, mf.OpType.Add), len(prisms)


def planar_regions(v, t, mask, ang_tol_deg=3.0, min_area=1e-6):
    """Agrupa triángulos (mask) conectados y casi coplanares (respecto a la normal semilla)."""
    from collections import deque, defaultdict
    fn, area = face_normals(v, t)
    a, b, _ = edge_adjacency(t)
    nb = defaultdict(list)
    for i, j in zip(a, b):
        if mask[i] and mask[j]:
            nb[i].append(j)
            nb[j].append(i)
    reg = np.full(len(t), -1)
    ct = np.cos(np.radians(ang_tol_deg))
    idx = np.nonzero(mask & (area >= min_area))[0]
    idx = idx[np.argsort(-area[idx])]
    r = 0
    for s in idx:
        if reg[s] >= 0:
            continue
        n0 = fn[s]
        reg[s] = r
        q = deque([s])
        while q:
            k = q.popleft()
            for j in nb[k]:
                if reg[j] < 0 and area[j] >= min_area and fn[j] @ n0 >= ct:
                    reg[j] = r
                    q.append(j)
        r += 1
    return reg, r


def thicken_patch_regions(v, t, patch_mask, cut_mask, depth, eps_out=0.02, eps_cut=0.05, ang_tol_deg=3.0):
    """Prismas rectos exactos por región plana: cada región coplanar se proyecta a 2D, se une y se extruye
    'depth' hacia adentro (y eps_out hacia afuera) a lo largo de la normal media de la región."""
    cn, okc = vertex_normals(v, t, cut_mask.astype(float))
    touches_cut = np.zeros(len(v), bool)
    if cut_mask.any():
        touches_cut[np.unique(t[cut_mask])] = True
    vs = v + np.where((touches_cut & okc)[:, None], cn * eps_cut, 0.0)
    fn, area = face_normals(v, t)
    reg, nreg = planar_regions(v, t, patch_mask, ang_tol_deg)
    prisms = []
    skipped = 0
    for r in range(nreg):
        fs = np.nonzero(reg == r)[0]
        n = (fn[fs] * area[fs][:, None]).sum(0)
        n /= np.linalg.norm(n)
        u = np.cross(n, [1.0, 0, 0]) if abs(n[0]) < 0.9 else np.cross(n, [0, 1.0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        P = vs[t[fs]]  # (k,3,3)
        uv = np.stack([P @ u, P @ w], axis=-1)  # (k,3,2)
        h = P @ n
        contours = []
        for tri2 in uv:
            # orientación CCW en el plano (u,w) con normal n
            cross = (tri2[1, 0] - tri2[0, 0]) * (tri2[2, 1] - tri2[0, 1]) - (tri2[1, 1] - tri2[0, 1]) * (tri2[2, 0] - tri2[0, 0])
            if abs(cross) < 1e-12:
                continue
            contours.append(tri2 if cross > 0 else tri2[::-1])
        if not contours:
            skipped += 1
            continue
        cs = mf.CrossSection(contours, mf.FillRule.Positive)
        if cs.is_empty():
            skipped += 1
            continue
        h0 = h.min() - depth
        H = (h.max() + eps_out) - h0
        pr = mf.Manifold.extrude(cs, H)
        M = np.column_stack([u, w, n, h0 * n])
        prisms.append(pr.transform(M))
    T = mf.Manifold.batch_boolean(prisms, mf.OpType.Add)
    return T, nreg, skipped
