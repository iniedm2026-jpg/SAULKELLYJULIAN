"""Verifica que el color visible de cada punto de la superficie original coincida con la parte que lo contiene.
Muestra puntos uniformes en la superficie original y, para cada parte, comprueba con ray-cast
si la superficie de esa parte pasa por ese punto."""
import collections
import numpy as np
import manifold3d as mf
import geom


def sample_surface(v, t, n_samples, seed=0):
    rng = np.random.default_rng(seed)
    _, area = geom.face_normals(v, t)
    p = area / area.sum()
    f = rng.choice(len(t), size=n_samples, p=p)
    r1 = np.sqrt(rng.random(n_samples))
    r2 = rng.random(n_samples)
    A, B, C = v[t[f, 0]], v[t[f, 1]], v[t[f, 2]]
    pts = (1 - r1)[:, None] * A + (r1 * (1 - r2))[:, None] * B + (r1 * r2)[:, None] * C
    return f, pts, area.sum()


def verify(v, t, labels, parts, n_samples=40000, tol=0.004, seed=0):
    """parts: dict nombre -> (manifold, etiqueta_color)"""
    fn, _ = geom.face_normals(v, t)
    f, pts, total = sample_surface(v, t, n_samples, seed)
    owner = np.full(len(pts), -1)
    names = list(parts.keys())
    for k, nm in enumerate(names):
        m, _ = parts[nm]
        for i, (q, n) in enumerate(zip(pts, fn[f])):
            hits = m.ray_cast(q - tol * n, q + tol * n)
            if hits:
                if owner[i] == -1:
                    owner[i] = k
                else:
                    owner[i] = -2  # ambiguo (frontera)
    part_lab = np.array([parts[nm][1] for nm in names])
    got = np.where(owner >= 0, part_lab[np.clip(owner, 0, None)], -1)
    exp = labels[f]
    conf = collections.Counter(zip(exp.tolist(), got.tolist()))
    w = total / n_samples
    return conf, w, pts, exp, got
