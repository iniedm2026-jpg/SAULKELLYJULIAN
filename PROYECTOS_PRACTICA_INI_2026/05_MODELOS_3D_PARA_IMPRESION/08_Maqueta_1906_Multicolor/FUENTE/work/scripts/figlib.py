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


