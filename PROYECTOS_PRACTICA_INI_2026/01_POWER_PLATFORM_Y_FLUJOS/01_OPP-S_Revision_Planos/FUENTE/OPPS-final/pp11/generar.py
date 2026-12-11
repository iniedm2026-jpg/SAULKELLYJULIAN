# -*- coding: utf-8 -*-
"""PP-11 (24/11): símbolos del editor administrables desde una lista de SharePoint (OPPSsimbolos), sobre la versión
PUBLICADA 20261124T184641Z.

  - Lista nueva OPPSsimbolos (CSV con los 8 símbolos de siempre, mismos códigos).
  - scrEditorImagenFinal_2: la lista "Símbolos" sale de OPPSsimbolos (colSimbolos, cargada al abrir el editor; si la
    lista no se puede leer o está vacía, usa los 8 de siempre). Los 8 de siempre se dibujan exactamente igual que antes;
    los símbolos nuevos ("s|forma|letra|color de letra|marca") se dibujan con simbolo_pfx.generico en los 4 lugares
    (imagen y leyenda, en lblSvg_3 y en la vista previa imgFantasma_3). Todas las listas fijas de los 8 códigos aceptan
    también los códigos "s|". Giran (sldRot_3) los nuevos con forma de triángulo, rombo, pentágono, hexágono o estrella.
  - scrSimbolos (nueva): crear y editar símbolos (nombre, forma, color, letra, orden, activo) con vista previa a tamaño
    real (hasta 2 px) y en la leyenda. Solo para usuarios OPPS (y Admin).
  - scrInicio: botón "Símbolos del editor" (visible para OPPS y Admin).

Ningún flujo cambia. Cada cambio reemplaza un texto que debe aparecer exactamente una vez (si la app cambió, se detiene).
Salida: pp11/borradores/
"""
import os
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp11")
import yaml_utils as u  # noqa: E402
from simbolo_pfx import FORMAS, GIRAN, generico, sangrar, borde  # noqa: E402

BASE = "D:/ClaudeTemp/OPPS-final/pp11/base/app/OPP-S/pantallas_publicada_20261124T184641Z"
OUT = "D:/ClaudeTemp/OPPS-final/pp11/borradores"
CODS = ["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"]


def bloque(t, control, siguiente):
    if t.count(f"- {control}:\n") != 1:
        raise SystemExit(f"{control} aparece {t.count(f'- {control}:')} veces")
    a = t.index(f"- {control}:\n")
    b = t.index(f"- {siguiente}:\n", a)
    return a, b


def en_bloque(t, control, siguiente, cambios):
    a, b = bloque(t, control, siguiente)
    return t[:a] + u.reemplazar(t[a:b], cambios, control) + t[b:]


# =====================================================================================================================
# 1) EDITOR
# =====================================================================================================================
t = open(f"{BASE}/scrEditorImagenFinal_2.pa.yaml", encoding="utf-8").read()
n_lector_antes = t.count("lector")

# 1a) Listas fijas de los 8 códigos: también aceptan los símbolos nuevos ("s|..."). Una sola línea, con comillas
#     normales o escapadas (Timer3 está guardado como cadena entre comillas dobles).
rx = re.compile(
    r'(LookUp\(colFormas, Id = gblSel, Tipo\)|f\.Tipo|\bTipo|\btp) in \[(\\?")' + CODS[0] + r"\2"
    + "".join(r", \2" + c + r"\2" for c in CODS[1:]) + r"\]"
)


def _lista(m):
    q = m.group(2)
    lista = ", ".join(q + c + q for c in CODS)
    return f"({m.group(1)} in [{lista}] || StartsWith({m.group(1)}, {q}s|{q}))"


t, n = rx.subn(_lista, t)
if n != 34:
    raise SystemExit(f"listas de símbolos: se esperaban 34, hay {n}")

# gblHerramienta con las demás herramientas (tocar un símbolo con una herramienta de dibujo activa "Mover").
viejo = ('gblHerramienta in ["rect", "ellipse", "line", "arrow", "text", "number", "lector", "contacto", "camara", '
         '"camaraI", "teclado", "sirena", "presencia", "biometrico"]')
t = u.reemplazar(t, [(viejo, f'({viejo} || StartsWith(gblHerramienta, "s|"))')], "galFilas_3 mover")

# Listas en varias líneas: colocar un símbolo (galFilas_3) y el título "Leyenda (n)".
t = u.reemplazar(t, [(
    '                                                            gblHerramienta in [\n'
    '                                                                "lector", "contacto", "camara", "camaraI",\n'
    '                                                                "teclado", "sirena", "presencia", "biometrico"\n'
    '                                                            ],\n',
    '                                                            // Los símbolos creados en scrSimbolos tienen código "s|...".\n'
    '                                                            gblHerramienta in [\n'
    '                                                                "lector", "contacto", "camara", "camaraI",\n'
    '                                                                "teclado", "sirena", "presencia", "biometrico"\n'
    '                                                            ] || StartsWith(gblHerramienta, "s|"),\n',
), (
    '                                                  Tipo in [\n'
    '                                                      "lector", "contacto", "camara", "camaraI",\n'
    '                                                      "teclado", "sirena", "presencia", "biometrico"\n'
    '                                                  ]\n',
    '                                                  Tipo in [\n'
    '                                                      "lector", "contacto", "camara", "camaraI",\n'
    '                                                      "teclado", "sirena", "presencia", "biometrico"\n'
    '                                                  ] || StartsWith(Tipo, "s|")\n',
)], "listas multilínea")
for m in re.finditer(r'biometrico\\?"\s*\]', t):
    if not t.startswith(" || StartsWith", m.end()):
        raise SystemExit(f"queda una lista fija de símbolos sin los códigos s|: {t[m.start() - 200:m.end()]}")

# 1b) Rotación: también los símbolos nuevos con forma de triángulo, rombo, pentágono, hexágono o estrella.
gira = ", ".join(f'"{g}"' for g in GIRAN)
if t.count("                              - sldRot_3:\n") != 1:
    raise SystemExit("sldRot_3 cambió de lugar")
a = t.index("- sldRot_3:\n")
b = t.index("\n                              - ", a + 10)
seg = t[a:b]
viejo = 'LookUp(colFormas, Id = gblSel, Tipo) in ["camara", "sirena"]'
if seg.count(viejo) != 2:
    raise SystemExit(f"sldRot_3: {seg.count(viejo)}")
nuevo = ('(LookUp(colFormas, Id = gblSel, Tipo) in ["camara", "sirena"] || '
         '(StartsWith(LookUp(colFormas, Id = gblSel, Tipo), "s|") && '
         f'Last(FirstN(Split(LookUp(colFormas, Id = gblSel, Tipo), "|"), 2)).Value in [{gira}]))')
seg = seg.replace(viejo, nuevo).replace(
    "=// Solo gira el triangulo de camara y la estrella de sirena.",
    "=// Solo gira el triangulo de camara y la estrella de sirena (y los símbolos de scrSimbolos con forma de\n"
    "                                      // triángulo, rombo, pentágono, hexágono o estrella).")
t = t[:a] + seg + t[b:]

# 1c) Dibujo de los símbolos nuevos: el valor por omisión ("") de los 4 Switch que dibujan los símbolos.
def default_switch(t, control, marcador, expr_fn):
    a = t.index(f"- {control}:\n")
    i = t.index(marcador, a)
    m = re.compile(r'\n\n( +)""\n').search(t, i)
    if not m or m.start() - i > 400:
        raise SystemExit(f"{control}: no se encontró el valor por omisión después de {marcador}")
    ind = len(m.group(1))
    expr = (f'If(\n    StartsWith({expr_fn[0]}, "s|"),\n'
            + sangrar(expr_fn[1], 4) + ',\n    ""\n)')
    coment = " " * ind + "// Símbolos creados en scrSimbolos (código \"s|forma|letra|color de letra|marca\").\n"
    return t[:m.start()] + "\n\n" + coment + sangrar(expr, ind) + "\n" + t[m.end():]


dib = ("tp", generico("tp", "x1", "y1", "s", "sh", "rot", "col", "op", "bw"))
ley = ("cod", generico("cod", "icx", "iy", "h * 2", "h * 2", "0", "cc", '"1"', "b"))
M_DIB, M_LEY = "Max(Round(Min(s, sh) * 70 / 100, 0), 4) &", "Max(Round(h * 14 / 10, 0), 6) &"
# imgFantasma_3: primero la leyenda y luego el dibujo; lblSvg_3: primero el dibujo y luego la leyenda.
t = default_switch(t, "imgFantasma_3", M_LEY, ley)
t = default_switch(t, "imgFantasma_3", M_DIB, dib)
t = default_switch(t, "lblSvg_3", M_DIB, dib)
t = default_switch(t, "lblSvg_3", M_LEY, ley)

# 1d) Catálogo: galSimbolos_3.Items = colSimbolos, que se arma en OnVisible desde OPPSsimbolos.
a = t.index("- galSimbolos_3:\n")
i0 = t.index("                                    Items: |-\n", a)
i1 = t.index("                                    OnSelect: |-\n", i0)
items_viejo = t[i0:i1]
ti = items_viejo.index("Table(")
tabla = items_viejo[ti:].rstrip("\n")
if not tabla.endswith(")") or tabla.count("Cod:") != 8:
    raise SystemExit("galSimbolos_3.Items cambió")
tabla = "\n".join(l[38:] if l.startswith(" " * 38) else l for l in tabla.split("\n"))
t = t[:i0] + (
    "                                    Items: |-\n"
    "                                      =// colSimbolos (Cod, Nom, Col, Icono) se arma en OnVisible con la lista OPPSsimbolos.\n"
    "                                      colSimbolos\n") + t[i1:]

icono_nuevo = generico("cd", "22", "22", "30", "30", "0", 'Coalesce(sl.Color, "#FFD700")', '"1"', "2")
carga = f'''// ---- Catálogo de símbolos: lista OPPSsimbolos (se crea y edita en la pantalla scrSimbolos) ----
// Cod   = tipo que se guarda en colFormas.Tipo. Los 8 de siempre conservan su código (lector, contacto, ...). Los
//         creados o editados en scrSimbolos usan "s|forma|letra|color de letra|marca": el código describe el dibujo,
//         así un archivo ya editado se sigue viendo igual aunque después el símbolo cambie, se desactive o se borre.
// Nom   = texto de la leyenda (se copia a colFormas.Texto). Col = color de relleno.
// Icono = dibujo para la miniatura de galSimbolos_3, en un lienzo de 44 x 44. El dibujo sobre la imagen y el de la
//         leyenda se generan en lblSvg_3.
// colSimBase = los 8 de siempre: se usan si la lista no se puede leer o está vacía.
ClearCollect(
    colSimBase,
{sangrar(tabla, 4)}
);
ClearCollect(colSimLista, OPPSsimbolos);
ClearCollect(
    colSimbolos,
    If(
        IsEmpty(colSimLista),
        colSimBase,
        ForAll(
            SortByColumns(
                Filter(colSimLista, Estado <> "Inactivo"),
                "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending
            ) As sl,
            With(
                {{
                    sb: LookUp(colSimBase, Cod = sl.Codigo),
                    // Una fila agregada directamente en SharePoint (sin Codigo) se arma con su forma, letra y color de letra.
                    cd: Coalesce(
                        sl.Codigo,
                        "s|" & Coalesce(sl.Forma, "cuadrado") & "|" & sl.Letra & "|" & Coalesce(sl.ColorLetra, "#000000") & "|sp" & sl.ID
                    )
                }},
                {{
                    Cod: cd,
                    Nom: Coalesce(sl.Title, sb.Nom, "Símbolo"),
                    Col: Coalesce(sl.Color, sb.Col, "#FFD700"),
                    Icono: If(
                        IsBlank(sb.Cod),
{sangrar(icono_nuevo, 24)},
                        // Uno de los 8 de siempre: su miniatura, con el color de la lista.
                        Substitute(sb.Icono, sb.Col, Coalesce(sl.Color, sb.Col))
                    )
                }}
            )
        )
    )
);
'''
t = u.reemplazar(t, [(
    '        Set(gblSimColor, "#FFD700");\n',
    '        Set(gblSimColor, "#FFD700");\n' + sangrar(carga, 8),
)], "OnVisible")
t = t.replace(
    "        // gblSimNombre / gblSimColor guardan el simbolo elegido en galSimbolos_3.\n",
    "        // gblSimNombre / gblSimColor guardan el simbolo elegido en galSimbolos_3 (lista colSimbolos).\n", 1)

n_s = t.count('StartsWith(')
editor = t

# =====================================================================================================================
# 2) INICIO: botón "Símbolos del editor"
# =====================================================================================================================
t = open(f"{BASE}/scrInicio.pa.yaml", encoding="utf-8").read()
a, b = bloque(t, "btnActualizarInicio_2", "Combobox2")
boton = '''                  - btnSimbolosInicio:
                      Control: Classic/Button@2.2.0
                      Properties:
                        BorderColor: =RGBA(0, 62, 108, 1)
                        Color: =RGBA(0, 62, 108, 1)
                        Fill: =RGBA(255, 255, 255, 1)
                        FillPortions: =0
                        Font: =Font.'Segoe UI'
                        Height: =38
                        OnSelect: =Navigate(scrSimbolos, ScreenTransition.None)
                        RadiusBottomLeft: =6
                        RadiusBottomRight: =6
                        RadiusTopLeft: =6
                        RadiusTopRight: =6
                        Size: =11
                        Text: ="Símbolos del editor"
                        Tooltip: ="Crear y editar los símbolos que se colocan en el editor de imágenes"
                        Visible: |-
                          =// Usuarios de OPPS (y Admin): crean y editan los símbolos del editor (pantalla scrSimbolos).
                          varEsOPPS || varEsAdmin
                        Width: =150
'''
b = t.rindex(chr(10), 0, b) + 1  # inicio de la línea de Combobox2
inicio = t[:b] + boton + t[b:]

# =====================================================================================================================
# 3) PANTALLA NUEVA scrSimbolos
# =====================================================================================================================
exec(open("D:/ClaudeTemp/OPPS-final/pp11/pantalla_simbolos.py", encoding="utf-8").read())  # define SIMBOLOS (texto)

# =====================================================================================================================
# Validación y salida
# =====================================================================================================================
os.makedirs(OUT, exist_ok=True)
for nombre, texto in (("scrEditorImagenFinal_2", editor), ("scrInicio", inicio), ("scrSimbolos", SIMBOLOS)):  # noqa: F821
    _, ctr, prob = u.validar(texto, nombre)
    errs = u.validar_esquema(u.cargar(texto))
    print(f"{nombre}: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
    for p in prob + errs:
        print("   -", p)
    if prob or errs:
        raise SystemExit(1)
    # Sin la cabecera de advertencia de Studio (como en las entregas anteriores).
    texto = texto[texto.index("Screens:"):]
    open(f"{OUT}/{nombre}.pa.yaml", "w", encoding="utf-8", newline="\n").write(texto)
print("ok", OUT)
