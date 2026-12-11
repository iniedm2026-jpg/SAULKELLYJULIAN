"""Exporta el trofeo 05 Ping Pong con la estructura de la serie (D:/modelar stl/STL/0x_*/...)."""
import numpy as np, sys, os, io, zipfile, trimesh

work, root = sys.argv[1], sys.argv[2]
SLUG = "05_ping_pong"
COL = {"azul": "#122961FF", "blanco": "#EBEBE6FF", "rojo": "#CC1F1AFF"}


def load(mode, key):
    d = np.load(f"{work}/pp_{mode}_{key}.npz")
    return d["v"].astype(np.float32), d["f"].astype(np.int64)


def write_stl(V, F, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    trimesh.Trimesh(V.astype(np.float64), F, process=False).export(path)
    c = trimesh.load(path)
    e = c.extents
    print(f"  {os.path.relpath(path, root):60s} tri={len(c.faces):7,d} estanco={c.is_watertight} "
          f"vol={c.volume/1000:7.2f} cm3  {e[0]:.1f}x{e[1]:.1f}x{e[2]:.2f} mm")


def write_3mf(parts, path, title):
    mats = list(COL)
    b = io.StringIO()
    b.write('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="es-ES" '
            'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
            f' <metadata name="Title">{title}</metadata>\n <resources>\n  <basematerials id="1">\n')
    for m in mats: b.write(f'   <base name="{m.capitalize()}" displaycolor="{COL[m]}"/>\n')
    b.write('  </basematerials>\n')
    oid, ids = 2, []
    for name, color, (V, F) in parts:
        b.write(f'  <object id="{oid}" type="model" name="{name}" pid="1" pindex="{mats.index(color)}">\n   <mesh>\n    <vertices>\n')
        b.write("".join(f'     <vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in V))
        b.write('    </vertices>\n    <triangles>\n')
        b.write("".join(f'     <triangle v1="{p}" v2="{q}" v3="{r}"/>\n' for p, q, r in F))
        b.write('    </triangles>\n   </mesh>\n  </object>\n')
        ids.append(oid); oid += 1
    b.write(f'  <object id="{oid}" type="model" name="{title}">\n   <components>\n')
    b.write("".join(f'    <component objectid="{i}"/>\n' for i in ids))
    b.write(f'   </components>\n  </object>\n </resources>\n <build>\n  <item objectid="{oid}"/>\n </build>\n</model>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n</Types>\n')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", b.getvalue())
    sc = trimesh.load(path)
    ok = all(g.is_watertight for g in sc.geometry.values())
    print(f"  {os.path.relpath(path, root):60s} piezas={len(sc.geometry)} todas_estancas={ok} alto={sc.bounds[1][2]-sc.bounds[0][2]:.2f} mm")


for mode, folder, suf in (("serie", f"{SLUG}_escala_serie", ""), ("55", f"{SLUG}_55mm", "_55mm")):
    base = os.path.join(root, folder)
    print(f"== {folder}")
    write_stl(*load(mode, "completo"), os.path.join(base, f"{SLUG}{suf}_completo.stl"))
    for k in ("cuerpo_azul", "cuerpo_blanco", "cuerpo_rojo", "placa_blanco", "placa_texto_azul", "placa_texto_rojo"):
        write_stl(*load(mode, k), os.path.join(base, "multicolor", f"{SLUG}{suf}_{k}.stl"))
    parts = [("Cuerpo azul (base + goma trasera)", "azul", load(mode, "cuerpo_azul")),
             ("Raqueta: mango + nucleo + bola (blanco)", "blanco", load(mode, "cuerpo_blanco")),
             ("Goma frontal (rojo)", "rojo", load(mode, "cuerpo_rojo")),
             ("Placa (blanco)", "blanco", load(mode, "insitu_placa")),
             ("Texto y logo (azul)", "azul", load(mode, "insitu_texto_azul")),
             ("PING PONG y logo (rojo)", "rojo", load(mode, "insitu_texto_rojo"))]
    write_3mf(parts, os.path.join(base, f"{SLUG}{suf}_multicolor_montado.3mf"), f"Trofeo 05 Ping Pong{' 55 mm' if suf else ''}")
