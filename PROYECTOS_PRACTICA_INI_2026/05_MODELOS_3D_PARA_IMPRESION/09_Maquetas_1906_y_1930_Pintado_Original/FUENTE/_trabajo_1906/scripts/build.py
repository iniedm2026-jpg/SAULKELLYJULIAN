"""Fase 5/6: genera el 3MF principal (30 placas) y los 30 3MF individuales.

Las mallas pintadas (3D/Objects/object_N.model) se copian byte a byte desde el 3MF ensamblado;
sólo cambian las transformaciones de colocación (giro en Z + traslación) y la configuración de placas.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from layout import load_layout, plate_origin, tmf_transform  # noqa: E402

WORK = Path(sys.argv[1])
SRC = WORK / "3mf_src"
OUT = WORK / "out"
THUMBS = OUT / "thumbs"
MAIN_NAME = "MAQUETA_1906_DESARMADA_PINTADA_FINAL.3mf"
PIECES_DIR = OUT / "MAQUETA_1906_PIEZAS_PINTADAS"

src_root = (SRC / "3D/3dmodel.model").read_text(encoding="utf-8")
src_settings = (SRC / "Metadata/model_settings.config").read_text(encoding="utf-8")
src_project = json.loads((SRC / "Metadata/project_settings.config").read_text(encoding="utf-8"))
src_cut = (SRC / "Metadata/cut_information.xml").read_text(encoding="utf-8")

ROOT_OBJ = {m.group(1): m.group(0) for m in re.finditer(r'  <object id="(\d+)"[^>]*>\s*<components>.*?</object>\n', src_root, re.S)}
ITEM_UUID = dict(re.findall(r'<item objectid="(\d+)" p:UUID="([^"]+)"', src_root))
SET_OBJ = {m.group(1): m.group(0) for m in re.finditer(r'  <object id="(\d+)">.*?</object>\n', src_settings, re.S)}
IDENT = dict(re.findall(r'<metadata key="object_id" value="(\d+)"/>\s*<metadata key="instance_id" value="0"/>\s*'
                        r'<metadata key="identify_id" value="(\d+)"/>', src_settings))
ASSEMBLE = re.search(r"  <assemble>.*?</assemble>\n", src_settings, re.S).group(0)
CUT_OBJ = {m.group(1): m.group(0) for m in re.finditer(r' <object id="(\d+)">\s*<cut_id[^>]*/>\s*</object>\n', src_cut)}
PLATE_META = re.search(r'<metadata key="filament_map_mode" value="([^"]*)"/>', src_settings).group(1)


def root_model(items, n_plates):
    head = src_root[: src_root.index(" <resources>")]
    res = " <resources>\n" + "".join(ROOT_OBJ[it["object_id"]] for it in items) + " </resources>\n"
    build_uuid = re.search(r'<build p:UUID="([^"]+)"', src_root).group(1)
    lines = [f' <build p:UUID="{build_uuid}">\n']
    for it in items:
        t = it["t_plate"] + plate_origin(it["slot"], n_plates)
        lines.append(f'  <item objectid="{it["object_id"]}" p:UUID="{ITEM_UUID[it["object_id"]]}" '
                     f'transform="{tmf_transform(it["R"], t)}" printable="1"/>\n')
    lines.append(" </build>\n</model>\n")
    return head + res + "".join(lines)


def settings(items, with_assemble):
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n']
    out += [SET_OBJ[it["object_id"]] for it in items]
    for it in items:
        k = it["slot"] + 1
        ident = IDENT.get(it["object_id"], str(2000 + int(it["object_id"])))
        out.append(
            "  <plate>\n"
            f'    <metadata key="plater_id" value="{k}"/>\n'
            f'    <metadata key="plater_name" value="{it["name"]}"/>\n'
            '    <metadata key="locked" value="false"/>\n'
            f'    <metadata key="filament_map_mode" value="{PLATE_META}"/>\n'
            f'    <metadata key="thumbnail_file" value="Metadata/plate_{k}.png"/>\n'
            "    <model_instance>\n"
            f'      <metadata key="object_id" value="{it["object_id"]}"/>\n'
            '      <metadata key="instance_id" value="0"/>\n'
            f'      <metadata key="identify_id" value="{ident}"/>\n'
            "    </model_instance>\n"
            "  </plate>\n")
    if with_assemble:
        ids = {it["object_id"] for it in items}
        keep = [ln for ln in ASSEMBLE.splitlines(True)
                if "assemble_item" not in ln or re.search(r'object_id="(\d+)"', ln).group(1) in ids]
        out += keep
    out.append("</config>\n")
    return "".join(out)


def project(items):
    d = json.loads(json.dumps(src_project))
    # posición de la torre de purga por placa, en el hueco libre calculado (esquina inferior izquierda + 3 mm de brim)
    d["wipe_tower_x"] = [f'{it["tower_xy"][0] + 3:g}' for it in items]
    d["wipe_tower_y"] = [f'{it["tower_xy"][1] + 3:g}' for it in items]
    return json.dumps(d, indent=4, ensure_ascii=False) + "\n"


def cut_info(items):
    # cut_information numera los objetos por su posición (1..n) en la lista de objetos del modelo
    order = [m.group(1) for m in re.finditer(r'  <object id="(\d+)"', src_root)]
    out = []
    for i, it in enumerate(items, 1):
        blk = CUT_OBJ[str(order.index(it["object_id"]) + 1)]
        out.append(re.sub(r'<object id="\d+">', f'<object id="{i}">', blk, count=1))
    return '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "".join(out) + "</objects>\n"


def rels_model(items):
    s = ['<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n']
    for i, it in enumerate(items, 1):
        s.append(f' <Relationship Target="{it["model_path"]}" Id="rel-{i}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
    s.append("</Relationships>\n")
    return "".join(s)


def write_3mf(path, items, title, with_assemble):
    n = len(items)
    root = re.sub(r'<metadata name="Title">[^<]*</metadata>', f'<metadata name="Title">{title}</metadata>',
                  root_model(items, n), count=1)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.write(SRC / "[Content_Types].xml", "[Content_Types].xml")
        z.write(SRC / "_rels/.rels", "_rels/.rels")
        z.writestr("3D/3dmodel.model", root)
        z.writestr("3D/_rels/3dmodel.model.rels", rels_model(items))
        for it in items:
            z.write(SRC / it["model_path"].lstrip("/"), it["model_path"].lstrip("/"))  # malla + pintado intactos
        z.writestr("Metadata/model_settings.config", settings(items, with_assemble))
        z.writestr("Metadata/project_settings.config", project(items))
        z.writestr("Metadata/cut_information.xml", cut_info(items))
        z.writestr("Metadata/filament_sequence.json", json.dumps(
            {f"plate_{it['slot'] + 1}": {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []} for it in items}))
        z.write(SRC / "Metadata/slice_info.config", "Metadata/slice_info.config")
        if with_assemble and (SRC / "Metadata/assembly_model.json").exists():
            z.write(SRC / "Metadata/assembly_model.json", "Metadata/assembly_model.json")
        for it in items:
            z.write(THUMBS / f'plate_{it["plate"] + 1}.png', f'Metadata/plate_{it["slot"] + 1}.png')
        z.write(THUMBS / f'plate_{items[0]["plate"] + 1}.png', "Metadata/plate_1_small.png")


def main():
    items = load_layout(WORK)
    assert len(items) == 30
    for it in items:
        it["slot"] = it["plate"]
    write_3mf(OUT / MAIN_NAME, items, "MAQUETA 1906 DESARMADA PINTADA FINAL", True)
    print("OK", MAIN_NAME)
    PIECES_DIR.mkdir(exist_ok=True)
    for it in items:
        single = dict(it, slot=0)
        write_3mf(PIECES_DIR / f'{it["name"]}.3mf', [single], it["name"], False)
        print("OK", it["name"])


if __name__ == "__main__":
    main()
