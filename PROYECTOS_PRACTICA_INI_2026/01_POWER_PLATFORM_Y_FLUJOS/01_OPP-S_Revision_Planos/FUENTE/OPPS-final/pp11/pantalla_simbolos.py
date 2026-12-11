# -*- coding: utf-8 -*-
# Pantalla nueva scrSimbolos (crear y editar los símbolos del editor). Se ejecuta desde generar.py (exec): usa
# generico, sangrar, borde y FORMAS de simbolo_pfx, y deja el texto de la pantalla en SIMBOLOS.


def _valor(v):
    v = v.strip("\n")
    if "\n" in v or ": " in v or " #" in v or v.endswith(":") or "'" in v[:1]:
        return None
    return v


def _props(props, ind):
    out = []
    for k, v in props.items():
        f = "=" + v.strip("\n")
        simple = _valor(f)
        if simple is not None:
            out.append(f"{' ' * ind}{k}: {simple}")
        else:
            out.append(f"{' ' * ind}{k}: |-")
            out.extend((" " * (ind + 2) + l) if l else "" for l in f.split("\n"))
    return out


def C(nombre, control, props, hijos=None, variante=None):
    return (nombre, control, variante, props, hijos or [])


def _emitir(ctls, ind):
    out = []
    for nombre, control, variante, props, hijos in ctls:
        out.append(f"{' ' * ind}- {nombre}:")
        out.append(f"{' ' * (ind + 4)}Control: {control}")
        if variante:
            out.append(f"{' ' * (ind + 4)}Variant: {variante}")
        out.append(f"{' ' * (ind + 4)}Properties:")
        out.extend(_props(props, ind + 6))
        if hijos:
            out.append(f"{' ' * (ind + 4)}Children:")
            out.extend(_emitir(hijos, ind + 6))
    return out


AZUL = "RGBA(0, 62, 108, 1)"
BLANCO = "RGBA(255, 255, 255, 1)"
GRIS = "RGBA(96, 94, 92, 1)"
RADIOS = {"RadiusBottomLeft": "6", "RadiusBottomRight": "6", "RadiusTopLeft": "6", "RadiusTopRight": "6"}


def svg44(expr):
    return ('"data:image/svg+xml;utf8," &\nEncodeUrl(\n'
            '    "<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'44\' height=\'44\' viewBox=\'0 0 44 44\'>" &\n'
            + sangrar(expr, 4) + ' &\n    "</svg>"\n)')


def boton(nombre, texto, onselect, ancho=150, extra=None, activo=None):
    p = {
        "BorderColor": AZUL,
        "Color": AZUL if activo is None else f"If({activo}, {BLANCO}, {AZUL})",
        "Fill": BLANCO if activo is None else f"If({activo}, {AZUL}, {BLANCO})",
        "FillPortions": "0",
        "Font": "Font.'Segoe UI'",
        "Height": "38",
        "OnSelect": onselect,
        **RADIOS,
        "Size": "11",
        "Text": texto,
        "Width": str(ancho),
    }
    if extra:
        p.update(extra)
    return C(nombre, "Classic/Button@2.2.0", p)


def etiqueta(nombre, texto, ancho=None, extra=None):
    p = {"Color": AZUL, "Font": "Font.'Segoe UI'", "FontWeight": "FontWeight.Semibold", "Height": "38", "Size": "12",
         "Text": texto}
    if ancho:
        p.update({"FillPortions": "0", "Width": str(ancho)})
    if extra:
        p.update(extra)
    return C(nombre, "Label@2.5.1", p)


def fila(nombre, hijos, alto=46):
    return C(nombre, "GroupContainer@1.5.0", {
        "FillPortions": "0", "Height": str(alto), "LayoutAlignItems": "LayoutAlignItems.Center",
        "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "8",
    }, hijos, "AutoLayout")


def texto_entrada(nombre, default, hint, ancho=None, extra=None):
    p = {"BorderColor": "RGBA(200, 200, 200, 1)", "Default": default, "Font": "Font.'Segoe UI'", "Height": "36",
         "HintText": hint, "Size": "12"}
    p.update({"FillPortions": "0", "Width": str(ancho)} if ancho else {"FillPortions": "1"})
    if extra:
        p.update(extra)
    return C(nombre, "Classic/TextInput@2.3.2", p)


# ---- Cargar el formulario con un símbolo de la lista (r) o vacío para uno nuevo (r en blanco) ----
CARGAR = '''With(
    { r: LookUp(colSimLista, ID = gblSimEdId) },
    Set(gblSimNomEd, r.Title);
    Set(gblSimForma, Coalesce(r.Forma, "cuadrado"));
    Set(gblSimColEd, Coalesce(Upper(r.Color), "#22B14C"));
    Set(gblSimLetraEd, r.Letra);
    Set(gblSimLetraCol, Coalesce(Upper(r.ColorLetra), "#000000"));
    Set(gblSimOrdenEd, Coalesce(r.Orden, Coalesce(Max(colSimLista, Orden), 0) + 1));
    Set(gblSimActivoEd, Coalesce(r.Estado, "Activo") <> "Inactivo");
    Set(gblSimMsg, "");
    Set(gblSimMsgError, false);
    Reset(txtSimNombre);
    Reset(txtSimColorHex);
    Reset(txtSimLetra);
    Reset(txtSimOrden)
)'''

# Los 8 símbolos de siempre (mismos códigos que usa el editor), por si la lista se creó sin filas.
BASE8 = [
    ("Lector de acceso (Prox.)", "lector", "cuadrado", "#FFD700", "", 1),
    ("Contacto magnético", "contacto", "cuadrado", "#22B14C", "", 2),
    ("Cámara fija", "camara", "triangulo", "#D13438", "", 3),
    ("Cámara PTZ", "camaraI", "circulo", "#D13438", "", 4),
    ("Teclado de alarma", "teclado", "circulo", "#0078D4", "", 5),
    ("Sirena de Puerta de Emergencia", "sirena", "estrella", "#8B2FC9", "", 6),
    ("Sensor de presencia", "presencia", "anillo", "#FFFFFF", "", 7),
    ("Lector biométrico", "biometrico", "cuadrado", "#FF69B4", "B", 8),
]
_base8 = ",\n".join(
    f'    {{ Title: "{n}", Codigo: "{c}", Forma: "{f}", Color: "{col}", Letra: "{l}", ColorLetra: "#000000", '
    f'Orden: {o}, Estado: "Activo" }}' for n, c, f, col, l, o in BASE8)
CARGAR_BASE = f'''// La lista está vacía: se cargan los 8 símbolos de siempre con sus códigos (los archivos ya editados los usan).
ForAll(
    Table(
{sangrar(_base8, 4)}
    ),
    Patch(OPPSsimbolos, Defaults(OPPSsimbolos), ThisRecord)
);
ClearCollect(colSimLista, OPPSsimbolos);
Set(gblSimEdId, 0);
{CARGAR}'''

GUARDAR = '''With(
    {
        nom: Trim(txtSimNombre.Text),
        ltr: Trim(txtSimLetra.Text),
        hex: Upper(Trim(txtSimColorHex.Text)),
        ord: IfError(Value(txtSimOrden.Text), 0),
        prev: LookUp(colSimLista, ID = gblSimEdId)
    },
    If(
        IsBlank(nom),
        Set(gblSimMsgError, true);
        Set(gblSimMsg, "Escriba el nombre del símbolo: es el texto que aparece en la leyenda."),
        !IsMatch(hex, "#[0-9A-F]{6}"),
        Set(gblSimMsgError, true);
        Set(gblSimMsg, "El color debe tener la forma #RRGGBB (por ejemplo #22B14C) o elegirse en la paleta."),
        "|" in ltr,
        Set(gblSimMsgError, true);
        Set(gblSimMsg, "La letra no puede llevar el carácter |."),
        gblSimActivoEd && !IsBlank(LookUp(colSimLista, Lower(Trim(Title)) = Lower(nom) && ID <> gblSimEdId && Estado <> "Inactivo", ID)),
        Set(gblSimMsgError, true);
        Set(gblSimMsg, "Ya hay un símbolo activo con ese nombre. Use otro nombre para no confundirlos en la leyenda."),
        Set(gblSimGuardando, true);
        Set(
            gblSimGuardado,
            Patch(
                OPPSsimbolos,
                If(IsBlank(prev), Defaults(OPPSsimbolos), LookUp(OPPSsimbolos, ID = gblSimEdId)),
                {
                    Title: nom,
                    // Código nuevo cuando cambia el dibujo o el nombre: los símbolos ya colocados en las imágenes
                    // conservan el suyo (no cambian) y la leyenda no mezcla el símbolo anterior con el nuevo.
                    Codigo: If(
                        IsBlank(prev) || IsBlank(prev.Codigo) || prev.Title <> nom || Upper(prev.Color) <> hex ||
                        Coalesce(prev.Forma, "") <> gblSimForma || Coalesce(prev.Letra, "") <> ltr ||
                        Upper(Coalesce(prev.ColorLetra, "#000000")) <> gblSimLetraCol,
                        "s|" & gblSimForma & "|" & ltr & "|" & gblSimLetraCol & "|" & Text(Now(), "yymmddhhmmss") & RandBetween(10, 99),
                        prev.Codigo
                    ),
                    Forma: gblSimForma,
                    Color: hex,
                    Letra: ltr,
                    ColorLetra: gblSimLetraCol,
                    Orden: ord,
                    Estado: If(gblSimActivoEd, "Activo", "Inactivo")
                }
            )
        );
        Set(gblSimGuardando, false);
        If(
            IsBlank(IfError(gblSimGuardado.ID, Blank())),
            Set(gblSimMsgError, true);
            Set(gblSimMsg, "No se pudo guardar en la lista OPPSsimbolos. Revise la conexión e intente otra vez."),
            ClearCollect(colSimLista, OPPSsimbolos);
            Set(gblSimEdId, gblSimGuardado.ID);
            Set(gblSimNomEd, nom);
            Set(gblSimLetraEd, ltr);
            Set(gblSimColEd, hex);
            Set(gblSimOrdenEd, ord);
            Reset(txtSimNombre);
            Reset(txtSimColorHex);
            Reset(txtSimLetra);
            Reset(txtSimOrden);
            Set(gblSimMsgError, false);
            Set(
                gblSimMsg,
                "Guardado: " & nom & ". " &
                If(
                    gblSimActivoEd,
                    "Aparece en 'Símbolos' la próxima vez que se abra el editor.",
                    "Está inactivo: no aparece en el editor hasta activarlo."
                )
            )
        )
    )
)'''

TP_FORM = '"s|" & gblSimForma & "|" & Trim(txtSimLetra.Text) & "|" & gblSimLetraCol & "|v"'
_tamanos = "Table({ t: 48, x: 185 }, { t: 32, x: 245 }, { t: 20, x: 290 }, { t: 12, x: 322 }, { t: 8, x: 347 }, { t: 4, x: 367 }, { t: 2, x: 383 })"
_txt = "font-family='Segoe UI, Arial, sans-serif' font-size='12' fill='#605E5C' text-anchor='middle'"
PREVIA = f'''// Vista previa con lo que está en el formulario (aún sin guardar): grande, a tamaño real en el plano (hasta 2 px),
// un símbolo de 4 px visto con zoom y una fila de la leyenda.
With(
    {{ ztp: {TP_FORM}, zcol: gblSimColEd }},
    "data:image/svg+xml;utf8," &
    EncodeUrl(
        "<svg xmlns='http://www.w3.org/2000/svg' width='600' height='245' viewBox='0 0 600 245'>" &
        "<rect x='0' y='0' width='600' height='245' fill='#FFFFFF'/>" &
        "<rect x='0.5' y='0.5' width='140' height='160' fill='none' stroke='#E1DFDD'/>" &
        "<rect x='150.5' y='0.5' width='270' height='160' fill='none' stroke='#E1DFDD'/>" &
        "<rect x='430.5' y='0.5' width='169' height='160' fill='none' stroke='#E1DFDD'/>" &
{sangrar(generico("ztp", "70", "70", "100", "100", "0", "zcol", '"1"', '"8"'), 8)} &
        "<text x='70' y='148' {_txt}>Grande</text>" &
        Concat(
            {_tamanos},
{sangrar(generico("ztp", "x", "70", "t", "t", "0", "zcol", '"1"', borde("t")), 12)} &
            "<text x='" & x & "' y='118' {_txt}>" & t & "</text>"
        ) &
        "<text x='285' y='148' {_txt}>Tamaño real en el plano (px)</text>" &
        "<g transform='translate(515,70) scale(12)'>" &
{sangrar(generico("ztp", "0", "0", "4", "4", "0", "zcol", '"1"', borde("4")), 8)} &
        "</g>" &
        "<text x='515' y='148' {_txt}>Uno de 4 px, con zoom</text>" &
        "<rect x='10' y='175' width='580' height='60' rx='10' fill='#FFFFFF' stroke='#000000' stroke-width='3'/>" &
{sangrar(generico("ztp", "34", "205", "28", "28", "0", "zcol", '"1"', '"2"'), 8)} &
        "<text x='58' y='205' font-family='Segoe UI, Arial, sans-serif' font-size='22' fill='#000000' dominant-baseline='central'>" &
        EncodeHTML(Coalesce(Trim(txtSimNombre.Text), "Nombre del símbolo")) & "</text>" &
        "</svg>"
    )
)'''

_formas = ",\n".join(f'    {{ F: "{f}", Nom: "{n}" }}' for f, n in FORMAS)
_colores = ["#FFD700", "#22B14C", "#D13438", "#0078D4", "#8B2FC9", "#FF69B4", "#FF8C00", "#00B7C3",
            "#8E562E", "#107C10", "#004E8C", "#E3008C", "#7A7574", "#000000", "#FFFFFF", "#C19C00"]
_tabla_colores = "Table(\n" + ",\n".join(f'    {{ C: "{c}" }}' for c in _colores) + "\n)"

lista = C("galSimLista", "Gallery@2.15.0", {
    "BorderColor": "RGBA(220, 220, 220, 1)",
    "BorderThickness": "1",
    "FillPortions": "1",
    "Items": '// Todos los símbolos de la lista, en el orden en que aparecen en el editor (los inactivos no aparecen allí).\n'
             'SortByColumns(colSimLista, "Orden", SortOrder.Ascending, "ID", SortOrder.Ascending)',
    "OnSelect": "Set(gblSimEdId, ThisItem.ID);\n" + CARGAR,
    "TemplateFill": f"If(ThisItem.ID = gblSimEdId, RGBA(232, 244, 252, 1), {BLANCO})",
    "TemplatePadding": "0",
    "TemplateSize": "58",
}, [
    C("imgSimListaIcono", "Image@2.2.3", {
        "Height": "44",
        "Image": svg44(generico(
            '"s|" & ThisItem.Forma & "|" & ThisItem.Letra & "|" & Coalesce(ThisItem.ColorLetra, "#000000") & "|x"',
            "22", "22", "30", "30", "0", 'Coalesce(ThisItem.Color, "#FFD700")', '"1"', "2")),
        "OnSelect": "Select(Parent)",
        "Width": "44",
        "X": "8",
        "Y": "7",
    }),
    C("lblSimListaNom", "Label@2.5.1", {
        "Color": f"If(ThisItem.Estado = \"Inactivo\", {GRIS}, RGBA(50, 49, 48, 1))",
        "Font": "Font.'Segoe UI'",
        "FontWeight": "If(ThisItem.ID = gblSimEdId, FontWeight.Bold, FontWeight.Semibold)",
        "Height": "26",
        "OnSelect": "Select(Parent)",
        "Size": "11",
        "Text": "ThisItem.Title",
        "Width": "Parent.TemplateWidth - 70",
        "X": "60",
        "Y": "5",
    }),
    C("lblSimListaDet", "Label@2.5.1", {
        "Color": GRIS,
        "Font": "Font.'Segoe UI'",
        "Height": "22",
        "OnSelect": "Select(Parent)",
        "Size": "9",
        "Text": 'If(ThisItem.Estado = "Inactivo", "Inactivo (no aparece en el editor)", "Activo") & "   ·   Orden " & ThisItem.Orden',
        "Width": "Parent.TemplateWidth - 70",
        "X": "60",
        "Y": "30",
    }),
    C("rctSimListaSep", "Rectangle@2.3.0", {
        "Fill": "RGBA(237, 235, 233, 1)",
        "Height": "1",
        "Width": "Parent.TemplateWidth",
        "Y": "57",
    }),
], "BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")

formas = C("galSimFormas", "Gallery@2.15.0", {
    "BorderColor": "RGBA(220, 220, 220, 1)",
    "BorderThickness": "1",
    "FillPortions": "0",
    "Height": "84",
    "Items": "Table(\n" + _formas + "\n)",
    "OnSelect": "Set(gblSimForma, ThisItem.F)",
    "TemplateFill": f"If(ThisItem.F = gblSimForma, RGBA(232, 244, 252, 1), {BLANCO})",
    "TemplatePadding": "0",
    "TemplateSize": "78",
}, [
    C("imgSimFormaIcono", "Image@2.2.3", {
        "Height": "44",
        "Image": svg44(generico(
            '"s|" & ThisItem.F & "|" & Trim(txtSimLetra.Text) & "|" & gblSimLetraCol & "|x"',
            "22", "22", "30", "30", "0", "gblSimColEd", '"1"', "2")),
        "OnSelect": "Select(Parent)",
        "Width": "44",
        "X": "(Parent.TemplateWidth - 44) / 2",
        "Y": "6",
    }),
    C("lblSimFormaNom", "Label@2.5.1", {
        "Align": "Align.Center",
        "Color": "RGBA(50, 49, 48, 1)",
        "Font": "Font.'Segoe UI'",
        "FontWeight": "If(ThisItem.F = gblSimForma, FontWeight.Bold, FontWeight.Normal)",
        "Height": "24",
        "OnSelect": "Select(Parent)",
        "Size": "9",
        "Text": "ThisItem.Nom",
        "Width": "Parent.TemplateWidth",
        "Y": "52",
    }),
    C("rctSimFormaSel", "Rectangle@2.3.0", {
        "Fill": AZUL,
        "Height": "3",
        "Visible": "ThisItem.F = gblSimForma",
        "Width": "Parent.TemplateWidth",
        "Y": "Parent.TemplateHeight - 3",
    }),
], "BrowseLayout_Horizontal_TwoTextOneImageVariant_ver5.0")

colores = C("galSimColores", "Gallery@2.15.0", {
    "FillPortions": "1",
    "Height": "40",
    "Items": _tabla_colores,
    "OnSelect": "Set(gblSimColEd, ThisItem.C);\nReset(txtSimColorHex)",
    "ShowScrollbar": "false",
    "TemplatePadding": "0",
    "TemplateSize": "36",
}, [
    C("rctSimColor", "Rectangle@2.3.0", {
        "BorderColor": f"If(Upper(ThisItem.C) = Upper(gblSimColEd), {AZUL}, RGBA(161, 159, 157, 1))",
        "BorderThickness": "If(Upper(ThisItem.C) = Upper(gblSimColEd), 3, 1)",
        "Fill": "ColorValue(ThisItem.C)",
        "Height": "30",
        "OnSelect": "Select(Parent)",
        "Width": "30",
        "X": "3",
        "Y": "5",
    }),
], "BrowseLayout_Horizontal_TwoTextOneImageVariant_ver5.0")

formulario = C("ctnFormSim", "GroupContainer@1.5.0", {
    "Fill": BLANCO,
    "FillPortions": "2",
    "LayoutAlignItems": "LayoutAlignItems.Stretch",
    "LayoutDirection": "LayoutDirection.Vertical",
    "LayoutGap": "8",
    "LayoutOverflowY": "LayoutOverflow.Scroll",
    "PaddingBottom": "12",
    "PaddingLeft": "14",
    "PaddingRight": "14",
    "PaddingTop": "10",
    **{k: "8" for k in RADIOS},
}, [
    etiqueta("lblSimFormTit",
             'If(gblSimEdId = 0, "Nuevo símbolo", "Editar: " & LookUp(colSimLista, ID = gblSimEdId, Title))',
             extra={"FillPortions": "0", "FontWeight": "FontWeight.Bold", "Height": "32", "Size": "15"}),
    C("lblSimAyuda", "Label@2.5.1", {
        "Color": GRIS, "FillPortions": "0", "Font": "Font.'Segoe UI'", "Height": "40", "Size": "10",
        "Text": '"Al editar un símbolo, los que ya están colocados en las imágenes no cambian: el cambio se aplica a los que '
                'se coloquen desde ahora. Para quitar un símbolo de la lista del editor, márquelo como inactivo."',
    }),
    fila("ctnFilaNombreSim", [
        etiqueta("lblSimNombreTit", '"Nombre (leyenda)"', 150),
        texto_entrada("txtSimNombre", "gblSimNomEd", '"Ej.: Lector de tarjeta"', extra={"MaxLength": "60"}),
    ]),
    etiqueta("lblSimFormaTit", '"Forma"', extra={"FillPortions": "0", "Height": "24"}),
    formas,
    fila("ctnFilaColorSim", [
        etiqueta("lblSimColorTit", '"Color"', 150),
        colores,
        texto_entrada("txtSimColorHex", "gblSimColEd", '"#RRGGBB"', 110, {
            "OnChange": '// Color escrito a mano (#RRGGBB).\nIf(\n'
                        '    IsMatch(Trim(Self.Text), "#[0-9A-Fa-f]{6}"),\n'
                        '    Set(gblSimColEd, Upper(Trim(Self.Text)));\n    Set(gblSimMsg, ""),\n'
                        '    Set(gblSimMsgError, true);\n'
                        '    Set(gblSimMsg, "El color debe tener la forma #RRGGBB, por ejemplo #22B14C.")\n)'}),
    ], 50),
    fila("ctnFilaLetraSim", [
        etiqueta("lblSimLetraTit", '"Letra (opcional)"', 150),
        texto_entrada("txtSimLetra", "gblSimLetraEd", '"Ej.: B"', 90, {"MaxLength": "2"}),
        boton("btnSimLetraNegra", '"Letra negra"', 'Set(gblSimLetraCol, "#000000")', 120, activo='gblSimLetraCol = "#000000"'),
        boton("btnSimLetraBlanca", '"Letra blanca"', 'Set(gblSimLetraCol, "#FFFFFF")', 120, activo='gblSimLetraCol = "#FFFFFF"'),
        C("lblSimLetraAyuda", "Label@2.5.1", {
            "Color": GRIS, "FillPortions": "1", "Font": "Font.'Segoe UI'", "Height": "38", "Size": "10",
            "Text": '"1 o 2 caracteres al centro del símbolo."'}),
    ]),
    fila("ctnFilaOrdenSim", [
        etiqueta("lblSimOrdenTit", '"Orden en la lista"', 150),
        texto_entrada("txtSimOrden", 'If(IsBlank(gblSimOrdenEd), "", Text(gblSimOrdenEd))', '"1, 2, 3..."', 90,
                      {"Format": "TextFormat.Number"}),
        boton("btnSimActivo", '"Activo"', "Set(gblSimActivoEd, true)", 110, activo="gblSimActivoEd"),
        boton("btnSimInactivo", '"Inactivo"', "Set(gblSimActivoEd, false)", 110, activo="!gblSimActivoEd"),
        C("lblSimActivoAyuda", "Label@2.5.1", {
            "Color": GRIS, "FillPortions": "1", "Font": "Font.'Segoe UI'", "Height": "38", "Size": "10",
            "Text": '"Inactivo: no aparece en el editor, pero las imágenes que ya lo tienen se siguen viendo igual."'}),
    ]),
    etiqueta("lblSimPreviaTit", '"Vista previa"', extra={"FillPortions": "0", "Height": "24"}),
    C("imgSimPrevia", "Image@2.2.3", {
        "BorderColor": "RGBA(220, 220, 220, 1)",
        "BorderThickness": "1",
        "FillPortions": "0",
        "Height": "245",
        "Image": PREVIA,
        "ImagePosition": "ImagePosition.Fit",
    }),
    C("lblSimMsg", "Label@2.5.1", {
        "Color": "If(gblSimMsgError, RGBA(164, 38, 44, 1), RGBA(16, 124, 16, 1))",
        "FillPortions": "0", "Font": "Font.'Segoe UI'", "FontWeight": "FontWeight.Semibold", "Height": "36", "Size": "11",
        "Text": "gblSimMsg",
        "Visible": "!IsBlank(gblSimMsg)",
    }),
    fila("ctnFilaBotonesSim", [
        boton("btnSimGuardar", 'If(gblSimEdId = 0, "Crear símbolo", "Guardar cambios")', GUARDAR, 170, {
            "Color": BLANCO, "Fill": AZUL,
            "DisplayMode": "If(gblSimGuardando, DisplayMode.Disabled, DisplayMode.Edit)"}),
        boton("btnSimDescartar", '"Descartar cambios"', CARGAR, 170),
    ], 50),
], "AutoLayout")

raiz = C("ctnRaizSim", "GroupContainer@1.5.0", {
    "Fill": "RGBA(245, 245, 245, 1)",
    "Height": "Parent.Height",
    "LayoutAlignItems": "LayoutAlignItems.Stretch",
    "LayoutDirection": "LayoutDirection.Vertical",
    "LayoutGap": "12",
    "PaddingBottom": "12", "PaddingLeft": "12", "PaddingRight": "12", "PaddingTop": "12",
    "Width": "Parent.Width",
}, [
    C("ctnHeaderSim", "GroupContainer@1.5.0", {
        "Fill": AZUL, "FillPortions": "0", "Height": "75", "LayoutAlignItems": "LayoutAlignItems.Center",
        "LayoutDirection": "LayoutDirection.Horizontal",
        "PaddingBottom": "8", "PaddingLeft": "8", "PaddingRight": "8", "PaddingTop": "8",
        **{k: "8" for k in RADIOS},
    }, [
        C("HeaderSim", "Header@0.0.44", {
            "AlignInContainer": "AlignInContainer.Center",
            "Fill": "RGBA(0,60,109,1)",
            "Logo": "logoblue",
            "Title": '"OPP-S - Símbolos del editor"',
        }),
    ], "AutoLayout"),
    C("ctnBarraSim", "GroupContainer@1.5.0", {
        "Fill": BLANCO, "FillPortions": "0", "Height": "56", "LayoutAlignItems": "LayoutAlignItems.Center",
        "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "8",
        "PaddingBottom": "8", "PaddingLeft": "10", "PaddingRight": "10", "PaddingTop": "8",
        **{k: "8" for k in RADIOS},
    }, [
        boton("btnVolverSim", '"Volver al inicio"', "Navigate(scrInicio, ScreenTransition.None)", 140),
        C("lblResumenSim", "Label@2.5.1", {
            "AlignInContainer": "AlignInContainer.Stretch",
            "Color": AZUL,
            "Fill": "RGBA(232, 244, 252, 1)",
            "FillPortions": "1",
            "Font": "Font.'Segoe UI'",
            "FontWeight": "FontWeight.Bold",
            "Height": "38",
            "PaddingLeft": "8",
            "Size": "12",
            "Text": '"Símbolos activos: " & CountRows(Filter(colSimLista, Estado <> "Inactivo")) &\n'
                    '"   |   Inactivos: " & CountRows(Filter(colSimLista, Estado = "Inactivo")) &\n'
                    '"   |   Los cambios se ven la próxima vez que se abre el editor."',
        }),
        boton("btnSimCargarBase", '"Cargar los 8 símbolos de siempre"', CARGAR_BASE, 240,
              {"Visible": "// Solo si la lista OPPSsimbolos se creó sin filas.\nIsEmpty(colSimLista)"}),
        boton("btnNuevoSim", '"Nuevo símbolo"', "Set(gblSimEdId, 0);\n" + CARGAR, 140),
    ], "AutoLayout"),
    C("ctnCuerpoSim", "GroupContainer@1.5.0", {
        "FillPortions": "1",
        "LayoutAlignItems": "LayoutAlignItems.Stretch",
        "LayoutDirection": "LayoutDirection.Horizontal",
        "LayoutGap": "12",
    }, [
        C("ctnListaSim", "GroupContainer@1.5.0", {
            "Fill": BLANCO,
            "FillPortions": "1",
            "LayoutAlignItems": "LayoutAlignItems.Stretch",
            "LayoutDirection": "LayoutDirection.Vertical",
            "LayoutGap": "6",
            "PaddingBottom": "10", "PaddingLeft": "10", "PaddingRight": "10", "PaddingTop": "10",
            **{k: "8" for k in RADIOS},
        }, [
            etiqueta("lblSimListaTit", '"Símbolos (en el orden del editor)"', extra={"FillPortions": "0", "Height": "30"}),
            lista,
        ], "AutoLayout"),
        formulario,
    ], "AutoLayout"),
], "AutoLayout")

ONVISIBLE = '''// Lista OPPSsimbolos (la misma que lee el editor al abrirse). El formulario empieza con un símbolo nuevo.
ClearCollect(colSimLista, OPPSsimbolos);
Set(gblSimGuardando, false);
Set(gblSimEdId, 0);
''' + CARGAR

SIMBOLOS = "\n".join([
    "Screens:",
    "  scrSimbolos:",
    "    Properties:",
    *_props({"Fill": "RGBA(245, 245, 245, 1)", "LoadingSpinnerColor": "RGBA(0, 120, 212, 1)", "OnVisible": ONVISIBLE}, 6),
    "    Children:",
    *_emitir([raiz], 6),
]) + "\n"
