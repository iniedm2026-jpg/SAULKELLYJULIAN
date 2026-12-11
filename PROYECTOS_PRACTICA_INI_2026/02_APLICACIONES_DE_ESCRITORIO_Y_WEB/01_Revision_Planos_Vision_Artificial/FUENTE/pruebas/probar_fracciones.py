"""Comprobación «Fracción» de las cotas (reporte.con_fracciones, 2.7.2).

Caso del 5029-207 (consulta del 2026-11-25): el hallazgo #11 (E-06, «8 de 18 cotas en fracciones») señalaba «1 3/4» en la
hoja, pero la pestaña Cotas la mostraba «Sin comprobaciones» y «R1/4 TYP.» como «Correcto». Ahora cada cota en fracciones
lleva la comprobación del punto E-06 de su hoja y su estado la refleja, según la validación vigente del hallazgo.
Uso: py -3.12 pruebas\\probar_fracciones.py
"""
import copy
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import reporte  # noqa: E402

OCR = {"nombre": "OCR", "estado": "Correcto", "texto": "el OCR lee lo mismo en la hoja impresa", "codigo": ""}


def cota(texto, tipo="Cota", estado="Sin comprobaciones", comprobaciones=()):
    return {"cota": texto, "tipo": tipo, "estado": estado, "comprobaciones": list(comprobaciones) + [dict(OCR)],
            "caja": [0.1, 0.1, 0.12, 0.11]}


def e06(hoja, resultado="Hallazgo", validacion="Pendiente", comentario="", numero=11, evidencia=""):
    return {"criterio_codigo": "E-06", "hoja": hoja, "resultado": resultado, "validacion": validacion,
            "comentario": comentario, "numero": numero,
            "evidencia": evidencia or "8 de 18 cotas en fracciones (46 3/4; 3 1/4; …)."}


RADIO_R = {"nombre": "Símbolo", "estado": "Correcto", "texto": "radio con «R»", "codigo": ""}
FORMATO = {"nombre": "Formato", "estado": "Correcto", "texto": "formato en pulgadas", "codigo": "E-05"}
VALOR = {"nombre": "Valor", "estado": "Con dudas", "texto": "«8X R»: radio sin valor numérico", "codigo": ""}

COTAS = [
    ("1", cota("1 3/4")),                                            # fracción sin otra regla
    ("1", cota("R1/4 TYP.", "Radio", "Correcto", [RADIO_R])),       # fracción que ya pasaba su comprobación
    ("1", cota("4X 1.313 ±.010", estado="Correcto", comprobaciones=[FORMATO])),  # decimal: no se toca
    ("1", cota("8X R", "Radio", "Con dudas", [VALOR])),             # sin fracción
    ("1", cota("1/2-13 UNC", estado="Sin comprobaciones")),          # rosca: E-06 no la cuenta
    ("1", cota("⌀1/2 THRU", "Nota de agujero")),                    # nota de agujero: E-06 no la cuenta
    ("1", cota("14/22")),                                            # no es una fracción de pulgada
    ("2", cota("3/4")),                                              # hoja sin el punto E-06
    ("3", cota("5/8")),                                              # hoja donde E-06 acepta las fracciones
]


def de(filas, texto, hoja="1"):
    return next(c for n, c in filas if c["cota"] == texto and n == hoja)


def fraccion(c):
    return next((x for x in c["comprobaciones"] if x.get("nombre") == "Fracción"), None)


def main():
    fallas = []
    original = copy.deepcopy(COTAS)
    aceptada = e06(3, "Cumple", numero=20, evidencia="1 cota(s) en fracciones, con tolerancia general de fracciones "
                                                    "declarada (±1/64). Práctica aceptada en planos históricos.")
    otros = [{"criterio_codigo": "E-05", "hoja": 1, "resultado": "Hallazgo", "validacion": "Pendiente", "numero": 10,
              "comentario": "", "evidencia": ""}]

    # pendiente de validar: las fracciones quedan «Revisar» con el número del hallazgo
    filas = reporte.con_fracciones(COTAS, [e06(1), aceptada] + otros)
    if COTAS != original:
        fallas.append("con_fracciones cambió las cotas guardadas")
    for texto in ("1 3/4", "R1/4 TYP."):
        c = de(filas, texto)
        x = fraccion(c)
        if c["estado"] != "Revisar" or not x or x["estado"] != "Revisar" or "#11" not in x["texto"] or x["codigo"] != "E-06":
            fallas.append(f"«{texto}» pendiente: {c['estado']} {x}")
        elif [y["nombre"] for y in c["comprobaciones"]][-1] != "OCR":
            fallas.append(f"«{texto}»: la comprobación de fracción debe ir antes de la lectura OCR")
    for texto, estado in (("4X 1.313 ±.010", "Correcto"), ("8X R", "Con dudas"), ("1/2-13 UNC", "Sin comprobaciones"),
                          ("⌀1/2 THRU", "Sin comprobaciones"), ("14/22", "Sin comprobaciones")):
        c = de(filas, texto)
        if fraccion(c) or c["estado"] != estado:
            fallas.append(f"«{texto}» no debería cambiar: {c['estado']} {fraccion(c)}")
    if fraccion(de(filas, "3/4", "2")):
        fallas.append("«3/4» de una hoja sin el punto E-06 no lleva la comprobación")
    c = de(filas, "5/8", "3")
    if c["estado"] != "Correcto" or (fraccion(c) or {}).get("estado") != "Correcto":
        fallas.append(f"«5/8» en una hoja que acepta fracciones: {c['estado']} {fraccion(c)}")
    resumen = reporte.resumen_cotas(filas)
    if not resumen.startswith("9 cotas leídas: 2 para revisar, 1 con dudas de lectura, 2 correctas y 4 sin comprobaciones"):
        fallas.append(f"resumen: {resumen}")

    # confirmado: sigue «Revisar» y lo dice
    x = fraccion(de(reporte.con_fracciones(COTAS, [e06(1, validacion="Confirmado")]), "1 3/4"))
    if not x or x["estado"] != "Revisar" or "confirmado" not in x["texto"]:
        fallas.append(f"confirmado: {x}")

    # descartado: la fracción queda aceptada con el motivo del revisor
    filas = reporte.con_fracciones(COTAS, [e06(1, validacion="Descartado", comentario="tamaños comerciales")])
    c = de(filas, "1 3/4")
    if c["estado"] != "Correcto" or "descartó" not in fraccion(c)["texto"] or "tamaños comerciales" not in fraccion(c)["texto"]:
        fallas.append(f"descartado: {c['estado']} {fraccion(c)}")

    # sin hallazgos (o sin el punto E-06): las cotas quedan como se guardaron
    if reporte.con_fracciones(COTAS, []) != COTAS or reporte.con_fracciones(COTAS, otros) != COTAS:
        fallas.append("sin el punto E-06 las cotas no deben cambiar")

    # filas_cotas: sin hallazgos, como antes; con hallazgos, con la comprobación
    a = {"datos_rotulo": {"1": {"verificacion": {"cotas": [c for n, c in COTAS if n == "1"]}}}}
    if reporte.filas_cotas(a) != [(n, c) for n, c in COTAS if n == "1"]:
        fallas.append("filas_cotas sin hallazgos cambió")
    if de(reporte.filas_cotas(a, [e06(1)]), "1 3/4")["estado"] != "Revisar":
        fallas.append("filas_cotas con hallazgos no agrega la comprobación")

    for f in fallas:
        print("FALLA:", f)
    print("Comprobación de fracción en las cotas (E-06): pendiente, confirmado, descartado, aceptada, roscas, notas de agujero "
          "y hojas sin el punto" + ("" if fallas else ": todo correcto"))
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
