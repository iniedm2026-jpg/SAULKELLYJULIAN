# -*- coding: utf-8 -*-
"""Genera la nueva versión de scrEditorImagenFinal_2 (zoom de solo vista + símbolos) a partir del respaldo."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

ORIGEN = "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrEditorImagenFinal_2.pa.yaml"
SIMBOLOS_VIEJOS = '"lector", "contacto", "camara", "camaraI",\n'
COLOR_BIO = "#FF69B4"

# Bloque reutilizable: fija los trazos del lápiz pendientes en la vista actual (antes de mover la vista).
def fijar_trazos(ind):
    s = " " * ind
    return (
        f"{s}// Si hay trazos del lápiz sin fijar, se fijan en la vista actual antes\n"
        f"{s}// de moverla; si no, quedarían desplazados respecto a la imagen.\n"
        f"{s}If(\n"
        f"{s}    gblHerramienta = \"pen\",\n"
        f"{s}    Collect(\n"
        f"{s}        colTrazos,\n"
        f"{s}        {{\n"
        f"{s}            Id: CountRows(colTrazos) + 1,\n"
        f"{s}            Uri: With(\n"
        f"{s}                {{ j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) }},\n"
        f"{s}                Mid(j, 2, Len(j) - 2)\n"
        f"{s}            ),\n"
        f"{s}            RX: gblVisX, RY: gblVisY,\n"
        f"{s}            RW: gblVisW, RH: gblVisH\n"
        f"{s}        }}\n"
        f"{s}    );\n"
        f"{s}    Reset(penTrazos_3)\n"
        f"{s});\n"
    )


# Bloque reutilizable: fija la vista a partir de un factor z y un centro (cxz, cyz) dentro del recorte.
def fijar_vista(ind, z, cx, cy):
    s = " " * ind
    return (
        f"{s}With(\n"
        f"{s}    {{\n"
        f"{s}        z: {z},\n"
        f"{s}        cxz: {cx},\n"
        f"{s}        cyz: {cy}\n"
        f"{s}    }},\n"
        f"{s}    If(\n"
        f"{s}        z <= 1,\n"
        f"{s}        Set(gblZoom, 1);\n"
        f"{s}        Set(gblVisX, gblRecX);\n"
        f"{s}        Set(gblVisY, gblRecY);\n"
        f"{s}        Set(gblVisW, gblRecW);\n"
        f"{s}        Set(gblVisH, gblRecH),\n"
        f"{s}        With(\n"
        f"{s}            {{ wz: gblRecW / z, hz: gblRecH / z }},\n"
        f"{s}            Set(gblZoom, z);\n"
        f"{s}            Set(gblVisW, Round(wz, 0));\n"
        f"{s}            Set(gblVisH, Round(hz, 0));\n"
        f"{s}            Set(gblVisX, Round(Max(gblRecX, Min(cxz - wz / 2, gblRecX + gblRecW - wz)), 0));\n"
        f"{s}            Set(gblVisY, Round(Max(gblRecY, Min(cyz - hz / 2, gblRecY + gblRecH - hz)), 0))\n"
        f"{s}        )\n"
        f"{s}    )\n"
        f"{s})"
    )


def boton(nombre, texto, onselect, tooltip, ancho, deshabilitar_sin_zoom=False, primario=False, display=None):
    """Botón con el mismo estilo que los de ctnAcciones_3."""
    ind = " " * 36
    lineas = [
        f"                              - {nombre}:",
        "                                  Control: Classic/Button@2.2.0",
        "                                  Properties:",
        "                                    BorderColor: =RGBA(0, 62, 108, 1)",
        f"                                    Color: ={'RGBA(255, 255, 255, 1)' if primario else 'RGBA(0, 62, 108, 1)'}",
    ]
    if display:
        lineas.append(f"                                    DisplayMode: ={display}")
    elif deshabilitar_sin_zoom:
        lineas.append("                                    DisplayMode: =If(gblZoom > 1 && !IsBlank(gblBase64), DisplayMode.Edit, DisplayMode.Disabled)")
    else:
        lineas.append("                                    DisplayMode: =If(IsBlank(gblBase64), DisplayMode.Disabled, DisplayMode.Edit)")
    lineas += [
        f"                                    Fill: ={'RGBA(0, 62, 108, 1)' if primario else 'RGBA(255, 255, 255, 1)'}",
        "                                    Font: =Font.'Segoe UI'",
        "                                    Height: =34",
        "                                    OnSelect: |-",
    ]
    cuerpo = onselect.strip("\n").split("\n")
    lineas.append(f"{ind}  ={cuerpo[0]}")
    lineas += [f"{ind}  {l}" if l else "" for l in cuerpo[1:]]
    lineas += [
        "                                    RadiusBottomLeft: =6",
        "                                    RadiusBottomRight: =6",
        "                                    RadiusTopLeft: =6",
        "                                    RadiusTopRight: =6",
        "                                    Size: =11",
        "                                    Text: |-",
        f"                                      =\"{texto}\"",
        "                                    Tooltip: |-",
        f"                                      =\"{tooltip}\"",
        f"                                    Width: ={ancho}",
    ]
    return "\n".join(lineas) + "\n"


def onselect_zoom(z_expr, estado):
    return (
        fijar_trazos(0)
        + fijar_vista(0, z_expr, "gblVisX + gblVisW / 2", "gblVisY + gblVisH / 2") + ";\n"
        + "Set(gblHayP1, false);\n"
        + f"Set(gblEstado, {estado})"
    )


def onselect_pan(eje, signo):
    if eje == "x":
        mover = f"Set(gblVisX, Round(Max(gblRecX, Min(gblVisX {signo} gblVisW / 4, gblRecX + gblRecW - gblVisW)), 0));\n"
    else:
        mover = f"Set(gblVisY, Round(Max(gblRecY, Min(gblVisY {signo} gblVisH / 4, gblRecY + gblRecH - gblVisH)), 0));\n"
    return fijar_trazos(0) + mover + "Set(gblHayP1, false)"


def barra_zoom():
    ini = (
        "                        - ctnZoom_3:\n"
        "                            Control: GroupContainer@1.5.0\n"
        "                            Variant: AutoLayout\n"
        "                            Properties:\n"
        "                              FillPortions: =0\n"
        "                              Height: =40\n"
        "                              LayoutAlignItems: =LayoutAlignItems.Center\n"
        "                              LayoutDirection: =LayoutDirection.Horizontal\n"
        "                              LayoutGap: =6\n"
        "                            Children:\n"
        "                              - lblZoom_3:\n"
        "                                  Control: Label@2.5.1\n"
        "                                  Properties:\n"
        "                                    Color: =RGBA(0, 48, 84, 1)\n"
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    FontWeight: =FontWeight.Semibold\n"
        "                                    Height: =34\n"
        "                                    Size: =11\n"
        "                                    Text: |-\n"
        "                                      =\"Zoom: \" & Round(gblZoom * 100, 0) & \" %\"\n"
        "                                    Width: =100\n"
    )
    b = ""
    b += boton("btnZoomMenos_3", "−", onselect_zoom("gblZoom / 1.5", "\"Zoom \" & Round(gblZoom * 100, 0) & \" % (solo vista).\""), "Alejar (solo cambia la vista)", 40, deshabilitar_sin_zoom=True)
    b += boton("btnZoomMas_3", "+", onselect_zoom("Min(gblZoom * 1.5, 8)", "\"Zoom \" & Round(gblZoom * 100, 0) & \" % (solo vista; la imagen no se modifica).\""), "Acercar (solo cambia la vista; la imagen no se modifica)", 40, display="If(IsBlank(gblBase64) || gblZoom >= 8, DisplayMode.Disabled, DisplayMode.Edit)")
    b += boton("btnZoom100_3", "100 %", onselect_zoom("1", "\"Vista completa (100 %).\""), "Volver a ver la imagen completa", 70, deshabilitar_sin_zoom=True)
    b += boton("btnPanIzq_3", "◀", onselect_pan("x", "-"), "Mover la vista a la izquierda", 40, deshabilitar_sin_zoom=True)
    b += boton("btnPanArr_3", "▲", onselect_pan("y", "-"), "Mover la vista hacia arriba", 40, deshabilitar_sin_zoom=True)
    b += boton("btnPanAba_3", "▼", onselect_pan("y", "+"), "Mover la vista hacia abajo", 40, deshabilitar_sin_zoom=True)
    b += boton("btnPanDer_3", "▶", onselect_pan("x", "+"), "Mover la vista a la derecha", 40, deshabilitar_sin_zoom=True)
    fin = (
        "                              - lblZoomAyuda_3:\n"
        "                                  Control: Label@2.5.1\n"
        "                                  Properties:\n"
        "                                    Color: =RGBA(96, 94, 92, 1)\n"
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    Height: =34\n"
        "                                    LayoutMinWidth: =120\n"
        "                                    FillPortions: =1\n"
        "                                    Size: =9\n"
        "                                    Text: |-\n"
        "                                      =If(\n"
        "                                          gblZoom > 1,\n"
        "                                          \"Vista ampliada: solo cambia lo que ves; la imagen guardada no se modifica.\",\n"
        "                                          \"Para ampliar una zona: botón + o herramienta 'Zoom (ver)'.\"\n"
        "                                      )\n"
    )
    return ini + b + fin


# galSimbolos_3.OnSelect: antes de cambiar a un símbolo se fija la tinta pendiente del lápiz.
SIMBOLOS_ONSELECT = (
    "// Si se viene del lápiz, la tinta sin fijar se fija ahora con la vista actual: si quedara\n"
    "// pendiente, un zoom posterior la desplazaría al fijarla con otra vista.\n"
    "If(\n"
    "    gblHerramienta = \"pen\",\n"
    "    Collect(\n"
    "        colTrazos,\n"
    "        {\n"
    "            Id: CountRows(colTrazos) + 1,\n"
    "            Uri: With(\n"
    "                { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },\n"
    "                Mid(j, 2, Len(j) - 2)\n"
    "            ),\n"
    "            RX: gblVisX, RY: gblVisY,\n"
    "            RW: gblVisW, RH: gblVisH\n"
    "        }\n"
    "    );\n"
    "    Reset(penTrazos_3)\n"
    ");\n"
    "Set(gblHerramienta, ThisItem.Cod);\n"
    "Set(gblSimNombre, ThisItem.Nom);\n"
    "Set(gblSimColor, ThisItem.Col);\n"
    "Set(gblHayP1, false);\n"
    "Set(\n"
    "    gblEstado,\n"
    "    \"Toca una celda para colocar: \" & ThisItem.Nom\n"
    ")"
)
SIMBOLOS_ONSELECT_ORIGINAL = (
    "                              OnSelect: |-\n"
    "                                =Set(gblHerramienta, ThisItem.Cod);\n"
    "                                Set(gblSimNombre, ThisItem.Nom);\n"
    "                                Set(gblSimColor, ThisItem.Col);\n"
    "                                Set(gblHayP1, false);\n"
    "                                Set(\n"
    "                                    gblEstado,\n"
    "                                    \"Toca una celda para colocar: \" & ThisItem.Nom\n"
    "                                )\n"
)


def propiedad_formula(nombre, texto, n):
    """Propiedad en bloque |-: 'nombre: |-' a n espacios y la fórmula a n + 2."""
    lineas = texto.strip("\n").split("\n")
    s = " " * (n + 2)
    return (" " * n + f"{nombre}: |-\n" + s + "=" + lineas[0] + "\n"
            + "".join((s + l if l else "") + "\n" for l in lineas[1:]))


# Botón del panel de herramientas que abre la copia con la herramienta Mover.
def boton_abrir_mover():
    return (
        "                        - btnAbrirMover_3:\n"
        "                            Control: Classic/Button@2.2.0\n"
        "                            Properties:\n"
        "                              BorderColor: =RGBA(0, 62, 108, 1)\n"
        "                              Color: =RGBA(0, 62, 108, 1)\n"
        "                              DisplayMode: =If(IsBlank(gblBase64), DisplayMode.Disabled, DisplayMode.Edit)\n"
        "                              Fill: =RGBA(232, 244, 252, 1)\n"
        "                              FillPortions: =0\n"
        "                              Font: =Font.'Segoe UI'\n"
        "                              FontWeight: =FontWeight.Semibold\n"
        "                              Height: =34\n"
        "                              HoverFill: =RGBA(205, 230, 247, 1)\n"
        + propiedad_formula("OnSelect", ONSELECT_ABRIR_MOVER, 30) +
        "                              RadiusBottomLeft: =6\n"
        "                              RadiusBottomRight: =6\n"
        "                              RadiusTopLeft: =6\n"
        "                              RadiusTopRight: =6\n"
        "                              Size: =10\n"
        "                              Text: =\"Mover símbolos con el mouse ▸\"\n"
        "                              Tooltip: =\"Abre una copia del editor con la herramienta Mover. Conserva la imagen, las formas, el recorte y el zoom.\"\n"
    )


# Botón del editor normal que abre la copia con la herramienta "Mover" (scrEditorImagenMover).
ONSELECT_ABRIR_MOVER = (
    "// Abre la copia del editor con la herramienta Mover. La imagen, las formas, el\n"
    "// recorte y el zoom son variables y colecciones globales: la copia los conserva.\n"
    "// Antes se fijan los trazos del lápiz que todavía no se hayan fijado.\n"
    "If(\n"
    "    gblHerramienta = \"pen\",\n"
    "    Collect(\n"
    "        colTrazos,\n"
    "        {\n"
    "            Id: CountRows(colTrazos) + 1,\n"
    "            Uri: With(\n"
    "                { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },\n"
    "                Mid(j, 2, Len(j) - 2)\n"
    "            ),\n"
    "            RX: gblVisX, RY: gblVisY,\n"
    "            RW: gblVisW, RH: gblVisH\n"
    "        }\n"
    "    );\n"
    "    Reset(penTrazos_3)\n"
    ");\n"
    "Set(gblHayP1, false);\n"
    "Navigate(\n"
    "    scrEditorImagenMover,\n"
    "    ScreenTransition.None,\n"
    "    {\n"
    "        varDisplayName: varDisplayName,\n"
    "        varProyIDeditado: varProyIDeditado,\n"
    "        varIdentifier: varIdentifier,\n"
    "        PDForIMG: PDForIMG,\n"
    "        PDFIdentifier: PDFIdentifier,\n"
    "        rutaPdfPrev: rutaPdfPrev\n"
    "    }\n"
    ")"
)


def construir():
    t = open(ORIGEN, encoding="utf-8").read()
    cambios = []

    # 1) OnVisible: estado inicial del zoom.
    cambios.append((
        "        Set(gblRecH, gblLienzoH);\n        Set(gblCelda, 20);\n",
        "        Set(gblRecH, gblLienzoH);\n"
        "        // ---- Zoom de solo vista ----\n"
        "        // gblVis* es la ventana que se VE en pantalla, siempre dentro del\n"
        "        // recorte gblRec*. Con gblZoom = 1 coincide con el recorte y todo\n"
        "        // funciona igual que antes. El archivo final usa siempre gblRec*\n"
        "        // (lblSvg_3), asi que el zoom nunca modifica la imagen.\n"
        "        Set(gblZoom, 1);\n"
        "        Set(gblVisX, 0);\n"
        "        Set(gblVisY, 0);\n"
        "        Set(gblVisW, gblLienzoW);\n"
        "        Set(gblVisH, gblLienzoH);\n"
        "        Set(gblCelda, 20);\n",
    ))

    # 2) Timer3.OnTimerEnd: al montar el lienzo la vista vuelve a 1x.
    cambios.append((
        "              Set(\n                  gblRecH,\n                  gblAlto\n              );\n              Set(\n                  gblTam,",
        "              Set(\n                  gblRecH,\n                  gblAlto\n              );\n"
        "              Set(gblZoom, 1);\n"
        "              Set(gblVisX, 0);\n"
        "              Set(gblVisY, 0);\n"
        "              Set(gblVisW, gblAncho);\n"
        "              Set(gblVisH, gblAlto);\n"
        "              Set(\n                  gblTam,",
    ))

    # 3) btnCelda_3: los toques se traducen con la ventana visible (gblVis*).
    viejo_map = (
        "                                                              px: gblRecX + (col + 0.5) * gblRecW / nc,\n"
        "                                                              py: gblRecY + (fil + 0.5) * gblRecH / nf,\n"
    )
    nuevo_map = (
        "                                                              // Con zoom, la rejilla cubre solo la ventana\n"
        "                                                              // visible (gblVis*). Con zoom 1x gblVis* = gblRec*.\n"
        "                                                              px: gblVisX + (col + 0.5) * gblVisW / nc,\n"
        "                                                              py: gblVisY + (fil + 0.5) * gblVisH / nf,\n"
    )
    cambios.append((viejo_map, nuevo_map))
    cambios.append((
        "                                                              sx1: gblRecX +\n"
        "                                                                   Min(gblP1Col, col) * gblRecW / nc,\n"
        "                                                              sx2: gblRecX +\n"
        "                                                                   (Max(gblP1Col, col) + 1) * gblRecW / nc,\n"
        "                                                              sy1: gblRecY +\n"
        "                                                                   Min(gblP1Fil, fil) * gblRecH / nf,\n"
        "                                                              sy2: gblRecY +\n"
        "                                                                   (Max(gblP1Fil, fil) + 1) * gblRecH / nf\n",
        "                                                              sx1: gblVisX +\n"
        "                                                                   Min(gblP1Col, col) * gblVisW / nc,\n"
        "                                                              sx2: gblVisX +\n"
        "                                                                   (Max(gblP1Col, col) + 1) * gblVisW / nc,\n"
        "                                                              sy1: gblVisY +\n"
        "                                                                   Min(gblP1Fil, fil) * gblVisH / nf,\n"
        "                                                              sy2: gblVisY +\n"
        "                                                                   (Max(gblP1Fil, fil) + 1) * gblVisH / nf\n",
    ))
    # Símbolos: misma lista + biométrico (el tamaño sigue usando gblRec*: no depende del zoom).
    cambios.append((
        "                                                      gblHerramienta in [\n"
        "                                                          \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                                          \"teclado\", \"sirena\", \"presencia\"\n"
        "                                                      ],\n",
        "                                                      gblHerramienta in [\n"
        "                                                          \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                                          \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
        "                                                      ],\n",
    ))
    cambios.append((
        "                                                              W: Round(gblRecW / nc, 0),\n"
        "                                                              H: Round(gblRecH / nf, 0),\n",
        "                                                              // Tamano de una celda a zoom 1x (no cambia con el zoom).\n"
        "                                                              W: Round(gblRecW / nc, 0),\n"
        "                                                              H: Round(gblRecH / nf, 0),\n",
    ))
    # Recorte: la vista vuelve a 1x. Zoom a zona: rama nueva (solo vista).
    cambios.append((
        "                                                      Set(gblRecH, Max(sy2 - sy1, 80));\n"
        "                                                      Set(gblHayP1, false);\n"
        "                                                      Set(gblEstado, \"Recorte aplicado. 'Borrar todo' lo deshace.\"),\n",
        "                                                      Set(gblRecH, Max(sy2 - sy1, 80));\n"
        "                                                      // El recorte cambia el encuadre: la vista vuelve a 1x.\n"
        "                                                      Set(gblZoom, 1);\n"
        "                                                      Set(gblVisX, gblRecX);\n"
        "                                                      Set(gblVisY, gblRecY);\n"
        "                                                      Set(gblVisW, gblRecW);\n"
        "                                                      Set(gblVisH, gblRecH);\n"
        "                                                      Set(gblHayP1, false);\n"
        "                                                      Set(gblEstado, \"Recorte aplicado. 'Borrar todo' lo deshace.\"),\n"
        "\n"
        "                                                      // Zoom a una zona (herramienta 'Zoom (ver)'): SOLO cambia lo\n"
        "                                                      // que se ve. No toca gblRec*, colFormas ni el archivo final.\n"
        "                                                      gblHerramienta = \"zoom\",\n"
        + fijar_vista(
            54,
            "Min(Max(Min(gblRecW / Max(sx2 - sx1, 1), gblRecH / Max(sy2 - sy1, 1)), 1), 8)",
            "(sx1 + sx2) / 2",
            "(sy1 + sy2) / 2",
        ) + ";\n"
        "                                                      Set(gblHayP1, false);\n"
        "                                                      Set(\n"
        "                                                          gblEstado,\n"
        "                                                          \"Zoom \" & Round(gblZoom * 100, 0) &\n"
        "                                                          \" % (solo vista; la imagen no se modifica). Usa '100 %' para volver.\"\n"
        "                                                      ),\n",
    ))

    # 4) Trazos del lápiz: se guardan con la ventana visible (4 lugares idénticos).
    viejo_rx = (
        "                                              RX: gblRecX, RY: gblRecY,\n"
        "                                              RW: gblRecW, RH: gblRecH\n"
    )
    assert t.count(viejo_rx) == 4, t.count(viejo_rx)
    t = t.replace(viejo_rx,
                  "                                              RX: gblVisX, RY: gblVisY,\n"
                  "                                              RW: gblVisW, RH: gblVisH\n")

    # 5) Borrar todo: también deshace el zoom.
    cambios.append((
        "                                      Set(gblRecH, gblAlto);\n"
        "                                      Set(gblEstado, \"Lienzo limpio y recorte deshecho.\")\n",
        "                                      Set(gblRecH, gblAlto);\n"
        "                                      Set(gblZoom, 1);\n"
        "                                      Set(gblVisX, 0);\n"
        "                                      Set(gblVisY, 0);\n"
        "                                      Set(gblVisW, gblAncho);\n"
        "                                      Set(gblVisH, gblAlto);\n"
        "                                      Set(gblEstado, \"Lienzo limpio, recorte y zoom deshechos.\")\n",
    ))

    # 6) Guardar edición: la miniatura usa siempre la imagen completa (sin zoom).
    cambios.append((
        "                                              Uri: imgLienzo_3.Image,\n",
        "                                              // Imagen completa, sin el zoom de pantalla.\n"
        "                                              Uri: \"data:image/svg+xml;utf8,\" & EncodeUrl(lblSvg_3.Text),\n",
    ))

    # 7) Lienzo visible: mismo SVG con la cabecera cambiada al zoom.
    cambios.append((
        "                                      If(\n"
        "                                          IsBlank(gblBase64),\n"
        "                                          \"\",\n"
        "                                          \"data:image/svg+xml;utf8,\" & EncodeUrl(lblSvg_3.Text)\n"
        "                                      )\n"
        "                                    ImagePosition: =ImagePosition.Fill\n",
        "                                      //\n"
        "                                      // Zoom de solo vista: con gblZoom > 1 se reemplaza solo la\n"
        "                                      // cabecera <svg ...> para que el viewBox muestre la ventana\n"
        "                                      // gblVis*. El contenido es el mismo y el archivo final sigue\n"
        "                                      // saliendo de lblSvg_3.Text, sin zoom.\n"
        "                                      If(\n"
        "                                          IsBlank(gblBase64),\n"
        "                                          \"\",\n"
        "                                          \"data:image/svg+xml;utf8,\" &\n"
        "                                          EncodeUrl(\n"
        "                                              If(\n"
        "                                                  gblZoom <= 1,\n"
        "                                                  lblSvg_3.Text,\n"
        "                                                  \"<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' \" &\n"
        "                                                  \"width='\" & Round(gblVisW, 0) & \"' height='\" & Round(gblVisH, 0) &\n"
        "                                                  \"' viewBox='\" & Round(gblVisX, 0) & \" \" & Round(gblVisY, 0) & \" \" &\n"
        "                                                  Round(gblVisW, 0) & \" \" & Round(gblVisH, 0) & \"'>\" &\n"
        "                                                  // Contenido de siempre, sin su etiqueta de cierre </svg>.\n"
        "                                                  With(\n"
        "                                                      { t: lblSvg_3.Text, a: Find(\">\", lblSvg_3.Text) },\n"
        "                                                      Mid(t, a + 1, Len(t) - a - 6)\n"
        "                                                  ) &\n"
        "                                                  // Cruz del primer punto, proporcional a la vista.\n"
        "                                                  If(\n"
        "                                                      !gblHayP1,\n"
        "                                                      \"\",\n"
        "                                                      With(\n"
        "                                                          {\n"
        "                                                              mx: Round(gblP1X, 0),\n"
        "                                                              my: Round(gblP1Y, 0),\n"
        "                                                              mr: Max(Round(Max(gblVisW, gblVisH) / 60, 0), 1),\n"
        "                                                              mg: Max(Round(Max(gblVisW, gblVisH) / 400, 0), 1)\n"
        "                                                          },\n"
        "                                                          \"<circle cx='\" & mx & \"' cy='\" & my & \"' r='\" & mr &\n"
        "                                                          \"' fill='none' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\" &\n"
        "                                                          \"<line x1='\" & (mx - mr) & \"' y1='\" & my & \"' x2='\" & (mx + mr) &\n"
        "                                                          \"' y2='\" & my & \"' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\" &\n"
        "                                                          \"<line x1='\" & mx & \"' y1='\" & (my - mr) & \"' x2='\" & mx &\n"
        "                                                          \"' y2='\" & (my + mr) & \"' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\"\n"
        "                                                      )\n"
        "                                                  ) &\n"
        "                                                  // Rejilla alineada con las celdas que se tocan (ventana visible).\n"
        "                                                  If(\n"
        "                                                      !gblVerRejilla,\n"
        "                                                      \"\",\n"
        "                                                      With(\n"
        "                                                          {\n"
        "                                                              nc: Max(RoundDown(Self.Width / gblCelda, 0), 1),\n"
        "                                                              nf: Max(RoundDown(Self.Height / gblCelda, 0), 1),\n"
        "                                                              gl: Max(Round(gblVisW / Max(Self.Width, 1), 0), 1)\n"
        "                                                          },\n"
        "                                                          Concat(\n"
        "                                                              Sequence(nc + 1, 0),\n"
        "                                                              \"<line x1='\" & Round(gblVisX + Value * gblVisW / nc, 0) &\n"
        "                                                              \"' y1='\" & Round(gblVisY, 0) &\n"
        "                                                              \"' x2='\" & Round(gblVisX + Value * gblVisW / nc, 0) &\n"
        "                                                              \"' y2='\" & Round(gblVisY + gblVisH, 0) &\n"
        "                                                              \"' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='\" & gl & \"'/>\",\n"
        "                                                              \"\"\n"
        "                                                          ) &\n"
        "                                                          Concat(\n"
        "                                                              Sequence(nf + 1, 0),\n"
        "                                                              \"<line x1='\" & Round(gblVisX, 0) &\n"
        "                                                              \"' y1='\" & Round(gblVisY + Value * gblVisH / nf, 0) &\n"
        "                                                              \"' x2='\" & Round(gblVisX + gblVisW, 0) &\n"
        "                                                              \"' y2='\" & Round(gblVisY + Value * gblVisH / nf, 0) &\n"
        "                                                              \"' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='\" & gl & \"'/>\",\n"
        "                                                              \"\"\n"
        "                                                          )\n"
        "                                                      )\n"
        "                                                  ) &\n"
        "                                                  \"</svg>\"\n"
        "                                              )\n"
        "                                          )\n"
        "                                      )\n"
        "                                    ImagePosition: =ImagePosition.Fill\n",
    ))
    cambios.append((
        "                                      =!IsBlank(gblBase64) &&\n"
        "                                      gblRecX = 0 && gblRecY = 0 &&\n"
        "                                      gblRecW = gblAncho && gblRecH = gblAlto\n",
        "                                      =!IsBlank(gblBase64) &&\n"
        "                                      gblRecX = 0 && gblRecY = 0 &&\n"
        "                                      gblRecW = gblAncho && gblRecH = gblAlto &&\n"
        "                                      gblZoom <= 1\n",
    ))

    # Lápiz: con zoom, el trazo se dibuja más grueso en pantalla para que en la imagen final
    # mida lo mismo que a 100 % (el PNG del lápiz se coloca en la ventana visible, más chica).
    cambios.append((
        "                                    ShowControls: =false\n"
        "                                    Size: =gblGrosor\n",
        "                                    ShowControls: =false\n"
        "                                    Size: =gblGrosor * Max(Coalesce(gblZoom, 1), 1)\n",
    ))

    # 8) Barra de zoom debajo del lienzo.
    cambios.append((
        "                        - lblDiag_3:\n",
        barra_zoom() + "                        - lblDiag_3:\n",
    ))
    cambios.append((
        "                                \"rec \" & Round(gblRecX, 0) & \",\" & Round(gblRecY, 0) &\n"
        "                                \"  \" & Round(gblRecW, 0) & \"x\" & Round(gblRecH, 0) &\n",
        "                                \"rec \" & Round(gblRecX, 0) & \",\" & Round(gblRecY, 0) &\n"
        "                                \"  \" & Round(gblRecW, 0) & \"x\" & Round(gblRecH, 0) &\n"
        "                                \"  | vista \" & Round(gblVisX, 0) & \",\" & Round(gblVisY, 0) &\n"
        "                                \"  \" & Round(gblVisW, 0) & \"x\" & Round(gblVisH, 0) &\n"
        "                                \" (\" & Round(gblZoom * 100, 0) & \" %)\" &\n",
    ))

    # 9) Herramienta 'Zoom (ver)' junto a 'Recortar'.
    cambios.append((
        "                                    { Cod: \"crop\",    Nom: \"Recortar\" },\n"
        "                                    { Cod: \"pen\",     Nom: \"Lápiz\" }\n",
        "                                    { Cod: \"crop\",    Nom: \"Recortar\" },\n"
        "                                    { Cod: \"pen\",     Nom: \"Lápiz\" },\n"
        "                                    { Cod: \"zoom\",    Nom: \"Zoom (ver)\" }\n",
    ))
    cambios.append((
        "                                              \"crop\",   \"Toca dos esquinas para recortar.\",\n",
        "                                              \"crop\",   \"Toca dos esquinas para recortar.\",\n"
        "                                              \"zoom\",   \"Toca dos esquinas de la zona a ampliar. Solo cambia la vista; la imagen no se modifica.\",\n",
    ))

    # 10) Símbolos: renombres y lector biométrico.
    cambios.append(("                                        Nom: \"Cámara fija - Exterior\",\n",
                    "                                        Nom: \"Cámara fija\",\n"))
    cambios.append(("                                        Nom: \"Cámara fija - Interior\",\n",
                    "                                        Nom: \"Cámara PTZ\",\n"))
    cambios.append((
        "                                        Icono: \"<circle cx='22' cy='22' r='12' fill='none' stroke='#FFFFFF' stroke-width='7'/><circle cx='22' cy='22' r='15' fill='none' stroke='#000000' stroke-width='2'/><circle cx='22' cy='22' r='8' fill='none' stroke='#000000' stroke-width='2'/>\"\n"
        "                                    }\n"
        "                                )\n",
        "                                        Icono: \"<circle cx='22' cy='22' r='12' fill='none' stroke='#FFFFFF' stroke-width='7'/><circle cx='22' cy='22' r='15' fill='none' stroke='#000000' stroke-width='2'/><circle cx='22' cy='22' r='8' fill='none' stroke='#000000' stroke-width='2'/>\"\n"
        "                                    },\n"
        "                                    {\n"
        "                                        Cod: \"biometrico\",\n"
        "                                        Nom: \"Lector biométrico\",\n"
        f"                                        Col: \"{COLOR_BIO}\",\n"
        f"                                        Icono: \"<rect x='7' y='7' width='30' height='30' fill='{COLOR_BIO}' stroke='#000000' stroke-width='2'/><text x='22' y='23' font-family='Segoe UI, Arial, sans-serif' font-size='20' font-weight='bold' fill='#000000' text-anchor='middle' dominant-baseline='central'>B</text>\"\n"
        "                                    }\n"
        "                                )\n",
    ))
    cambios.append((
        "                              TemplateSize: =46\n"
        "                              Width: =Parent.Width-200\n",
        "                              TemplateSize: =46\n"
        "                              Width: =Parent.Width-200\n",
    ))
    cambios.append((
        "                              FillPortions: =0\n"
        "                              Height: =296\n",
        "                              FillPortions: =0\n"
        "                              Height: =392\n",
    ))

    # sldSimTam_3 (DisplayMode y OnChange), título de la leyenda y leyenda del SVG: + biométrico
    viejo_lista = (
        "                                    LookUp(colFormas, Id = gblSel, Tipo) in [\n"
        "                                        \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                        \"teclado\", \"sirena\", \"presencia\"\n"
        "                                    ],\n"
    )
    assert t.count(viejo_lista) == 2, t.count(viejo_lista)
    t = t.replace(viejo_lista,
                  "                                    LookUp(colFormas, Id = gblSel, Tipo) in [\n"
                  "                                        \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
                  "                                        \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
                  "                                    ],\n")
    cambios.append((
        "                                            Tipo in [\n"
        "                                                \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                                \"teclado\", \"sirena\", \"presencia\"\n"
        "                                            ]\n",
        "                                            Tipo in [\n"
        "                                                \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                                \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
        "                                            ]\n",
    ))
    cambios.append((
        "                                      Tipo in [\n"
        "                                          \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                          \"teclado\", \"sirena\", \"presencia\"\n"
        "                                      ]\n",
        "                                      Tipo in [\n"
        "                                          \"lector\", \"contacto\", \"camara\", \"camaraI\",\n"
        "                                          \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
        "                                      ]\n",
    ))

    # galSimbolos_3: fija la tinta pendiente del lápiz antes de cambiar a un símbolo.
    cambios.append((SIMBOLOS_ONSELECT_ORIGINAL,
                    propiedad_formula("OnSelect", SIMBOLOS_ONSELECT, 30)))

    # Botón que abre la copia con la herramienta Mover: en el panel de herramientas, bajo la lista de
    # herramientas (en la barra del zoom no cabía en pantallas de 1366 px).
    cambios.append(("                        - lblColorTit_3:\n",
                    boton_abrir_mover() + "                        - lblColorTit_3:\n"))

    # sldSimTam_3: solo escribe si el valor cambió de verdad. Su Reset (gblPulso, al elegir una forma)
    # dispara OnChange y, sin esta guarda, volvía cuadrado un símbolo deformado con Ancho/Alto.
    cambios.append((
        "                                        \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
        "                                    ],\n"
        "                                    Patch(\n"
        "                                        colFormas,\n"
        "                                        LookUp(colFormas, Id = gblSel),\n"
        "                                        { W: sldSimTam_3.Value, H: sldSimTam_3.Value }\n",
        "                                        \"teclado\", \"sirena\", \"presencia\", \"biometrico\"\n"
        "                                    ] &&\n"
        "                                    // Solo si el valor cambió de verdad (el Reset por gblPulso\n"
        "                                    // también dispara OnChange).\n"
        "                                    sldSimTam_3.Value <> Abs(LookUp(colFormas, Id = gblSel, W)),\n"
        "                                    Patch(\n"
        "                                        colFormas,\n"
        "                                        LookUp(colFormas, Id = gblSel),\n"
        "                                        { W: sldSimTam_3.Value, H: sldSimTam_3.Value }\n",
    ))

    # 11) lblSvg_3 (archivo final): con zoom no lleva la cruz del primer punto ni la rejilla de ayuda;
    #     esas dos capas las dibuja imgLienzo_3 sobre la vista ampliada. A zoom 1x queda igual que antes.
    # cruz del primer punto
    cambios.append((
        "                  If(\n"
        "                      !gblHayP1,\n"
        "                      \"\",\n"
        "                      With(\n"
        "                          {\n"
        "                              mx: Round(gblP1X, 0),\n",
        "                  // Con zoom, la cruz y la rejilla las dibuja imgLienzo_3 sobre la vista\n"
        "                  // ampliada: asi el archivo final no depende del zoom.\n"
        "                  If(\n"
        "                      !gblHayP1 || gblZoom > 1,\n"
        "                      \"\",\n"
        "                      With(\n"
        "                          {\n"
        "                              mx: Round(gblP1X, 0),\n",
    ))
    # rejilla de ayuda
    cambios.append((
        "                  If(\n"
        "                      !gblVerRejilla,\n"
        "                      \"\",\n"
        "                      With(\n"
        "                          {\n"
        "                              nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),\n",
        "                  If(\n"
        "                      !gblVerRejilla || gblZoom > 1,\n"
        "                      \"\",\n"
        "                      With(\n"
        "                          {\n"
        "                              nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),\n",
    ))
    # leyenda: el ancho de la caja medía el texto de la PRIMERA forma (ThisRecord era el del LookUp)
    cambios.append((
        "                                          largo: Max(\n"
        "                                              sim,\n"
        "                                              Len(\n"
        "                                                  LookUp(\n"
        "                                                      colFormas,\n"
        "                                                      Tipo = ThisRecord.Tipo,\n"
        "                                                      Texto\n"
        "                                                  )\n"
        "                                              )\n"
        "                                          )\n",
        "                                          largo: Max(\n"
        "                                              sim As s,\n"
        "                                              Len(\n"
        "                                                  LookUp(\n"
        "                                                      colFormas,\n"
        "                                                      Tipo = s.Value,\n"
        "                                                      Texto\n"
        "                                                  )\n"
        "                                              )\n"
        "                                          )\n",
    ))
    # Dibujo del lector biométrico sobre la imagen (antes de la rama vacía final del Switch de formas).
    cambios.append((
        "                                  \"<circle cx='\" & x1 & \"' cy='\" & y1 & \"' r='\" & ri &\n"
        "                                  \"' fill='none' stroke='#000000' stroke-width='\" & bw & \"'/>\"\n"
        "                              ),\n"
        "\n"
        "                              \"\"\n",
        "                                  \"<circle cx='\" & x1 & \"' cy='\" & y1 & \"' r='\" & ri &\n"
        "                                  \"' fill='none' stroke='#000000' stroke-width='\" & bw & \"'/>\"\n"
        "                              ),\n"
        "\n"
        "                              // Lector biometrico: cuadrado rosado con una B negra al centro.\n"
        "                              \"biometrico\",\n"
        "                              \"<rect x='\" & Round(x1 - s / 2, 0) &\n"
        "                              \"' y='\" & Round(y1 - sh / 2, 0) &\n"
        "                              \"' width='\" & s & \"' height='\" & sh &\n"
        "                              \"' fill='\" & col & \"' fill-opacity='\" & op &\n"
        "                              \"' stroke='#000000' stroke-width='\" & bw & \"'/>\" &\n"
        "                              \"<text x='\" & x1 & \"' y='\" & y1 &\n"
        "                              \"' font-family='Segoe UI, Arial, sans-serif' font-size='\" &\n"
        "                              Max(Round(Min(s, sh) * 70 / 100, 0), 4) &\n"
        "                              \"' font-weight='bold' fill='#000000' text-anchor='middle'\" &\n"
        "                              \" dominant-baseline='central'>B</text>\",\n"
        "\n"
        "                              \"\"\n",
    ))
    # Icono del lector biométrico en la leyenda.
    cambios.append((
        "                                                              \"<circle cx='\" & icx & \"' cy='\" & iy &\n"
        "                                                              \"' r='\" & Round(h / 2, 0) &\n"
        "                                                              \"' fill='none' stroke='#000000' stroke-width='\" &\n"
        "                                                              b & \"'/>\",\n"
        "\n"
        "                                                              \"\"\n",
        "                                                              \"<circle cx='\" & icx & \"' cy='\" & iy &\n"
        "                                                              \"' r='\" & Round(h / 2, 0) &\n"
        "                                                              \"' fill='none' stroke='#000000' stroke-width='\" &\n"
        "                                                              b & \"'/>\",\n"
        "\n"
        "                                                              \"biometrico\",\n"
        "                                                              \"<rect x='\" & (icx - h) &\n"
        "                                                              \"' y='\" & (iy - h) &\n"
        "                                                              \"' width='\" & (h * 2) &\n"
        "                                                              \"' height='\" & (h * 2) &\n"
        "                                                              \"' fill='\" & cc &\n"
        "                                                              \"' stroke='#000000' stroke-width='\" &\n"
        "                                                              b & \"'/>\" &\n"
        "                                                              \"<text x='\" & icx & \"' y='\" & iy &\n"
        "                                                              \"' font-family='Segoe UI, Arial, sans-serif' font-size='\" &\n"
        "                                                              Max(Round(h * 14 / 10, 0), 6) &\n"
        "                                                              \"' font-weight='bold' fill='#000000' text-anchor='middle'\" &\n"
        "                                                              \" dominant-baseline='central'>B</text>\",\n"
        "\n"
        "                                                              \"\"\n",
    ))

    t = u.reemplazar(t, cambios, "scrEditorImagenFinal_2")
    return t


if __name__ == "__main__":
    salida = sys.argv[1]
    t = construir()
    doc, ctr, prob = u.validar(t, "editor")
    prob += u.validar_esquema(doc)
    open(salida, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{salida}: {len(ctr)} controles, {len(prob)} problemas")
    for p in prob:
        print("  -", p)
