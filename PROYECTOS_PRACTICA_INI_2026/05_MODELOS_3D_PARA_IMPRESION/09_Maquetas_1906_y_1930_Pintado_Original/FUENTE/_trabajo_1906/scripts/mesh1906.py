"""Lectura de modelos 3MF de Bambu conservando literalmente los atributos de cada triángulo."""
import re

import numpy as np

VERT_RE = re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"\s*/>')
TRI_RE = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^/]*)/>')
PAINT_RE = re.compile(rb'paint_color="([0-9A-Fa-f]*)"')


def load_model_full(data):
    """Devuelve vértices, triángulos, atributos crudos (bytes tras v3) y paint_color (o None) por triángulo."""
    verts = np.array([[float(a), float(b), float(c)] for a, b, c in VERT_RE.findall(data)])
    tris, attrs, paints = [], [], []
    for m in TRI_RE.finditer(data):
        tris.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
        a = m.group(4)
        attrs.append(a)
        p = PAINT_RE.search(a)
        paints.append(p.group(1) if p else None)
    n_decl = data.count(b"<triangle ")
    if n_decl != len(tris):
        raise ValueError(f"triángulos no leídos: {n_decl} declarados, {len(tris)} leídos")
    return verts, np.array(tris), attrs, paints
