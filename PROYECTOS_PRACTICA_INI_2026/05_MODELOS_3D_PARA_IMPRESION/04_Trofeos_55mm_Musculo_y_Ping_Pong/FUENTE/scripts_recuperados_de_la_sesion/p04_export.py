"""Exporta el trofeo de ping pong: 3MF multicolor (1 objeto, piezas con nombre y color), STL pieza unica y STL por pieza."""
import numpy as np, sys, os, zipfile, io, trimesh

work, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
PARTS = [  # (npz, nombre de pieza, material)
    ("base_azul", "Base (azul)", 0),
    ("placa_blanca", "Placa (blanco)", 1),
    ("raqueta_blanco", "Mango + nucleo + bola (blanco)", 1),
    ("goma_roja", "Goma frontal (rojo)", 2),
    ("goma_azul", "Goma trasera (azul)", 0),
]
MATS = [("Azul", "#1E3A66FF"), ("Blanco", "#F4F4F2FF"), ("Rojo", "#B8281DFF")]
PREFIX = "PingPong_55mm"

meshes = {}
for key, _, _ in PARTS + [("pieza_unica", "", 0)]:
    d = np.load(f"{work}/pp_{key}.npz")
    meshes[key] = (d["v"].astype(np.float32), d["f"].astype(np.int64))

# ---------- STL ----------
def write_stl(key, fname):
    V, F = meshes[key]
    m = trimesh.Trimesh(V.astype(np.float64), F, process=False)
    m.export(f"{out}/{fname}")
    chk = trimesh.load(f"{out}/{fname}")
    e = chk.extents
    print(f"{fname:42s} tri={len(chk.faces):7,d} estanco={chk.is_watertight} normales_ok={chk.is_winding_consistent} "
          f"vol={chk.volume:8.1f} mm3  X*Y*Z={e[0]:.2f}*{e[1]:.2f}*{e[2]:.3f}  zmin={chk.bounds[0][2]:.3f}")

write_stl("pieza_unica", f"{PREFIX}_pieza_unica.stl")
for key, _, _ in PARTS:
    write_stl(key, f"{PREFIX}_parte_{key}.stl")

# ---------- 3MF multicolor (componentes = piezas de un mismo objeto) ----------
buf = io.StringIO()
buf.write('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<model unit="millimeter" xml:lang="es-ES" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
          ' <metadata name="Title">Trofeo Ping Pong - 1 raqueta vertical - 55 mm</metadata>\n'
          ' <metadata name="Designer">Modelado 3D</metadata>\n <resources>\n  <basematerials id="1">\n')
for n, c in MATS:
    buf.write(f'   <base name="{n}" displaycolor="{c}"/>\n')
buf.write('  </basematerials>\n')
oid = 2; comp_ids = []
for key, name, mat in PARTS:
    V, F = meshes[key]
    buf.write(f'  <object id="{oid}" type="model" name="{name}" pid="1" pindex="{mat}">\n   <mesh>\n    <vertices>\n')
    buf.write("".join(f'     <vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in V))
    buf.write('    </vertices>\n    <triangles>\n')
    buf.write("".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in F))
    buf.write('    </triangles>\n   </mesh>\n  </object>\n')
    comp_ids.append(oid); oid += 1
buf.write(f'  <object id="{oid}" type="model" name="Trofeo Ping Pong 55 mm">\n   <components>\n')
buf.write("".join(f'    <component objectid="{i}"/>\n' for i in comp_ids))
buf.write(f'   </components>\n  </object>\n </resources>\n <build>\n  <item objectid="{oid}"/>\n </build>\n</model>\n')
CT = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
      ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
      ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n</Types>\n')
RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
f3 = f"{out}/{PREFIX}_multicolor.3mf"
with zipfile.ZipFile(f3, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", CT); z.writestr("_rels/.rels", RELS); z.writestr("3D/3dmodel.model", buf.getvalue())
sc = trimesh.load(f3)
geoms = sc.geometry if hasattr(sc, "geometry") else {"m": sc}
print(f"{os.path.basename(f3)}: piezas={len(geoms)}  bounds={np.round(sc.bounds, 3).tolist()}  "
      f"todas estancas={all(g.is_watertight for g in geoms.values())}  {os.path.getsize(f3)/1e6:.1f} MB")
