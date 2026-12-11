# -*- coding: utf-8 -*-
"""Revisa la SINTAXIS Power Fx de todas las fórmulas de una o más pantallas .pa.yaml.

Usa el analizador oficial (Microsoft.PowerFx.Core) a través de D:/ClaudeTemp/OPPS-final/pfx_check.
No revisa nombres ni tipos: eso lo revisa Power Apps Studio al pegar la pantalla.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

EXE = "D:/ClaudeTemp/OPPS-final/pfx_check/bin/Release/net8.0/PfxCheck.exe"


def revisar(rutas):
    items = []
    for ruta in rutas:
        doc = u.cargar(open(ruta, encoding="utf-8").read())
        base = os.path.basename(ruta)
        for control, prop, valor in u.formulas(doc):
            if isinstance(valor, str) and valor.startswith("="):
                items.append({"id": f"{base}:{control}.{prop}", "f": valor[1:]})
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(items, tmp, ensure_ascii=False)
    try:
        r = subprocess.run([EXE, tmp.name], capture_output=True, text=True, encoding="utf-8")
    finally:
        os.unlink(tmp.name)
    return r.returncode, r.stdout + r.stderr


if __name__ == "__main__":
    codigo, salida = revisar(sys.argv[1:])
    sys.stdout.reconfigure(encoding="utf-8")
    print(salida.strip())
    sys.exit(codigo)
