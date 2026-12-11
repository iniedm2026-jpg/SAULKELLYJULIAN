# -*- coding: utf-8 -*-
"""Construye el documento técnico (docx). Uso: py construir_tecnico.py <salida.docx>"""
import sys

sys.path.insert(0, "D:/ClaudeTemp/InformeFinal/scripts")
from ooxml import Documento  # noqa: E402
from fuentes import xml_fuentes, POR_TAG  # noqa: E402
import tecnico_parte0, tecnico_marc, tecnico_opps, tecnico_cierre  # noqa: E402

try:
    import tecnico_planos
    planos = tecnico_planos.C
except ModuleNotFoundError:
    print("(falta tecnico_planos)")
    planos = []

contenido = (tecnico_parte0.C + tecnico_marc.C + tecnico_cierre.C4 + tecnico_opps.C + planos +
             tecnico_cierre.C7 + tecnico_cierre.C8 + [("marcador_inicio", "FinCuerpo"), ("marcador_fin", "FinCuerpo")] +
             tecnico_cierre.GLOSARIO + tecnico_cierre.REF)
doc = Documento(cuerpo_pt=11, interlineado=276, tabla_pt=9, after=120)
doc.procesar(contenido)
faltan = sorted(t for t in doc.citas_usadas if t not in POR_TAG)
if faltan:
    raise SystemExit("Citas sin fuente: " + ", ".join(faltan))
salida = sys.argv[1]
doc.guardar(salida, xml_fuentes(doc.citas_usadas), "Documento técnico de las soluciones", "Julián Fumarola",
            "Documento técnico complementario - Práctica profesional")
print(f"Tablas: {doc.ntabla} | Figuras: {doc.nfig} | Citas distintas: {len(doc.citas_usadas)} | {salida}")
