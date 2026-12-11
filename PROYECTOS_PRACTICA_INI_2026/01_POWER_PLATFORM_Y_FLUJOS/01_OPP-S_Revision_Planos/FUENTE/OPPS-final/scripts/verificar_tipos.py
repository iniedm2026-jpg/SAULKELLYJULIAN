# -*- coding: utf-8 -*-
"""Revisa NOMBRES y TIPOS de las fórmulas de una pantalla .pa.yaml con el motor Power Fx (aproximado).

Usa D:/ClaudeTemp/OPPS-final/pfx_bind (Microsoft.PowerFx.Interpreter 1.8.1), que modela las colecciones,
las variables gbl*, los tipos de control y el ThisItem de las galerías del editor. Las fórmulas que llaman
a flujos, SharePoint o Navigate se omiten. Corre en modo clásico (el de la app) y en Power Fx V1.
"""
import os
import subprocess
import sys
import tempfile

DIR = "D:/ClaudeTemp/OPPS-final/pfx_bind"
EXE = f"{DIR}/bin/Release/net8.0/PfxBind.exe"
PY = sys.executable


def revisar(ruta):
    salida = []
    with tempfile.TemporaryDirectory() as tmp:
        js = os.path.join(tmp, "pantalla.json")
        subprocess.run([PY, f"{DIR}/extraer.py", ruta, js], check=True, capture_output=True)
        codigo = 0
        for modo in ("clasico", "v1"):
            args = [EXE, js] + (["v1"] if modo == "v1" else [])
            r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
            lineas = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
            errores = [l for l in lineas if l.startswith(("ERR", "TYPE", "!!"))]
            salida.append(f"{modo}: {lineas[-1] if lineas else 'sin salida'}")
            salida += [f"  {l}" for l in errores]
            if errores or r.returncode not in (0,):
                codigo = 1
    return codigo, "\n".join(salida)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    c, t = revisar(sys.argv[1])
    print(t)
    sys.exit(c)
