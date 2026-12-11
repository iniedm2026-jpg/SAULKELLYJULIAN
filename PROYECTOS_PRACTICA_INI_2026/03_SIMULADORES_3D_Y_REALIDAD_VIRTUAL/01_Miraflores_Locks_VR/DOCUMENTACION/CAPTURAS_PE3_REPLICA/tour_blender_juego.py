# Lámina Tour 360 | Blender | Juego: mismas posiciones y direcciones (FOV vertical 70° del juego, 16:9)
import sys, os, math, json
REP = r'C:\Users\FABLAB\Music\MIRAFLORES LOCKS\PE3_FASE_01B_REPLICA_TOUR360'
sys.path.insert(0, os.path.join(REP, 'scripts'))
from comparar_tour360 import vista, D
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HF = math.degrees(2 * math.atan(math.tan(math.radians(35)) * 16 / 9))
SEL = [('C', '04_C_tras_la_puerta_hacia_el_norte', 0, 0), ('D', '06_D_galeria_hacia_el_sur', 180, 0), ('E', '08_E_nicho_oeste', 270, -7), ('F', '10_F_tablero_y_sala_celeste', 90, 0),
       ('G', '11_G_hacia_la_sala_de_maquinas', 270, 0), ('H', '12_H_sala_de_maquinas', 270, 0), ('M', '13_M_galeria_hacia_el_norte', 0, 0), ('N', '14_N_bahia_escotillas', 270, 0), ('P', '16_P_camara_del_cilindro', 270, 3)]
W, H = 480, 270
im = Image.new('RGB', (3 * (W + 6) + 120, 60 + len(SEL) * (H + 8)), 'white'); d = ImageDraw.Draw(im)
F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 20); F2 = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 16)
for k, t in enumerate(('TOUR 360 (original)', 'BLENDER (render)', 'JUEGO (captura real)')): d.text((125 + k * (W + 6), 20), t, fill='black', font=F)
for r, (n, cap, hdg, pit) in enumerate(SEL):
    info = D[n]; lon = info['lon_sur'] + (hdg - 180)
    org = np.asarray(Image.open(os.path.join(REP, 'COMPARACION_TOUR360', 'referencia_tour360', f"{info['panorama']}_equi.jpg")).convert('RGB'))
    bl = np.asarray(Image.open(os.path.join(REP, 'PANORAMAS_360_BLENDER', f'Blender_{n}_equi.jpg')).convert('RGB'))
    y = 55 + r * (H + 8)
    d.text((8, y + H // 2 - 10), f'Nodo {n}', fill='black', font=F2)
    im.paste(vista(org, lon, pit, HF, W, H), (120, y)); im.paste(vista(bl, lon, pit, HF, W, H), (120 + W + 6, y))
    im.paste(Image.open(os.path.join('juego', f'juego_{cap}.jpg')).convert('RGB').resize((W, H)), (120 + 2 * (W + 6), y))
im.save('LAMINA_TOUR_BLENDER_JUEGO.jpg', quality=86); print(im.size)
