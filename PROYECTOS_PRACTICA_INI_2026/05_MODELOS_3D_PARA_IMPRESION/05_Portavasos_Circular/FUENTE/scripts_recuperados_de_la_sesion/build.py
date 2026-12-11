"""Portavasos circular Ø100 mm - Día del Personal de Campo (relieve monocromo).
Unidades: mm. Cara superior con relieve en 2 niveles:
  azul del diseño  -> +1.0 mm   |   rojo del diseño -> +0.6 mm   |   blanco -> plano
"""
import cv2, numpy as np, struct, sys
import manifold3d as m3
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = sys.argv[1] if len(sys.argv) > 1 else 'portavasos.stl'

# ---------------- parámetros ----------------
R_OUT   = 50.0    # radio exterior
R_IN    = 46.5    # radio interior del aro (cara)
Z_FACE  = 3.0     # espesor base
H_RIM   = 1.4     # aro sobre la cara
H_BLUE  = 1.0
H_RED   = 0.6
CH_BOT  = 0.5     # chaflán inferior (anti pata de elefante)
CH_TOP  = 0.6     # chaflán exterior del aro
ROT_DEG = 0.45    # corrección de giro medida en la foto
SHIFT_X = -1.10   # centrado medido en la foto
PX = 20.0         # px/mm de rect.png
N = 2000
m3.set_circular_segments(256)

# ---------------- 1. segmentación ----------------
img = cv2.imread('rect.png').astype(np.float32)
Bc, Gc, Rc = img[..., 0], img[..., 1], img[..., 2]
lum = 0.299*Rc + 0.587*Gc + 0.114*Bc
red = ((Rc-Gc > 95) & (Rc > 140)).astype(np.float32)
blue = ((lum < 150) & (Bc > Rc)).astype(np.float32) * (1-red)
red = cv2.GaussianBlur(red, (0, 0), 1.3) > 0.5
blue = cv2.GaussianBlur(blue, (0, 0), 1.3) > 0.5
blue &= ~red

yy, xx = np.mgrid[0:N, 0:N]
X = (xx - N/2)/PX; Y = -(yy - N/2)/PX
RR = np.hypot(X, Y)
R_CLIP = 46.2
red &= RR < R_CLIP; blue &= RR < R_CLIP

# cajas de texto / líneas (coordenadas de la foto rectificada) -> se reemplazan por geometría limpia
TEXT_BOXES = [(-22.0, 24.0, 14.7, 19.6), (-16.5, 18.5, 5.4, 13.9), (-41.5, 43.8, -2.3, 5.3),
              (-25.0, 27.5, -6.9, -2.9), (-38.6, -26.0, -6.3, -4.4), (28.3, 41.2, -6.6, -4.9)]

def clean(mask, min_area_mm2=0.25):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        x0, x1 = (x-N/2)/PX, (x+w-N/2)/PX
        y1, y0 = -(y-N/2)/PX, -(y+h-N/2)/PX
        if a/PX**2 < min_area_mm2:
            continue
        if any(x0 >= bx0 and x1 <= bx1 and y0 >= by0 and y1 <= by1 for bx0, bx1, by0, by1 in TEXT_BOXES):
            continue
        comp = lab == i
        if RR[comp].min() > 45.0:      # sombras del borde interior del aro
            continue
        keep[i] = True
    return keep[lab]

red, blue = clean(red), clean(blue)

def disk(rmm):
    r = max(1, int(round(rmm*PX)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))

def thicken(mask, min_w=0.6, add=0.15):
    """engrosa trazos más finos que min_w para que sean imprimibles (boquilla 0.4)."""
    m8 = mask.astype(np.uint8)
    opened = cv2.morphologyEx(m8, cv2.MORPH_OPEN, disk(min_w/2)) > 0
    thin = (mask & ~opened).astype(np.uint8)
    # solo trazos finos largos (no las esquinas agudas que la apertura recorta)
    n, lab, st, _ = cv2.connectedComponentsWithStats(thin, 8)
    big = np.zeros(n, bool)
    big[1:] = (st[1:, cv2.CC_STAT_AREA] / PX**2 > 0.45) | (np.maximum(st[1:, cv2.CC_STAT_WIDTH], st[1:, cv2.CC_STAT_HEIGHT]) / PX > 1.2)
    thin = big[lab].astype(np.uint8)
    return mask | (cv2.dilate(thin, disk(add)) > 0)

blue = thicken(blue)
red = thicken(red) & ~blue

# extensión radial de las franjas que tocan el aro (para que se fundan con el aro tras recentrar)
def extend_radial(mask, r_src=R_CLIP-0.25, r_to=49.5):
    out = mask.copy()
    ring = (RR > r_src) & (RR < r_to)
    s = r_src / RR[ring]
    u = (X[ring]*s)*PX + N/2; v = -(Y[ring]*s)*PX + N/2
    out[ring] = mask[np.clip(np.round(v).astype(int), 0, N-1), np.clip(np.round(u).astype(int), 0, N-1)]
    return out

blue = extend_radial(blue); red = extend_radial(red) & ~blue
blue = cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_OPEN, disk(0.1)) > 0
red = cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_OPEN, disk(0.1)) > 0
# aro de la canasta: barra blanca con contorno azul limpio de 0.6 mm (el original era ~0.25 mm)
bar = np.zeros((N, N), np.uint8)
bx0, bx1, by0, by1, br = -33.2, -19.95, -18.72, -17.52, 0.45
cv2.rectangle(bar, (int(N/2+(bx0+br)*PX), int(N/2-by1*PX)), (int(N/2+(bx1-br)*PX), int(N/2-by0*PX)), 1, -1)
cv2.rectangle(bar, (int(N/2+bx0*PX), int(N/2-(by1-br)*PX)), (int(N/2+bx1*PX), int(N/2-(by0+br)*PX)), 1, -1)
for cx_, cy_ in ((bx0+br, by1-br), (bx1-br, by1-br), (bx0+br, by0+br), (bx1-br, by0+br)):
    cv2.circle(bar, (int(N/2+cx_*PX), int(N/2-cy_*PX)), int(br*PX), 1, -1)
bar = bar > 0
ring = (cv2.dilate(bar.astype(np.uint8), disk(0.6)) > 0) & ~bar
blue = (blue | ring) & ~bar
red &= ~(bar | ring)
cv2.imwrite('final_blue.png', blue.astype(np.uint8)*255)
cv2.imwrite('final_red.png', red.astype(np.uint8)*255)

# ---------------- 2. vectorización ----------------
th = np.deg2rad(ROT_DEG)
ROT = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])

def mask_to_cs(mask):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in cnts:
        if len(c) < 3:
            continue
        c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(np.float64)
        if len(c) < 3:
            continue
        p = np.column_stack([(c[:, 0]-N/2+0.5)/PX, -(c[:, 1]-N/2+0.5)/PX])
        p = p @ ROT.T
        p[:, 0] += SHIFT_X
        polys.append(p)
    cs = m3.CrossSection(polys, m3.FillRule.EvenOdd)
    # suavizado leve de bordes pixelados (cierre + apertura de 0.08 mm)
    return cs.offset(0.08).offset(-0.16).offset(0.08)

cs_blue = mask_to_cs(blue)
cs_red = mask_to_cs(red)

# ---------------- 3. textos ----------------
FONTS = r'C:\Windows\Fonts'
def text_cs(s, font, cap, baseline, width=None, cx=0.0, grow=0.04):
    fp = FontProperties(fname=f'{FONTS}\\{font}')
    S = 200.0
    capH = TextPath((0, 0), 'H', size=S, prop=fp).get_extents().height
    tp = TextPath((0, 0), s, size=S, prop=fp)
    polys = [np.array(p, float) for p in tp.to_polygons(closed_only=True) if len(p) >= 3]
    k = cap / capH
    ext = tp.get_extents()
    w = ext.width * k
    sx = k * (width / w if width else 1.0)
    out = []
    for p in polys:
        q = np.column_stack([(p[:, 0]-ext.x0)*sx, p[:, 1]*k])
        out.append(q)
    W = ext.width * sx
    out = [q + np.array([cx - W/2, baseline]) for q in out]
    cs = m3.CrossSection(out, m3.FillRule.EvenOdd)
    stem = TextPath((0, 0), 'I', size=S, prop=fp).get_extents().width * sx
    print(f'  "{s}": cap {cap:.2f}  ancho {W:.2f}  escala x {sx/k:.3f}  trazo ~{stem+2*grow:.2f} mm')
    return cs.offset(grow) if grow else cs

print('Textos:')
t1 = text_cs('CANAL DE PANAMÁ', 'seguisb.ttf', 3.35, 15.10, width=44.6, grow=0.05)
t2 = text_cs('DÍA DEL', 'seguibli.ttf', 5.95, 5.80, width=33.6)
t3 = text_cs('PERSONAL DE CAMPO', 'segoeuib.ttf', 6.15, -1.65, width=83.6)
t4 = text_cs('DÍA DEL PERSONAL DE CAMPO', 'seguisb.ttf', 3.0, -6.65, grow=0.05)
# líneas separadoras
LY, LT = -5.12, 0.8
LX0, LX1 = 32.6, 40.6
lines = m3.CrossSection([np.array([[-LX1, LY-LT/2], [-LX0, LY-LT/2], [-LX0, LY+LT/2], [-LX1, LY+LT/2]]),
                         np.array([[LX0, LY-LT/2], [LX1, LY-LT/2], [LX1, LY+LT/2], [LX0, LY+LT/2]])])

blue_all = cs_blue + t1 + t2 + t4 + lines
red_all = (cs_red + t3) - blue_all

# rellena rendijas blancas < 0.3 mm junto al rojo (no imprimibles) con nivel rojo
u_all = blue_all + red_all
red_all = red_all + (((u_all.offset(0.15).offset(-0.15)) - u_all) ^ red_all.offset(0.3)) - blue_all

# recorte al interior del aro (con solape bajo el aro para fusionar)
clip = m3.CrossSection.circle(R_IN + 0.4, 256)
blue_all = blue_all ^ clip
red_all = red_all ^ clip
def drop_specks(cs, amin=0.03):
    return m3.CrossSection.compose([p for p in cs.decompose() if p.area() > amin])
blue_all = drop_specks(blue_all)
red_all = drop_specks(red_all)

# ---------------- 4. sólidos ----------------
prof = m3.CrossSection([np.array([
    [0, 0], [R_OUT-CH_BOT, 0], [R_OUT, CH_BOT], [R_OUT, Z_FACE+H_RIM-CH_TOP],
    [R_OUT-CH_TOP, Z_FACE+H_RIM], [R_IN, Z_FACE+H_RIM], [R_IN, Z_FACE], [0, Z_FACE]])])
body = m3.Manifold.revolve(prof, 360)
eps = 0.02
relief_b = m3.Manifold.extrude(blue_all, H_BLUE + eps).translate((0, 0, Z_FACE - eps))
relief_r = m3.Manifold.extrude(red_all, H_RED + eps).translate((0, 0, Z_FACE - eps))
solid = body + relief_b + relief_r
solid = max(solid.decompose(), key=lambda p: p.volume()).simplify(0.002)
print('status', solid.status(), 'genus', solid.genus(), 'tris', solid.num_tri(), 'vol cm3 %.2f' % (solid.volume()/1000))
bb = solid.bounding_box()
print('bbox', [round(v, 3) for v in bb])

mesh = solid.to_mesh()
V = np.asarray(mesh.vert_properties)[:, :3].astype(np.float32)
T = np.asarray(mesh.tri_verts).astype(np.int64)
tri = V[T]
nrm = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
rec['n'] = nrm; rec['v'] = tri
with open(OUT, 'wb') as f:
    f.write(b'Portavasos Dia del Personal de Campo D100 relieve'.ljust(80, b' '))
    f.write(struct.pack('<I', len(T)))
    f.write(rec.tobytes())
print('STL ->', OUT)

# ---------------- 5. vista previa (mapa de alturas sombreado) ----------------
P = 12.0; M = int(2*R_OUT*P)
H = np.zeros((M, M), np.float32)
def fill(cs, h):
    pm = np.zeros((M, M), np.uint8)
    pts = [np.round(np.column_stack([(p[:, 0]+R_OUT)*P, (R_OUT-p[:, 1])*P])*16).astype(np.int32) for p in cs.to_polygons()]
    cv2.fillPoly(pm, pts, 1, lineType=cv2.LINE_8, shift=4)
    return pm
inner = fill(m3.CrossSection.circle(R_IN, 256), 1)
outer = fill(m3.CrossSection.circle(R_OUT, 256), 1)
H[outer > 0] = Z_FACE + H_RIM
H[inner > 0] = Z_FACE
rm = fill(red_all, 1) & inner; bm = fill(blue_all, 1) & inner
H[rm > 0] = Z_FACE + H_RED
H[bm > 0] = Z_FACE + H_BLUE
gy, gx = np.gradient(H*P*1.0)
L = np.array([-1, 1, 1.2]); L /= np.linalg.norm(L)
nz = 1/np.sqrt(gx**2+gy**2+1)
shade = (-gx*nz*L[0] + gy*nz*L[1] + nz*L[2])
img_p = np.clip(0.25 + 0.75*shade, 0, 1)
img_p = (np.dstack([img_p*0.97, img_p*0.97, img_p])*255).astype(np.uint8)
img_p[outer == 0] = (60, 60, 60)
cv2.imwrite('preview.png', img_p)

# mapa por niveles (para verificar contra la foto)
lv = np.full((M, M, 3), 245, np.uint8)
lv[outer == 0] = (60, 60, 60)
lv[(outer > 0) & (inner == 0)] = (150, 110, 60)
lv[rm > 0] = (60, 60, 230)
lv[bm > 0] = (110, 50, 20)
cv2.imwrite('levels.png', lv)
