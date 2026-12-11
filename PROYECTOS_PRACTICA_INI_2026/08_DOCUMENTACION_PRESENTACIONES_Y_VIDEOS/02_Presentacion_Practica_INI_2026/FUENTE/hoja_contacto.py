"""Hoja de contacto: py hoja_contacto.py salida.jpg columnas ancho_celda img1 img2 ... (respeta la orientación EXIF y rotula cada foto)."""
import sys, os
from PIL import Image, ImageOps, ImageDraw, ImageFont
salida, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fotos = sys.argv[4:]
h = int(w * 0.75)
filas = (len(fotos) + cols - 1) // cols
hoja = Image.new("RGB", (cols * w, filas * (h + 22)), "white")
d = ImageDraw.Draw(hoja)
try: fuente = ImageFont.truetype("arial.ttf", 15)
except Exception: fuente = ImageFont.load_default()
for i, f in enumerate(fotos):
    try:
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        im.thumbnail((w - 6, h - 6))
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        hoja.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
        d.text((x + 4, y + h + 2), f"{i+1}. {os.path.basename(f)[:40]}", fill="black", font=fuente)
    except Exception as e:
        print("error", f, e)
hoja.save(salida, quality=85)
print("ok", salida, len(fotos))
