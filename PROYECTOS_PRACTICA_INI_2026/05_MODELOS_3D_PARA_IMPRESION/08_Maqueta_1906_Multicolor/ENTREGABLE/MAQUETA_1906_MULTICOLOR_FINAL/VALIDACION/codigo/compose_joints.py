# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Acercamientos de uniones: referencia rectificada | conjunto digital (vista superior) | vista oblicua local.
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, 'scripts')
from figlib import frame, font, boundaries, AVISO
from render import raster, shade

d = np.load('cache/leaves_all.npz'); tri = d['tri'].astype(np.float64); st = d['state']; names = [n.replace('piece_', '') for n in d['names']]
top = cv2.imread('cache/top_color_0.50.png'); pid = np.load('cache/top_pid_0.50.npy')
topz = np.load('cache/top_0.50.npz'); ib = topz['ib']
S = np.load('cache/top_state_0.50.npy').astype(int)
reg = cv2.resize(cv2.imread('an/pano_reg2.png'), (pid.shape[1], pid.shape[0]), interpolation=cv2.INTER_AREA)
e = boundaries(pid)
H, W = pid.shape
# candidatos: pixeles de union con color local a ambos lados, por par de piezas y color
cands = {}
for dy, dx in ((0, 1), (1, 0)):
    a = pid[:H - dy, :W - dx]; b = pid[dy:, dx:]; sa = S[:H - dy, :W - dx]; sb = S[dy:, dx:]
    m = (a != b) & (a >= 0) & (b >= 0) & (sa == sb) & (sa > 1)
    for y, x in zip(*np.where(m)):
        key = (min(a[y, x], b[y, x]), max(a[y, x], b[y, x]), int(sa[y, x]))
        cands.setdefault(key, []).append((y, x))
pick = {}
for col in (2, 3, 4):
    ks = sorted([k for k in cands if k[2] == col], key=lambda k: -len(cands[k]))[:4]
    for k in ks: pick[k] = cands[k]
sel = sorted(pick, key=lambda k: (k[2], -len(pick[k])))
tiles = []
CW = 260   # 130 mm
colname = {2: 'rojo', 3: 'azul', 4: 'verde'}
for k in sel:
    pts = np.array(pick[k]); cy, cx = np.median(pts, 0).astype(int)
    y0 = int(np.clip(cy - CW // 2, 0, H - CW)); x0 = int(np.clip(cx - CW // 2, 0, W - CW))
    A = reg[y0:y0 + CW, x0:x0 + CW].copy(); B = top[y0:y0 + CW, x0:x0 + CW].copy()
    ee = e[y0:y0 + CW, x0:x0 + CW]
    A[ee] = (0, 255, 255); B[ee] = (20, 20, 20)
    # oblicua local (mallas reales), centro en la union
    Xc = 312.5 - (cy + 0.5) * 0.5; Yc = 2860.5 - (cx + 0.5) * 0.5
    nz = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nz = nz[:, 2] / (np.linalg.norm(nz, axis=1) + 1e-30)
    m = (np.abs(tri[:, :, 1].mean(1) - Yc) < 70) & (np.abs(tri[:, :, 0].mean(1) - Xc) < 70) & (nz > 0.2)
    t = tri[m]; s = st[m]
    el = np.radians(40); up = np.array([np.sin(el), 0, np.cos(el)]); dv = np.array([np.cos(el), 0, -np.sin(el)])
    col = (2860.5 - t[..., 1]); row = -(t @ up); dep = -(t @ dv)
    res = 0.25
    scr = np.stack([(col - col.min()) / res, (row - row.min()) / res, dep], -1)
    Wo = int((col.max() - col.min()) / res) + 2; Ho = int((row.max() - row.min()) / res) + 2
    zb, ibo = raster(scr, Wo, Ho)
    O = (shade(t, s, ibo)[..., ::-1] * 255).astype(np.uint8)
    up3 = lambda im: cv2.resize(im, (CW * 2, CW * 2), interpolation=cv2.INTER_NEAREST)
    O = cv2.resize(O, (int(O.shape[1] * CW * 2 / O.shape[0]), CW * 2), interpolation=cv2.INTER_AREA)
    O = O[:, (O.shape[1] - CW * 2) // 2:(O.shape[1] - CW * 2) // 2 + CW * 2] if O.shape[1] > CW * 2 else cv2.copyMakeBorder(O, 0, 0, 0, CW * 2 - O.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
    row_img = np.hstack([up3(A), np.full((CW * 2, 12, 3), 255, np.uint8), up3(B), np.full((CW * 2, 12, 3), 255, np.uint8), O])
    im = Image.fromarray(row_img[..., ::-1].copy()); dr = ImageDraw.Draw(im)
    lab = 'Union %s | %s - continuidad del %s (%d px de borde con %s a ambos lados)' % (names[k[0]], names[k[1]], colname[k[2]], len(pick[k]), colname[k[2]])
    dr.rectangle([0, 0, im.width, 40], fill='white'); dr.text((8, 6), lab, fill='black', font=font(26, True))
    for i, t_ in enumerate(['Referencia rectificada (130 mm)', 'Digital, vista superior', 'Digital, oblicua 40 grados (140 mm)']):
        dr.text((8 + i * (CW * 2 + 12), CW * 2 - 36), t_, fill='white', font=font(24, True), stroke_width=3, stroke_fill='black')
    tiles.append(np.array(im)[..., ::-1])
for g in range(0, len(tiles), 4):
    stack = np.vstack(sum([[t, np.full((16, t.shape[1], 3), 255, np.uint8)] for t in tiles[g:g + 4]], [])[:-1])
    frame(stack, '06 - Acercamientos de uniones (%d/%d)' % (g // 4 + 1, (len(tiles) + 3) // 4),
          'Linea amarilla/negra = limite real entre piezas. Colores evaluados por posicion global: el color local continua en la pieza vecina.',
          legend=True).save('deliver3/COMPARATIVAS/06_uniones_%d.png' % (g // 4 + 1), optimize=True)
json.dump([dict(union='%s | %s' % (names[k[0]], names[k[1]]), color=colname[k[2]], pixeles_borde=len(pick[k])) for k in sel],
          open('cache/joint_zooms.json', 'w'), indent=1)
print(len(tiles), 'tiles')
