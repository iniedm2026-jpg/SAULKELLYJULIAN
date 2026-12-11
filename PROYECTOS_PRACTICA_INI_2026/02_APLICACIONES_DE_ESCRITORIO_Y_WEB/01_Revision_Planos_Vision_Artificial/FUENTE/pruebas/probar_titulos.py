"""Títulos que la aplicación no mostraba aunque el plano los tiene (2.6.1).

1. La «Verificación general de planos» de la versión 1 leía el cajetín con el lector antiguo, que solo toma el título
   si lleva la etiqueta «TÍTULO»/«TITLE»: los planos de la ACP lo escriben sin ella y el análisis decía «No se encontró
   la etiqueta Título del plano». La lista queda inactiva: no se ofrece al analizar ni al reanalizar, y la predeterminada
   es la de la Guía ACP 2025.
2. «LISTADO DE PARTES DE LA BASE A» (AutoCAD, palabra por palabra bajo el encabezado) es el título de la lista de partes:
   H-02 decía «Lista sin título».
3. El 5806-A-I-M-3828 (sin etiqueta de título) se lee con su título y su número con la lista DM.

  py -3.12 pruebas\\probar_titulos.py
"""
from __future__ import annotations

import re
import sqlite3
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from rvp import documento, lista_dm, reglas_dm, tablas  # noqa: E402
from rvp.criterios import LISTA_PREDETERMINADA  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.documento import normalizar  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

fallas = []


def comprobar(condicion, texto):
    print(("  ok   " if condicion else "  FALLA ") + texto)
    if not condicion:
        fallas.append(texto)


print("Listas de verificación")
with tempfile.TemporaryDirectory(prefix="rvp_titulos_") as carpeta:
    db = BaseDatos(carpeta)  # base nueva
    activas = [l["nombre"] for l in db.listas(solo_activas=True)]
    comprobar(LISTA_PREDETERMINADA["nombre"] not in activas, "base nueva: la lista general no se ofrece")
    comprobar(db.nombre_lista(db.lista_predeterminada()) == lista_dm.NOMBRES_PERFIL[lista_dm.PERFIL_GUIA],
              "base nueva: la predeterminada es la Guía ACP 2025")
    # base de una versión anterior con la lista general activa y predeterminada
    db.con.execute("UPDATE listas SET activa = 1, predeterminada = CASE WHEN nombre = ? THEN 1 ELSE 0 END",
                   (LISTA_PREDETERMINADA["nombre"],))
    db.con.commit()
    db.con.close()
    db = BaseDatos(carpeta)
    activas = [l["nombre"] for l in db.listas(solo_activas=True)]
    comprobar(LISTA_PREDETERMINADA["nombre"] not in activas, "base anterior: la lista general queda inactiva")
    comprobar(db.nombre_lista(db.lista_predeterminada()) == lista_dm.NOMBRES_PERFIL[lista_dm.PERFIL_GUIA],
              "base anterior: la predeterminada pasa a la Guía ACP 2025")
    db.con.close()

print("Título de la lista de partes")
for titulo in ("LISTADO DE PARTES", "LISTADO DE PARTES DE LA BASE A", "LISTA DE PARTES PARA ENSAMBLE", "PARTS LIST"):
    comprobar(re.search(tablas.TITULO_LISTA, normalizar(titulo)) is not None, f"«{titulo}» es título de lista")
comprobar(re.search(tablas.TITULO_LISTA, normalizar("LISTA DE PLANOS")) is None, "«LISTA DE PLANOS» no lo es")

print("Cajetín sin etiqueta de título (5806-A-I-M-3828)")
pdf = RAIZ / "pruebas" / "reales" / "5806-A-I-M-3828-55_0.pdf"
if pdf.exists():
    config = dict(CONFIG_PREDETERMINADA, ocr_contraste=False)
    with tempfile.TemporaryDirectory(prefix="rvp_titulos_") as carpeta:
        doc = documento.cargar(pdf, Path(carpeta), config, lambda t: None)
        ctx = reglas_dm.ContextoDM(doc, {}, config)
        hoja = doc.hojas[0]
        reglas_dm.preparar_hoja(ctx, hoja)
        datos = {k: v.get("valor", "") for k, v in hoja.datos_rotulo.items()}
    comprobar(datos.get("titulo") == "ATLANTIC LOCKS COMPLEX / CONDUIT VALVE / OPERATOR LINK ASSEMBLY",
              f"título: {datos.get('titulo')!r}")
    comprobar(datos.get("numero_plano") == "5806-A-I-M-3828", f"número: {datos.get('numero_plano')!r}")
else:
    print("  (sin el PDF de prueba: se omite)")

print()
print("TODO PASA" if not fallas else f"{len(fallas)} FALLA(S)")
sys.exit(1 if fallas else 0)
