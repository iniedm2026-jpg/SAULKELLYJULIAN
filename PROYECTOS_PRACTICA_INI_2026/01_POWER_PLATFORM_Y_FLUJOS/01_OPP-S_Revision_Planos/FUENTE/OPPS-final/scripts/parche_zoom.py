# -*- coding: utf-8 -*-
"""Reestructura en editor_cambios.py: el archivo final no depende del zoom; la vista ampliada dibuja cruz y rejilla."""
p = "D:/ClaudeTemp/OPPS-final/scripts/editor_cambios.py"
s = open(p, encoding="utf-8").read()

Q = '"'


def linea(texto, ind):
    """Devuelve una línea de código Python del generador: "<ind espacios><texto>\\n" como literal."""
    contenido = (" " * ind + texto).replace("\\", "\\\\").replace('"', '\\"')
    return f'        "{contenido}\\n"\n'


def bloque(lineas):
    return "".join(linea(t, i) for i, t in lineas)


# --- A) Sección 11
ini = s.index("    # 11) lblSvg_3: marcador del primer punto y rejilla con la ventana visible (iguales a zoom 1x).")
fin = s.index("    # Dibujo del lector biométrico sobre la imagen")
viejo_cruz = [(18, "If("), (22, "!gblHayP1,"), (22, '""' + ","), (22, "With("), (26, "{"), (30, "mx: Round(gblP1X, 0),")]
nuevo_cruz = [(18, "// Con zoom, la cruz y la rejilla las dibuja imgLienzo_3 sobre la vista"),
              (18, "// ampliada: asi el archivo final no depende del zoom."),
              (18, "If("), (22, "!gblHayP1 || gblZoom > 1,"), (22, '""' + ","), (22, "With("), (26, "{"), (30, "mx: Round(gblP1X, 0),")]
viejo_rej = [(18, "If("), (22, "!gblVerRejilla,"), (22, '""' + ","), (22, "With("), (26, "{"),
             (30, "nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),")]
nuevo_rej = [(18, "If("), (22, "!gblVerRejilla || gblZoom > 1,"), (22, '""' + ","), (22, "With("), (26, "{"),
             (30, "nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),")]
viejo_ley = [(42, "largo: Max("), (46, "sim,"), (46, "Len("), (50, "LookUp("), (54, "colFormas,"),
             (54, "Tipo = ThisRecord.Tipo,"), (54, "Texto"), (50, ")"), (46, ")"), (42, ")")]
nuevo_ley = [(42, "largo: Max("), (46, "sim As s,"), (46, "Len("), (50, "LookUp("), (54, "colFormas,"),
             (54, "Tipo = s.Value,"), (54, "Texto"), (50, ")"), (46, ")"), (42, ")")]


def cambio(viejo, nuevo, comentario):
    return (f"    # {comentario}\n    cambios.append((\n" + bloque(viejo).rstrip("\n") + ",\n"
            + bloque(nuevo).rstrip("\n") + ",\n    ))\n")


nuevo11 = (
    "    # 11) lblSvg_3 (archivo final): con zoom no lleva la cruz del primer punto ni la rejilla de ayuda;\n"
    "    #     esas dos capas las dibuja imgLienzo_3 sobre la vista ampliada. A zoom 1x queda igual que antes.\n"
    + cambio(viejo_cruz, nuevo_cruz, "cruz del primer punto")
    + cambio(viejo_rej, nuevo_rej, "rejilla de ayuda")
    + cambio(viejo_ley, nuevo_ley, "leyenda: el ancho de la caja medía el texto de la PRIMERA forma (ThisRecord era el del LookUp)")
)
s = s[:ini] + nuevo11 + s[fin:]

# --- B) Sección 7: la vista ampliada agrega cruz y rejilla sobre gblVis*
viejo7 = bloque([(50, "Round(gblVisW, 0) & \" \" & Round(gblVisH, 0) & \"'>\" &"),
                 (50, "Mid(lblSvg_3.Text, Find(\">\", lblSvg_3.Text) + 1)"),
                 (46, ")")])
assert s.count(viejo7) == 1, s.count(viejo7)
nuevo7 = bloque([
    (50, "Round(gblVisW, 0) & \" \" & Round(gblVisH, 0) & \"'>\" &"),
    (50, "// Contenido de siempre, sin su etiqueta de cierre </svg>."),
    (50, "With("),
    (54, "{ t: lblSvg_3.Text, a: Find(\">\", lblSvg_3.Text) },"),
    (54, "Mid(t, a + 1, Len(t) - a - 6)"),
    (50, ") &"),
    (50, "// Cruz del primer punto, proporcional a la vista."),
    (50, "If("),
    (54, "!gblHayP1,"),
    (54, "\"\","),
    (54, "With("),
    (58, "{"),
    (62, "mx: Round(gblP1X, 0),"),
    (62, "my: Round(gblP1Y, 0),"),
    (62, "mr: Max(Round(Max(gblVisW, gblVisH) / 60, 0), 1),"),
    (62, "mg: Max(Round(Max(gblVisW, gblVisH) / 400, 0), 1)"),
    (58, "},"),
    (58, "\"<circle cx='\" & mx & \"' cy='\" & my & \"' r='\" & mr &"),
    (58, "\"' fill='none' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\" &"),
    (58, "\"<line x1='\" & (mx - mr) & \"' y1='\" & my & \"' x2='\" & (mx + mr) &"),
    (58, "\"' y2='\" & my & \"' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\" &"),
    (58, "\"<line x1='\" & mx & \"' y1='\" & (my - mr) & \"' x2='\" & mx &"),
    (58, "\"' y2='\" & (my + mr) & \"' stroke='#00E5FF' stroke-width='\" & mg & \"'/>\""),
    (54, ")"),
    (50, ") &"),
    (50, "// Rejilla alineada con las celdas que se tocan (ventana visible)."),
    (50, "If("),
    (54, "!gblVerRejilla,"),
    (54, "\"\","),
    (54, "With("),
    (58, "{"),
    (62, "nc: Max(RoundDown(Self.Width / gblCelda, 0), 1),"),
    (62, "nf: Max(RoundDown(Self.Height / gblCelda, 0), 1),"),
    (62, "gl: Max(Round(gblVisW / Max(Self.Width, 1), 0), 1)"),
    (58, "},"),
    (58, "Concat("),
    (62, "Sequence(nc + 1, 0),"),
    (62, "\"<line x1='\" & Round(gblVisX + Value * gblVisW / nc, 0) &"),
    (62, "\"' y1='\" & Round(gblVisY, 0) &"),
    (62, "\"' x2='\" & Round(gblVisX + Value * gblVisW / nc, 0) &"),
    (62, "\"' y2='\" & Round(gblVisY + gblVisH, 0) &"),
    (62, "\"' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='\" & gl & \"'/>\","),
    (62, "\"\""),
    (58, ") &"),
    (58, "Concat("),
    (62, "Sequence(nf + 1, 0),"),
    (62, "\"<line x1='\" & Round(gblVisX, 0) &"),
    (62, "\"' y1='\" & Round(gblVisY + Value * gblVisH / nf, 0) &"),
    (62, "\"' x2='\" & Round(gblVisX + gblVisW, 0) &"),
    (62, "\"' y2='\" & Round(gblVisY + Value * gblVisH / nf, 0) &"),
    (62, "\"' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='\" & gl & \"'/>\","),
    (62, "\"\""),
    (58, ")"),
    (54, ")"),
    (50, ") &"),
    (50, "\"</svg>\""),
    (46, ")"),
])
s = s.replace(viejo7, nuevo7)

# --- C) Grosor del lápiz proporcional al zoom
marca = "    # 8) Barra de zoom debajo del lienzo."
c_lapiz = (
    "    # Lápiz: con zoom, el trazo se dibuja más grueso en pantalla para que en la imagen final\n"
    "    # mida lo mismo que a 100 % (el PNG del lápiz se coloca en la ventana visible, más chica).\n"
    "    cambios.append((\n"
    + bloque([(36, "ShowControls: =false"), (36, "Size: =gblGrosor")]).rstrip("\n") + ",\n"
    + bloque([(36, "ShowControls: =false"), (36, "Size: =gblGrosor * Max(Coalesce(gblZoom, 1), 1)")]).rstrip("\n") + ",\n"
    "    ))\n\n"
)
assert s.count(marca) == 1
s = s.replace(marca, c_lapiz + marca)
open(p, "w", encoding="utf-8").write(s)
print("ok")
