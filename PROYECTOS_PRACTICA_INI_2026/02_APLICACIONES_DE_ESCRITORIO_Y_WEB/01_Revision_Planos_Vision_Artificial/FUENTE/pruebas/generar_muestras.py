"""Genera planos sintéticos de prueba (PDF, imagen escaneada y DXF) en pruebas/muestras."""
import math
import random
import sys
from pathlib import Path

import fitz

SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "muestras"
MM = 72 / 25.4


def r(x0, y0, x1, y1):
    return fitz.Rect(x0 * MM, y0 * MM, x1 * MM, y1 * MM)


def texto(p, x, y, t, mm=3.0, oc=0):
    p.insert_text((x * MM, y * MM), t, fontsize=mm * MM / 0.72, fontname="helv", oc=oc)


def firma(p, x0, y0, ancho, alto, semilla):
    random.seed(semilla)
    puntos = []
    for i in range(40):
        t = i / 39
        puntos.append(fitz.Point((x0 + ancho * t) * MM,
                                 (y0 + alto / 2 + math.sin(t * 9 + semilla) * alto * 0.35 + random.uniform(-1, 1)) * MM))
    for a, b in zip(puntos, puntos[1:]):
        p.draw_line(a, b, color=(0, 0, 0.4), width=1.6)


def hoja(pdf, ancho, alto, datos, ocg_elec=0, ocg_def=0):
    p = pdf.new_page(width=ancho * MM, height=alto * MM)
    p.draw_rect(r(20, 10, ancho - 10, alto - 10), color=(0, 0, 0), width=2.5)  # marco
    tx0, ty0 = ancho - 10 - 190, alto - 10 - 120
    p.draw_rect(r(tx0, ty0, ancho - 10, alto - 10), color=(0, 0, 0), width=1.8)  # rótulo
    filas = [ty0, ty0 + 20, ty0 + 40, ty0 + 60, ty0 + 80, alto - 10]
    for y in filas[1:-1]:
        p.draw_line(fitz.Point(tx0 * MM, y * MM), fitz.Point((ancho - 10) * MM, y * MM), width=1)
    c1, c2 = tx0 + 70, tx0 + 125
    for y0, y1 in ((filas[2], filas[3]), (filas[3], filas[4]), (filas[4], filas[5])):
        p.draw_line(fitz.Point(c1 * MM, y0 * MM), fitz.Point(c1 * MM, y1 * MM), width=1)
        p.draw_line(fitz.Point(c2 * MM, y0 * MM), fitz.Point(c2 * MM, y1 * MM), width=1)
    texto(p, tx0 + 2, ty0 + 6, "PROYECTO:", 2.5)
    texto(p, tx0 + 2, ty0 + 15, datos["proyecto"], 4)
    texto(p, tx0 + 2, ty0 + 26, "TÍTULO:", 2.5)
    texto(p, tx0 + 2, ty0 + 35, datos["titulo"], 4)
    texto(p, tx0 + 2, ty0 + 46, "PLANO No.", 2.5)
    texto(p, tx0 + 2, ty0 + 56, datos["numero"], 5)
    texto(p, c1 + 2, ty0 + 46, "REV.", 2.5)
    texto(p, c1 + 2, ty0 + 56, datos["rev"], 5)
    texto(p, c2 + 2, ty0 + 46, "ESCALA", 2.5)
    texto(p, c2 + 2, ty0 + 56, datos["escala"], 4)
    texto(p, tx0 + 2, ty0 + 66, "FECHA", 2.5)
    texto(p, tx0 + 2, ty0 + 76, datos["fecha"], 3.5)
    texto(p, c1 + 2, ty0 + 66, "HOJA", 2.5)
    texto(p, c1 + 2, ty0 + 76, datos["hoja"], 3.5)
    texto(p, c2 + 2, ty0 + 66, "DISEÑÓ", 2.5)
    texto(p, c2 + 2, ty0 + 76, "A. RÍOS", 3.5)
    for i, (x, etiqueta, nombre) in enumerate(((tx0, "DIBUJADO", datos["dibujo"]), (c1, "REVISADO", datos["reviso"]),
                                              (c2, "APROBADO", datos["aprobo"]))):
        texto(p, x + 2, ty0 + 86, etiqueta, 2.5)
        if nombre:
            texto(p, x + 2, alto - 13, nombre, 3)
        if datos["firmas"] and i > 0 and nombre:
            firma(p, x + 6, ty0 + 90, 40, 14, i)
    # bloque de revisiones encima del rótulo
    by0 = ty0 - 8 - 10 * (len(datos["revisiones"]) + 1)
    p.draw_rect(r(tx0, by0, ancho - 10, ty0 - 8), width=1)
    for k in range(1, len(datos["revisiones"]) + 1):
        y = by0 + 10 * k
        p.draw_line(fitz.Point(tx0 * MM, y * MM), fitz.Point((ancho - 10) * MM, y * MM), width=0.8)
    for x in (tx0 + 15, tx0 + 45, ancho - 30):
        p.draw_line(fitz.Point(x * MM, by0 * MM), fitz.Point(x * MM, (ty0 - 8) * MM), width=0.8)
    texto(p, tx0 + 3, by0 + 7, "REV.", 2.5)
    texto(p, tx0 + 18, by0 + 7, "FECHA", 2.5)
    texto(p, tx0 + 48, by0 + 7, "DESCRIPCIÓN", 2.5)
    texto(p, ancho - 27, by0 + 7, "POR", 2.5)
    for k, (rv, fecha, desc) in enumerate(datos["revisiones"], 1):
        y = by0 + 10 * k + 7
        texto(p, tx0 + 5, y, rv, 2.5)
        if fecha:
            texto(p, tx0 + 18, y, fecha, 2.5)
        texto(p, tx0 + 48, y, desc, 2.5)
        texto(p, ancho - 27, y, "JP", 2.5)
    if datos["sello"]:
        cx, cy, rad = tx0 - 35, alto - 45, 22
        p.draw_circle(fitz.Point(cx * MM, cy * MM), rad * MM, color=(0, 0, 0), width=2)
        p.draw_circle(fitz.Point(cx * MM, cy * MM), (rad - 4) * MM, color=(0, 0, 0), width=1)
        texto(p, cx - 13, cy - 4, "INGENIERO", 3)
        texto(p, cx - 15, cy + 2, "ELECTRICISTA", 3)
        texto(p, cx - 11, cy + 8, "LIC. 0000", 3)
    # contenido del dibujo
    random.seed(len(datos["numero"]))
    for i in range(6):
        x = 60 + i * 80
        p.draw_line(fitz.Point(x * MM, 60 * MM), fitz.Point(x * MM, (alto - 160) * MM), width=0.6, oc=ocg_elec)
        p.draw_circle(fitz.Point(x * MM, 50 * MM), 5 * MM, width=0.8)
        texto(p, x - 1.5, 52, str(i + 1), 3.5)
    for i in range(12):
        x, y = 70 + random.random() * 400, 80 + random.random() * (alto - 260)
        p.draw_rect(r(x, y, x + 25, y + 15), width=1, oc=ocg_elec)
        texto(p, x + 2, y + 9, f"TAB-{i + 1:02d}", 2.5, oc=ocg_elec)
    if ocg_def:
        p.draw_rect(r(30, 30, 40, 40), width=0.5, oc=ocg_def)
    if datos["notas"]:
        texto(p, ancho - 205, 25, "NOTAS GENERALES:", 3.5)
        for k, n in enumerate(["DIMENSIONES EN MILÍMETROS SALVO INDICACIÓN.", "VERIFICAR MEDIDAS EN SITIO.",
                               "VER ESPECIFICACIONES TÉCNICAS DEL PROYECTO."], 1):
            texto(p, ancho - 205, 25 + k * 6, f"{k}. {n}", 2.5)
        texto(p, ancho - 205, 60, "LEYENDA", 3.5)
        texto(p, ancho - 205, 66, "TAB = TABLERO ELÉCTRICO", 2.5)
    for extra in datos.get("extras", []):
        texto(p, *extra)
    return p


BASE = {
    "proyecto": "AMPLIACIÓN SUBESTACIÓN DE PRUEBA", "titulo": "DIAGRAMA UNIFILAR GENERAL", "numero": "E-101",
    "rev": "B", "escala": "1:100", "fecha": "15/09/2026", "hoja": "1 DE 1", "dibujo": "J. PÉREZ", "reviso": "M. GÓMEZ",
    "aprobo": "R. DÍAZ", "firmas": True, "sello": True, "notas": True,
    "revisiones": [("A", "01/08/2026", "EMISIÓN PARA REVISIÓN"), ("B", "15/09/2026", "ATENCIÓN DE COMENTARIOS")],
}


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    # 1. Plano correcto con capas
    pdf = fitz.open()
    elec = pdf.add_ocg("E-ELEC-TABLEROS", on=True)
    defp = pdf.add_ocg("DEFPOINTS", on=False)
    hoja(pdf, 841, 594, BASE, elec, defp)
    pdf.save(SALIDA / "E-101_RevB.pdf")
    # 2. Plano con errores sembrados
    errores = dict(BASE, numero="E-201", rev="C", aprobo="", sello=False, firmas=False, hoja="1 DE 3",
                   revisiones=[("A", "01/08/2026", "EMISIÓN PARA REVISIÓN"), ("B", "", "ATENCIÓN DE COMENTARIOS")],
                   extras=[(300, 200, "BORRADOR", 25), (100, 300, "CABLE POR DEFINIR", 3), (100, 320, "detalle 1", 1.2),
                           (100, 324, "detalle 2", 1.2)])
    pdf = fitz.open()
    hoja(pdf, 800, 500, errores)
    pdf.save(SALIDA / "E-102_RevB.pdf")
    # 3. Escaneo (imagen sin texto vectorial)
    pdf = fitz.open(SALIDA / "E-101_RevB.pdf")
    pix = pdf[0].get_pixmap(dpi=200, colorspace=fitz.csGRAY)
    pix.set_dpi(200, 200)
    pix.save(SALIDA / "E-101_RevB_escaneado.png")
    # 4. Juego de planos con lista de planos (falta la hoja E-103)
    pdf = fitz.open()
    indice = dict(BASE, numero="E-100", titulo="ÍNDICE Y NOTAS", hoja="1 DE 2",
                  extras=[(60, 420, "LISTA DE PLANOS", 4), (60, 428, "E-100  ÍNDICE Y NOTAS", 3),
                          (60, 434, "E-101  DIAGRAMA UNIFILAR GENERAL", 3), (60, 440, "E-103  DETALLES DE PUESTA A TIERRA", 3)])
    hoja(pdf, 841, 594, indice)
    hoja(pdf, 841, 594, dict(BASE, hoja="2 DE 2"))
    pdf.save(SALIDA / "Juego_E-100_RevB.pdf")
    # 5. DXF con capas, atributos y referencia externa
    (SALIDA / "E-110_RevA.dxf").write_text(dxf_muestra(), encoding="utf-8")
    print("Muestras en", SALIDA)


def dxf_muestra():
    g = []

    def add(*pares):
        for c, v in pares:
            g.extend([str(c), str(v)])

    add((0, "SECTION"), (2, "HEADER"), (9, "$ACADVER"), (1, "AC1015"), (9, "$INSUNITS"), (70, 4), (0, "ENDSEC"))
    add((0, "SECTION"), (2, "TABLES"), (0, "TABLE"), (2, "LAYER"), (70, 5))
    for nombre, color, banderas in (("0", 7, 0), ("E-ELEC", 1, 0), ("A-MARCO", 7, 0), ("DEFPOINTS", 7, 0),
                                    ("E-OCULTA", -3, 0), ("TEMP", 2, 1)):
        add((0, "LAYER"), (2, nombre), (70, banderas), (62, color), (6, "CONTINUOUS"))
    add((0, "ENDTAB"), (0, "ENDSEC"))
    add((0, "SECTION"), (2, "BLOCKS"))
    add((0, "BLOCK"), (8, "0"), (2, "ROTULO"), (70, 2), (10, 0), (20, 0), (30, 0))
    for x0, y0, x1, y1 in ((0, 0, 190, 0), (190, 0, 190, 120), (190, 120, 0, 120), (0, 120, 0, 0), (0, 60, 190, 60)):
        add((0, "LINE"), (8, "0"), (10, x0), (20, y0), (11, x1), (21, y1))
    for etiqueta, x, y in (("PLANO No.", 2, 115), ("REV.", 100, 115), ("ESCALA", 2, 55), ("APROBADO", 100, 55)):
        add((0, "TEXT"), (8, "0"), (10, x), (20, y), (40, 2.5), (1, etiqueta))
    for tag, x, y in (("NUMERO", 2, 105), ("REVISION", 100, 105), ("ESCALA", 2, 45), ("APROBO", 100, 45)):
        add((0, "ATTDEF"), (8, "0"), (10, x), (20, y), (40, 4), (1, ""), (3, tag), (2, tag), (70, 0))
    add((0, "ENDBLK"), (8, "0"))
    add((0, "BLOCK"), (8, "0"), (2, "XREF-TOPOGRAFIA"), (70, 4), (10, 0), (20, 0), (30, 0), (1, "..\\TOPO\\TOPOGRAFIA.dwg"))
    add((0, "ENDBLK"), (8, "0"))
    add((0, "ENDSEC"))
    add((0, "SECTION"), (2, "ENTITIES"))
    for x0, y0, x1, y1 in ((0, 0, 841, 0), (841, 0, 841, 594), (841, 594, 0, 594), (0, 594, 0, 0)):
        add((0, "LINE"), (8, "A-MARCO"), (10, x0), (20, y0), (11, x1), (21, y1))
    for i in range(5):
        add((0, "CIRCLE"), (8, "E-ELEC"), (10, 100 + i * 120), (20, 400), (40, 20))
        add((0, "TEXT"), (8, "E-ELEC"), (10, 90 + i * 120), (20, 395), (40, 5), (1, f"M-{i + 1}"))
    add((0, "LINE"), (8, "0"), (10, 50), (20, 50), (11, 300), (21, 50))
    add((0, "LINE"), (8, "DEFPOINTS"), (10, 50), (20, 60), (11, 300), (21, 60))
    add((0, "LINE"), (8, "E-OCULTA"), (10, 50), (20, 70), (11, 300), (21, 70))
    add((0, "INSERT"), (8, "A-MARCO"), (66, 1), (2, "ROTULO"), (10, 641), (20, 10), (41, 1), (42, 1), (50, 0))
    for tag, valor, x, y in (("NUMERO", "E-110", 643, 115), ("REVISION", "A", 741, 115), ("ESCALA", "1:50", 643, 55), ("APROBO", "", 741, 55)):
        add((0, "ATTRIB"), (8, "A-MARCO"), (10, x), (20, y), (40, 4), (1, valor), (2, tag), (70, 0))
    add((0, "SEQEND"), (8, "A-MARCO"))
    add((0, "INSERT"), (8, "0"), (2, "XREF-TOPOGRAFIA"), (10, 0), (20, 0))
    add((0, "ENDSEC"), (0, "EOF"))
    return "\n".join(g) + "\n"


if __name__ == "__main__":
    main()
