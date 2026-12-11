"""Lector DXF (ASCII) mínimo: capas, entidades, bloques, atributos y renderizado a imagen."""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

import cv2
import numpy as np

from . import imagenes

ENTIDADES_DIBUJO = {"LINE", "LWPOLYLINE", "POLYLINE", "CIRCLE", "ARC", "TEXT", "MTEXT", "INSERT", "ELLIPSE",
                    "SPLINE", "HATCH", "DIMENSION", "SOLID", "POINT", "LEADER", "MLEADER", "ATTDEF"}


def _pares(ruta):
    with open(ruta, "rb") as f:
        crudo = f.read()
    if crudo.startswith(b"AutoCAD Binary DXF"):
        raise ValueError("El DXF está en formato binario; expórtelo como DXF ASCII.")
    texto = None
    for codificacion in ("utf-8", "cp1252", "latin-1"):
        try:
            texto = crudo.decode(codificacion)
            break
        except UnicodeDecodeError:
            continue
    lineas = texto.splitlines()
    for i in range(0, len(lineas) - 1, 2):
        try:
            codigo = int(lineas[i].strip())
        except ValueError:
            continue
        yield codigo, lineas[i + 1].rstrip("\r")


def _limpiar_mtext(t):
    t = re.sub(r"\\[PpNn]", " ", t)
    t = re.sub(r"\\[A-Za-z][^;\\]*;", "", t)
    t = re.sub(r"\\[A-Za-z]", "", t)
    t = t.replace("{", "").replace("}", "").replace("%%c", "Ø").replace("%%d", "°").replace("%%p", "±")
    t = re.sub(r"%%[uUoO]", "", t)
    return re.sub(r"\s+", " ", t).strip()


class Entidad:
    __slots__ = ("tipo", "datos", "atributos", "vertices")

    def __init__(self, tipo):
        self.tipo = tipo
        self.datos = defaultdict(list)
        self.atributos = []  # para INSERT
        self.vertices = []  # para POLYLINE / LWPOLYLINE

    def v(self, codigo, defecto=None, conv=str):
        valores = self.datos.get(codigo)
        if not valores:
            return defecto
        try:
            return conv(valores[0])
        except ValueError:
            return defecto

    @property
    def capa(self):
        return self.v(8, "0")


def leer(ruta):
    """Devuelve dict con capas, bloques, entidades del espacio modelo/papel y metadatos."""
    seccion = None
    tabla = None
    capas = {}
    bloques = {}
    bloque_actual = None
    entidades = []
    actual = None
    ultimo_insert = None
    polilinea = None
    encabezado = {}
    var_encabezado = None

    def cerrar(ent):
        nonlocal ultimo_insert, polilinea
        if ent is None or ent.tipo == "BLOCK_HDR":
            return
        destino = bloque_actual["entidades"] if bloque_actual is not None else entidades
        if ent.tipo == "LWPOLYLINE":
            xs, ys = ent.datos.get(10, []), ent.datos.get(20, [])
            ent.vertices = [(float(x), float(y)) for x, y in zip(xs, ys)]
        if ent.tipo == "ATTRIB" and ultimo_insert is not None:
            ultimo_insert.atributos.append(ent)
            return
        if ent.tipo == "VERTEX" and polilinea is not None:
            polilinea.vertices.append((ent.v(10, 0.0, float), ent.v(20, 0.0, float)))
            return
        if ent.tipo == "SEQEND":
            ultimo_insert = None
            polilinea = None
            return
        if ent.tipo == "LAYER":
            nombre = ent.v(2, "0")
            color = ent.v(62, 7, int)
            banderas = ent.v(70, 0, int)
            capas[nombre] = {"nombre": nombre, "visible": color >= 0, "congelada": bool(banderas & 1),
                             "bloqueada": bool(banderas & 4), "color": abs(color)}
            return
        if seccion not in ("ENTITIES", "BLOCKS"):
            return
        destino.append(ent)
        if ent.tipo == "INSERT":
            ultimo_insert = ent if ent.v(66, 0, int) == 1 else None
        elif ent.tipo == "POLYLINE":
            polilinea = ent

    for codigo, valor in _pares(ruta):
        if codigo == 0:
            cerrar(actual)
            actual = None
            if valor == "SECTION":
                seccion = "?"
                continue
            if valor == "ENDSEC":
                seccion = None
                continue
            if valor == "TABLE":
                tabla = "?"
                continue
            if valor == "ENDTAB":
                tabla = None
                continue
            if valor == "BLOCK":
                bloque_actual = {"nombre": "", "banderas": 0, "entidades": [], "ruta_xref": "", "base": (0.0, 0.0)}
                actual = Entidad("BLOCK_HDR")
                continue
            if valor == "ENDBLK":
                if bloque_actual is not None:
                    bloques[bloque_actual["nombre"]] = bloque_actual
                bloque_actual = None
                continue
            if valor == "EOF":
                break
            actual = Entidad(valor)
            continue
        if seccion == "?" and codigo == 2:
            seccion = valor
            continue
        if tabla == "?" and codigo == 2:
            tabla = valor
            continue
        if seccion == "HEADER":
            if codigo == 9:
                var_encabezado = valor
            elif var_encabezado and var_encabezado not in encabezado:
                encabezado[var_encabezado] = valor
            continue
        if actual is not None:
            if actual.tipo == "BLOCK_HDR" and bloque_actual is not None:
                if codigo == 2:
                    bloque_actual["nombre"] = valor
                elif codigo == 70:
                    bloque_actual["banderas"] = int(valor or 0)
                elif codigo == 1:
                    bloque_actual["ruta_xref"] = valor
                elif codigo == 10:
                    bloque_actual["base"] = (float(valor), bloque_actual["base"][1])
                elif codigo == 20:
                    bloque_actual["base"] = (bloque_actual["base"][0], float(valor))
                continue
            actual.datos[codigo].append(valor)
    cerrar(actual)

    for ent in entidades:
        if ent.tipo != "LAYER" and ent.capa not in capas:
            capas[ent.capa] = {"nombre": ent.capa, "visible": True, "congelada": False, "bloqueada": False, "color": 7}
    return {"capas": capas, "bloques": bloques, "entidades": entidades, "encabezado": encabezado}


def _transformar(x, y, base, ins):
    bx, by = base
    ix, iy, sx, sy, rot = ins
    x, y = (x - bx) * sx, (y - by) * sy
    c, s = math.cos(rot), math.sin(rot)
    return ix + x * c - y * s, iy + x * s + y * c


def primitivas(datos, profundidad=4):
    """Aplana entidades (expandiendo INSERT) a primitivas en coordenadas del modelo."""
    salida = []

    def recorrer(lista, tf, capa_padre, nivel):
        for e in lista:
            capa = e.capa if e.capa != "0" or not capa_padre else capa_padre
            t = e.tipo
            if t == "LINE":
                p1 = tf(e.v(10, 0.0, float), e.v(20, 0.0, float))
                p2 = tf(e.v(11, 0.0, float), e.v(21, 0.0, float))
                salida.append(("linea", capa, [p1, p2]))
            elif t in ("LWPOLYLINE", "POLYLINE"):
                pts = [tf(x, y) for x, y in e.vertices]
                if len(pts) > 1:
                    if e.v(70, 0, int) & 1:
                        pts.append(pts[0])
                    salida.append(("linea", capa, pts))
            elif t in ("CIRCLE", "ARC"):
                cx, cy, r = e.v(10, 0.0, float), e.v(20, 0.0, float), e.v(40, 0.0, float)
                a0 = math.radians(e.v(50, 0.0, float)) if t == "ARC" else 0
                a1 = math.radians(e.v(51, 360.0, float)) if t == "ARC" else 2 * math.pi
                if a1 <= a0:
                    a1 += 2 * math.pi
                n = max(12, int((a1 - a0) / (2 * math.pi) * 48))
                pts = [tf(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n))
                       for i in range(n + 1)]
                salida.append(("linea", capa, pts))
            elif t in ("TEXT", "MTEXT", "ATTRIB"):
                texto = e.v(1, "") + "".join(e.datos.get(3, []))
                if t == "MTEXT":
                    texto = _limpiar_mtext(texto)
                if not texto.strip():
                    continue
                altura = e.v(40, 2.5, float)
                p = tf(e.v(10, 0.0, float), e.v(20, 0.0, float))
                q = tf(e.v(10, 0.0, float), e.v(20, 0.0, float) + altura)
                alto_real = math.dist(p, q)
                salida.append(("texto", capa, [p], texto.strip(), alto_real))
            elif t == "INSERT" and nivel < profundidad:
                bloque = datos["bloques"].get(e.v(2, ""))
                if bloque:
                    ins = (e.v(10, 0.0, float), e.v(20, 0.0, float), e.v(41, 1.0, float), e.v(42, 1.0, float),
                           math.radians(e.v(50, 0.0, float)))
                    base = bloque["base"]

                    def tf_hijo(x, y, base=base, ins=ins, tf=tf):
                        return tf(*_transformar(x, y, base, ins))

                    recorrer([b for b in bloque["entidades"] if b.tipo != "ATTDEF"], tf_hijo, capa, nivel + 1)
                for a in e.atributos:
                    texto = a.v(1, "")
                    if texto.strip():
                        p = tf(a.v(10, 0.0, float), a.v(20, 0.0, float))
                        salida.append(("texto", a.capa, [p], texto.strip(), a.v(40, 2.5, float)))

    recorrer(datos["entidades"], lambda x, y: (x, y), "", 0)
    return salida


def resumen(datos):
    """Estadísticas para las verificaciones de capas y objetos."""
    por_capa = Counter()
    for e in datos["entidades"]:
        if e.tipo in ENTIDADES_DIBUJO:
            por_capa[e.capa] += 1
    xrefs = [b for b in datos["bloques"].values() if b["banderas"] & 4]
    atributos = []
    for e in datos["entidades"]:
        if e.tipo == "INSERT":
            for a in e.atributos:
                atributos.append({"bloque": e.v(2, ""), "etiqueta": a.v(2, ""), "valor": a.v(1, "").strip()})
    return {
        "entidades_por_capa": dict(por_capa),
        "xrefs": [{"nombre": b["nombre"], "ruta": b["ruta_xref"]} for b in xrefs],
        "atributos": atributos,
        "unidades": datos["encabezado"].get("$INSUNITS", ""),
        "version": datos["encabezado"].get("$ACADVER", ""),
    }


def renderizar(prims, ruta_png, lado_max=4000):
    """Dibuja las primitivas en un PNG. Devuelve (ancho_px, alto_px, transformación modelo→píxel, extensión)."""
    puntos = [p for pr in prims for p in pr[2]]
    if not puntos:
        img = np.full((800, 1100), 255, np.uint8)
        imagenes.guardar(ruta_png, img)
        return 1100, 800, None, None
    xs = np.array([p[0] for p in puntos])
    ys = np.array([p[1] for p in puntos])
    x0, x1 = np.percentile(xs, 0.2), np.percentile(xs, 99.8)
    y0, y1 = np.percentile(ys, 0.2), np.percentile(ys, 99.8)
    ancho_m, alto_m = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    margen = 0.02
    escala = lado_max / max(ancho_m, alto_m) / (1 + 2 * margen)
    ancho_px = int(ancho_m * escala * (1 + 2 * margen))
    alto_px = int(alto_m * escala * (1 + 2 * margen))
    ox, oy = x0 - ancho_m * margen, y0 - alto_m * margen

    def a_px(p):
        return int((p[0] - ox) * escala), int(alto_px - (p[1] - oy) * escala)

    img = np.full((alto_px, ancho_px), 255, np.uint8)
    for pr in prims:
        if pr[0] == "linea":
            pts = np.array([a_px(p) for p in pr[2]], np.int32)
            cv2.polylines(img, [pts], False, 0, 1, cv2.LINE_AA)
        elif pr[0] == "texto":
            x, y = a_px(pr[2][0])
            alto_txt = max(6, int(pr[4] * escala))
            cv2.putText(img, pr[3][:120], (x, y), cv2.FONT_HERSHEY_SIMPLEX, alto_txt / 22.0, 0,
                        max(1, alto_txt // 12), cv2.LINE_AA)
    imagenes.guardar(ruta_png, img)
    return ancho_px, alto_px, (ox, oy, escala, alto_px), (ancho_m, alto_m)
