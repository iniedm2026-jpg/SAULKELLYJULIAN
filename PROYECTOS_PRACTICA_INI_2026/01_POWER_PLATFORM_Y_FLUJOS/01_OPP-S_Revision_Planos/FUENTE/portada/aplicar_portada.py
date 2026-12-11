"""Reemplaza la portada de los dos manuales por la de estilo «Canal de Panamá» (logo, título en League Spartan, barra, versión espaciada, pie)."""
import re

CSS_PORTADA = r"""
@font-face { font-family: 'League Spartan'; src: url('LeagueSpartan.ttf') format('truetype'); font-weight: 100 900; }
@page :first { margin: 0; }
.portada { position: relative; display: block; height: 296mm; width: 210mm; padding: 0; overflow: hidden; }
.portada .logo { position: absolute; top: 26mm; left: 50%; transform: translateX(-50%); width: 53mm; }
.portada .bloque { position: absolute; top: 105mm; left: 16mm; right: 16mm; text-align: center; }
.portada .titulo-p { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 700; font-size: 29pt; line-height: 1.17;
  color: #24344A; text-transform: uppercase; text-wrap: balance; letter-spacing: -0.2px; }
.portada .barra { width: 67mm; height: 0.95mm; background: #000; margin: 2.5mm auto 0; }
.portada .version { font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif; font-weight: 400; font-size: 15pt; color: #24344A;
  letter-spacing: 0.62em; padding-left: 0.62em; text-transform: uppercase; margin-top: 23mm; }
.portada .pie { position: absolute; bottom: 10mm; left: 0; right: 0; text-align: center; font-family: 'League Spartan', 'Segoe UI', Arial, sans-serif;
  font-weight: 400; font-size: 8.6pt; line-height: 1.65; color: #24344A; letter-spacing: 0.48em; padding-left: 0.48em; text-transform: uppercase; }
"""


def portada(titulo, version, pie):
    return ("<div class='portada'><img class='logo' src='img/logo_canal.png' alt='Canal de Panamá'>"
            f"<div class='bloque'><div class='titulo-p'>{titulo}</div><div class='barra'></div><div class='version'>Versión {version}</div></div>"
            f"<div class='pie'>{'<br>'.join(pie)}</div></div>")


def aplicar(ruta, titulo, version, pie):
    s = open(ruta, encoding="utf-8").read()
    nuevo = 'portada = """' + portada(titulo, version, pie) + '"""'
    s, n = re.subn(r'portada = """.*?"""', lambda m: nuevo, s, count=1, flags=re.S)
    assert n == 1, ruta
    if "League Spartan" not in s:
        i = s.index('CSS = """') + len('CSS = """')
        j = s.index('"""', i)
        s = s[:j] + CSS_PORTADA + s[j:]
    open(ruta, "w", encoding="utf-8").write(s)
    print("ok", ruta)


aplicar("D:/ClaudeTemp/OPPS-final/manual/manual.py", "Manual de usuario para la revisión de plantas arquitectónicas OPP-S", "1.0",
        ["Trabajo en equipo por la División INI", "Noviembre de 2026"])
aplicar("D:/ClaudeTemp/Entregables/manual/manual_ent.py", "Manual de usuario para la gestión de entregables de ingeniería", "1.0",
        ["Trabajo en equipo por la División INI", "Noviembre de 2026"])
