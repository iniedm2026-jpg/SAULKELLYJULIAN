# -*- coding: utf-8 -*-
# Contenido elaborado con apoyo de IA (TD-NCI-013 núm. 5.2).
"""
Regresión de la referencia lateral del casco.

El fallo que fija esta prueba: MUHUT SILVER declara, por el feed ESG, babor
32,00 m y estribor 0,00 m sobre una manga de 32 m. Con eso el casco se dibujaba
con su eje 16 m a babor del punto GPS, y dentro de una cámara de 33,53 m —donde
a ese buque le quedan 0,77 m por banda— aparecía atravesando la pared.

Se comprueban las dos mitades del arreglo: que una referencia apoyada en el
canto se centra, y que una referencia declarada de verdad NO se toca.

    python tests/test_referencia_lateral.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from mapview import casco as mod_casco                         # noqa: E402

ANCHO_CAMARA_M = 33.53

fallos = []


def comprobar(nombre, condicion, detalle=""):
    if not condicion:
        fallos.append(nombre)
    print(u"  %-6s %-62s %s"
          % ("OK" if condicion else "FALLA", nombre, detalle))


def ficha(proa, popa, babor, estribor, **extra):
    d = {"Dim_Bow_m": proa, "Dim_Stern_m": popa,
         "Dim_Port_m": babor, "Dim_Starboard_m": estribor,
         "Dim_Source": "prueba"}
    d.update(extra)
    return d


def descentrado(dim):
    return (dim.estribor - dim.babor) / 2.0


print(u"Referencia lateral del casco")

# --- el caso real: MUHUT SILVER, manga 32, referencia en el canto ----------
d = mod_casco.Dimensiones.desde_ficha(ficha(147.83, 35.17, 32.0, 0.0))
comprobar(u"una referencia apoyada en el canto se centra",
          d is not None and abs(descentrado(d)) < 1e-9,
          u"descentrado %.2f m" % descentrado(d) if d else u"sin dimensiones")
comprobar(u"la manga no cambia al centrar la referencia",
          d is not None and abs(d.manga - 32.0) < 1e-9,
          u"manga %.2f m" % d.manga if d else "")
comprobar(u"la eslora tampoco cambia",
          d is not None and abs(d.eslora - 183.0) < 1e-9)
margen = (ANCHO_CAMARA_M - 32.0) / 2.0
comprobar(u"el casco centrado cabe en una cámara de %.2f m" % ANCHO_CAMARA_M,
          d is not None and abs(descentrado(d)) <= margen,
          u"descentrado %.2f m, margen %.2f m" % (abs(descentrado(d)), margen))
comprobar(u"queda constancia de que se corrigió",
          d is not None and "centrada" in (d.origen or ""),
          d.origen if d else "")

# --- el mismo caso por el otro costado -------------------------------------
d2 = mod_casco.Dimensiones.desde_ficha(ficha(100.0, 100.0, 0.0, 40.0))
comprobar(u"también se centra si el cero está a babor",
          d2 is not None and abs(descentrado(d2)) < 1e-9)

# --- una referencia declarada DE VERDAD no se toca -------------------------
d3 = mod_casco.Dimensiones.desde_ficha(
    ficha(189.0, 39.0, 12.04, 19.96, Width_Offset_m=-3.96))
comprobar(u"una referencia declarada se respeta, no se centra",
          d3 is not None and abs(descentrado(d3) - 3.96) < 0.01,
          u"descentrado %.2f m" % descentrado(d3) if d3 else "")

# --- el archivo que declara la crujía y no da desplazamiento ---------------
d4 = mod_casco.Dimensiones.desde_ficha(
    ficha(100.0, 100.0, 14.0, 26.0, Width_Offset_GPS_Origen="center"))
comprobar(u"si el archivo declara la crujía y no da desplazamiento, se centra",
          d4 is not None and abs(descentrado(d4)) < 1e-9,
          u"descentrado %.2f m" % descentrado(d4) if d4 else "")

d5 = mod_casco.Dimensiones.desde_ficha(
    ficha(100.0, 100.0, 14.0, 26.0, Width_Offset_GPS_Origen="center",
          Width_Offset_m=-6.0))
comprobar(u"pero si además da desplazamiento, manda el desplazamiento",
          d5 is not None and abs(descentrado(d5) - 6.0) < 0.01,
          u"descentrado %.2f m" % descentrado(d5) if d5 else "")

# --- casos límite que no deben romper --------------------------------------
comprobar(u"sin dimensiones no se inventa nada",
          mod_casco.Dimensiones.desde_ficha({}) is None)
comprobar(u"con una manga nula no se divide por cero",
          mod_casco.Dimensiones.desde_ficha(
              ficha(10.0, 10.0, 0.0, 0.0)) is None)

# --- lado transversal de las medidas de SafePilot --------------------------
print()
print(u"Lado transversal (medido contra el eje de las camaras)")

d6 = mod_casco.Dimensiones.desde_ficha(
    ficha(189.0, 39.0, 12.04, 19.96, Dim_Source="SafePilot #OwnVes"))
comprobar(u"en medidas de SafePilot se corrige el lado transversal",
          d6 is not None and abs(descentrado(d6) + 3.96) < 0.01,
          u"descentrado %.2f m (declarado +3.96)" % descentrado(d6) if d6 else "")
comprobar(u"y queda constancia de la correccion",
          d6 is not None and "lado transversal" in (d6.origen or ""),
          d6.origen if d6 else "")

d7 = mod_casco.Dimensiones.desde_ficha(
    ficha(189.0, 39.0, 12.04, 19.96, Dim_Source="AIS tipo 5"))
comprobar(u"en medidas del AIS NO se toca: su norma esta bien definida",
          d7 is not None and abs(descentrado(d7) - 3.96) < 0.01,
          u"descentrado %.2f m" % descentrado(d7) if d7 else "")

d8 = mod_casco.Dimensiones.desde_ficha(
    ficha(100.0, 100.0, 20.0, 20.0, Dim_Source="SafePilot ESG"))
comprobar(u"una referencia ya centrada no cambia al corregir el lado",
          d8 is not None and abs(descentrado(d8)) < 1e-9)

comprobar(u"la manga y la eslora no cambian al corregir el lado",
          d6 is not None and abs(d6.manga - 32.0) < 1e-9
          and abs(d6.eslora - 228.0) < 1e-9)

print()
print(u"%d fallos" % len(fallos))
sys.exit(1 if fallos else 0)
