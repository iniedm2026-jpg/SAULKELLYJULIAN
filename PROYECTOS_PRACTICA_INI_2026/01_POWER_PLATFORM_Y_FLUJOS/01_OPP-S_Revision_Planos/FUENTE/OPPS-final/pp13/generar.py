# -*- coding: utf-8 -*-
"""PP-13 (26/11/2026) sobre la publicada 20261126T171441Z (PP-12). Solo cambia scrEditorImagenFinal_2:
1) «Otros símbolos» muestra también los 8 de siempre (con su miniatura de antes).
2) galSimbolos_3: el nombre ya no queda encima del ícono (y el ícono se ve más grande).
3) Zoom hasta 1200 % (antes 800 %).
4) «Editadas en esta sesión»: botón visible para borrar el registro guardado y seguir editando.
5) Sangría de btnCelda_3.OnSelect a la mitad (no cambia la fórmula; compensa el tamaño)."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T171441Z/Src/scrEditorImagenFinal_2.pa.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp13/borradores/scrEditorImagenFinal_2.pa.yaml"
NL = chr(10)

t = open(PUB, encoding="utf-8").read()
t = NL.join(l for l in t.split(NL) if not l.startswith("#")).lstrip(NL)


def rep(t, a, b, n=1):
    c = t.count(a)
    if c != n:
        raise SystemExit(f"se esperaban {n} y hay {c}: {a[:100]}")
    return t.replace(a, b)


def bloque(t, control):
    """(inicio, fin) del bloque YAML del control."""
    a = t.index(f"- {control}:" + NL)
    ind = a - t.rindex(NL, 0, a) - 1
    p = t.index(NL, a) + 1
    while p < len(t):
        fin = t.find(NL, p)
        fin = len(t) if fin < 0 else fin
        ln = t[p:fin]
        if ln.strip() and len(ln) - len(ln.lstrip(" ")) <= ind:
            break
        p = fin + 1
    return a, p


def en_control(t, control, viejo, nuevo):
    a, b = bloque(t, control)
    s = t[a:b]
    if s.count(viejo) != 1:
        raise SystemExit(f"{control}: se esperaba 1 y hay {s.count(viejo)}: {viejo[:100]}")
    return t[:a] + s.replace(viejo, nuevo) + t[b:]


P10 = " " * 42  # sangría de las propiedades de los controles de la plantilla de las galerías

# =====================================================================================================================
# 1) «Otros símbolos»: también los 8 de siempre (lector, contacto, ...), con su miniatura y su color de antes
#    (los de PP-11: colSimBase, con el color de la lista). Siguen saliendo de la lista OPPSsimbolos (los Inactivo no).
# =====================================================================================================================
t = rep(t, """los estándar y, en "Otros símbolos", los de scrSimbolos
        // (sin los 8 de siempre, reemplazados por los estándar; lo ya colocado con ellos se ve igual). colSimbolos: carpetas""",
        """los estándar y, en "Otros símbolos", los de scrSimbolos
        // (también los 8 de siempre, con su miniatura de antes). colSimbolos: carpetas""")
t = rep(t, """Filter(colSimLista, Estado <> "Inactivo" && !(Codigo in ["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"])),""",
        """Filter(colSimLista, Estado <> "Inactivo"),""")
t = rep(t, """"|sp" & sl.ID
                                )
                            },""", """"|sp" & sl.ID
                                ),
                                // Color: el de la lista; si no trae, el de antes de cada uno de los 8 de siempre.
                                zc: Coalesce(sl.Color, Switch(sl.Codigo, "contacto", "#22B14C", "camara", "#D13438", "camaraI", "#D13438", "teclado", "#0078D4", "sirena", "#8B2FC9", "presencia", "#FFFFFF", "biometrico", "#FF69B4", "#FFD700"))
                            },""")
t = rep(t, """                                Col: Coalesce(sl.Color, "#FFD700"),
                                Icono: With({ zf:""", """                                Col: zc,
                                // Los 8 de siempre con su miniatura de antes; los demás, con su forma.
                                Icono: With({ zt: "' stroke='#000000' stroke-width='2'/>", zq: "<rect x='7' y='7' width='30' height='30' fill='" & zc & "' stroke='#000000' stroke-width='2'/>" }, Switch(cd,
                                    "lector", zq, "contacto", zq,
                                    "biometrico", zq & "<text x='22' y='23' font-family='Segoe UI, Arial, sans-serif' font-size='20' font-weight='bold' fill='#000000' text-anchor='middle' dominant-baseline='central'>B</text>",
                                    "camara", "<polygon points='22,8 36,34 8,34' fill='" & zc & zt,
                                    "camaraI", "<circle cx='22' cy='22' r='13' fill='" & zc & zt,
                                    "teclado", "<circle cx='22' cy='22' r='13' fill='" & zc & zt,
                                    "sirena", "<polygon points='22,6 26,17 37,17 28,24 31,35 22,29 13,35 16,24 7,17 18,17' fill='" & zc & zt,
                                    "presencia", "<circle cx='22' cy='22' r='12' fill='none' stroke='" & zc & "' stroke-width='7'/><circle cx='22' cy='22' r='15' fill='none" & zt & "<circle cx='22' cy='22' r='8' fill='none" & zt,
                                With({ zf:""")
# Cierre del Switch y del With nuevos: después de la miniatura genérica (termina el registro de "Otros símbolos").
a = t.index("// Los 8 de siempre con su miniatura de antes")
fin_reg = t.index(NL + "                            }" + NL, a)
anterior = t.rindex(NL, 0, fin_reg)
linea = t[anterior + 1:fin_reg]
if linea.strip() != ")":
    raise SystemExit("cierre inesperado de la miniatura genérica: " + linea)
t = t[:fin_reg] + "))" + t[fin_reg:]

# =====================================================================================================================
# 2) galSimbolos_3: ícono de 46 px (antes 33) y el nombre siempre a su derecha. El nombre se corre con PaddingLeft
#    (no con X), así no queda encima del ícono aunque la X cambie.
# =====================================================================================================================
t = en_control(t, "imgSimIcono_3", P10 + "Width: =33" + NL, P10 + "Width: =Parent.TemplateHeight" + NL + P10 + "X: =4" + NL)
t = en_control(t, "lblSimNom_3", P10 + "PaddingLeft: =6" + NL, P10 + "PaddingLeft: =Parent.TemplateHeight + 12" + NL)
t = en_control(t, "lblSimNom_3", P10 + "Width: =Parent.TemplateWidth - 52" + NL, P10 + "Width: =Parent.TemplateWidth - 2" + NL)

# =====================================================================================================================
# 3) Zoom hasta 12x (herramienta 'Zoom (ver)' y botón +).
# =====================================================================================================================
t = rep(t, "gblRecH / Max(sy2 - sy1, 1)), 1), 8),", "gblRecH / Max(sy2 - sy1, 1)), 1), 12),")
t = rep(t, "DisplayMode: =If(IsBlank(gblBase64) || gblZoom >= 8, DisplayMode.Disabled, DisplayMode.Edit)",
        "DisplayMode: =If(IsBlank(gblBase64) || gblZoom >= 12, DisplayMode.Disabled, DisplayMode.Edit)")
t = rep(t, "z: Min(gblZoom * 1.5, 8),", "z: Min(gblZoom * 1.5, 12),")

# =====================================================================================================================
# 4) «Editadas en esta sesión»: papelera visible a la izquierda de cada registro. Borrarlo vuelve a habilitar
#    «Guardar edición» (las formas siguen en el lienzo). El nombre se corre con PaddingLeft para no quedar debajo.
# =====================================================================================================================
t = en_control(t, "icoQuitarEditada_3", P10 + """Height: =26
""" + P10 + """Icon: =Icon.Cancel
""" + P10 + """OnSelect: =Remove(colEditadas, ThisItem)
""" + P10 + """Tooltip: ="Quitar de la lista"
""" + P10 + """Width: =1
""" + P10 + """Y: =12
""", P10 + """Height: =30
""" + P10 + """Icon: =Icon.Trash
""" + P10 + """OnSelect: |-
""" + P10 + """  =Remove(colEditadas, ThisItem);
""" + P10 + """  Set(gblEstado, "Registro borrado. Puedes seguir editando y volver a guardar.")
""" + P10 + """Tooltip: ="Borrar este registro para seguir editando y volver a guardar"
""" + P10 + """Width: =Self.Height
""" + P10 + """X: =4
""" + P10 + """Y: =11
""")
t = en_control(t, "lblNombreEditada_3", P10 + "PaddingLeft: =6" + NL, P10 + "PaddingLeft: =40" + NL)
t = en_control(t, "lblNombreEditada_3", P10 + "Width: =Parent.TemplateWidth - 112" + NL, P10 + "Width: =Parent.TemplateWidth - 4" + NL)


# =====================================================================================================================
# 5) Sangría de btnCelda_3.OnSelect reducida a la mitad (mismo método que PP-12; no cambia ninguna fórmula).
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


t = compactar(t, "btnCelda_3", "OnSelect")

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
open(OUT, "w", encoding="utf-8", newline="").write(t)
b = t.encode("utf-8")
print("bytes", len(b), "chars", len(t))
