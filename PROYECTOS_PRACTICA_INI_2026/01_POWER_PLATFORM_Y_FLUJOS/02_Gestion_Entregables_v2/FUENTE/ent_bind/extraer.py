"""Extrae controles (con padre y galería contenedora) y fórmulas de una pantalla .pa.yaml a JSON."""
import json, sys
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u

def walk(path):
    doc = u.cargar(open(path, encoding="utf-8").read())
    controls, formulas = [], []
    for scr, body in doc["Screens"].items():
        controls.append({"name": scr, "type": "Screen", "parent": None, "gallery": None, "props": list((body.get("Properties") or {}).keys())})
        for p, v in (body.get("Properties") or {}).items():
            formulas.append({"control": scr, "prop": p, "f": v})
        def rec(nodes, parent, gallery):
            for item in nodes or []:
                for name, b in item.items():
                    b = b or {}
                    t = b.get("Control")
                    props = b.get("Properties") or {}
                    controls.append({"name": name, "type": t, "parent": parent, "gallery": gallery, "props": list(props.keys())})
                    for p, v in props.items():
                        formulas.append({"control": name, "prop": p, "f": v})
                    child_gallery = name if (t or "").startswith("Gallery") else gallery
                    rec(b.get("Children"), name, child_gallery)
        rec(body.get("Children"), scr, None)
    return controls, formulas

c, f = walk(sys.argv[1])
json.dump({"controls": c, "formulas": f}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(len(c), "controls", len(f), "formulas")
