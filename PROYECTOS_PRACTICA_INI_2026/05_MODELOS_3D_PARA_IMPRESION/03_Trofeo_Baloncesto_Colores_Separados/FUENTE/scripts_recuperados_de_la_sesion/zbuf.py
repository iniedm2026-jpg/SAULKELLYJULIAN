"""Renderizador con z-buffer (numpy) para visibilidad correcta."""
import numpy as np
from render import look_rot, PALETTE


def render_z(verts, tris, labels, azim=30, elev=25, size=700, ss=2, palette=PALETTE, bg=(255, 255, 255), center=None, span=None):
    S = size * ss
    R = look_rot(azim, elev)
    P = verts @ R.T
    tri = P[tris]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nn = np.linalg.norm(n, axis=1) + 1e-300
    n = n / nn[:, None]
    light = np.array([0.3, 0.5, 0.81]); light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(n @ light, 0, 1)
    shade = np.where(n[:, 2] < 0, 0.25, shade)  # caras traseras oscuras (no deberían verse)
    mn = P[:, :2].min(0); mx = P[:, :2].max(0)
    if span is None:
        span = (mx - mn).max()
    if center is None:
        center = (mn + mx) / 2
    scale = (S * 0.9) / span
    xy = (tri[:, :, :2] - center) * scale + S / 2
    xy[:, :, 1] = S - xy[:, :, 1]
    z = tri[:, :, 2]
    img = np.zeros((S, S, 3), np.float64); img[:] = bg
    zb = np.full((S, S), -np.inf)
    cols = np.array([palette.get(int(l), (0, 255, 0)) for l in labels], np.float64) * shade[:, None]
    x0 = np.clip(np.floor(xy[:, :, 0].min(1)).astype(int), 0, S - 1)
    x1 = np.clip(np.ceil(xy[:, :, 0].max(1)).astype(int), 0, S - 1)
    y0 = np.clip(np.floor(xy[:, :, 1].min(1)).astype(int), 0, S - 1)
    y1 = np.clip(np.ceil(xy[:, :, 1].max(1)).astype(int), 0, S - 1)
    for i in range(len(tris)):
        if x1[i] < x0[i] or y1[i] < y0[i]:
            continue
        (ax, ay), (bx, by), (cx, cy) = xy[i]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0[i], x1[i] + 1) + 0.5, np.arange(y0[i], y1[i] + 1) + 0.5)
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        if not inside.any():
            continue
        zz = w0 * z[i, 0] + w1 * z[i, 1] + w2 * z[i, 2]
        sub = zb[y0[i]:y1[i] + 1, x0[i]:x1[i] + 1]
        upd = inside & (zz > sub)
        if upd.any():
            sub[upd] = zz[upd]
            img[y0[i]:y1[i] + 1, x0[i]:x1[i] + 1][upd] = cols[i]
    img = img.reshape(size, ss, size, ss, 3).mean((1, 3))
    return img.astype(np.uint8)[:, :, ::-1]  # BGR para cv2
