"""Portavasos circular Ø100 mm con el interior del modelo hexagonal - impresión monocolor.
Niveles de relieve sobre la cara:  azul -> +1.0 mm | rojo -> +0.6 mm | blanco -> plano (0)
Medidas tomadas de Hexagonal.png (escala 0.13 mm/px, centro x=558 px, y=390 px).
"""
import cv2, numpy as np, struct, sys
import manifold3d as m3
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = sys.argv[1] if len(sys.argv) > 1 else 'portavasos_hex.stl'
R_OUT, R_IN = 50.0, 46.5
Z_FACE, H_RIM = 3.0, 1.4
H_BLUE, H_RED = 1.0, 0.6
CH_BOT, F_OUT, F_IN = 0.5, 1.0, 0.4
m3.set_circular_segments(256)
CLIP = m3.CrossSection.circle(R_IN + 0.4, 360)

def poly(pts):
    return m3.CrossSection([np.array(pts, float)], m3.FillRule.EvenOdd)

# ---------- texto ----------
FONTS = r'C:\Windows\Fonts'
def text_cs(s, font, cap, baseline, width=None, cx=0.0, grow=0.04, info=True):
    fp = FontProperties(fname=f'{FONTS}\\{font}')
    S = 200.0
    capH = TextPath((0, 0), 'H', size=S, prop=fp).get_extents().height
    tp = TextPath((0, 0), s, size=S, prop=fp)
    ext = tp.get_extents()
    k = cap / capH
    sx = k * (width / (ext.width * k) if width else 1.0)
    W = ext.width * sx
    out = [np.column_stack([(np.array(p)[:, 0]-ext.x0)*sx + cx - W/2, np.array(p)[:, 1]*k + baseline])
           for p in tp.to_polygons(closed_only=True) if len(p) >= 3]
    if info:
        print(f'  {s:18s} {font:13s} cap {cap:5.2f}  ancho {W:5.1f}  escala-x {sx/k:.3f}')
    cs = m3.CrossSection(out, m3.FillRule.EvenOdd)
    return cs.offset(grow) if grow else cs

# ---------- estrella (trazo limpio del Portavaso.png, ya rectificado y corregido) ----------
PX, N = 20.0, 2000
ROT = np.deg2rad(0.45); SHIFT_X = -1.10
Rm = np.array([[np.cos(ROT), -np.sin(ROT)], [np.sin(ROT), np.cos(ROT)]])
def mask_to_cs(mask):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in cnts:
        c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(np.float64)
        if len(c) < 3:
            continue
        p = np.column_stack([(c[:, 0]-N/2+0.5)/PX, -(c[:, 1]-N/2+0.5)/PX]) @ Rm.T
        p[:, 0] += SHIFT_X
        polys.append(p)
    return m3.CrossSection(polys, m3.FillRule.EvenOdd).offset(0.08).offset(-0.16).offset(0.08)

sb = cv2.imread('final_blue.png', 0) > 0
sr = cv2.imread('final_red.png', 0) > 0
sb[int(N/2 - 18.6*PX):, :] = False; sr[int(N/2 - 18.6*PX):, :] = False   # solo la estrella
star_b, star_r = mask_to_cs(sb), mask_to_cs(sr)
b = (star_b + star_r).bounds()                       # (xmin, ymin, xmax, ymax)
scx, scy = (b[0]+b[2])/2, (b[1]+b[3])/2
STAR_S = 0.82                                         # estrella 20 mm (medida en hexagonal)
STAR_C = (-0.26, 32.2)
def place(cs):
    return cs.translate((-scx, -scy)).scale((STAR_S, STAR_S)).translate(STAR_C)
star_b, star_r = place(star_b), place(star_r)
sbb = (star_b + star_r).bounds()
print('estrella x %.1f..%.1f  y %.1f..%.1f' % (sbb[0], sbb[2], sbb[1], sbb[3]))

# ---------- composición (medidas del hexagonal) ----------
print('Textos:')
t_canal = text_cs('CANAL DE PANAMÁ', 'segoeuib.ttf', 3.30, 17.70, width=45.4, cx=0.85)
t_dia   = text_cs('DÍA DEL', 'seguibli.ttf', 6.60, 5.70, width=37.2, cx=0.15)
# líneas rojas a los lados de "DÍA DEL"
LY, LT = 8.6, 1.0
red_lines = poly([[-33.9, LY-LT/2], [-20.9, LY-LT/2], [-20.9, LY+LT/2], [-33.9, LY+LT/2]]) + \
            poly([[20.9, LY-LT/2], [33.9, LY-LT/2], [33.9, LY+LT/2], [20.9, LY+LT/2]])
# pancarta azul (paralelogramo inclinado) con "PERSONAL DE" calado
BH, BW, SL = 4.4, 68.0, 0.46
banner = poly([[-BW/2 - SL*BH, -BH], [BW/2 - SL*BH, -BH], [BW/2 + SL*BH, BH], [-BW/2 + SL*BH, BH]])
t_pers = text_cs('PERSONAL DE', 'segoeuiz.ttf', 6.0, -3.0, width=58.2, cx=1.0, grow=0.0)
banner = banner - t_pers.offset(0.06)          # calado algo más ancho = mejor lectura
t_campo = text_cs('CAMPO', 'seguibli.ttf', 10.4, -16.5, width=59.7, cx=-0.6)

# franjas inferiores (rectas medidas, prolongadas hasta el aro)
def line_y(m, c, x): return m*x + c
BIG = 60
wedge = poly([[-2.4, line_y(0.3007, -31.45, -2.4)],
              [-BIG, line_y(-0.3196, -32.94, -BIG)],
              [-BIG, line_y(0.3007, -31.45, -BIG)]])        # cuña roja: sup e inf convergen en la punta
band = poly([[-BIG, line_y(0.317, -33.9, -BIG)], [BIG, line_y(0.317, -33.9, BIG)], [BIG, -BIG], [-BIG, -BIG]])

blue_all = (star_b + t_canal + t_dia + banner + band) ^ CLIP
red_all = ((star_r + red_lines + t_campo + wedge) ^ CLIP) - blue_all

def drop_specks(cs, amin=0.03):
    return m3.CrossSection.compose([p for p in cs.decompose() if p.area() > amin])
blue_all, red_all = drop_specks(blue_all), drop_specks(red_all)

# ---------- cuerpo con aro redondeado ----------
Zt = Z_FACE + H_RIM
pts = [[0, 0], [R_OUT-CH_BOT, 0], [R_OUT, CH_BOT], [R_OUT, Zt-F_OUT]]
for a in np.linspace(0, np.pi/2, 13)[1:]:
    pts.append([R_OUT-F_OUT + F_OUT*np.cos(a), Zt-F_OUT + F_OUT*np.sin(a)])
for a in np.linspace(np.pi/2, np.pi, 7)[1:]:
    pts.append([R_IN+F_IN + F_IN*np.cos(a), Zt-F_IN + F_IN*np.sin(a)])
pts += [[R_IN, Z_FACE], [0, Z_FACE]]
body = m3.Manifold.revolve(poly(pts), 360)
eps = 0.02
solid = body + m3.Manifold.extrude(blue_all, H_BLUE+eps).translate((0, 0, Z_FACE-eps)) \
             + m3.Manifold.extrude(red_all, H_RED+eps).translate((0, 0, Z_FACE-eps))
parts = solid.decompose()
solid = max(parts, key=lambda p: p.volume()).simplify(0.002)   # colapsa aristas <2 µm (evita degenerados en float32)
print('componentes', len(parts), '| status', solid.status(), '| genus', solid.genus(),
      '| triángulos', solid.num_tri(), '| volumen %.2f cm3' % (solid.volume()/1000))
print('bbox', [round(v, 3) for v in solid.bounding_box()])

mesh = solid.to_mesh()
V = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
T = np.asarray(mesh.tri_verts).astype(np.int64)
tri = V[T]
nrm = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
rec['n'] = nrm; rec['v'] = tri
with open(OUT, 'wb') as f:
    f.write(b'Portavasos circular - interior hexagonal - D100'.ljust(80, b' '))
    f.write(struct.pack('<I', len(T))); f.write(rec.tobytes())
print('STL ->', OUT)

# ---------- vistas previas ----------
P = 12.0; M = int(2*R_OUT*P)
def fill(cs):
    pm = np.zeros((M, M), np.uint8)
    pts_ = [np.round(np.column_stack([(p[:, 0]+R_OUT)*P, (R_OUT-p[:, 1])*P])*16).astype(np.int32) for p in cs.to_polygons()]
    cv2.fillPoly(pm, pts_, 1, shift=4)
    return pm
inner = fill(m3.CrossSection.circle(R_IN, 360)); outer = fill(m3.CrossSection.circle(R_OUT, 360))
rm = fill(red_all) & inner; bm = fill(blue_all) & inner
H = np.zeros((M, M), np.float32)
H[outer > 0] = Zt; H[inner > 0] = Z_FACE; H[rm > 0] = Z_FACE+H_RED; H[bm > 0] = Z_FACE+H_BLUE
lv = np.full((M, M, 3), 245, np.uint8)
lv[outer == 0] = (60, 60, 60); lv[(outer > 0) & (inner == 0)] = (150, 110, 60)
lv[rm > 0] = (60, 60, 230); lv[bm > 0] = (110, 50, 20)
cv2.imwrite('hex_levels.png', lv)
az, el = np.deg2rad(135), np.deg2rad(30)
dx, dy = np.cos(az), -np.sin(az)
sh = np.zeros_like(H)
for k in range(1, int(1.6*P/np.tan(el))+2):
    Hs = np.roll(np.roll(H, int(round(-dy*k)), 0), int(round(-dx*k)), 1)
    sh = np.maximum(sh, (Hs - H - k*np.tan(el)/P) > 0.02)
gy, gx = np.gradient(H*P)
L = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
nz = 1/np.sqrt(gx**2+gy**2+1)
lam = np.clip(-gx*nz*L[0] + gy*nz*L[1] + nz*L[2], 0, 1)
v = 0.42 + 0.58*lam*(1-0.55*sh)
img = np.clip(np.dstack([v*0.96, v*0.975, v])*255, 0, 255).astype(np.uint8)
img[outer == 0] = (45, 45, 48)
cv2.imwrite('hex_render.png', img)
