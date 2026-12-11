import numpy as np, sys, cv2
work, name, outpng = sys.argv[1], sys.argv[2], sys.argv[3]
views = sys.argv[4].split(",") if len(sys.argv) > 4 else ["front", "iso", "side"]
d = np.load(f"{work}/{name}.npz"); V = d["v"].astype(np.float64); F = d["f"].astype(np.int64)
def rot(az, el):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return Rx @ Rz
def render(az, el, H=900, pad=30):
    # cámara mira hacia +Y (vista frontal = desde -Y); proyección ortográfica
    P = V @ rot(az, el).T
    sx, sz, dep = P[:, 0], P[:, 2], P[:, 1]
    lo, hi = np.array([sx.min(), sz.min()]), np.array([sx.max(), sz.max()])
    sc = (H - 2 * pad) / (hi[1] - lo[1]); Wd = int((hi[0] - lo[0]) * sc + 2 * pad)
    u = (sx - lo[0]) * sc + pad; v = (hi[1] - sz) * sc + pad
    tri = F; U = u[tri]; Vv = v[tri]; D = dep[tri]
    n = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    # luz
    L1 = np.array([-0.45, -0.75, 0.5]); L1 /= np.linalg.norm(L1)
    L2 = np.array([0.6, -0.3, -0.2]); L2 /= np.linalg.norm(L2)
    view = np.array([0, -1, 0.0])
    h = L1 + (-view) * -1; h = (L1 - view); h /= np.linalg.norm(h)
    lam = 0.28 + 0.62 * np.clip(n @ L1, 0, 1) + 0.18 * np.clip(n @ L2, 0, 1) + 0.25 * np.clip(n @ h, 0, 1) ** 40
    zbuf = np.full(H * Wd, np.inf); cbuf = np.zeros(H * Wd)
    x0 = np.floor(U.min(1)).astype(int); x1 = np.ceil(U.max(1)).astype(int)
    y0 = np.floor(Vv.min(1)).astype(int); y1 = np.ceil(Vv.max(1)).astype(int)
    size = np.maximum(x1 - x0, y1 - y0) + 1
    S = 2
    allp, alld, allc = [], [], []
    while True:
        sel = np.where((size <= S) & (size > S // 2 if S > 2 else size <= S))[0]
        if len(sel):
            for chunk in np.array_split(sel, max(1, len(sel) * S * S // 4_000_000 + 1)):
                ox, oy = np.meshgrid(np.arange(S), np.arange(S)); ox = ox.ravel(); oy = oy.ravel()
                px = x0[chunk, None] + ox[None]; py = y0[chunk, None] + oy[None]
                cx, cy = px + 0.5, py + 0.5
                a, b, c = (U[chunk, 0], Vv[chunk, 0]), (U[chunk, 1], Vv[chunk, 1]), (U[chunk, 2], Vv[chunk, 2])
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                ok = np.abs(den) > 1e-12
                den = np.where(ok, den, 1)
                w0 = ((b[1] - c[1])[:, None] * (cx - c[0][:, None]) + (c[0] - b[0])[:, None] * (cy - c[1][:, None])) / den[:, None]
                w1 = ((c[1] - a[1])[:, None] * (cx - c[0][:, None]) + (a[0] - c[0])[:, None] * (cy - c[1][:, None])) / den[:, None]
                w2 = 1 - w0 - w1
                inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & ok[:, None] & (px >= 0) & (px < Wd) & (py >= 0) & (py < H)
                dd = w0 * D[chunk, 0, None] + w1 * D[chunk, 1, None] + w2 * D[chunk, 2, None]
                allp.append((py * Wd + px)[inside]); alld.append(dd[inside]); allc.append(np.broadcast_to(lam[chunk, None], inside.shape)[inside])
        if (size > S).sum() == 0: break
        S *= 2
    p = np.concatenate(allp); dd = np.concatenate(alld); cc = np.concatenate(allc)
    o = np.lexsort((dd, p)); p, dd, cc = p[o], dd[o], cc[o]
    first = np.r_[True, p[1:] != p[:-1]]
    img = np.ones(H * Wd); img[:] = 0
    mask = np.zeros(H * Wd, bool); mask[p[first]] = True
    img[p[first]] = cc[first]
    img = img.reshape(H, Wd); mask = mask.reshape(H, Wd)
    bg = np.array([70, 40, 12], float)  # azul oscuro BGR
    col = np.clip(img, 0, 1.1)[..., None] * np.array([238, 236, 236])[None, None]
    out = np.where(mask[..., None], np.clip(col, 0, 255), bg).astype(np.uint8)
    return out
VIEWS = {"front": (0, 0), "iso": (-35, 22), "side": (-90, 0), "back": (180, 0), "top": (0, 89.9)}
imgs = [render(*VIEWS[k]) for k in views]
Hm = max(i.shape[0] for i in imgs)
row = np.concatenate([np.pad(i, ((0, Hm - i.shape[0]), (10, 10), (0, 0)), constant_values=255) for i in imgs], 1)
cv2.imwrite(outpng, row)
print("ok", row.shape)
