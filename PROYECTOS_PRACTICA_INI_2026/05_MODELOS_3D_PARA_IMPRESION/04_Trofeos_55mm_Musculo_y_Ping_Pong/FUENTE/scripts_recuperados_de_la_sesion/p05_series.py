"""Trofeo 05 PING PONG para la serie 'Dia del Personal de Campo INI 2026'.
Base, placa, logo y texto replican D:/modelar stl/fuente/trofeos.py (mismas cotas, fuentes y disposicion).
Uso: p05_series.py <serie|55> <carpeta_trabajo>
Unidades mm; Z arriba; frente del trofeo hacia -Y.
"""
import numpy as np, sys, time, json, math, cv2
from scipy import ndimage as ndi
from skimage import measure
import manifold3d as mf
import fast_simplification as fs
import trimesh
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path

MODE, WORK = sys.argv[1], sys.argv[2]
t0 = time.time()
NAT_H = 72.0 + 36.0 + 71.5            # alto nativo: pedestal + mango visible + pala
if MODE == "serie":
    S, VOX = 1.0, 0.15
    TEXT_RELIEF, TEXT_SINK, PLQ_T, POCKET_CLR, GROOVE_W, GROOVE_D, BOLD, PLQ_RHO = 0.8, 0.3, 2.0, 0.2, 1.0, 0.6, 0.0, 0.4
    TARGETS = dict(rub=160_000, white=380_000, single=420_000)
else:
    S, VOX = 55.0 / NAT_H, 0.04
    # minimos absolutos para que el texto se imprima a 55 mm (boquilla 0.4)
    TEXT_RELIEF, TEXT_SINK, PLQ_T, POCKET_CLR, GROOVE_W, GROOVE_D, BOLD, PLQ_RHO = 0.4, 0.2, 1.0, 0.12, 0.45, 0.3, 0.06, 0.2
    TARGETS = dict(rub=120_000, white=260_000, single=320_000)
RES = VOX / 4
print(f"modo={MODE}  escala S={S:.5f}  alto objetivo={NAT_H*S:.3f} mm")

# =============================== BASE (cotas de trofeos.py x S) ===============================
PLATE = (56.0 * S, 36.0 * S, 8.0 * S)
PED_Z0, PED_Z1 = 7.6 * S, 72.0 * S
PED_BOT, PED_TOP = (52.0 * S, 32.0 * S), (44.0 * S, 25.0 * S)
Z0 = PED_Z1
_dy, _dz = PED_BOT[1] - PED_TOP[1], PED_Z1 - 8.0 * S
FACE_L = math.hypot(_dy, _dz)
FU = np.array([1.0, 0, 0]); FV = np.array([0, _dy / FACE_L, _dz / FACE_L]); FN = np.array([0, -_dz / FACE_L, _dy / FACE_L])
O_FACE = np.array([0, -PED_BOT[1], 8.0 * S]) + FV * 5.0 * S
M_FACE = np.column_stack([FU, FV, FN, O_FACE])            # 3x4: local (x, y, z=normal) -> mundo
PLAQUE_H = 54.0 * S
PLAQUE_CORNERS = [(-43.0 * S, 3.0 * S), (43.0 * S, 3.0 * S), (36.3 * S, 51.0 * S), (-36.3 * S, 51.0 * S)]
PLAQUE_R = 3.0 * S
def plaque_hw(y): return 46.4 * S - 6.7 * y / 54.0
SEG = 96 if MODE == "serie" else 64


def at(z):
    f = (z - 8.0 * S) / (PED_Z1 - 8.0 * S)
    return (PED_BOT[0] + (PED_TOP[0] - PED_BOT[0]) * f, PED_BOT[1] + (PED_TOP[1] - PED_BOT[1]) * f)


def rrect(hw, hd, r, z, h=1e-3):
    cs = mf.CrossSection.square((2 * hw - 2 * r, 2 * hd - 2 * r), center=True).offset(r, mf.JoinType.Round, circular_segments=SEG)
    return mf.Manifold.extrude(cs, h).translate((0, 0, z))


def build_base():
    r = 1.5 * S
    plate = mf.Manifold.batch_hull([mf.Manifold.sphere(r, SEG).translate((sx * (PLATE[0] - r), sy * (PLATE[1] - r), z))
                                    for sx in (-1, 1) for sy in (-1, 1) for z in (r, PLATE[2] - r)])
    rb = 1.2 * S
    bx, by = at(PED_Z0)
    zt = PED_Z1 - rb; tx, ty = at(zt)
    tops = [mf.Manifold.sphere(rb, SEG).translate((sx * (tx - rb), sy * (ty - rb), zt)) for sx in (-1, 1) for sy in (-1, 1)]
    ped = mf.Manifold.batch_hull([rrect(bx, by, rb, PED_Z0)] + tops)
    return plate + ped


def plaque_outline(r, z0, z1, rho=0.0):
    """casco de discos de radio r en las esquinas de la placa, entre z0 y z1 (coordenadas locales de la cara)."""
    parts = []
    for x, y in PLAQUE_CORNERS:
        if rho > 0:
            parts.append(mf.Manifold.cylinder(z1 - z0, r - rho, r - rho, SEG).translate((x, y, z0)))
            parts.append(mf.Manifold.cylinder(z1 - z0 - 2 * rho, r, r, SEG).translate((x, y, z0 + rho)))
        else:
            parts.append(mf.Manifold.cylinder(z1 - z0, r, r, SEG).translate((x, y, z0)))
    return mf.Manifold.batch_hull(parts)


def to_face(m): return m.transform(M_FACE)


# =============================== TEXTO Y LOGO ===============================
FONT_DIR = "C:/Windows/Fonts/"
_fp = {}


def flatten(path, n=10):
    polys, cur = [], []
    for verts, code in path.iter_segments(curves=True, simplify=False):
        if code == Path.MOVETO:
            if len(cur) > 2: polys.append(np.array(cur))
            cur = [verts[-2:]]
        elif code == Path.LINETO:
            cur.append(verts[-2:])
        elif code == Path.CURVE3:
            p0, p1, p2 = np.array(cur[-1]), verts[0:2], verts[2:4]
            for t in np.linspace(0, 1, n + 1)[1:]:
                cur.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2)
        elif code == Path.CURVE4:
            p0, p1, p2, p3 = np.array(cur[-1]), verts[0:2], verts[2:4], verts[4:6]
            for t in np.linspace(0, 1, n + 1)[1:]:
                cur.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3)
        elif code == Path.CLOSEPOLY:
            if len(cur) > 2: polys.append(np.array(cur))
            cur = []
    if len(cur) > 2: polys.append(np.array(cur))
    return polys


def text_cs(s, fname, cap, baseline, maxw):
    fp = _fp.setdefault(fname, FontProperties(fname=FONT_DIR + fname))
    e = TextPath((0, 0), "H", size=1000, prop=fp).get_extents()
    ratio, base_off = (e.y1 - e.y0) / 1000, e.y0 / 1000
    big = 1000.0
    polys = flatten(TextPath((0, 0), s, size=big, prop=fp))
    allp = np.concatenate(polys)
    xmin, xmax = allp[:, 0].min(), allp[:, 0].max()
    size = cap / ratio
    k = size / big
    sc = 1.0
    if maxw and (xmax - xmin) * k > maxw: sc = maxw / ((xmax - xmin) * k)
    out = [np.column_stack([(p[:, 0] - (xmin + xmax) / 2) * k * sc, (p[:, 1] - base_off * big) * k * sc + baseline]) for p in polys]
    cs = mf.CrossSection([o.tolist() for o in out], mf.FillRule.NonZero)
    return cs, sc


def plaque_content(category):
    lines = [
        ("CANAL DE PANAMÁ", "arialbd.ttf", 3.4, 38.5, "azul"),
        ("PRIMER LUGAR", "ariblk.ttf", 6.0, 28.5, "azul"),
        (category, "ariblk.ttf", 5.4, 19.5, "rojo"),
        ("DÍA DEL PERSONAL DE CAMPO", "arialbd.ttf", 3.2, 11.5, "azul"),
        ("INI 2026", "ariblk.ttf", 4.0, 4.0, "azul"),
    ]
    out = {"azul": [], "rojo": []}
    info = []
    for s, f, cap, base, col in lines:
        maxw = (2 * plaque_hw(base * S + cap * S / 2) - 10 * S)
        cs, sc = text_cs(s, f, cap * S, base * S, maxw)
        out[col].append(cs)
        info.append((s, round(cap * S * sc, 3)))
    logo = json.load(open("D:/modelar stl/fuente/logo_estrella.json", encoding="utf-8"))
    for col in ("azul", "rojo"):
        loops = [[(x * S, y * S + 48.0 * S) for x, y in loop] for loop in logo[col]]
        out[col].append(mf.CrossSection(loops, mf.FillRule.NonZero))
    res = {}
    for col, lst in out.items():
        cs = mf.CrossSection.batch_boolean(lst, mf.OpType.Add) if len(lst) > 1 else lst[0]
        if BOLD > 0: cs = cs.offset(BOLD, mf.JoinType.Round, circular_segments=16)
        res[col] = cs.simplify(0.002 * max(S, 0.3))
    return res, info


TXT, TXT_INFO = plaque_content("PING PONG")
print("lineas (texto, altura de mayuscula mm):", TXT_INFO)
# grosor minimo de trazo del texto (rasterizado a 0.01 mm)
def min_stroke(cs):
    polys = cs.to_polygons(); allp = np.concatenate(polys)
    r = 0.005; x0, y0 = allp.min(0) - 0.1
    W, H = (np.ptp(allp, 0) / r + 40).astype(int)
    img = np.zeros((H, W), np.uint8)
    cv2.fillPoly(img, [np.round(((p - [x0, y0]) / r) * 16).astype(np.int32) for p in polys], 1, cv2.LINE_8, shift=4)
    from skimage.morphology import skeletonize
    d = ndi.distance_transform_edt(img) * r * 2
    sk = skeletonize(img.astype(bool))
    v = d[sk]; return np.percentile(v, [2, 10, 50])
for col in TXT: print(f"  trazo texto {col}: p2/p10/p50 = {np.round(min_stroke(TXT[col]), 3)} mm")


def text_solid(col, z0, z1):
    return to_face(mf.Manifold.extrude(TXT[col], z1 - z0).translate((0, 0, z0)))


# =============================== RAQUETA + BOLA (SDF) ===============================
HEAD_W, HEAD_H, HEAD_N, HEAD_EGG = 68.0 * S, 71.5 * S, 2.2, 0.03
HANDLE_VIS = 36.0 * S                      # mango ~23 % mas corto que la version anterior
NECK_W, THROAT_R = 12.6 * S, 11.0 * S
H_W, H_T, H_CH = 15.5 * S, 14.8 * S, 1.8 * S
Z_HEAD_BOT = Z0 + HANDLE_VIS
Z_HANDLE_SIDE, Z_HANDLE_TIP = Z_HEAD_BOT + 2.2 * S, Z_HEAD_BOT + 4.8 * S
Z_RUBBER = Z_HEAD_BOT + 5.9 * S
CORE_T, RUB_T, RUB_R, CORE_R = 5.2 * S, 3.0 * S, 1.3 * S, 0.55 * S
BALL_R = 10.0 * S
BALL_C = (H_W / 2 + BALL_R - 0.55 * S, 0.0, Z0 + BALL_R - 0.9 * S)
EMBED = 2.0 * S
H_TOT = Z_HEAD_BOT + HEAD_H

X0, X1 = -(HEAD_W / 2 + THROAT_R + 4 * S), (HEAD_W / 2 + THROAT_R + 4 * S)
ZA, ZB = Z0 - EMBED - 2 * S, H_TOT + THROAT_R + 3 * S
nx, nz = int(round((X1 - X0) / RES)), int(round((ZB - ZA) / RES))


def raster(poly_list):
    m = np.zeros((nz, nx), np.uint8)
    pts = [np.round(np.stack([(p[:, 0] - X0) / RES - 0.5, (ZB - p[:, 1]) / RES - 0.5], 1) * 16).astype(np.int32) for p in poly_list]
    cv2.fillPoly(m, pts, 1, cv2.LINE_8, shift=4)
    return m.astype(bool)


def sdf2(mask):
    return np.where(mask, -(ndi.distance_transform_edt(mask, sampling=RES) - RES / 2),
                    ndi.distance_transform_edt(~mask, sampling=RES) - RES / 2).astype(np.float32)


zc = Z_HEAD_BOT + HEAD_H / 2; a, b = HEAD_W / 2, HEAD_H / 2
th = np.linspace(0, 2 * np.pi, 4000, endpoint=False)
hx = a * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / HEAD_N)
hz = b * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / HEAD_N)
hx *= 1 + HEAD_EGG * hz / b
head = np.stack([hx, hz + zc], 1)
neck = np.array([[-NECK_W / 2, ZA + 1 * S], [NECK_W / 2, ZA + 1 * S], [NECK_W / 2, zc], [-NECK_W / 2, zc]])
core_m = sdf2(sdf2(raster([head, neck])) <= THROAT_R) <= -THROAT_R
ZZ = (ZB - (np.arange(nz) + 0.5) * RES)[:, None]
core_m &= ZZ >= Z0 - EMBED
rub_m = core_m & (ZZ >= Z_RUBBER)
xs = np.linspace(-H_W / 2, H_W / 2, 200)
arc = Z_HANDLE_SIDE + (Z_HANDLE_TIP - Z_HANDLE_SIDE) * np.sqrt(np.clip(1 - (xs / (H_W / 2)) ** 2, 0, 1))
handle = np.concatenate([[[-H_W / 2, Z0 - EMBED]], np.stack([xs, arc], 1), [[H_W / 2, Z0 - EMBED]]])
hand_m = raster([handle])
SD = {}
fdn = 4
for k, m in [("core", core_m), ("rub", rub_m), ("hand", hand_m)]:
    s = sdf2(m)
    SD[k] = s[: nz // fdn * fdn, : nx // fdn * fdn].reshape(nz // fdn, fdn, nx // fdn, fdn).mean((1, 3))
gz = ZB - (np.arange(nz // fdn) + 0.5) * VOX; gx = X0 + (np.arange(nx // fdn) + 0.5) * VOX
kz = (gz <= H_TOT + 1.5 * S) & (gz >= Z0 - EMBED - 1.0 * S); kx = np.abs(gx) <= HEAD_W / 2 * 1.04 + 1.5 * S
for k in SD: SD[k] = SD[k][kz][:, kx]
gz, gx = gz[kz], gx[kx]
print(f"perfiles raqueta ok, rejilla {SD['core'].shape} ({time.time()-t0:.1f}s)")


def RE(d2, dy, r):
    ax, ay = d2 + r, dy + r
    return np.minimum(np.maximum(ax, ay), 0) + np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) - r


def rubber(y, sgn, inner):
    return np.maximum(RE(SD["rub"], sgn * y - (CORE_T / 2 + RUB_T), RUB_R), inner - sgn * y)


def field(kind, Y):
    out = np.empty((len(gz), len(gx), len(Y)), np.float32)
    Zg = np.broadcast_to(gz[:, None], (len(gz), len(gx))); Xg = np.broadcast_to(gx[None, :], (len(gz), len(gx)))
    for k, y in enumerate(Y):
        if kind == "red":
            v = rubber(y, -1, CORE_T / 2)
        elif kind == "blue":
            v = rubber(y, 1, CORE_T / 2)
        else:
            core = RE(SD["core"], abs(y) - CORE_T / 2, CORE_R)
            dyh = abs(y) - H_T / 2
            hand = np.maximum(np.maximum(SD["hand"], dyh), (SD["hand"] + dyh + H_CH) / np.sqrt(2))
            ball = np.sqrt((Xg - BALL_C[0]) ** 2 + (y - BALL_C[1]) ** 2 + (Zg - BALL_C[2]) ** 2) - BALL_R
            v = np.minimum.reduce([core, hand, ball])
            if kind == "single":
                ov = CORE_T / 2 - CORE_R - 0.1 * S   # solape bajo el redondeo del nucleo: sin cunas finas
                v = np.minimum(v, rubber(y, -1, ov)); v = np.minimum(v, rubber(y, 1, ov))
        out[:, :, k] = v
    return out


def mc(kind, ymin, ymax, target):
    Y = np.arange(ymin, ymax + VOX / 2, VOX)
    vol = np.pad(field(kind, Y), 1, constant_values=1.0)
    v, fc, _, _ = measure.marching_cubes(vol, 0.0, spacing=(VOX,) * 3, allow_degenerate=False)
    del vol
    V = np.empty_like(v)
    V[:, 0] = gx[0] + v[:, 1] - VOX; V[:, 1] = Y[0] + v[:, 2] - VOX; V[:, 2] = gz[0] - (v[:, 0] - VOX)
    if len(fc) > target:
        V, fc = fs.simplify(V.astype(np.float32), fc.astype(np.int32), target_count=target, agg=7)
    def mk(F):
        return mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(V, np.float32), tri_verts=np.ascontiguousarray(F, np.uint32)))
    m = mk(fc)
    if m.volume() < 0: m = mk(fc[:, ::-1])
    assert m.status() == mf.Error.NoError, (kind, m.status())
    print(f"  {kind}: vol {m.volume():.1f} mm3, tri {m.num_tri()}, genus {m.genus()} ({time.time()-t0:.1f}s)")
    return m


YW = BALL_R + 0.3 * S + 2 * VOX
red = mc("red", -(CORE_T / 2 + RUB_T) - 3 * VOX, -CORE_T / 2 + 3 * VOX, TARGETS["rub"])
blue = mc("blue", CORE_T / 2 - 3 * VOX, CORE_T / 2 + RUB_T + 3 * VOX, TARGETS["rub"])
white = mc("white", -YW, YW, TARGETS["white"])
racket_single = mc("single", -YW, YW, TARGETS["single"])

# =============================== ENSAMBLES ===============================
base = build_base()
print(f"base ok vol {base.volume():.0f} ({time.time()-t0:.1f}s)")
# --- pieza unica (como *_completo.stl de la serie): ranura de marco + texto en relieve sobre la cara
ring = plaque_outline(PLAQUE_R + GROOVE_W, -GROOVE_D, 2.0 * S + 1) - plaque_outline(PLAQUE_R, -GROOVE_D - 0.5, 2.0 * S + 2)
completo = (base - to_face(ring)) + racket_single + text_solid("azul", -TEXT_SINK, TEXT_RELIEF) + text_solid("rojo", -TEXT_SINK, TEXT_RELIEF)
# --- multicolor (como multicolor/*): cuerpos por color en su sitio + placa impresa aparte (plana)
pocket = to_face(plaque_outline(PLAQUE_R + POCKET_CLR, -PLQ_T, 3.0 * S + 1))
cuerpo_blanco = white
cuerpo_rojo = red
cuerpo_azul = ((base - pocket) - white) + blue
placa_flat = plaque_outline(PLAQUE_R, -PLQ_T, 0.0, PLQ_RHO)
txt_az_flat = mf.Manifold.extrude(TXT["azul"], TEXT_RELIEF)
txt_rj_flat = mf.Manifold.extrude(TXT["rojo"], TEXT_RELIEF)
M_PRINT = (0, -PLAQUE_H / 2, PLQ_T)
placa_blanco, texto_azul, texto_rojo = [m.translate(M_PRINT) for m in (placa_flat, txt_az_flat, txt_rj_flat)]
# --- placa y texto en su sitio (solo para el 3MF multicolor montado y las vistas previas)
placa_insitu = to_face(plaque_outline(PLAQUE_R + POCKET_CLR, -PLQ_T, 0.0))
texto_azul_insitu = text_solid("azul", 0.0, TEXT_RELIEF)
texto_rojo_insitu = text_solid("rojo", 0.0, TEXT_RELIEF)

OUT = dict(completo=completo, cuerpo_azul=cuerpo_azul, cuerpo_blanco=cuerpo_blanco, cuerpo_rojo=cuerpo_rojo,
           placa_blanco=placa_blanco, placa_texto_azul=texto_azul, placa_texto_rojo=texto_rojo,
           insitu_placa=placa_insitu, insitu_texto_azul=texto_azul_insitu, insitu_texto_rojo=texto_rojo_insitu)
for k, m in OUT.items():
    bb = m.bounding_box()
    print(f"{k:20s} {m.status().name} vol={m.volume():10.2f} X[{bb[0]:.2f},{bb[3]:.2f}] Y[{bb[1]:.2f},{bb[4]:.2f}] Z[{bb[2]:.3f},{bb[5]:.3f}] genus={m.genus()}")
# interferencias del juego montado
asm = ["cuerpo_azul", "cuerpo_blanco", "cuerpo_rojo", "insitu_placa", "insitu_texto_azul", "insitu_texto_rojo"]
for i in range(len(asm)):
    for j in range(i + 1, len(asm)):
        iv = (OUT[asm[i]] ^ OUT[asm[j]]).volume()
        if iv > 1e-3: print(f"  ! interferencia {asm[i]} / {asm[j]} = {iv:.4f} mm3")


def save(m, name):
    for it in range(6):
        m = m.simplify(1e-3 * max(S, 0.5)); me = m.to_mesh()
        v32, f32 = me.vert_properties[:, :3].astype(np.float32), me.tri_verts.astype(np.int64)
        t = trimesh.Trimesh(v32.astype(np.float64), f32, process=True)
        if t.is_watertight and t.is_winding_consistent: break
        m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(v32), tri_verts=np.ascontiguousarray(f32, np.uint32)))
    print(f"  guardado {name}: estanco_f32={t.is_watertight} ({it+1}), tri={len(f32)}")
    np.savez(f"{WORK}/pp_{MODE}_{name}.npz", v=v32, f=f32)


for k, m in OUT.items(): save(m, k)
json.dump(dict(S=S, H_TOT=H_TOT, Z0=Z0, text=TXT_INFO, relief=TEXT_RELIEF, bold=BOLD, plaque_t=PLQ_T,
               handle_vis=HANDLE_VIS, head=(HEAD_W, HEAD_H), ball_d=2 * BALL_R, base=(2 * PLATE[0], 2 * PLATE[1], PLATE[2])),
          open(f"{WORK}/pp_{MODE}_meta.json", "w"), indent=1, ensure_ascii=False)
print(f"listo ({time.time()-t0:.1f}s)")
