# -*- coding: utf-8 -*-
"""Genera scrEditorImagenMover: copia del editor nuevo con la herramienta "Mover" (diseño del análisis G).

- Mover: un toque sobre un símbolo lo elige; un toque en un lugar vacío lo lleva allí.
- Reglas: dos deslizadores en el borde del lienzo (X abajo, Y a la derecha). Un temporizador de 500 ms
  confirma la posición en colFormas cuando la regla queda quieta (el SVG se recompone una sola vez).
- La copia se abre desde el editor normal (btnAbrirMover_3) y conserva imagen, formas, recorte y zoom.
- Todos los controles se renombran (sufijo _mv) para que los nombres sean únicos en la app.
"""
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402
import editor_cambios as ed  # noqa: E402

PANTALLA_ORIGEN = "scrEditorImagenFinal_2"
PANTALLA_COPIA = "scrEditorImagenMover"
OTRAS_PANTALLAS = [
    "D:/ClaudeTemp/OPPS-final/borradores/scrInicio.pa.yaml",
    "D:/ClaudeTemp/OPPS-final/borradores/srcCrear.pa.yaml",
    "D:/ClaudeTemp/OPPS-final/borradores/scrEditorImagenFinal_2.pa.yaml",
    "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrEditorPdf.pa.yaml",
    "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrTrazabilidad.pa.yaml",
]


def sangrar(texto, n):
    return "\n".join((" " * n + l) if l else "" for l in texto.split("\n"))


def formula(texto, n):
    """Valor de propiedad en bloque |-: primera línea con '=' y el resto sangrado a n espacios."""
    lineas = texto.strip("\n").split("\n")
    return "\n".join([" " * n + "=" + lineas[0]] + [(" " * n + l) if l else "" for l in lineas[1:]]) + "\n"


CONFIRMAR = """// Confirma la posición de las reglas que todavía no se haya confirmado.
With(
    {
        f0: LookUp(colFormas, Id = gblSel),
        vx0: Round(sldRegX_mv.Value, 0),
        vy0: Round(-sldRegY_mv.Value, 0)
    },
    With(
        {
            ox0: If(f0.Tipo in ["rect", "ellipse", "line", "arrow"], f0.W / 2, 0),
            oy0: If(f0.Tipo in ["rect", "ellipse", "line", "arrow"], f0.H / 2, 0)
        },
        If(
            gblMovArrastre && sldRegX_mv.Visible && !IsBlank(f0) &&
            (vx0 <> Round(f0.X + ox0, 0) || vy0 <> Round(f0.Y + oy0, 0)),
            Patch(colFormas, f0, { X: vx0 - ox0, Y: vy0 - oy0 })
        )
    )
);"""

SINCRONIZAR = """// Reglas sincronizadas con la forma elegida y sin arrastre pendiente.
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulsoMov, true);
Set(gblPulsoMov, false)"""

HERRAMIENTA = CONFIRMAR + """
// Trazos del lápiz pendientes: se fijan al cambiar a otra herramienta (como en el editor normal).
If(ThisItem.Cod <> "pen",
Collect(
    colTrazos,
    {
        Id: CountRows(colTrazos) + 1,
        Uri: With(
            { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
            Mid(j, 2, Len(j) - 2)
        ),
        RX: gblVisX, RY: gblVisY,
        RW: gblVisW, RH: gblVisH
    }
);
Reset(penTrazos_3));
Set(gblHerramienta, ThisItem.Cod);
Set(gblHayP1, false);
Set(
    gblEstado,
    Switch(
        ThisItem.Cod,
        "text",   "Escribe el texto abajo y toca donde colocarlo.",
        "number", "Toca donde poner el siguiente numero.",
        "crop",   "Toca dos esquinas para recortar.",
        "zoom",   "Toca dos esquinas de la zona a ampliar. Solo cambia la vista; la imagen no se modifica.",
        "pen",    "Dibuja a mano y pulsa 'Fijar trazos'.",
        "mover",  "Mover: toca un símbolo para elegirlo y luego un lugar vacío para llevarlo allí, o arrastra los círculos de las reglas (abajo y a la derecha).",
        "Toca dos puntos, inicio y fin de la forma."
    )
);
""" + SINCRONIZAR

RAMA_MOVER = """// Mover: un toque sobre una forma la elige; un toque en un lugar vacío lleva allí
// la forma elegida. Va primero para que nunca fije un "primer punto".
gblHerramienta = "mover",
With(
    {
        tol: gblVisW / nc / 2,
        cajas: ["rect", "ellipse", "line", "arrow"],
        f0: LookUp(colFormas, Id = gblSel),
        vx0: Round(sldRegX_mv.Value, 0),
        vy0: Round(-sldRegY_mv.Value, 0)
    },
    // a) Si una regla quedó sin confirmar, se confirma primero.
    If(
        gblMovArrastre && sldRegX_mv.Visible && !IsBlank(f0) &&
        (vx0 <> Round(f0.X + If(f0.Tipo in cajas, f0.W / 2, 0), 0) ||
         vy0 <> Round(f0.Y + If(f0.Tipo in cajas, f0.H / 2, 0), 0)),
        Patch(
            colFormas,
            f0,
            {
                X: vx0 - If(f0.Tipo in cajas, f0.W / 2, 0),
                Y: vy0 - If(f0.Tipo in cajas, f0.H / 2, 0)
            }
        )
    );
    Set(gblMovArrastre, false);
    With(
        {
            // b) Forma bajo el toque. Tolerancia: media celda.
            toque: With(
                {
                    // 1) Símbolos, textos y números (se ven rellenos) tienen prioridad: la ÚLTIMA
                    //    de colFormas que contiene el punto es la que se dibuja encima.
                    s: Last(
                        Filter(
                            colFormas,
                            !(ThisRecord.Tipo in cajas) &&
                            If(
                                ThisRecord.Tipo in ["text", "number"],
                                Abs(ThisRecord.X - px) <= ThisRecord.Tam + tol &&
                                Abs(ThisRecord.Y - py) <= ThisRecord.Tam / 2 + tol,
                                // Símbolos: X, Y = centro; W x H = tamaño.
                                Abs(ThisRecord.X - px) <= Abs(ThisRecord.W) / 2 + tol &&
                                Abs(ThisRecord.Y - py) <= Abs(ThisRecord.H) / 2 + tol
                            )
                        )
                    )
                },
                If(
                    !IsBlank(s),
                    s,
                    // 2) Rectángulo y elipse son huecos y línea/flecha es un segmento: solo cuenta
                    //    un toque cerca del trazo, no el interior de la caja.
                    Last(
                        Filter(
                            colFormas,
                            ThisRecord.Tipo in cajas &&
                            With(
                                {
                                    fx: ThisRecord.X, fy: ThisRecord.Y,
                                    fw: ThisRecord.W, fh: ThisRecord.H,
                                    ft: ThisRecord.Tipo,
                                    m: tol + ThisRecord.Grosor / 2
                                },
                                Switch(
                                    ft,
                                    "rect",
                                    px >= Min(fx, fx + fw) - m && px <= Max(fx, fx + fw) + m &&
                                    py >= Min(fy, fy + fh) - m && py <= Max(fy, fy + fh) + m &&
                                    !(px > Min(fx, fx + fw) + m && px < Max(fx, fx + fw) - m &&
                                      py > Min(fy, fy + fh) + m && py < Max(fy, fy + fh) - m),
                                    "ellipse",
                                    Abs(
                                        Sqrt(
                                            Power((px - fx - fw / 2) / Max(Abs(fw) / 2, 1), 2) +
                                            Power((py - fy - fh / 2) / Max(Abs(fh) / 2, 1), 2)
                                        ) - 1
                                    ) * Max(Min(Abs(fw), Abs(fh)) / 2, 1) <= m,
                                    // Línea y flecha: distancia del punto al segmento.
                                    With(
                                        { t: Max(0, Min(1, ((px - fx) * fw + (py - fy) * fh) / Max(fw * fw + fh * fh, 1))) },
                                        Sqrt(Power(px - fx - t * fw, 2) + Power(py - fy - t * fh, 2)) <= m
                                    )
                                )
                            )
                        )
                    )
                )
            ),
            sel: LookUp(colFormas, Id = gblSel)
        },
        If(
            // c) Toque sobre una forma: se elige.
            !IsBlank(toque),
            Set(gblSel, toque.Id);
            Set(gblEstado, "Forma " & toque.Id & " elegida. Toca un lugar vacío para llevarla allí o arrastra las reglas."),
            // d) Toque en un lugar vacío con una forma elegida: se lleva allí.
            !IsBlank(sel),
            Patch(
                colFormas,
                sel,
                {
                    X: Round(px - If(sel.Tipo in cajas, sel.W / 2, 0), 0),
                    Y: Round(py - If(sel.Tipo in cajas, sel.H / 2, 0), 0)
                }
            );
            Set(gblEstado, "Forma " & sel.Id & " movida."),
            // e) Nada elegido todavía.
            Set(gblEstado, "Toca primero el símbolo que quieres mover.")
        )
    );
    Set(gblMovPrevX, -1);
    Set(gblMovPrevY, -1);
    Set(gblPulso, true);
    Set(gblPulso, false)
),
"""

# Guías visuales: debajo de la rejilla de clics (se ven a través de los botones transparentes).
GUIAS = """- shpGuiaV_mv:
    Control: Rectangle@2.3.0
    Properties:
      Fill: =RGBA(0, 229, 255, 0.85)
      Height: =imgLienzo_3.Height
      Visible: =sldRegX_mv.Visible
      Width: =1
      X: =imgLienzo_3.X + (sldRegX_mv.Value - gblVisX) * imgLienzo_3.Width / Max(gblVisW, 1)
      Y: =imgLienzo_3.Y
- shpGuiaH_mv:
    Control: Rectangle@2.3.0
    Properties:
      Fill: =RGBA(0, 229, 255, 0.85)
      Height: =1
      Visible: =sldRegX_mv.Visible
      Width: =imgLienzo_3.Width
      X: =imgLienzo_3.X
      Y: =imgLienzo_3.Y + (-sldRegY_mv.Value - gblVisY) * imgLienzo_3.Height / Max(gblVisH, 1)
- shpMarco_mv:
    Control: Rectangle@2.3.0
    Properties:
      BorderColor: =RGBA(0, 229, 255, 1)
      BorderStyle: =BorderStyle.Dashed
      BorderThickness: =2
      Fill: =RGBA(0, 229, 255, 0.18)
      Height: |-
        =Max(
            With(
                { f: LookUp(colFormas, Id = gblSel) },
                If(f.Tipo in ["text", "number"], f.Tam, Abs(f.H))
            ) * imgLienzo_3.Height / Max(gblVisH, 1),
            14
        )
      Visible: =sldRegX_mv.Visible
      Width: |-
        =Max(
            With(
                { f: LookUp(colFormas, Id = gblSel) },
                If(f.Tipo in ["text", "number"], f.Tam, Abs(f.W))
            ) * imgLienzo_3.Width / Max(gblVisW, 1),
            14
        )
      X: =imgLienzo_3.X + (sldRegX_mv.Value - gblVisX) * imgLienzo_3.Width / Max(gblVisW, 1) - Self.Width / 2
      Y: =imgLienzo_3.Y + (-sldRegY_mv.Value - gblVisY) * imgLienzo_3.Height / Max(gblVisH, 1) - Self.Height / 2
- lblCoord_mv:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(255, 255, 255, 1)
      Fill: =RGBA(0, 62, 108, 0.80)
      Font: =Font.'Segoe UI'
      Height: =22
      PaddingLeft: =6
      Size: =9
      Text: |-
        ="X " & Round(sldRegX_mv.Value, 0) & "  ·  Y " & Round(-sldRegY_mv.Value, 0) &
        If(gblMovArrastre, "  (sin confirmar)", "")
      Visible: =sldRegX_mv.Visible
      Width: =190
      X: =imgLienzo_3.X + 4
      Y: =imgLienzo_3.Y + 4
"""

VISIBLE_REGLAS = """gblHerramienta = "mover" && gblSel > 0 &&
// Solo si el centro de la forma está dentro de la vista: si no, el deslizador
// recortaría el valor y una confirmación llevaría la forma al borde.
With(
    { f: LookUp(colFormas, Id = gblSel) },
    With(
        {
            ax: f.X + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0),
            ay: f.Y + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0)
        },
        ax >= gblVisX && ax <= gblVisX + gblVisW &&
        ay >= gblVisY && ay <= gblVisY + gblVisH
    )
)"""

# Reglas: en el margen fijo del lienzo, fuera del área de la rejilla.
REGLAS = """- sldRegX_mv:
    Control: Classic/Slider@2.1.0
    Properties:
      AccessibleLabel: ="Posición horizontal del símbolo elegido"
      Default: |-
        =With(
            { f: LookUp(colFormas, Id = gblSel) },
            Round(f.X + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0), 0)
        )
      HandleActiveFill: =RGBA(0, 120, 212, 1)
      HandleFill: =RGBA(0, 229, 255, 1)
      HandleHoverFill: =RGBA(0, 120, 212, 1)
      HandleSize: =22
      Height: =28
      Layout: =Layout.Horizontal
      Max: =Round(gblVisX + gblVisW, 0)
      Min: =Round(gblVisX, 0)
      OnChange: =If(gblHerramienta = "mover", Set(gblMovArrastre, true))
      RailFill: =RGBA(210, 210, 210, 1)
      RailHoverFill: =RGBA(190, 190, 190, 1)
      Reset: =gblPulso || gblPulsoMov
      ShowValue: =false
      Tooltip: ="Arrastra el círculo para mover el símbolo a la izquierda o a la derecha"
      ValueFill: =RGBA(210, 210, 210, 1)
      ValueHoverFill: =RGBA(190, 190, 190, 1)
      Visible: |-
""" + formula(VISIBLE_REGLAS, 8) + """      Width: =imgLienzo_3.Width + 22
      X: =imgLienzo_3.X - 11
      Y: =imgLienzo_3.Y + imgLienzo_3.Height + 6
- sldRegY_mv:
    Control: Classic/Slider@2.1.0
    Properties:
      AccessibleLabel: ="Posición vertical del símbolo elegido"
      Default: |-
        =// Valor NEGATIVO de la Y: el deslizador vertical crece hacia arriba
        // y la Y de la imagen crece hacia abajo.
        -1 * With(
            { f: LookUp(colFormas, Id = gblSel) },
            Round(f.Y + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0), 0)
        )
      HandleActiveFill: =RGBA(0, 120, 212, 1)
      HandleFill: =RGBA(0, 229, 255, 1)
      HandleHoverFill: =RGBA(0, 120, 212, 1)
      HandleSize: =22
      Height: =imgLienzo_3.Height + 22
      Layout: =Layout.Vertical
      Max: =-Round(gblVisY, 0)
      Min: =-Round(gblVisY + gblVisH, 0)
      OnChange: =If(gblHerramienta = "mover", Set(gblMovArrastre, true))
      RailFill: =RGBA(210, 210, 210, 1)
      RailHoverFill: =RGBA(190, 190, 190, 1)
      Reset: =gblPulso || gblPulsoMov
      ShowValue: =false
      Tooltip: ="Arrastra el círculo para mover el símbolo hacia arriba o hacia abajo"
      ValueFill: =RGBA(210, 210, 210, 1)
      ValueHoverFill: =RGBA(190, 190, 190, 1)
      Visible: =sldRegX_mv.Visible
      Width: =28
      X: =imgLienzo_3.X + imgLienzo_3.Width + 6
      Y: =imgLienzo_3.Y - 11
"""

TEMPORIZADOR = """- tmrMover_mv:
    Control: Timer@2.1.0
    Properties:
      AutoPause: =true
      AutoStart: =false
      Duration: =500
      OnTimerEnd: |-
        =// Cada 500 ms: si la regla sigue moviéndose solo recuerda el valor; cuando lleva
        // 500 ms quieta, confirma la posición en colFormas (el SVG se recompone una vez).
        With(
            {
                f: LookUp(colFormas, Id = gblSel),
                vx: Round(sldRegX_mv.Value, 0),
                vy: Round(-sldRegY_mv.Value, 0)
            },
            With(
                {
                    ox: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0),
                    oy: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0)
                },
                If(
                    // 1) La regla todavía se mueve: se recuerda el valor y se espera otro tic.
                    vx <> gblMovPrevX || vy <> gblMovPrevY,
                    Set(gblMovPrevX, vx);
                    Set(gblMovPrevY, vy),

                    // 2) Quieta 500 ms, movida por el usuario y distinta de lo guardado: se confirma.
                    gblMovArrastre && !IsBlank(f) &&
                    (vx <> Round(f.X + ox, 0) || vy <> Round(f.Y + oy, 0)),
                    Patch(colFormas, f, { X: vx - ox, Y: vy - oy });
                    Set(gblMovArrastre, false);
                    Set(gblEstado, "Posición confirmada: X " & vx & ", Y " & vy & "."),

                    // 3) Nada que confirmar (por ejemplo, OnChange disparado por un Reset).
                    gblMovArrastre,
                    Set(gblMovArrastre, false)
                )
            )
        )
      Repeat: =true
      Start: =sldRegX_mv.Visible && !IsBlank(gblBase64)
      Visible: =false
"""


def construir():
    t = ed.construir()
    cambios = []

    # 1) OnVisible: conserva lo que trae el editor normal; sin imagen, carga como el editor normal.
    ini = t.index("      OnVisible: |-\n")
    fin = t.index("    Children:\n", ini)
    lineas = t[ini:fin].rstrip("\n").split("\n")[1:]
    assert lineas[0].startswith("        =")
    lineas[0] = "        " + lineas[0][9:]
    original = "\n".join(("    " + l) if l.strip() else "" for l in lineas)
    cambios.append((
        t[ini:fin],
        "      OnVisible: |-\n"
        "        =// Copia del editor con la herramienta Mover. Se abre desde el editor normal (botón\n"
        "        // 'Mover símbolos') y conserva la imagen, las formas, el recorte y el zoom, que son\n"
        "        // variables y colecciones globales. Si llega sin imagen, la carga como el editor normal.\n"
        "        Set(varAviso, false);\n"
        "        // ---- Herramienta Mover ----\n"
        "        // gblMovArrastre: una regla se movió y su posición aún no se confirma.\n"
        "        // gblMovPrevX / gblMovPrevY: valor de las reglas en el tic anterior de tmrMover_mv.\n"
        "        // gblPulsoMov: pulso que reinicia solo las reglas.\n"
        "        Set(gblMovArrastre, false);\n"
        "        Set(gblMovPrevX, -1);\n"
        "        Set(gblMovPrevY, -1);\n"
        "        Set(gblPulsoMov, false);\n"
        "        If(\n"
        "            !IsBlank(gblBase64),\n"
        "            Set(gblHerramienta, \"mover\");\n"
        "            Set(gblHayP1, false);\n"
        "            // El lápiz de esta copia conserva su dibujo entre visitas: se limpia al entrar\n"
        "            // (la tinta del editor normal ya se fijó antes de abrir la copia).\n"
        "            Reset(penTrazos_3);\n"
        "            Set(\n"
        "                gblEstado,\n"
        "                \"Mover: toca un símbolo para elegirlo y luego un lugar vacío para llevarlo allí, o arrastra los círculos de las reglas (abajo y a la derecha).\"\n"
        "            ),\n"
        "            // Sin imagen: misma carga que el editor normal.\n"
        + original + ";\n"
        "            Set(varTimerRecargarIMG, true)\n"
        "        )\n",
    ))

    # 2) Título de la pantalla.
    cambios.append((
        "                        Title: =\"Editor de Imágenes - OPPS\"\n",
        "                        Title: =\"Editor de Imágenes - OPPS (con herramienta Mover)\"\n",
    ))

    # 3) Herramienta "Mover" en el panel (4 filas de botones).
    cambios.append((
        "                              Height: =124\n"
        "                              Items: |-\n"
        "                                =Table(\n"
        "                                    { Cod: \"rect\",    Nom: \"Rectángulo\" },\n",
        "                              Height: =162\n"
        "                              Items: |-\n"
        "                                =Table(\n"
        "                                    { Cod: \"rect\",    Nom: \"Rectángulo\" },\n",
    ))
    cambios.append((
        "                                    { Cod: \"zoom\",    Nom: \"Zoom (ver)\" }\n",
        "                                    { Cod: \"zoom\",    Nom: \"Zoom (ver)\" },\n"
        "                                    { Cod: \"mover\",   Nom: \"Mover\" }\n",
    ))
    ini = t.index("                                    OnSelect: |-\n                                      =Set(gblHerramienta, ThisItem.Cod);\n")
    fin = t.index("                                    RadiusBottomLeft: =6\n", ini)
    cambios.append((t[ini:fin], "                                    OnSelect: |-\n" + formula(HERRAMIENTA, 38)))

    # 4) Elegir un símbolo o una forma de la lista: primero se confirma lo pendiente.
    cambios.append((
        ed.propiedad_formula("OnSelect", ed.SIMBOLOS_ONSELECT, 30),
        ed.propiedad_formula("OnSelect", CONFIRMAR + "\n" + ed.SIMBOLOS_ONSELECT + ";\n" + SINCRONIZAR, 30),
    ))
    cambios.append((
        "                              OnSelect: |-\n"
        "                                =Set(gblSel, ThisItem.Id);\n"
        "                                Set(gblPulso, true);\n"
        "                                Set(gblPulso, false)\n",
        "                              OnSelect: |-\n" + formula(
            CONFIRMAR + "\n"
            "Set(gblSel, ThisItem.Id);\n"
            "Set(gblMovArrastre, false);\n"
            "Set(gblMovPrevX, -1);\n"
            "Set(gblMovPrevY, -1);\n"
            "Set(gblPulso, true);\n"
            "Set(gblPulso, false)", 32),
    ))

    # 5) btnCelda_3: rama "mover", la primera del Switch.
    ancla = (
        "                                                      Switch(\n"
        "                                                      true,\n"
        "\n"
    )
    cambios.append((ancla + "                                                      gblHerramienta = \"text\",\n",
                     ancla + sangrar(RAMA_MOVER, 54).rstrip(" ") + "\n"
                     "                                                      gblHerramienta = \"text\",\n"))

    # 6) Lienzo con margen fijo para las reglas + guías debajo de la rejilla.
    cambios.append((
        "                                    Width: |-\n"
        "                                      =Min(\n"
        "                                          Parent.Width,\n"
        "                                          Parent.Height * gblRecW / Max(gblRecH, 1)\n"
        "                                      )\n"
        "                                    X: =(Parent.Width - Self.Width) / 2\n"
        "                                    Y: =(Parent.Height - Self.Height) / 2\n"
        "                              - galFilas_3:\n",
        "                                    Width: |-\n"
        "                                      =// Margen fijo para las reglas de Mover: 12 px arriba y a la izquierda,\n"
        "                                      // 36 px abajo y a la derecha. Es fijo para que la rejilla no se vuelva\n"
        "                                      // a medir al entrar o salir de Mover.\n"
        "                                      Min(\n"
        "                                          Parent.Width - 48,\n"
        "                                          (Parent.Height - 48) * gblRecW / Max(gblRecH, 1)\n"
        "                                      )\n"
        "                                    X: =12 + (Parent.Width - 48 - Self.Width) / 2\n"
        "                                    Y: =12 + (Parent.Height - 48 - Self.Height) / 2\n"
        + sangrar(GUIAS, 30).rstrip(" ") +
        "                              - galFilas_3:\n",
    ))

    # 7) Reglas al final del lienzo (en el margen, sin tapar celdas).
    cambios.append((
        "                                    Visible: =IsBlank(gblBase64)\n"
        "                                    Width: =Parent.Width\n"
        "                                    Y: =(Parent.Height - Self.Height) / 2\n"
        "                        - ctnZoom_3:\n",
        "                                    Visible: =IsBlank(gblBase64)\n"
        "                                    Width: =Parent.Width\n"
        "                                    Y: =(Parent.Height - Self.Height) / 2\n"
        + sangrar(REGLAS, 30).rstrip(" ") +
        "                        - ctnZoom_3:\n",
    ))

    # 8) Temporizador de 500 ms a nivel de pantalla.
    cambios.append(("      - Label10:\n", sangrar(TEMPORIZADOR, 6).rstrip(" ") + "      - Label10:\n"))

    # 9) Protecciones: posición por una sola vía en Mover; no guardar ni cambiar la vista con algo pendiente.
    viejo = "DisplayMode: =If(gblSel > 0, DisplayMode.Edit, DisplayMode.Disabled)\n"
    assert t.count(viejo) == 4, t.count(viejo)
    t = t.replace(viejo, "DisplayMode: =If(gblSel > 0 && gblHerramienta <> \"mover\", DisplayMode.Edit, DisplayMode.Disabled)\n")
    viejo = "DisplayMode: =If(gblZoom > 1 && !IsBlank(gblBase64), DisplayMode.Edit, DisplayMode.Disabled)\n"
    assert t.count(viejo) == 6, t.count(viejo)
    t = t.replace(viejo, "DisplayMode: =If(gblZoom > 1 && !IsBlank(gblBase64) && !(gblMovArrastre && sldRegX_mv.Visible), DisplayMode.Edit, DisplayMode.Disabled)\n")
    cambios.append((
        "DisplayMode: =If(IsBlank(gblBase64) || gblZoom >= 8, DisplayMode.Disabled, DisplayMode.Edit)\n",
        "DisplayMode: =If(IsBlank(gblBase64) || gblZoom >= 8 || (gblMovArrastre && sldRegX_mv.Visible), DisplayMode.Disabled, DisplayMode.Edit)\n",
    ))
    cambios.append((
        "                                          IsBlank(gblBase64) || CountRows(colEditadas) >= 1,\n",
        "                                          IsBlank(gblBase64) || CountRows(colEditadas) >= 1 ||\n"
        "                                          // Hay una posición de las reglas sin confirmar (dura menos de 1 s).\n"
        "                                          (gblMovArrastre && sldRegX_mv.Visible),\n",
    ))

    # 10-11) La copia no lleva el botón que la abre: en su lugar, bajo las herramientas, las indicaciones
    #        de Mover y el resultado de cada toque (gblEstado no se muestra en ningún otro control).
    ini = t.index("                        - btnAbrirMover_3:\n")
    fin = t.index("                        - lblColorTit_3:\n", ini)
    cambios.append((
        t[ini:fin],
        "                        - lblAyudaMover_mv:\n"
        "                            Control: Label@2.5.1\n"
        "                            Properties:\n"
        "                              AutoHeight: =true\n"
        "                              Color: =RGBA(0, 62, 108, 1)\n"
        "                              Fill: =RGBA(232, 244, 252, 1)\n"
        "                              FillPortions: =0\n"
        "                              Font: =Font.'Segoe UI'\n"
        "                              PaddingBottom: =6\n"
        "                              PaddingLeft: =8\n"
        "                              PaddingRight: =8\n"
        "                              PaddingTop: =6\n"
        "                              Size: =10\n"
        "                              Text: =gblEstado\n"
        "                              Visible: =gblHerramienta = \"mover\"\n",
    ))

    # 12) Temporizadores de la copia: pausa al salir de la pantalla.
    for tmr in ("Timer3", "Timer5"):
        cambios.append((
            f"      - {tmr}:\n          Control: Timer@2.1.0\n          Properties:\n",
            f"      - {tmr}:\n          Control: Timer@2.1.0\n          Properties:\n            AutoPause: =true\n",
        ))

    t = u.reemplazar(t, cambios, PANTALLA_COPIA)

    # 13) Variables de arranque propias: los temporizadores de la copia no reaccionan a los del editor normal.
    for viejo_id, nuevo_id in (("inicioTimer", "inicioTimerMov"), ("varTimerRecargarIMG", "varTimerRecargarIMGMov")):
        t = re.sub(rf"(?<![A-Za-z0-9_]){viejo_id}(?![A-Za-z0-9_])", nuevo_id, t)

    # 14) Nombres únicos: pantalla y controles.
    doc = u.cargar(t)
    nombres = [n for n, tipo, _ in u.controles(doc) if tipo != "Screen" and not n.endswith("_mv")]

    def nuevo_nombre(n):
        m = re.match(r"^(.*)_(\d+)$", n)
        return f"{m.group(1)}_mv{m.group(2)}" if m else f"{n}_mv"

    mapa = {n: nuevo_nombre(n) for n in nombres}
    for viejo_n in sorted(mapa, key=len, reverse=True):
        t = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(viejo_n)}(?![A-Za-z0-9_])", mapa[viejo_n], t)
    assert t.count(f"  {PANTALLA_ORIGEN}:\n") == 1
    t = t.replace(f"  {PANTALLA_ORIGEN}:\n", f"  {PANTALLA_COPIA}:\n")
    return t, mapa


if __name__ == "__main__":
    salida = sys.argv[1]
    t, mapa = construir()
    doc, ctr, prob = u.validar(t, "mover")
    prob += u.validar_esquema(doc)
    # Ningún nombre viejo debe quedar como identificador.
    for viejo_n in mapa:
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(viejo_n)}(?![A-Za-z0-9_])", t):
            prob.append(f"Quedó una referencia al nombre viejo {viejo_n}")
    if PANTALLA_ORIGEN in t:
        prob.append("Quedó una referencia a la pantalla original")
    # Nombres únicos en toda la app.
    propios = {n for n, _, _ in ctr}
    for ruta in OTRAS_PANTALLAS:
        otros = {n for n, _, _ in u.controles(u.cargar(open(ruta, encoding="utf-8").read()))}
        for n in sorted(propios & otros):
            prob.append(f"Nombre repetido con {ruta.split('/')[-1]}: {n}")
    open(salida, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{salida}: {len(ctr)} controles, {len(prob)} problemas, {len(mapa)} controles renombrados")
    for p in prob:
        print("  -", p)
