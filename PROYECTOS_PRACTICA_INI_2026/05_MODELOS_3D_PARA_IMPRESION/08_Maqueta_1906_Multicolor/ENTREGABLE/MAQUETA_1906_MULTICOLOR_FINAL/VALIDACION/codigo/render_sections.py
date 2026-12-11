# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Cortes transversales verticales del conjunto (como el ejemplo del usuario): secciones reales de las mallas,
# coloreadas con la tabla maestra por altura (rojo de capa completa) y las zonas locales en la piel superior.
import sys, numpy as np, cv2
sys.path.insert(0, 'scripts')
from colormodel import RED_BANDS, Z0, color
from figlib import frame

hm = np.load('cache/heightmap_0.5.npz') if False else np.load('an/heightmap_0.5.npz')
Z = hm['z']; ID = hm['id']; names = [str(n).replace('piece_', '') for n in hm['names']]
PAL = {1: (0xC6, 0xE3, 0xF2), 2: (0x1A, 0x00, 0xC6), 3: (0xA8, 0x4E, 0x00), 4: (0x3E, 0x8B, 0x2E)}


def section(axis, value, lo, hi, ppm):
    """axis='X': corte a X=value a lo largo de Y en [lo,hi] (r10 a la izquierda). axis='Y': corte a Y=value a lo ancho, c3 a la izquierda."""
    n = int((hi - lo) * ppm)
    t = np.linspace(hi, lo, n) if True else None
    if axis == 'X':
        Y = t; X = np.full(n, value)
    else:
        X = t; Y = np.full(n, value)
    r = np.clip(np.rint(Y / 0.5 - 0.5).astype(int), 0, Z.shape[0] - 1)
    c = np.clip(np.rint((X + 312.5) / 0.5 - 0.5).astype(int), 0, Z.shape[1] - 1)
    zt = Z[r, c]; pid = ID[r, c]
    Hpx = int(np.ceil(50 * ppm)) + 4
    img = np.full((Hpx, n, 3), 255, np.uint8)
    loc = color(X, Y, np.nan_to_num(zt, nan=Z0))
    for j in range(n):
        if not np.isfinite(zt[j]) or pid[j] < 0: continue
        htop = zt[j] - Z0
        rows = np.arange(int(htop * ppm) + 1)
        hh = (rows + 0.5) / ppm
        col = np.ones(len(rows), int)
        if loc[j] in (3, 4): col[hh >= htop - 0.2] = loc[j]      # zona local: piel superior (penetracion 1 capa)
        for a, b in RED_BANDS: col[(hh >= a) & (hh < b)] = 2       # franja de capa completa: prioridad
        img[Hpx - 1 - rows, j] = np.array([PAL[k] for k in col], np.uint8)
    # limites entre piezas
    for j in range(1, n):
        if pid[j] != pid[j - 1] and pid[j] >= 0 and pid[j - 1] >= 0:
            img[:, j] = (40, 40, 40)
    labels = []
    for k in np.unique(pid[pid >= 0]):
        js = np.where(pid == k)[0]; labels.append((int(js.mean()), names[k]))
    return img, labels


def annotate(img, labels, ppm, scale_marks=True):
    out = img.copy()
    for x, s in labels:
        cv2.putText(out, s, (max(2, x - 40), 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    if scale_marks:
        Hpx = img.shape[0]
        for a, b in RED_BANDS:
            y = Hpx - 1 - int(b * ppm)
            cv2.putText(out, '%.1f-%.1f mm' % (a, b), (6, max(40, y - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 160), 1)
    return out


if __name__ == '__main__':
    tiles = []
    # cortes largos 1:1 a 4 px/mm por el centro de cada columna
    for nm, xv in (('c3', 190.0), ('c2', 0.0), ('c1', -190.0)):
        img, lab = section('X', xv, 0, 2860.5, 4)
        tiles.append(('Corte longitudinal por %s (X = %.0f mm), escala 1:1, 4 px/mm' % (nm, xv), annotate(img, lab, 4)))
    big = []
    for title, im in tiles:
        hdr = np.full((40, im.shape[1], 3), 255, np.uint8)
        cv2.putText(hdr, title, (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        big += [hdr, im, np.full((20, im.shape[1], 3), 255, np.uint8)]
    stack = np.vstack(big)
    frame(stack, '08 - Cortes transversales: franjas rojas de capa completa (sin exageracion vertical)',
          'Seccion vertical real de las mallas. Rojo = intervalos de la tabla maestra en toda la seccion; azul/verde = zonas locales (piel superior). Lineas grises = uniones.',
          scale_px_per_mm=4).save('deliver3/COMPARATIVAS/08_cortes_longitudinales.png', optimize=True)
    # cortes de detalle a 12 px/mm (como el ejemplo), varias piezas
    det = []
    for title, ax, v, lo, hi in (('Detalle c3_r5 - c3_r6 (X = 200 mm, Y 1150-1700)', 'X', 200.0, 1150, 1700),
                                 ('Detalle c1_r6 - c1_r8 (X = -200 mm, Y 1500-2200)', 'X', -200.0, 1500, 2200),
                                 ('Detalle transversal r5 (Y = 1300 mm, de c3 a c1)', 'Y', 1300.0, -312.5, 312.5)):
        img, lab = section(ax, v, lo, hi, 12)
        im = annotate(img, lab, 12)
        hdr = np.full((44, im.shape[1], 3), 255, np.uint8)
        cv2.putText(hdr, title + ' - 12 px/mm, escala 1:1', (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
        det.append(np.vstack([hdr, im, np.full((24, im.shape[1], 3), 255, np.uint8)]))
    Wm = max(d.shape[1] for d in det)
    det = [cv2.copyMakeBorder(d, 0, 0, 0, Wm - d.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for d in det]
    frame(np.vstack(det), '08 - Cortes de detalle: cada franja roja ocupa toda la capa (1,0 mm de espesor)',
          'Mismo criterio que el ejemplo: el color cambia por altura en toda la seccion. Las piezas bajas terminan antes sin reajustar las franjas.',
          scale_px_per_mm=12).save('deliver3/COMPARATIVAS/08_cortes_detalle.png', optimize=True)
    print('ok')
