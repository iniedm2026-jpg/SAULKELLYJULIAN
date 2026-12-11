# -*- coding: utf-8 -*-
"""Optimiza las imágenes del manual (las reduce a un ancho máximo) a partir del manifiesto que escribe generar.js.
Uso: py -I optimizar_imagenes.py _imagenes.json"""
import json, os, sys
from PIL import Image

def main(manifest):
    items = json.load(open(manifest, encoding='utf-8'))
    hechos = omitidos = 0
    for it in items:
        src, out, mx = it['src'], it['out'], it.get('max', 1600)
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
            omitidos += 1
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im = Image.open(src)
        if im.width > mx:
            im = im.resize((mx, round(im.height * mx / im.width)), Image.LANCZOS)
        ext = os.path.splitext(out)[1].lower()
        if ext in ('.jpg', '.jpeg'):
            if im.mode not in ('RGB', 'L'):
                im = im.convert('RGB')
            im.save(out, 'JPEG', quality=84, optimize=True, progressive=True)
        else:
            im.save(out, 'PNG', optimize=True)
        hechos += 1
    print('Imágenes: %d optimizadas, %d sin cambios' % (hechos, omitidos))

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1])
