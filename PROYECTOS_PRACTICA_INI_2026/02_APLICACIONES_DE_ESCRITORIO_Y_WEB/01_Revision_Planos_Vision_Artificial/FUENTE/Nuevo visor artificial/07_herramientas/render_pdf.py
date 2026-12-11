"""Renderiza hojas de un PDF a PNG para revisión visual, sin modificar el original.

Uso:
    py -I 07_herramientas/render_pdf.py <pdf> <carpeta_salida> [--dpi 200] [--paginas 1,3,5-7]
    py -I 07_herramientas/render_pdf.py <pdf> <carpeta_salida> --zona 3 0.5 0.5 1.0 1.0 --dpi 400

--zona P X0 Y0 X1 Y1 recorta la página P (1-based) con coordenadas relativas 0..1
(origen arriba-izquierda) para ampliar cajetín, lista de partes, notas, etc.

Requiere PyMuPDF (import fitz). Solo usa procesamiento local.
"""
import argparse
import hashlib
import sys
from pathlib import Path

import fitz


def parse_paginas(texto, total):
    if not texto:
        return list(range(1, total + 1))
    paginas = []
    for parte in texto.split(","):
        if "-" in parte:
            a, b = parte.split("-")
            paginas.extend(range(int(a), int(b) + 1))
        else:
            paginas.append(int(parte))
    return [p for p in paginas if 1 <= p <= total]


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("salida")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--paginas", default="")
    ap.add_argument("--zona", nargs=5, type=float, metavar=("P", "X0", "Y0", "X1", "Y1"))
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    pdf = Path(a.pdf)
    out = Path(a.salida)
    out.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf)
    print(f"{pdf.name} | páginas: {doc.page_count} | sha256: {sha256(pdf)}")

    if a.zona:
        p = int(a.zona[0])
        pag = doc[p - 1]
        r = pag.rect
        clip = fitz.Rect(r.x0 + a.zona[1] * r.width, r.y0 + a.zona[2] * r.height,
                         r.x0 + a.zona[3] * r.width, r.y0 + a.zona[4] * r.height)
        x0, y0, x1, y1 = (round(v * 100) for v in a.zona[1:])
        nombre = out / f"{pdf.stem[:40]}_h{p:02d}_z{x0}-{y0}-{x1}-{y1}_{a.dpi}.png"
        pag.get_pixmap(dpi=a.dpi, clip=clip).save(nombre)
        print(nombre)
        return

    for p in parse_paginas(a.paginas, doc.page_count):
        pag = doc[p - 1]
        w_in, h_in = pag.rect.width / 72, pag.rect.height / 72
        nombre = out / f"{pdf.stem}_p{p:03d}_{a.dpi}dpi.png"
        pag.get_pixmap(dpi=a.dpi).save(nombre)
        print(f"{nombre} | hoja {w_in:.2f}x{h_in:.2f} in ({w_in*25.4:.0f}x{h_in*25.4:.0f} mm) | rot {pag.rotation}")


if __name__ == "__main__":
    sys.exit(main())
