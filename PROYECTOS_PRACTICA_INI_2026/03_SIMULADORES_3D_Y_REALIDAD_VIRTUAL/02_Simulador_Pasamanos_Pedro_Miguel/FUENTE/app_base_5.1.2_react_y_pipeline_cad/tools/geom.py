# -*- coding: utf-8 -*-
"""geom.py - utilidades geometricas sobre las mallas originales exportadas (coordenadas Inventor, cm)."""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, '02_cad_export')
META = os.path.join(ROOT, '03_metadata')


class Model(object):
    def __init__(self):
        self.tree = json.load(open(os.path.join(META, 'assembly_tree.json'), encoding='utf-8'))
        self.meshes = {m['id']: m for m in json.load(open(os.path.join(EXPORT, 'meshes.json')))}
        self.index = {}
        self._cache = {}

        def walk(ns):
            for n in ns:
                self.index[n['key']] = n
                walk(n['children'])
        walk(self.tree['components'])

    def mesh(self, mid):
        if mid not in self._cache:
            info = self.meshes[mid]
            nv = info['vertices']
            raw = np.fromfile(os.path.join(EXPORT, info['file']), dtype=np.uint8)
            pos = np.frombuffer(raw[:nv * 12].tobytes(), dtype=np.float32).reshape(nv, 3).astype(np.float64)
            nor = np.frombuffer(raw[nv * 12:nv * 24].tobytes(), dtype=np.float32).reshape(nv, 3).astype(np.float64)
            idx = np.frombuffer(raw[nv * 24:].tobytes(), dtype=np.uint32).reshape(-1, 3)
            self._cache[mid] = (pos, nor, idx)
        return self._cache[mid]

    def is_workplane(self, mid):
        m = self.meshes[mid]
        ext = np.array(m['bboxMax']) - np.array(m['bboxMin'])
        return m['triangles'] <= 2 and (ext < 1e-6).sum() >= 1

    def leaves(self, key):
        n = self.index[key]
        out = []

        def rec(x):
            if x.get('draws'):
                out.append(x)
            for c in x['children']:
                rec(c)
        rec(n)
        return out

    def world_geometry(self, key, with_normals=False):
        """Vertices (y normales) en coordenadas mundo de Inventor (cm) de una ocurrencia (incluye hijos)."""
        P, N, F = [], [], []
        off = 0
        for leaf in self.leaves(key):
            W = np.array(leaf['transform'])
            for d in leaf['draws']:
                if self.is_workplane(d['mesh']):
                    continue
                pos, nor, idx = self.mesh(d['mesh'])
                T = W @ np.array(d['local']) if d.get('local') else W
                P.append(pos @ T[:3, :3].T + T[:3, 3])
                N.append(nor @ T[:3, :3].T)
                F.append(idx.astype(np.int64) + off)
                off += len(pos)
        if not P:
            return (np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)) if with_normals else np.zeros((0, 3))
        if with_normals:
            return np.concatenate(P), np.concatenate(N), np.concatenate(F)
        return np.concatenate(P)


def axis_from_normals(P, N):
    """Eje de una pieza de revolucion/prisma: direccion = vector propio de menor valor de la
    covarianza de normales (las normales laterales son perpendiculares al eje)."""
    Nn = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    # direccion: eje principal de mayor extension (piezas alargadas: ejes y pasadores)
    Pc = P - P.mean(0)
    w, v = np.linalg.eigh(Pc.T @ Pc / len(Pc))
    d = v[:, 2]
    # refinamiento: minimizar |n.d| de las normales laterales (casi perpendiculares al eje)
    for _ in range(3):
        lat = np.abs(Nn @ d) < 0.3
        if lat.sum() < 10:
            break
        C = Nn[lat].T @ Nn[lat] / lat.sum()
        ww, vv2 = np.linalg.eigh(C)
        cand = vv2[:, 0]
        if abs(cand @ d) > 0.9:
            d = cand * np.sign(cand @ d)
    # orientar hacia +X de Inventor si es casi paralelo
    if d[np.argmax(np.abs(d))] < 0:
        d = -d
    # punto del eje: centro de circulo por minimos cuadrados en el plano perpendicular
    u = np.cross(d, [1, 0, 0] if abs(d[0]) < 0.9 else [0, 1, 0]); u /= np.linalg.norm(u)
    vv = np.cross(d, u)
    # solo vertices cuya normal es casi perpendicular al eje (superficies laterales)
    lat = np.abs(Nn @ d) < 0.2
    Q = P[lat] if lat.sum() > 10 else P
    x, y = Q @ u, Q @ vv
    A = np.c_[2 * x, 2 * y, np.ones(len(x))]
    b = x * x + y * y
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    cx, cy = sol[0], sol[1]
    r = np.sqrt(max(sol[2] + cx * cx + cy * cy, 0))
    resid = float(np.sqrt(np.mean((np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r) ** 2)))
    t = P @ d
    c = cx * u + cy * vv
    point = c + d * ((t.min() + t.max()) / 2 - c @ d)
    return {'direction': d, 'point': point, 'radius': float(r), 'fit_rms': resid,
            'tmin': float(t.min()), 'tmax': float(t.max()), 'eig': w.tolist()}


def dist_point_line(p, a, d):
    v = p - a
    return np.linalg.norm(v - np.outer(v @ d, d), axis=1) if p.ndim == 2 else np.linalg.norm(v - (v @ d) * d)
