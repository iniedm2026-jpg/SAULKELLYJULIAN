# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
Identificador de compilacion y manifiesto SHA-256 de la entrega.

El identificador sale del contenido de las fuentes, no de la fecha: dos
compilaciones del mismo codigo dan el mismo identificador y cualquier cambio lo
cambia. Permite comprobar que se esta ejecutando el binario recien generado.

    python generar_identificador.py [carpeta_de_la_distribucion]
"""
import datetime
import hashlib
import io
import json
import os
import sys

CARPETAS = ("app", "mapview", "processing", "video", "tests")
SUELTOS = ("main.py", "build.spec", "pruebas_aceptacion.py",
           "pruebas_entrega.py", "verificar_concordancia.py",
           "comprobar_empaquetado.py", "requirements.lock.txt")


def huella(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as fh:
        for t in iter(lambda: fh.read(1 << 20), b""):
            h.update(t)
    return h.hexdigest()


def piezas(raiz):
    fuera = []
    for carpeta in CARPETAS:
        base = os.path.join(raiz, carpeta)
        if not os.path.isdir(base):
            continue
        for b, dirs, fs in os.walk(base):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in sorted(fs):
                if f.endswith((".pyc", ".bak")):
                    continue
                r = os.path.join(b, f)
                fuera.append((os.path.relpath(r, raiz).replace("\\", "/"),
                              huella(r), os.path.getsize(r)))
    for n in SUELTOS:
        r = os.path.join(raiz, n)
        if os.path.isfile(r):
            fuera.append((n, huella(r), os.path.getsize(r)))
    return sorted(fuera)


def main():
    raiz = os.path.dirname(os.path.abspath(__file__))
    lista = piezas(raiz)
    resumen = hashlib.sha256()
    for ruta, h, _t in lista:
        resumen.update(ruta.encode("utf-8"))
        resumen.update(h.encode("ascii"))
    ident = resumen.hexdigest()[:12]

    datos = {
        "version": "6.1",
        "identificador": ident,
        "fecha_entrega": datetime.date.today().isoformat(),
        "python": "%d.%d.%d" % sys.version_info[:3],
        "arquitectura": "Windows x64",
        "archivos_fuente": len(lista),
        "base": "6.0 / 88152186d808",
    }
    destinos = [raiz]
    if len(sys.argv) > 1:
        destinos.append(os.path.join(sys.argv[1], "_internal"))
    for d in destinos:
        if not os.path.isdir(d):
            continue
        with io.open(os.path.join(d, "version.json"), "w",
                     encoding="utf-8") as fh:
            json.dump(datos, fh, ensure_ascii=False, indent=2)
        with io.open(os.path.join(d, "MANIFIESTO_FUENTES.txt"), "w",
                     encoding="utf-8", newline="\n") as fh:
            fh.write(u"SafePilot %s - manifiesto de fuentes\n" % datos["version"])
            fh.write(u"Identificador: %s\n" % ident)
            fh.write(u"Generado: %s\n" % datos["fecha_entrega"])
            fh.write(u"Archivos: %d\n\n" % len(lista))
            for ruta, h, t in lista:
                fh.write(u"%-56s %10d  %s\n" % (ruta, t, h))
    print("Identificador de compilacion: %s  (%d archivos de fuente)"
          % (ident, len(lista)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
