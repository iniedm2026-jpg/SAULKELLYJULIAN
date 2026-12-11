"""Construye el 3MF de salida (formato Bambu Studio) a partir del original + partes separadas por color."""
import sys, os, re, json, pickle, uuid, zipfile, shutil
import numpy as np
from lxml import etree

SRC = sys.argv[1]          # carpeta con el 3MF original descomprimido
WORK = sys.argv[2]         # carpeta con los pickles de partes
OUT = sys.argv[3]          # ruta del .3mf de salida
STAGE = OUT + ".stage"

FIL = {"azul": 1, "blanco": 2, "rojo": 3, "naranja": 4}

if os.path.exists(STAGE):
    shutil.rmtree(STAGE)
shutil.copytree(SRC, STAGE)


def read(p):
    with open(os.path.join(STAGE, p), "r", encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(os.path.join(STAGE, p), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def obj_block(text, oid):
    m = re.search(r'(  <object id="%s" .*?</object>\n)' % oid, text, re.S)
    assert m, oid
    return m.group(1)


def mesh_xml(oid, uid, v, t, typ="model"):
    out = [f'  <object id="{oid}" p:UUID="{uid}" type="{typ}">\n   <mesh>\n    <vertices>\n']
    out += [f'     <vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in v]
    out.append('    </vertices>\n    <triangles>\n')
    out += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t]
    out.append('    </triangles>\n   </mesh>\n  </object>\n')
    return "".join(out)


def strip_paint(block):
    return re.sub(r' paint_color="[^"]*"', "", block)


def rewrite_model_file(fname, blocks):
    text = read(fname)
    head = text[: text.index(" <resources>\n") + len(" <resources>\n")]
    tail = text[text.index(" </resources>"):]
    write(fname, head + "".join(blocks) + tail)


def compact(v, t):
    u, inv = np.unique(t, return_inverse=True)
    return v[u], inv.reshape(-1, 3)


parts = {
    "hoop": pickle.load(open(os.path.join(WORK, "hoop_split.pkl"), "rb")),
    "head": pickle.load(open(os.path.join(WORK, "head_split.pkl"), "rb")),
    "col": pickle.load(open(os.path.join(WORK, "column_final.pkl"), "rb")),
}
for k in parts:
    for c in parts[k]:
        parts[k][c] = compact(*parts[k][c])

face_counts = {}

# ---------- 3D/Objects/*.model
# Aro + red (obj 26): id 19 = blanco, id 29 = naranja (nuevo), 20-25 conectores negativos sin cambios
t18 = read("3D/Objects/object_18.model")
uid19 = re.search(r'<object id="19" p:UUID="([^"]+)"', t18).group(1)
blocks = [mesh_xml(19, uid19, *parts["hoop"]["white"]), mesh_xml(29, "00120007-81cb-4c03-9d28-80fed5dfa1dc", *parts["hoop"]["orange"])]
blocks += [obj_block(t18, i) for i in range(20, 26)]
rewrite_model_file("3D/Objects/object_18.model", blocks)
face_counts.update({"19": len(parts["hoop"]["white"][1]), "29": len(parts["hoop"]["orange"][1])})

# Cabezal (obj 8): id 3 = azul, id 30 = soporte blanco (nuevo), 4-7 conectores sin cambios
t20 = read("3D/Objects/object_20.model")
uid3 = re.search(r'<object id="3" p:UUID="([^"]+)"', t20).group(1)
blocks = [mesh_xml(3, uid3, *parts["head"]["blue"]), mesh_xml(30, "00140005-81cb-4c03-9d28-80fed5dfa1dc", *parts["head"]["white"])]
blocks += [obj_block(t20, i) for i in range(4, 8)]
rewrite_model_file("3D/Objects/object_20.model", blocks)
face_counts.update({"3": len(parts["head"]["blue"][1]), "30": len(parts["head"]["white"][1])})

# Columna (obj 18): id 15 = azul, id 31 = franja roja (nuevo), 16-17 conectores sin cambios
t21 = read("3D/Objects/object_21.model")
uid15 = re.search(r'<object id="15" p:UUID="([^"]+)"', t21).group(1)
blocks = [mesh_xml(15, uid15, *parts["col"]["blue"]), mesh_xml(31, "00150005-81cb-4c03-9d28-80fed5dfa1dc", *parts["col"]["red"])]
blocks += [obj_block(t21, i) for i in (16, 17)]
rewrite_model_file("3D/Objects/object_21.model", blocks)
face_counts.update({"15": len(parts["col"]["blue"][1]), "31": len(parts["col"]["red"][1])})

# Balón superior (obj 14): misma malla, sin pintura (todo naranja por filamento del objeto); conectores intactos
t19 = read("3D/Objects/object_19.model")
blocks = [strip_paint(obj_block(t19, 9))] + [obj_block(t19, i) for i in range(10, 14)]
rewrite_model_file("3D/Objects/object_19.model", blocks)

# Base (obj 28): misma malla, sin pintura (todo azul)
t11 = read("3D/Objects/object_11.model")
rewrite_model_file("3D/Objects/object_11.model", [strip_paint(obj_block(t11, 27))])

# ---------- 3D/3dmodel.model : componentes nuevos (justo después de la parte principal)
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02", "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}
P = "{%s}" % NS["p"]
mtext = read("3D/3dmodel.model")
root = etree.fromstring(mtext.encode("utf-8"))
res = root.find("m:resources", NS)
new_comp = {  # objeto -> (path, objectid nuevo, uuid componente)
    "26": ("/3D/Objects/object_18.model", "29", "00120007-b206-40ff-9872-83e8017abed1"),
    "8": ("/3D/Objects/object_20.model", "30", "00140005-b206-40ff-9872-83e8017abed1"),
    "18": ("/3D/Objects/object_21.model", "31", "00150005-b206-40ff-9872-83e8017abed1"),
}
main_tr = {}
for ob in res.iterfind("m:object", NS):
    oid = ob.get("id")
    if oid in new_comp:
        comps = ob.find("m:components", NS)
        first = comps[0]
        main_tr[oid] = first.get("transform")
        path, cid, cu = new_comp[oid]
        el = etree.Element("{%s}component" % NS["m"])
        el.set(P + "path", path)
        el.set("objectid", cid)
        el.set(P + "UUID", cu)
        el.set("transform", first.get("transform"))
        el.tail = first.tail
        comps.insert(1, el)

# mover la columna (obj 18) a la placa 3 (origen de placa 3 = (0, -384) con 3 placas en 2 columnas)
lay = pickle.load(open(os.path.join(WORK, "layout_pts.pkl"), "rb"))
pts = lay["18"]
cx, cy = (pts[:, 0].min() + pts[:, 0].max()) / 2, (pts[:, 1].min() + pts[:, 1].max()) / 2
PLATE3_ORIGIN = (0.0, -384.0)
target = (PLATE3_ORIGIN[0] + 170.0, PLATE3_ORIGIN[1] + 160.0)
dx, dy = target[0] - cx, target[1] - cy
build = root.find("m:build", NS)
for it in build:
    if it.get("objectid") == "18":
        a = it.get("transform").split()
        a[9] = repr(float(a[9]) + dx)
        a[10] = repr(float(a[10]) + dy)
        it.set("transform", " ".join(a))
        print("columna movida a placa 3: dx=%.3f dy=%.3f" % (dx, dy))
xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8").decode("utf-8")
write("3D/3dmodel.model", xml.replace("<?xml version='1.0' encoding='UTF-8'?>", '<?xml version="1.0" encoding="UTF-8"?>'))

# ---------- Metadata/model_settings.config
st = etree.fromstring(read("Metadata/model_settings.config").encode("utf-8"))


def meta(parent, key, value, index=None):
    e = etree.Element("metadata")
    e.set("key", key)
    e.set("value", value)
    if index is None:
        parent.append(e)
    else:
        parent.insert(index, e)
    return e


def set_meta(parent, key, value):
    e = parent.find(f"metadata[@key='{key}']")
    if e is None:
        meta(parent, key, value)
    else:
        e.set("value", value)


def del_meta(parent, key):
    e = parent.find(f"metadata[@key='{key}']")
    if e is not None:
        parent.remove(e)


def new_part(after, pid, name, matrix, extruder, faces):
    p = etree.Element("part")
    p.set("id", pid)
    p.set("subtype", "normal_part")
    p.set("uuid", str(uuid.uuid4()))
    meta(p, "name", name)
    meta(p, "matrix", matrix)
    meta(p, "extruder", str(extruder))
    ms = etree.SubElement(p, "mesh_stat")
    for k, val in [("face_count", str(faces)), ("edges_fixed", "0"), ("degenerate_facets", "0"), ("facets_removed", "0"), ("backwards_edges", "0")]:
        ms.set(k, val)
    after.addnext(p)
    return p


objs = {o.get("id"): o for o in st.iterfind("object")}

# Obj 26: aro/red blanco + balón inferior naranja
o = objs["26"]
del_meta(o, "wall_filament"); del_meta(o, "solid_infill_filament")
p19 = o.find("part[@id='19']")
set_meta(p19, "name", "Aro y red (blanco)")
meta(p19, "extruder", str(FIL["blanco"]), index=2)
p19.find("mesh_stat").set("face_count", str(face_counts["19"]))
new_part(p19, "29", "Balón - mitad inferior (naranja)", p19.find("metadata[@key='matrix']").get("value"), FIL["naranja"], face_counts["29"])

# Obj 8: cabezal azul + soporte blanco; clavijas conector-3/4 (sobre el soporte) en blanco
o = objs["8"]
p3 = o.find("part[@id='3']")
set_meta(p3, "name", "Cabezal (azul)")
meta(p3, "extruder", str(FIL["azul"]), index=2)
p3.find("mesh_stat").set("face_count", str(face_counts["3"]))
new_part(p3, "30", "Soporte del aro (blanco)", p3.find("metadata[@key='matrix']").get("value"), FIL["blanco"], face_counts["30"])
for cid in ("4", "5"):
    meta(o.find(f"part[@id='{cid}']"), "extruder", str(FIL["blanco"]), index=2)

# Obj 18: columna azul + franja roja
o = objs["18"]
p15 = o.find("part[@id='15']")
set_meta(p15, "name", "Columna (azul)")
meta(p15, "extruder", str(FIL["azul"]), index=2)
p15.find("mesh_stat").set("face_count", str(face_counts["15"]))
new_part(p15, "31", "Franja (rojo)", p15.find("metadata[@key='matrix']").get("value"), FIL["rojo"], face_counts["31"])

# Obj 14: balón superior naranja (filamento del objeto = 4)
o = objs["14"]
set_meta(o, "extruder", str(FIL["naranja"]))
set_meta(o.find("part[@id='9']"), "name", "Balón - mitad superior (naranja)")

# Obj 28: base azul
o = objs["28"]
set_meta(o, "extruder", str(FIL["azul"]))
set_meta(o.find("part[@id='27']"), "name", "Base (azul)")

# face_count de objetos
for oid, o in objs.items():
    tot = sum(int(p.find("mesh_stat").get("face_count")) for p in o.iterfind("part"))
    fc = o.find("metadata[@face_count]")
    if fc is not None:
        fc.set("face_count", str(tot))

# Placas: sacar obj 18 de la placa 1 y crear placa 3
plates = st.findall("plate")
pl1 = plates[0]
inst18 = None
for mi in pl1.findall("model_instance"):
    if mi.find("metadata[@key='object_id']").get("value") == "18":
        inst18 = mi
        pl1.remove(mi)
pl3 = etree.Element("plate")
for k, val in [("plater_id", "3"), ("plater_name", "columna"), ("locked", "false"), ("filament_map_mode", "Auto For Flush"), ("filament_maps", "1 1 1 1"), ("filament_volume_maps", "0 0 0 0")]:
    meta(pl3, k, val)
pl3.append(inst18)
plates[-1].addnext(pl3)

# Ensamblaje: desplazar índices de volumen e incluir las partes nuevas
asm = st.find("assemble")
for oid in ("26", "8", "18"):
    items = [a for a in asm.findall("assemble_item") if a.get("object_id") == oid and a.get("volume_id") is not None]
    main = None
    for a in items:
        vid = int(a.get("volume_id"))
        if vid == 0:
            main = a
        else:
            a.set("volume_id", str(vid + 1))
    n = etree.Element("assemble_item")
    n.set("object_id", oid)
    n.set("volume_id", "1")
    n.set("transform", main.get("transform"))
    main.addnext(n)

THUMBS = sys.argv[4] if len(sys.argv) > 4 else None
if THUMBS:
    for f in os.listdir(THUMBS):
        shutil.copyfile(os.path.join(THUMBS, f), os.path.join(STAGE, "Metadata", f))
    for k, val in [("thumbnail_file", "Metadata/plate_3.png"), ("thumbnail_no_light_file", "Metadata/plate_no_light_3.png"), ("top_file", "Metadata/top_3.png"), ("pick_file", "Metadata/pick_3.png")]:
        e = etree.Element("metadata"); e.set("key", k); e.set("value", val)
        pl3.insert(len(pl3.findall("metadata")), e)
    fs = json.loads(read("Metadata/filament_sequence.json"))
    fs["plate_3"] = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
    write("Metadata/filament_sequence.json", json.dumps(fs, separators=(",", ":")))

sx = etree.tostring(st, pretty_print=True, xml_declaration=True, encoding="UTF-8").decode("utf-8")
write("Metadata/model_settings.config", sx.replace("<?xml version='1.0' encoding='UTF-8'?>", '<?xml version="1.0" encoding="UTF-8"?>'))

# ---------- Metadata/cut_information.xml : desplazar volume_id de conectores en objetos con parte nueva
ci = etree.fromstring(read("Metadata/cut_information.xml").encode("utf-8"))
shift_for = {"2": 1, "4": 1, "5": 1}  # índice 1-based de objeto: 2=cabezal(8), 4=columna(18), 5=aro(26)
for ob in ci.iterfind("object"):
    if ob.get("id") in shift_for:
        for c in ob.iterfind("connectors/connector"):
            c.set("volume_id", str(int(c.get("volume_id")) + shift_for[ob.get("id")]))
cx_ = etree.tostring(ci, pretty_print=True, xml_declaration=True, encoding="utf-8").decode("utf-8")
write("Metadata/cut_information.xml", cx_.replace("<?xml version='1.0' encoding='utf-8'?>", '<?xml version="1.0" encoding="utf-8"?>'))

# ---------- project_settings: posición de torre de purga para la placa 3
ps = json.loads(read("Metadata/project_settings.config"))
ps["wipe_tower_x"] = ps["wipe_tower_x"][:2] + ["40"]
ps["wipe_tower_y"] = ps["wipe_tower_y"][:2] + ["220"]
write("Metadata/project_settings.config", json.dumps(ps, indent=4, ensure_ascii=False))

# ---------- empaquetar
if os.path.exists(OUT):
    os.remove(OUT)
order = ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model", "3D/_rels/3dmodel.model.rels"]
allf = []
for dp, dn, fn in os.walk(STAGE):
    for f in fn:
        allf.append(os.path.relpath(os.path.join(dp, f), STAGE).replace("\\", "/"))
allf = order + sorted(f for f in allf if f not in order)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in allf:
        z.write(os.path.join(STAGE, f), f)
print("OK", OUT, os.path.getsize(OUT))
