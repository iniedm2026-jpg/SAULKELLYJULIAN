"""Renderizador simple (painter's algorithm con OpenCV) para inspeccionar mallas coloreadas."""
import numpy as np
import cv2

PALETTE = {
    0: (160, 160, 160),  # sin pintar -> gris
    1: (10, 41, 137),    # azul
    2: (245, 245, 245),  # blanco
    3: (193, 46, 31),    # rojo
    4: (255, 106, 19),   # naranja
    9: (0, 200, 0),      # mixto / marcador
}


def look_rot(azim_deg, elev_deg):
    a = np.radians(azim_deg)
    e = np.radians(elev_deg)
    # cámara mirando hacia el origen desde (azim, elev); z arriba
    fwd = -np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    up = np.array([0, 0, 1.0])
    right = np.cross(fwd, up)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0, 0])
    right /= np.linalg.norm(right)
    up2 = np.cross(right, fwd)
    return np.stack([right, up2, -fwd])  # filas: x pantalla, y pantalla, z hacia cámara


def render(verts, tris, labels, azim=30, elev=25, size=900, palette=PALETTE, bg=(255, 255, 255), edges=False):
    R = look_rot(azim, elev)
    P = verts @ R.T
    tri = P[tris]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nn = np.linalg.norm(n, axis=1) + 1e-12
    n = n / nn[:, None]
    visible = n[:, 2] > 0
    light = np.array([0.3, 0.5, 0.81])
    light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(n @ light, 0, 1)
    mn = P[:, :2].min(0)
    mx = P[:, :2].max(0)
    span = (mx - mn).max()
    scale = (size * 0.9) / span
    off = (size - (mx - mn) * scale) / 2
    xy = (tri[:, :, :2] - mn) * scale + off
    xy[:, :, 1] = size - xy[:, :, 1]
    img = np.full((size, size, 3), bg, dtype=np.uint8)
    depth = tri[:, :, 2].mean(1)
    order = np.argsort(depth)
    pts = np.round(xy * 16).astype(np.int32)
    for i in order:
        if not visible[i]:
            continue
        c = np.array(palette.get(int(labels[i]), (0, 255, 0)), dtype=np.float64) * shade[i]
        col = tuple(int(x) for x in c[::-1])  # BGR
        cv2.fillConvexPoly(img, pts[i], col, lineType=cv2.LINE_AA, shift=4)
        if edges:
            cv2.polylines(img, [pts[i]], True, (0, 0, 0), 1, cv2.LINE_AA, shift=4)
    return img


def grid(imgs, cols=3):
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    out = np.full((rows * h, cols * w, 3), 255, dtype=np.uint8)
    for k, im in enumerate(imgs):
        r, c = divmod(k, cols)
        out[r * h:(r + 1) * h, c * w:(c + 1) * w] = im
    return out
