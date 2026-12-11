"""Lectura y validación de fechas (rvp/fechas.py): formatos de los planos 5029 y de los Anexos 32-34, errores típicos
del OCR de Windows y fechas imposibles. Uso: py -3.12 pruebas\\probar_fechas.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import fechas  # noqa: E402
from rvp.documento import corregir_ocr, normalizar  # noqa: E402
from rvp.extraccion import PATRON_FECHA  # noqa: E402
import re  # noqa: E402

# (texto, (día, mes, año) esperado o None, condición adicional)
CASOS = [
    ("24-JUN-2009", (24, 6, 2009), "formato DD-MMM-AAAA"),
    ("16-Nov-2016", (16, 11, 2016), ""),
    ("27-Ago-2024", (27, 8, 2024), ""),
    ("27-480-2024", (27, 8, 2024), "corregida"),  # Anexo 33: el OCR lee «Ago» como «480»
    ("l6-Nov-2O16", (16, 11, 2016), "corregida"),
    ("25 junio 2012", (25, 6, 2012), ""),  # Anexo 34
    ("25 de junio de 2012", (25, 6, 2012), ""),
    ("Ley 15 del 26 de Enero de 1959", (26, 1, 1959), ""),
    ("AUG. 27, 2009", (27, 8, 2009), "formato MMM DD, AAAA"),
    ("June 24 2009", (24, 6, 2009), ""),
    ("27/08/2024", (27, 8, 2024), "no ambigua"),
    ("08/27/2024", (27, 8, 2024), "no ambigua"),
    ("03/04/2024", (3, 4, 2024), "ambigua"),
    ("2024-08-27", (27, 8, 2024), ""),
    ("27.08.24", (27, 8, 2024), "año corto"),
    ("Agosto 2024", (None, 8, 2024), ""),
    ("31-SEP-2015", None, "inválida"),  # septiembre tiene 30 días
    ("29-FEB-2023", None, "inválida"),
    ("29-FEB-2024", (29, 2, 2024), ""),
    ("12-AGOSTQ-2020", (12, 8, 2020), "corregida"),
]
NO_SON_FECHA = ["4005-0040-M-0001", "5029-203", "1.125-7 UNC - 2B", "Hoja 1 de 4", "SK-55-17", "8.126", "1/2 in",
                "LICENCIA No. 2018-016-004", "ISO 2768-mK", "M8 X 1.25", "3/16\" - 24 UNC"]


def main():
    fallos = 0
    for texto, esperado, condicion in CASOS:
        f = fechas.leer(texto)
        if esperado is None:
            ok = f is not None and not f.valida
            detalle = f.problema if f else "no se leyó"
        else:
            ok = f is not None and f.valida and (f.dia, f.mes, f.anio) == esperado
            detalle = f"{f.dia}/{f.mes}/{f.anio} {f.formato}" + (f" corregida «{f.corregida}»" if f.corregida else "") if f else "no se leyó"
            if ok and condicion == "corregida":
                ok = bool(f.corregida)
            elif ok and condicion == "ambigua":
                ok = f.ambigua
            elif ok and condicion == "no ambigua":
                ok = not f.ambigua
            elif ok and condicion == "año corto":
                ok = f.anio_corto
            elif ok and condicion.startswith("formato"):
                ok = f.formato == condicion.split(" ", 1)[1]
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} {texto!r:36} → {detalle}")
    for texto in NO_SON_FECHA:
        ok = not fechas.buscar(texto) and not re.search(PATRON_FECHA, normalizar(texto))
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} {texto!r:36} no es fecha")
    # el OCR corrige la fecha dentro del texto, con el estilo del plano
    for crudo, esperado in (("27-480-2024", "27-Ago-2024"), ("Fecha: 2O-JUN-2009", "Fecha: 20-JUN-2009"),
                            ("4005-0040-M-OOOI", "4005-0040-M-0001")):
        obtenido = corregir_ocr(crudo)
        ok = obtenido == esperado
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} OCR {crudo!r} → {obtenido!r}")
    # el patrón estricto ubica las fechas de los planos
    for texto in ("24-JUN-2009", "25 DE JUNIO DE 2012", "AUG 27, 2009", "AGOSTO 2024", "27/08/2024"):
        ok = re.search(PATRON_FECHA, normalizar(texto)) is not None
        fallos += not ok
        print(f"{'OK   ' if ok else 'FALLA'} patrón {texto!r}")
    print("OK" if not fallos else f"FALLA ({fallos})")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
