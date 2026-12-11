"""Resume un paquete .msapp: pantallas, controles clave y fórmulas principales (solo lectura)."""
import json
import re
import sys
import zipfile

ruta = sys.argv[1]
limite = int(sys.argv[2]) if len(sys.argv) > 2 else 160
z = zipfile.ZipFile(ruta)
nombres = z.namelist()

print("Archivos:", len(nombres))
print("YAML:", [n for n in nombres if n.lower().endswith(".yaml")][:40])

# Origenes de datos
for n in nombres:
    if n.endswith("References/DataSources.json"):
        ds = json.loads(z.read(n).decode("utf-8-sig"))
        print("\nOrígenes de datos:")
        for d in ds.get("DataSources", []):
            print("  -", d.get("Name"), "|", d.get("Type"), "|", d.get("ApiId", "").split("/")[-1])

PROPS_CLAVE = ("OnSelect", "OnVisible", "OnStart", "Items", "OnSuccess", "OnChange", "DisplayMode", "Visible", "Default", "Formulas")


def recorrer(ctrl, nivel, salida):
    nombre = ctrl.get("Name")
    tipo = (ctrl.get("Template") or {}).get("Name") or ctrl.get("Type")
    reglas = {r.get("Property"): r.get("InvariantScript", "") for r in ctrl.get("Rules", [])}
    importantes = {k: v for k, v in reglas.items() if k in PROPS_CLAVE and v and v not in ("true", "false", "DisplayMode.Edit")}
    salida.append((nivel, nombre, tipo, importantes))
    for h in ctrl.get("Children", []):
        recorrer(h, nivel + 1, salida)


for n in sorted(nombres):
    if n.startswith("Controls/") and n.endswith(".json"):
        data = json.loads(z.read(n).decode("utf-8-sig"))
        raiz = data.get("TopParent", data)
        salida = []
        recorrer(raiz, 0, salida)
        nombre_raiz = raiz.get("Name")
        tipos = {}
        for _, _, t, _ in salida:
            tipos[t] = tipos.get(t, 0) + 1
        print(f"\n=== {nombre_raiz} ({len(salida)} controles) tipos: {dict(sorted(tipos.items(), key=lambda x: -x[1])[:8])}")
        for nivel, nombre, tipo, imp in salida:
            if imp and (nivel == 0 or tipo in ("button", "gallery", "form", "galleryTemplate", "icon", "dataTable", "pdfViewer", "image", "toggle", "dropdown", "combobox", "classicButton", "attachments", "penInput") or any(k in imp for k in ("OnSelect", "Items", "OnVisible", "OnStart", "Formulas"))):
                for k, v in imp.items():
                    if k in ("Visible", "DisplayMode", "Default") and nivel > 0:
                        continue
                    v1 = re.sub(r"\s+", " ", v)
                    print(f"  {'  ' * min(nivel, 3)}{nombre} [{tipo}] {k}: {v1[:limite]}")
