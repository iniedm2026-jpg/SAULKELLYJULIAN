# -*- coding: utf-8 -*-
"""PP-17 (30/11/2026), pantalla Símbolos (scrSimbolos), sobre la publicada 20261130T191559Z.
Grupos y símbolos oficiales desde esta pantalla (el editor ya no se vuelve a pegar):
- Pestañas en la lista de la izquierda: «Grupos y símbolos oficiales» (árbol: grupos, con sus símbolos) y «Otros
  símbolos (genéricos)» (la lista de siempre, sin cambios salvo dejar fuera las filas de grupos y oficiales).
- «Nuevo grupo»: nombre, orden y estado. Los 3 grupos estándar (Control de acceso, Alarma, Video) no se renombran;
  solo reciben símbolos nuevos.
- «Nuevo símbolo oficial (SVG)»: nombre, grupo, archivo .svg (o su código pegado), gira sí/no, orden y estado; se
  convierte a la plantilla de los 22 estándar (blanco y negro, halo, grosor del editor) con vista previa a 2-64 px y
  como se verá en el panel del editor. Cambiar el dibujo crea una versión nueva (código nuevo) y la anterior queda
  "Reemplazado": lo ya colocado no cambia.
- Lista OPPSsimbolos: columnas nuevas Clase ("Grupo"/"Oficial"), Grupo (clave: nombre estándar o "g<ID>"), Dibujo
  (plantilla) y Gira ("Sí"/"No"). Los símbolos genéricos de siempre no cambian."""
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/pp17/pub_simbolos.yaml"
ED = "D:/ClaudeTemp/OPPS-final/pp17/pub_editor.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp17/borradores/scrSimbolos.pa.yaml"
NL = chr(10)
t = open(PUB, encoding="utf-8").read()
ctr_antes = {c[0] for c in u.validar(t, "scrSimbolos")[1]}


def rep(t, a, b, n=1):
    c = t.count(a)
    if c != n:
        raise SystemExit(f"se esperaban {n} y hay {c}: {a[:120]}")
    return t.replace(a, b)


def bloque(t, control):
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


def sangrar(texto, n):
    return NL.join((" " * n + l) if l.strip() else l for l in texto.strip(NL).split(NL)) + NL


def compacto(f):
    """Sangría interna a la mitad (no cambia la fórmula)."""
    out = []
    for ln in f.split(NL):
        s = ln.lstrip(" ")
        out.append(" " * ((len(ln) - len(s)) // 2) + s)
    return NL.join(out)


def prop(nombre, f):
    f = f.strip(NL)
    if NL in f or ": " in f or " #" in f or len(f) > 90:
        return f"{nombre}: |-" + NL + sangrar("=" + f, 2)
    return f"{nombre}: ={f}" + NL


def ctl(nombre, control, props, hijos=None, variant=None, layout=None):
    s = f"- {nombre}:" + NL + f"    Control: {control}" + NL
    if variant:
        s += f"    Variant: {variant}" + NL
    if layout:
        s += f"    Layout: {layout}" + NL
    s += "    Properties:" + NL
    for k in sorted(props):
        s += sangrar(prop(k, props[k]), 6)
    if hijos:
        s += "    Children:" + NL
        for h in hijos:
            s += sangrar(h, 6)
    return s


AZUL = "RGBA(0, 62, 108, 1)"
FUENTE = "Font.'Segoe UI'"


def etiqueta(nombre, texto, **p):
    d = {"Text": texto, "Font": FUENTE, "Color": "RGBA(50, 49, 48, 1)", "Size": "11"}
    d.update(p)
    return ctl(nombre, "Label@2.5.1", d)


def boton(nombre, texto, onselect, ancho=170, primario=False, **p):
    d = {"Text": texto, "OnSelect": onselect, "Font": FUENTE, "Size": "11", "Height": "38", "Width": str(ancho),
         "BorderColor": AZUL, "RadiusBottomLeft": "6", "RadiusBottomRight": "6", "RadiusTopLeft": "6", "RadiusTopRight": "6"}
    if primario:
        d.update({"Fill": AZUL, "Color": "RGBA(255, 255, 255, 1)", "HoverFill": "RGBA(16, 110, 190, 1)", "PressedFill": "RGBA(16, 110, 190, 1)",
                  "DisabledFill": "RGBA(0, 62, 108, 0.5)", "DisabledColor": "RGBA(255, 255, 255, 1)"})
    else:
        d.update({"Fill": "RGBA(255, 255, 255, 1)", "Color": AZUL, "HoverFill": AZUL, "HoverColor": "RGBA(255, 255, 255, 1)",
                  "PressedFill": "RGBA(16, 110, 190, 1)", "BorderThickness": "1"})
    d.update(p)
    return ctl(nombre, "Classic/Button@2.2.0", d)


def interruptor(nombre, texto, var, valor, ancho=110):
    sel = var if valor else "!" + var
    return boton(nombre, texto, f"Set({var}, {'true' if valor else 'false'})", ancho,
                 Fill=f"If({sel}, {AZUL}, RGBA(255, 255, 255, 1))", Color=f"If({sel}, RGBA(255, 255, 255, 1), {AZUL})")


def fila(nombre, hijos, alto=46, **p):
    d = {"FillPortions": "0", "Height": str(alto), "LayoutAlignItems": "LayoutAlignItems.Center",
         "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "8"}
    d.update(p)
    return ctl(nombre, "GroupContainer@1.5.0", d, hijos, variant="AutoLayout")


def texto_entrada(nombre, default, **p):
    d = {"Default": default, "Font": FUENTE, "Size": "12", "Height": "36", "BorderColor": "RGBA(200, 200, 200, 1)"}
    d.update(p)
    return ctl(nombre, "Classic/TextInput@2.3.2", d)


# ---------------------------------------------------------------------------------------------------------------------
# Fórmulas compartidas
# ---------------------------------------------------------------------------------------------------------------------
# Los 22 estándar (los mismos del editor) para mostrarlos en el árbol con sus grupos.
ed = open(ED, encoding="utf-8").read()
i = ed.index("        ClearCollect(\n            colSimEst,\n")
j = ed.index("        );\n", i) + len("        );\n")
EST = NL.join(l[8:] for l in ed[i:j].rstrip(NL).split(NL)).replace("colSimEst,", "colSimEstS,", 1)

ARBOL = """// Grupos (los 3 estándar y los creados aquí) y el árbol de la izquierda: grupos y, dentro, sus símbolos (estándar y
// oficiales de la lista; los "Reemplazado" son versiones anteriores: no se muestran).
ClearCollect(
    colSimGruposS,
    Table(
        { Clave: "Control de acceso", Nom: "Control de acceso", Std: true, Id: 0, Ord: 1, OrdenL: 0, Activo: true },
        { Clave: "Alarma", Nom: "Alarma", Std: true, Id: 0, Ord: 2, OrdenL: 0, Activo: true },
        { Clave: "Video", Nom: "Video", Std: true, Id: 0, Ord: 3, OrdenL: 0, Activo: true }
    ),
    With(
        { zg: SortByColumns(Filter(colSimLista, Clase = "Grupo"), "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending) },
        ForAll(
            Sequence(CountRows(zg)) As i,
            With(
                { g: Index(zg, i.Value) },
                { Clave: "g" & g.ID, Nom: g.Title, Std: false, Id: g.ID, Ord: 3 + i.Value, OrdenL: g.Orden, Activo: g.Estado <> "Inactivo" }
            )
        )
    )
);
ClearCollect(
    colSimArbol,
    ForAll(colSimGruposS As g, { T: "G", Clave: g.Clave, Nom: g.Nom, Std: g.Std, Id: g.Id, Activo: g.Activo, OrdenL: g.OrdenL, Ord: g.Ord * 1000, Dib: "" }),
    ForAll(
        Sequence(CountRows(colSimEstS)) As i,
        With(
            { s: Index(colSimEstS, i.Value) },
            { T: "E", Clave: s.Cat, Nom: s.Nom, Std: true, Id: 0, Activo: true, OrdenL: 0, Ord: LookUp(colSimGruposS, Clave = s.Cat).Ord * 1000 + i.Value, Dib: s.Dib }
        )
    ),
    With(
        { zo: SortByColumns(Filter(colSimLista, Clase = "Oficial" && Estado <> "Reemplazado"), "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending) },
        ForAll(
            Sequence(CountRows(zo)) As i,
            With(
                { o: Index(zo, i.Value) },
                {
                    T: "O",
                    Clave: o.Grupo,
                    Nom: o.Title,
                    Std: false,
                    Id: o.ID,
                    Activo: o.Estado <> "Inactivo",
                    OrdenL: o.Orden,
                    Ord: Coalesce(LookUp(colSimGruposS, Clave = o.Grupo).Ord, 999) * 1000 + 100 + i.Value,
                    Dib: o.Dibujo
                }
            )
        )
    )
)"""


def dibujo(zd, s, x, y):
    """Símbolo con su plantilla, como lo dibuja el editor (halo blanco y tinta negra; grosor según el tamaño)."""
    return f"""With(
    {{ zm: {s} }},
    With(
        {{ zp: Max(Min(1, zm * 8 / 100), Round(zm / 25, 0)), zn: Max(Min(1, zm * 5 / 100), Round(zm / 25, 0)) }},
        With(
            {{ zq: 100 / (zm - zp) }},
            With(
                {{ zw: zp * zq, zv: zn * zq, zu: 2 * Max(Min(1, zm / 4), zm * 3 / 100) * zq }},
                Concatenate(
                    "<g transform='translate(", Text(Round({x} - zm / 2, 0) + zm / 2, "0.0", "en-US"), ",", Text(Round({y} - zm / 2, 0) + zm / 2, "0.0", "en-US"),
                    ") scale(", Text((zm - zp) / 100, "0.0000", "en-US"), ")' stroke-linejoin='round' stroke-linecap='round' font-family='Segoe UI, Arial, sans-serif' text-anchor='middle'>",
                    "<g fill='#FFFFFF' stroke='#FFFFFF' stroke-width='", Text(zw + zu, "0.0", "en-US"), "'>",
                    Substitute(Substitute(Substitute({zd}, "{{k}}", "#FFFFFF"), "{{t}}", Text(zu, "0.0", "en-US")), "{{n}}", Text(zv + zu, "0.0", "en-US")), "</g>",
                    "<g fill='#FFFFFF' stroke='#000000' stroke-width='", Text(zw, "0.0", "en-US"), "'>",
                    Substitute(Substitute(Substitute({zd}, "{{k}}", "#000000"), "{{t}}", "0"), "{{n}}", Text(zv, "0.0", "en-US")), "</g></g>"
                )
            )
        )
    )
)"""


def icono44(zd):
    return ('"data:image/svg+xml;utf8," & EncodeUrl(Concatenate("<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'44\' height=\'44\' viewBox=\'0 0 44 44\'>", '
            + NL + dibujo(zd, 28, 22, 22) + "," + NL + '"</svg>"))')


OFI_VACIO = """Set(gblOfiEdId, 0);
Set(gblOfiNomEd, "");
Set(gblOfiGira, false);
Set(gblOfiOrdenEd, Coalesce(Max(Filter(colSimLista, Clase = "Oficial" && Grupo = gblOfiGrupo), Orden), 0) + 1);
Set(gblOfiActivoEd, true);
Set(gblOfiDib, "");
Set(gblOfiDibAnt, "");
Set(gblOfiSvgTexto, "");
Set(gblOfiSvgConvertido, "");
Set(gblOfiRes, "");
Set(gblOfiMsg, "");
Set(gblOfiMsgError, false);
Reset(txtOfiNombre);
Reset(txtOfiSvg);
Reset(txtOfiOrden);
ResetForm(frmOfiArchivo);
Set(gblSimModo, "oficial");
Set(gblSimTab, "oficiales")"""

GRP_CARGAR = """Set(gblGrpNomEd, ThisItem.Nom);
Set(gblGrpOrdenEd, ThisItem.OrdenL);
Set(gblGrpActivoEd, ThisItem.Activo);
Set(gblGrpMsg, "");
Set(gblGrpMsgError, false);
Reset(txtGrpNombre);
Reset(txtGrpOrden);
Set(gblSimModo, "grupo")"""

CONV = compacto(open("D:/ClaudeTemp/OPPS-final/pp17/pfx/convertir.pfx", encoding="utf-8").read()).replace("ZSVG", "txtOfiSvg.Text")
assert "ZSVG" not in CONV
B64 = compacto(open("D:/ClaudeTemp/OPPS-final/pp17/pfx/base64.pfx", encoding="utf-8").read()).replace(
    "ZURI", "IfError(JSON(imgOfiArchivo.Image, JSONFormat.IncludeBinaryData), \"\")", 1)
assert "ZURI" not in B64

# =====================================================================================================================
# 1) OnVisible: estado de la pantalla, los 22 estándar y el árbol.
# =====================================================================================================================
t = rep(t, """            Reset(txtSimOrden)
        )
    Children:""", """            Reset(txtSimOrden)
        );
""" + sangrar("""// PP-17: grupos y símbolos oficiales. Empieza como siempre (otros símbolos y el formulario de símbolo genérico).
Set(gblSimModo, "generico");
Set(gblSimTab, "otros");
Set(gblSimArbolAbiertas, "|");
Set(gblOfiGuardando, false);
Set(gblGrpGuardando, false);
Set(gblOfiLeerArch, false);
""" + EST + NL + ARBOL, 8) + """    Children:""")

# =====================================================================================================================
# 2) Barra: resumen, «Cargar los 8» solo sin genéricos, «Nuevo símbolo» abre el genérico; botones nuevos.
# =====================================================================================================================
t = en_control(t, "lblResumenSim", """="Símbolos activos: " & CountRows(Filter(colSimLista, Estado <> "Inactivo")) &
                          "   |   Inactivos: " & CountRows(Filter(colSimLista, Estado = "Inactivo")) &
                          "   |   Los cambios se ven la próxima vez que se abre el editor.\"""",
               """="Grupos: " & (3 + CountRows(Filter(colSimLista, Clase = "Grupo" && Estado <> "Inactivo"))) &
                          "   |   Oficiales: " & (CountRows(colSimEstS) + CountRows(Filter(colSimLista, Clase = "Oficial" && Estado = "Activo"))) &
                          "   |   Otros símbolos activos: " & CountRows(Filter(colSimLista, !(Clase in ["Grupo", "Oficial"]) && Estado <> "Inactivo")) &
                          "   |   Los cambios se ven la próxima vez que se abre el editor.\"""")
t = en_control(t, "btnSimCargarBase", """                          IsEmpty(colSimLista)""",
               """                          IsEmpty(Filter(colSimLista, !(Clase in ["Grupo", "Oficial"])))""")
t = en_control(t, "btnNuevoSim", """                          =Set(gblSimEdId, 0);""",
               """                          =Set(gblSimModo, "generico");
                          Set(gblSimTab, "otros");
                          Set(gblSimEdId, 0);""")
BARRA = [
    boton("btnNuevoGrupoSim", '"Nuevo grupo"', """Set(gblGrpEdId, 0);
Set(gblGrpClave, "");
Set(gblGrpEstandar, false);
Set(gblGrpNomEd, "");
Set(gblGrpOrdenEd, Coalesce(Max(Filter(colSimLista, Clase = "Grupo"), Orden), 0) + 1);
Set(gblGrpActivoEd, true);
Set(gblGrpMsg, "");
Set(gblGrpMsgError, false);
Reset(txtGrpNombre);
Reset(txtGrpOrden);
Set(gblSimModo, "grupo");
Set(gblSimTab, "oficiales")""", 140, Fill="RGBA(255, 255, 255, 1)"),
    boton("btnNuevoOficialSim", '"Nuevo símbolo oficial (SVG)"', OFI_VACIO, 230, primario=True),
]
a, b = bloque(t, "btnNuevoSim")
t = t[:b] + "".join(sangrar(x, 18) for x in BARRA) + t[b:]

# =====================================================================================================================
# 3) Lista de la izquierda: pestañas, la lista de siempre (solo genéricos) y el árbol de grupos.
# =====================================================================================================================
PESTANAS = fila("ctnTabsSim", [
    boton("btnTabOficialesSim", '"Grupos y símbolos oficiales"', 'Set(gblSimTab, "oficiales")', 210, Size="10",
          Fill=f'If(gblSimTab = "oficiales", {AZUL}, RGBA(255, 255, 255, 1))', Color=f'If(gblSimTab = "oficiales", RGBA(255, 255, 255, 1), {AZUL})',
          FillPortions="1"),
    boton("btnTabOtrosSim", '"Otros símbolos (genéricos)"', 'Set(gblSimTab, "otros")', 190, Size="10",
          Fill=f'If(gblSimTab <> "oficiales", {AZUL}, RGBA(255, 255, 255, 1))', Color=f'If(gblSimTab <> "oficiales", RGBA(255, 255, 255, 1), {AZUL})',
          FillPortions="1"),
], 44)
a, b = bloque(t, "lblSimListaTit")
t = t[:a] + PESTANAS.replace(NL, NL + " " * 24).rstrip(" ") + " " * 24 + t[a:]
t = en_control(t, "lblSimListaTit", """Text: ="Símbolos (en el orden del editor)\"""",
               """Text: =If(gblSimTab = "oficiales", "Grupos y sus símbolos (en el orden del editor)", "Otros símbolos (en el orden del editor)")""")
t = en_control(t, "galSimLista", """                                SortByColumns(colSimLista, "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending)""",
               """                                SortByColumns(Filter(colSimLista, !(Clase in ["Grupo", "Oficial"])), "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending)""")
t = en_control(t, "galSimLista", """                                =Set(gblSimEdId, ThisItem.ID);""",
               """                                =Set(gblSimModo, "generico");
                                Set(gblSimEdId, ThisItem.ID);""")
t = en_control(t, "galSimLista", "                              TemplateSize: =58" + NL,
               "                              TemplateSize: =58" + NL + "                              Visible: =gblSimTab <> \"oficiales\"" + NL)

ARBOL_GAL = ctl("galSimArbol", "Gallery@2.15.0", {
    "Items": """// Grupos y, si el grupo está abierto, sus símbolos (estándar y oficiales).
SortByColumns(Filter(colSimArbol, T = "G" || ("|" & Clave & "|") in gblSimArbolAbiertas), "Ord", SortOrder.Ascending)""",
    "OnSelect": """Switch(
    ThisItem.T,
    "G",
    // Grupo: se abre o se cierra, y se muestra a la derecha.
    Set(
        gblSimArbolAbiertas,
        If(
            ("|" & ThisItem.Clave & "|") in gblSimArbolAbiertas,
            Substitute(gblSimArbolAbiertas, "|" & ThisItem.Clave & "|", "|"),
            gblSimArbolAbiertas & ThisItem.Clave & "|"
        )
    );
    Set(gblGrpClave, ThisItem.Clave);
    Set(gblGrpEstandar, ThisItem.Std);
    Set(gblGrpEdId, ThisItem.Id);
""" + GRP_CARGAR + """,
    "O",
    // Símbolo oficial de la lista: se edita a la derecha (nombre, grupo, gira, orden, estado o dibujo nuevo).
    With(
        { o: LookUp(colSimLista, ID = ThisItem.Id) },
        Set(gblOfiEdId, o.ID);
        Set(gblOfiNomEd, o.Title);
        Set(gblOfiGrupo, o.Grupo);
        Set(gblOfiGira, o.Gira = "Sí");
        Set(gblOfiOrdenEd, o.Orden);
        Set(gblOfiActivoEd, o.Estado <> "Inactivo");
        Set(gblOfiDib, o.Dibujo);
        Set(gblOfiDibAnt, o.Dibujo)
    );
    Set(gblOfiSvgTexto, "");
    Set(gblOfiSvgConvertido, "");
    Set(gblOfiRes, "");
    Set(gblOfiMsg, "");
    Set(gblOfiMsgError, false);
    Reset(txtOfiNombre);
    Reset(txtOfiSvg);
    Reset(txtOfiOrden);
    ResetForm(frmOfiArchivo);
    Set(gblSimModo, "oficial"),
    Notify("Es uno de los símbolos estándar del editor: no se modifica.", NotificationType.Information)
)""",
    "TemplateFill": """If(
    (ThisItem.T = "G" && gblSimModo = "grupo" && ThisItem.Clave = gblGrpClave) ||
    (ThisItem.T = "O" && gblSimModo = "oficial" && ThisItem.Id = gblOfiEdId),
    RGBA(205, 228, 245, 1),
    ThisItem.T = "G",
    RGBA(232, 239, 246, 1),
    RGBA(255, 255, 255, 1)
)""",
    "TemplateSize": "50",
    "TemplatePadding": "2",
    "Visible": 'gblSimTab = "oficiales"',
}, [
    # Las medidas de la plantilla van con fórmula y la separación con PaddingLeft (Studio suele cambiar X al pegar).
    ctl("imgSimArbolIcono", "Image@2.2.3", {
        "Image": "If(ThisItem.T = \"G\" || IsBlank(ThisItem.Dib), \"\", " + icono44("ThisItem.Dib") + ")",
        "Height": "Parent.TemplateHeight",
        "Width": "Min(Parent.TemplateHeight, Parent.TemplateWidth - 4)",
        "X": "1",
        "OnSelect": "Select(Parent)",
        "Visible": 'ThisItem.T <> "G"',
    }),
    ctl("lblSimArbolNom", "Label@2.5.1", {
        "Text": """If(
    ThisItem.T = "G",
    If(("|" & ThisItem.Clave & "|") in gblSimArbolAbiertas, "▼   ", "▶   ") & ThisItem.Nom & " (" &
    CountRows(Filter(colSimArbol, T <> "G" && Clave = ThisItem.Clave)) & ")" &
    If(ThisItem.Std, "   · estándar", "") & If(ThisItem.Activo, "", "   · inactivo"),
    ThisItem.Nom
)""",
        "Font": FUENTE,
        "FontWeight": 'If(ThisItem.T = "G", FontWeight.Semibold, FontWeight.Normal)',
        "Size": 'If(ThisItem.T = "G", 11, 10)',
        "Color": f'If(ThisItem.Activo, If(ThisItem.T = "G", {AZUL}, RGBA(50, 49, 48, 1)), RGBA(150, 148, 146, 1))',
        "Height": 'If(ThisItem.T = "G", Parent.TemplateHeight, 26)',
        "Width": "Parent.TemplateWidth - 2",
        "PaddingLeft": 'If(ThisItem.T = "G", 10, Parent.TemplateHeight + 12)',
        "X": "1",
        "Y": 'If(ThisItem.T = "G", 0, 3)',
        "OnSelect": "Select(Parent)",
    }),
    ctl("lblSimArbolDet", "Label@2.5.1", {
        "Text": """If(
    ThisItem.T = "E",
    "Estándar del editor (no se modifica)",
    If(ThisItem.Activo, "Activo", "Inactivo (no aparece en el editor)") & "   ·   Orden " & ThisItem.OrdenL
)""",
        "Font": FUENTE,
        "Size": "9",
        "Color": "RGBA(96, 94, 92, 1)",
        "Height": "20",
        "Width": "Parent.TemplateWidth - 2",
        "PaddingLeft": "Parent.TemplateHeight + 12",
        "X": "1",
        "Y": "27",
        "OnSelect": "Select(Parent)",
        "Visible": 'ThisItem.T <> "G"',
    }),
], variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")
a, b = bloque(t, "galSimLista")
t = t[:b] + sangrar(ARBOL_GAL, 24) + t[b:]

# =====================================================================================================================
# Paleta: cuadros de color con Y explícita (sin Y, Studio les dejó Height = 1 al pegar).
t = en_control(t, "rctSimColor", "                                          X: =3" + NL,
               "                                          X: =3" + NL + "                                          Y: =(Parent.TemplateHeight - Self.Height) / 2" + NL)

# 4) Panel derecho: el formulario de siempre (genérico) o el de grupo o el de símbolo oficial.
# =====================================================================================================================
t = en_control(t, "ctnFormSim", "                        PaddingTop: =10" + NL,
               "                        PaddingTop: =10" + NL + "                        Visible: =!(gblSimModo in [\"grupo\", \"oficial\"])" + NL)

ESTADO_AYUDA = '"Inactivo: no aparece en el editor, pero las imágenes que ya lo tienen se siguen viendo igual."'
REFRESCO = "ClearCollect(colSimLista, OPPSsimbolos);" + NL + ARBOL

FORM_GRUPO = ctl("ctnFormGrupoSim", "GroupContainer@1.5.0", {
    "Fill": "RGBA(255, 255, 255, 1)", "FillPortions": "2", "LayoutAlignItems": "LayoutAlignItems.Stretch",
    "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "8", "LayoutOverflowY": "LayoutOverflow.Scroll",
    "PaddingBottom": "12", "PaddingLeft": "14", "PaddingRight": "14", "PaddingTop": "10", "Visible": 'gblSimModo = "grupo"',
}, variant="AutoLayout", hijos=[
    etiqueta("lblGrpTit", 'If(gblGrpEstandar, "Grupo estándar: " & gblGrpNomEd, gblGrpEdId = 0, "Nuevo grupo", "Grupo: " & gblGrpNomEd)',
             Height="32", Size="15", FontWeight="FontWeight.Semibold", Color=AZUL),
    etiqueta("lblGrpAyuda", """If(
    gblGrpEstandar,
    "Es uno de los 3 grupos estándar del editor: no se puede renombrar. Puede agregarle símbolos oficiales nuevos, que aparecen al final del grupo en el editor.",
    "El grupo aparece en el panel de símbolos del editor como una carpeta, después de Video y en el orden indicado. Solo se ve en el editor si tiene al menos un símbolo activo. Los símbolos guardan el grupo por su número: cambiarle el nombre no afecta lo ya colocado."
)""", Height="54", Size="10"),
    fila("ctnFilaGrpNombre", [
        etiqueta("lblGrpNombreTit", '"Nombre del grupo"', Height="38", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL, Width="150"),
        texto_entrada("txtGrpNombre", "gblGrpNomEd", FillPortions="1", MaxLength="60", HintText='"Ej.: Sistema de alarma contra incendio"',
                      DisplayMode="If(gblGrpEstandar, DisplayMode.View, DisplayMode.Edit)"),
    ]),
    fila("ctnFilaGrpOrden", [
        etiqueta("lblGrpOrdenTit", '"Orden"', Height="38", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL, Width="70"),
        texto_entrada("txtGrpOrden", 'If(IsBlank(gblGrpOrdenEd), "", Text(gblGrpOrdenEd))', Format="TextFormat.Number", HintText='"1, 2, 3..."', Width="90"),
        interruptor("btnGrpActivo", '"Activo"', "gblGrpActivoEd", True),
        interruptor("btnGrpInactivo", '"Inactivo"', "gblGrpActivoEd", False),
        etiqueta("lblGrpActivoAyuda", '"Inactivo: el grupo y sus símbolos no aparecen en el editor; lo ya colocado se sigue viendo igual."',
                 Height="38", Size="10", FillPortions="1", Color="RGBA(96, 94, 92, 1)"),
    ], Visible="!gblGrpEstandar"),
    etiqueta("lblGrpMsg", "gblGrpMsg", Height="40", Size="11", Visible="!IsBlank(gblGrpMsg)",
             Color="If(gblGrpMsgError, RGBA(168, 0, 0, 1), RGBA(16, 124, 16, 1))", FontWeight="FontWeight.Semibold"),
    fila("ctnFilaGrpBotones", [
        boton("btnGrpGuardar", 'If(gblGrpEdId = 0, "Crear grupo", "Guardar cambios")', """With(
    { nom: Trim(txtGrpNombre.Text), ord: IfError(Value(txtGrpOrden.Text), 0) },
    If(
        IsBlank(nom),
        Set(gblGrpMsgError, true);
        Set(gblGrpMsg, "Escriba el nombre del grupo."),
        "|" in nom,
        Set(gblGrpMsgError, true);
        Set(gblGrpMsg, "El nombre no puede llevar el carácter |."),
        Lower(nom) in ["control de acceso", "alarma", "video", "otros símbolos", "otros simbolos"] ||
        !IsBlank(LookUp(colSimLista, Clase = "Grupo" && Lower(Trim(Title)) = Lower(nom) && ID <> gblGrpEdId)),
        Set(gblGrpMsgError, true);
        Set(gblGrpMsg, "Ya existe un grupo con ese nombre. Use otro nombre."),
        Set(gblGrpGuardando, true);
        IfError(
            With(
                {
                    r: Patch(
                        OPPSsimbolos,
                        If(gblGrpEdId = 0, Defaults(OPPSsimbolos), LookUp(OPPSsimbolos, ID = gblGrpEdId)),
                        { Title: nom, Clase: "Grupo", Orden: ord, Estado: If(gblGrpActivoEd, "Activo", "Inactivo") }
                    )
                },
                Set(gblGrpEdId, r.ID);
                Set(gblGrpClave, "g" & r.ID)
            );
""" + REFRESCO + """;
            Set(gblGrpNomEd, nom);
            Set(gblGrpOrdenEd, ord);
            Set(gblSimArbolAbiertas, gblSimArbolAbiertas & gblGrpClave & "|");
            Set(gblGrpMsgError, false);
            Set(gblGrpMsg, "Grupo guardado: " & nom & ". Ahora puede agregarle símbolos oficiales."),
            Set(gblGrpMsgError, true);
            Set(gblGrpMsg, "No se pudo guardar en la lista OPPSsimbolos: " & FirstError.Message)
        );
        Set(gblGrpGuardando, false)
    )
)""", 170, primario=True, Visible="!gblGrpEstandar", DisplayMode="If(gblGrpGuardando, DisplayMode.Disabled, DisplayMode.Edit)"),
        boton("btnGrpAgregar", '"Agregar símbolo oficial a este grupo"', """Set(gblOfiGrupo, gblGrpClave);
Set(gblSimArbolAbiertas, If(("|" & gblGrpClave & "|") in gblSimArbolAbiertas, gblSimArbolAbiertas, gblSimArbolAbiertas & gblGrpClave & "|"));
""" + OFI_VACIO, 270, Visible="gblGrpEstandar || gblGrpEdId > 0"),
    ], 50),
])

FORM_ARCHIVO = ctl("frmOfiArchivo", "Form@2.4.4", {
    # Solo para elegir el archivo (no se envía): el mismo control de adjuntos que usa INI al crear la planta.
    "BorderColor": "RGBA(245, 245, 245, 1)", "DataSource": "OPPSproyectos", "DefaultMode": "FormMode.New", "FillPortions": "1", "Height": "110",
}, [ctl("AdjOfiArch_DataCard", "TypedDataCard@1.0.7", {
    "BorderColor": "RGBA(245, 245, 245, 1)", "DataField": '"{Attachments}"', "Default": "ThisItem.Attachments",
    "DisplayName": "DataSourceInfo([@OPPSproyectos],DataSourceInfo.DisplayName,Attachments)", "Fill": "RGBA(255, 255, 255, 1)",
    "Required": "false", "Update": "DataCardValueOfiArch.Attachments", "Width": "Parent.Width", "X": "0", "Y": "0",
}, [
    ctl("DataCardKeyOfiArch", "Label@2.5.1", {"Text": '" Archivo .svg"', "Font": FUENTE, "FontWeight": "FontWeight.Semibold",
                                              "Height": "24", "Width": "Parent.Width - 60", "Wrap": "false", "Y": "2"}).replace("    Control:", "    Control:", 1),
    ctl("DataCardValueOfiArch", "Attachments@2.3.0", {
        "AddAttachmentText": '"Elegir el archivo .svg"', "BorderColor": "If(IsBlank(Parent.Error), Parent.BorderColor, Color.Red)",
        "BorderStyle": "BorderStyle.None", "Color": "RGBA(50, 49, 48, 1)", "DisplayMode": "Parent.DisplayMode", "Fill": "RGBA(245, 245, 245, 1)",
        "Font": FUENTE, "Height": "70", "ItemColor": "RGBA(0, 0, 0, 1)", "ItemFill": "RGBA(0, 120, 212, 1)", "Items": "Parent.Default",
        "MaxAttachmentSize": "5", "MaxAttachments": "1", "MaxAttachmentsText": '"Quite el archivo para elegir otro."',
        "NoAttachmentsColor": "RGBA(161, 159, 157, 1)", "NoAttachmentsText": '"Ningún archivo elegido."',
        "OnAddFile": "Set(gblOfiLeerArch, false);\nSet(gblOfiLeerArch, true)", "OnRemoveFile": "Set(gblOfiLeerArch, false)",
        "PaddingBottom": "4", "PaddingLeft": "5", "PaddingRight": "5", "PaddingTop": "4", "Tooltip": "Parent.DisplayName",
        "Width": "Parent.Width", "Y": "DataCardKeyOfiArch.Y + DataCardKeyOfiArch.Height + 4",
    }),
    ctl("ErrorMessageOfiArch", "Label@2.5.1", {"AutoHeight": "true", "Color": "RGBA(168, 0, 0, 1)", "Font": FUENTE, "Height": "10",
                                               "Live": "Live.Assertive", "PaddingBottom": "0", "PaddingLeft": "0", "PaddingRight": "0", "PaddingTop": "0",
                                               "Text": "Parent.Error", "Visible": "Parent.DisplayMode=DisplayMode.Edit", "Width": "Parent.Width - 60", "X": "30",
                                               "Y": "DataCardValueOfiArch.Y + DataCardValueOfiArch.Height"}),
    ctl("StarVisibleOfiArch", "Label@2.5.1", {"Align": "Align.Center", "Font": FUENTE, "Height": "DataCardKeyOfiArch.Height", "Text": '"*"',
                                              "Visible": "And(Parent.Required, Parent.DisplayMode=DisplayMode.Edit)", "Width": "30", "Wrap": "false",
                                              "Y": "DataCardKeyOfiArch.Y"}),
], variant="ClassicAttachmentsEdit")], variant="Classic", layout="Vertical")
for k in ("DataCardKeyOfiArch", "DataCardValueOfiArch", "ErrorMessageOfiArch", "StarVisibleOfiArch"):
    clave = {"DataCardKeyOfiArch": "FieldName", "DataCardValueOfiArch": "FieldValue", "ErrorMessageOfiArch": "ErrorMessage",
             "StarVisibleOfiArch": "FieldRequired"}[k]
    FORM_ARCHIVO = re.sub(r"(- " + k + r":\n(\s+)Control: [^\n]+\n)", lambda m: m.group(1) + m.group(2) + "MetadataKey: " + clave + "\n", FORM_ARCHIVO, count=1)

PREVIA = ('"data:image/svg+xml;utf8," & EncodeUrl(Concatenate(' + NL +
          """"<svg xmlns='http://www.w3.org/2000/svg' width='600' height='132' viewBox='0 0 600 132'><rect width='600' height='132' fill='#FFFFFF'/>",""" + NL +
          """"<path d='M0 66H600M118 0V132M270 0V132M330 0V132M470 0V132' stroke='#000000' stroke-width='1'/><path d='M0 8L600 124' stroke='#000000' stroke-width='2'/>",""" + NL +
          "Concat(" + NL + "Table({ s: 2, x: 30 }, { s: 4, x: 62 }, { s: 8, x: 100 }, { s: 16, x: 160 }, { s: 32, x: 230 }, { s: 64, x: 400 }) As zz," + NL +
          "Concatenate(" + NL + dibujo("gblOfiDib", "zz.s", "zz.x", "66") + "," + NL +
          """"<text x='", zz.x, "' y='128' font-family='Segoe UI, Arial, sans-serif' font-size='11' text-anchor='middle' fill='#605E5C' stroke='#FFFFFF' stroke-width='3' paint-order='stroke'>", zz.s, " px</text>")""" + NL +
          ")," + NL + '"</svg>"))')

FORM_OFI = ctl("ctnFormOfiSim", "GroupContainer@1.5.0", {
    "Fill": "RGBA(255, 255, 255, 1)", "FillPortions": "2", "LayoutAlignItems": "LayoutAlignItems.Stretch",
    "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "8", "LayoutOverflowY": "LayoutOverflow.Scroll",
    "PaddingBottom": "12", "PaddingLeft": "14", "PaddingRight": "14", "PaddingTop": "10", "Visible": 'gblSimModo = "oficial"',
}, variant="AutoLayout", hijos=[
    etiqueta("lblOfiTit", 'If(gblOfiEdId = 0, "Nuevo símbolo oficial", "Editar: " & gblOfiNomEd)', Height="32", Size="15",
             FontWeight="FontWeight.Semibold", Color=AZUL),
    etiqueta("lblOfiAyuda", """"Cargue el archivo .svg del símbolo (o pegue su código). Se ajusta solo, igual que los símbolos estándar: queda en blanco y negro, con el grosor y el halo blanco del editor, y se ve desde 2 px. Para que se convierta bien, el dibujo debe estar en negro sobre blanco, sin imágenes incrustadas, y exportado como «SVG simple» (Inkscape) o con «atributos de presentación» (Illustrator).\"""",
             Height="66", Size="10"),
    fila("ctnFilaOfiNombre", [
        etiqueta("lblOfiNombreTit", '"Nombre (leyenda)"', Height="38", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL, Width="150"),
        texto_entrada("txtOfiNombre", "gblOfiNomEd", FillPortions="1", MaxLength="60", HintText='"Ej.: Detector de humo"'),
    ]),
    etiqueta("lblOfiGrupoTit", '"Grupo (elija uno)"', Height="24", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL),
    ctl("galOfiGrupos", "Gallery@2.15.0", {
        "FillPortions": "0", "Height": "46",
        "Items": "Filter(colSimGruposS, Activo || Clave = gblOfiGrupo)",
        "OnSelect": "Set(gblOfiGrupo, ThisItem.Clave);\nIf(gblOfiEdId = 0, Set(gblOfiOrdenEd, Coalesce(Max(Filter(colSimLista, Clase = \"Oficial\" && Grupo = ThisItem.Clave), Orden), 0) + 1); Reset(txtOfiOrden))",
        "TemplateFill": "If(ThisItem.Clave = gblOfiGrupo, RGBA(232, 244, 252, 1), RGBA(250, 250, 250, 1))",
        "TemplateSize": "190", "TemplatePadding": "3",
    }, [
        ctl("lblOfiGrupoNom", "Label@2.5.1", {"Text": "ThisItem.Nom", "Font": FUENTE, "Size": "10", "Align": "Align.Center",
                                              "FontWeight": "If(ThisItem.Clave = gblOfiGrupo, FontWeight.Bold, FontWeight.Normal)",
                                              "Color": AZUL, "Height": "Parent.TemplateHeight - 4", "Width": "Parent.TemplateWidth - 2", "X": "1",
                                              "OnSelect": "Select(Parent)"}),
        ctl("rctOfiGrupoSel", "Rectangle@2.3.0", {"Fill": AZUL, "Height": "3", "Visible": "ThisItem.Clave = gblOfiGrupo",
                                                  "Width": "Parent.TemplateWidth - 2", "X": "1", "Y": "Parent.TemplateHeight - 3"}),
    ], variant="BrowseLayout_Horizontal_TwoTextOneImageVariant_ver5.0"),
    etiqueta("lblOfiSvgTit", '"Dibujo del símbolo (archivo .svg)"', Height="24", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL),
    fila("ctnFilaOfiArchivo", [
        FORM_ARCHIVO,
        ctl("imgOfiArchivo", "Image@2.2.3", {
            # El archivo elegido (también sirve para leerlo: JSON de la imagen con IncludeBinaryData).
            "Image": 'If(IsEmpty(DataCardValueOfiArch.Attachments), "", Last(DataCardValueOfiArch.Attachments).Value)',
            "Height": "90", "Width": "90", "BorderColor": "RGBA(200, 200, 200, 1)", "BorderThickness": "1",
            "Visible": "!IsEmpty(DataCardValueOfiArch.Attachments)",
        }),
    ], 112),
    texto_entrada("txtOfiSvg", "gblOfiSvgTexto", Mode="TextMode.MultiLine", Height="96", Size="9", FillPortions="0",
                  HintText='"…o pegue aquí el código SVG (ábralo con el Bloc de notas, copie todo y péguelo). Al editar un símbolo, déjelo vacío para conservar su dibujo."',
                  OnChange="Select(btnOfiConvertir)"),
    fila("ctnFilaOfiConvertir", [
        boton("btnOfiConvertir", '"Convertir y ver vista previa"', CONV + """;
Set(gblOfiSvgConvertido, txtOfiSvg.Text);
If(
    IsBlank(Trim(txtOfiSvg.Text)),
    Set(gblOfiDib, gblOfiDibAnt);
    Set(gblOfiMsg, ""),
    StartsWith(gblOfiRes, "OK|"),
    Set(gblOfiDib, Mid(gblOfiRes, 4));
    Set(gblOfiMsgError, false);
    Set(gblOfiMsg, "Dibujo convertido. Revise la vista previa y guarde."),
    Set(gblOfiDib, gblOfiDibAnt);
    Set(gblOfiMsgError, true);
    Set(gblOfiMsg, Mid(gblOfiRes, 7))
)""", 240),
        etiqueta("lblOfiConvAyuda", '"La vista previa se actualiza al elegir el archivo o al salir del cuadro del código."',
                 Height="38", Size="10", FillPortions="1", Color="RGBA(96, 94, 92, 1)"),
    ], 46),
    fila("ctnFilaOfiGira", [
        etiqueta("lblOfiGiraTit", '"¿Gira?"', Height="38", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL, Width="70"),
        interruptor("btnOfiGiraSi", '"Sí"', "gblOfiGira", True, 80),
        interruptor("btnOfiGiraNo", '"No"', "gblOfiGira", False, 80),
        etiqueta("lblOfiGiraAyuda", '"Sí: en el editor se puede girar con el control de rotación (por ejemplo, cámaras o barreras con dirección)."',
                 Height="38", Size="10", FillPortions="1", Color="RGBA(96, 94, 92, 1)"),
    ]),
    fila("ctnFilaOfiOrden", [
        etiqueta("lblOfiOrdenTit", '"Orden en el grupo"', Height="38", Size="12", FontWeight="FontWeight.Semibold", Color=AZUL, Width="150"),
        texto_entrada("txtOfiOrden", 'If(IsBlank(gblOfiOrdenEd), "", Text(gblOfiOrdenEd))', Format="TextFormat.Number", HintText='"1, 2, 3..."', Width="90"),
        interruptor("btnOfiActivo", '"Activo"', "gblOfiActivoEd", True),
        interruptor("btnOfiInactivo", '"Inactivo"', "gblOfiActivoEd", False),
        etiqueta("lblOfiActivoAyuda", ESTADO_AYUDA, Height="38", Size="10", FillPortions="1", Color="RGBA(96, 94, 92, 1)"),
    ]),
    etiqueta("lblOfiPreviaTit", '"Vista previa: así se verá en el panel del editor y sobre un plano (2 a 64 px)"', Height="24", Size="12",
             FontWeight="FontWeight.Semibold", Color=AZUL, Visible="!IsBlank(gblOfiDib)"),
    fila("ctnFilaOfiPanel", [
        ctl("imgOfiPanelIcono", "Image@2.2.3", {"Image": icono44("gblOfiDib"), "Height": "46", "Width": "46"}),
        etiqueta("lblOfiPanelNom", 'Coalesce(Trim(txtOfiNombre.Text), "(sin nombre)")', Height="46", Size="9", FontWeight="FontWeight.Semibold",
                 FillPortions="1"),
    ], 50, Fill="RGBA(250, 250, 250, 1)", Visible="!IsBlank(gblOfiDib)", PaddingLeft="6"),
    ctl("imgOfiPrevia", "Image@2.2.3", {"Image": PREVIA, "Height": "132", "FillPortions": "0", "ImagePosition": "ImagePosition.Fit",
                                        "Visible": "!IsBlank(gblOfiDib)"}),
    etiqueta("lblOfiMsg", "gblOfiMsg", Height="52", Size="11", Visible="!IsBlank(gblOfiMsg)",
             Color="If(gblOfiMsgError, RGBA(168, 0, 0, 1), RGBA(16, 124, 16, 1))", FontWeight="FontWeight.Semibold"),
    fila("ctnFilaOfiBotones", [
        boton("btnOfiGuardar", 'If(gblOfiEdId = 0, "Crear símbolo oficial", "Guardar cambios")', """With(
    {
        nom: Trim(txtOfiNombre.Text),
        ord: IfError(Value(txtOfiOrden.Text), 0),
        prev: LookUp(colSimLista, ID = gblOfiEdId),
        grp: LookUp(colSimGruposS, Clave = gblOfiGrupo)
    },
    If(
        IsBlank(nom),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "Escriba el nombre del símbolo: es el texto que aparece en el panel del editor y en la leyenda."),
        IsBlank(grp.Clave),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "Elija el grupo del símbolo."),
        !IsBlank(Trim(txtOfiSvg.Text)) && txtOfiSvg.Text <> gblOfiSvgConvertido,
        Select(btnOfiConvertir);
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "Primero se convierte el dibujo: revise la vista previa y vuelva a pulsar el botón para guardar."),
        IsBlank(gblOfiDib),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "Elija el archivo .svg o pegue su código, y revise la vista previa."),
        !IsBlank(Trim(txtOfiSvg.Text)) && !StartsWith(gblOfiRes, "OK|"),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "El dibujo no se pudo convertir: " & Mid(gblOfiRes, 7)),
        gblOfiActivoEd && !IsBlank(
            LookUp(colSimLista, Clase = "Oficial" && Grupo = gblOfiGrupo && Lower(Trim(Title)) = Lower(nom) && ID <> gblOfiEdId && !(Estado in ["Inactivo", "Reemplazado"]))
        ),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "Ya hay un símbolo activo con ese nombre en el grupo. Use otro nombre para no confundirlos en la leyenda."),
        Set(gblOfiGuardando, true);
        IfError(
            If(
                // Nuevo, o con dibujo nuevo: fila nueva con código nuevo; la versión anterior queda "Reemplazado" (lo ya
                // colocado no cambia). Si solo cambian nombre, grupo, giro, orden o estado, se guarda en la misma fila.
                IsBlank(prev) || gblOfiDib <> prev.Dibujo,
                With(
                    {
                        r: Patch(
                            OPPSsimbolos,
                            Defaults(OPPSsimbolos),
                            {
                                Title: nom,
                                Clase: "Oficial",
                                Grupo: gblOfiGrupo,
                                Dibujo: gblOfiDib,
                                Gira: If(gblOfiGira, "Sí", "No"),
                                Orden: ord,
                                Estado: If(gblOfiActivoEd, "Activo", "Inactivo")
                            }
                        )
                    },
                    Patch(OPPSsimbolos, LookUp(OPPSsimbolos, ID = r.ID), { Codigo: "s|e:o" & r.ID & "||#000000|e" });
                    If(!IsBlank(prev), Patch(OPPSsimbolos, LookUp(OPPSsimbolos, ID = prev.ID), { Estado: "Reemplazado" }));
                    Set(gblOfiEdId, r.ID)
                ),
                Patch(
                    OPPSsimbolos,
                    LookUp(OPPSsimbolos, ID = gblOfiEdId),
                    {
                        Title: nom,
                        Codigo: Coalesce(prev.Codigo, "s|e:o" & gblOfiEdId & "||#000000|e"),
                        Grupo: gblOfiGrupo,
                        Gira: If(gblOfiGira, "Sí", "No"),
                        Orden: ord,
                        Estado: If(gblOfiActivoEd, "Activo", "Inactivo")
                    }
                )
            );
""" + REFRESCO + """;
            Set(gblOfiNomEd, nom);
            Set(gblOfiOrdenEd, ord);
            Set(gblOfiDibAnt, gblOfiDib);
            Set(gblOfiSvgTexto, "");
            Set(gblOfiSvgConvertido, "");
            Reset(txtOfiSvg);
            ResetForm(frmOfiArchivo);
            Set(gblSimArbolAbiertas, If(("|" & gblOfiGrupo & "|") in gblSimArbolAbiertas, gblSimArbolAbiertas, gblSimArbolAbiertas & gblOfiGrupo & "|"));
            Set(gblOfiMsgError, false);
            Set(
                gblOfiMsg,
                "Guardado: " & nom & ". " &
                If(
                    gblOfiActivoEd,
                    "Aparece en el grupo «" & grp.Nom & "» la próxima vez que se abra el editor.",
                    "Está inactivo: no aparece en el editor hasta activarlo."
                )
            ),
            Set(gblOfiMsgError, true);
            Set(gblOfiMsg, "No se pudo guardar en la lista OPPSsimbolos: " & FirstError.Message)
        );
        Set(gblOfiGuardando, false)
    )
)""", 210, primario=True, DisplayMode="If(gblOfiGuardando, DisplayMode.Disabled, DisplayMode.Edit)"),
        boton("btnOfiDescartar", '"Descartar cambios"', """If(
    gblOfiEdId = 0,
""" + sangrar(OFI_VACIO.replace(";\n", ";\n"), 4).rstrip(NL) + """,
    With(
        { o: LookUp(colSimLista, ID = gblOfiEdId) },
        Set(gblOfiNomEd, o.Title);
        Set(gblOfiGrupo, o.Grupo);
        Set(gblOfiGira, o.Gira = "Sí");
        Set(gblOfiOrdenEd, o.Orden);
        Set(gblOfiActivoEd, o.Estado <> "Inactivo");
        Set(gblOfiDib, o.Dibujo);
        Set(gblOfiDibAnt, o.Dibujo)
    );
    Set(gblOfiSvgTexto, "");
    Set(gblOfiSvgConvertido, "");
    Set(gblOfiMsg, "");
    Set(gblOfiMsgError, false);
    Reset(txtOfiNombre);
    Reset(txtOfiSvg);
    Reset(txtOfiOrden);
    ResetForm(frmOfiArchivo)
)""", 170),
    ], 50),
])
a, b = bloque(t, "ctnFormSim")
t = t[:b] + sangrar(FORM_GRUPO, 18) + sangrar(FORM_OFI, 18) + t[b:]

# =====================================================================================================================
# 5) Temporizador que lee el archivo .svg elegido (deja que la imagen tome el archivo antes de leerla).
# =====================================================================================================================
TMR = ctl("tmrOfiLeer", "Timer@2.1.0", {
    "Duration": "700",
    "OnTimerEnd": """Set(gblOfiLeerArch, false);
If(
    IsEmpty(DataCardValueOfiArch.Attachments),
    false,
    !EndsWith(Lower(Last(DataCardValueOfiArch.Attachments).Name), ".svg"),
    Set(gblOfiMsgError, true);
    Set(gblOfiMsg, "El archivo debe ser .svg."),
""" + sangrar(B64, 4).rstrip(NL) + """;
    If(
        IsBlank(gblOfiSvgTexto) || !("<svg" in Lower(gblOfiSvgTexto)),
        Set(gblOfiMsgError, true);
        Set(gblOfiMsg, "No se pudo leer el archivo. Ábralo con el Bloc de notas, copie todo el texto y péguelo en el cuadro del código."),
        Reset(txtOfiSvg);
        Select(btnOfiConvertir)
    )
)""",
    "Start": "gblOfiLeerArch",
    "Visible": "false",
    "X": "20",
    "Y": "20",
})
if not t.endswith(NL):
    t += NL
t += sangrar(TMR, 6)

# =====================================================================================================================
# Validación y salida
# =====================================================================================================================
# Studio exige Variant en contenedores, galerías, formularios y tarjetas (PA1011).
lineas = t.split(NL)
for k, ln in enumerate(lineas):
    if re.match(r"\s*Control: (GroupContainer|Gallery|Form|TypedDataCard)@", ln) and not lineas[k + 1].strip().startswith("Variant:"):
        raise SystemExit("falta Variant: " + lineas[k - 1].strip())
_, ctr, prob = u.validar(t, "scrSimbolos")
errs = u.validar_esquema(u.cargar(t))
nuevos = sorted({c[0] for c in ctr} - ctr_antes)
print(f"scrSimbolos: {len(ctr)} controles ({len(nuevos)} nuevos), {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
open(OUT, "w", encoding="utf-8", newline="").write(t)
print("bytes", len(t.encode("utf-8")), "chars", len(t))
