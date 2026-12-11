"""Lista columnas (nombre lógico y nombre para mostrar) de fuentes de datos del .msapp (solo lectura)."""
import json
import sys

ruta = r"D:\ClaudeTemp\OPPS-final\analisis\F_aux\msapp_20261026\References\DataSources.json"
d = json.load(open(ruta, encoding="utf-8"))
buscados = sys.argv[1:]
for ds in d.get("DataSources", []):
    nombre = ds.get("Name")
    if buscados and nombre not in buscados:
        continue
    print("==", nombre, ds.get("Type"))
    tabla = ds.get("TableDefinition")
    if not tabla:
        continue
    td = json.loads(tabla) if isinstance(tabla, str) else tabla
    cols = td.get("Columns") or []
    if not cols:
        # Esquema en formato DataEntityMetadataJson / Swagger
        print("   claves:", list(td.keys())[:20])
    for c in cols:
        print("  ", c.get("Name"), "|", c.get("DisplayName"), "|", c.get("Type"))
