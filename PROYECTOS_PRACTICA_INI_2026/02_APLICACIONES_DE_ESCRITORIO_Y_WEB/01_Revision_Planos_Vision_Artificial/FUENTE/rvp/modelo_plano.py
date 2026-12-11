"""Persistencia del modelo del plano (modelo.json en la carpeta de cada análisis).

Guarda lo extraído de cada hoja (textos, vistas, cotas, tablas, notas con sus subnotas, tolerancias, cajetín, revisiones
con sus responsables, símbolos, globos, zonas del marco, unidades, orientación y el inventario de partes) para comparar
revisiones, analizar juegos de planos y mostrar el análisis sin volver a procesar los archivos.
Versión 2: cada texto lleva además su origen (pdf, idw, dxf u ocr) y su giro; las claves nuevas se agregan al final o
como claves nuevas, así un modelo de la versión 1 se sigue leyendo (quien lo usa toma .get con un valor por omisión).
"""
from __future__ import annotations

import json
from pathlib import Path

VERSION = 2


def _redondear(caja):
    return [round(float(v), 5) for v in caja] if caja else None


def a_json(v, decimales=5):
    """El valor listo para JSON: números de numpy a int o float, tuplas y conjuntos a listas, decimales redondeados y lo
    demás como texto. Así lo leído (hoja.lectura, cotas con su geometría) se guarda con sus números y no como «0.5»."""
    if v is None or isinstance(v, (str, bool, int)):
        return v
    if isinstance(v, float):
        return round(v, decimales) if v == v else None  # NaN no existe en JSON
    if isinstance(v, dict):
        return {str(k): a_json(x, decimales) for k, x in v.items()}
    if isinstance(v, (list, tuple, set, frozenset)):
        return [a_json(x, decimales) for x in v]
    try:
        import numpy as np
        if isinstance(v, np.bool_):
            return bool(v)
        if isinstance(v, np.integer):
            return int(v)
        if isinstance(v, np.floating):
            return a_json(float(v), decimales)
        if isinstance(v, np.ndarray):
            return a_json(v.tolist(), decimales)
    except ImportError:  # pragma: no cover
        pass
    return str(v)


def a_dict(doc, extra=None):
    """Modelo del documento. ``extra``: {número de hoja: {clave: valor}} con lo que se sabe fuera de la hoja (unidades con
    su origen, zonas del marco, tipo de plano)."""
    from . import partes  # revisiones con sus responsables
    hojas = []
    for h in doc.hojas:
        hoja = {
            "numero": h.numero, "ancho_mm": h.ancho_mm, "alto_mm": h.alto_mm, "imagen": Path(h.imagen).name,
            "texto_vectorial": h.texto_vectorial, "rotulo": _redondear(h.rotulo),
            # [texto, caja, altura, fuente, grupo, vista, fuera, origen, giro]: los dos últimos desde la versión 2
            "textos": [[t.texto, _redondear(t.caja), t.altura_mm, t.fuente, t.grupo, t.vista, t.fuera, t.origen,
                        round(float(t.rotacion or 0), 2)] for t in h.textos],
            # cada vista con la pieza escrita delante de su título («24C») y la razón de su escala escrita («3/4"=1'»
            # → «1:16»): así el juego relaciona vistas y piezas sin volver a leer el título
            "vistas": [dict({k: v for k, v in x.items() if k != "poligono"}, pieza=partes.pieza_de_vista(x),
                            escala_equivalente=partes.escala_equivalente(x)) for x in h.vistas],
            "cotas": h.cotas, "tablas": h.tablas, "notas": h.notas, "tolerancias": h.tolerancias,
            "datos_rotulo": h.datos_rotulo,
            "revisiones": [{k: v for k, v in r.items() if k != "caja"} for r in partes.revisiones(h)],
            "simbolos": h.simbolos, "globos": h.globos,
            "marco": _redondear(h.marco), "capa_ocr": h.capa_ocr, "lectura": h.lectura, "partes": h.partes,
        }
        hoja.update((extra or {}).get(h.numero, {}))
        hojas.append(a_json(hoja))
    return {"version": VERSION, "nombre": doc.nombre, "tipo": doc.tipo, "fuentes": a_json(doc.fuentes), "hojas": hojas}


def guardar(doc, carpeta, extra=None):
    ruta = Path(carpeta) / "modelo.json"
    ruta.write_text(json.dumps(a_dict(doc, extra), ensure_ascii=False, default=str), encoding="utf-8")
    return ruta


def cargar(carpeta):
    ruta = Path(carpeta) / "modelo.json"
    if not ruta.exists():
        return None
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
