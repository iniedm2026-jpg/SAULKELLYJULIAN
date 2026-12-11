"""Trofeo 'Músculo' - construcción del sólido (unidades: mm, X ancho, Y fondo, Z arriba)."""
import numpy as np, sys, time, json
from scipy import ndimage as ndi
from skimage import measure, morphology
import manifold3d as mf
import fast_simplification as fs

work, outdir = sys.argv[1], sys.argv[2]
t0 = time.time()
# ------------------------------ parámetros de diseño ------------------------------
H_TOT   = 55.0     # alto total exigido
H_BASE  = 6.0      # alto de la base
T_FIG   = 5.0      # espesor de la figura
R_FIG   = 0.6      # radio de redondeo de cantos de la figura
W_BOT, D_BOT, TAPER = 33.1, 14.1, 0.25   # ancho/fondo inferior y conicidad (mm de reducción total por mm de altura)
R_BASE  = 1.0      # redondeo de aristas superiores y verticales de la base
CHAMF   = 0.4      # chaflán inferior (anti "pata de elefante")
VOX     = 0.05     # resolución de voxel de la figura
X_C, Y_JUN = 218.0, 618.0

d = np.load(f"{work}/figmask.npz"); mask = d["mask"].copy()
x0, z1, RES, K = float(d["x0"]), float(d["z1"]), float(d["res"]), float(d["K"])
nz, nx = mask.shape
def px2idx(px, py):
    xm = (px - X_C) * K; zm = H_BASE + (Y_JUN - py) * K
    return int(round((z1 - zm) / RES)), int(round((xm - x0) / RES))
# --- limpieza: brillo flotante bajo el bíceps (px x 244-268, y 439-456) ---
r0, c0 = px2idx(243, 439); r1, c1 = px2idx(269, 457)
win = mask[r0:r1, c0:c1]
opened = morphology.binary_opening(win, morphology.disk(14))
mask[r0:r1, c0:c1] = opened | (win & ndi.binary_dilation(opened, iterations=2) & False)
lab, n = ndi.label(mask); sizes = ndi.sum(mask, lab, range(1, n + 1))
mask = lab == (np.argmax(sizes) + 1)
# --- cerrar microhuecos (< 0.1 mm2) ---
holes = ndi.binary_fill_holes(mask) & ~mask
hl, hn = ndi.label(holes); hs = ndi.sum(holes, hl, range(1, hn + 1))
for i, a in enumerate(hs, 1):
    if a * RES**2 < 0.1: mask[hl == i] = True
print(f"limpieza ok ({time.time()-t0:.1f}s), huecos restantes:", int((hs * RES**2 >= 0.1).sum()))
np.savez_compressed(f"{work}/figmask_clean.npz", mask=mask, x0=x0, z1=z1, res=RES, K=K)

# ------------------------------ SDF 2D (mm, + fuera) ------------------------------
din = ndi.distance_transform_edt(mask, sampling=RES)
dout = ndi.distance_transform_edt(~mask, sampling=RES)
sdf = np.where(mask, -(din - RES / 2), dout - RES / 2).astype(np.float32)
f = int(round(VOX / RES))
nz4, nx4 = nz // f, nx // f
sdf = sdf[:nz4 * f, :nx4 * f].reshape(nz4, f, nx4, f).mean((1, 3))
zc = z1 - (np.arange(nz4) + 0.5) * VOX         # centros de celda
xc = x0 + (np.arange(nx4) + 0.5) * VOX
# recorte a la caja útil
rows = np.where((sdf < R_FIG + 0.3).any(1))[0]; cols = np.where((sdf < R_FIG + 0.3).any(0))[0]
ra, rb = max(rows[0] - 4, 0), min(rows[-1] + 5, nz4); ca, cb = max(cols[0] - 4, 0), min(cols[-1] + 5, nx4)
sdf, zc, xc = sdf[ra:rb, ca:cb], zc[ra:rb], xc[ca:cb]
print("SDF 2D", sdf.shape, f"x {xc[0]:.2f}..{xc[-1]:.2f}  z {zc[-1]:.2f}..{zc[0]:.2f}")

# ------------------------------ SDF 3D: extrusión redondeada ------------------------------
ny = int(np.ceil((T_FIG + 0.6) / VOX)) | 1
yc = (np.arange(ny) - ny // 2) * VOX
vol = np.empty((sdf.shape[0], sdf.shape[1], ny), np.float32)
wx = sdf + R_FIG
for k, y in enumerate(yc):
    wy = abs(y) - T_FIG / 2 + R_FIG
    vol[:, :, k] = np.minimum(np.maximum(wx, wy), 0) + np.hypot(np.maximum(wx, 0), max(wy, 0)) - R_FIG
vol = np.pad(vol, 1, constant_values=1.0)
print(f"volumen {vol.shape} = {vol.size/1e6:.0f}M voxels ({time.time()-t0:.1f}s)")
verts, faces, _, _ = measure.marching_cubes(vol, 0.0, spacing=(VOX, VOX, VOX), allow_degenerate=False)
del vol
# índice -> mundo   (fila: z hacia abajo; col: x; k: y)
V = np.empty_like(verts)
V[:, 0] = xc[0] + verts[:, 1] - VOX
V[:, 1] = yc[0] + verts[:, 2] - VOX
V[:, 2] = zc[0] - (verts[:, 0] - VOX)
print(f"MC: {len(faces)/1e6:.2f}M tri ({time.time()-t0:.1f}s)")
Vd, Fd = fs.simplify(V.astype(np.float32), faces.astype(np.int32), target_count=420_000, agg=7)
print(f"decimada: {len(Fd)} tri ({time.time()-t0:.1f}s)")

def to_manifold(Vx, Fx):
    m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(Vx, np.float32), tri_verts=np.ascontiguousarray(Fx, np.uint32)))
    if m.status() != mf.Error.NoError: raise RuntimeError(m.status())
    if m.volume() < 0:
        m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(Vx, np.float32), tri_verts=np.ascontiguousarray(Fx[:, ::-1], np.uint32)))
    return m
fig = to_manifold(Vd, Fd)
print("figura: vol %.1f mm3, genus %d" % (fig.volume(), fig.genus()))

# ------------------------------ base paramétrica ------------------------------
mf.set_circular_segments(72) if hasattr(mf, "set_circular_segments") else None
def Wz(z): return W_BOT - TAPER * z
def Dz(z): return D_BOT - TAPER * z
def rrect(w, dd, r, z, h=0.001):
    cs = mf.CrossSection.square((w - 2 * r, dd - 2 * r), center=True).offset(r, mf.JoinType.Round, circular_segments=72)
    return mf.Manifold.extrude(cs, h).translate((0, 0, z))
zt = H_BASE - R_BASE
parts = [rrect(Wz(0) - 2 * CHAMF, Dz(0) - 2 * CHAMF, R_BASE - CHAMF * 0.6, 0.0),
         rrect(Wz(CHAMF), Dz(CHAMF), R_BASE, CHAMF)]
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(mf.Manifold.sphere(R_BASE, 72).translate((sx * (Wz(zt) / 2 - R_BASE), sy * (Dz(zt) / 2 - R_BASE), zt)))
base = mf.Manifold.batch_hull(parts)
print("base: vol %.1f mm3, bbox" % base.volume(), base.bounding_box())

whole = base + fig
bb = whole.bounding_box()
print("TROFEO bbox:", [round(v, 3) for v in bb], "status", whole.status(), "genus", whole.genus(), "tri", whole.num_tri())

# ------------------------------ kit de 2 piezas (FDM sin soportes) ------------------------------
XL, XR = (68.8 - X_C) * K, (370.2 - X_C) * K
TEN_D, TEN_T, MARG, CLR = 3.0, 3.0, 1.2, 0.15
fig_part = fig.trim_by_plane((0, 0, 1), H_BASE)          # se queda con z >= H_BASE
$python_fix
fig_part = fig_part + tenon
slot = mf.Manifold.cube((XR - XL - 2 * MARG + 2 * CLR, TEN_T + 2 * CLR, TEN_D + 0.25 + 0.01)).translate((XL + MARG - CLR, -T_FIG / 2 - CLR, H_BASE - TEN_D - 0.25))
base_part = base - slot
# figura acostada (cara trasera y=-T/2 sobre la cama)
fig_flat = fig_part.rotate((90, 0, 0)).translate((0, 0, 0))
b = fig_flat.bounding_box(); fig_flat = fig_flat.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
print("kit figura acostada bbox", [round(v, 2) for v in fig_flat.bounding_box()], "| base kit vol %.1f" % base_part.volume())

def save(m, name):
    import trimesh
    for it in range(6):   # estabilizar en float32 (precisión del STL): sin vértices pellizcados
        m = m.simplify(1e-3); me = m.to_mesh()
        v32, f32 = me.vert_properties[:, :3].astype(np.float32), me.tri_verts.astype(np.int64)
        t = trimesh.Trimesh(v32.astype(np.float64), f32, process=True)
        if t.is_watertight and t.is_winding_consistent: break
        m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(v32), tri_verts=np.ascontiguousarray(f32, np.uint32)))
    print(f"  {name}: estanco_f32={t.is_watertight} tras {it+1} pasada(s), tri={len(f32)}")
    np.savez(f"{work}/{name}.npz", v=v32, f=f32)
for m, nme in [(whole, "trofeo"), (fig_flat, "kit_figura"), (base_part, "kit_base"), (fig, "figura_sola")]:
    save(m, nme)
json.dump(dict(bbox=list(bb), XL=XL, XR=XR, K=K), open(f"{work}/build_meta.json", "w"))
print(f"listo ({time.time()-t0:.1f}s)")
