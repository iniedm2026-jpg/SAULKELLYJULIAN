"""Ciclo de aprendizaje del piloto (CLAUDE.md §9 y §10).

- Decisiones: los hallazgos validados por el revisor se exportan con la ficha de DECISIONES.md, más fichas candidatas
  de criterio (criterios con falsas alarmas repetidas o con confirmaciones repetidas). No se cambian reglas solas:
  la incorporación es decisión explícita del senior.
- Base de verdad: plantilla Excel para que el senior registre su revisión independiente de cada plano (antes de ver
  la de la aplicación), importación a la base de datos y comparación: detectados, omisiones y falsas alarmas.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from .datos import ahora
from .documento import normalizar

AZUL = "003E6C"
RESULTADOS_VERDAD = ["Hallazgo", "Cumple", "No aplica", "No verificable"]
COLUMNAS_VERDAD = ["Número de plano", "Hoja", "Código", "Punto de la lista", "Nivel", "Resultado del senior",
                   "Descripción del hallazgo", "Zona (vista, detalle, tabla)", "Revisor", "Fecha"]


def _md(v):
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")


# ------------------------------------------------------------------ decisiones
def exportar_decisiones(db, ruta):
    """DECISIONES propuestas a partir de las validaciones (para incorporar al registro del proyecto)."""
    filas = db.validados()
    lineas = [f"# DECISIONES PROPUESTAS desde la aplicación ({datetime.now():%Y-%m-%d})", "",
              "Exportado de las validaciones registradas en la aplicación. **Cada fila es una propuesta**: el senior decide si se "
              "incorpora a `05_conocimiento/DECISIONES.md` (CLAUDE.md §9.4). No se borra el historial.", "",
              "| ID | Caso/rev | Hallazgo | Propuesta del asistente | Decisión del senior | Motivo | Fuente | Cambio realizado | "
              "Criterio afectado | Responsable y fecha |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i, h in enumerate(filas, 1):
        caso = f"{h.get('numero_plano') or h['archivo_nombre']} / rev {h.get('revision_declarada') or 'PENDIENTE'}"
        decision = {"Confirmado": "Confirmado", "Descartado": "Descartado (falsa alarma)", "Requiere datos": "Requiere datos"}.get(
            h["validacion"], h["validacion"])
        lineas.append(f"| DP-{i:03d} | {_md(caso)} | {_md(h['evidencia'][:200])} | {_md(h['recomendacion'][:160])} | {_md(decision)} | "
                      f"{_md(h['comentario'])} | {_md(h.get('fundamento'))} | PENDIENTE | {_md(h['criterio_codigo'])} | "
                      f"{_md(h['validado_por'])} {_md(h['fecha_validacion'][:10])} |")
    por_criterio = defaultdict(lambda: {"Confirmado": 0, "Descartado": 0, "Requiere datos": 0, "motivos": [], "criterio": ""})
    for h in filas:
        c = por_criterio[h["criterio_codigo"]]
        c[h["validacion"]] = c.get(h["validacion"], 0) + 1
        c["criterio"] = h["criterio"]
        if h["validacion"] == "Descartado" and h["comentario"]:
            c["motivos"].append(h["comentario"])
    lineas += ["", "## Fichas candidatas de criterio", "",
               "Ficha: ID | versión | estado | familia y tipo de dibujo | condición de aplicación | regla observable | por qué | "
               "fuente/edición/sección | caso y revisión de origen | ejemplo antes/después | excepciones | validado por y fecha | criterio sustituido", ""]
    n = 0
    for codigo, c in sorted(por_criterio.items()):
        if c["Descartado"] >= 2:
            n += 1
            lineas.append(f"- **CC-{n:03d} · {codigo}** ({c['criterio']}): {c['Descartado']} falsas alarmas y {c['Confirmado']} confirmaciones. "
                          f"Proponer ajuste de la regla o excepción. Motivos: {'; '.join(c['motivos'][:5])}.")
        elif c["Confirmado"] >= 2 and c["Descartado"] == 0:
            n += 1
            lineas.append(f"- **CC-{n:03d} · {codigo}** ({c['criterio']}): {c['Confirmado']} confirmaciones sin falsas alarmas. "
                          "Candidato a criterio validado (probar en un caso distinto antes de validarlo, CLAUDE.md §9.6).")
    if n == 0:
        lineas.append("- Aún no hay suficientes validaciones para proponer cambios de criterio.")
    Path(ruta).write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return Path(ruta), len(filas)


# ------------------------------------------------------------------ base de verdad
def plantilla_verdad(ruta, criterios, planos):
    """Excel para la revisión independiente del senior: una fila por plano y punto de la lista."""
    libro = Workbook()
    ws = libro.active
    ws.title = "Base de verdad"
    ws.append(COLUMNAS_VERDAD)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=AZUL)
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for plano in planos:
        for crit in criterios:
            if crit["tipo"] in ("guarda", "ia") or crit["tipo"].startswith("juego_"):
                continue
            ws.append([plano, 1, crit["codigo"], crit["descripcion"], crit.get("nivel", ""), "", "", "", "", ""])
    validacion = DataValidation(type="list", formula1='"' + ",".join(RESULTADOS_VERDAD) + '"', allow_blank=True)
    ws.add_data_validation(validacion)
    validacion.add(f"F2:F{ws.max_row}")
    for i, ancho in enumerate([16, 6, 8, 70, 11, 18, 60, 24, 16, 12], 1):
        ws.column_dimensions[get_column_letter(i)].width = ancho
    for fila in ws.iter_rows(min_row=2):
        for c in fila:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ayuda = libro.create_sheet("Instrucciones")
    for linea in (
            "Revisión independiente del senior (CLAUDE.md §9.1): complete esta hoja ANTES de ver los resultados de la aplicación.",
            "Resultado del senior: Hallazgo, Cumple, No aplica o No verificable. Las filas en blanco no se importan.",
            "Si hay dos hallazgos del mismo punto en un plano, duplique la fila.",
            "Importe el archivo en la aplicación: Aprendizaje → Importar base de verdad.",
            "La comparación cuenta: detectados (ambos Hallazgo), omisiones (solo el senior) y falsas alarmas (solo la aplicación)."):
        ayuda.append([linea])
    ayuda.column_dimensions["A"].width = 130
    libro.save(str(ruta))
    return Path(ruta)


def importar_verdad(db, ruta, reemplazar=True):
    libro = load_workbook(str(ruta), data_only=True)
    ws = libro["Base de verdad"] if "Base de verdad" in libro.sheetnames else libro.active
    encabezado = [str(c.value or "").strip() for c in ws[1]]
    indice = {n: encabezado.index(n) for n in COLUMNAS_VERDAD if n in encabezado}
    if "Número de plano" not in indice or "Código" not in indice or "Resultado del senior" not in indice:
        raise ValueError("El archivo no tiene las columnas de la plantilla de base de verdad.")
    filas = []
    for fila in ws.iter_rows(min_row=2, values_only=True):
        resultado = str(fila[indice["Resultado del senior"]] or "").strip()
        if resultado not in RESULTADOS_VERDAD:
            continue
        valor = lambda n: fila[indice[n]] if n in indice else ""  # noqa: E731
        filas.append({"numero_plano": str(valor("Número de plano") or "").strip(), "hoja": valor("Hoja") or 0,
                      "criterio_codigo": str(valor("Código") or "").strip(), "resultado": resultado,
                      "descripcion": str(valor("Descripción del hallazgo") or ""), "zona": str(valor("Zona (vista, detalle, tabla)") or ""),
                      "autor": str(valor("Revisor") or ""), "fecha": str(valor("Fecha") or "") or ahora()})
    if reemplazar:
        for numero in {f["numero_plano"] for f in filas}:
            db.borrar_verdad(numero)
    db.guardar_verdad(filas, Path(ruta).name)
    return len(filas)


def _clave_numero(v):
    return normalizar(v or "").replace(" ", "")


def comparar_verdad(db):
    """Por plano con base de verdad y su análisis más reciente: detectados, omisiones, falsas alarmas y coincidencias."""
    verdad = defaultdict(list)
    for v in db.verdad():
        verdad[_clave_numero(v["numero_plano"])].append(v)
    analisis = {}
    for a in db.analisis():
        n = _clave_numero(a.get("numero_plano") or a.get("numero_declarado"))
        if n in verdad and n not in analisis and a["tipo"] != "juego":
            analisis[n] = a
    filas, totales = [], defaultdict(int)
    for numero, items in sorted(verdad.items()):
        a = analisis.get(numero)
        if not a:
            filas.append({"numero": numero, "analisis": "", "estado": "Sin análisis en la aplicación"})
            continue
        app = defaultdict(set)
        for h in db.hallazgos(a["id"]):
            app[h["criterio_codigo"]].add(h["resultado"])
        detectados, omisiones, falsas, coincidencias, sin_dato = [], [], [], [], []
        codigos_senior = set()
        for v in items:
            codigos_senior.add(v["criterio_codigo"])
            resultados_app = app.get(v["criterio_codigo"], set())
            if v["resultado"] == "Hallazgo":
                (detectados if "Hallazgo" in resultados_app else omisiones).append(v["criterio_codigo"])
            elif v["resultado"] in ("Cumple", "No aplica"):
                if "Hallazgo" in resultados_app:
                    falsas.append(v["criterio_codigo"])
                else:
                    coincidencias.append(v["criterio_codigo"])
            else:
                sin_dato.append(v["criterio_codigo"])
        no_evaluados = sorted(c for c, r in app.items() if "Hallazgo" in r and c not in codigos_senior)
        fila = {"numero": numero, "analisis": a["codigo"], "estado": "Comparado", "detectados": sorted(set(detectados)),
                "omisiones": sorted(set(omisiones)), "falsas_alarmas": sorted(set(falsas)), "coincidencias": len(set(coincidencias)),
                "sin_evaluar_senior": no_evaluados}
        filas.append(fila)
        for k in ("detectados", "omisiones", "falsas_alarmas"):
            totales[k] += len(fila[k])
        totales["coincidencias"] += fila["coincidencias"]
    d, o, f = totales["detectados"], totales["omisiones"], totales["falsas_alarmas"]
    totales["sensibilidad"] = round(d / (d + o), 3) if d + o else None
    totales["precision"] = round(d / (d + f), 3) if d + f else None
    return filas, dict(totales)


def exportar_comparacion(filas, totales, ruta):
    libro = Workbook()
    ws = libro.active
    ws.title = "Comparación"
    ws.append(["Plano", "Análisis", "Estado", "Detectados", "Omisiones", "Falsas alarmas", "Coincidencias (Cumple/No aplica)",
               "Hallazgos de la app sin evaluar por el senior"])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=AZUL)
    for f in filas:
        ws.append([f["numero"], f["analisis"], f["estado"], ", ".join(f.get("detectados", [])), ", ".join(f.get("omisiones", [])),
                   ", ".join(f.get("falsas_alarmas", [])), f.get("coincidencias", ""), ", ".join(f.get("sin_evaluar_senior", []))])
    ws.append([])
    ws.append(["Totales", "", "", totales.get("detectados", 0), totales.get("omisiones", 0), totales.get("falsas_alarmas", 0),
               totales.get("coincidencias", 0)])
    ws.append(["Sensibilidad (detectados / hallazgos del senior)", totales.get("sensibilidad")])
    ws.append(["Precisión (detectados / hallazgos de la app evaluados)", totales.get("precision")])
    ws.append(["Nota: con pocos planos estas cifras no demuestran capacidad general (CLAUDE.md §10)."])
    for i, ancho in enumerate([16, 24, 22, 30, 30, 30, 18, 40], 1):
        ws.column_dimensions[get_column_letter(i)].width = ancho
    libro.save(str(ruta))
    return Path(ruta)
