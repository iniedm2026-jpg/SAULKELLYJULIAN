"""Decodificador de paint_color (TriangleSelector de Bambu Studio / PrusaSlicer).

La cadena hex se lee del último carácter al primero; cada carácter es un nibble.
Nibble: bits 0-1 = lados divididos (0 = hoja); en hojas, bits 2-3 = estado
(0b11 => estado extendido = siguiente nibble + 3). En nodos divididos, bits 2-3 = lado especial.
Los hijos se recorren en orden inverso (último hijo primero).
"""
import re

import numpy as np

TRI_ATTR_RE = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"(?: paint_color="([0-9A-F]*)")?\s*/>')
VERT_RE = re.compile(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"\s*/>')


def load_model(data):
    """Vértices, triángulos y paint_color por triángulo (admite atributos adicionales como face_property)."""
    from mesh1906 import load_model_full
    verts, tris, _attrs, paints = load_model_full(data)
    return verts, tris, paints


def _split(a, b, c, sides, special):
    v = [a, b, c]
    v0, v1, v2 = v[special % 3], v[(special + 1) % 3], v[(special + 2) % 3]
    if sides == 1:
        m = (v1 + v2) / 2
        return [(v0, v1, m), (m, v2, v0)]
    if sides == 2:
        m01, m12 = (v0 + v1) / 2, (v1 + v2) / 2
        return [(v0, m01, v2), (m01, v1, m12), (m01, m12, v2)]
    m01, m12, m20 = (v0 + v1) / 2, (v1 + v2) / 2, (v2 + v0) / 2
    return [(v0, m01, m20), (m01, v1, m12), (m12, v2, m20), (m01, m12, m20)]


def leaves(tri_xyz, code):
    """Devuelve lista de (a, b, c, estado) para un triángulo pintado."""
    nibbles = [int(ch, 16) for ch in reversed(code.decode())]
    pos = 0
    out = []

    def rec(a, b, c):
        nonlocal pos
        n = nibbles[pos]
        pos += 1
        sides = n & 3
        if sides == 0:
            st = n >> 2
            if st == 3:
                st = nibbles[pos] + 3
                pos += 1
            out.append((a, b, c, st))
            return
        kids = _split(a, b, c, sides, n >> 2)
        res = [None] * len(kids)
        for i in range(len(kids) - 1, -1, -1):
            res[i] = rec(*kids[i])

    rec(*tri_xyz)
    return out


def leaf_states_area(code):
    """Fracciones de área por estado sin geometría (para estadísticas)."""
    nibbles = [int(ch, 16) for ch in reversed(code.decode())]
    pos = 0
    acc = {}
    # áreas relativas de cada hijo según nº de lados divididos
    fr = {1: [0.5, 0.5], 2: [0.5, 0.25, 0.25], 3: [0.25] * 4}
    stack = [1.0]
    # recorrido iterativo en preorden equivalente al recursivo
    def rec(area):
        nonlocal pos
        n = nibbles[pos]
        pos += 1
        sides = n & 3
        if sides == 0:
            st = n >> 2
            if st == 3:
                st = nibbles[pos] + 3
                pos += 1
            acc[st] = acc.get(st, 0.0) + area
            return
        f = fr[sides]
        for i in range(len(f) - 1, -1, -1):
            rec(area * f[i])

    rec(1.0)
    if pos != len(nibbles):
        # nibbles sobrantes sólo pueden ser ceros de relleno
        if any(nibbles[pos:]):
            raise ValueError("cadena paint_color con datos sobrantes")
    return acc
