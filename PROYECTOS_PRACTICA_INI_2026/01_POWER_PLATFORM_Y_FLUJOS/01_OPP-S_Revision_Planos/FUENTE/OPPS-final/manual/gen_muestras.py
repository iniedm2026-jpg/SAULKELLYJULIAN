"""Genera archivos de ejemplo (planta arquitectónica ficticia) para el proyecto de prueba del manual."""
import fitz
from PIL import Image, ImageDraw, ImageFont

OUT = "D:/ClaudeTemp/OPPS-final/manual/muestras"
import os
os.makedirs(OUT, exist_ok=True)


def fuente(t):
    for f in ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]:
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            pass
    return ImageFont.load_default()


def planta(titulo, salas, ancho=1600, alto=1100):
    im = Image.new("RGB", (ancho, alto), "white")
    d = ImageDraw.Draw(im)
    # Rejilla tenue
    for x in range(0, ancho, 50):
        d.line([(x, 0), (x, alto)], fill=(238, 242, 247))
    for y in range(0, alto, 50):
        d.line([(0, y), (ancho, y)], fill=(238, 242, 247))
    m = 80
    d.rectangle([m, m, ancho - m, alto - m - 90], outline="black", width=10)
    for (x0, y0, x1, y1, nombre) in salas:
        d.rectangle([x0, y0, x1, y1], outline="black", width=6)
        f = fuente(30)
        w = d.textlength(nombre, font=f)
        d.text(((x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - 18), nombre, fill=(40, 40, 40), font=f)
    # Puertas (arcos)
    for (cx, cy, r, a0, a1) in [(470, 600, 70, 270, 360), (900, 600, 70, 180, 270), (1210, 380, 60, 90, 180), (330, 380, 60, 0, 90)]:
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=(90, 90, 90), width=3)
    # Cuadro de título
    d.rectangle([m, alto - m - 80, ancho - m, alto - m], outline="black", width=4, fill=(246, 248, 251))
    d.text((m + 20, alto - m - 70), titulo, fill="black", font=fuente(34))
    d.text((m + 20, alto - m - 30), "Documento de ejemplo para el manual de usuario OPP-S", fill=(90, 90, 90), font=fuente(22))
    return im


salas1 = [(80, 80, 600, 600, "Oficina 101"), (600, 80, 1100, 380, "Sala de reuniones"), (1100, 80, 1520, 600, "Cuarto eléctrico"),
          (80, 600, 1520, 760, "Pasillo"), (600, 380, 1100, 600, "Recepción"), (80, 760, 600, 930, "Baños"), (600, 760, 1520, 930, "Taller")]
salas2 = [(80, 80, 700, 500, "Laboratorio"), (700, 80, 1520, 500, "Almacén"), (80, 500, 1520, 640, "Pasillo"),
          (80, 640, 760, 930, "Cuarto de control"), (760, 640, 1520, 930, "Oficina 201")]

img = planta("PLANTA BAJA - EDIFICIO DE EJEMPLO", salas1)
img.save(f"{OUT}/Planta_baja_ejemplo.png")
img2 = planta("PLANTA ALTA - EDIFICIO DE EJEMPLO", salas2)

doc = fitz.open()
for im, nombre in [(img, "p1"), (img2, "p2")]:
    ruta = f"{OUT}/_{nombre}.png"
    im.save(ruta)
    pag = doc.new_page(width=1600 * 0.6, height=1100 * 0.6)
    pag.insert_image(pag.rect, filename=ruta)
doc.save(f"{OUT}/Planos_ejemplo.pdf")
print("ok", os.listdir(OUT))
