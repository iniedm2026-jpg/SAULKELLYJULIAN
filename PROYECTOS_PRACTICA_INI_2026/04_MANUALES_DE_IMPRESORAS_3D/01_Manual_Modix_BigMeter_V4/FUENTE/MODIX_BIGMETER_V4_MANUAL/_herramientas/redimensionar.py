"""Redimensiona las imágenes del manual. Uso: py -I redimensionar.py trabajos.json resultado.json
Cada trabajo: {c, src, web (sin extensión), master (sin extensión)}.
Web ≤1200 px, maestra ≤1600 px. JPG de origen → JPG; PNG de origen → PNG si es liviano (capturas, esquemas),
si no, JPG sobre fondo blanco. Elimina metadatos EXIF (posibles datos de ubicación)."""
import io
import json
import os
import sys

from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 120_000_000


def plano(im):
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        fondo = Image.new('RGB', im.size, (255, 255, 255))
        fondo.paste(im, mask=im.split()[-1])
        return fondo
    return im.convert('RGB')


def guardar(im, base, maximo, calidad, es_png):
    im = im.copy()
    im.thumbnail((maximo, maximo), Image.LANCZOS)
    if es_png:
        buf = io.BytesIO()
        (im if im.mode in ('RGB', 'RGBA', 'L', 'LA') else im.convert('RGBA')).save(buf, 'PNG', optimize=True)
        if buf.tell() <= 450_000:
            with open(base + '.png', 'wb') as f:
                f.write(buf.getvalue())
            return base + '.png', im.size, buf.tell()
    buf = io.BytesIO()
    plano(im).save(buf, 'JPEG', quality=calidad, optimize=True, progressive=True)
    with open(base + '.jpg', 'wb') as f:
        f.write(buf.getvalue())
    return base + '.jpg', im.size, buf.tell()


def main():
    trabajos = json.load(open(sys.argv[1], encoding='utf-8'))
    salida = {}
    for t in trabajos:
        try:
            im = Image.open(t['src'])
            im = ImageOps.exif_transpose(im)
            es_png = t['src'].lower().endswith('.png')
            os.makedirs(os.path.dirname(t['master']), exist_ok=True)
            mf, (mw, mh), _ = guardar(im, t['master'], 1600, 90, es_png)
            wf, (w, h), b = guardar(im, t['web'], 1200, 82, es_png)
            salida[t['c']] = {'web': os.path.basename(wf), 'w': w, 'h': h, 'bytes': b,
                              'master': os.path.basename(mf), 'mw': mw, 'mh': mh}
        except Exception as e:  # noqa: BLE001
            print('ERROR', t['c'], t['src'], e, file=sys.stderr)
    json.dump(salida, open(sys.argv[2], 'w', encoding='utf-8'))
    print(len(salida), 'imágenes')


if __name__ == '__main__':
    main()
