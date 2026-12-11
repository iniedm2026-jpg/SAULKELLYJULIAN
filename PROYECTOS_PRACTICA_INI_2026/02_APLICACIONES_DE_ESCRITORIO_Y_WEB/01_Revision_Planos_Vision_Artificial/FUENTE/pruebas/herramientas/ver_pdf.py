"""Herramienta para leer un PDF de plano a mano (verdad de las pruebas): datos, textos con posición y recortes ampliados.

Coordenadas: fracciones (0 a 1) de la página tal como se ve (con su /Rotate aplicado), x hacia la derecha, y hacia
abajo. Los mm también se miden en la página tal como se ve.

  py -3.12 pruebas\\herramientas\\ver_pdf.py info <pdf>
  py -3.12 pruebas\\herramientas\\ver_pdf.py texto <pdf> [x0 y0 x1 y1]        textos del PDF (si tiene capa de texto)
  py -3.12 pruebas\\herramientas\\ver_pdf.py recorte <pdf> x0 y0 x1 y1 [--dpi 200] [--girar 0|90|180|270] [--salida ruta.png]
  py -3.12 pruebas\\herramientas\\ver_pdf.py mosaico <pdf> [--filas 3] [--columnas 4] [--dpi 110] [--girar 0] [--carpeta dir]

«recorte» y «mosaico» guardan PNG para mirarlos (Read). Use --girar 90 cuando el dibujo está girado dentro de la hoja.
Ningún comando modifica el PDF.
"""
import argparse
import sys
import tempfile
from pathlib import Path

import fitz

MM = 25.4 / 72


def _abrir(ruta):
    doc = fitz.open(str(ruta))
    return doc, doc[0]


def info(args):
    doc, p = _abrir(args.pdf)
    r = p.rect
    trazos = len(p.get_drawings())
    texto = p.get_text()
    print(f"archivo: {Path(args.pdf).name}")
    print(f"hojas: {doc.page_count}  tamaño visible: {r.width * MM:.0f} x {r.height * MM:.0f} mm  /Rotate: {p.rotation}")
    print(f"productor: {doc.metadata.get('producer')}  creador: {doc.metadata.get('creator')}")
    print(f"caracteres de texto: {len(texto)}  imágenes: {len(p.get_images())}  trazos vectoriales: {trazos}")
    if not texto.strip():
        print("SIN CAPA DE TEXTO: el texto está dibujado (trazos) o es una imagen; hay que leerlo en los recortes.")


def texto(args):
    doc, p = _abrir(args.pdf)
    r = p.rect
    caja = fitz.Rect(*(v * (r.width if i % 2 == 0 else r.height) for i, v in enumerate(args.region))) if args.region else r
    datos = p.get_text("dict")
    filas = []
    for b in datos.get("blocks", []):
        for l in b.get("lines", []):
            dx, dy = l.get("dir", (1, 0))
            giro = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}.get((round(dx), round(dy)), -1)
            for s in l.get("spans", []):
                t = s.get("text", "").strip()
                if not t:
                    continue
                bb = fitz.Rect(s["bbox"]) * p.rotation_matrix
                if not caja.intersects(bb):
                    continue
                filas.append((bb.y0, bb.x0, t, bb, giro, s.get("size", 0)))
    for y, x, t, bb, giro, tam in sorted(filas):
        print(f"x={bb.x0 * MM:7.1f} y={bb.y0 * MM:7.1f} mm  ({bb.x0 / r.width:.3f},{bb.y0 / r.height:.3f})  giro={giro:3d}  "
              f"alto={tam * MM * 0.72:4.1f}mm  {t}")
    print(f"{len(filas)} textos")


def _render(p, region, dpi, girar):
    r = p.rect
    vis = fitz.Rect(region[0] * r.width, region[1] * r.height, region[2] * r.width, region[3] * r.height)
    pix = p.get_pixmap(dpi=dpi, clip=vis, alpha=False)  # el recorte se pide en la página tal como se ve
    if girar:
        import numpy as np
        from PIL import Image
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img = img.rotate(-girar, expand=True)  # girar en sentido horario
        return img
    return pix


def _guardar(img, ruta):
    if hasattr(img, "save") and not isinstance(img, fitz.Pixmap):
        img.save(str(ruta))
    else:
        img.save(str(ruta))


def recorte(args):
    doc, p = _abrir(args.pdf)
    img = _render(p, args.region, args.dpi, args.girar)
    salida = Path(args.salida) if args.salida else Path(tempfile.mkdtemp(prefix="recorte_")) / "recorte.png"
    salida.parent.mkdir(parents=True, exist_ok=True)
    _guardar(img, salida)
    print(salida)


def mosaico(args):
    doc, p = _abrir(args.pdf)
    carpeta = Path(args.carpeta) if args.carpeta else Path(tempfile.mkdtemp(prefix="mosaico_"))
    carpeta.mkdir(parents=True, exist_ok=True)
    solape = 0.03
    for f in range(args.filas):
        for c in range(args.columnas):
            x0 = max(0.0, c / args.columnas - solape)
            y0 = max(0.0, f / args.filas - solape)
            x1 = min(1.0, (c + 1) / args.columnas + solape)
            y1 = min(1.0, (f + 1) / args.filas + solape)
            ruta = carpeta / f"f{f}_c{c}.png"
            _guardar(_render(p, (x0, y0, x1, y1), args.dpi, args.girar), ruta)
            print(f"{ruta}  región ({x0:.2f},{y0:.2f})-({x1:.2f},{y1:.2f})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("info")
    a.add_argument("pdf")
    a = sub.add_parser("texto")
    a.add_argument("pdf")
    a.add_argument("region", nargs="*", type=float)
    a = sub.add_parser("recorte")
    a.add_argument("pdf")
    a.add_argument("region", nargs=4, type=float)
    a.add_argument("--dpi", type=int, default=200)
    a.add_argument("--girar", type=int, default=0, choices=(0, 90, 180, 270))
    a.add_argument("--salida")
    a = sub.add_parser("mosaico")
    a.add_argument("pdf")
    a.add_argument("--filas", type=int, default=3)
    a.add_argument("--columnas", type=int, default=4)
    a.add_argument("--dpi", type=int, default=110)
    a.add_argument("--girar", type=int, default=0, choices=(0, 90, 180, 270))
    a.add_argument("--carpeta")
    args = ap.parse_args()
    if getattr(args, "region", None) and len(args.region) not in (0, 4):
        sys.exit("La región son 4 números: x0 y0 x1 y1 (fracciones de la página)")
    {"info": info, "texto": texto, "recorte": recorte, "mosaico": mosaico}[args.cmd](args)


if __name__ == "__main__":
    main()
