# -*- coding: utf-8 -*-
"""PP-12 (26/11/2026): símbolos estándar en el editor de imágenes (scrEditorImagenFinal_2), sobre la versión PUBLICADA
20261124T221611Z. Solo cambia lo de los símbolos:

  - 22 símbolos estándar (imagen «símbolos y sus divisiones para su visualización.png»), en blanco y negro, sin colores,
    con contorno blanco para que no se confundan con las líneas negras del plano (estandar.py / estandar_pfx.py).
    Código en colFormas.Tipo: "s|e:<clave>||#000000|e" (empieza con "s|": colocar, mover, tamaño, deshacer, leyenda,
    guardar y volver a editar funcionan igual que con los demás símbolos).
  - La lista "Símbolos" (galSimbolos_3) se ve por carpetas desplegables: Control de acceso, Alarma, Video y, si hay,
    "Otros símbolos" (los creados en la pantalla scrSimbolos). Los 8 de siempre ya no se ofrecen (los reemplazan los
    estándar); lo ya colocado con ellos se sigue dibujando igual que antes.
  - Giran con el deslizador de rotación: barrera, detector de lazo, sirena, detector infrarrojo y cámara CCTV.
  - Sin cambios de comportamiento: lblSvg_3.Text, imgFantasma_3.Image y galSimbolos_3.OnSelect quedan con la sangría
    reducida a la mitad (solo espacios al inicio de línea dentro de las fórmulas) para que la pantalla no crezca.

Cada cambio reemplaza un texto que debe aparecer exactamente una vez (si la app cambió, se detiene).
Salida: pp12/borradores/scrEditorImagenFinal_2.pa.yaml
"""
import os
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp11")
sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/pp12")
import yaml_utils as u  # noqa: E402
from simbolo_pfx import GIRAN as GIRAN_PP11, generico, sangrar  # noqa: E402
from estandar import CATEGORIAS, GIRAN  # noqa: E402
from estandar_pfx import estandar, tabla_est  # noqa: E402

BASE = "D:/ClaudeTemp/OPPS-final/pp12/respaldo_26-11-2026/app/OPP-S/pantallas_publicada_20261124T221611Z"
OUT = "D:/ClaudeTemp/OPPS-final/pp12/borradores"
CODS = ["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"]
OTROS = "Otros símbolos"

t = open(f"{BASE}/scrEditorImagenFinal_2.pa.yaml", encoding="utf-8").read()
largo_antes = len(t)

# =====================================================================================================================
# 1) Dibujo: rama nueva antes de la de scrSimbolos en los 4 Switch (lblSvg_3 e imgFantasma_3: imagen y leyenda).
# =====================================================================================================================
rx = re.compile(r'\n( +)// Símbolos creados en scrSimbolos \(código "s\|forma\|letra\|color de letra\|marca"\)\.\n'
                r'\1If\(\n\1    StartsWith\((tp|cod), "s\|"\),\n')
DIB = estandar("LookUp(colSimEst, CodE = tp, Dib)", "x1", "y1", "s", "sh", "rot", "op")
# En la leyenda, los que llevan letras (C, B, W, ...) van al 70 % para que las letras no tapen el texto.
LEY = ('With({ hl: h * If("<text" in LookUp(colSimEst, CodE = cod, Dib), 7 / 5, 2) },' + chr(10)
       + estandar("LookUp(colSimEst, CodE = cod, Dib)", "icx", "iy", "hl", "hl", "0", '"1"') + chr(10) + ")")


def _rama(m):
    ind, var = m.group(1), m.group(2)
    expr = DIB if var == "tp" else LEY
    return (f'\n{ind}// Símbolos estándar ("s|e:clave", colSimEst) y de scrSimbolos ("s|forma|letra|color de letra|marca").\n'
            f'{ind}If(\n{ind}    StartsWith({var}, "s|e:"),\n' + sangrar(expr, len(ind) + 4) + ",\n"
            f'{ind}    StartsWith({var}, "s|"),\n')


t, n = rx.subn(_rama, t)
if n != 4:
    raise SystemExit(f"ramas de dibujo: se esperaban 4, hay {n}")

# =====================================================================================================================
# 2) Rotación (sldRot_3): también los estándar con dirección.
# =====================================================================================================================
a = t.index("- sldRot_3:\n")
b = t.index("\n                              - ", a + 10)
seg = t[a:b]
viejo = "[" + ", ".join(f'"{g}"' for g in GIRAN_PP11) + "]"
if seg.count(viejo) != 2:
    raise SystemExit(f"sldRot_3: {seg.count(viejo)}")
seg = seg.replace(viejo, "[" + ", ".join(f'"{g}"' for g in GIRAN_PP11 + [f"e:{c}" for c in GIRAN]) + "]")
seg = u.reemplazar(seg, [(
    "=// Solo gira el triangulo de camara y la estrella de sirena (y los símbolos de scrSimbolos con forma de\n"
    "                                      // triángulo, rombo, pentágono, hexágono o estrella).\n",
    "=// Solo gira el triangulo de camara y la estrella de sirena (y los símbolos de scrSimbolos con forma de\n"
    "                                      // triángulo, rombo, pentágono, hexágono o estrella, y los estándar con dirección:\n"
    "                                      // barrera, detector de lazo, sirena, detector infrarrojo y cámara CCTV).\n")], "sldRot_3")
t = t[:a] + seg + t[b:]

# =====================================================================================================================
# 3) Catálogo (OnVisible): colSimEst + carpetas. Reemplaza el bloque de PP-11 (colSimBase, colSimLista, colSimbolos).
# =====================================================================================================================
i0 = t.index("        // ---- Catálogo de símbolos: lista OPPSsimbolos (se crea y edita en la pantalla scrSimbolos) ----\n")
i1 = t.index("        Set(gblVerLeyenda, true);\n", i0)
viejo_bloque = t[i0:i1]
if viejo_bloque.count("ClearCollect(") != 3 or "colSimBase" not in viejo_bloque:
    raise SystemExit("OnVisible: el bloque del catálogo cambió")

icono_otro = generico("cd", "22", "22", "30", "30", "0", 'Coalesce(sl.Color, "#FFD700")', '"1"', "2")
icono_est = estandar("se.Dib", "20", "22", "28", "28", "0", '"1"')
cats = ", ".join(f'{{ c: "{c}", n: {i} }}' for i, c in enumerate(CATEGORIAS + [OTROS], 1))
num_cat = ", ".join(f'"{c}", {i}' for i, c in enumerate(CATEGORIAS[:-1], 1))
legado = ", ".join(f'"{c}"' for c in CODS)
carga = f'''// ---- Catálogo de símbolos (galSimbolos_3, por carpetas) ----
// colSimEst: símbolos estándar. CodE = tipo en colFormas.Tipo; Dib = plantilla de 100 x 100 (la dibujan lblSvg_3 e
// imgFantasma_3 en blanco y negro con contorno blanco). colSimFilas: los estándar y, en "{OTROS}", los de scrSimbolos
// (sin los 8 de siempre, reemplazados por los estándar; lo ya colocado con ellos se ve igual). colSimbolos: carpetas
// (EsCat) y símbolos. gblSimAbiertas: carpetas abiertas ("|Alarma|Video|").
Set(gblSimAbiertas, "|");
ClearCollect(
    colSimEst,
{sangrar(tabla_est(), 4)}
);
ClearCollect(colSimLista, OPPSsimbolos);
ClearCollect(
    colSimFilas,
    ForAll(
        Sequence(CountRows(colSimEst)) As i,
        With(
            {{ se: Index(colSimEst, i.Value) }},
            {{
                EsCat: false,
                Cat: se.Cat,
                Ord: Switch(se.Cat, {num_cat}, {len(CATEGORIAS)}) * 1000 + i.Value,
                Cod: se.CodE,
                Nom: se.Nom,
                Col: "#000000",
                Icono: {sangrar(icono_est, 16, primera=False)}
            }}
        )
    ),
    With(
        {{
            lst: SortByColumns(
                Filter(colSimLista, Estado <> "Inactivo" && !(Codigo in [{legado}])),
                "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending
            )
        }},
        ForAll(
            Sequence(CountRows(lst)) As i,
            With(
                {{ sl: Index(lst, i.Value) }},
                With(
                    {{
                        // Una fila agregada directamente en SharePoint (sin Codigo) se arma con su forma, letra y color de letra.
                        cd: Coalesce(
                            sl.Codigo,
                            "s|" & Coalesce(sl.Forma, "cuadrado") & "|" & sl.Letra & "|" & Coalesce(sl.ColorLetra, "#000000") & "|sp" & sl.ID
                        )
                    }},
                    {{
                        EsCat: false,
                        Cat: "{OTROS}",
                        Ord: {len(CATEGORIAS) + 1} * 1000 + i.Value,
                        Cod: cd,
                        Nom: Coalesce(sl.Title, "Símbolo"),
                        Col: Coalesce(sl.Color, "#FFD700"),
                        Icono: {sangrar(icono_otro, 24, primera=False)}
                    }}
                )
            )
        )
    )
);
ClearCollect(
    colSimbolos,
    ForAll(
        Filter(Table({cats}), !IsEmpty(Filter(colSimFilas, Cat = c))),
        {{ EsCat: true, Cat: c, Ord: n * 1000, Cod: "", Nom: c, Col: "", Icono: "" }}
    ),
    colSimFilas
);
'''
t = t[:i0] + sangrar(carga, 8) + "\n" + t[i1:]
t = u.reemplazar(t, [(
    "        // gblSimNombre / gblSimColor guardan el simbolo elegido en galSimbolos_3 (lista colSimbolos).\n",
    "        // gblSimNombre / gblSimColor guardan el simbolo elegido en galSimbolos_3 (lista colSimbolos, por carpetas).\n")],
    "OnVisible")

# =====================================================================================================================
# 4) galSimbolos_3: carpetas desplegables.
# =====================================================================================================================
a = t.index("                              - galSimbolos_3:\n")
b = t.index("                              - lblLeyendaTit_3:\n", a)
g = t[a:b]
TOGGLE = ('Set(gblSimAbiertas, If(("|" & ThisItem.Cat & "|") in gblSimAbiertas, '
          'Substitute(gblSimAbiertas, "|" & ThisItem.Cat & "|", "|"), gblSimAbiertas & ThisItem.Cat & "|"))')
g = u.reemplazar(g, [(
    "                                    Items: |-\n"
    "                                      =// colSimbolos (Cod, Nom, Col, Icono) se arma en OnVisible con la lista OPPSsimbolos.\n"
    "                                      colSimbolos\n",
    "                                    Items: |-\n"
    "                                      =// colSimbolos se arma en OnVisible: carpetas (EsCat) y símbolos (Cod, Nom, Col, Icono, Cat). De cada\n"
    "                                      // carpeta se ven sus símbolos solo si está abierta (gblSimAbiertas).\n"
    "                                      SortByColumns(\n"
    '                                          Filter(colSimbolos, EsCat || ("|" & Cat & "|") in gblSimAbiertas),\n'
    '                                          "Ord", SortOrder.Ascending\n'
    "                                      )\n",
)], "galSimbolos_3.Items")
# OnSelect: en una carpeta solo se abre o cierra; en un símbolo, lo de siempre.
i0 = g.index("                                    OnSelect: |-\n") + len("                                    OnSelect: |-\n")
i1 = g.index("                                    TemplatePadding: =2\n", i0)
cuerpo = g[i0:i1]
lineas = cuerpo.rstrip("\n").split("\n")
P = " " * 38
if not lineas[0].startswith(P + "=// Si quedó un movimiento"):
    raise SystemExit("galSimbolos_3.OnSelect cambió")
lineas[0] = P + lineas[0][len(P) + 1:]
nuevo = [P + "=If(",
         P + "    // Carpeta: solo se abre o se cierra.",
         P + "    ThisItem.EsCat,",
         P + "    " + TOGGLE + ",",
         P + "    // Símbolo: se elige para colocarlo."]
nuevo += [("    " + l) if l.strip() else l for l in lineas]
nuevo += [P + ")"]
g = g[:i0] + "\n".join(nuevo) + "\n" + g[i1:]
# Controles de la plantilla: los del símbolo se ocultan en las carpetas; la carpeta es una etiqueta que se abre o cierra.
for ctl in ("rectSelSim_3", "imgSimIcono_3", "lblSimNom_3"):
    k = g.index(f"                                    - {ctl}:\n")
    k = g.index("                                        Properties:\n", k) + len("                                        Properties:\n")
    fin = g.find("\n                                    - ", k)
    fin = len(g) if fin < 0 else fin
    props = g[k:fin]
    # Visible en orden alfabético entre las propiedades (como las guarda Studio).
    ls = props.split("\n")
    pos = next(j for j, l in enumerate(ls) if re.match(r"^ {42}[A-Z]", l) and l.strip().split(":")[0] > "Visible")
    ls.insert(pos, "                                          Visible: =!ThisItem.EsCat")
    g = g[:k] + "\n".join(ls) + g[fin:]
carpeta = f'''                                    - lblSimCarpeta_3:
                                        Control: Label@2.5.1
                                        Properties:
                                          Color: =RGBA(0, 48, 84, 1)
                                          Fill: =RGBA(232, 239, 246, 1)
                                          Font: =Font.'Segoe UI'
                                          FontWeight: =FontWeight.Semibold
                                          Height: =Parent.TemplateHeight - 6
                                          OnSelect: |-
                                            =// Abre o cierra la carpeta.
                                            {TOGGLE}
                                          PaddingLeft: =10
                                          Size: =11
                                          Text: |-
                                            =If(("|" & ThisItem.Cat & "|") in gblSimAbiertas, "▼   ", "▶   ") & ThisItem.Nom & " (" &
                                            CountRows(Filter(colSimbolos, !EsCat && Cat = ThisItem.Cat)) & ")"
                                          Tooltip: ="Mostrar u ocultar los símbolos de esta carpeta"
                                          Visible: =ThisItem.EsCat
                                          Width: =Parent.TemplateWidth
                                          Y: =3
'''
g = g + carpeta
t = t[:a] + g + t[b:]

# =====================================================================================================================
# 5) Sangría de lblSvg_3.Text e imgFantasma_3.Image reducida a la mitad (no cambia ninguna fórmula).
# =====================================================================================================================


def compactar(t, control, prop):
    a = t.index(f"- {control}:\n")
    k = t.index(f" {prop}: |-\n", a) + len(f" {prop}: |-\n")
    base = len(t[k:t.index("\n", k)]) - len(t[k:t.index("\n", k)].lstrip(" "))
    fin = k
    while True:
        nl = t.index("\n", fin) + 1
        linea = t[nl:t.index("\n", nl)]
        if linea.strip() and len(linea) - len(linea.lstrip(" ")) < base:
            break
        fin = nl
    fin = t.index("\n", fin) + 1
    bloque = t[k:fin]
    # Ninguna cadena "..." puede abarcar dos líneas (si no, cambiaría su contenido).
    for ln in bloque.split("\n"):
        if ln.count('"') % 2:
            raise SystemExit(f"{control}.{prop}: comillas impares en una línea: {ln[:120]}")
    out = []
    for ln in bloque.split("\n"):
        if not ln.strip():
            out.append(ln)
            continue
        extra = len(ln) - len(ln.lstrip(" ")) - base
        out.append(" " * (base + extra // 2) + ln.lstrip(" "))
    return t[:k] + "\n".join(out) + t[fin:]


t = compactar(t, "lblSvg_3", "Text")
t = compactar(t, "imgFantasma_3", "Image")
t = compactar(t, "galSimbolos_3", "OnSelect")

# =====================================================================================================================
# Validación y salida
# =====================================================================================================================
_, ctr, prob = u.validar(t, "scrEditorImagenFinal_2")
errs = u.validar_esquema(u.cargar(t))
print(f"scrEditorImagenFinal_2: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
os.makedirs(OUT, exist_ok=True)
texto = t[t.index("Screens:"):]
open(f"{OUT}/scrEditorImagenFinal_2.pa.yaml", "w", encoding="utf-8", newline="\n").write(texto)
print(f"caracteres: publicada {largo_antes - (len(t) - len(texto))} -> nueva {len(texto)}; ok {OUT}")
