"""Crop and annotate Commons photos and Cura screenshots for the manual."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

S = sys.argv[1]
ORIG = os.path.join(S, 'dl', 'commons', 'orig')
SHOTS = os.path.join(S, 'cura', 'shots')
OUT = os.path.join(S, 'work', 'fig')
os.makedirs(OUT, exist_ok=True)

FB = 'C:/Windows/Fonts/segoeuib.ttf'
FR = 'C:/Windows/Fonts/segoeui.ttf'
NAVY = (31, 58, 95)
RED = (198, 40, 40)
AMBER = (224, 161, 0)


def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, size)


def label(d, text, target, box_xy, size, color=NAVY, anchor='left'):
    """Draw a label box at box_xy with a leader line to target."""
    f = font(size)
    pad = int(size * 0.35)
    bb = d.multiline_textbbox((0, 0), text, font=f, spacing=2)
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    x, y = box_xy
    if anchor == 'right':
        x = x - w
    # leader line from nearest box edge midpoint
    cx = x + w if target[0] > x + w else (x if target[0] < x else x + w / 2)
    cy = y + h / 2
    lw = max(3, size // 7)
    d.line([(cx, cy), target], fill=(255, 255, 255), width=lw + 4)
    d.line([(cx, cy), target], fill=color, width=lw)
    r = max(6, size // 4)
    d.ellipse([target[0] - r, target[1] - r, target[0] + r, target[1] + r], fill=color, outline='white', width=3)
    d.rounded_rectangle([x, y, x + w, y + h], radius=pad, fill=(255, 255, 255), outline=color, width=max(2, lw - 1))
    d.multiline_text((x + pad - bb[0], y + pad - bb[1]), text, font=f, fill=color, spacing=2)


def badge(d, n, xy, size, color=RED):
    f = font(size)
    r = int(size * 0.8)
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline='white', width=3)
    d.text((x, y), str(n), font=f, fill='white', anchor='mm')


def hl(d, box, color=RED, width=4):
    d.rounded_rectangle(box, radius=6, outline=color, width=width)


def save(im, name, maxw=None, quality=88):
    if maxw and im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    p = os.path.join(OUT, name)
    if name.endswith('.jpg'):
        im.convert('RGB').save(p, quality=quality, optimize=True)
    else:
        im.save(p, optimize=True)
    print(name, im.size)


# ---------------- Photos ----------------
fmn = Image.open(os.path.join(ORIG, '2018-11-15_Messe_formnext_Frankfurt_1128.jpg'))
k = fmn.width / 1200
crop = (round(283 * k), round(38 * k), round(926 * k), round(762 * k))
cover = fmn.crop(crop).convert('RGB')
cover = cover.resize((1500, round(cover.height * 1500 / cover.width)), Image.LANCZOS)
# blur the third-party printer name shown on the display (not a logo, but not needed)
reg = (695, 1438, 820, 1468)
cover.paste(cover.crop(reg).filter(ImageFilter.GaussianBlur(7)), reg[:2])
save(cover, 'foto_portada.jpg', maxw=1500)

# Annotated front view (same crop, labels)
im = cover.copy().convert('RGB')
s = 1500 / (926 - 283)  # preview px -> annotated px
def P(x, y):
    return (round((x - 283) * s), round((y - 38) * s))
d = ImageDraw.Draw(im)
fs = 30
label(d, 'Tubos Bowden\n(tubos guía)', P(405, 60), (30, 20), fs)
label(d, 'Cabezal de impresión', P(405, 178), (30, 330), fs)
label(d, 'Pórtico X/Y\n(ejes y correas)', P(700, 98), (1470, 20), fs, anchor='right')
label(d, 'Husillo Z\n(lleva grasa)', P(619, 330), (1470, 300), fs, anchor='right')
label(d, 'Ejes Z lisos\n(llevan aceite)', P(781, 330), (1470, 520), fs, anchor='right')
label(d, 'Placa de vidrio\n(sobre la plataforma)', P(480, 610), (30, 1010), fs)
label(d, 'Puertas de vidrio', P(348, 410), (30, 560), fs)
label(d, 'Pantalla táctil', P(598, 690), (1470, 1240), fs, anchor='right')
label(d, 'Puerto USB', P(431, 690), (30, 1260), fs)
save(im, 'foto_frontal_anotada.jpg')

# Pro Bundle (Air Manager + Material Station), public domain
pb = Image.open(os.path.join(ORIG, '31st_MXG_innovates_through_3D_printing_7346192.jpg'))
k = pb.width / 1200
pbc = pb.crop((round(330 * k), round(30 * k), round(870 * k), round(775 * k))).convert('RGB')
pbc = pbc.resize((1300, round(pbc.height * 1300 / pbc.width)), Image.LANCZOS)
s = 1300 / (870 - 330)
def Q(x, y):
    return (round((x - 330) * s), round((y - 30) * s))
d = ImageDraw.Draw(pbc)
fs = 30
label(d, 'Air Manager\n(opcional)', Q(600, 120), (20, 40), fs)
label(d, 'UltiMaker S5', (318, 960), (20, 560), fs)
label(d, 'Pantalla táctil', Q(602, 480), (1280, 900), fs, anchor='right')
label(d, 'Material Station\n(opcional)', Q(600, 625), (20, 1450), fs)
save(pbc, 'foto_probundle.jpg')

# Air Manager on an S5 (CC0) - rotate per EXIF
am = ImageOps.exif_transpose(Image.open(os.path.join(ORIG, 'Le_French_POC_Miribel_imprimante_3D_septembre_2022.JPG'))).convert('RGB')
print('miribel', am.size)
am.thumbnail((1400, 1900), Image.LANCZOS)
save(am, 'foto_airmanager_raw.jpg')
amc = am.crop((0, 120, am.width, min(am.height, 1780))).copy()
# blur an incidental third-party product label (dry box) at the right edge
reg = (1230, 1195, 1400, 1280)
amc.paste(amc.crop(reg).filter(ImageFilter.GaussianBlur(8)), reg[:2])
d = ImageDraw.Draw(amc)
fs = 34
def A(x, y):
    return (x, y - 120)
label(d, 'Cubierta del Air Manager\n(opcional)', A(700, 330), (30, 40), fs)
label(d, 'Filtro del Air Manager', A(740, 655), (1370, 330), fs, anchor='right')
label(d, 'Tubos Bowden', A(800, 420), (1370, 120), fs, anchor='right')
label(d, 'Puerto USB', A(455, 1625), (30, 1360), fs)
label(d, 'Pantalla táctil', A(718, 1655), (1370, 1380), fs, anchor='right')
save(amc, 'foto_airmanager.jpg')

# Print head close-up (public domain)
ph = Image.open(os.path.join(ORIG, '31st_MXG_innovates_through_3D_printing_7346193.jpg'))
k = ph.width / 1200
phc = ph.crop((0, 0, ph.width, round(620 * k))).convert('RGB')
phc = phc.resize((1500, round(phc.height * 1500 / phc.width)), Image.LANCZOS)
s = 1500 / 1200
d = ImageDraw.Draw(phc)
fs = 32
label(d, 'Rejilla del ventilador frontal\n(soporte del ventilador)', (round(560 * s), round(250 * s)), (40, 40), fs)
label(d, 'Pictograma: superficie caliente', (round(925 * s), round(292 * s)), (1460, 470), fs, anchor='right')
label(d, 'Tobera en impresión', (round(465 * s), round(405 * s)), (1460, 600), fs, anchor='right')
save(phc, 'foto_cabezal.jpg')

# ---------------- Cura screenshots ----------------
def shot(name):
    return Image.open(os.path.join(SHOTS, name)).convert('RGB')


def cura(src, out, box=None, hls=(), badges=(), maxw=None):
    im = shot(src)
    d = ImageDraw.Draw(im)
    for b in hls:
        hl(d, b)
    for n, xy in badges:
        badge(d, n, xy, 20)
    if box:
        im = im.crop(box)
    save(im, out, maxw=maxw)


PANEL_R = (893, 136, 1392, 628)
PANEL_C = (893, 136, 1392, 880)
cura('c06_seleccion_s5.png', 'cura_agregar_s5.png', (421, 115, 1019, 765),
     hls=[(462, 328, 700, 350), (448, 259, 992, 297), (936, 706, 994, 740)])
cura('c18_config_pla_pva.png', 'cura_config_extrusores.png', (370, 76, 905, 378),
     hls=[(382, 84, 885, 124), (586, 270, 870, 345)])
cura('c13_submenu_pla.png', 'cura_menu_material.png', (440, 130, 1300, 805),
     hls=[(598, 333, 818, 353), (826, 512, 1054, 536)])
cura('c16_aviso_no_compatible.png', 'cura_aviso_no_compatible.png', (370, 76, 1392, 300),
     hls=[(626, 86, 662, 122), (940, 92, 1012, 118)])
cura('c15_menu_printcore.png', 'cura_menu_printcore.png', (440, 130, 905, 600))
cura('c19_modelo_cargado.png', 'cura_ventana_principal.png', None,
     badges=[(1, (110, 84)), (2, (330, 84)), (3, (560, 84)), (4, (905, 84)), (5, (66, 420)),
             (6, (250, 770)), (7, (1400, 805)), (8, (930, 52))])
cura('c20_ajustes_recomendado.png', 'cura_recomendado.png', PANEL_R)
cura('c23_resolucion.png', 'cura_resolucion.png', PANEL_R)
cura('c22_extrusor_soporte.png', 'cura_extrusor_soporte_menu.png', PANEL_R)
cura('c24_personalizado_categorias.png', 'cura_personalizado.png', PANEL_C)
cura('c26_calidad_paredes.png', 'cura_calidad_paredes.png', PANEL_C)
cura('c27_relleno_soporte.png', 'cura_relleno_soporte.png', PANEL_C)
cura('c29_tipo_adherencia.png', 'cura_adherencia.png', PANEL_C)
cura('c32_info_trabajo.png', 'cura_info_pla.png', (1076, 512, 1422, 866))
cura('c34_primera_capa.png', 'cura_primera_capa.png', (40, 60, 1440, 880), maxw=1400)
cura('c35_capa150_leyenda.png', 'cura_capa150.png', (40, 60, 1440, 880), maxw=1400)
cura('c39.png', 'cura_dual_soporte_ext2.png', PANEL_R, hls=[(1102, 476, 1358, 512)])
cura('c41.png', 'cura_dual_torre.png', PANEL_C, hls=[(920, 682, 1250, 710)])
cura('c44.png', 'cura_dual_info.png', (1076, 472, 1422, 866))
cura('c49.png', 'cura_dual_preview.png', (330, 300, 1130, 780))
cura('c51.png', 'cura_dual_solo_ext2.png', (330, 130, 1130, 780), hls=[(343, 218, 530, 266)])
cura('c52.png', 'cura_supervisar.png', (380, 26, 1060, 250))
cura('c55.png', 'cura_impresoras.png')
cura('c56.png', 'cura_conectar_red.png', (0, 0, 780, 300))
cura('c57.png', 'cura_ip.png', (140, 200, 640, 385))
cura('c59.png', 'cura_acerca.png', (0, 0, 500, 260))
