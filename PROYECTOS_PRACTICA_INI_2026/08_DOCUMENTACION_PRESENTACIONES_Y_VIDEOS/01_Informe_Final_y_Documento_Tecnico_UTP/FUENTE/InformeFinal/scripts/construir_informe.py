# -*- coding: utf-8 -*-
"""Construye el informe final (docx). Uso: py construir_informe.py <salida.docx>"""
import importlib
import sys

sys.path.insert(0, "D:/ClaudeTemp/InformeFinal/scripts")
from ooxml import Documento  # noqa: E402
from fuentes import xml_fuentes, POR_TAG  # noqa: E402

partes = ["informe_parte1", "informe_p2_marc", "informe_p2_opps", "informe_p2_planos", "informe_p2_cierre", "informe_p3"]
contenido = []
for nombre in partes:
    try:
        m = importlib.import_module(nombre)
        contenido += m.C
    except ModuleNotFoundError as e:
        if e.name != nombre:
            raise
        print("(falta", nombre + ")")

doc = Documento(cuerpo_pt=12, interlineado=360, tabla_pt=10)
doc.procesar(contenido)
faltan = sorted(t for t in doc.citas_usadas if t not in POR_TAG)
if faltan:
    raise SystemExit("Citas sin fuente: " + ", ".join(faltan))
salida = sys.argv[1]
doc.guardar(salida, xml_fuentes(doc.citas_usadas), "Informe final de práctica profesional", "Julián Fumarola",
            "Trabajo de graduación - Práctica profesional")
print(f"Tablas: {doc.ntabla} | Figuras: {doc.nfig} | Citas distintas: {len(doc.citas_usadas)} | {salida}")
