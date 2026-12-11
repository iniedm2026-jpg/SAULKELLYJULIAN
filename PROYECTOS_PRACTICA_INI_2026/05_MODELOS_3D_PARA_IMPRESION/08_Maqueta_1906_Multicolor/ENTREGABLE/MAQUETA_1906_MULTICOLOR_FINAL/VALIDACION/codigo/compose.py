# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Composicion de las imagenes comparativas (todas proceden de las mallas entregadas y de las fotografias reales).
import sys, json, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, 'scripts')
Image.MAX_IMAGE_PIXELS = None
OUT = 'deliver3/COMPARATIVAS'
os.makedirs(OUT, exist_ok=True)
F = 'C:/Windows/Fonts/arial.ttf'; FB = 'C:/Windows/Fonts/arialbd.ttf'
names = list(np.load('cache/leaves_all.npz')['names'])
short = [n.replace('piece_', '') for n in names]
AVISO = 'Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2) - imagenes calculadas a partir de las mallas STL/3MF entregadas y de las fotografias originales'
LEG = [('#F2E3C6', 'F1 Crema'), ('#C6001A', 'F2 Rojo'), ('#004EA8', 'F3 Azul'), ('#2E8B3E', 'F4 Verde')]


def font(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def frame(img_bgr, title, subtitle='', legend=True, scale_px_per_mm=None, foot=AVISO):
    im = Image.fromarray(img_bgr[..., ::-1])
    W, H = im.size
    top = 110; bot = 80
    can = Image.new('RGB', (W + 40, H + top + bot), 'white')
    can.paste(im, (20, top))
    dr = ImageDraw.Draw(can)
    dr.text((20, 12), title, fill='black', font=font(44, True))
    if subtitle: dr.text((20, 64), subtitle, fill=(60, 60, 60), font=font(26))
    x = W + 20
    if legend:
        yl = H + top + 38
        for col, lab in LEG[::-1]:
            w = dr.textlength(lab, font=font(24)); x -= w + 56
            dr.rectangle([x, yl, x + 32, yl + 24], fill=col, outline='black'); dr.text((x + 40, yl), lab, fill='black', font=font(24))
    if scale_px_per_mm:
        L = 100 * scale_px_per_mm
        y = H + top + 20
        dr.rectangle([20, y, 20 + L, y + 12], fill='black'); dr.text((30 + L, y - 8), '100 mm', fill='black', font=font(24))
        x0 = 200 + L
    else:
        x0 = 20
    dr.text((x0, H + top + 18), foot, fill=(90, 90, 90), font=font(22))
    return can


def boundaries(pid):
    e = np.zeros(pid.shape, bool)
    e[:-1] |= pid[:-1] != pid[1:]; e[:, :-1] |= pid[:, :-1] != pid[:, 1:]
    e[1:] |= pid[1:] != pid[:-1]; e[:, 1:] |= pid[:, 1:] != pid[:, :-1]
    return e


def label_pieces(im_pil, centers, size=40):
    dr = ImageDraw.Draw(im_pil)
    for (x, y), s in centers:
        f = font(size, True)
        w = dr.textlength(s, font=f)
        dr.text((x - w / 2, y - size / 2), s, fill='white', font=f, stroke_width=5, stroke_fill='black')


top = cv2.imread('cache/top_color_0.50.png')            # 0.5 mm/px, orientacion de la panoramica
pid = np.load('cache/top_pid_0.50.npy')
H, W = pid.shape
cent = []
for k in range(len(names)):
    ys, xs = np.where(pid == k)
    cent.append(((xs.mean(), ys.mean()), short[k]))

# 1. ensamblaje superior
sub = 'Vista superior ortogonal. Orientacion igual a la panoramica: r10 a la izquierda, r1 a la derecha, c3 arriba, c1 abajo. Escala 1:1 (0,5 mm/px).'
frame(top, '01 - Maqueta 1906 ensamblada y coloreada (vista superior)', sub, scale_px_per_mm=2).save(OUT + '/01_ensamblaje_superior.png', optimize=True)

# 2. oblicuas
ob = cv2.imread('cache/oblique_full.png')
frame(ob, '02 - Vista oblicua del conjunto (elevacion 35 grados, sin exageracion vertical)',
      'Observador en el lado c1 (borde cercano de la panoramica). Relieve real de los STL: 48,78 mm de altura maxima total.').save(OUT + '/02_vista_oblicua_conjunto.png', optimize=True)
for nm, lab in (('oblique_r8_r10', 'r8-r10 (extremo izquierdo de la panoramica)'), ('oblique_r4_r6', 'r4-r6 (centro)'), ('oblique_r1_r3', 'r1-r3 (extremo derecho, Pacifico)')):
    im = cv2.imread('cache/%s.png' % nm)
    frame(im, '02 - Vista oblicua %s' % lab, 'Elevacion 30 grados, 0,25 mm/px, sin exageracion vertical. Franjas rojas de 1 mm, rios azules y zonas verdes.').save(OUT + '/02_vista_oblicua_%s.png' % nm.split('_', 1)[1], optimize=True)

# 3. limites y nombres sobre el digital
e = boundaries(pid)
t3 = top.copy(); t3[cv2.dilate(e.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = (20, 20, 20)
im3 = Image.fromarray(t3[..., ::-1]); label_pieces(im3, cent, 44)
frame(np.array(im3)[..., ::-1], '03 - Conjunto digital con limites reales de las 30 piezas y sus nombres',
      'Limites calculados de la geometria STL (contorno de cada pieza en planta). Nombres solo en la imagen; no se graban en las piezas.', scale_px_per_mm=2).save(OUT + '/03_limites_y_nombres_digital.png', optimize=True)

# 4. panoramica original con limites proyectados (registro foto->malla invertido)
P = cv2.imread('ref/1906/20260930_110318.jpg')
mu = np.load('an/pano_map_u.npy'); mv = np.load('an/pano_map_v.npy')   # indice 1 mm (i+0.25, j+0.25) -> pixel panoramica


def bilin(A, i, j):
    i = np.clip(i, 0, A.shape[0] - 1.001); j = np.clip(j, 0, A.shape[1] - 1.001)
    i0 = np.floor(i).astype(int); j0 = np.floor(j).astype(int); di = i - i0; dj = j - j0
    return (A[i0, j0] * (1 - di) * (1 - dj) + A[i0 + 1, j0] * di * (1 - dj) + A[i0, j0 + 1] * (1 - di) * dj + A[i0 + 1, j0 + 1] * di * dj)


def to_pano(r, c):
    X = 312.5 - (r + 0.5) * 0.5; Y = 2860.5 - (c + 0.5) * 0.5
    i = (312 - X) + 0.25; j = (2860 - Y) + 0.25
    u = bilin(mu, i, j); v = bilin(mv, i, j)
    return u, v


rr, cc = np.where(e)
u, v = to_pano(rr.astype(float), cc.astype(float))
P4 = P.copy()
for x, y in zip(u.astype(int), v.astype(int)):
    cv2.circle(P4, (x, y), 4, (0, 255, 255), -1)
im4 = Image.fromarray(P4[..., ::-1])
cp = []
for (x, y), s in cent:
    uu, vv = to_pano(np.array([y]), np.array([x]))
    cp.append(((uu[0], vv[0]), s))
label_pieces(im4, cp, 120)
im4 = im4.resize((im4.width // 2, im4.height // 2), Image.LANCZOS)
frame(np.array(im4)[..., ::-1], '04 - Panoramica de referencia (20260930_110318.jpg) con los limites de las piezas proyectados',
      'Proyeccion por registro foto-malla (campo de desplazamiento suave). Mediana del residuo ~3 mm; mitad derecha con menor precision por reflejos del vidrio.').save(OUT + '/04_panoramica_con_limites.jpg', quality=90)

# 5. lado a lado: panoramica rectificada vs digital, misma orientacion y escala, en dos mitades
reg = cv2.imread('an/pano_reg2.png')     # 2 px/mm, rejilla del registro
reg = cv2.resize(reg, (W, H), interpolation=cv2.INTER_AREA)
regb = reg.copy(); regb[e] = (0, 255, 255)
topb = top.copy(); topb[e] = (20, 20, 20)
for half, (c0, c1) in enumerate(((0, W // 2 + 100), (W // 2 - 100, W))):
    a = Image.fromarray(regb[:, c0:c1, ::-1].copy()); b = Image.fromarray(topb[:, c0:c1, ::-1].copy())
    cs = [((x - c0, y), s) for (x, y), s in cent if c0 + 60 < x < c1 - 60]
    label_pieces(a, cs, 40); label_pieces(b, cs, 40)
    stack = np.vstack([np.array(a), np.full((30, a.width, 3), 255, np.uint8), np.array(b)])[..., ::-1]
    frame(stack, '05 - Comparacion lado a lado (%s): referencia rectificada (arriba) y conjunto digital coloreado (abajo)' % ('mitad izquierda r10-r5' if half == 0 else 'mitad derecha r6-r1'),
          'Misma orientacion y escala (0,5 mm/px). La foto se corrigio solo para el analisis; la geometria no se modifico.', scale_px_per_mm=2).save(OUT + '/05_comparacion_lado_a_lado_%d.png' % (half + 1), optimize=True)
print('ok')
