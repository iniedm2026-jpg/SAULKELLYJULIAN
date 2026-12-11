"""Copias de trabajo aisladas del código (el proyecto no usa git) para mejorar varias partes en paralelo.

  py -3.12 entrenamiento\\copia_trabajo.py crear <nombre>        copia rvp/ y pruebas/ y enlaza Planos/ y «Nuevo visor artificial/»
  py -3.12 entrenamiento\\copia_trabajo.py traer <nombre> <archivo> ...   copia esos archivos de la copia al proyecto
                                                                      (guarda antes la versión del proyecto en entrenamiento/copias/_antes)
  py -3.12 entrenamiento\\copia_trabajo.py borrar <nombre>       quita los enlaces y borra la copia (nunca borre una copia a mano:
                                                                      los enlaces llevan a las carpetas reales)
Las copias quedan en entrenamiento/copias/<nombre>. Las pruebas corren dentro de la copia: py -3.12 pruebas\\probar_reales.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COPIAS = RAIZ / "entrenamiento" / "copias"
IGNORAR = shutil.ignore_patterns("__pycache__", "*.pyc")
ENLACES = ("Planos", "Nuevo visor artificial", "pruebas/verdad", "pruebas/reales")  # carpetas reales enlazadas, no copiadas


def crear(nombre):
    destino = COPIAS / nombre
    if destino.exists():
        sys.exit(f"Ya existe {destino}")
    destino.mkdir(parents=True)
    shutil.copytree(RAIZ / "rvp", destino / "rvp", ignore=IGNORAR)
    # pruebas/: se copian los programas; la verdad y los PDF reales se enlazan (se ven en vivo y no se duplican)
    shutil.copytree(RAIZ / "pruebas", destino / "pruebas", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "verdad", "reales"))
    (destino / "entrenamiento" / "tmp").mkdir(parents=True)
    for enlace in ENLACES:
        subprocess.run(["cmd", "/c", "mklink", "/J", str(destino / enlace), str(RAIZ / enlace)], check=True,
                       capture_output=True)
    print(destino)


def borrar(nombre):
    """Quita primero los enlaces (sin tocar lo enlazado) y después la copia."""
    import os
    destino = COPIAS / nombre
    for enlace in ENLACES:
        e = destino / enlace
        if e.exists() and os.path.isjunction(e):
            os.rmdir(e)  # quita solo el enlace
        elif e.exists():
            sys.exit(f"{e} no es un enlace: no se borra nada")
    shutil.rmtree(destino)
    print(f"borrada {destino}")


def traer(nombre, archivos):
    origen = COPIAS / nombre
    antes = COPIAS / "_antes" / nombre
    for a in archivos:
        a = a.replace("\\", "/")
        src, dst = origen / a, RAIZ / a
        if not src.exists():
            print(f"no existe en la copia: {a}")
            continue
        if dst.exists():
            (antes / a).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, antes / a)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"traído {a}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("crear", "traer", "borrar"):
        sys.exit(__doc__)
    if sys.argv[1] == "crear":
        crear(sys.argv[2])
    elif sys.argv[1] == "borrar":
        borrar(sys.argv[2])
    else:
        traer(sys.argv[2], sys.argv[3:])
