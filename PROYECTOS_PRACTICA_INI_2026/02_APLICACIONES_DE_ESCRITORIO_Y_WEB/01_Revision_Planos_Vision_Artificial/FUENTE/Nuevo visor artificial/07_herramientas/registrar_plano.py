"""Registra un plano (PDF) en un caso y revisión, sin modificar el archivo de origen.

Uso (desde la raíz del proyecto):
    py -I 07_herramientas/registrar_plano.py <ruta_pdf> <caso> <revision> [--dpi 150]

Ejemplo:
    py -I 07_herramientas/registrar_plano.py "C:/entrada/4005-0040-M-0001.pdf" yoke A

Acciones:
  1. Crea 01_casos/<caso>/rev_<revision>/{original,render,zonas} y CONTEXTO.md del caso si falta.
  2. Copia el PDF a original/ (nunca sobrescribe; si existe con otro hash, aborta) y lo marca de solo lectura.
  3. Calcula SHA-256, número de hojas y tamaño de cada hoja.
  4. Renderiza cada hoja a PNG en render/ para revisión visual.
  5. Añade una fila a 00_control/INDICE.md con estado "recibido - sin revisar".

La revisión se toma tal como la indica el usuario o el cajetín; si se desconoce, use "PENDIENTE".
"""
import argparse
import datetime as dt
import hashlib
import os
import shutil
import stat
import sys
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parents[1]
PLANTILLA_CONTEXTO = RAIZ / "01_casos" / "_plantilla_caso" / "CONTEXTO.md"
INDICE = RAIZ / "00_control" / "INDICE.md"

# Tamaños de hoja de referencia (mm, lado mayor x lado menor) para identificar el formato.
FORMATOS = {
    "ARCH E": (1067, 762), "ARCH D": (914, 610), "ARCH C": (610, 457),
    "ANSI D": (864, 559), "ANSI C": (559, 432), "ANSI B": (432, 279), "ANSI A / Carta": (279, 216),
    "ISO A0": (1189, 841), "ISO A1": (841, 594), "ISO A2": (594, 420), "ISO A3": (420, 297),
    "ISO A4": (297, 210), "ISO B2": (707, 500),
}


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def formato_probable(w_mm, h_mm, tol=6):
    mayor, menor = max(w_mm, h_mm), min(w_mm, h_mm)
    for nombre, (a, b) in FORMATOS.items():
        if abs(mayor - a) <= tol and abs(menor - b) <= tol:
            return nombre
    return "no estándar"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("caso")
    ap.add_argument("revision")
    ap.add_argument("--dpi", type=int, default=150)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    origen = Path(a.pdf).resolve()
    caso = a.caso.strip().lower().replace(" ", "_")
    rev = a.revision.strip().upper().replace(" ", "_")
    dir_caso = RAIZ / "01_casos" / caso
    dir_rev = dir_caso / f"rev_{rev}"
    for sub in ("original", "render", "zonas"):
        (dir_rev / sub).mkdir(parents=True, exist_ok=True)

    contexto = dir_caso / "CONTEXTO.md"
    if not contexto.exists() and PLANTILLA_CONTEXTO.exists():
        contexto.write_text(PLANTILLA_CONTEXTO.read_text(encoding="utf-8").replace("<caso>", caso), encoding="utf-8")

    hash_origen = sha256(origen)
    destino = dir_rev / "original" / origen.name
    ya_registrado = destino.exists()
    if ya_registrado:
        if sha256(destino) != hash_origen:
            sys.exit(f"ABORTADO: ya existe {destino} con contenido distinto. Registre otra revisión.")
        print(f"Ya registrado (mismo hash): {destino}")
    else:
        shutil.copy2(origen, destino)
        os.chmod(destino, stat.S_IREAD)

    doc = fitz.open(destino)
    hojas = []
    for i, pag in enumerate(doc, start=1):
        w_mm, h_mm = pag.rect.width / 72 * 25.4, pag.rect.height / 72 * 25.4
        fmt = formato_probable(w_mm, h_mm)
        png = dir_rev / "render" / f"{destino.stem}_h{i:02d}_{a.dpi}dpi.png"
        if not png.exists():
            pag.get_pixmap(dpi=a.dpi).save(png)
        texto = len(pag.get_text().strip())
        hojas.append((i, round(w_mm), round(h_mm), fmt, pag.rotation, texto))
        print(f"Hoja {i}: {w_mm:.0f}x{h_mm:.0f} mm ({fmt}) rot={pag.rotation} | texto vectorial: {texto} car. | {png.name}")

    if ya_registrado:
        print("No se agrega fila al índice: el archivo ya estaba registrado.")
        return

    formatos = ", ".join(sorted({h[3] for h in hojas}))
    vectorial = "sí" if any(h[5] > 50 for h in hojas) else "no (posible escaneo: requiere revisión visual)"
    fila = (f"| {caso.upper()}-{rev}-{destino.stem[:20]} | 01_casos/{caso}/rev_{rev}/original/{destino.name} | {rev} | "
            f"{dt.date.today().isoformat()} | PENDIENTE | PENDIENTE | PENDIENTE | {len(hojas)} hojas; {formatos}; texto {vectorial} | "
            f"recibido - sin revisar | — | sha256 {hash_origen[:16]}… |\n")
    with open(INDICE, "a", encoding="utf-8") as f:
        f.write(fila)
    print(f"\nRegistrado en {INDICE.relative_to(RAIZ)}\nSHA-256: {hash_origen}")


if __name__ == "__main__":
    main()
