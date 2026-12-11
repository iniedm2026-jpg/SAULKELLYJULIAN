"""Emisor de pantallas pa.yaml (formato de Power Apps Studio) y controles comunes de Entregables v2."""

AZUL = "RGBA(0, 62, 108, 1)"
AZUL_H = "RGBA(16, 110, 190, 1)"
AZUL_T = "RGBA(0, 48, 84, 1)"
FONDO = "RGBA(245, 245, 245, 1)"
BLANCO = "RGBA(255, 255, 255, 1)"
GRIS_T = "RGBA(96, 94, 92, 1)"
TEXTO = "RGBA(50, 49, 48, 1)"
BORDE = "RGBA(200, 200, 200, 1)"
ROJO = "RGBA(164, 38, 44, 1)"
VERDE = "RGBA(56, 118, 29, 1)"

ESTADOS = ["En edición", "Pendiente de revisión", "En revisión", "Con observaciones", "Completado", "Anulado"]
CATEGORIAS = [("Diseño conceptual", "DC"), ("Diseño de plano final", "DPF"), ("Especificación", "E"),
              ("Plano final y especificaciones", "PFE"), ("Informe técnico", "IT")]
SECCIONES = ["INIEDM", "INIEEE", "INIESM"]


def color_estado(expr, alfa="1"):
    return (f"Switch(\n    {expr},\n"
            f"    \"En edición\", RGBA(191, 144, 0, {alfa}),\n"
            f"    \"Pendiente de revisión\", RGBA(0, 120, 212, {alfa}),\n"
            f"    \"En revisión\", RGBA(92, 45, 145, {alfa}),\n"
            f"    \"Con observaciones\", RGBA(164, 38, 44, {alfa}),\n"
            f"    \"Completado\", RGBA(56, 118, 29, {alfa}),\n"
            f"    RGBA(128, 128, 128, {alfa})\n)")


# ---------------------------------------------------------------- emisor
def _necesita_bloque(v):
    return "\n" in v or ": " in v or " #" in v or v.endswith(":") or v.endswith(" ") or "\t" in v


def _prop(k, v, ind):
    v = str(v)
    if not v.startswith("="):
        v = "=" + v
    if _necesita_bloque(v):
        lineas = v.split("\n")
        return f"{' ' * ind}{k}: |-\n" + "\n".join((f"{' ' * (ind + 2)}{l}" if l.strip() else "") for l in lineas) + "\n"
    return f"{' ' * ind}{k}: {v}\n"


def _control(nombre, nodo, ind):
    s = f"{' ' * ind}- {nombre}:\n"
    b = ind + 4
    s += f"{' ' * b}Control: {nodo['Control']}\n"
    for k in ("Variant", "Layout", "MetadataKey"):
        if nodo.get(k):
            s += f"{' ' * b}{k}: {nodo[k]}\n"
    if nodo.get("Properties"):
        s += f"{' ' * b}Properties:\n"
        for k in sorted(nodo["Properties"]):
            s += _prop(k, nodo["Properties"][k], b + 2)
    if nodo.get("Children"):
        s += f"{' ' * b}Children:\n"
        for hijo in nodo["Children"]:
            (n, d), = hijo.items()
            s += _control(n, d, b + 2)
    return s


def pantalla(nombre, props, hijos):
    s = "Screens:\n" + f"  {nombre}:\n" + "    Properties:\n"
    for k in sorted(props):
        s += _prop(k, props[k], 6)
    s += "    Children:\n"
    for hijo in hijos:
        (n, d), = hijo.items()
        s += _control(n, d, 6)
    return s


# ---------------------------------------------------------------- controles
def C(nombre, control, props=None, hijos=None, variant=None, **extra):
    d = {"Control": control}
    if variant:
        d["Variant"] = variant
    d.update({k: v for k, v in extra.items() if v})
    d["Properties"] = {k: v for k, v in (props or {}).items() if v is not None}
    if hijos:
        d["Children"] = hijos
    return {nombre: d}


def cnt(nombre, hijos, dir="Vertical", fill=None, radio=8, pad=0, gap=0, **p):
    props = {"LayoutDirection": f"LayoutDirection.{dir}", "LayoutAlignItems": p.pop("align", "LayoutAlignItems.Stretch")}
    if fill:
        props["Fill"] = fill
    if radio:
        props.update({k: str(radio) for k in ("RadiusBottomLeft", "RadiusBottomRight", "RadiusTopLeft", "RadiusTopRight")})
    if pad:
        props.update({k: str(pad) for k in ("PaddingBottom", "PaddingLeft", "PaddingRight", "PaddingTop")})
    if gap:
        props["LayoutGap"] = str(gap)
    props.update(p)
    return C(nombre, "GroupContainer@1.5.0", props, hijos, variant="AutoLayout")


def lbl(nombre, texto, size=11, color=TEXTO, bold=None, **p):
    props = {"Text": texto, "Font": "Font.'Segoe UI'", "Size": str(size), "Color": color}
    if bold:
        props["FontWeight"] = f"FontWeight.{bold}"
    props.update(p)
    return C(nombre, "Label@2.5.1", props)


def btn(nombre, texto, onselect, primario=True, ancho=None, **p):
    props = {
        "Text": texto, "OnSelect": onselect, "Font": "Font.'Segoe UI'", "Size": p.pop("size", "11"),
        "BorderColor": p.pop("borde", AZUL),
        "Color": BLANCO if primario else AZUL, "Fill": AZUL if primario else BLANCO,
        "HoverFill": AZUL_H if primario else "RGBA(232, 240, 248, 1)",
        "HoverColor": BLANCO if primario else AZUL,
        "PressedFill": AZUL_H if primario else AZUL, "PressedColor": BLANCO,
        "RadiusBottomLeft": "6", "RadiusBottomRight": "6", "RadiusTopLeft": "6", "RadiusTopRight": "6",
    }
    if ancho:
        props["Width"] = str(ancho)
    props.update(p)
    return C(nombre, "Classic/Button@2.2.0", props)


def txt(nombre, placeholder, multi=False, **p):
    props = {"HintText": placeholder, "Default": '""', "Font": "Font.'Segoe UI'", "Size": "11", "BorderColor": BORDE,
             "Height": "36" if not multi else "90"}
    if multi:
        props["Mode"] = "TextMode.MultiLine"
    props.update(p)
    return C(nombre, "Classic/TextInput@2.3.2", props)


def cmb(nombre, items, campos, placeholder, **p):
    props = {"Items": items, "DisplayFields": "[" + ",".join(f'"{c}"' for c in campos) + "]",
             "SearchFields": "[" + ",".join(f'"{c}"' for c in campos) + "]", "SelectMultiple": "false",
             "InputTextPlaceholder": placeholder, "Font": "Font.'Segoe UI'", "Size": "11", "Height": "36",
             "BorderColor": BORDE, "SelectionFill": "RGBA(0, 120, 212, 1)"}
    props.update(p)
    return C(nombre, "Classic/ComboBox@2.4.0", props)


def cabecera(sufijo, titulo):
    return cnt(f"ctnHeader{sufijo}", [C(f"Header{sufijo}", "Header@0.0.44", {
        "AlignInContainer": "AlignInContainer.Center", "Fill": "RGBA(0,60,109,1)", "Title": titulo})],
        dir="Horizontal", fill=AZUL, pad=8, FillPortions="0", Height="75", align="LayoutAlignItems.Center")


def opciones(valores):
    return "[" + ", ".join(f'"{v}"' for v in valores) + "]"


def rect_overlay(nombre, visible):
    return C(nombre, "Rectangle@2.3.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": "RGBA(0, 0, 0, 0.35)",
                                          "Height": "Parent.Height", "Width": "Parent.Width", "Visible": visible})
