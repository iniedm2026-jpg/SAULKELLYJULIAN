# -*- coding: utf-8 -*-
"""make_png_icon.py - icono de la app Android (mismo dibujo que el .exe: pasarela con barandal y brazos)."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'launcher'))
import make_icon  # noqa: E402

out = sys.argv[1]
os.makedirs(os.path.dirname(out), exist_ok=True)
n = 192
px = make_icon.draw(n)
img = Image.new('RGBA', (n, n))
img.putdata([c for row in px for c in row])
# fondo redondeado oscuro para que se vea en la biblioteca del visor
bg = Image.new('RGBA', (n, n), (16, 27, 39, 255))
bg.alpha_composite(img)
bg.save(out)
print('icono', out)
