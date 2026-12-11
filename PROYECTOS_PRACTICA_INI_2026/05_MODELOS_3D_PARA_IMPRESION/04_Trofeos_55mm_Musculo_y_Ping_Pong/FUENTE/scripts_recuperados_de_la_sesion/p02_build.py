"""Trofeo Ping Pong (1 raqueta vertical + bola al pie). mm; X ancho, Y fondo (frente = -Y), Z arriba."""
import numpy as np, sys, time, json, cv2
from scipy import ndimage as ndi
from skimage import measure
import manifold3d as mf
import fast_simplification as fs
import trimesh

work = sys.argv[1]; t0 = time.time()
# ============================== PARAMETROS (escala 0.0466 mm/px de la foto) ==============================
H_TOT = 55.0
# base
PL_W, PL_H, PL_M = 32.6, 2.7, 1.0          # zocalo: ancho, alto, vuelo respecto al tronco
FR_WB, FR_WT, FR_H = 30.6, 23.5, 19.0      # tronco: ancho abajo/arriba, alto
FR_DT = 12.0                               # fondo superior del tronco (criterio de diseno)
TAN = (FR_WB - FR_WT) / 2 / FR_H           # conicidad de las 4 caras (~10.6 deg)
FR_DB = FR_DT + 2 * FR_H * TAN
PL_D = FR_DB + 2 * PL_M
Z_TOP = PL_H + FR_H                        # cara superior de la base (21.7)
PLQ_BT, PLQ_BB, PLQ_BS = 1.54, 0.6, 1.54   # marco de placa: arriba, abajo, lados
PLQ_POCKET, PLQ_T, PLQ_R = 0.6, 0.4, 0.3   # cajeado, espesor placa (queda 0.2 rehundida), radio esquinas
# raqueta
HEAD_W, HEAD_H, HEAD_N, HEAD_EGG = 18.4, 19.3, 2.2, 0.03
HANDLE_VIS = H_TOT - Z_TOP - HEAD_H        # 14.0 mm de mango visible bajo la pala
NECK_W, THROAT_R = 3.4, 3.0              # cuello del nucleo oculto dentro del mango
H_W, H_T, H_CH = 4.2, 4.0, 0.5             # mango: ancho, grueso, chaflan
Z_HEAD_BOT = Z_TOP + HANDLE_VIS
Z_HANDLE_SIDE, Z_HANDLE_TIP = Z_HEAD_BOT + 0.6, Z_HEAD_BOT + 1.3   # remate en arco del mango
Z_RUBBER = Z_HEAD_BOT + 1.6                # linea inferior de las gomas
CORE_T, RUB_T, RUB_R, CORE_R = 1.4, 0.8, 0.35, 0.15
BALL_D = 5.45; BALL_R = BALL_D / 2; BALL_SINK, BALL_FUSE = 0.25, 0.15
BALL_C = (H_W / 2 + BALL_R - BALL_FUSE, 0.0, Z_TOP + BALL_R - BALL_SINK)
PEG, PEG_L, CLR = 2.0, 3.0, 0.15
VOX, RES = 0.04, 0.01
print(f"fondo base: tronco {FR_DB:.2f}->{FR_DT:.2f}, zocalo {PL_D:.2f}; mango visible {HANDLE_VIS:.2f}; angulo {np.degrees(np.arctan(TAN)):.2f}")

# ============================== PERFILES 2D (plano XZ) ==============================
X0, X1, Z0, Z1 = -13.6, 13.6, 17.8, 58.8   # dominio holgado (el cierre r=3 no debe tocar el borde)
nx, nz = int(round((X1 - X0) / RES)), int(round((Z1 - Z0) / RES))


def raster(poly_list):
    m = np.zeros((nz, nx), np.uint8)
    pts = [np.round(np.stack([(p[:, 0] - X0) / RES - 0.5, (Z1 - p[:, 1]) / RES - 0.5], 1) * 16).astype(np.int32) for p in poly_list]
    cv2.fillPoly(m, pts, 1, cv2.LINE_8, shift=4)
    return m.astype(bool)


def sdf2(mask):
    return np.where(mask, -(ndi.distance_transform_edt(mask, sampling=RES) - RES / 2),
                    ndi.distance_transform_edt(~mask, sampling=RES) - RES / 2).astype(np.float32)


zc = Z_HEAD_BOT + HEAD_H / 2; a, b = HEAD_W / 2, HEAD_H / 2
th = np.linspace(0, 2 * np.pi, 3000, endpoint=False)
hx = a * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / HEAD_N)
hz = b * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / HEAD_N)
hx *= 1 + HEAD_EGG * hz / b                         # ligeramente mas ancha arriba (pala real)
head = np.stack([hx, hz + zc], 1)
neck = np.array([[-NECK_W / 2, Z0 + 1], [NECK_W / 2, Z0 + 1], [NECK_W / 2, zc], [-NECK_W / 2, zc]])
s_union = sdf2(raster([head, neck]))
core_m = sdf2(s_union <= THROAT_R) <= -THROAT_R      # cierre morfologico = garganta con radio 3 mm
ZZ = (Z1 - (np.arange(nz) + 0.5) * RES)[:, None]
core_m &= ZZ >= Z_TOP - 0.5
rub_m = core_m & (ZZ >= Z_RUBBER)
# mango: lados rectos, remate superior en arco convexo
xs = np.linspace(-H_W / 2, H_W / 2, 200)
arc = Z_HANDLE_SIDE + (Z_HANDLE_TIP - Z_HANDLE_SIDE) * np.sqrt(np.clip(1 - (xs / (H_W / 2)) ** 2, 0, 1))
handle = np.concatenate([[[-H_W / 2, Z_TOP - 0.7]], np.stack([xs, arc], 1), [[H_W / 2, Z_TOP - 0.7]]])
hand_m = raster([handle])
SD = {}
f = int(round(VOX / RES))
for k, m in [("core", core_m), ("rub", rub_m), ("hand", hand_m)]:
    s = sdf2(m)
    SD[k] = s[: nz // f * f, : nx // f * f].reshape(nz // f, f, nx // f, f).mean((1, 3))
gz = Z1 - (np.arange(nz // f) + 0.5) * VOX; gx = X0 + (np.arange(nx // f) + 0.5) * VOX
# recortar la rejilla 3D a la zona util
kz = gz <= H_TOT + 0.5; kx = np.abs(gx) <= 10.2
for k in SD: SD[k] = SD[k][kz][:, kx]
gz, gx = gz[kz], gx[kx]
print("rejilla 3D", SD["core"].shape)
print(f"perfiles 2D ok ({time.time()-t0:.1f}s)")


# ============================== SDF 3D por pieza ==============================
def RE(d2, dy, r):   # interseccion redondeada (radio r) de d2<=0 y dy<=0
    ax, ay = d2 + r, dy + r
    return np.minimum(np.maximum(ax, ay), 0) + np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) - r


def rubber(y, sgn, inner):
    return np.maximum(RE(SD["rub"], sgn * y - (CORE_T / 2 + RUB_T), RUB_R), inner - sgn * y)


def field(kind, Y):
    """vol[z, x, y]"""
    out = np.empty((len(gz), len(gx), len(Y)), np.float32)
    Zg = np.broadcast_to(gz[:, None], (len(gz), len(gx)))
    Xg = np.broadcast_to(gx[None, :], (len(gz), len(gx)))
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
            if kind == "white_kit":   # mango y nucleo con base plana en Z_TOP + espiga
                hand = np.maximum(hand, Z_TOP - Zg)
                core = np.maximum(core, Z_TOP - Zg)
                peg = np.maximum.reduce([np.abs(Xg) - PEG / 2, np.full_like(Xg, abs(y) - PEG / 2),
                                         (Z_TOP - PEG_L) - Zg, Zg - (Z_TOP + 0.3)])
                hand = np.minimum(hand, peg)
            v = np.minimum.reduce([core, hand, ball])
            if kind == "single":       # gomas solapadas 0.1 mm con el nucleo para fusion limpia
                v = np.minimum(v, rubber(y, -1, 0.6))
                v = np.minimum(v, rubber(y, 1, 0.6))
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
    if m.volume() < 0:
        m = mk(fc[:, ::-1])
    assert m.status() == mf.Error.NoError, (kind, m.status())
    print(f"  {kind}: vol {m.volume():.1f} mm3, tri {m.num_tri()}, genus {m.genus()} ({time.time()-t0:.1f}s)")
    return m


YW = BALL_R + 0.2
parts = {}
parts["goma_roja"] = mc("red", -(CORE_T / 2 + RUB_T) - 0.12, -CORE_T / 2 + 0.12, 120_000)
parts["goma_azul"] = mc("blue", CORE_T / 2 - 0.12, CORE_T / 2 + RUB_T + 0.12, 120_000)
parts["raqueta_blanco"] = mc("white_kit", -YW, YW, 260_000)
racket_single = mc("single", -YW, YW, 320_000)

# ============================== BASE (CSG exacto) ==============================
SEG = 64


def rrect(w, d, r, z, h=0.001):
    cs = mf.CrossSection.square((w - 2 * r, d - 2 * r), center=True).offset(r, mf.JoinType.Round, circular_segments=SEG)
    return mf.Manifold.extrude(cs, h).translate((0, 0, z))


c = 0.3
plinth = mf.Manifold.batch_hull([rrect(PL_W - 2 * c, PL_D - 2 * c, 0.3, 0), rrect(PL_W, PL_D, 0.6, c),
                                 rrect(PL_W, PL_D, 0.6, PL_H - c), rrect(PL_W - 2 * c, PL_D - 2 * c, 0.3, PL_H - 0.001)])


def fw(z): return FR_WB - 2 * TAN * (z - PL_H)
def fd(z): return FR_DB - 2 * TAN * (z - PL_H)


frustum = mf.Manifold.batch_hull([rrect(fw(PL_H - 0.5), fd(PL_H - 0.5), 0.5, PL_H - 0.5),
                                  rrect(fw(Z_TOP - c), fd(Z_TOP - c), 0.5, Z_TOP - c),
                                  rrect(fw(Z_TOP) - 2 * c, fd(Z_TOP) - 2 * c, 0.3, Z_TOP - 0.001)])
base_raw = plinth + frustum
# cajeado de placa en la cara frontal inclinada
alpha = np.arctan(TAN); n_out = np.array([0, -np.cos(alpha), np.sin(alpha)])
def yface(z): return -FR_DB / 2 + (z - PL_H) * TAN


def plaque_prism(off0, off1):
    zb, zt = PL_H + PLQ_BB, Z_TOP - PLQ_BT
    cyls = []
    for z in (zb + PLQ_R, zt - PLQ_R):
        hw = fw(z) / 2 - PLQ_BS - PLQ_R
        for sx in (-1, 1):
            p = np.array([sx * hw, yface(z), z]) + n_out * off0
            cyl = mf.Manifold.cylinder(off1 - off0, PLQ_R, PLQ_R, SEG).rotate((90 - np.degrees(alpha), 0, 0)).translate(tuple(p))
            cyls.append(cyl)
    return mf.Manifold.batch_hull(cyls)


# verificar orientacion del cilindro rotado (eje debe coincidir con la normal exterior)
_t = mf.Manifold.cylinder(1.0, 0.01, 0.01, 8).rotate((90 - np.degrees(alpha), 0, 0)).bounding_box()
print("eje cilindro ->", np.round([(_t[0] + _t[3]) / 2 * 2, (_t[1] + _t[4]), (_t[2] + _t[5])], 3), "normal", np.round(n_out, 3))
pocket = plaque_prism(-PLQ_POCKET, 0.5)
plaque = plaque_prism(-PLQ_POCKET, -PLQ_POCKET + PLQ_T)
recess_single = plaque_prism(-(PLQ_POCKET - PLQ_T), 0.5)          # pieza unica: panel rehundido 0.2 mm
ball_m = mf.Manifold.sphere(BALL_R, 96).translate(BALL_C)
socket = mf.Manifold.cube((PEG + 2 * CLR, PEG + 2 * CLR, PEG_L + 0.3)).translate((-PEG / 2 - CLR, -PEG / 2 - CLR, Z_TOP - PEG_L - 0.3 + 0.01))
parts["base_azul"] = base_raw - pocket - socket - ball_m
parts["placa_blanca"] = plaque
single = (base_raw - recess_single) + racket_single
for k, m in list(parts.items()) + [("pieza_unica", single)]:
    bb = m.bounding_box()
    print(f"{k:16s} status={m.status().name} vol={m.volume():8.1f}  bbox X[{bb[0]:.2f},{bb[3]:.2f}] Y[{bb[1]:.2f},{bb[4]:.2f}] Z[{bb[2]:.3f},{bb[5]:.3f}]")
# interferencias entre piezas del juego multicolor (deben ser ~0)
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        iv = (parts[names[i]] ^ parts[names[j]]).volume()
        print(f"  interseccion {names[i]} / {names[j]} = {iv:.4f} mm3")


# ============================== guardar (estable en float32) ==============================
def save(m, name):
    for it in range(6):
        m = m.simplify(1e-3); me = m.to_mesh()
        v32, f32 = me.vert_properties[:, :3].astype(np.float32), me.tri_verts.astype(np.int64)
        t = trimesh.Trimesh(v32.astype(np.float64), f32, process=True)
        if t.is_watertight and t.is_winding_consistent:
            break
        m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(v32), tri_verts=np.ascontiguousarray(f32, np.uint32)))
    print(f"  guardado {name}: estanco_f32={t.is_watertight} ({it+1} pasada/s), tri={len(f32)}")
    np.savez(f"{work}/pp_{name}.npz", v=v32, f=f32)


for k, m in list(parts.items()) + [("pieza_unica", single)]:
    save(m, k)
json.dump(dict(Z_TOP=Z_TOP, FR_DB=FR_DB, PL_D=PL_D, BALL_C=BALL_C, alpha=float(np.degrees(alpha)),
               plaque=dict(top_w=float(fw(Z_TOP - PLQ_BT) - 2 * PLQ_BS), bot_w=float(fw(PL_H + PLQ_BB) - 2 * PLQ_BS),
                           h_vert=float(Z_TOP - PLQ_BT - PL_H - PLQ_BB), slant=float((Z_TOP - PLQ_BT - PL_H - PLQ_BB) / np.cos(alpha)))),
          open(f"{work}/pp_meta.json", "w"), indent=1)
print(f"listo ({time.time()-t0:.1f}s)")
