"""PDF sintéticos para probar la lectura OCR de contraste (contraste.py) con planos que la aplicación no ha visto así.

A partir de los PDF reales de pruebas/reales (o de --reales) se crean, en la carpeta de salida:
- mixto/: el texto pasado a trazos (como las fuentes SHX de AutoCAD, que se imprimen como líneas) salvo el del cajetín
  (el cuarto inferior derecho de la hoja), que queda en la capa de texto, invisible sobre los trazos. Lo que no está en
  la capa de texto solo se puede leer con el OCR;
- capa_ilegible/: el texto pasado a trazos y una capa de texto invisible con los mismos textos en las mismas posiciones
  pero con las letras y cifras cambiadas (como un PDF con una fuente sin tabla de caracteres: se imprime bien y se
  extrae mal).
Los nombres de archivo son los de los originales: se miden con probar_reales.py --reales <carpeta>/mixto, que compara
con la verdad de pruebas/verdad.
Uso: py -3.12 pruebas\\pdf_sinteticos.py <carpeta de salida> [filtro] [--reales carpeta]
"""
import string
import sys
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parent.parent
CAJETIN = (0.62, 0.72)  # el texto con x0 y y0 desde estas fracciones de la hoja queda en la capa (mixto)
CAMBIO = str.maketrans(string.ascii_uppercase + string.ascii_lowercase + string.digits,
                       string.ascii_uppercase[7:] + string.ascii_uppercase[:7] + string.ascii_lowercase[7:]
                       + string.ascii_lowercase[:7] + string.digits[3:] + string.digits[:3])


def en_trazos(pagina):
    """Página nueva (en un documento nuevo) con el mismo dibujo y todo el texto convertido en trazos. Las imágenes (marcas
    de agua con máscara, logotipos) se quitan antes: MuPDF no vuelve a importar bien su máscara desde el SVG y la hoja
    sale negra."""
    with fitz.open() as copia:
        copia.insert_pdf(pagina.parent, from_page=pagina.number, to_page=pagina.number)
        p = copia[0]
        if p.get_images():
            p.add_redact_annot(p.rect)
            p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                               text=fitz.PDF_REDACT_TEXT_NONE)
        svg = p.get_svg_image(text_as_path=True)
    with fitz.open(stream=svg.encode("utf-8"), filetype="svg") as d:
        pdf = fitz.open("pdf", d.convert_to_pdf())
    return pdf


def tramos(pagina):
    """[(texto, origen, tamaño, giro)] de los tramos de texto de la página, como los escribió el CAD."""
    salida = []
    for b in pagina.get_text("rawdict")["blocks"]:
        for linea in b.get("lines", []):
            dx, dy = linea.get("dir", (1, 0))
            for s in linea.get("spans", []):
                texto = "".join(c["c"] for c in s.get("chars", []))
                if texto.strip():
                    salida.append((texto, s["origin"], s["size"], (dx, dy), s["bbox"]))
    return salida


def capa_invisible(pagina, lista, cambiar=False):
    """Escribe los tramos como texto invisible (modo 3) en sus posiciones; con ``cambiar``, con otras letras y cifras."""
    for texto, origen, tam, (dx, dy), _ in lista:
        if cambiar:
            texto = texto.translate(CAMBIO)
        giro = 0 if abs(dy) < 0.5 else (90 if dy < 0 else 270)
        try:
            pagina.insert_text(fitz.Point(origen), texto, fontsize=max(1.0, tam), fontname="helv", render_mode=3,
                               rotate=giro)
        except Exception:  # noqa: BLE001 - un carácter que la fuente no tiene: se omite ese tramo
            continue


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    salida = Path(args[0])
    reales = Path(args[args.index("--reales") + 1]) if "--reales" in args else RAIZ / "pruebas" / "reales"
    filtro = next((a.lower() for i, a in enumerate(args[1:], 1) if not a.startswith("--") and args[i - 1] != "--reales"), "")
    for sub in ("mixto", "capa_ilegible"):
        (salida / sub).mkdir(parents=True, exist_ok=True)
    for ruta in sorted(reales.glob("*.pdf")):
        if filtro not in ruta.stem.lower():
            continue
        with fitz.open(str(ruta)) as original:
            if not original[0].get_text().strip():
                print(f"{ruta.name}: sin capa de texto, se omite")
                continue
            for sub, cambiar in (("mixto", False), ("capa_ilegible", True)):
                nuevo = fitz.open()
                for pagina in original:
                    lista = tramos(pagina)
                    if sub == "mixto":
                        ancho, alto = pagina.rect.width, pagina.rect.height
                        lista = [x for x in lista if x[4][0] >= CAJETIN[0] * ancho and x[4][1] >= CAJETIN[1] * alto]
                    trazos = en_trazos(pagina)
                    nuevo.insert_pdf(trazos)
                    trazos.close()
                    capa_invisible(nuevo[-1], lista, cambiar)
                nuevo.save(str(salida / sub / ruta.name), garbage=3, deflate=True)
                nuevo.close()
        print(f"{ruta.name}: listo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
