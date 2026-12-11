import json, re, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u
d = json.load(open("D:/ClaudeTemp/OPPS-final/analisis/F_aux/msapp_20261026/References/Templates.json", encoding="utf-8"))
mapa = {"Label":"label","Classic/Slider":"slider","Rectangle":"rectangle","Timer":"timer","Classic/Button":"button","Image":"image","Gallery":"gallery","GroupContainer":"groupContainer","Classic/TextInput":"text","PenInput":"inkControl","Classic/Icon":"icon","RichTextEditor":"richTextEditor"}
props = {}
for t in d["UsedTemplates"]:
    x = t["Template"]
    s = set(re.findall(r'<property name="([^"]+)"', x)) | set(re.findall(r'includeProperty name="([^"]+)"', x))
    props[t["Name"]] = s
doc = u.cargar(open("D:/ClaudeTemp/OPPS-final/borradores/scrEditorImagenMover.pa.yaml", encoding="utf-8").read())
def rec(nodos):
    for item in nodos or []:
        for nombre, cuerpo in item.items():
            ctrl = (cuerpo or {}).get("Control", "")
            base = ctrl.split("@")[0]
            tn = mapa.get(base)
            for p in ((cuerpo or {}).get("Properties") or {}):
                if tn and p not in props.get(tn, set()):
                    print("PROPIEDAD DESCONOCIDA:", nombre, ctrl, p)
                if not tn:
                    print("sin plantilla", nombre, ctrl, p)
            rec((cuerpo or {}).get("Children"))
for scr, cuerpo in doc["Screens"].items():
    rec(cuerpo.get("Children"))
print("ok")
