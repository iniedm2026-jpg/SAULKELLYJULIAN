# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Figura 09: miniaturas dibujadas por el propio Bambu Studio al abrir y re-guardar cada 3MF entregado.
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, 'scripts')
from figlib import frame, font
from produce3 import names

ns = names()
tiles = {}
for n in ns:
    im = Image.open('an/bambu_render/%s_plate_1.png' % n).convert('RGBA')
    bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    d = ImageDraw.Draw(bg); d.text((10, 8), n.replace('piece_', ''), fill='black', font=font(34, True))
    tiles[n] = np.array(bg)
grid = [np.hstack([tiles['piece_c%d_r%d' % (c, r)] for r in range(10, 0, -1)]) for c in (3, 2, 1)]
img = np.vstack(grid)
frame(img[..., ::-1], '09 - Vista de preparacion de Bambu Studio (render propio de Bambu al abrir y guardar cada proyecto)',
      'Miniaturas generadas por Bambu Studio 02.08.02.61 a partir de los 3MF entregados: las franjas rojas horizontales y las zonas locales se ven sin laminar. Orden de la panoramica: c3 arriba, r10 a la izquierda.',
      legend=True).save('deliver3/COMPARATIVAS/09_vista_preparacion_bambu.png', optimize=True)
print('ok', img.shape)
