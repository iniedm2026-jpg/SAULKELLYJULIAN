# -*- coding: utf-8 -*-
"""Prepara los logotipos y el favicon del manual a partir de los archivos oficiales, sin deformarlos.
- Modix: logo oficial (modix3d.com) → PNG con fondo transparente (mismo dibujo y proporción) y recorte del margen.
- Favicon: la «M» del logotipo oficial, centrada en un cuadrado transparente (32, 64, 180 y 512 px).
- ACP: copias de los logotipos institucionales reutilizados del proyecto anterior (sin cambios).
Uso: py -I preparar_logos.py <logo_modix.jpg> <hero.jpg>
"""
import sys
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
LOGOS_WEB = RAIZ / '02_Manual_Interactivo' / 'assets' / 'img' / 'logos'
LOGOS_MAESTROS = RAIZ / '03_Imagenes_Modix' / '23_Logos'


def transparente(im):
    """Convierte el fondo blanco en transparencia conservando el antialias (alfa = 255 - luminancia del blanco)."""
    im = im.convert('RGB')
    out = Image.new('RGBA', im.size)
    px = im.load(); po = out.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b = px[x, y]
            a = 255 - min(r, g, b)  # cuánto se aleja del blanco
            if a <= 6:
                po[x, y] = (255, 255, 255, 0)
            else:
                # recupera el color original antes de mezclarse con el blanco
                f = 255.0 / a
                po[x, y] = tuple(max(0, min(255, int(round(255 - (255 - c) * f)))) for c in (r, g, b)) + (a,)
    return out.crop(out.getbbox())


def main():
    logo = Image.open(sys.argv[1])
    LOGOS_WEB.mkdir(parents=True, exist_ok=True); LOGOS_MAESTROS.mkdir(parents=True, exist_ok=True)
    logo.convert('RGB').save(LOGOS_MAESTROS / 'Modix_Logo_oficial.jpg', quality=95)
    t = transparente(logo)
    t.save(LOGOS_MAESTROS / 'Modix_Logo_transparente.png')
    t.save(LOGOS_WEB / 'logo-modix.png')
    # Solo la palabra «Modix» (parte superior, sin el lema), para espacios reducidos.
    w, h = t.size
    rojo = t.crop((0, 0, w, int(h * 0.70)))
    rojo = rojo.crop(rojo.getbbox())
    rojo.save(LOGOS_WEB / 'logo-modix-palabra.png')
    # Favicon: primera letra «M» del logotipo.
    a = rojo.split()[3]
    cols = [any(a.getpixel((x, y)) > 40 for y in range(rojo.size[1])) for x in range(rojo.size[0])]
    ini = next(i for i in range(len(cols)) if cols[i])
    fin = next(i for i in range(ini + 1, len(cols)) if not cols[i])  # primer hueco tras la «M»
    m = rojo.crop((ini, 0, fin, rojo.size[1])); m = m.crop(m.getbbox())
    for s in (32, 64, 180, 512):
        lienzo = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        esc = (s * 0.86) / max(m.size)
        mm = m.resize((max(1, round(m.size[0] * esc)), max(1, round(m.size[1] * esc))), Image.LANCZOS)
        lienzo.paste(mm, ((s - mm.size[0]) // 2, (s - mm.size[1]) // 2), mm)
        nombre = 'favicon-modix.png' if s == 64 else f'favicon-modix-{s}.png'
        lienzo.save(LOGOS_WEB / nombre)
        if s == 512: lienzo.save(LOGOS_MAESTROS / 'Modix_favicon_512.png')
    # Color dominante del rojo del logotipo (para ajustar la paleta).
    from collections import Counter
    c = Counter(p[:3] for p in rojo.getdata() if p[3] == 255)
    print('Rojo dominante del logotipo:', '#%02X%02X%02X' % c.most_common(1)[0][0])
    # Imagen principal (render oficial V4) en dos tamaños.
    hero = Image.open(sys.argv[2]).convert('RGB')
    hero.save(RAIZ / '03_Imagenes_Modix' / '01_Fotografias_Generales' / 'BIG-Meter-V4_oficial.jpg', quality=92)
    for ancho, nombre in ((1080, 'hero-bigmeter-v4.jpg'), (480, 'hero-bigmeter-v4-480.jpg')):
        hh = hero.copy(); hh.thumbnail((ancho, ancho), Image.LANCZOS)
        hh.save(RAIZ / '02_Manual_Interactivo' / 'assets' / 'img' / nombre, quality=86, optimize=True, progressive=True)
    print('Logos, favicon e imagen principal listos.')


if __name__ == '__main__':
    main()
