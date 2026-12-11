# -*- coding: utf-8 -*-
"""Busca cascos dibujados girados respecto a su propia trayectoria."""
import math, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from mapview import pistas as mod_pistas, orientacion as mod_or, casco as mod_casco
from processing import parser

r = parser.parse_log_file(sys.argv[1], parser.ParseOptions())
ps = mod_pistas.construir(r.navigation, r.ais, r.vessels)
print(u"%d pistas" % len(ps))

girados = []
sin_dim = 0
dim_raras = []
for p in ps:
    if len(p) < 20:
        continue
    ficha = (r.vessels or {}).get(p.clave) or {}
    dim = mod_casco.Dimensiones.desde_ficha(ficha)
    if dim is None:
        sin_dim += 1
        continue
    if dim.manga >= dim.eslora:
        dim_raras.append((p.etiqueta, dim.eslora, dim.manga, dim.origen))
    # Se compara el angulo DIBUJADO con el rumbo de la trayectoria, en los
    # puntos en que el buque se mueve de verdad.
    difs = []
    for i in range(5, len(p) - 5, max(1, len(p) // 60)):
        b = mod_or.bearing_de(p, i)
        if b is None:
            continue
        o = mod_or.resolver(p.filas[i], ficha, p, i)
        if o.rumbo is None or o.fuente == mod_or.FUENTE_BEARING:
            continue
        difs.append(abs(((o.rumbo - b + 180) % 360) - 180))
    if len(difs) >= 5:
        mediana = sorted(difs)[len(difs) // 2]
        if mediana > 55.0:
            girados.append((p.etiqueta, round(mediana, 1), len(difs),
                            dim.eslora, dim.manga, dim.origen))

print(u"sin dimensiones: %d" % sin_dim)
print()
print(u"dimensiones con manga >= eslora: %d" % len(dim_raras))
for n, e, m, o in dim_raras[:10]:
    print(u"   %-30s eslora %6.1f  manga %6.1f   %s" % (n[:30], e, m, o))
print()
print(u"cascos girados mas de 60 grados respecto a su trayectoria: %d"
      % len(girados))
print()
print(u"--- los que van cruzados (entre 55 y 125 grados): el caso de la captura ---")
cruzados = [g for g in girados if 55.0 < g[1] < 125.0]
for n, d, c, e, m, o in sorted(cruzados, key=lambda x: -x[3])[:14]:
    print(u"   %-30s %6.1f grados (%3d muestras)  %5.0fx%4.0f m  %s"
          % (n[:30], d, c, e, m, o))
print()
print(u"--- de ellos, con eslora mayor de 100 m ---")
for n, d, c, e, m, o in sorted([g for g in cruzados if g[3] > 100], key=lambda x: -x[3]):
    print(u"   %-30s %6.1f grados (%3d muestras)  %5.0fx%4.0f m  %s"
          % (n[:30], d, c, e, m, o))
print()
print(u"--- todos, por angulo ---")
for n, d, c, e, m, o in sorted(girados, key=lambda x: -x[1])[:6]:
    print(u"   %-30s %6.1f grados (%3d muestras)  %5.0fx%4.0f m  %s"
          % (n[:30], d, c, e, m, o))
