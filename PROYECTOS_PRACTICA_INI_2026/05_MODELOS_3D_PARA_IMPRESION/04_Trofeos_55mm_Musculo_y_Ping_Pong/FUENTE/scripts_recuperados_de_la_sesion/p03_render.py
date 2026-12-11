"""Render ortografico a color de varias piezas (z-buffer en numpy). Uso: p03_render.py work out.png vista1,vista2 pieza:#RRGGBB ..."""
import numpy as np, sys, cv2

work, outpng, views = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
specs = [a.split(":") for a in sys.argv[4:]]
V_all, F_all, C_all = [], [], []
off = 0
for name, hexc in specs:
    d = np.load(f"{work}/pp_{name}.npz")
    V, F = d["v"].astype(np.float64), d["f"].astype(np.int64)
    rgb = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)], float)
    V_all.append(V); F_all.append(F + off); C_all.append(np.repeat(rgb[None], len(F), 0)); off += len(V)
V = np.concatenate(V_all); F = np.concatenate(F_all); COL = np.concatenate(C_all)


def rot(az, el):
    a, e = np.radians(az), np.radians(el)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return Rx @ Rz


def render(az, el, H=1000, pad=30, bg=(232, 230, 226)):
    R = rot(az, el); P = V @ R.T
    sx, sz, dep = P[:, 0], P[:, 2], P[:, 1]
    lo, hi = np.array([sx.min(), sz.min()]), np.array([sx.max(), sz.max()])
    sc = (H - 2 * pad) / (hi[1] - lo[1]); Wd = int((hi[0] - lo[0]) * sc + 2 * pad)
    u = (sx - lo[0]) * sc + pad; v = (hi[1] - sz) * sc + pad
    U, Vv, D = u[F], v[F], dep[F]
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    L1 = np.array([-0.5, -0.8, 0.6]); L1 /= np.linalg.norm(L1)
    L2 = np.array([0.7, -0.3, 0.1]); L2 /= np.linalg.norm(L2)
    hv = L1 + np.array([0, -1.0, 0]); hv /= np.linalg.norm(hv)
    diff = 0.32 + 0.62 * np.clip(n @ L1, 0, 1) + 0.22 * np.clip(n @ L2, 0, 1)
    spec = 0.22 * np.clip(n @ hv, 0, 1) ** 30
    shade = np.clip(COL / 255.0 * diff[:, None] + spec[:, None], 0, 1)
    x0 = np.floor(U.min(1)).astype(int); y0 = np.floor(Vv.min(1)).astype(int)
    size = np.maximum(np.ceil(U.max(1)).astype(int) - x0, np.ceil(Vv.max(1)).astype(int) - y0) + 1
    allp, alld, alli = [], [], []
    S, lo_s = 2, 0
    while True:
        sel = np.where((size <= S) & (size > lo_s))[0]
        for chunk in np.array_split(sel, max(1, len(sel) * S * S // 3_000_000 + 1)) if len(sel) else []:
            ox, oy = np.meshgrid(np.arange(S), np.arange(S)); ox = ox.ravel(); oy = oy.ravel()
            px = x0[chunk, None] + ox[None]; py = y0[chunk, None] + oy[None]
            cx, cy = px + 0.5, py + 0.5
            ax_, ay_ = U[chunk, 0][:, None], Vv[chunk, 0][:, None]
            bx_, by_ = U[chunk, 1][:, None], Vv[chunk, 1][:, None]
            cx_, cy_ = U[chunk, 2][:, None], Vv[chunk, 2][:, None]
            den = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
            ok = np.abs(den) > 1e-12; den = np.where(ok, den, 1)
            w0 = ((by_ - cy_) * (cx - cx_) + (cx_ - bx_) * (cy - cy_)) / den
            w1 = ((cy_ - ay_) * (cx - cx_) + (ax_ - cx_) * (cy - cy_)) / den
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & ok & (px >= 0) & (px < Wd) & (py >= 0) & (py < H)
            dd = w0 * D[chunk, 0, None] + w1 * D[chunk, 1, None] + w2 * D[chunk, 2, None]
            allp.append((py * Wd + px)[ins]); alld.append(dd[ins]); alli.append(np.broadcast_to(chunk[:, None], ins.shape)[ins])
        if (size > S).sum() == 0: break
        lo_s = S; S *= 2
    p = np.concatenate(allp); dd = np.concatenate(alld); ii = np.concatenate(alli)
    o = np.lexsort((dd, p)); p, ii = p[o], ii[o]
    first = np.r_[True, p[1:] != p[:-1]]
    img = np.empty((H * Wd, 3)); img[:] = np.array(bg)[::-1] / 255.0
    img[p[first]] = shade[ii[first]][:, ::-1]
    return (img.reshape(H, Wd, 3) * 255).astype(np.uint8)


VIEWS = {"front": (0, 0), "iso": (-32, 18), "isoL": (35, 15), "side": (-90, 0), "back": (180, 0), "top": (0, 89.9), "low": (-20, 5)}
imgs = [render(*VIEWS[k]) for k in views]
Hm = max(i.shape[0] for i in imgs)
row = np.concatenate([np.pad(i, ((0, Hm - i.shape[0]), (8, 8), (0, 0)), constant_values=255) for i in imgs], 1)
cv2.imwrite(outpng, row)
print("ok", row.shape)
