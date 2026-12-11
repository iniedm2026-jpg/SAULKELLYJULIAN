"""Genera las pantallas de Entregables v2 en borradores/ y las valida (YAML, esquema, sintaxis Power Fx)."""
import os
import subprocess
import sys

sys.path.insert(0, "D:/ClaudeTemp/Entregables")
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

OUT = "D:/ClaudeTemp/Entregables/borradores"
os.makedirs(OUT, exist_ok=True)
PY = sys.executable
CABECERA = ""

pantallas = {}
import app_inicio  # noqa: E402
pantallas["scrInicioEnt"] = app_inicio.generar()
try:
    import app_crear  # noqa: E402
    pantallas["scrCrearEnt"] = app_crear.generar()
except ModuleNotFoundError:
    pass
try:
    import app_detalle  # noqa: E402
    pantallas["scrDetalleEnt"] = app_detalle.generar()
except ModuleNotFoundError:
    pass
try:
    import app_onstart  # noqa: E402
    open(f"{OUT}/App_OnStart.txt", "w", encoding="utf-8").write(app_onstart.ONSTART)
except ModuleNotFoundError:
    pass

rutas = []
total_err = 0
for nombre, texto in pantallas.items():
    ruta = f"{OUT}/{nombre}.pa.yaml"
    open(ruta, "w", encoding="utf-8", newline="\n").write(texto)
    rutas.append(ruta)
    doc, ctr, prob = u.validar(texto, nombre)
    esq = u.validar_esquema(doc)
    print(f"{nombre}: {len(ctr)} controles, {len(texto.splitlines())} líneas, {len(prob)} problemas, {len(esq)} errores de esquema")
    for p in prob + esq:
        print("   -", p)
    total_err += len(prob) + len(esq)
r = subprocess.run([PY, "D:/ClaudeTemp/OPPS-final/scripts/verificar_pfx.py", *rutas], capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip()[-3000:])
sys.exit(1 if total_err or r.returncode else 0)
