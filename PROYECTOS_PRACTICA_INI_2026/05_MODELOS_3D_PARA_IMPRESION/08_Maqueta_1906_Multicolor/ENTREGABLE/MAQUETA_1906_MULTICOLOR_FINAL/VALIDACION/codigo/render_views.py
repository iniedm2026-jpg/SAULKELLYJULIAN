# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Vistas oblicuas a escala 1:1 (sin exageracion vertical) de las mallas entregadas con su pintura.
import sys, numpy as np, cv2, time
sys.path.insert(0, 'scripts')
from render import raster, shade

d = np.load('cache/leaves_all.npz'); tri = d['tri'].astype(np.float64); st = d['state']; pc = d['piece']
import re as _re
ROW = np.array([int(_re.search(r'r(\d+)', str(n)).group(1)) for n in d['names']])


def oblique(elev_deg, res, ylim=None, xlim=None, light=np.array([-0.5, 0.3, 0.8]), rows=None):
    """Observador del lado c1 (borde cercano de la panoramica), mirando hacia +X y hacia abajo. r10 a la izquierda."""
    e = np.radians(elev_deg)
    dvec = np.array([np.cos(e), 0, -np.sin(e)])      # direccion de vista
    up = np.array([np.sin(e), 0, np.cos(e)])
    sel = np.ones(len(tri), bool)
    if rows is not None:                       # piezas completas (evita ver bases de piezas recortadas)
        sel &= np.isin(ROW[pc], rows)
    if ylim: sel &= (tri[:, :, 1].max(1) >= ylim[0]) & (tri[:, :, 1].min(1) <= ylim[1])
    if xlim: sel &= (tri[:, :, 0].max(1) >= xlim[0]) & (tri[:, :, 0].min(1) <= xlim[1])
    t = tri[sel]; s = st[sel]
    col = (2860.5 - t[..., 1]); row = -(t @ up); dep = -(t @ dvec)
    c0, c1 = col.min(), col.max(); r0, r1 = row.min(), row.max()
    W = int((c1 - c0) / res) + 2; H = int((r1 - r0) / res) + 2
    scr = np.stack([(col - c0) / res, (row - r0) / res, dep], -1)
    zb, ib = raster(scr, W, H)
    rr = (np.arange(H)[:, None] + 0.5) * res + r0      # row = -(p.up)
    zw = -(rr * up[2]) - (zb * dvec[2])                 # p = -(row*up) - (dep*d)  (base ortonormal en el plano XZ)
    img = shade(t, s, ib, light=light, zworld=np.where(np.isfinite(zb), zw, np.nan))
    return (img[..., ::-1] * 255).astype(np.uint8)


if __name__ == '__main__':
    t0 = time.time()
    full = oblique(35, 0.5)
    cv2.imwrite('cache/oblique_full.png', full); print('full', full.shape, time.time() - t0)
    for name, rows in (('oblique_r8_r10', [8, 9, 10]), ('oblique_r4_r6', [4, 5, 6]), ('oblique_r1_r3', [1, 2, 3])):
        im = oblique(30, 0.25, rows=rows)
        cv2.imwrite('cache/%s.png' % name, im); print(name, im.shape)
