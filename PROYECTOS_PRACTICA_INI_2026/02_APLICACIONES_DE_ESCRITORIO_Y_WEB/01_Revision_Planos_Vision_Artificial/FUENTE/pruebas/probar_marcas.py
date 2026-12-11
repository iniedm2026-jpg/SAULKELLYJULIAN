"""Marcas de los hallazgos sobre la hoja (marcas.py): cada número de la lista aparece en la hoja y ninguna etiqueta tapa
a otra.

Caso del 5029-207 (versión 2.4.0): cuatro hallazgos del cajetín con el mismo recuadro dibujaban su número en el mismo
lugar y solo se veía el último; los hallazgos sin zona no aparecían. Se prueba con zonas iguales, zonas que se tocan,
un hallazgo con varias zonas precisas, hallazgos sin zona, uno del documento completo y una zona en el borde de la hoja.
Uso: py -3.12 pruebas\\probar_marcas.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import marcas  # noqa: E402

CAJETIN = (0.69, 0.775, 0.977, 0.964)
REVISIONES = (0.694, 0.776, 0.976, 0.79)


def h(numero, caja=None, cajas=(), resultado="Hallazgo", hoja=1):
    return {"id": numero, "numero": numero, "caja": caja, "cajas": list(cajas), "resultado": resultado, "hoja": hoja,
            "prioridad": "Media"}


def medir(texto):
    return 9 * len(texto), 16


def main():
    hallazgos = [h(1, (0.91, 0.94, 0.97, 0.963)), h(2, CAJETIN), h(3, CAJETIN), h(4, REVISIONES), h(5, CAJETIN), h(6),
                 h(7, CAJETIN), h(8, (0.11, 0.31, 0.2, 0.36)), h(9, (0.0, 0.0, 0.05, 0.02)),
                 h(11, cajas=[(0.4, 0.4, 0.42, 0.41), (0.5, 0.5, 0.52, 0.51), (0.4, 0.4, 0.42, 0.41)]),
                 h(12, cajas=[(0.4, 0.4, 0.42, 0.41)]), h(13), h(14, (1.2, 0.5, 1.3, 0.6)),
                 h(15, resultado="No verificable", hoja=0), h(16, CAJETIN, resultado="No verificable"),
                 h(17, CAJETIN, resultado="Cumple"), h(18, CAJETIN, hoja=2)]
    fallas = []
    de_hoja = marcas.de_la_hoja(hallazgos, 1, primera=True)
    numeros = [x["numero"] for x in de_hoja]
    if 17 in numeros or 18 in numeros:
        fallas.append(f"se marcan hallazgos de otra hoja o que cumplen: {numeros}")
    if 15 not in numeros:
        fallas.append("el hallazgo del documento completo no se marca en la primera hoja")
    d = marcas.disponer(de_hoja, 2400, 1600, medir)
    etiquetas = d["etiquetas"] + [f for f in d["franja"] if f["hallazgo"]]
    vistos = {e["hallazgo"]["numero"] for e in etiquetas}
    faltan = sorted(set(numeros) - vistos)
    if faltan:
        fallas.append(f"números sin etiqueta en la hoja: {faltan}")
    rects = [e["rect"] for e in d["etiquetas"] + d["franja"]]
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if a[0] < b[2] - 0.5 and b[0] < a[2] - 0.5 and a[1] < b[3] - 0.5 and b[1] < a[3] - 0.5:
                fallas.append(f"etiquetas encimadas: {a} y {b}")
    for e in d["etiquetas"]:
        x0, y0, x1, y1 = e["rect"]
        if x0 < 0 or y0 < 0 or x1 > 2400 or y1 > 1600:
            fallas.append(f"etiqueta {e['texto']} fuera de la hoja: {e['rect']}")
    del_cajetin = [r for r in d["recuadros"] if tuple(round(v, 3) for v in (r["rect"][0] / 2400, r["rect"][1] / 1600)) ==
                   (round(CAJETIN[0], 3), round(CAJETIN[1], 3))]
    if len(del_cajetin) != 1 or sorted(x["numero"] for x in del_cajetin[0]["hallazgos"]) != [2, 3, 5, 7, 16]:
        fallas.append("los hallazgos con el mismo recuadro del cajetín no comparten un solo recuadro")
    once = [e for e in d["etiquetas"] if e["hallazgo"]["numero"] == 11]
    if len(once) != 2:
        fallas.append(f"el hallazgo con dos zonas precisas (una repetida) debería tener 2 etiquetas: {len(once)}")
    sin_zona = {f["hallazgo"]["numero"] for f in d["franja"] if f["hallazgo"]}
    if sin_zona != {6, 13, 14, 15}:
        fallas.append(f"en la franja deberían ir 6, 13, 14 (fuera del papel) y 15 (documento): {sorted(sin_zona)}")
    if any(f["rect"][3] > 0 for f in d["franja"]):
        fallas.append("la franja no queda sobre la hoja (y negativa)")
    for f in fallas:
        print("FALLA:", f)
    print(f"{len(numeros)} hallazgos marcados, {len(d['recuadros'])} recuadros, {len(d['etiquetas'])} etiquetas, "
          f"{len(sin_zona)} en la franja" + ("" if fallas else ": todo correcto"))
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
