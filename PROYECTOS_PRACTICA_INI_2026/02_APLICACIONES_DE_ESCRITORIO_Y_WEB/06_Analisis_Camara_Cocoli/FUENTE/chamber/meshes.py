# -*- coding: utf-8 -*-
"""
Modelos 3D (secciones 18–22 del requerimiento).

Reconstrucción: triangulación estructurada sobre la rejilla (Y,Z) de cada pared, con vértices en
los centros de celda y X = plano ideal ± d (d = mediana de los puntos medidos de la celda). NO se
interpola: una celda sin datos deja un hueco. Una arista muy empinada (salto de d entre celdas
vecinas) solo se triangula si alguna de sus celdas contiene puntos que recorren el salto (evidencia
medida, p. ej. el techo de una banda); si no, se deja abierta (cara oculta no medida).

Formatos: STL binario (geometría), PLY binario con color por vértice (RGBA), OBJ + MTL (grupos y
transparencia de planos ideales), GLB (glTF 2.0 binario, nodos con nombre = ID de protuberancia).
El modelo exagerado se nombra y rotula explícitamente como EXAGERACIÓN VISUAL.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import json
import math
import struct

import numpy as np

from .grid import CLASS_EDGES_MM, CLASS_COLORS


def _hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


CLASS_RGB = np.array([_hex_rgb(c) for c in CLASS_COLORS], np.uint8)


def color_by_dev(d_m: np.ndarray) -> np.ndarray:
    mm = np.asarray(d_m) * 1000.0
    k = np.searchsorted(np.array(CLASS_EDGES_MM[1:-1]), mm, side="left")
    rgb = CLASS_RGB[np.clip(k, 0, len(CLASS_RGB) - 1)]
    return np.c_[rgb, np.full(len(rgb), 255, np.uint8)]


# --------------------------------------------------------------------------------------
# Construcción de mallas
# --------------------------------------------------------------------------------------
def aggregate(grid, rast: dict, step: int):
    """Agrega la rejilla en bloques step×step (mediana de medianas; min/max de extremos)."""
    D = grid.to2d(rast["dmed"])
    Dmin = grid.to2d(rast["dmin"])
    Dmax = grid.to2d(rast["dmax"])
    if step == 1:
        return D, Dmin, Dmax, grid.yc, grid.zc
    nz, ny = D.shape
    nz2, ny2 = nz // step, ny // step
    def red(A, fn):
        A = A[:nz2 * step, :ny2 * step].reshape(nz2, step, ny2, step).transpose(0, 2, 1, 3).reshape(nz2, ny2, -1)
        with np.errstate(all="ignore"):
            return fn(A, axis=2)
    Dm = red(D, np.nanmedian)
    Dn = red(Dmin, np.nanmin)
    Dx = red(Dmax, np.nanmax)
    yc = grid.y0 + (np.arange(ny2) + 0.5) * grid.cell * step
    zc = grid.z0 + (np.arange(nz2) + 0.5) * grid.cell * step
    return Dm, Dn, Dx, yc, zc


def wall_mesh(grid, rast: dict, side: int, half_width: float, step: int = 1, exag: float = 1.0,
              jump_factor: float = 3.0):
    """Devuelve (V float64 Nx3, F int64 Mx3, d_vertex, stats)."""
    D, Dn, Dx, yc, zc = aggregate(grid, rast, step)
    nz, ny = D.shape
    valid = np.isfinite(D)
    idx = np.full(D.shape, -1, np.int64)
    idx[valid] = np.arange(valid.sum())
    zz, yy = np.nonzero(valid)
    dv = D[valid]
    X = (-half_width + exag * dv) if side == -1 else (half_width - exag * dv)
    V = np.c_[X, yc[yy], zc[zz]]
    a = idx[:-1, :-1]
    b = idx[:-1, 1:]
    c = idx[1:, 1:]
    d = idx[1:, :-1]
    cell = grid.cell * step
    jump_thr = jump_factor * cell
    span = np.nan_to_num(Dx - Dn, nan=0.0)

    def supported(i1, i2, i3):
        """triángulo permitido si su salto máximo de d está respaldado por datos."""
        shape = i1.shape
        i1, i2, i3 = i1.ravel(), i2.ravel(), i3.ravel()
        ok = (i1 >= 0) & (i2 >= 0) & (i3 >= 0)
        res = np.zeros(i1.size, bool)
        if not ok.any():
            return res.reshape(shape)
        s1, s2, s3 = i1[ok], i2[ok], i3[ok]
        d1, d2, d3 = dv[s1], dv[s2], dv[s3]
        jump = np.maximum(np.maximum(np.abs(d1 - d2), np.abs(d2 - d3)), np.abs(d1 - d3))
        sp = np.maximum(np.maximum(span[zz[s1], yy[s1]], span[zz[s2], yy[s2]]), span[zz[s3], yy[s3]])
        res_ok = (jump <= jump_thr) | (sp >= 0.5 * jump)
        res[np.flatnonzero(ok)[res_ok]] = True
        return res.reshape(shape)

    tris = []
    n_cut = 0
    all4 = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    for (p, q, r) in ((a, b, c), (a, c, d)):
        m = all4 & supported(p, q, r)
        n_cut += int((all4 & ~m).sum())
        tris.append(np.c_[p[m], q[m], r[m]])
    # exactamente 3 vértices válidos: un triángulo con los 3 (bordes, sin inventar el cuarto)
    three = ((a >= 0).astype(int) + (b >= 0) + (c >= 0) + (d >= 0)) == 3
    for (p, q, r, miss) in ((b, c, d, a), (a, c, d, b), (a, b, d, c), (a, b, c, d)):
        m = three & (miss < 0)
        m2 = m & supported(p, q, r)
        n_cut += int((m & ~m2).sum())
        tris.append(np.c_[p[m2], q[m2], r[m2]])
    F = np.vstack(tris) if tris else np.zeros((0, 3), np.int64)
    if side == +1:
        F = F[:, ::-1]           # normales hacia el interior (−X) en la pared derecha
    stats = mesh_quality(V, F)
    stats["cut_unsupported_steep"] = n_cut
    stats["cell_m"] = cell
    return V, F, dv, stats


def mesh_quality(V, F):
    if len(F) == 0:
        return {"n_vertices": int(len(V)), "n_triangles": 0}
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    cr = np.cross(p1 - p0, p2 - p0)
    area = 0.5 * np.linalg.norm(cr, axis=1)
    e = np.c_[np.linalg.norm(p1 - p0, axis=1), np.linalg.norm(p2 - p1, axis=1), np.linalg.norm(p0 - p2, axis=1)]
    return {"n_vertices": int(len(V)), "n_triangles": int(len(F)), "area_m2": float(area.sum()),
            "degenerate_triangles": int((area < 1e-10).sum()), "max_edge_m": float(e.max()),
            "median_edge_m": float(np.median(e)), "watertight": False}


def plane_rect(x, y0, y1, z0, z1, flip=False, n_strips: int = 1):
    ys = np.linspace(y0, y1, n_strips + 1)
    V = []
    F = []
    for i in range(n_strips):
        base = len(V)
        V += [(x, ys[i], z0), (x, ys[i + 1], z0), (x, ys[i + 1], z1), (x, ys[i], z1)]
        F += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    V = np.array(V, float)
    F = np.array(F, np.int64)
    if flip:
        F = F[:, ::-1]
    return V, F


def octahedron(center, r):
    cx, cy, cz = center
    V = np.array([(cx + r, cy, cz), (cx - r, cy, cz), (cx, cy + r, cz), (cx, cy - r, cz),
                  (cx, cy, cz + r), (cx, cy, cz - r)], float)
    F = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], np.int64)
    return V, F


# --------------------------------------------------------------------------------------
# Escritores
# --------------------------------------------------------------------------------------
def write_stl(path, V, F, name="mesh"):
    V = np.asarray(V, np.float64)
    F = np.asarray(F, np.int64)
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1.0
    n = n / ln[:, None]
    rec = np.zeros(len(F), dtype=[("n", "<f4", 3), ("v0", "<f4", 3), ("v1", "<f4", 3), ("v2", "<f4", 3), ("a", "<u2")])
    rec["n"], rec["v0"], rec["v1"], rec["v2"] = n, p0, p1, p2
    header = f"{name} | marco local recamara (m) | Contenido elaborado con apoyo de IA".encode("ascii", "replace")[:80]
    with open(path, "wb") as fh:
        fh.write(header.ljust(80, b" "))
        fh.write(struct.pack("<I", len(F)))
        fh.write(rec.tobytes())


def write_ply(path, V, F, rgba=None, scalars: dict | None = None, comments=(), double=False):
    V = np.asarray(V)
    n = len(V)
    fields = [("x", "<f8" if double else "<f4"), ("y", "<f8" if double else "<f4"), ("z", "<f8" if double else "<f4")]
    if rgba is not None:
        fields += [("red", "u1"), ("green", "u1"), ("blue", "u1"), ("alpha", "u1")]
    sc2 = {}
    for k, v in (scalars or {}).items():
        v = np.asarray(v)
        if v.dtype == np.int64:
            v = v.astype("<i4")
        elif v.dtype == np.bool_:
            v = v.astype("u1")
        sc2[k] = v
    scalars = sc2
    for k, v in scalars.items():
        fields.append((k, v.dtype.str))
    arr = np.zeros(n, dtype=fields)
    arr["x"], arr["y"], arr["z"] = V[:, 0], V[:, 1], V[:, 2]
    if rgba is not None:
        arr["red"], arr["green"], arr["blue"], arr["alpha"] = rgba[:, 0], rgba[:, 1], rgba[:, 2], rgba[:, 3]
    for k, v in scalars.items():
        arr[k] = v
    tmap = {"<f8": "double", "<f4": "float", "|u1": "uchar", "u1": "uchar", "<i4": "int", "<u4": "uint",
            "|i1": "char", "<i2": "short", "<u2": "ushort", "<i8": "double"}
    lines = ["ply", "format binary_little_endian 1.0"]
    for c in comments:
        lines.append(f"comment {c}")
    lines.append(f"element vertex {n}")
    for k, t in fields:
        tt = np.dtype(t).str
        lines.append(f"property {tmap.get(tt, 'float')} {k}")
    if F is not None and len(F):
        lines.append(f"element face {len(F)}")
        lines.append("property list uchar int vertex_indices")
    lines.append("end_header")
    with open(path, "wb") as fh:
        fh.write(("\n".join(lines) + "\n").encode("ascii", "replace"))
        fh.write(arr.tobytes())
        if F is not None and len(F):
            fr = np.zeros(len(F), dtype=[("n", "u1"), ("i", "<i4", 3)])
            fr["n"] = 3
            fr["i"] = F
            fh.write(fr.tobytes())


def write_obj(path, objects: list, mtl_name: str):
    """objects: dicts {name, V, F, rgb (Nx3 uint8, opcional), material, kd (r,g,b), d (opacidad)}"""
    mats = {}
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# Modelo comparativo de la recámara (marco local, m)\n")
        fh.write("# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)\n")
        fh.write(f"mtllib {mtl_name}\n")
        off = 1
        for ob in objects:
            V, F = ob["V"], ob["F"]
            fh.write(f"o {ob['name']}\ng {ob['name']}\n")
            mats[ob["material"]] = (ob.get("kd", (0.8, 0.8, 0.8)), ob.get("d", 1.0))
            fh.write(f"usemtl {ob['material']}\n")
            rgb = ob.get("rgb")
            if rgb is not None:
                c = rgb[:, :3].astype(np.float32) / 255.0
                np.savetxt(fh, np.c_[V, c], fmt="v %.4f %.4f %.4f %.3f %.3f %.3f")
            else:
                np.savetxt(fh, V, fmt="v %.4f %.4f %.4f")
            np.savetxt(fh, F + off, fmt="f %d %d %d")
            off += len(V)
    with open(path.replace(".obj", ".mtl"), "w", encoding="utf-8") as fh:
        fh.write("# Materiales — Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)\n")
        for m, (kd, dd) in mats.items():
            fh.write(f"newmtl {m}\nKd {kd[0]:.3f} {kd[1]:.3f} {kd[2]:.3f}\nKa 0 0 0\nd {dd:.2f}\nTr {1 - dd:.2f}\nillum 1\n\n")


def write_glb(path, nodes: list, extras: dict | None = None):
    """glTF 2.0 binario. nodes: {name, V (Nx3, local Z-up), F (Mx3), rgba (Nx4 uint8) o color (r,g,b,a 0-1),
    blend (bool), extras (dict)}. Se convierte a Y-up (x, z, −y)."""
    bin_parts = []
    offset = 0
    buffer_views, accessors, meshes, gl_nodes, materials = [], [], [], [], []

    def add_view(data: bytes, target=None):
        nonlocal offset
        pad = (-len(data)) % 4
        bv = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target:
            bv["target"] = target
        buffer_views.append(bv)
        bin_parts.append(data + b"\x00" * pad)
        offset += len(data) + pad
        return len(buffer_views) - 1

    for nd in nodes:
        V = np.asarray(nd["V"], np.float64)
        Vg = np.c_[V[:, 0], V[:, 2], -V[:, 1]].astype(np.float32)
        F = np.asarray(nd["F"], np.uint32)
        bvp = add_view(Vg.tobytes(), 34962)
        accessors.append({"bufferView": bvp, "componentType": 5126, "count": int(len(Vg)), "type": "VEC3",
                          "min": Vg.min(0).tolist(), "max": Vg.max(0).tolist()})
        a_pos = len(accessors) - 1
        attrs = {"POSITION": a_pos}
        if nd.get("rgba") is not None:
            C = np.ascontiguousarray(nd["rgba"], np.uint8)
            bvc = add_view(C.tobytes(), 34962)
            accessors.append({"bufferView": bvc, "componentType": 5121, "normalized": True,
                              "count": int(len(C)), "type": "VEC4"})
            attrs["COLOR_0"] = len(accessors) - 1
        bvi = add_view(F.ravel().tobytes(), 34963)
        accessors.append({"bufferView": bvi, "componentType": 5125, "count": int(F.size), "type": "SCALAR"})
        a_idx = len(accessors) - 1
        col = nd.get("color", (1.0, 1.0, 1.0, 1.0))
        mat = {"name": nd.get("material", nd["name"]),
               "pbrMetallicRoughness": {"baseColorFactor": list(col), "metallicFactor": 0.0, "roughnessFactor": 0.9},
               "doubleSided": True}
        if nd.get("blend"):
            mat["alphaMode"] = "BLEND"
        materials.append(mat)
        meshes.append({"name": nd["name"], "primitives": [{"attributes": attrs, "indices": a_idx,
                                                           "material": len(materials) - 1, "mode": 4}]})
        node = {"name": nd["name"], "mesh": len(meshes) - 1}
        if nd.get("extras"):
            node["extras"] = nd["extras"]
        gl_nodes.append(node)
    gltf = {"asset": {"version": "2.0", "generator": "analyze_chamber.py (Contenido elaborado con apoyo de IA, TD-NCI-013 num. 5.2)"},
            "scene": 0, "scenes": [{"name": "recamara", "nodes": list(range(len(gl_nodes)))}],
            "nodes": gl_nodes, "meshes": meshes, "materials": materials, "accessors": accessors,
            "bufferViews": buffer_views, "buffers": [{"byteLength": offset}]}
    if extras:
        gltf["scenes"][0]["extras"] = extras
    js = json.dumps(gltf, ensure_ascii=False).encode("utf-8")
    js += b" " * ((-len(js)) % 4)
    binary = b"".join(bin_parts)
    total = 12 + 8 + len(js) + 8 + len(binary)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, total))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A))
        fh.write(js)
        fh.write(struct.pack("<II", len(binary), 0x004E4942))
        fh.write(binary)


def read_glb_header(path):
    """Lectura de verificación (QC): devuelve el JSON del GLB."""
    with open(path, "rb") as fh:
        magic, ver, total = struct.unpack("<III", fh.read(12))
        ln, typ = struct.unpack("<II", fh.read(8))
        js = json.loads(fh.read(ln).decode("utf-8"))
    return magic, ver, total, js
