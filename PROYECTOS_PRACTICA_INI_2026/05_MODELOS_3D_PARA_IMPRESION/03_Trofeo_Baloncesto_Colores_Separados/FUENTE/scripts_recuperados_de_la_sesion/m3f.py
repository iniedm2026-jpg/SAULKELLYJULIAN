"""Utilidades para leer mallas y pintura MMU (paint_color) de archivos 3MF de Bambu Studio."""
import re
import numpy as np
from lxml import etree

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def load_objects(path):
    """Devuelve dict objectid -> dict(verts, tris, paint(list[str]))"""
    tree = etree.parse(path)
    out = {}
    for obj in tree.getroot().iterfind(".//m:object", NS):
        oid = obj.get("id")
        mesh = obj.find("m:mesh", NS)
        if mesh is None:
            continue
        vs = mesh.find("m:vertices", NS)
        verts = np.array([[float(v.get("x")), float(v.get("y")), float(v.get("z"))] for v in vs], dtype=np.float64)
        ts = mesh.find("m:triangles", NS)
        tris = []
        paint = []
        for t in ts:
            tris.append((int(t.get("v1")), int(t.get("v2")), int(t.get("v3"))))
            paint.append(t.get("paint_color") or "")
        out[oid] = dict(verts=verts, tris=np.array(tris, dtype=np.int64), paint=paint)
    return out


def hex_to_bits(s):
    """Convierte el string hex de paint_color al bitstream (orden de TriangleSelector)."""
    bits = []
    for ch in reversed(s):
        v = int(ch, 16)
        for i in range(4):
            bits.append((v >> i) & 1)
    return bits


class Node:
    __slots__ = ("split_sides", "special", "children", "state")

    def __init__(self):
        self.split_sides = 0
        self.special = 0
        self.children = []
        self.state = 0


def parse_tree(bits, pos=0):
    n = Node()
    n.split_sides = bits[pos] | (bits[pos + 1] << 1)
    pos += 2
    if n.split_sides:
        n.special = bits[pos] | (bits[pos + 1] << 1)
        pos += 2
        nchild = n.split_sides + 1
        kids = []
        for _ in range(nchild):
            c, pos = parse_tree(bits, pos)
            kids.append(c)
        # se serializan en orden inverso
        n.children = list(reversed(kids))
    else:
        st = bits[pos] | (bits[pos + 1] << 1)
        pos += 2
        if st == 3:
            st = bits[pos] | (bits[pos + 1] << 1) | (bits[pos + 2] << 2) | (bits[pos + 3] << 3)
            st += 3
            pos += 4
        n.state = st
    return n, pos


def decode(s):
    if not s:
        return None
    bits = hex_to_bits(s)
    node, pos = parse_tree(bits, 0)
    return node


def leaf_states(node, acc=None):
    if acc is None:
        acc = []
    if node.split_sides == 0:
        acc.append(node.state)
    else:
        for c in node.children:
            leaf_states(c, acc)
    return acc


def tri_area(verts, tris):
    a = verts[tris[:, 1]] - verts[tris[:, 0]]
    b = verts[tris[:, 2]] - verts[tris[:, 0]]
    return 0.5 * np.linalg.norm(np.cross(a, b), axis=1)
