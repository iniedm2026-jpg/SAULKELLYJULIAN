"""Comparación entre dos revisiones del mismo plano (punto L-03 de la lista DM).

1. Imagen: las dos hojas se llevan al mismo tamaño, se alinean (desplazamiento por correlación de fase) y se restan;
   las zonas con diferencias se agrupan en recuadros. Se genera una imagen con lo eliminado en rojo y lo nuevo en azul.
2. Texto: textos y cotas que aparecen o desaparecen dentro de cada zona.
3. Tabla de revisiones: si hay cambios y no se agregó una fila nueva, el cambio no está declarado.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from . import imagenes
from .documento import normalizar
from .vision import union

LADO = 2400


def _cargar_gris(ruta, tamano=None):
    img = imagenes.leer(ruta)
    if tamano is not None:
        img = cv2.resize(img, tamano, interpolation=cv2.INTER_AREA)
    else:
        f = LADO / max(img.shape[:2])
        if f < 1:
            img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    return img


def diferencias(ruta_actual, ruta_anterior, salida=None, min_area=0.00002):
    """Zonas con cambios [(caja normalizada, píxeles)] e imagen de comparación opcional."""
    actual = _cargar_gris(ruta_actual)
    anterior = _cargar_gris(ruta_anterior, (actual.shape[1], actual.shape[0]))
    a = (actual < 160).astype(np.float32)
    b = (anterior < 160).astype(np.float32)
    try:
        (dx, dy), _ = cv2.phaseCorrelate(cv2.GaussianBlur(b, (0, 0), 2), cv2.GaussianBlur(a, (0, 0), 2))
    except cv2.error:
        dx = dy = 0.0
    if abs(dx) < actual.shape[1] * 0.05 and abs(dy) < actual.shape[0] * 0.05:
        m = np.float32([[1, 0, dx], [0, 1, dy]])
        b = cv2.warpAffine(b, m, (b.shape[1], b.shape[0]))
    # tolerancia de 1-2 píxeles: diferencias de antialias no cuentan
    nucleo = np.ones((3, 3), np.uint8)
    agregado = ((a > 0.5) & (cv2.dilate(b, nucleo) < 0.5)).astype(np.uint8)
    quitado = ((b > 0.5) & (cv2.dilate(a, nucleo) < 0.5)).astype(np.uint8)
    cambio = cv2.dilate(agregado | quitado, np.ones((15, 15), np.uint8))
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(cambio)
    alto, ancho = cambio.shape
    zonas = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < min_area * alto * ancho:
            continue
        zonas.append(((x / ancho, y / alto, (x + w) / ancho, (y + h) / alto), int(area)))
    zonas.sort(key=lambda z: -z[1])
    if salida:
        color = cv2.cvtColor(actual, cv2.COLOR_GRAY2BGR)
        color = (color * 0.35 + 165).astype(np.uint8)
        color[quitado > 0] = (40, 40, 220)
        color[agregado > 0] = (200, 110, 20)
        for (x0, y0, x1, y1), _ in zonas[:40]:
            cv2.rectangle(color, (int(x0 * ancho), int(y0 * alto)), (int(x1 * ancho), int(y1 * alto)), (0, 160, 255), 2)
        imagenes.guardar(salida, color)
    return zonas


def _textos(hoja_modelo):
    return [(normalizar(t[0]), t[1]) for t in hoja_modelo.get("textos", []) if not (len(t) > 6 and t[6])]


def _dentro(caja, zona, margen=0.01):
    cx, cy = (caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2
    return zona[0] - margen <= cx <= zona[2] + margen and zona[1] - margen <= cy <= zona[3] + margen


def hallazgos(ctx, crit, h):
    anterior = ctx.anterior
    previo = anterior.get("modelo") or {}
    carpeta_prev = Path(anterior.get("carpeta", ""))
    salida = []
    for hoja in ctx.doc.hojas:
        prev = next((x for x in previo.get("hojas", []) if x["numero"] == hoja.numero), None)
        if prev is None:
            salida.append(h(crit, "No verificable", hoja.numero, f"La revisión anterior ({anterior.get('codigo')}) no tiene la hoja {hoja.numero}.",
                            certeza="No verificable"))
            continue
        ruta_prev = carpeta_prev / "hojas" / prev["imagen"]
        destino = Path(hoja.imagen).parent.parent / "comparacion" / f"hoja_{hoja.numero:03d}.png"
        destino.parent.mkdir(exist_ok=True)
        zonas = diferencias(hoja.imagen, ruta_prev, destino) if ruta_prev.exists() else []
        actuales = Counter(t for t, _ in [(normalizar(t.texto), t.caja) for t in hoja.textos if not t.fuera])
        anteriores = Counter(t for t, _ in _textos(prev))
        nuevos = list((actuales - anteriores).elements())
        quitados = list((anteriores - actuales).elements())
        revs_prev = {r.get("revision") for r in prev.get("revisiones", [])}
        revs_nuevas = [r for r in hoja.revisiones if r.get("revision") not in revs_prev]
        if not zonas and not nuevos and not quitados:
            salida.append(h(crit, "Cumple", hoja.numero, f"Sin cambios respecto de {anterior.get('codigo')}.", certeza="Observable"))
            continue
        tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
        detalle = []
        if nuevos:
            detalle.append("textos nuevos: " + "; ".join(f"«{x}»" for x in nuevos[:8]))
        if quitados:
            detalle.append("textos eliminados: " + "; ".join(f"«{x}»" for x in quitados[:8]))
        resumen = f"{len(zonas)} zona(s) con cambios respecto de {anterior.get('codigo')}" + (f" ({'; '.join(detalle)})" if detalle else "") + "."
        if revs_nuevas:
            salida.append(h(crit, "Cumple", hoja.numero, resumen + " Revisión(es) nueva(s) en la tabla: " +
                            "; ".join(f"{r.get('revision')} {r.get('descripcion', '')}".strip() for r in revs_nuevas) +
                            ". Verifique que la descripción cubra todas las zonas marcadas.", union([z for z, _ in zonas[:20]]),
                            certeza="Inferencia", zona="Comparación de revisiones"))
        else:
            salida.append(h(crit, "Hallazgo", hoja.numero, resumen + " La tabla de revisiones no registra una revisión nueva.",
                            union([z for z, _ in zonas[:20]]) or (tabla or {}).get("caja"),
                            "Registre el cambio en la tabla de revisiones con su descripción, fecha y responsables.",
                            certeza="Observable", consecuencia="Un cambio no declarado puede pasar sin revisión ni aprobación.",
                            zona="Comparación de revisiones"))
        for (zona, area) in zonas[:8]:
            dentro_n = [x for x, c in [(normalizar(t.texto), t.caja) for t in hoja.textos] if _dentro(c, zona) and x in nuevos]
            dentro_q = [x for x, c in _textos(prev) if c and _dentro(c, zona) and x in quitados]
            texto = ("; ".join([f"antes «{x}»" for x in dentro_q[:3]] + [f"ahora «{x}»" for x in dentro_n[:3]])) or "cambio gráfico"
            salida.append(h(crit, "Hallazgo" if not revs_nuevas else "No verificable", hoja.numero, f"Zona modificada: {texto}.", zona,
                            "Confirme que el cambio está declarado y aprobado.", certeza="Observable" if dentro_n or dentro_q else "Inferencia",
                            prioridad="Baja", zona="Comparación de revisiones", origen="Visión"))
    return salida
