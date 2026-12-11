"""Trofeo 05 PING PONG - v3: todas las piezas por CSG exacto (sin voxeles), cada pieza un solido de un color.
Uso: p07_solidos.py <serie|55> <work> <carpeta_salida>
Salida: piezas_stl/*.stl + proyecto Bambu Studio (.3mf) con cada pieza como parte con su filamento asignado.
"""
import numpy as np, sys, os, io, json, math, time, uuid, zipfile
import manifold3d as mf
import trimesh
from scipy.spatial import ConvexHull
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path

MODE, WORK, OUTDIR = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = time.time()
NAT_H = 72.0 + 36.0 + 71.5
if MODE == "serie":
    S, SUF = 1.0, ""
    TEXT_RELIEF, PLQ_T, BOLD, SEG = 0.8, 2.0, 0.0, 128
else:
    S, SUF = 55.0 / NAT_H, "_55mm"
    TEXT_RELIEF, PLQ_T, BOLD, SEG = 0.4, 1.0, 0.06, 96
print(f"modo={MODE} S={S:.5f} alto={NAT_H*S:.3f}")

# ---------------- base (cotas de trofeos.py) ----------------
PLATE = (56.0 * S, 36.0 * S, 8.0 * S)
PED_Z0, PED_Z1 = 7.6 * S, 72.0 * S
PED_BOT, PED_TOP = (52.0 * S, 32.0 * S), (44.0 * S, 25.0 * S)
Z0 = PED_Z1
_dy, _dz = PED_BOT[1] - PED_TOP[1], PED_Z1 - 8.0 * S
FACE_L = math.hypot(_dy, _dz)
FU = np.array([1.0, 0, 0]); FV = np.array([0, _dy / FACE_L, _dz / FACE_L]); FN = np.array([0, -_dz / FACE_L, _dy / FACE_L])
O_FACE = np.array([0, -PED_BOT[1], 8.0 * S]) + FV * 5.0 * S
M_FACE = np.column_stack([FU, FV, FN, O_FACE])
PLAQUE_CORNERS = [(-43.0 * S, 3.0 * S), (43.0 * S, 3.0 * S), (36.3 * S, 51.0 * S), (-36.3 * S, 51.0 * S)]
PLAQUE_R = 3.0 * S
def plaque_hw(y): return 46.4 * S - 6.7 * y / 54.0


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
    return plate + mf.Manifold.batch_hull([rrect(bx, by, rb, PED_Z0)] + tops)


def plaque_outline(r, z0, z1):
    return mf.Manifold.batch_hull([mf.Manifold.cylinder(z1 - z0, r, r, SEG).translate((x, y, z0)) for x, y in PLAQUE_CORNERS])


def to_face(m): return m.transform(M_FACE)


# ---------------- texto y logo (identico a la serie) ----------------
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
            for t in np.linspace(0, 1, n + 1)[1:]: cur.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2)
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
    fp = _fp.setdefault(fname, FontProperties(fname="C:/Windows/Fonts/" + fname))
    e = TextPath((0, 0), "H", size=1000, prop=fp).get_extents()
    ratio, base_off = (e.y1 - e.y0) / 1000, e.y0 / 1000
    polys = flatten(TextPath((0, 0), s, size=1000.0, prop=fp))
    allp = np.concatenate(polys); xmin, xmax = allp[:, 0].min(), allp[:, 0].max()
    k = cap / ratio / 1000.0
    sc = min(1.0, maxw / ((xmax - xmin) * k)) if maxw else 1.0
    out = [np.column_stack([(p[:, 0] - (xmin + xmax) / 2) * k * sc, (p[:, 1] - base_off * 1000) * k * sc + baseline]) for p in polys]
    return mf.CrossSection([o.tolist() for o in out], mf.FillRule.NonZero)


def plaque_content(category):
    lines = [("CANAL DE PANAMÁ", "arialbd.ttf", 3.4, 38.5, "azul"), ("PRIMER LUGAR", "ariblk.ttf", 6.0, 28.5, "azul"),
             (category, "ariblk.ttf", 5.4, 19.5, "rojo"), ("DÍA DEL PERSONAL DE CAMPO", "arialbd.ttf", 3.2, 11.5, "azul"),
             ("INI 2026", "ariblk.ttf", 4.0, 4.0, "azul")]
    out = {"azul": [], "rojo": []}
    for s, f, cap, base, col in lines:
        out[col].append(text_cs(s, f, cap * S, base * S, 2 * plaque_hw(base * S + cap * S / 2) - 10 * S))
    logo = json.load(open("D:/modelar stl/fuente/logo_estrella.json", encoding="utf-8"))
    for col in ("azul", "rojo"):
        out[col].append(mf.CrossSection([[(x * S, y * S + 48.0 * S) for x, y in lp] for lp in logo[col]], mf.FillRule.NonZero))
    res = {}
    for col, lst in out.items():
        cs = mf.CrossSection.batch_boolean(lst, mf.OpType.Add)
        if BOLD > 0: cs = cs.offset(BOLD, mf.JoinType.Round, circular_segments=16)
        res[col] = cs.simplify(0.002 * max(S, 0.3))
    return res


TXT = plaque_content("PING PONG")

# ---------------- raqueta + bola (CSG exacto) ----------------
HEAD_W, HEAD_H, HEAD_N, HEAD_EGG = 68.0 * S, 71.5 * S, 2.2, 0.03
HANDLE_VIS = 36.0 * S
NECK_W, THROAT_R = 12.6 * S, 11.0 * S
H_W, H_T, H_CH = 15.5 * S, 14.8 * S, 1.8 * S
Z_HEAD_BOT = Z0 + HANDLE_VIS
Z_TAPER = Z_HEAD_BOT + 4.8 * S            # el mango se afina hasta el grosor del nucleo
Z_RUBBER = Z_HEAD_BOT + 5.9 * S
CORE_T, RUB_T, RUB_R = 5.2 * S, 3.0 * S, 1.3 * S
BALL_R = 10.0 * S
BALL_C = (H_W / 2 + BALL_R - 0.55 * S, 0.0, Z0 + BALL_R - 0.9 * S)
EMBED = 2.0 * S
# plano de la raqueta: local (u=x, v=z, w) -> mundo (x, -w, z); w>0 = frente (-Y)
M_RQ = np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0]])

zc = Z_HEAD_BOT + HEAD_H / 2; a, b = HEAD_W / 2, HEAD_H / 2
th = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
hx = a * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / HEAD_N)
hz = b * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / HEAD_N)
hx *= 1 + HEAD_EGG * hz / b
pts = np.stack([hx, hz + zc], 1)
hull = ConvexHull(pts)
head_cs = mf.CrossSection([pts[hull.vertices].tolist()])         # contorno convexo de la pala
neck_cs = mf.CrossSection.square((NECK_W, zc - (Z0 - EMBED)), center=False).translate((-NECK_W / 2, Z0 - EMBED))
core_cs = (head_cs + neck_cs).offset(THROAT_R, mf.JoinType.Round, circular_segments=SEG).offset(-THROAT_R, mf.JoinType.Round, circular_segments=SEG)
core_cs = core_cs ^ mf.CrossSection.square((4 * HEAD_W, 4 * HEAD_H), center=True).translate((0, Z0 - EMBED + 2 * HEAD_H))
core = mf.Manifold.extrude(core_cs, CORE_T).translate((0, 0, -CORE_T / 2)).transform(M_RQ)

rub_cs = head_cs ^ mf.CrossSection.square((4 * HEAD_W, 4 * HEAD_H), center=True).translate((0, Z_RUBBER + 2 * HEAD_H))


def rubber(sign):
    """goma: cara interior plana (pegada al nucleo) y canto exterior redondeado R=RUB_R (casco convexo exacto)."""
    w_in, w_out = CORE_T / 2, CORE_T / 2 + RUB_T
    layers = [(w_in, 0.0), (w_out - RUB_R, 0.0)]
    for t in np.linspace(0, np.pi / 2, 13)[1:]:
        layers.append((w_out - RUB_R + RUB_R * np.sin(t), RUB_R * (1 - np.cos(t))))
    P = []
    for w, ins in layers:
        poly = np.concatenate([np.asarray(p) for p in (rub_cs.offset(-ins, mf.JoinType.Round, circular_segments=SEG) if ins > 0 else rub_cs).to_polygons()])
        P.append(np.column_stack([poly, np.full(len(poly), sign * w)]))
    return mf.Manifold.hull_points(np.concatenate(P)).transform(M_RQ)


goma_roja, goma_azul = rubber(+1), rubber(-1)

oct_cs = mf.CrossSection([[(-H_W / 2 + H_CH, -H_T / 2), (H_W / 2 - H_CH, -H_T / 2), (H_W / 2, -H_T / 2 + H_CH), (H_W / 2, H_T / 2 - H_CH),
                           (H_W / 2 - H_CH, H_T / 2), (-H_W / 2 + H_CH, H_T / 2), (-H_W / 2, H_T / 2 - H_CH), (-H_W / 2, -H_T / 2 + H_CH)]])
shaft = mf.Manifold.extrude(oct_cs, Z_HEAD_BOT - (Z0 - EMBED)).translate((0, 0, Z0 - EMBED))
top_cs = mf.CrossSection.square((NECK_W - CORE_T, 1e-3), center=True).offset(CORE_T / 2, mf.JoinType.Round, circular_segments=SEG)
o_pts = np.concatenate([np.asarray(p) for p in oct_cs.to_polygons()])
t_pts = np.concatenate([np.asarray(p) for p in top_cs.to_polygons()])
taper = mf.Manifold.hull_points(np.concatenate([np.column_stack([o_pts, np.full(len(o_pts), Z_HEAD_BOT)]),
                                                np.column_stack([t_pts, np.full(len(t_pts), Z_TAPER)])]))
base_solid = build_base()
madera = (core + shaft + taper) - base_solid
bola = mf.Manifold.sphere(BALL_R, SEG * 2).translate(BALL_C) - base_solid - madera

# ---------------- placa y texto en su sitio ----------------
placa = to_face(plaque_outline(PLAQUE_R, -PLQ_T, 0.0))
texto_azul = to_face(mf.Manifold.extrude(TXT["azul"], TEXT_RELIEF))
texto_rojo = to_face(mf.Manifold.extrude(TXT["rojo"], TEXT_RELIEF))
base = base_solid - to_face(plaque_outline(PLAQUE_R, -PLQ_T, 1.0))   # el cajeado atraviesa la cara: sin laminas residuales

# (clave, nombre visible, color/filamento)
PARTS = [("base", "Base", "azul"), ("placa", "Placa", "blanco"), ("texto_azul", "Texto azul", "azul"),
         ("texto_rojo", "Texto rojo PING PONG", "rojo"), ("raqueta_madera", "Raqueta mango y madera", "blanco"),
         ("goma_roja", "Goma roja frontal", "rojo"), ("goma_azul", "Goma azul trasera", "azul"), ("bola", "Bola", "blanco")]
SOL = dict(base=base, placa=placa, texto_azul=texto_azul, texto_rojo=texto_rojo, raqueta_madera=madera,
           goma_roja=goma_roja, goma_azul=goma_azul, bola=bola)
for k, m in SOL.items():
    bb = m.bounding_box()
    print(f"{k:15s} {m.status().name} vol={m.volume():10.2f} tri={m.num_tri():7d} genus={m.genus():3d} "
          f"X[{bb[0]:.2f},{bb[3]:.2f}] Y[{bb[1]:.2f},{bb[4]:.2f}] Z[{bb[2]:.3f},{bb[5]:.3f}]")
ks = list(SOL)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        iv = (SOL[ks[i]] ^ SOL[ks[j]]).volume()
        if iv > 1e-4: print(f"  ! solape {ks[i]} / {ks[j]} = {iv:.5f} mm3")
total = mf.Manifold.batch_boolean(list(SOL.values()), mf.OpType.Add)
print(f"conjunto: alto {total.bounding_box()[5]:.3f} mm, piezas fusionadas genus {total.genus()}  ({time.time()-t0:.1f}s)")


# ---------------- exportacion ----------------
def stable(m, name):
    for it in range(8):
        m = m.simplify(1e-4 * max(S, 0.5)); me = m.to_mesh()
        v32, f = me.vert_properties[:, :3].astype(np.float32), me.tri_verts.astype(np.int64)
        t = trimesh.Trimesh(v32.astype(np.float64), f, process=True)
        if t.is_watertight and t.is_winding_consistent and t.volume > 0: break
        m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(v32), tri_verts=np.ascontiguousarray(f, np.uint32)))
    assert t.is_watertight and t.is_winding_consistent, name
    np.savez(f"{WORK}/pp_{MODE}v3_{name}.npz", v=v32, f=f)
    return v32, f


MESH = {k: stable(SOL[k], k) for k in SOL}
SLUG = f"05_ping_pong{SUF}"
os.makedirs(f"{OUTDIR}/piezas_stl", exist_ok=True)
for i, (k, nm, col) in enumerate(PARTS, 1):
    p = f"{OUTDIR}/piezas_stl/{SLUG}_{i}_{k}_{col}.stl"
    trimesh.Trimesh(MESH[k][0].astype(np.float64), MESH[k][1], process=False).export(p)
    c = trimesh.load(p)
    print(f"  {os.path.basename(p):50s} tri={len(c.faces):7,d} estanco={c.is_watertight} normales={c.is_winding_consistent} vol={c.volume:9.2f} mm3")

# ---- proyecto Bambu Studio: 1 objeto, 8 partes, cada parte con su filamento ----
FIL = {"azul": (1, "#122961FF"), "blanco": (2, "#EBEBE6FF"), "rojo": (3, "#CC1F1AFF")}
SRC_SLOTS = [0, 1, 5]   # en el proyecto de la serie: 1 azul, 2 blanco, 6 rojo (PLA Basic H2S)
ref = zipfile.ZipFile("D:/modelar stl/Trofeos_Corregido_Final_v2.3mf")
ps = json.loads(ref.read("Metadata/project_settings.config"))
NF = len(ps["filament_colour"])
for key, v in list(ps.items()):
    if not isinstance(v, list) or not v: continue
    if key == "flush_volumes_matrix" and len(v) == NF * NF:
        ps[key] = [v[r * NF + c] for r in SRC_SLOTS for c in SRC_SLOTS]
    elif len(v) % NF == 0 and len(v) // NF in (1, 2, 3, 4):      # listas por filamento (x1..x4 variantes)
        k = len(v) // NF
        ps[key] = [x for s in SRC_SLOTS for x in v[s * k:(s + 1) * k]]
ps["filament_colour"] = [FIL[c][1] for c in ("azul", "blanco", "rojo")]
if "filament_self_index" in ps:
    k = len(ps["filament_self_index"]) // 3
    ps["filament_self_index"] = [str(i + 1) for i in range(3) for _ in range(k)]
if "filament_map" in ps: ps["filament_map"] = ["1"] * 3
print("  filamentos:", ps["filament_colour"], ps["filament_settings_id"], "flush", ps["flush_volumes_matrix"])
area = np.array([[float(c) for c in p.split("x")] for p in ps["printable_area"]])
cx, cy = (area.min(0) + area.max(0)) / 2

allv = np.concatenate([MESH[k][0] for k in SOL]).astype(np.float64)
ctr = np.zeros(3)   # sin recentrar: coordenadas float32 identicas a los STL (estanqueidad exacta)
U = lambda: str(uuid.uuid4())
obj = io.StringIO()
obj.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
          'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
          ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n')
for i, (k, nm, col) in enumerate(PARTS, 1):
    V, F = MESH[k]
    Vc = (V.astype(np.float64) - ctr).astype(np.float32)
    obj.write(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
    obj.write("".join(f'     <vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in Vc))
    obj.write('    </vertices>\n    <triangles>\n')
    obj.write("".join(f'     <triangle v1="{p}" v2="{q}" v3="{r}"/>\n' for p, q, r in F))
    obj.write('    </triangles>\n   </mesh>\n  </object>\n')
obj.write(' </resources>\n <build/>\n</model>\n')
OID = len(PARTS) + 1
title = f"Trofeo 05 Ping Pong{' 55 mm' if SUF else ''}"
main = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
        ' <metadata name="Application">BambuStudio-02.08.04.57</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{title}</metadata>\n <resources>\n  <object id="{OID}" p:UUID="{U()}" type="model">\n   <components>\n'
        + "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i in range(1, len(PARTS) + 1))
        + f'   </components>\n  </object>\n </resources>\n <build p:UUID="{U()}">\n'
        f'  <item objectid="{OID}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {cx:.6f} {cy:.6f} {ctr[2]:.6f}" printable="1"/>\n </build>\n</model>\n')
cfg = io.StringIO()
cfg.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <object id="{OID}">\n    <metadata key="name" value="{title}"/>\n'
          '    <metadata key="extruder" value="1"/>\n')
for i, (k, nm, col) in enumerate(PARTS, 1):
    cfg.write(f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n'
              '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
              f'      <metadata key="extruder" value="{FIL[col][0]}"/>\n'
              f'      <mesh_stat face_count="{len(MESH[k][1])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
cfg.write('  </object>\n  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
          f'    <model_instance>\n      <metadata key="object_id" value="{OID}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="101"/>\n    </model_instance>\n  </plate>\n'
          f'  <assemble>\n   <assemble_item object_id="{OID}" instance_id="0" transform="1 0 0 0 1 0 0 0 1 {cx:.6f} {cy:.6f} {ctr[2]:.6f}" offset="0 0 0" />\n  </assemble>\n</config>\n')
CT = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
      ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
      ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
      ' <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
MRELS = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
         ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
f3 = f"{OUTDIR}/{SLUG}_BambuStudio.3mf"
with zipfile.ZipFile(f3, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", CT); z.writestr("_rels/.rels", RELS)
    z.writestr("3D/3dmodel.model", main); z.writestr("3D/_rels/3dmodel.model.rels", MRELS)
    z.writestr("3D/Objects/object_1.model", obj.getvalue())
    z.writestr("Metadata/model_settings.config", cfg.getvalue())
    z.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))
    z.writestr("Metadata/slice_info.config", ref.read("Metadata/slice_info.config"))
# verificacion de lectura
sc = trimesh.load(f3)
g = sc.geometry if hasattr(sc, "geometry") else {"m": sc}
print(f"  {os.path.basename(f3)}: partes={len(g)} estancas={all(x.is_watertight for x in g.values())} "
      f"alto={sc.bounds[1][2]-sc.bounds[0][2]:.3f} mm  {os.path.getsize(f3)/1e6:.1f} MB  ({time.time()-t0:.1f}s)")
json.dump(dict(S=S, alto=float(allv[:, 2].max() - allv[:, 2].min()), ancho=float(np.ptp(allv[:, 0])), fondo=float(np.ptp(allv[:, 1])),
               pala=(HEAD_W, HEAD_H), mango=HANDLE_VIS, bola=2 * BALL_R, relieve=TEXT_RELIEF, placa=PLQ_T,
               filamentos=ps["filament_colour"]), open(f"{WORK}/pp_{MODE}v3_meta.json", "w"), indent=1)
