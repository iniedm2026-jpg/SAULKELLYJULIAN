"""Arma el sitio de GitHub Pages (rama gh-pages) con lo que abren los botones «Ver el trabajo» del catálogo.

  py -3 -I -X utf8 _HERRAMIENTAS_REPO\\catalogo\\preparar_sitio.py [copia_publica] [carpeta_sitio]

Toma los archivos de la copia pública depurada (no de la interna), convierte a PDF los documentos de Office que se
publican así, y pone el catálogo como página de inicio. GitHub Pages admite hasta 1 GB por sitio.
"""
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import catalogo_datos as D  # noqa: E402

PUBLICA = sys.argv[1] if len(sys.argv) > 1 else r"D:\SAULKELLYJULIAN_PUBLICO"
SITIO = sys.argv[2] if len(sys.argv) > 2 else r"D:\SAULKELLYJULIAN_PUBLICO_WEB"
NOMBRE = "Catalogo_Proyectos_Practica_INI_2026"
LIMITE = 950 * 1024 * 1024


def L(p):
    p = os.path.abspath(p)
    return p if p.startswith("\\\\?\\") else "\\\\?\\" + p


def usa_recursos_locales(html):
    """True si el HTML carga archivos vecinos (entonces se publica su carpeta completa)."""
    texto = open(L(html), encoding="utf-8", errors="ignore").read(3_000_000)
    for ref in re.findall(r"""(?:src|href)\s*=\s*["']([^"'#?]+)""", texto):
        if ref.startswith(("http:", "https:", "data:", "mailto:", "javascript:", "//")):
            continue
        if os.path.exists(L(os.path.join(os.path.dirname(html), ref.replace("/", os.sep)))):
            return True
    return False


def copiar(origen, destino):
    os.makedirs(os.path.dirname(L(destino)), exist_ok=True)
    if os.path.isdir(L(origen)):
        shutil.copytree(L(origen), L(destino), dirs_exist_ok=True)
    else:
        shutil.copy2(L(origen), L(destino))


CONVERTIR = r"""
param([string]$Origen, [string]$Destino)
$ErrorActionPreference = 'Stop'
if ($Origen -match '\.pptx?$') {
  $app = New-Object -ComObject PowerPoint.Application
  try { $p = $app.Presentations.Open($Origen, $true, $false, $false); $p.SaveAs($Destino, 32); $p.Close() } finally { $app.Quit() }
} else {
  $app = New-Object -ComObject Word.Application; $app.Visible = $false; $app.DisplayAlerts = 0
  try { $d = $app.Documents.Open($Origen, $false, $true); $d.SaveAs2($Destino, 17); $d.Close($false) } finally { $app.Quit() }
}
"""


def convertir(origen, destino):
    os.makedirs(os.path.dirname(L(destino)), exist_ok=True)
    guion = os.path.join(AQUI, "_convertir_office.ps1")
    open(guion, "w", encoding="utf-8-sig").write(CONVERTIR)
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", guion,
                    os.path.abspath(origen), os.path.abspath(destino)], check=True, timeout=600)
    os.remove(guion)


def main():
    os.makedirs(SITIO, exist_ok=True)
    # limpiar el sitio (sin tocar .git)
    for n in os.listdir(SITIO):
        if n != ".git":
            p = L(os.path.join(SITIO, n))
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    faltan = []
    for p in D.PROYECTOS:
        for texto, tipo, destino in p["ver"]:
            if tipo not in ("sitio", "conv"):
                continue
            rel = f"{D.RAIZ}/{p['ruta']}/{destino}"
            src = os.path.join(PUBLICA, rel.replace("/", os.sep))
            if not os.path.exists(L(src)):
                faltan.append(rel)
                continue
            dst = os.path.join(SITIO, rel.replace("/", os.sep))
            if tipo == "conv":
                convertir(src, os.path.splitext(dst)[0] + ".pdf")
            elif src.lower().endswith((".html", ".htm")) and usa_recursos_locales(src):
                copiar(os.path.dirname(src), os.path.dirname(dst))
            else:
                copiar(src, dst)
            print("  ", texto, "→", rel)
    # catálogo como portada del sitio
    for n in ("index.html", NOMBRE + ".pdf", "miniaturas", "img", "fuentes"):
        copiar(os.path.join(AQUI, n), os.path.join(SITIO, n))
    open(os.path.join(SITIO, ".nojekyll"), "w").close()
    total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(L(SITIO)) if ".git" not in r for f in fs)
    print(f"Sitio: {SITIO} · {total / 1048576:.0f} MB")
    for f in faltan:
        print("  FALTA en la copia pública:", f)
    if total > LIMITE:
        raise SystemExit("El sitio supera el límite de GitHub Pages (1 GB).")
    return 1 if faltan else 0


if __name__ == "__main__":
    sys.exit(main())
