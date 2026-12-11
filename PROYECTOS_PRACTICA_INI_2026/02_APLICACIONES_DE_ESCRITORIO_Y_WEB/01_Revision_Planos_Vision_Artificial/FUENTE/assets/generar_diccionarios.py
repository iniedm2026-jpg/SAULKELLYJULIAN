"""Genera las listas de palabras para la revisión ortográfica (rvp/recursos/ortografia/*.txt.gz).

Expande diccionarios Hunspell (.dic + .aff) con sus reglas de prefijos y sufijos. Uso:
    py -3.12 assets\\generar_diccionarios.py <es|en> <archivo.dic> <archivo.aff>
Los diccionarios Hunspell en_US (SCOWL) y es_ES (RLA-ES) tienen licencias libres; se usan solo como lista de palabras.
"""
import gzip
import re
import sys
import unicodedata
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "rvp" / "recursos" / "ortografia"


def leer_reglas(ruta_aff):
    reglas = {}  # bandera -> (tipo, combinable, [(quitar, agregar, condición, banderas_extra)])
    flag_largo = False
    for linea in open(ruta_aff, encoding="utf-8", errors="ignore"):
        partes = linea.split()
        if not partes:
            continue
        if partes[0] == "FLAG" and len(partes) > 1 and partes[1] == "long":
            flag_largo = True
        if partes[0] in ("SFX", "PFX") and len(partes) >= 4:
            tipo, bandera = partes[0], partes[1]
            if bandera not in reglas and partes[2] in ("Y", "N") and len(partes) == 4:
                reglas[bandera] = (tipo, partes[2] == "Y", [])
                continue
            if bandera in reglas and len(partes) >= 5:
                quitar = "" if partes[2] == "0" else partes[2]
                agregar, _, extra = partes[3].partition("/")
                agregar = "" if agregar == "0" else agregar
                condicion = partes[4] if len(partes) > 4 else "."
                patron = re.compile((condicion + "$") if tipo == "SFX" else ("^" + condicion))
                reglas[bandera][2].append((quitar, agregar, patron, extra))
    return reglas, flag_largo


def banderas(texto, largo):
    if largo:
        return [texto[i:i + 2] for i in range(0, len(texto), 2)]
    return list(texto)


def aplicar(palabra, regla):
    tipo, _, items = regla
    salida = []
    for quitar, agregar, patron, _extra in items:
        if not patron.search(palabra):
            continue
        if tipo == "SFX":
            if quitar and not palabra.endswith(quitar):
                continue
            base = palabra[: len(palabra) - len(quitar)] if quitar else palabra
            salida.append(base + agregar)
        else:
            if quitar and not palabra.startswith(quitar):
                continue
            base = palabra[len(quitar):] if quitar else palabra
            salida.append(agregar + base)
    return salida


def expandir(ruta_dic, ruta_aff):
    reglas, largo = leer_reglas(ruta_aff)
    palabras = set()
    for i, linea in enumerate(open(ruta_dic, encoding="utf-8", errors="ignore")):
        if i == 0 and linea.strip().isdigit():
            continue
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        raiz, _, fl = linea.partition("/")
        raiz = raiz.split("\t")[0].strip()
        if not raiz:
            continue
        palabras.add(raiz)
        fls = banderas(fl.split()[0], largo) if fl else []
        sufijos = [f for f in fls if f in reglas and reglas[f][0] == "SFX"]
        prefijos = [f for f in fls if f in reglas and reglas[f][0] == "PFX"]
        con_sufijo = []
        for f in sufijos:
            nuevas = aplicar(raiz, reglas[f])
            con_sufijo += [(n, reglas[f][1]) for n in nuevas]
            palabras.update(nuevas)
        for f in prefijos:
            palabras.update(aplicar(raiz, reglas[f]))
            if reglas[f][1]:
                for n, combinable in con_sufijo:
                    if combinable:
                        palabras.update(aplicar(n, reglas[f]))
    return palabras


def sin_tildes(p):
    return "".join(c for c in unicodedata.normalize("NFKD", p) if not unicodedata.combining(c))


def main():
    idioma, dic, aff = sys.argv[1:4]
    palabras = expandir(dic, aff)
    normal = {sin_tildes(p).lower() for p in palabras if p.isalpha() and len(p) >= 2}
    DESTINO.mkdir(parents=True, exist_ok=True)
    with gzip.open(DESTINO / f"{idioma}.txt.gz", "wt", encoding="utf-8") as f:
        f.write("\n".join(sorted(normal)))
    print(idioma, len(normal), "palabras")


if __name__ == "__main__":
    main()
