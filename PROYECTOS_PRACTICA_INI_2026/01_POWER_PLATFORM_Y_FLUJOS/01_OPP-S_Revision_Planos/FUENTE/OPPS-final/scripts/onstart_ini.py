# -*- coding: utf-8 -*-
"""27/10 (tarde): el botón "Crear nuevo proyecto" (btnActualizarInicio_2) pasa a verse solo para INI.

Parte del App.OnStart que hoy tiene la app y le agrega varEsINI, consultado igual que varEsAdmin y
varEsOPPS. El resto del OnStart no cambia. En Studio, además, btnActualizarInicio_2.Visible pasa de
varEsOPPS a varEsINI (VISIBLE abajo); scrInicio no se vuelve a pegar.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

BASE = "D:/ClaudeTemp/OPPS-final/app_actual/20261027T171010Z/Src"
SALIDA = "D:/ClaudeTemp/OPPS-final/borradores_v2/App_OnStart.txt"
PFX = "D:/ClaudeTemp/OPPS-final/pfx_check/bin/Release/net8.0/PfxCheck.exe"

FIN_OPPS = '''            Email = Lower(User().Email) && Seccion.Value = "OPPS",
            ID
        )
    )
);
'''
CON_INI = FIN_OPPS + '''// Solo INI ve el botón "Crear nuevo proyecto" (btnActualizarInicio_2.Visible = varEsINI).
Set(
    varEsINI,
    !IsBlank(
        LookUp(
            OPPSencargados,
            Email = Lower(User().Email) && Seccion.Value = "INI",
            ID
        )
    )
);
'''
VISIBLE = '''// Solo integrantes de INI (Seccion INI en OPPSencargados).
varEsINI'''


def leer(nombre):
    return u.cargar(open(f"{BASE}/{nombre}", encoding="utf-8").read())


def construir():
    onstart = leer("App.pa.yaml")["App"]["Properties"]["OnStart"]
    if not onstart.startswith("=") or "varEsINI" in onstart:
        raise SystemExit("El OnStart base no es el esperado")
    nuevo = u.reemplazar(onstart[1:], [(FIN_OPPS, CON_INI)], "App.OnStart")
    # La instrucción para Studio supone que el botón hoy usa varEsOPPS.
    actual = {(c, p): v for c, p, v in u.formulas(leer("scrInicio.pa.yaml"))}
    if "varEsOPPS" not in actual[("btnActualizarInicio_2", "Visible")]:
        raise SystemExit("btnActualizarInicio_2.Visible ya no usa varEsOPPS")
    return nuevo


def sintaxis(formulas):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump([{"id": k, "f": f} for k, f in formulas.items()], tmp, ensure_ascii=False)
    try:
        r = subprocess.run([PFX, tmp.name], capture_output=True, text=True, encoding="utf-8")
    finally:
        os.unlink(tmp.name)
    return r.returncode, (r.stdout + r.stderr).strip()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    nuevo = construir()
    codigo, salida = sintaxis({"App.OnStart": nuevo, "btnActualizarInicio_2.Visible": VISIBLE})
    print(salida)
    if codigo:
        raise SystemExit(1)
    with open(SALIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write(nuevo)
    print("Escrito:", SALIDA)
