"""Detector de símbolos para planos escaneados o rasterizados.

Red neuronal propia (detección por centros, salida cada 4 px) entrenada con los 30 planos 5029 —las etiquetas salen
de los objetos de Inventor del .idw— y con símbolos sintéticos (ver entrenamiento/LEEME.md). Se ejecuta en el equipo
con OpenCV DNN: no requiere PyTorch ni servicios externos.

Clases: globo, marco_gdt, simbolo_dato, soldadura, proyeccion_tercer, proyeccion_primer.
Las detecciones son «Inferencia»: ubican símbolos; no leen ni miden cotas. Con «candidatos», detectar() entrega además
las detecciones bajo el umbral del modelo, marcadas «debil», para que quien las use las confirme con otra evidencia.
"""
from __future__ import annotations

import json
import math
import threading

import cv2
import numpy as np

from .rutas import recurso

STRIDE = 4
MOSAICO = 1536  # lado de cada mosaico (múltiplo de 32)
SOLAPE = 320  # mayor que el símbolo más grande (soldadura de ~45 mm a 6 px/mm)
PARES_EXCLUYENTES = [("proyeccion_tercer", "proyeccion_primer")]

_bloqueo = threading.Lock()
_red = None
_info = None


def ruta_modelo():
    return recurso("detector/simbolos.onnx")


def disponible() -> bool:
    return ruta_modelo().exists() and recurso("detector/clases.json").exists()


def info() -> dict:
    """Clases, resolución de trabajo, umbrales y métricas de validación del modelo incluido."""
    global _info
    if _info is None:
        _info = json.loads(recurso("detector/clases.json").read_text(encoding="utf-8"))
    return _info


def _cargar():
    global _red
    if _red is None:
        # se lee como bytes: readNetFromONNX con ruta falla si la carpeta tiene acentos
        _red = cv2.dnn.readNetFromONNX(np.fromfile(str(ruta_modelo()), np.uint8))
    return _red


def _forward_opencv(x):
    with _bloqueo:
        red = _cargar()
        red.setInput(x)
        return red.forward()


def decodificar(salida, clases, umbrales, k=200):
    """salida: [C+4, h, w] (mapas de calor, log-tamaño y desplazamiento). Devuelve [(clase, puntaje, x0, y0, x1, y1)]."""
    n = len(clases)
    calor, tam, desp = salida[:n], salida[n:n + 2], salida[n + 2:n + 4]
    nucleo = np.ones((3, 3), np.uint8)
    res = []
    for c in range(n):
        m = np.ascontiguousarray(calor[c], dtype=np.float32)
        picos = (m >= cv2.dilate(m, nucleo)) & (m >= umbrales[c])
        ys, xs = np.nonzero(picos)
        if len(xs) > k:
            orden = np.argsort(-m[ys, xs])[:k]
            ys, xs = ys[orden], xs[orden]
        for y, x in zip(ys, xs):
            cx = (x + float(desp[0, y, x])) * STRIDE
            cy = (y + float(desp[1, y, x])) * STRIDE
            w = math.exp(min(8.0, float(tam[0, y, x]))) * STRIDE
            h = math.exp(min(8.0, float(tam[1, y, x]))) * STRIDE
            res.append((clases[c], float(m[y, x]), cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return res


def _iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def _contenida(a, b):
    """Fracción de la caja menor que queda dentro de la otra."""
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    menor = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return ix * iy / menor if menor > 0 else 0.0


def suprimir(detecciones, iou=0.5, contenida=0.7):
    """Supresión de no máximos por clase y entre clases excluyentes (tercer / primer ángulo). También descarta una
    detección casi contenida en otra mejor del mismo grupo (la misma «A» con dos cajas de distinto tamaño)."""
    grupo = {}
    for a, b in PARES_EXCLUYENTES:
        grupo[a] = grupo[b] = a
    salida = []
    for d in sorted(detecciones, key=lambda d: -d[1]):
        g = grupo.get(d[0], d[0])
        if all(grupo.get(e[0], e[0]) != g or (_iou(d[2:], e[2:]) < iou and _contenida(d[2:], e[2:]) < contenida)
               for e in salida):
            salida.append(d)
    return salida


def detectar_gris(gris, px_mm, forward, clases, umbrales, px_mm_red=6.0, mosaico=MOSAICO, solape=SOLAPE, fijo=False):
    """Detecta símbolos en una imagen en escala de grises (papel claro).

    px_mm: resolución de la imagen. forward(x) recibe float32 [1, 1, H, W] (tinta = 1) y devuelve [1, C+4, H/4, W/4].
    fijo: cada mosaico se completa hasta mosaico × mosaico (el modelo ONNX tiene entrada fija para OpenCV DNN).
    Devuelve [(clase, puntaje, x0, y0, x1, y1)] en píxeles de la imagen original.
    """
    f = px_mm_red / px_mm if px_mm else 1.0
    if abs(f - 1) > 0.03:
        gris = cv2.resize(gris, (max(32, round(gris.shape[1] * f)), max(32, round(gris.shape[0] * f))),
                          interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
    else:
        f = 1.0
    tinta = (255 - gris).astype(np.float32) / 255.0
    H, W = tinta.shape
    paso = mosaico - solape
    margen = solape // 2
    ys = list(range(0, max(1, H - solape), paso)) if H > mosaico else [0]
    xs = list(range(0, max(1, W - solape), paso)) if W > mosaico else [0]
    salida = []
    for y0 in ys:
        for x0 in xs:
            bloque = tinta[y0:y0 + mosaico, x0:x0 + mosaico]
            h, w = bloque.shape
            h32, w32 = (mosaico, mosaico) if fijo else (-(-h // 32) * 32, -(-w // 32) * 32)
            if (h32, w32) != (h, w):
                bloque = np.pad(bloque, ((0, h32 - h), (0, w32 - w)))
            res = forward(bloque[None, None])[0]
            # solo se conservan los centros del núcleo del mosaico: los cortados por el borde los ve el vecino
            lx0 = x0 + (margen if x0 > 0 else 0)
            ly0 = y0 + (margen if y0 > 0 else 0)
            lx1 = x0 + w - (margen if x0 + w < W else 0)
            ly1 = y0 + h - (margen if y0 + h < H else 0)
            for c, s, a, b, cc, d in decodificar(res, clases, umbrales):
                cx, cy = x0 + (a + cc) / 2, y0 + (b + d) / 2
                if lx0 <= cx < lx1 and ly0 <= cy < ly1:
                    salida.append((c, s, (x0 + a) / f, (y0 + b) / f, (x0 + cc) / f, (y0 + d) / f))
    return suprimir(salida)


def detectar(gris, px_mm, umbral_minimo=None, candidatos=None):
    """Detecciones del modelo incluido: [{clase, confianza, caja_px, debil}]. Lista vacía si no hay modelo.

    candidatos: {clase: umbral} para devolver también detecciones bajo el umbral del modelo, marcadas «debil»: quien las
    usa debe confirmarlas con otra evidencia (simbolos.py). Sirve para símbolos que el modelo puntúa bajo fuera de los
    planos con que se entrenó, como las soldaduras de un plano impreso reducido."""
    if not disponible():
        return []
    datos = info()
    clases = datos["clases"]
    del_modelo = {c: max(umbral_minimo or 0, datos["umbrales"].get(c, 0.3)) for c in clases}
    umbrales = [min(del_modelo[c], (candidatos or {}).get(c, del_modelo[c])) for c in clases]
    res = detectar_gris(gris, px_mm, _forward_opencv, clases, umbrales, datos.get("px_mm", 6.0),
                        datos.get("mosaico", MOSAICO), datos.get("solape", SOLAPE), fijo=True)
    return [{"clase": c, "confianza": round(s, 3), "caja_px": (a, b, cc, d), "debil": s < del_modelo[c]}
            for c, s, a, b, cc, d in res]
