"""Comprueba, sin iniciar sesión, que todos los enlaces del catálogo PDF respondan.

  py -3 -I -X utf8 _HERRAMIENTAS_REPO\\catalogo\\verificar_enlaces.py
"""
import concurrent.futures
import os
import sys
import urllib.error
import urllib.request

import fitz

sys.stdout.reconfigure(encoding="utf-8")
PDF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Catalogo_Proyectos_Practica_INI_2026.pdf")


def probar(url):
    for metodo in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=metodo, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if metodo == "GET" or e.code not in (403, 405):
                return e.code
        except Exception as e:
            if metodo == "GET":
                return str(e)[:60]
    return "?"


enlaces = {}
with fitz.open(PDF) as d:
    for n, p in enumerate(d, 1):
        for l in p.get_links():
            if l.get("uri"):
                enlaces.setdefault(l["uri"], n)
with concurrent.futures.ThreadPoolExecutor(8) as ex:
    res = dict(zip(enlaces, ex.map(probar, enlaces)))
malos = {u: c for u, c in res.items() if c not in (200, 206)}
print(f"{len(enlaces)} enlaces distintos · {len(enlaces) - len(malos)} responden · {len(malos)} con problema")
for u, c in sorted(malos.items(), key=lambda x: enlaces[x[0]]):
    print(f"  pág. {enlaces[u]:>2}  {c}  {u}")
sys.exit(1 if malos else 0)
