"""Une los 32 objetos del 3MF de 1906 en 30 piezas completas (origen unificado en 3mf_src).

- 28 piezas: el archivo de malla se copia byte a byte.
- piece_c2_r1 / piece_c3_r1: a la malla principal se le añaden los vértices y triángulos del fragmento
  (object_13 / object_24) con sus atributos de triángulo literales (paint_color, face_property).
- piece_c2_r4: se restauran desde el STL los 8 triángulos de la micro-isla ausente; su estado de pintado
  se toma del punto de la superficie pintada situado bajo la isla.
El resultado se describe en out/match.json con el mismo formato usado en la maqueta 1930.
"""
import json
import pickle
import re
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from analyze import read_stl  # noqa: E402
from mesh1906 import TRI_RE, VERT_RE, load_model_full  # noqa: E402
from paint import _split  # noqa: E402

WORK = Path(sys.argv[1])
SRC = WORK / "3mf_in"
DST = WORK / "3mf_src"
OUT = WORK / "out"


def item_t(root, oid):
    m = re.search(rf'<item objectid="{oid}"[^>]*transform="([^"]+)"', root).group(1).split()
    return np.array([float(x) for x in m[9:12]])


def leaf_state_at(tri, code, p):
    """Estado del nodo hoja de la subdivisión de pintado que contiene el punto p (proyección XY)."""
    if code is None:
        return 0
    nib = [int(ch, 16) for ch in reversed(code.decode())]
    pos = 0

    def inside(a, b, c):
        T = np.array([[a[0] - c[0], b[0] - c[0]], [a[1] - c[1], b[1] - c[1]]])
        l1, l2 = np.linalg.solve(T, p[:2] - c[:2])
        return min(l1, l2, 1 - l1 - l2) >= -1e-9

    def skip():
        nonlocal pos
        n = nib[pos]; pos += 1
        s = n & 3
        if s == 0:
            if n >> 2 == 3:
                pos += 1
            return
        for _ in range(s + 1):
            skip()

    def rec(a, b, c):
        nonlocal pos
        n = nib[pos]; pos += 1
        s = n & 3
        if s == 0:
            st = n >> 2
            if st == 3:
                st = nib[pos] + 3
                pos += 1
            return st
        kids = _split(a, b, c, s, n >> 2)
        found = None
        for i in range(len(kids) - 1, -1, -1):
            if found is None and inside(*kids[i]):
                found = rec(*kids[i])
            else:
                skip()
        return found

    return rec(*tri)


def encode_leaf(state):
    if state == 0:
        return None
    if state < 3:
        return f"{state << 2:X}"
    return f"{state - 3:X}C"


def fmt(x):
    return f"{x:.9g}"


def merge(host_bytes, add_verts, add_tris):
    """Añade vértices (coordenadas locales del anfitrión) y triángulos [(i,j,k, attrs_bytes)] al final."""
    nv = len(VERT_RE.findall(host_bytes))
    vtxt = "".join(f'     <vertex x="{fmt(v[0])}" y="{fmt(v[1])}" z="{fmt(v[2])}"/>\n' for v in add_verts).encode()
    ttxt = b"".join(f'     <triangle v1="{a + nv}" v2="{b + nv}" v3="{c + nv}"'.encode() + attrs + b"/>\n"
                    for a, b, c, attrs in add_tris)
    i = host_bytes.index(b"    </vertices>")
    out = host_bytes[:i] + vtxt + host_bytes[i:]
    j = out.index(b"    </triangles>")
    return out[:j] + ttxt + out[j:]


def main():
    match = json.load(open(OUT / "match1906.json"))
    pk = pickle.load(open(OUT / "match1906.pkl", "rb"))
    root = (SRC / "3D/3dmodel.model").read_text(encoding="utf-8")
    settings = (SRC / "Metadata/model_settings.config").read_text(encoding="utf-8")
    if DST.exists():
        shutil.rmtree(DST)
    shutil.copytree(SRC, DST)
    paths = dict(re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root))
    pieces = match["pieces"]
    new_match, notes = [], {}
    drop = []
    for name in sorted(pieces):
        pc = pieces[name]
        host = max(pc["objects"], key=lambda o: next(x["faces"] for x in match["objects"] if x["object_id"] == o))
        host_path = paths[host]
        host_off = item_t(root, host) + pk[host]["shift"]  # local anfitrión -> STL
        stl = read_stl(WORK / "zip_in" / f"{name}.stl")
        uniq, inv = np.unique(stl.reshape(-1, 3), axis=0, return_inverse=True)
        F = inv.reshape(-1, 3)
        hb = (SRC / host_path.lstrip("/")).read_bytes()
        add_v, add_t, info = [], [], []
        for frag in pc["objects"]:
            if frag == host:
                continue
            fb = (SRC / paths[frag].lstrip("/")).read_bytes()
            fv, ft, fattrs, _ = load_model_full(fb)
            vmap = pk[frag]["vmap"]
            base = len(add_v)
            add_v += [uniq[j] - host_off for j in vmap]  # posición exacta del STL en el marco del anfitrión
            add_t += [(a + base, b + base, c + base, at) for (a, b, c), at in zip(ft, fattrs)]
            info.append(f"fragmento {paths[frag].split('/')[-1]} ({len(ft)} triángulos) fusionado con sus atributos de pintado")
            drop.append(frag)
        if pc["missing"]:
            miss = pc["missing"]
            hv, ht, hattrs, hpaint = load_model_full(hb)
            hw = hv + host_off
            vids = np.unique(F[miss])
            c = uniq[vids].mean(0)
            T = hw[ht]
            # superficie pintada bajo la isla: rayo vertical descendente
            e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
            d = np.array([0.0, 0.0, -1.0])
            h = np.cross(d, e2)
            a = np.einsum("ij,ij->i", e1, h)
            ok = np.abs(a) > 1e-12
            f = 1 / np.where(ok, a, 1)
            s = c - T[:, 0]
            u = f * np.einsum("ij,ij->i", s, h)
            q = np.cross(s, e1)
            v = f * (q @ d)
            t = f * np.einsum("ij,ij->i", e2, q)
            hit = np.nonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-9))[0]
            ti = int(hit[np.argmin(t[hit])])
            state = leaf_state_at(T[ti], hpaint[ti], c)
            fp = re.search(rb' face_property="[^"]*"', hattrs[ti])
            code = encode_leaf(state)
            attrs = (f' paint_color="{code}"'.encode() if code else b"") + (fp.group(0) if fp else b"")
            local = {int(j): k for k, j in enumerate(vids)}
            base = len(add_v)
            add_v += [uniq[j] - host_off for j in vids]
            add_t += [(local[F[i][0]] + base, local[F[i][1]] + base, local[F[i][2]] + base, attrs) for i in miss]
            info.append(f"{len(miss)} triángulos restaurados desde el STL (micro-isla de {uniq[vids].ptp(0).max():.2f} mm, "
                        f"{float(t[ti]):.2f} mm sobre la superficie); estado de pintado {state} tomado del triángulo {ti} bajo ella")
            notes[name + "_island"] = dict(state=state, below_triangle=ti, gap_mm=float(t[ti]),
                                           below_attrs=hattrs[ti][:120].decode(errors="replace"))
        if add_t:
            nb = merge(hb, add_v, add_t)
            (DST / host_path.lstrip("/")).write_bytes(nb)
        new_match.append(dict(object_id=host, model_path=host_path, stl_match=name,
                              shift=[float(x) for x in host_off], sources=[paths[o].split("/")[-1] for o in pc["objects"]],
                              faces_src=pc["mesh_faces"], faces_stl=pc["stl_faces"], notes=info))
        print(name, host, host_path, info)
    # quitar los objetos fragmento del origen unificado
    for frag in drop:
        root = re.sub(rf'  <object id="{frag}"[^>]*>\s*<components>.*?</object>\n', "", root, flags=re.S)
        root = re.sub(rf'  <item objectid="{frag}"[^>]*/>\n', "", root)
        settings = re.sub(rf'  <object id="{frag}">.*?</object>\n', "", settings, flags=re.S)
        settings = re.sub(rf'    <model_instance>\s*<metadata key="object_id" value="{frag}"/>.*?</model_instance>\n', "", settings, flags=re.S)
        (DST / paths[frag].lstrip("/")).unlink()
    # nº de caras actualizado en la configuración de las piezas completadas
    for m in new_match:
        if m["faces_stl"] != m["faces_src"] or len(m["sources"]) > 1:
            blk = re.search(rf'  <object id="{m["object_id"]}">.*?</object>\n', settings, re.S).group(0)
            nb = re.sub(r'face_count="\d+"', f'face_count="{m["faces_stl"]}"', blk)
            settings = settings.replace(blk, nb)
    (DST / "3D/3dmodel.model").write_text(root, encoding="utf-8")
    (DST / "Metadata/model_settings.config").write_text(settings, encoding="utf-8")
    n_obj = len(re.findall(r'  <object id="\d+"', root))
    cut = '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "".join(
        f' <object id="{i}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>\n' for i in range(1, n_obj + 1)) + "</objects>\n"
    (DST / "Metadata/cut_information.xml").write_text(cut, encoding="utf-8")
    # nombre de pieza en la configuración (los objetos del 3MF sólo tenían nombres genéricos)
    for m in new_match:
        blk = re.search(rf'  <object id="{m["object_id"]}">.*?</object>\n', settings, re.S).group(0)
        nb = re.sub(r'(<metadata key="name" value=")[^"]*(")', rf'\g<1>{m["stl_match"]}\g<2>', blk, count=1)
        nb = re.sub(r'(<part id="\d+"[^>]*>\s*<metadata key="name" value=")[^"]*(")', rf'\g<1>{m["stl_match"]}.stl\g<2>', nb, count=1)
        settings = settings.replace(blk, nb)
    (DST / "Metadata/model_settings.config").write_text(settings, encoding="utf-8")
    json.dump(new_match, open(OUT / "match.json", "w"), indent=1)
    json.dump(notes, open(OUT / "notes1906.json", "w"), indent=1)
    print("objetos en origen unificado:", n_obj, notes)


if __name__ == "__main__":
    main()
