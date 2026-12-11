# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Genera el proyecto 3MF de una pieza: geometria original + pintura + colocacion registrada.
import sys, os, json, re, time
import numpy as np, cv2
sys.path.insert(0, 'scripts')
from stlio import read_stl
from paint import paint_faces
from write3mf import write_project

BED = (340.0, 320.0)       # H2S (perfil detectado en el Bambu Studio del usuario; pendiente de confirmacion)
Z_LIFT = 24.39             # traslacion vertical comun: base Z=-24.39 -> 0


def load_piece(name):
    tri, _, raw = read_stl('stl/%s.stl' % name)
    v = raw.reshape(-1, 3)                       # float32 exactos del STL
    u, inv = np.unique(v, axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    return u.astype(np.float32), F


def best_rotation(V):
    hull = cv2.convexHull(V[:, :2].astype(np.float32)).reshape(-1, 2).astype(float)
    best = None
    for th in np.arange(0, 180, 0.5):
        t = np.radians(th)
        R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        q = hull @ R.T
        w, h = q.max(0) - q.min(0)
        m = min(BED[0] - w, BED[1] - h)
        if best is None or m > best[0] + 1e-9:
            best = (m, th, w, h)
    return best


def placement(V, theta_deg):
    """Rz(theta) alrededor del centro del rectangulo envolvente rotado, centrado en el plato, base en Z=0."""
    t = np.radians(theta_deg)
    R = np.eye(4); R[0, 0] = np.cos(t); R[0, 1] = -np.sin(t); R[1, 0] = np.sin(t); R[1, 1] = np.cos(t)
    q = (R[:3, :3] @ V.astype(float).T).T
    c = (q.min(0) + q.max(0)) / 2
    T = np.eye(4); T[0, 3] = BED[0] / 2 - c[0]; T[1, 3] = BED[1] / 2 - c[1]; T[2, 3] = Z_LIFT
    return T @ R


def build(name, out_path, overrides=None):
    t0 = time.time()
    V, F = load_piece(name)
    paint, nref = paint_faces(V.astype(np.float64), F)
    m, th, w, h = best_rotation(V)
    M = placement(V, th)
    A = np.eye(4); A[2, 3] = Z_LIFT              # transformacion de ensamblaje (posicion original)
    from colormodel import RED_BANDS
    import os
    rng = [(a, b, 2, 0.2) for a, b in RED_BANDS]
    write_project(out_path, [dict(name=name, V=V, F=F, paint=paint, M=M, A=A)],
                  settings_overrides=overrides, title=name, ranges=rng, range_id_mode=os.environ.get('RANGE_ID', 'cid'))
    info = dict(name=name, faces=int(len(F)), verts=int(len(V)), refined_faces=nref,
                painted_faces=int(sum(1 for p in paint if p)), rot_deg=float(th), fit_w=float(w), fit_h=float(h),
                fit_margin=float(m), fits=bool(m >= 0), M=M.tolist(), seconds=round(time.time() - t0, 1))
    return info


if __name__ == '__main__':
    name = sys.argv[1]; out = sys.argv[2]
    ov = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
    print(json.dumps(build(name, out, ov)))
