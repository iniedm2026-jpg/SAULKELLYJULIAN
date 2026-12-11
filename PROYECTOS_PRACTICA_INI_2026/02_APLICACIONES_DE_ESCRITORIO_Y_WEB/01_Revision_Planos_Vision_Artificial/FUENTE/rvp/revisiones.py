"""Espacio de las revisiones de cada hoja: dónde está la revisión del plano y qué dice (2.6.2).

Cada plano registra su revisión en uno de dos lugares, o en los dos:
- la tabla de revisiones (REV. · FECHA · DESCRIPCIÓN · responsables), sobre el cajetín (5029, 5184, 5806, A-I-M) o
  dentro de él (formato ACP 2025: Anexos 32-33, Draga AAZ); con filas o vacía (emisión inicial, sin revisiones);
- la casilla «REV.» del cajetín (Cocolí «UA»).

``ubicar`` ubica ese espacio aunque esté vacío: la tabla completa, con sus filas vacías (las líneas verticales que separan
sus columnas llegan hasta la primera fila), y la casilla. Así la aplicación muestra y marca en la hoja dónde van las
revisiones, y distingue «la tabla está vacía» (el plano no registra revisiones) de «no se encontró» (la lectura falló o
el plano no la tiene). La revisión vigente es la de la casilla o, sin casilla, la fila más reciente de la tabla; con la
tabla vacía y sin casilla no hay revisión escrita: no se supone ninguna (que sea la emisión inicial es una inferencia).
"""
from __future__ import annotations

from .extraccion import orden_revision
from .vision import union

# separación máxima entre dos tramos de una misma línea vertical (un PDF la parte en un tramo por fila)
_HUECO = 0.002
# la tabla no se extiende más allá de esta fracción del alto de la hoja (una línea del marco o de una vista no es de ella)
_MAXIMO = 0.35


def _verticales(lineas, x0, x1):
    """Líneas verticales entre x0 y x1 unidas en tramos continuos: {x redondeada: [(ya, yb)]}."""
    por_x = {}
    for ln in lineas:
        if isinstance(ln[0], str) or abs(ln[0] - ln[2]) > 1e-4 or not x0 < ln[0] < x1:
            continue
        por_x.setdefault(round(ln[0] / 0.0015), []).append((min(ln[1], ln[3]), max(ln[1], ln[3])))
    salida = {}
    for x, tramos in por_x.items():
        unidos = []
        for a, b in sorted(tramos):
            if unidos and a <= unidos[-1][1] + _HUECO:
                unidos[-1][1] = max(unidos[-1][1], b)
            else:
                unidos.append([a, b])
        salida[x] = unidos
    return salida


def caja_bloque(hoja, tabla):
    """Caja de la tabla de revisiones con sus filas vacías: hasta donde llegan las líneas que separan sus columnas por
    dentro (los bordes exteriores pueden ser del cajetín o del marco). Sin líneas, la caja de la tabla leída."""
    caja = tabla.get("caja")
    enc = tabla.get("encabezado_caja") or caja
    if not caja or not enc or not hoja.lineas or tabla.get("giro"):
        return caja  # una tabla girada en la hoja (a lo largo del margen) tiene sus columnas en horizontal: se deja como está
    x0, x1 = caja[0], caja[2]
    margen = 0.03 * (x1 - x0)
    ym = (enc[1] + enc[3]) / 2
    arriba, abajo = [], []
    for tramos in _verticales(hoja.lineas, x0 + margen, x1 - margen).values():
        tramo = next(((a, b) for a, b in tramos if a - _HUECO <= ym <= b + _HUECO), None)
        if tramo:
            arriba.append(tramo[0])
            abajo.append(tramo[1])
    if len(arriba) < 2:  # una sola línea interior puede ser de un dibujo que cruza la tabla
        return caja
    arriba.sort()
    abajo.sort()
    y0, y1 = arriba[len(arriba) // 2], abajo[len(abajo) // 2]  # la mediana: una línea más larga no la estira
    if y1 - y0 > _MAXIMO:
        return caja
    return union([caja, (x0, min(y0, caja[1]), x1, max(y1, caja[3]))])


def ubicar(hoja):
    """Resumen del espacio de revisiones de la hoja (se guarda con el análisis y lo usan las reglas y la aplicación)."""
    tabla = next((t for t in hoja.tablas if t["tipo"] == "revisiones"), None)
    casilla = hoja.datos_rotulo.get("revision") or {}
    de_casilla = bool(casilla) and casilla.get("origen") != "tabla de revisiones"
    filas = [r for r in hoja.revisiones if (r.get("revision") or "").strip()]
    caja_tabla = caja_bloque(hoja, tabla) if tabla else None
    if tabla is not None and caja_tabla:
        tabla["caja_bloque"] = tuple(caja_tabla)
    caja_casilla = casilla.get("caja") if de_casilla else None
    ultima = max((r["revision"].strip() for r in filas), key=orden_revision, default="")
    if de_casilla and casilla.get("valor"):
        vigente, fuente = casilla["valor"], "casilla REV. del cajetín"
    elif ultima:
        vigente, fuente = ultima, "fila más reciente de la tabla de revisiones"
    else:
        vigente, fuente = "", ""
    if filas:
        estado = "con revisiones"
    elif tabla is not None:
        estado = "tabla vacía"
    elif de_casilla:
        estado = "solo casilla"
    else:
        estado = "no encontrado"
    columnas = list((tabla or {}).get("columnas") or [])
    if estado == "con revisiones":
        texto = (f"Tabla de revisiones con {len(filas)} revisión(es): {', '.join(r['revision'].strip() for r in filas)}; "
                 f"vigente {vigente} ({fuente}).")
    elif estado == "tabla vacía":
        texto = ("Tabla de revisiones ubicada" + (f" (columnas {', '.join(columnas)})" if columnas else "")
                 + ", sin revisiones registradas" + (f"; la casilla REV. del cajetín indica {vigente}." if vigente else
                                                     ": el plano no escribe una revisión (emisión inicial, por inferencia)."))
    elif estado == "solo casilla":
        texto = (f"Casilla REV. del cajetín: {vigente or '(vacía)'}. El plano no tiene tabla de revisiones."
                 if vigente or casilla.get("etiqueta") else "")
    else:
        texto = "No se encontró la tabla de revisiones ni la casilla REV. del cajetín."
    return {"estado": estado, "encontrado": estado != "no encontrado", "vigente": vigente, "fuente": fuente,
            "tabla": tabla is not None, "columnas": columnas, "filas": len(filas),
            "caja_tabla": list(caja_tabla) if caja_tabla else None,
            "casilla": de_casilla, "caja_casilla": list(caja_casilla) if caja_casilla else None,
            "caja": list(c) if (c := union([x for x in (caja_tabla, caja_casilla) if x])) else None, "texto": texto}
