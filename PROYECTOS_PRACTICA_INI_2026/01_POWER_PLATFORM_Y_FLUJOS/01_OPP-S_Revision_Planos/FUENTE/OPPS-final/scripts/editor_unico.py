# -*- coding: utf-8 -*-
"""Genera la pantalla ÚNICA del editor de imágenes (scrEditorImagenFinal_2).

Parte del editor de la entrega final (editor_cambios.py: zoom de solo vista y símbolos nuevos) y le integra
"Mover con el mouse", que antes estaba en la copia scrEditorImagenMover (mover_cambios.py, ya no se usa):

- Al agregar una forma, o al tocarla en la lista "2. Ajuste fino", aparecen dos reglas junto a la imagen
  (círculos cian abajo y a la derecha). Al arrastrarlas, una vista previa liviana de la forma las sigue y un
  temporizador de 500 ms confirma la posición en colFormas cuando la regla queda quieta.
- Tocar una forma en la lista activa la herramienta "Mover" y deja la forma lista para llevarla con UN toque
  (gblMovArmado). Con "Mover", un toque sobre una forma la elige y un toque en un lugar vacío sin forma lista
  quita la selección.
- La forma nunca sale de la imagen: se limita por su caja (la de "2. Ajuste fino" sigue igual).
- "Deshacer" usa un historial (colDeshacer): formas agregadas, cambios de una forma (mover, color, tamaño,
  giro, texto...) y recortes, en orden con los trazos del lápiz ya fijados. Antes, sin el lápiz, no hacía nada.
- La cruz del primer punto y la cuadrícula se dibujan solo en pantalla: ya no quedan en el archivo guardado.
- La barra de estado (gblEstado) se muestra bajo las herramientas, con alto fijo.
- El encabezado dice "Editor de Imágenes - OPP-S".
- Conserva el ajuste que el usuario hizo en Studio a la lista de símbolos (icono en X 0, nombre en X 28).

27/10 (tarde), a pedido del usuario:
- La leyenda es un objeto de colFormas (Tipo "leyenda"; X, Y = esquina superior izquierda; W x H = tamaño). Se
  toca en la imagen o en "Ajuste fino" y se mueve como cualquier forma. Con el botón ⤡ junto a las reglas (o
  "Tamaño" en la sección Leyenda) las reglas pasan a modo "Tamaño" (gblRegTam): el círculo de abajo cambia el
  ancho y el de la derecha el alto. Sirve también para rectángulos, elipses, líneas y flechas. Nace con el primer
  símbolo, crece una fila con cada tipo de símbolo nuevo y acompaña al recorte.
- Tocar un símbolo (o la leyenda) en la imagen con una herramienta de dibujo activa "Mover".
- El tamaño del símbolo se cambia con flechas (▼ ▲, de 5 en 5 px) y una casilla con el número, en vez del
  deslizador.
- Repite los ajustes que el usuario haga después en Studio al editor entregado (ajustes_del_usuario).

28/10, a pedido del usuario:
- Nunca se guarda un archivo con el nombre de otro que ya existe en la carpeta de destino. "Enviar", "Editar
  otra pág y enviar" y "Confirmar y enviar" lo revisan en OPPSrepositorio antes de llamar a OPPSpdf (filtran por
  ProyID.Id, que es delegable, y comparan la ruta en la app) y no repiten el envío con un doble clic
  (gblGuardando).
- Al intentar guardar, el nombre queda editable (varEdición = false).
- "Se enviará como" y "Destino" muestran el nombre real (con "_img" cuando corresponde) y los dos botones del
  panel guardan con ese nombre.
- ajustes_del_usuario repite también las propiedades que el usuario agregó o quitó en Studio.

28/10 (tarde): al volver a editar un .svg ya editado, los símbolos venían pegados en la imagen de fondo (no se
podían elegir, mover ni borrar, y una leyenda nueva salía encima de la vieja). Ahora el archivo guarda las
formas, los símbolos y la leyenda entre las marcas <!--opps-formas--> y <!--/opps-formas-->, con una copia de
colFormas en <metadata id='opps-formas'>. Al abrirlo, Timer3 las quita del fondo y las vuelve a poner en
colFormas; el lienzo toma el tamaño del archivo. Los archivos guardados antes no traen esa copia: se abren
como hasta ahora.
"""
import re
import sys
import textwrap

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402
import editor_cambios as ed  # noqa: E402

PANTALLA = "scrEditorImagenFinal_2"
# Cada editor entregado y la versión de la app en que el usuario ya lo había pegado y ajustado en Studio. Esos
# ajustes se repiten en orden (ajustes_del_usuario). La última versión es la que hoy tiene la app.
ENTREGAS = [
    ("D:/ClaudeTemp/OPPS-final/borradores_v2/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261027T182426Z/Src"),
    ("D:/ClaudeTemp/OPPS-final/borradores_v3/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261028T133431Z/Src"),
    ("D:/ClaudeTemp/OPPS-final/borradores_v4/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261028T152939Z/Src"),
    ("D:/ClaudeTemp/OPPS-final/borradores_v5/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261028T155034Z/Src"),
    ("D:/ClaudeTemp/OPPS-final/borradores_v6/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261028T180036Z/Src"),
    ("D:/ClaudeTemp/OPPS-final/borradores_v7/scrEditorImagenFinal_2.pa.yaml",
     "D:/ClaudeTemp/OPPS-final/app_actual/20261028T191132Z/Src"),
]
APP_ACTUAL = ENTREGAS[-1][1]
OTRAS_PANTALLAS = ["scrInicio", "srcCrear", "scrEditorPdf", "scrTrazabilidad"]
CAJAS = '["rect", "ellipse", "line", "arrow"]'
# Formas con tamaño propio (W x H), que las reglas pueden estirar en modo "Tamaño". La leyenda es una caja más.
CON_TAMANO = '["rect", "ellipse", "line", "arrow", "leyenda"]'
SIMBOLOS = '["lector", "contacto", "camara", "camaraI", "teclado", "sirena", "presencia", "biometrico"]'
# Herramientas con las que tocar un símbolo o la leyenda activa "Mover".
DIBUJO = ('["rect", "ellipse", "line", "arrow", "text", "number", "lector", "contacto", "camara", "camaraI", '
          '"teclado", "sirena", "presencia", "biometrico"]')
# Tamaño mínimo de la leyenda (px de la imagen) y paso de las flechas del tamaño del símbolo.
LEY_MIN_W, LEY_MIN_H = 40, 24
PASO_SIMBOLO = 5
CONTROLES_NUEVOS = [
    "lblFormasAyuda_3", "lblEstado_3", "imgFantasma_3", "shpMarco_3", "shpGuiaV_3", "shpGuiaH_3",
    "lblCoord_3", "sldRegX_3", "sldRegY_3", "tmrMover_3",
    "btnRegModo_3", "galLeyAccion_3", "btnLeyAccion_3", "ctnSimTam_3", "btnSimTamMenos_3", "txtSimTam_3",
    "btnSimTamMas_3", "ctnBorrarSel_3", "icoBorrarSel_3", "lblBorrarSel_3",
]
# Lienzo: margen fijo para las reglas. 12 px arriba y a la izquierda; abajo y a la derecha, la separación
# (12 px, para no tocar la regla al tocar la última fila de celdas) + la regla (26 px) + 2 px.
SEPARACION, GROSOR_REGLA = 12, 26
MARGEN = 12 + SEPARACION + GROSOR_REGLA + 2


# ---------------------------------------------------------------- utilidades de texto

def sangrar(texto, n):
    return "\n".join((" " * n + l) if l else "" for l in texto.split("\n"))


def formula(texto, n):
    """Contenido de un bloque |-: la primera línea con '=' y todas sangradas a n espacios."""
    lineas = texto.strip("\n").split("\n")
    return "\n".join([" " * n + "=" + lineas[0]] + [(" " * n + l) if l else "" for l in lineas[1:]]) + "\n"


def prop(nombre, texto):
    """Propiedad YAML (sangría relativa 0). En una línea solo si no hay riesgo para YAML."""
    lineas = texto.strip("\n").split("\n")
    if len(lineas) == 1 and ": " not in texto and " #" not in texto:
        return f"{nombre}: ={lineas[0]}\n"
    return f"{nombre}: |-\n" + formula(texto, 2)


def control(nombre, tipo, propiedades):
    """Control YAML (sangría relativa 0) con sus propiedades en orden alfabético."""
    cuerpo = "".join(prop(k, v) for k, v in sorted(propiedades.items()))
    return f"- {nombre}:\n    Control: {tipo}\n    Properties:\n" + sangrar(cuerpo, 6)


def con(plantilla, **valores):
    """Rellena @NOMBRE@ en una plantilla de Power Fx (evita escapar llaves en f-strings)."""
    for k, v in valores.items():
        plantilla = plantilla.replace(f"@{k}@", v)
    assert "@" not in re.sub(r'"[^"]*"', "", plantilla), plantilla
    return plantilla


def en_linea(texto, n):
    """Inserta un fragmento multilínea dentro de otra plantilla: sangra desde la segunda línea."""
    lineas = texto.split("\n")
    return "\n".join([lineas[0]] + [(" " * n + l) if l else "" for l in lineas[1:]])


def contenedor(nombre, propiedades, hijos):
    """Contenedor con diseño automático (sangría relativa 0), sus propiedades y sus controles hijos."""
    cuerpo = "".join(prop(k, v) for k, v in sorted(propiedades.items()))
    return (f"- {nombre}:\n    Control: GroupContainer@1.5.0\n    Variant: AutoLayout\n    Properties:\n"
            + sangrar(cuerpo, 6) + "    Children:\n" + sangrar("".join(hijos), 6))


def modo_tam(f):
    """La forma f está en modo "Tamaño": las reglas llevan su extremo X + W, Y + H."""
    return con("(gblRegTam && @F@.Tipo in @CT@)", F=f, CT=CON_TAMANO)


def ancla(f, eje):
    """Punto que siguen las reglas: para mover, el centro de las formas con tamaño y X, Y en lo demás; en modo
    "Tamaño", el extremo X + W, Y + H."""
    return con("@F@.@E@ + If(@F@.Tipo in @CT@, If(gblRegTam, @F@.@M@, @F@.@M@ / 2), 0)",
               F=f, E=eje, M="W" if eje == "X" else "H", CT=CON_TAMANO)


def centro(f, eje):
    return con("@F@.@E@ + If(@F@.Tipo in @CT@, @F@.@M@ / 2, 0)", F=f, E=eje, M="W" if eje == "X" else "H",
               CT=CON_TAMANO)


def ley_visible(ley):
    """La leyenda se dibuja: está activada y hay símbolos."""
    return con("gblVerLeyenda && !IsBlank(@L@) && !IsBlank(LookUp(colFormas, Tipo in @SIM@))", L=ley, SIM=SIMBOLOS)


# Cantidad de tipos de símbolo colocados (filas de la leyenda).
FILAS_LEYENDA = con("CountRows(Distinct(Filter(colFormas, Tipo in @SIM@), Tipo))", SIM=SIMBOLOS)


# ---------------------------------------------------------------- fragmentos de Power Fx

TRAZO_LAPIZ = """Collect(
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
Reset(penTrazos_3)"""


def limites(f, s=""):
    """Campos de un With: anclaje de las reglas (ox, oy) y caja de la forma respecto de X, Y."""
    return con("""// Anclaje que siguen las reglas: para mover, el centro en cajas, líneas, flechas y la leyenda, y X, Y
// en lo demás (centro de símbolos y números, inicio del texto); en modo "Tamaño", el extremo X + W, Y + H.
ox@S@: If(@F@.Tipo in @CT@, If(gblRegTam, @F@.W, @F@.W / 2), 0),
oy@S@: If(@F@.Tipo in @CT@, If(gblRegTam, @F@.H, @F@.H / 2), 0),
// Caja de la forma respecto de X, Y (la forma no debe salir de la imagen).
izq@S@: Switch(true, @F@.Tipo in @CT@, Min(0, @F@.W), @F@.Tipo = "text", 0, @F@.Tipo = "number", -@F@.Tam / 1.6, -Abs(@F@.W) / 2),
der@S@: Switch(true, @F@.Tipo in @CT@, Max(0, @F@.W), @F@.Tipo = "text", Max(Len(@F@.Texto), 1) * @F@.Tam * 0.6, @F@.Tipo = "number", @F@.Tam / 1.6, Abs(@F@.W) / 2),
arr@S@: Switch(true, @F@.Tipo in @CT@, Min(0, @F@.H), @F@.Tipo = "text", -@F@.Tam / 2, @F@.Tipo = "number", -@F@.Tam / 1.6, -Abs(@F@.H) / 2),
aba@S@: Switch(true, @F@.Tipo in @CT@, Max(0, @F@.H), @F@.Tipo = "text", @F@.Tam / 2, @F@.Tipo = "number", @F@.Tam / 1.6, Abs(@F@.H) / 2)""",
               F=f, S=s, CT=CON_TAMANO)


def destino(f, vx, vy, s=""):
    """Campos de un With: lo nuevo según las reglas. Para mover, X, Y: un eje que no se tocó queda igual y el
    que se movió se limita para que la caja de la forma quede dentro de la imagen. En modo "Tamaño", W, H: el
    extremo no sale de la imagen y la leyenda no baja de su tamaño mínimo."""
    return con("""nx@S@: If(@MT@ || @VX@ = Round(@F@.X + ox@S@, 0), @F@.X, Max(-izq@S@, Min(gblAncho - der@S@, @VX@ - ox@S@))),
ny@S@: If(@MT@ || @VY@ = Round(@F@.Y + oy@S@, 0), @F@.Y, Max(-arr@S@, Min(gblAlto - aba@S@, @VY@ - oy@S@))),
nw@S@: If(!@MT@ || @VX@ = Round(@F@.X + ox@S@, 0), @F@.W, Max(If(@F@.Tipo = "leyenda", @MINW@, -@F@.X), Min(gblAncho - @F@.X, @VX@ - @F@.X))),
nh@S@: If(!@MT@ || @VY@ = Round(@F@.Y + oy@S@, 0), @F@.H, Max(If(@F@.Tipo = "leyenda", @MINH@, -@F@.Y), Min(gblAlto - @F@.Y, @VY@ - @F@.Y)))""",
               F=f, VX=vx, VY=vy, S=s, MT=modo_tam(f), MINW=str(LEY_MIN_W), MINH=str(LEY_MIN_H))


ORDEN = "Orden: Coalesce(Max(colDeshacer, Orden), 0) + 1"


def apilar_mover(r, origen='"mover"'):
    """Historial: la forma r tal como estaba antes de moverla (o de cambiar su tamaño)."""
    return con("""Collect(
    colDeshacer,
    {
        @ORDEN@,
        Accion: "cambio",
        Origen: @O@,
        IdForma: @R@.Id,
        Trazos: CountRows(colTrazos),
        Antes: @R@
    }
)""", ORDEN=ORDEN, R=r, O=origen)


def origen_reglas(f):
    return con('If(@MT@, "tamano", "mover")', MT=modo_tam(f))


def apilar_cambio(origen):
    """Historial: la forma elegida tal como estaba antes del cambio. Una serie seguida de cambios con el
    mismo control sobre la misma forma queda como un solo paso de 'Deshacer'. La serie se corta
    (gblCorteSerie) al deshacer y al elegir una forma. Un cambio de propiedades desarma Mover."""
    return con("""// 'Deshacer' podrá devolver la forma a como estaba (un paso por serie de cambios seguidos
// con este control).
If(
    gblCorteSerie ||
    !(
        Last(colDeshacer).Accion = "cambio" && Last(colDeshacer).Origen = "@O@" &&
        Last(colDeshacer).IdForma = gblSel && Last(colDeshacer).Trazos = CountRows(colTrazos)
    ),
    Collect(
        colDeshacer,
        {
            @ORDEN@,
            Accion: "cambio",
            Origen: "@O@",
            IdForma: gblSel,
            Trazos: CountRows(colTrazos),
            Antes: LookUp(colFormas, Id = gblSel)
        }
    )
);
Set(gblCorteSerie, false);
Set(gblMovArmado, false)""", O=origen, ORDEN=ORDEN)


APILAR_ALTA = con("""Collect(
    colDeshacer,
    {
        @ORDEN@,
        Accion: "alta",
        Origen: "",
        IdForma: gblContador,
        Trazos: CountRows(colTrazos)
    }
);
Set(gblCorteSerie, true);
Set(gblMovArmado, false);
Set(gblRegTam, false)""", ORDEN=ORDEN)

# Alta de un símbolo: además recuerda la leyenda, que este símbolo puede crear (Origen "leyenda") o hacer
# crecer (Antes = la leyenda como estaba), para que 'Deshacer' la quite o la devuelva a como estaba.
APILAR_ALTA_SIMBOLO = con("""Collect(
    colDeshacer,
    {
        @ORDEN@,
        Accion: "alta",
        Origen: If(IsBlank(LookUp(colFormas, Tipo = "leyenda")), "leyenda", ""),
        IdForma: gblContador,
        Trazos: CountRows(colTrazos),
        Antes: LookUp(colFormas, Tipo = "leyenda")
    }
);
Set(gblCorteSerie, true);
Set(gblMovArmado, false);
Set(gblRegTam, false)""", ORDEN=ORDEN)


def ancho_leyenda(fh):
    """Ancho que necesita la leyenda con filas de alto fh (las mismas medidas de siempre)."""
    return con("""With(
    {
        fs: Max(Round(@FH@ * 58 / 100, 0), 7),
        ic: Max(Round(@FH@ * 68 / 100, 0), 8),
        pd: Max(Round(@FH@ / 4, 0), 3),
        largo: Max(Filter(colFormas, Tipo in @SIM@), Len(Texto))
    },
    pd * 3 + ic + Round(largo * fs * 56 / 100, 0) + 15
)""", FH=fh, SIM=SIMBOLOS)


def ajustar_leyenda(cuerpo):
    """With con nx, ny para la leyenda 'ley' con su tamaño nuevo wl x hl: conserva el borde más cercano al de
    la imagen (como si estuviera anclada a esa esquina) y queda dentro del recorte."""
    return con("""With(
    {
        x2: If(ley.X + ley.W / 2 > gblRecX + gblRecW / 2, ley.X + ley.W - wl, ley.X),
        y2: If(ley.Y + ley.H / 2 > gblRecY + gblRecH / 2, ley.Y + ley.H - hl, ley.Y)
    },
    With(
        {
            nx: Round(Max(gblRecX, Min(x2, gblRecX + gblRecW - wl)), 0),
            ny: Round(Max(gblRecY, Min(y2, gblRecY + gblRecH - hl)), 0)
        },
        @CUERPO@
    )
)""", CUERPO=en_linea(cuerpo, 8))


# Después de agregar un símbolo (va tras APILAR_ALTA_SIMBOLO).
LEYENDA_TRAS_SIMBOLO = con("""// La leyenda es un objeto más (se mueve y cambia de tamaño): nace con el primer símbolo, en la
// esquina y del tamaño elegidos en 'Leyenda', y crece una fila con cada tipo de símbolo nuevo.
With(
    {
        ley: LookUp(colFormas, Tipo = "leyenda"),
        n: @FILAS@,
        nuevoTipo: CountRows(Filter(colFormas, Tipo = gblHerramienta)) = 1
    },
    If(
        IsBlank(ley),
        With(
            { fh: Max(Round(gblRecW * gblLeyTam / 3000, 0), 10) },
            With(
                {
                    hl: Round(fh * (n + 0.5), 0),
                    wl: @ANCHO@,
                    pd: Max(Round(fh / 4, 0), 3)
                },
                Set(gblContador, gblContador + 1);
                Collect(
                    colFormas,
                    {
                        Id: gblContador,
                        Tipo: "leyenda",
                        X: Round(If(gblLeyEsquina in ["SD", "ID"], gblRecX + gblRecW - wl - pd, gblRecX + pd), 0),
                        Y: Round(If(gblLeyEsquina in ["SI", "SD"], gblRecY + pd, gblRecY + gblRecH - hl - pd), 0),
                        W: wl,
                        H: hl,
                        Color: "", Grosor: 0, Opacidad: 100, Texto: "Leyenda", Num: 0, Tam: 0, Ang: 0
                    }
                )
            )
        ),
        nuevoTipo,
        // Tipo de símbolo nuevo: una fila más, del mismo alto que las otras.
        With(
            { fh: ley.H / Max(n - 0.5, 1) },
            With(
                {
                    hl: Round(fh * (n + 0.5), 0),
                    wl: Max(ley.W, @ANCHO@)
                },
                @AJUSTAR@
            )
        )
    )
)""", FILAS=FILAS_LEYENDA, ANCHO=en_linea(ancho_leyenda("fh"), 20),
                           AJUSTAR=en_linea(ajustar_leyenda("Patch(colFormas, ley, { X: nx, Y: ny, W: wl, H: hl })"), 16))


def leyenda_svg(lx, ly, lw, lh, op, iconos):
    """SVG de la leyenda en la caja (lx, ly, lw, lh): una fila por tipo de símbolo colocado, con su ícono y el
    nombre que sale de la columna Texto de la primera forma de ese tipo."""
    return con("""With(
    {
        sim: Distinct(Filter(colFormas, Tipo in @SIM@), Tipo),
        lx: Round(@LX@, 0),
        ly: Round(@LY@, 0),
        lw: Max(Round(@LW@, 0), 1),
        lh: Max(Round(@LH@, 0), 1)
    },
    If(
        CountRows(sim) = 0,
        "",
        With(
            {
                n: CountRows(sim),
                bl: Max(Round(gblRecW / 900, 0), 1),
                largo: Max(Filter(colFormas, Tipo in @SIM@), Len(Texto))
            },
            // Alto de cada fila: el alto de la leyenda se reparte entre las filas y el margen (un cuarto
            // de fila arriba y otro abajo).
            With(
                { fh: lh / (n + 0.5) },
                With(
                    {
                        pd: Max(Round(fh / 4, 0), 1),
                        ic: Max(Round(fh * 68 / 100, 0), 4)
                    },
                    With(
                        {
                            // Letra: la que cabe por alto; si la leyenda es angosta, la que cabe a lo ancho.
                            fs: Max(Round(Min(fh * 58 / 100, (lw - 15 - pd * 3 - ic) / Max(largo * 56 / 100, 1)), 0), 4)
                        },
                        "<g opacity='" & @OP@ & "'>" &
                        "<rect x='" & lx & "' y='" & ly & "' width='" & lw & "' height='" & lh &
                        "' rx='" & pd & "' fill='#FFFFFF' fill-opacity='0.60'" &
                        " stroke='#000000' stroke-width='" & (bl + 2) & "'/>" &
                        Concat(
                            Sequence(n, 0),
                            With(
                                {
                                    cod: Index(sim, ThisRecord.Value + 1).Value,
                                    iy: ly + pd + Round(ThisRecord.Value * fh + fh / 2, 0),
                                    icx: lx + pd + Round(ic / 2, 0),
                                    h: Round(ic / 2, 0),
                                    b: Max(Round(ic / 12, 0), 1)
                                },
                                With(
                                    {
                                        cc: LookUp(colFormas, Tipo = cod, Color),
                                        nm: LookUp(colFormas, Tipo = cod, Texto)
                                    },
                                    @ICONOS@ &
                                    "<text x='" & (lx + pd * 2 + ic) & "' y='" & iy &
                                    "' font-family='Segoe UI, Arial, sans-serif' font-size='" & fs &
                                    "' fill='#000000' dominant-baseline='central'>" & EncodeHTML(nm) & "</text>"
                                )
                            ),
                            ""
                        ) &
                        "</g>"
                    )
                )
            )
        )
    )
)""", SIM=SIMBOLOS, LX=lx, LY=ly, LW=lw, LH=lh, OP=op, ICONOS=en_linea(iconos, 36))

# icoBorrarForma_3 (papelera de la lista): la forma borrada queda en el historial para 'Deshacer'.
BORRAR_FORMA = con("""// 'Deshacer' podrá devolver la forma borrada.
Collect(
    colDeshacer,
    {
        @ORDEN@,
        Accion: "baja",
        Origen: "",
        IdForma: ThisItem.Id,
        Trazos: CountRows(colTrazos),
        Antes: ThisItem
    }
);
Remove(colFormas, ThisItem);
Set(gblSel, 0);
Set(gblCorteSerie, true);
Set(gblMovArmado, false)""", ORDEN=ORDEN)

# Imagen del lápiz vacío (igual que la Uri de un trazo): 'Deshacer' no cuenta los trazos vacíos.
CAPTURA_LAPIZ = "With({ j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) }, Mid(j, 2, Len(j) - 2))"

APILAR_RECORTE = con("""// 'Deshacer' podrá volver al encuadre anterior (y la leyenda, a como estaba).
Collect(
    colDeshacer,
    {
        @ORDEN@,
        Accion: "recorte",
        Origen: "",
        IdForma: 0,
        Trazos: CountRows(colTrazos),
        Antes: LookUp(colFormas, Tipo = "leyenda"),
        RecX: gblRecX,
        RecY: gblRecY,
        RecW: gblRecW,
        RecH: gblRecH
    }
);
// La leyenda sigue dentro del recorte nuevo, en el mismo lugar relativo y con el mismo tamaño relativo
// (antes se dibujaba siempre en una esquina del recorte).
With(
    {
        ley: LookUp(colFormas, Tipo = "leyenda"),
        rw: Max(sx2 - sx1, 80),
        rh: Max(sy2 - sy1, 80)
    },
    If(
        !IsBlank(ley),
        With(
            {
                k: rw / gblRecW,
                cxl: (ley.X + ley.W / 2 - gblRecX) / gblRecW,
                cyl: (ley.Y + ley.H / 2 - gblRecY) / gblRecH
            },
            With(
                {
                    wl: Max(Round(ley.W * k, 0), @MINW@),
                    hl: Max(Round(ley.H * k, 0), @MINH@)
                },
                Patch(
                    colFormas,
                    ley,
                    {
                        X: Round(Max(sx1, Min(sx1 + cxl * rw - wl / 2, sx1 + rw - wl)), 0),
                        Y: Round(Max(sy1, Min(sy1 + cyl * rh - hl / 2, sy1 + rh - hl)), 0),
                        W: wl,
                        H: hl
                    }
                )
            )
        )
    )
)""", ORDEN=ORDEN, MINW=str(LEY_MIN_W), MINH=str(LEY_MIN_H))


def nombre_forma(r):
    return con('Switch(@R@.Tipo, "rect", "Rectángulo", "ellipse", "Elipse", "line", "Línea", "arrow", "Flecha", '
               '"text", "Texto", "number", "Número " & @R@.Num, "leyenda", "Leyenda", Coalesce(@R@.Texto, @R@.Tipo))',
               R=r)


# Aplica un movimiento de las reglas que todavía no se haya confirmado. Va al inicio de toda acción que
# cambie la forma elegida, la herramienta o la vista, o que agregue formas.
CONFIRMAR = con("""// Si quedó un movimiento (o un cambio de tamaño) de las reglas sin confirmar, se aplica ahora.
With(
    {
        f0: LookUp(colFormas, Id = gblSel),
        vx0: Round(sldRegX_3.Value, 0),
        vy0: Round(-sldRegY_3.Value, 0)
    },
    With(
        {
            @LIM@
        },
        If(
            gblMovArrastre && gblMovId = gblSel && sldRegX_3.Visible && !IsBlank(f0) &&
            (vx0 <> Round(f0.X + ox0, 0) || vy0 <> Round(f0.Y + oy0, 0)),
            With(
                {
                    @DEST@
                },
                If(
                    nx0 <> f0.X || ny0 <> f0.Y || nw0 <> f0.W || nh0 <> f0.H,
                    @HIST@;
                    Patch(colFormas, f0, { X: nx0, Y: ny0, W: nw0, H: nh0 })
                )
            )
        )
    )
);
// Las reglas quedan alineadas con la forma (también si el borde de la imagen la detuvo).
Set(gblMovArrastre, false);
Set(gblPulsoMov, true);
Set(gblPulsoMov, false);""", LIM=en_linea(limites("f0", "0"), 12), DEST=en_linea(destino("f0", "vx0", "vy0", "0"), 20),
                HIST=en_linea(apilar_mover("f0", origen_reglas("f0")), 20))

# Las reglas vuelven a la forma elegida y no queda nada pendiente.
SINCRONIZAR = """// Las reglas vuelven a la forma elegida (sin movimiento pendiente).
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulsoMov, true);
Set(gblPulsoMov, false)"""

# Rama "mover" de btnCelda_3 (la primera del Switch). El movimiento pendiente ya se confirmó al inicio.
RAMA_MOVER = con("""// Mover: un toque sobre una forma la elige y la deja lista; el toque siguiente en otro lugar la
// lleva allí (una vez); en modo "Tamaño" (⤡) lleva allí su extremo X + W, Y + H. Un toque en un lugar
// vacío sin forma lista quita la selección. Va primero para que nunca fije un "primer punto".
gblHerramienta = "mover",
With(
    {
        tol: gblVisW / nc / 2,
        cajas: @CAJAS@,
        sel: LookUp(colFormas, Id = gblSel),
        ley: LookUp(colFormas, Tipo = "leyenda")
    },
    With(
        {
            // Forma bajo el toque (tolerancia: media celda).
            toque: If(
                // 0) La leyenda se dibuja encima de todo: va primero y se toca en cualquier parte de su caja.
                @LEY_VISIBLE@ &&
                px >= ley.X - tol && px <= ley.X + ley.W + tol &&
                py >= ley.Y - tol && py <= ley.Y + ley.H + tol,
                ley,
                With(
                    {
                        // 1) Símbolos, textos y números (se ven rellenos) tienen prioridad: la ÚLTIMA
                        //    de colFormas que contiene el punto es la que se dibuja encima.
                        s: Last(
                            Filter(
                                colFormas,
                                !(ThisRecord.Tipo in cajas) && ThisRecord.Tipo <> "leyenda" &&
                                Switch(
                                    ThisRecord.Tipo,
                                    // Texto: X es el inicio de la línea e Y su centro.
                                    "text",
                                    px >= ThisRecord.X - tol &&
                                    px <= ThisRecord.X + Max(Len(ThisRecord.Texto), 1) * ThisRecord.Tam * 0.6 + tol &&
                                    Abs(ThisRecord.Y - py) <= ThisRecord.Tam / 2 + tol,
                                    // Número: círculo de radio Tam / 1,6 centrado en X, Y.
                                    "number",
                                    Abs(ThisRecord.X - px) <= ThisRecord.Tam / 1.6 + tol &&
                                    Abs(ThisRecord.Y - py) <= ThisRecord.Tam / 1.6 + tol,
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
                        // 2) Rectángulo y elipse son huecos, y línea y flecha son un segmento: solo
                        //    cuenta un toque cerca del trazo, no el interior de la caja.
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
                )
            )
        },
        If(
            // a) Toque sobre una forma: se elige y queda lista para llevarla con el próximo toque.
            //    Si ya estaba lista y no es una caja, el toque sobre ella misma la mueve (así se
            //    puede correr una celda); una caja se elige tocando su borde.
            !IsBlank(toque) && !(gblMovArmado && toque.Id = gblSel && !(toque.Tipo in cajas)),
            // Otra forma: las reglas vuelven a mover.
            If(toque.Id <> gblSel, Set(gblRegTam, false));
            Set(gblSel, toque.Id);
            Set(gblMovArmado, true);
            Set(
                gblEstado,
                "Forma " & toque.Id & " (" & @NOMBRE_TOQUE@ & ") elegida: " &
                If(
                    @MT_TOQUE@,
                    "toca dónde quieres su esquina inferior derecha o arrastra los círculos naranjas.",
                    "toca el lugar a donde la quieres llevar o usa los círculos cian junto a la imagen." &
                    If(toque.Tipo in @CT@, " ⤡ cambia su tamaño.", "")
                )
            ),
            // b) Toque en otro lugar con una forma lista: se lleva allí (una vez). En modo "Tamaño", su
            //    extremo X + W, Y + H va al punto tocado.
            gblMovArmado && !IsBlank(sel),
            With(
                {
                    @LIM@
                },
                With(
                    {
                        nx: If(@MT_SEL@, sel.X, Max(-izq, Min(gblAncho - der, Round(px - ox, 0)))),
                        ny: If(@MT_SEL@, sel.Y, Max(-arr, Min(gblAlto - aba, Round(py - oy, 0)))),
                        nw: If(@MT_SEL@, Max(If(sel.Tipo = "leyenda", @MINW@, -sel.X), Min(gblAncho - sel.X, Round(px - sel.X, 0))), sel.W),
                        nh: If(@MT_SEL@, Max(If(sel.Tipo = "leyenda", @MINH@, -sel.Y), Min(gblAlto - sel.Y, Round(py - sel.Y, 0))), sel.H)
                    },
                    If(
                        nx <> sel.X || ny <> sel.Y || nw <> sel.W || nh <> sel.H,
                        @HIST@;
                        Patch(colFormas, sel, { X: nx, Y: ny, W: nw, H: nh })
                    );
                    Set(
                        gblEstado,
                        "Forma " & sel.Id & If(@MT_SEL@, ": tamaño cambiado.", " movida.") &
                        " Para hacerlo otra vez con un toque, tócala de nuevo; también puedes usar los círculos. " &
                        "'Deshacer' la devuelve."
                    )
                )
            );
            Set(gblMovArmado, false),
            // c) Toque en un lugar vacío sin forma lista: se quita la selección.
            Set(gblSel, 0);
            Set(gblMovArmado, false);
            Set(gblRegTam, false);
            Set(
                gblEstado,
                "Ninguna forma elegida. Toca una forma, o elígela en la lista '2. Ajuste fino', para moverla."
            )
        )
    );
    Set(gblCorteSerie, true);
    Set(gblMovArrastre, false);
    Set(gblMovPrevX, -1);
    Set(gblMovPrevY, -1);
    Set(gblPulsoMov, true);
    Set(gblPulsoMov, false)
),
""", CAJAS=CAJAS, CT=CON_TAMANO, NOMBRE_TOQUE=nombre_forma("toque"), LEY_VISIBLE=ley_visible("ley"),
                 MT_TOQUE=modo_tam("toque"), MT_SEL=modo_tam("sel"), MINW=str(LEY_MIN_W), MINH=str(LEY_MIN_H),
                 LIM=en_linea(limites("sel"), 20), HIST=en_linea(apilar_mover("sel", origen_reglas("sel")), 24))

# Rama de btnCelda_3 que va justo después de "mover": tocar un símbolo o la leyenda con una herramienta de
# dibujo activa "Mover" y lo deja listo. Solo cuenta su caja (al menos su celda): un toque en la celda vecina
# no lo elige, así se pueden seguir poniendo símbolos uno al lado del otro.
TOQUE_SIMBOLO = con("""With(
    {
        ley: LookUp(colFormas, Tipo = "leyenda"),
        celda: gblVisW / nc
    },
    If(
        // La leyenda se dibuja encima de todo: va primero.
        @LEY_VISIBLE@ &&
        px >= ley.X && px <= ley.X + ley.W && py >= ley.Y && py <= ley.Y + ley.H,
        ley,
        // El último de la lista es el que se ve encima.
        Last(
            Filter(
                colFormas,
                Tipo in @SIM@ &&
                Abs(X - px) < Max(Abs(W), celda) / 2 &&
                Abs(Y - py) < Max(Abs(H), celda) / 2
            )
        )
    )
)""", LEY_VISIBLE=ley_visible("ley"), SIM=SIMBOLOS)

RAMA_TOQUE_SIMBOLO = con("""// Tocar un símbolo o la leyenda con una herramienta de dibujo activa "Mover": el toque siguiente lo
// lleva a ese lugar (o se arrastran los círculos cian). Con un primer punto marcado, el toque sigue
// siendo el segundo punto de la forma.
!gblHayP1 && gblHerramienta in @DIBUJO@ &&
!IsBlank(
    @TOQUE@
),
With(
    {
        toque: @TOQUE2@
    },
    If(toque.Id <> gblSel, Set(gblRegTam, false));
    Set(gblSel, toque.Id);
    Set(gblHerramienta, "mover");
    Set(gblMovArmado, true);
    Set(gblCorteSerie, true);
    Set(
        gblEstado,
        If(toque.Tipo = "leyenda", "Leyenda", Coalesce(toque.Texto, "Símbolo")) &
        ": se activó Mover. Toca su nuevo lugar o arrastra los círculos cian junto a la imagen." &
        If(
            toque.Tipo = "leyenda",
            " ⤡ cambia su tamaño.",
            " Para seguir agregando, elige otra vez el símbolo en 'Símbolos'."
        )
    )
);
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulsoMov, true);
Set(gblPulsoMov, false),
""", DIBUJO=DIBUJO, TOQUE=en_linea(TOQUE_SIMBOLO, 4), TOQUE2=en_linea(TOQUE_SIMBOLO, 8))

def elegir(id_forma, tamano):
    """Elige una forma y activa "Mover" (con la forma lista para el próximo toque); 'tamano' pone las reglas
    en modo "Tamaño"."""
    return con("""@CONFIRMAR@
// Si se viene del lápiz, la tinta sin fijar se fija antes de cambiar de herramienta.
If(
    gblHerramienta = "pen",
    @TRAZO@
);
Set(gblSel, @ID@);
Set(gblHerramienta, "mover");
Set(gblMovArmado, true);
Set(gblRegTam, @TAM@);
Set(gblCorteSerie, true);
Set(gblHayP1, false);
With(
    { fs: LookUp(colFormas, Id = gblSel) },
    With(
        {
            ax: Round(@CX@, 0),
            ay: Round(@CY@, 0)
        },
        // Con zoom, si la forma está fuera de la vista, la vista se centra en ella (el zoom no cambia).
        If(
            gblZoom > 1 &&
            (ax < Round(gblVisX, 0) || ax > Round(gblVisX + gblVisW, 0) ||
             ay < Round(gblVisY, 0) || ay > Round(gblVisY + gblVisH, 0)),
            Set(gblVisX, Round(Max(gblRecX, Min(ax - gblVisW / 2, gblRecX + gblRecW - gblVisW)), 0));
            Set(gblVisY, Round(Max(gblRecY, Min(ay - gblVisH / 2, gblRecY + gblRecH - gblVisH)), 0))
        );
        Set(
            gblEstado,
            "Forma " & fs.Id & " (" & @NOMBRE@ & ") elegida: " &
            If(
                @MT@,
                "arrastra el círculo de abajo para el ancho y el de la derecha para el alto, o toca dónde " &
                "quieres su esquina inferior derecha.",
                "toca en la imagen el lugar a donde la quieres llevar" &
                If(
                    ax < Round(gblRecX, 0) || ax > Round(gblRecX + gblRecW, 0) ||
                    ay < Round(gblRecY, 0) || ay > Round(gblRecY + gblRecH, 0),
                    " (ahora está fuera del recorte).",
                    " o arrastra los círculos cian junto a la imagen."
                ) &
                If(fs.Tipo in @CT@, " ⤡ cambia su tamaño.", "")
            )
        )
    )
);
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulso, true);
Set(gblPulso, false)""", CONFIRMAR=CONFIRMAR, TRAZO=en_linea(TRAZO_LAPIZ, 4), ID=id_forma, TAM=tamano,
               CX=centro("fs", "X"), CY=centro("fs", "Y"), MT=modo_tam("fs"), CT=CON_TAMANO,
               NOMBRE=nombre_forma("fs"))


# galFormas_3.OnSelect: elegir una forma en "2. Ajuste fino" activa Mover y la deja lista.
FORMAS_ONSELECT = ("// Elegir una forma en esta lista activa \"Mover\": aparecen los círculos cian para arrastrarla y\n"
                   "// el próximo toque en la imagen la lleva a ese lugar.\n" + elegir("ThisItem.Id", "false"))

# btnLeyAccion_3.OnSelect (sección Leyenda): elige la leyenda para moverla o para cambiar su tamaño.
LEYENDA_ACCION_ONSELECT = ("// Elige la leyenda: \"Mover\" la deja lista para moverla; \"Tamaño\" pone las reglas en modo Tamaño.\n"
                           + elegir('LookUp(colFormas, Tipo = "leyenda", Id)', 'ThisItem.Cod = "tam"'))

# btnRegModo_3.OnSelect (⤡ junto a las reglas): alterna entre mover y cambiar el tamaño.
REGMODO_ONSELECT = con("""@CONFIRMAR@
Set(gblRegTam, !gblRegTam);
// Con la herramienta Mover, el próximo toque también sirve: mueve o pone ahí la esquina.
Set(gblMovArmado, gblHerramienta = "mover");
Set(gblCorteSerie, true);
Set(
    gblEstado,
    If(
        gblRegTam,
        "Tamaño: arrastra el círculo de abajo para el ancho y el de la derecha para el alto" &
        If(gblHerramienta = "mover", ", o toca dónde quieres la esquina inferior derecha", "") &
        ". Toca ⤡ otra vez para volver a mover.",
        "Mover: arrastra los círculos cian" & If(gblHerramienta = "mover", " o toca su nuevo lugar", "") & "."
    )
);
@SINCRONIZAR@""", CONFIRMAR=CONFIRMAR, SINCRONIZAR=SINCRONIZAR)

# btnHerramienta_3.OnSelect
HERRAMIENTA_ONSELECT = con("""@CONFIRMAR@
// Al dejar el lápiz, la tinta sin fijar se fija ahora (con la vista actual). Antes se agregaba un
// trazo vacío cada vez que se elegía cualquier herramienta.
If(
    gblHerramienta = "pen" && ThisItem.Cod <> "pen",
    @TRAZO@
);
Set(
    gblEstado,
    If(gblHerramienta = "pen" && ThisItem.Cod <> "pen", "Trazos del lápiz fijados. ", "") &
    Switch(
        ThisItem.Cod,
        "text",   "Escribe el texto en la casilla de arriba y toca donde colocarlo.",
        "number", "Toca donde poner el siguiente número.",
        "crop",   "Toca dos esquinas para recortar.",
        "zoom",   "Toca dos esquinas de la zona a ampliar. Solo cambia la vista; la imagen no se modifica.",
        "pen",    "Dibuja a mano y pulsa 'Fijar trazos'.",
        "mover",  "Mover: toca una forma y luego su nuevo lugar, o arrastra los círculos cian. ⤡ cambia el tamaño de la leyenda y de las cajas.",
        "Toca dos puntos: inicio y fin de la forma."
    )
);
// Al entrar al lápiz se guarda cómo se ve el lápiz vacío: así 'Deshacer' reconoce los trazos
// vacíos (capturas sin dibujo al salir del lápiz) y no los cuenta como un paso.
If(
    ThisItem.Cod = "pen" && gblHerramienta <> "pen",
    Set(gblTintaVacia, @CAPTURA@)
);
Set(gblHerramienta, ThisItem.Cod);
Set(gblHayP1, false);
Set(gblMovArmado, false);
Set(gblRegTam, false);
@SINCRONIZAR@""", CONFIRMAR=CONFIRMAR, TRAZO=en_linea(TRAZO_LAPIZ, 4), SINCRONIZAR=SINCRONIZAR, CAPTURA=CAPTURA_LAPIZ)

# btnDeshacer_3.OnSelect
DESHACER_ONSELECT = con("""// Deshacer, en este orden:
// 1) un movimiento de las reglas sin confirmar: solo se cancela;
// 2) un primer punto marcado (formas de dos toques, recorte, zoom): solo se cancela;
// 3) con el lápiz: se descarta la tinta sin fijar (como antes);
// 4) lo último que se hizo: un trazo del lápiz ya fijado o lo último del historial colDeshacer
//    (forma agregada, cambio o movimiento de una forma, recorte). Antes, sin el lápiz, no hacía nada.
If(
    imgFantasma_3.Visible,
    Set(gblEstado, "Movimiento cancelado."),

    gblHayP1,
    Set(gblEstado, "Primer punto cancelado."),

    gblHerramienta = "pen",
    @TRAZO@;
    Remove(colTrazos, Last(colTrazos));
    Set(gblSel, 0);
    Set(
        gblEstado,
        "Se descartó la tinta del lápiz sin fijar. Para deshacer lo anterior, elige otra herramienta " &
        "y vuelve a pulsar Deshacer."
    ),

    With(
        {
            h: Last(
                Filter(
                    colDeshacer,
                    Accion in ["recorte", "baja"] || !IsBlank(LookUp(colFormas, Id = IdForma))
                )
            ),
            // Último trazo con tinta. Los vacíos (capturas sin dibujo, iguales a gblTintaVacia)
            // no cuentan como un paso. Los Id de colTrazos son 1, 2, 3...: solo se quitan del final.
            tr: Last(Filter(colTrazos, Uri <> gblTintaVacia))
        },
        If(
            // Lo último que se hizo es un trazo del lápiz: se quita (con los vacíos que lo siguen).
            !IsBlank(tr) && tr.Id > Coalesce(h.Trazos, 0),
            RemoveIf(colTrazos, Id >= tr.Id);
            Set(gblEstado, "Se quitó el último trazo del lápiz."),

            // Sin historial solo pueden quedar trazos vacíos: se quitan.
            IsBlank(h),
            Clear(colTrazos);
            Set(gblEstado, "No hay nada que deshacer."),

            // Los trazos posteriores a h son vacíos: se quitan junto con este paso.
            RemoveIf(colTrazos, Id > h.Trazos);
            If(
                h.Accion = "alta",
                With(
                    { fa: LookUp(colFormas, Id = h.IdForma) },
                    // Si era el último número, la numeración vuelve atrás.
                    If(fa.Tipo = "number" && fa.Num = gblNumero, Set(gblNumero, gblNumero - 1));
                    Remove(colFormas, fa)
                );
                // Si ese símbolo creó la leyenda, se quita; si la hizo crecer, vuelve a como estaba.
                If(
                    h.Origen = "leyenda",
                    RemoveIf(colFormas, Tipo = "leyenda"),
                    !IsBlank(LookUp(colFormas, Id = h.Antes.Id)),
                    Patch(colFormas, LookUp(colFormas, Id = h.Antes.Id), h.Antes)
                );
                Set(gblSel, 0);
                Set(gblEstado, "Se quitó la forma " & h.IdForma & "."),

                h.Accion = "baja",
                Collect(colFormas, h.Antes);
                Set(gblSel, h.IdForma);
                Set(gblEstado, "Volvió la forma " & h.IdForma & "."),

                h.Accion = "recorte",
                Set(gblRecX, h.RecX);
                Set(gblRecY, h.RecY);
                Set(gblRecW, h.RecW);
                Set(gblRecH, h.RecH);
                Set(gblZoom, 1);
                Set(gblVisX, gblRecX);
                Set(gblVisY, gblRecY);
                Set(gblVisW, gblRecW);
                Set(gblVisH, gblRecH);
                // La leyenda vuelve a como estaba antes del recorte.
                If(
                    !IsBlank(LookUp(colFormas, Id = h.Antes.Id)),
                    Patch(colFormas, LookUp(colFormas, Id = h.Antes.Id), h.Antes)
                );
                Set(gblEstado, "Se deshizo el recorte."),

                // "cambio": la forma vuelve a como estaba (posición, color, tamaño, giro, texto...).
                Patch(colFormas, LookUp(colFormas, Id = h.IdForma), h.Antes);
                Set(gblSel, h.IdForma);
                Set(gblEstado, "La forma " & h.IdForma & " volvió a como estaba.")
            );
            RemoveIf(colDeshacer, Orden >= h.Orden)
        )
    )
);
Set(gblHayP1, false);
Set(gblMovArmado, false);
// Lo próximo que se cambie empieza un paso nuevo de 'Deshacer'.
Set(gblCorteSerie, true);
@SINCRONIZAR@""", TRAZO=en_linea(TRAZO_LAPIZ, 4), SINCRONIZAR=SINCRONIZAR)

# tmrMover_3.OnTimerEnd
TEMPORIZADOR_FIN = con("""// Cada 500 ms mientras se usan las reglas: si siguen moviéndose solo recuerda su valor; cuando
// llevan 500 ms quietas después de que el usuario las movió, confirma la posición en colFormas
// (el SVG se recompone una sola vez).
With(
    {
        f: LookUp(colFormas, Id = gblSel),
        vx: Round(sldRegX_3.Value, 0),
        vy: Round(-sldRegY_3.Value, 0)
    },
    With(
        {
            @LIM@
        },
        If(
            // 1) Las reglas todavía se mueven: se recuerda el valor y se espera otro tic.
            vx <> gblMovPrevX || vy <> gblMovPrevY,
            Set(gblMovPrevX, vx);
            Set(gblMovPrevY, vy),

            // 2) Quietas, movidas por el usuario sobre esta misma forma y distintas de lo guardado.
            gblMovArrastre && gblMovId = gblSel && !IsBlank(f) &&
            (vx <> Round(f.X + ox, 0) || vy <> Round(f.Y + oy, 0)),
            With(
                {
                    @DEST@
                },
                If(
                    nx <> f.X || ny <> f.Y || nw <> f.W || nh <> f.H,
                    @HIST@;
                    Patch(colFormas, f, { X: nx, Y: ny, W: nw, H: nh });
                    Set(
                        gblEstado,
                        "Forma " & f.Id & If(@MT@, ": tamaño cambiado", " movida") &
                        ". 'Deshacer' la devuelve a como estaba."
                    ),
                    Set(
                        gblEstado,
                        If(
                            @MT@,
                            "No cambió: llegó al borde de la imagen o al tamaño mínimo.",
                            "La forma ya está en el borde: no puede salir de la imagen."
                        )
                    )
                );
                // Si el borde de la imagen (o el tamaño mínimo) la detuvo, la regla vuelve a la forma.
                If(
                    Round(nx + If(@MT@, nw, ox), 0) <> vx || Round(ny + If(@MT@, nh, oy), 0) <> vy,
                    Set(gblPulsoMov, true);
                    Set(gblPulsoMov, false)
                )
            );
            Set(gblMovArrastre, false),

            // 3) Nada que confirmar (la regla volvió al lugar de la forma).
            gblMovArrastre,
            Set(gblMovArrastre, false)
        )
    )
)""", LIM=en_linea(limites("f"), 12), DEST=en_linea(destino("f", "vx", "vy"), 20),
                       HIST=en_linea(apilar_mover("f", origen_reglas("f")), 20), MT=modo_tam("f"))


def visible_reglas():
    return con("""// Las reglas aparecen al agregar una forma o al elegirla (menos con el lápiz), si su punto de
// anclaje está dentro de la vista (se compara redondeado, igual que Min, Max y Default). En modo
// "Tamaño" el anclaje es el extremo X + W, Y + H.
!IsBlank(gblBase64) && gblSel > 0 && gblHerramienta <> "pen" &&
With(
    { f: LookUp(colFormas, Id = gblSel) },
    !IsBlank(f) &&
    With(
        {
            ax: Round(@AX@, 0),
            ay: Round(@AY@, 0)
        },
        ax >= Round(gblVisX, 0) && ax <= Round(gblVisX + gblVisW, 0) &&
        ay >= Round(gblVisY, 0) && ay <= Round(gblVisY + gblVisH, 0)
    )
)""", AX=ancla("f", "X"), AY=ancla("f", "Y"))


# Hay un movimiento pendiente: las reglas no coinciden con la forma guardada.
PENDIENTE = con("""// Hay un movimiento (o un cambio de tamaño) pendiente: las reglas no están donde la forma guardada.
sldRegX_3.Visible &&
With(
    { f: LookUp(colFormas, Id = gblSel) },
    Round(sldRegX_3.Value, 0) <> Round(@AX@, 0) ||
    Round(-sldRegY_3.Value, 0) <> Round(@AY@, 0)
)""", AX=ancla("f", "X"), AY=ancla("f", "Y"))


def regla_onchange(eje):
    valor = "Self.Value" if eje == "X" else "-Self.Value"
    return con("""// Solo cuenta como movimiento del usuario si la regla quedó distinta de la forma guardada
// (un Reset o un cambio de Default la dejan igual): así el temporizador no confirma nada por error.
With(
    { f: LookUp(colFormas, Id = gblSel) },
    If(
        // Oculta, la regla puede quedar recortada por Min/Max (forma fuera de la vista): no cuenta.
        Self.Visible && !IsBlank(f) &&
        Round(@V@, 0) <> Round(@A@, 0),
        Set(gblMovArrastre, true);
        Set(gblMovId, gblSel);
        Set(gblMovArmado, false);
        Set(
            gblEstado,
            "Suelta el círculo: " & If(@MT@, "el tamaño nuevo", "la nueva posición") & " se confirma sola en un instante."
        )
    )
)""", V=valor, A=ancla("f", eje), MT=modo_tam("f"))


def geometria(expr):
    """Envuelve expr con f, ox/oy, la caja (izq, der, arr, aba), lo nuevo según las reglas (nx, ny, nw, nh) y
    g: la forma como quedaría, con su anclaje (oxg, oyg) y su caja (izqg, derg, arrg, abag)."""
    return con("""With(
    {
        f: LookUp(colFormas, Id = gblSel),
        vx: Round(sldRegX_3.Value, 0),
        vy: Round(-sldRegY_3.Value, 0)
    },
    With(
        {
            @LIM@
        },
        With(
            {
                @DEST@
            },
            With(
                {
                    // La forma como quedaría: otra posición (mover) u otro tamaño (modo "Tamaño").
                    g: {
                        Id: f.Id, Tipo: f.Tipo, X: nx, Y: ny, W: nw, H: nh, Color: f.Color, Grosor: f.Grosor,
                        Opacidad: f.Opacidad, Texto: f.Texto, Num: f.Num, Tam: f.Tam, Ang: f.Ang
                    }
                },
                With(
                    {
                        @LIMG@
                    },
                    @EXPR@
                )
            )
        )
    )
)""", LIM=en_linea(limites("f"), 12), DEST=en_linea(destino("f", "vx", "vy"), 16),
               LIMG=en_linea(limites("g", "g"), 24), EXPR=en_linea(expr, 20))


ESCALA_X = "imgLienzo_3.Width / Max(gblVisW, 1)"
ESCALA_Y = "imgLienzo_3.Height / Max(gblVisH, 1)"


def controles_lienzo_abajo(render, iconos):
    """Vista previa, marco, guías y coordenadas: debajo de la rejilla de toques (no le roban clics)."""
    fantasma_img = geometria(con("""// Vista previa de la forma elegida mientras se arrastran las reglas. Es liviana: lleva solo
// esa forma (sin la imagen de fondo), dibujada igual que en lblSvg_3 en su lugar o tamaño nuevo (g).
"data:image/svg+xml;utf8," &
EncodeUrl(
    "<svg xmlns='http://www.w3.org/2000/svg' width='" & Round(gblVisW, 0) &
    "' height='" & Round(gblVisH, 0) & "' viewBox='" & Round(gblVisX, 0) & " " &
    Round(gblVisY, 0) & " " & Round(gblVisW, 0) & " " & Round(gblVisH, 0) & "'>" &
    "<g opacity='0.75'>" &
    If(
        g.Tipo = "leyenda",
        @LEYENDA@,
        @RENDER@
    ) &
    "</g></svg>"
)""", RENDER=en_linea(render, 8), LEYENDA=en_linea(leyenda_svg("g.X", "g.Y", "g.W", "g.H", '"1"', iconos), 8)))
    texto = control("imgFantasma_3", "Image@2.2.3", {
        "BorderColor": "RGBA(0, 0, 0, 0)",
        "Height": "imgLienzo_3.Height",
        "Image": fantasma_img,
        "ImagePosition": "ImagePosition.Fill",
        "Visible": PENDIENTE,
        "Width": "imgLienzo_3.Width",
        "X": "imgLienzo_3.X",
        "Y": "imgLienzo_3.Y",
    })
    texto += control("shpMarco_3", "Rectangle@2.3.0", {
        "BorderColor": "RGBA(0, 229, 255, 1)",
        "BorderStyle": "BorderStyle.Dashed",
        "BorderThickness": "2",
        "Fill": "RGBA(0, 229, 255, 0.10)",
        "Height": geometria(f"Max((abag - arrg) * {ESCALA_Y} + 8, 14)"),
        "Visible": "// Marca la forma elegida (y la sigue mientras se arrastran las reglas).\nsldRegX_3.Visible",
        "Width": geometria(f"Max((derg - izqg) * {ESCALA_X} + 8, 14)"),
        "X": geometria(f"imgLienzo_3.X + (g.X + (izqg + derg) / 2 - gblVisX) * {ESCALA_X} - Self.Width / 2"),
        "Y": geometria(f"imgLienzo_3.Y + (g.Y + (arrg + abag) / 2 - gblVisY) * {ESCALA_Y} - Self.Height / 2"),
    })
    texto += control("shpGuiaV_3", "Rectangle@2.3.0", {
        "Fill": "RGBA(0, 229, 255, 0.85)",
        "Height": "imgLienzo_3.Height",
        "Visible": "imgFantasma_3.Visible",
        "Width": "1",
        "X": geometria(f"imgLienzo_3.X + (g.X + oxg - gblVisX) * {ESCALA_X}"),
        "Y": "imgLienzo_3.Y",
    })
    texto += control("shpGuiaH_3", "Rectangle@2.3.0", {
        "Fill": "RGBA(0, 229, 255, 0.85)",
        "Height": "1",
        "Visible": "imgFantasma_3.Visible",
        "Width": "imgLienzo_3.Width",
        "X": "imgLienzo_3.X",
        "Y": geometria(f"imgLienzo_3.Y + (g.Y + oyg - gblVisY) * {ESCALA_Y}"),
    })
    texto += control("lblCoord_3", "Label@2.5.1", {
        "Color": "RGBA(255, 255, 255, 1)",
        "Fill": "RGBA(0, 62, 108, 0.80)",
        "Font": "Font.'Segoe UI'",
        "Height": "22",
        "PaddingLeft": "6",
        "Size": "9",
        "Text": geometria(con('If(\n    @MT@,\n    "Nuevo tamaño: " & Round(Abs(nw), 0) & " × " & Round(Abs(nh), 0),\n'
                              '    "Nueva posición: X " & Round(nx, 0) & " · Y " & Round(ny, 0)\n'
                              ') & " (se confirma al detenerse)"', MT=modo_tam("f"))),
        "Visible": "imgFantasma_3.Visible",
        "Width": "300",
        "X": "imgLienzo_3.X + 4",
        "Y": "imgLienzo_3.Y + 4",
    })
    return texto


def reglas():
    """Reglas en el margen fijo del lienzo, separadas de la rejilla de toques, y el botón ⤡ en la esquina
    donde se juntan (alterna entre mover y cambiar el tamaño)."""
    con_f = "With(\n    { f: LookUp(colFormas, Id = gblSel) },\n    @X@\n)"
    comun = {
        "HandleActiveFill": "RGBA(0, 120, 212, 1)",
        # Cian para mover; naranja en modo "Tamaño".
        "HandleFill": con(con_f, X=con("If(@MT@, RGBA(255, 140, 0, 1), RGBA(0, 229, 255, 1))", MT=modo_tam("f"))),
        "HandleHoverFill": "RGBA(0, 120, 212, 1)",
        "HandleSize": "22",
        "RailFill": "RGBA(210, 210, 210, 1)",
        "RailHoverFill": "RGBA(190, 190, 190, 1)",
        "Reset": "gblPulso || gblPulsoMov",
        "ShowValue": "false",
        "ValueFill": "RGBA(210, 210, 210, 1)",
        "ValueHoverFill": "RGBA(190, 190, 190, 1)",
    }
    texto = control("sldRegX_3", "Classic/Slider@2.1.0", {
        **comun,
        "AccessibleLabel": "\"Mover la forma elegida a la izquierda o a la derecha, o cambiar su ancho\"",
        "Default": con(con_f, X=con("Round(@A@, 0)", A=ancla("f", "X"))),
        "Height": str(GROSOR_REGLA),
        "Layout": "Layout.Horizontal",
        # El riel cubre exactamente la vista: el círculo queda a la altura de la forma.
        "Max": "Round(gblVisX + gblVisW, 0)",
        "Min": "Round(gblVisX, 0)",
        "OnChange": regla_onchange("X"),
        "Tooltip": con(con_f, X=con('If(@MT@, "Arrastra el círculo para cambiar el ancho", '
                                    '"Arrastra el círculo para mover la forma elegida a la izquierda o a la derecha")',
                                    MT=modo_tam("f"))),
        "Visible": visible_reglas(),
        "Width": "imgLienzo_3.Width + 22",
        "X": "imgLienzo_3.X - 11",
        "Y": f"imgLienzo_3.Y + imgLienzo_3.Height + {SEPARACION}",
    })
    texto += control("sldRegY_3", "Classic/Slider@2.1.0", {
        **comun,
        "AccessibleLabel": "\"Mover la forma elegida hacia arriba o hacia abajo, o cambiar su alto\"",
        "Default": "// Valor NEGATIVO de la Y: el deslizador vertical crece hacia arriba\n"
                   "// y la Y de la imagen crece hacia abajo.\n"
                   "-1 * " + con(con_f, X=con("Round(@A@, 0)", A=ancla("f", "Y"))),
        "Height": "imgLienzo_3.Height + 22",
        "Layout": "Layout.Vertical",
        "Max": "-Round(gblVisY, 0)",
        "Min": "-Round(gblVisY + gblVisH, 0)",
        "OnChange": regla_onchange("Y"),
        "Tooltip": con(con_f, X=con('If(@MT@, "Arrastra el círculo para cambiar el alto", '
                                    '"Arrastra el círculo para mover la forma elegida hacia arriba o hacia abajo")',
                                    MT=modo_tam("f"))),
        "Visible": "sldRegX_3.Visible",
        "Width": str(GROSOR_REGLA),
        "X": f"imgLienzo_3.X + imgLienzo_3.Width + {SEPARACION}",
        "Y": "imgLienzo_3.Y - 11",
    })
    texto += control("btnRegModo_3", "Classic/Button@2.2.0", {
        "BorderColor": "RGBA(0, 62, 108, 1)",
        "BorderThickness": "1",
        "Color": "If(gblRegTam, RGBA(255, 255, 255, 1), RGBA(0, 62, 108, 1))",
        "Fill": "If(gblRegTam, RGBA(255, 140, 0, 1), RGBA(255, 255, 255, 1))",
        "Font": "Font.'Segoe UI'",
        "Height": str(GROSOR_REGLA),
        "HoverFill": "If(gblRegTam, RGBA(230, 120, 0, 1), RGBA(232, 244, 252, 1))",
        "OnSelect": REGMODO_ONSELECT,
        "RadiusBottomLeft": "4",
        "RadiusBottomRight": "4",
        "RadiusTopLeft": "4",
        "RadiusTopRight": "4",
        "Size": "11",
        "Text": "\"⤡\"",
        "Tooltip": "If(gblRegTam, \"Tamaño: los círculos cambian el ancho y el alto. Toca para volver a mover.\", "
                   "\"Cambiar el tamaño con los círculos (ancho abajo, alto a la derecha)\")",
        # Para la leyenda, rectángulos, elipses, líneas y flechas. No depende de que las reglas se vean: así
        # se puede volver a mover aunque el extremo haya quedado fuera de la vista.
        "Visible": con('!IsBlank(gblBase64) && gblHerramienta <> "pen" &&\n'
                       'LookUp(colFormas, Id = gblSel, Tipo) in @CT@', CT=CON_TAMANO),
        "Width": str(GROSOR_REGLA),
        "X": f"imgLienzo_3.X + imgLienzo_3.Width + {SEPARACION}",
        "Y": f"imgLienzo_3.Y + imgLienzo_3.Height + {SEPARACION}",
    })
    return texto


def instrumentar(cambios, s):
    """'Deshacer' de los cambios hechos con los controles que ya existían (solo si el valor cambia)."""
    sp = " " * s

    def antes_del_patch(condicion, nueva, origen):
        """Reemplaza la condición (ahora redondeada: un Reset que solo redondea no cuenta como cambio)
        y agrega el historial antes del Patch."""
        cambios.append((
            f"{sp}{condicion},\n{sp}Patch(\n",
            f"{sp}// Se compara redondeado: si el deslizador solo redondea el valor guardado al\n"
            f"{sp}// volver a su Default, no es un cambio del usuario.\n"
            f"{sp}{nueva},\n" + sangrar(apilar_cambio(origen), s) + f";\n{sp}Patch(\n",
        ))

    for c, campo in (("sldX_3", "X"), ("sldY_3", "Y"), ("sldW_3", "W"), ("sldH_3", "H")):
        antes_del_patch(f"{c}.Value <> LookUp(colFormas, Id = gblSel, {campo})",
                        f"Round({c}.Value, 0) <> Round(LookUp(colFormas, Id = gblSel, {campo}), 0)", campo.lower())
    # La leyenda no baja de su tamaño mínimo (los deslizadores de Ancho y Alto llegan a valores negativos,
    # que sirven para líneas y flechas).
    for c, campo, minimo in (("sldW_3", "W", LEY_MIN_W), ("sldH_3", "H", LEY_MIN_H)):
        cambios.append((
            f"{{ {campo}: {c}.Value }}",
            f"{{ {campo}: If(LookUp(colFormas, Id = gblSel, Tipo) = \"leyenda\", Max({c}.Value, {minimo}), {c}.Value) }}",
        ))
    # El tamaño del símbolo ya no es un deslizador: lo cambian las flechas y la casilla (tamano_simbolo()).
    antes_del_patch("sldRot_3.Value <> Coalesce(LookUp(colFormas, Id = gblSel, Ang), 0)",
                    "Round(sldRot_3.Value, 0) <> Round(Coalesce(LookUp(colFormas, Id = gblSel, Ang), 0), 0)", "rot")
    # Grosor, opacidad y tamaño de texto: solo escriben si el valor de la forma cambia, y grosor y tamaño
    # solo en las formas donde se ven (grosor: cajas, líneas y flechas; tamaño: texto y números).
    for var, ctrl, campo, origen, tipos in (
            ("gblGrosor", "sldGrosor_3", "Grosor", "grosor", CAJAS),
            ("gblOpacidad", "sldOpacidad_3", "Opacidad", "opacidad", None),
            ("gblTam", "sldTam_3", "Tam", "tam", '["text", "number"]')):
        tipo = f" &&\n{sp}LookUp(colFormas, Id = gblSel, Tipo) in {tipos}" if tipos else ""
        cambios.append((
            f"                                =Set({var}, {ctrl}.Value);\n"
            f"                                If(\n"
            f"                                    gblSel > 0,\n"
            f"                                    Patch(\n",
            f"                                =Set({var}, {ctrl}.Value);\n"
            f"                                If(\n"
            f"                                    gblSel > 0{tipo} &&\n"
            f"{sp}Round(LookUp(colFormas, Id = gblSel, {campo}), 0) <> Round({ctrl}.Value, 0),\n"
            + sangrar(apilar_cambio(origen), 36) + ";\n"
            f"                                    Patch(\n",
        ))
    cambios.append((
        "                                    gblSel > 0 && LookUp(colFormas, Id = gblSel, Tipo) = \"text\",\n"
        "                                    Patch(\n",
        "                                    gblSel > 0 && LookUp(colFormas, Id = gblSel, Tipo) = \"text\" &&\n"
        "                                    LookUp(colFormas, Id = gblSel, Texto) <> txtTexto_3.Text,\n"
        + sangrar(apilar_cambio("texto"), 36) + ";\n"
        "                                    Patch(\n",
    ))
    # Papelera de la lista (hoy mide 1 px, pero si se agranda, 'Deshacer' devuelve la forma).
    cambios.append((
        "                                    OnSelect: |-\n"
        "                                      =Remove(colFormas, ThisItem);\n"
        "                                      Set(gblSel, 0)\n",
        "                                    OnSelect: |-\n" + formula(BORRAR_FORMA, 38),
    ))
    cambios.append((
        "                                      If(\n"
        "                                          gblSel > 0,\n"
        "                                          Patch(\n"
        "                                              colFormas,\n"
        "                                              LookUp(colFormas, Id = gblSel),\n"
        "                                              { Color: ThisItem.Hex }\n",
        "                                      If(\n"
        "                                          // La leyenda no usa color.\n"
        "                                          gblSel > 0 && LookUp(colFormas, Id = gblSel, Tipo) <> \"leyenda\" &&\n"
        "                                          LookUp(colFormas, Id = gblSel, Color) <> ThisItem.Hex,\n"
        + sangrar(apilar_cambio("color"), 42) + ";\n"
        "                                          Patch(\n"
        "                                              colFormas,\n"
        "                                              LookUp(colFormas, Id = gblSel),\n"
        "                                              { Color: ThisItem.Hex }\n",
    ))


# ---------------------------------------------------------------- tamaño del símbolo y leyenda

ES_SIMBOLO = con("LookUp(colFormas, Id = gblSel, Tipo) in @SIM@", SIM=SIMBOLOS)


def cambiar_tam_simbolo(valor, sin_cambio, invalido):
    """Pone el símbolo elegido en el tamaño 'valor' (W = H: sigue cuadrado y centrado en X, Y), entre 8 px y el
    lado mayor de la imagen. 'valor' puede usar f, el símbolo elegido."""
    return con("""With(
    { f: LookUp(colFormas, Id = gblSel) },
    With(
        { v: @V@ },
        If(
            !IsBlank(f) && f.Tipo in @SIM@ && v > 0,
            With(
                { nv: Max(8, Min(Max(gblAncho, gblAlto), Round(v, 0))) },
                If(
                    nv <> Round(Abs(f.W), 0) || nv <> Round(Abs(f.H), 0),
                    @HIST@;
                    Patch(colFormas, f, { W: nv, H: nv });
                    Set(gblEstado, "Tamaño del símbolo: " & nv & " px. 'Deshacer' lo devuelve."),
                    @SIN_CAMBIO@
                )
            ),
            @INVALIDO@
        )
    )
)""", V=valor, SIM=SIMBOLOS, HIST=en_linea(apilar_cambio("simtam"), 20), SIN_CAMBIO=en_linea(sin_cambio, 20),
               INVALIDO=en_linea(invalido, 12))


def tamano_simbolo():
    """Tamaño del símbolo: flechas ▼ ▲ (de PASO_SIMBOLO en PASO_SIMBOLO px) y una casilla con el número. Antes era
    un deslizador de 8 a 1600 px, difícil de ajustar."""
    modo = con("If(@ES@, DisplayMode.Edit, DisplayMode.Disabled)", ES=ES_SIMBOLO)
    # La casilla muestra el tamaño guardado; si quedó otro texto (un número fuera de rango, o nada), vuelve.
    volver = "If(txtSimTam_3.Text <> Text(Round(Abs(f.W), 0)), Reset(txtSimTam_3))"

    def flecha(nombre, texto, valor, ayuda):
        return control(nombre, "Classic/Button@2.2.0", {
            "BorderColor": "RGBA(0, 62, 108, 1)",
            "Color": "RGBA(0, 62, 108, 1)",
            "DisplayMode": modo,
            "Fill": "RGBA(255, 255, 255, 1)",
            "Font": "Font.'Segoe UI'",
            "Height": "32",
            "OnSelect": cambiar_tam_simbolo(
                valor,
                "Set(gblEstado, \"El símbolo ya tiene el tamaño mínimo (8 px) o el máximo.\")",
                "Set(gblEstado, \"Elige un símbolo, en la imagen o en '2. Ajuste fino', para cambiar su tamaño.\")"),
            "RadiusBottomLeft": "6",
            "RadiusBottomRight": "6",
            "RadiusTopLeft": "6",
            "RadiusTopRight": "6",
            "Size": "12",
            "Text": f"\"{texto}\"",
            "Tooltip": f"\"{ayuda}\"",
            "Width": "44",
        })

    casilla = control("txtSimTam_3", "Classic/TextInput@2.3.2", {
        "Align": "Align.Center",
        "BorderColor": "RGBA(200, 200, 200, 1)",
        "Default": con("If(@ES@, Text(Round(Abs(LookUp(colFormas, Id = gblSel, W)), 0)), \"\")", ES=ES_SIMBOLO),
        "DisplayMode": modo,
        "FillPortions": "1",
        "Font": "Font.'Segoe UI'",
        "Format": "TextFormat.Number",
        "Height": "32",
        "HintText": "\"px\"",
        "LayoutMinWidth": "60",
        "OnChange": "// Se aplica al presionar Enter o al salir de la casilla.\n" + cambiar_tam_simbolo(
            "IfError(Value(txtSimTam_3.Text), 0)", volver,
            con("If(\n    !IsBlank(f) && f.Tipo in @SIM@,\n    " + volver + ";\n"
                "    Set(gblEstado, \"Escribe un número entre 8 y \" & Max(gblAncho, gblAlto) & \" (px).\")\n)",
                SIM=SIMBOLOS)),
        "Reset": "gblPulso",
        "Size": "12",
        "Tooltip": "\"Escribe el tamaño en px y presiona Enter\"",
    })
    etiqueta = control("lblSimTam_3", "Label@2.5.1", {
        "Color": "RGBA(50, 49, 48, 1)",
        "Font": "Font.'Segoe UI'",
        "Height": "22",
        "Size": "11",
        "Text": con("\"Tamaño del símbolo (px)\" & If(@ES@, \"\", \": elige un símbolo\")", ES=ES_SIMBOLO),
    })
    return etiqueta + contenedor("ctnSimTam_3", {
        "FillPortions": "0",
        "Height": "34",
        "LayoutAlignItems": "LayoutAlignItems.Center",
        "LayoutDirection": "LayoutDirection.Horizontal",
        "LayoutGap": "6",
    }, [
        flecha("btnSimTamMenos_3", "▼", f"Max(Round(Abs(f.W), 0) - {PASO_SIMBOLO}, 8)",
               f"Achica el símbolo {PASO_SIMBOLO} px"),
        casilla,
        flecha("btnSimTamMas_3", "▲", f"Round(Abs(f.W), 0) + {PASO_SIMBOLO}", f"Agranda el símbolo {PASO_SIMBOLO} px"),
    ])


# Margen de la leyenda 'ley' respecto del borde (un cuarto de fila, como siempre).
PD_LEYENDA = con("Max(Round(ley.H / (@FILAS@ + 0.5) / 4, 0), 3)", FILAS=FILAS_LEYENDA)


def esquina(cod, eje):
    """X o Y de la leyenda 'ley' en la esquina cod (SI, SD, II, ID) del recorte, a pd del borde."""
    if eje == "X":
        return con('If(@C@ in ["SD", "ID"], gblRecX + gblRecW - ley.W - pd, gblRecX + pd)', C=cod)
    return con('If(@C@ in ["SI", "SD"], gblRecY + pd, gblRecY + gblRecH - ley.H - pd)', C=cod)


# btnLeyEsquina_3: resaltado si la leyenda está en esa esquina (o, sin leyenda, si es la elegida para cuando nazca).
EN_ESQUINA = con("""With(
    { ley: LookUp(colFormas, Tipo = "leyenda") },
    If(
        IsBlank(ley),
        gblLeyEsquina = ThisItem.Cod,
        With(
            { pd: @PD@ },
            Abs(ley.X - Round(@EX@, 0)) <= 1 && Abs(ley.Y - Round(@EY@, 0)) <= 1
        )
    )
)""", PD=PD_LEYENDA, EX=esquina("ThisItem.Cod", "X"), EY=esquina("ThisItem.Cod", "Y"))

ESQUINA_ONSELECT = con("""@CONFIRMAR@
// La esquina elegida vale para la leyenda que nazca con el primer símbolo; si ya existe, se lleva allí.
Set(gblLeyEsquina, ThisItem.Cod);
With(
    { ley: LookUp(colFormas, Tipo = "leyenda") },
    If(
        !IsBlank(ley),
        With(
            { pd: @PD@ },
            With(
                {
                    nx: Round(@EX@, 0),
                    ny: Round(@EY@, 0)
                },
                If(
                    nx <> ley.X || ny <> ley.Y,
                    @HIST@;
                    Patch(colFormas, ley, { X: nx, Y: ny })
                )
            )
        )
    )
);
Set(gblCorteSerie, true);
Set(gblEstado, "Leyenda: esquina " & ThisItem.Nom & ". También puedes tocarla en la imagen para moverla.");
@SINCRONIZAR@""", CONFIRMAR=CONFIRMAR, PD=PD_LEYENDA, EX=esquina("ThisItem.Cod", "X"), EY=esquina("ThisItem.Cod", "Y"),
                       HIST=en_linea(apilar_mover("ley", '"esquina"'), 20), SINCRONIZAR=SINCRONIZAR)

# btnLeyTam_3: resaltado si la leyenda tiene ese alto de fila (o, sin leyenda, si es el elegido para cuando nazca).
EN_TAMANO = con("""With(
    { ley: LookUp(colFormas, Tipo = "leyenda"), n: @FILAS@ },
    If(
        IsBlank(ley) || n = 0,
        gblLeyTam = ThisItem.Px,
        Abs(ley.H - Round(Max(Round(gblRecW * ThisItem.Px / 3000, 0), 10) * (n + 0.5), 0)) <= 1
    )
)""", FILAS=FILAS_LEYENDA)

TAMANO_LEY_ONSELECT = con("""@CONFIRMAR@
// El tamaño elegido vale para la leyenda que nazca con el primer símbolo; si ya existe, se le aplica
// (alto de fila de ese tamaño y el ancho que necesita), sin salir del recorte.
Set(gblLeyTam, ThisItem.Px);
With(
    {
        ley: LookUp(colFormas, Tipo = "leyenda"),
        n: @FILAS@,
        fh: Max(Round(gblRecW * ThisItem.Px / 3000, 0), 10)
    },
    If(
        !IsBlank(ley) && n > 0,
        With(
            {
                hl: Round(fh * (n + 0.5), 0),
                wl: @ANCHO@
            },
            @AJUSTAR@
        )
    )
);
Set(gblCorteSerie, true);
Set(gblEstado, "Leyenda de tamaño " & ThisItem.Nom & " Para un tamaño a medida, usa '⤡ Tamaño'.");
@SINCRONIZAR@""", CONFIRMAR=CONFIRMAR, FILAS=FILAS_LEYENDA, ANCHO=en_linea(ancho_leyenda("fh"), 16),
                          AJUSTAR=en_linea(ajustar_leyenda(con("""If(
    nx <> ley.X || ny <> ley.Y || wl <> ley.W || hl <> ley.H,
    @HIST@;
    Patch(colFormas, ley, { X: nx, Y: ny, W: wl, H: hl })
)""", HIST=en_linea(apilar_mover("ley", '"leytam"'), 4))), 12), SINCRONIZAR=SINCRONIZAR)


def colores_resaltado(condicion):
    """Color y Fill de un botón que se resalta (fondo azul) cuando se cumple la condición."""
    c = en_linea(condicion, 4)
    return (con("If(\n    @C@,\n    RGBA(255, 255, 255, 1),\n    RGBA(0, 62, 108, 1)\n)", C=c),
            con("If(\n    @C@,\n    RGBA(0, 62, 108, 1),\n    RGBA(255, 255, 255, 1)\n)", C=c))


def galeria_botones(nombre, items, boton, alto="36", columnas="2"):
    """Galería de botones como las de la sección Leyenda (esquinas, tamaños)."""
    cuerpo = "".join(prop(k, v) for k, v in sorted({
        "BorderColor": "RGBA(0, 0, 0, 0)",
        "FillPortions": "0",
        "Height": alto,
        "Items": items,
        "ShowScrollbar": "false",
        "TemplatePadding": "3",
        "TemplateSize": "34",
        "WrapCount": columnas,
    }.items()))
    return (f"- {nombre}:\n    Control: Gallery@2.15.0\n"
            "    Variant: BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0\n    Properties:\n"
            + sangrar(cuerpo, 6) + "    Children:\n" + sangrar(boton, 6))


def acciones_leyenda():
    """Sección Leyenda: "✥ Mover" y "⤡ Tamaño" eligen la leyenda (como tocarla en la imagen)."""
    activa = 'gblSel = LookUp(colFormas, Tipo = "leyenda", Id) && gblRegTam = (ThisItem.Cod = "tam")'
    color, relleno = colores_resaltado(activa)
    boton = control("btnLeyAccion_3", "Classic/Button@2.2.0", {
        "BorderColor": "RGBA(0, 62, 108, 1)",
        "Color": color,
        "DisplayMode": con("If(@V@, DisplayMode.Edit, DisplayMode.Disabled)",
                           V=ley_visible('LookUp(colFormas, Tipo = "leyenda")')),
        "Fill": relleno,
        "Font": "Font.'Segoe UI'",
        "Height": "30",
        "OnSelect": LEYENDA_ACCION_ONSELECT,
        "RadiusBottomLeft": "6",
        "RadiusBottomRight": "6",
        "RadiusTopLeft": "6",
        "RadiusTopRight": "6",
        "Size": "10",
        "Text": "ThisItem.Nom",
        "Tooltip": 'If(ThisItem.Cod = "tam", "Elige la leyenda y cambia su tamaño con los círculos: ancho abajo, alto a la derecha", '
                   '"Elige la leyenda para moverla con los círculos o con un toque")',
        "Width": "Parent.TemplateWidth - 6",
    })
    return galeria_botones("galLeyAccion_3", 'Table(\n    { Cod: "mover", Nom: "✥ Mover" },\n    { Cod: "tam", Nom: "⤡ Tamaño" }\n)',
                           boton)


OP_LEYENDA = 'If(ley.Opacidad >= 100, "1", "0." & Right("00" & Round(ley.Opacidad, 0), 2))'


def leyenda_en_svg(iconos):
    """Bloque de la leyenda en lblSvg_3 (el archivo)."""
    return con("""// ======================= LEYENDA =======================
// La leyenda es un objeto de colFormas (Tipo "leyenda"): X, Y es su esquina superior izquierda y
// W x H su tamaño. Se mueve y cambia de tamaño como cualquier forma (reglas, toques, 'Ajuste fino'),
// nace con el primer símbolo y crece una fila con cada tipo de símbolo nuevo. Su opacidad es la de
// la forma.
With(
    { ley: LookUp(colFormas, Tipo = "leyenda") },
    If(
        !gblVerLeyenda || IsBlank(ley),
        "",
        @SVG@
    )
) &
""", SVG=en_linea(leyenda_svg("ley.X", "ley.Y", "ley.W", "ley.H", OP_LEYENDA, iconos), 8))


def iconos_leyenda(t):
    """Switch(cod, ...) que dibuja el ícono de cada símbolo en la leyenda, tal como está en el editor base."""
    s58 = " " * 58
    ini = t.index(f"{s58}Switch(\n{s58}    cod,\n")
    fin = t.index(f"{s58}) &\n{s58}\"<text x='\" & (lx + pd * 2 + ic) &", ini)
    assert t.count(f"{s58}Switch(\n{s58}    cod,\n") == 1
    return textwrap.dedent(t[ini:fin] + f"{s58})")


def ajustes_del_usuario(t, entregado, app_dir, solo_valores=False):
    """Repite en t lo que el usuario cambió en Studio al editor entregado (entregado -> app_dir): valores
    cambiados y propiedades agregadas o quitadas, solo de una línea. Studio no guarda las propiedades que quedan
    en su valor por defecto: si en la app falta una, se quita también de t (el valor efectivo es el mismo).
    solo_valores: como se hacía hasta el 27/10 (solo valores cambiados), para repetir esa entrega tal cual."""
    ruta_app = f"{app_dir}/{PANTALLA}.pa.yaml"
    base, app, nuevo = leer_archivo(entregado), leer_archivo(ruta_app), leer_texto(t)
    controles_app = {n for n, _, _ in u.controles(u.cargar(open(ruta_app, encoding="utf-8").read()))}
    norm = lambda v: " ".join(str(v).split())  # noqa: E731
    aplicados = []
    for c, p in sorted(set(base) | set(app)):
        viejo, v = base.get((c, p)), app.get((c, p))
        if (viejo is not None and v is not None and norm(viejo) == norm(v)) or \
                (solo_valores and (viejo is None or v is None)):
            continue
        if c not in controles_app:
            raise SystemExit(f"El usuario quitó el control {c} en Studio: revisar a mano")
        if any(x is not None and "\n" in str(x).strip() for x in (viejo, v)):
            raise SystemExit(f"Ajuste del usuario en varias líneas, revisar a mano: {c}.{p}")
        if norm(nuevo.get((c, p))) == norm(v):
            continue  # t ya está como la app
        if norm(nuevo.get((c, p))) != norm(viejo):
            raise SystemExit(f"El usuario y el generador cambiaron la misma propiedad: {c}.{p}")
        if viejo is None:
            t = agregar_propiedad(t, c, p, v)
        else:
            ini, fin, sang = ubicar_propiedad(t, c, p)
            t = t[:ini] + ("" if v is None else sangrar(prop(p, v[1:]), sang + 6)) + t[fin:]
        aplicados.append(f"{c}.{p}: {'(no estaba)' if viejo is None else viejo} -> {'(quitada)' if v is None else v}")
    return t, aplicados


def leer_texto(t):
    return {(c, p): v for c, p, v in u.formulas(u.cargar(t))}


def leer_archivo(ruta):
    return leer_texto(open(ruta, encoding="utf-8").read())


def ubicar_propiedad(t, control, propiedad):
    """(inicio, fin, sangría del control) del texto de control.propiedad en t, con sus líneas de continuación."""
    m = re.search(rf"(?m)^( *)- {re.escape(control)}:\n", t)
    if not m:
        raise SystemExit(f"No está el control {control}")
    sang = len(m.group(1))
    pos, ini, fin = m.end(), None, None
    for linea in t[m.end():].split("\n"):
        sangria = len(linea) - len(linea.lstrip(" "))
        if linea.strip():
            if ini is None and (sangria <= sang or (sangria == sang + 4 and linea.strip() == "Children:")):
                break  # se terminaron las propiedades del control sin encontrarla
            if ini is not None and sangria <= sang + 6:
                break
            if ini is None and sangria == sang + 6 and linea.lstrip().startswith(f"{propiedad}:"):
                ini = pos
            if ini is not None:
                fin = pos + len(linea) + 1
        pos += len(linea) + 1
    if ini is None:
        raise SystemExit(f"No está la propiedad {control}.{propiedad}")
    return ini, fin, sang


def agregar_propiedad(t, control, propiedad, valor):
    """Agrega control.propiedad (una línea) en su lugar alfabético, como las escribe Studio."""
    m = re.search(rf"(?m)^( *)- {re.escape(control)}:\n", t)
    sang = len(m.group(1))
    cab = re.compile(rf"(?m)^ {{{sang + 4}}}Properties:\n").search(t, m.end())
    pos, donde = cab.end(), None
    for linea in t[cab.end():].split("\n"):
        sangria = len(linea) - len(linea.lstrip(" "))
        if linea.strip() and sangria <= sang + 4:
            break
        if linea.strip() and sangria == sang + 6 and linea.strip().split(":")[0] > propiedad:
            donde = pos
            break
        pos += len(linea) + 1
    donde = min(pos, len(t)) if donde is None else donde
    return t[:donde] + sangrar(prop(propiedad, valor[1:]), sang + 6) + t[donde:]


def ayudas_solo_en_pantalla(t, cambios):
    """La cruz del primer punto y la cuadrícula salen de lblSvg_3 (el archivo) y quedan solo en imgLienzo_3."""
    ini = t.index("                  // Con zoom, la cruz y la rejilla las dibuja imgLienzo_3 sobre la vista\n")
    fin = t.index("\n                  ) &\n", ini) + len("\n                  ) &\n")
    cambios.append((t[ini:fin],
                    "                  // La cruz del primer punto y la cuadrícula son ayudas de pantalla: las dibuja\n"
                    "                  // imgLienzo_3 y no van en el archivo guardado.\n"))
    ini = t.index("                  If(\n                      !gblVerRejilla || gblZoom > 1,\n")
    fin = t.index("\n                  ) &\n", ini) + len("\n                  ) &\n")
    cambios.append((t[ini:fin] + "\n", ""))
    # imgLienzo_3 siempre arma la vista (cabecera con gblVis*) y le agrega esas ayudas.
    cambios.append((
        "                                      // Zoom de solo vista: con gblZoom > 1 se reemplaza solo la\n"
        "                                      // cabecera <svg ...> para que el viewBox muestre la ventana\n"
        "                                      // gblVis*. El contenido es el mismo y el archivo final sigue\n"
        "                                      // saliendo de lblSvg_3.Text, sin zoom.\n",
        "                                      // Se reemplaza solo la cabecera <svg ...> para que el viewBox\n"
        "                                      // muestre la ventana gblVis* (zoom de solo vista; sin zoom es\n"
        "                                      // el recorte). Encima van las ayudas de pantalla: la cruz del\n"
        "                                      // primer punto y la cuadrícula. El archivo final sigue saliendo\n"
        "                                      // de lblSvg_3.Text, sin zoom y sin esas ayudas.\n",
    ))
    cambios.append((
        "                                              If(\n"
        "                                                  gblZoom <= 1,\n"
        "                                                  lblSvg_3.Text,\n",
        "",
    ))
    cambios.append((
        "                                                  \"</svg>\"\n"
        "                                              )\n"
        "                                          )\n"
        "                                      )\n"
        "                                    ImagePosition: =ImagePosition.Fill\n",
        "                                                  \"</svg>\"\n"
        "                                          )\n"
        "                                      )\n"
        "                                    ImagePosition: =ImagePosition.Fill\n",
    ))


# ---------------------------------------------------------------- guardar sin repetir el nombre (28/10)

# Sufijo del archivo editado, como lo tenía "Enviar": sin "_img" cuando el nombre llega bloqueado (varEdición).
SUFIJO = 'If(varEdición = true, ".svg", "_img.svg")'


def nombre_escrito(caja):
    """Nombre escrito en la casilla, sin espacios a los lados ni la extensión .svg (igual que antes)."""
    return con("""With(
    { n: Trim(@CAJA@.Text) },
    If(
        IsBlank(n),
        gblNombre,
        If(
            EndsWith(Lower(n), ".svg"),
            Left(n, Len(n) - 4),
            n
        )
    )
)""", CAJA=caja)


def carpeta_de(ruta):
    """Carpeta del archivo original (su 'Full Path' sin el nombre): ahí guarda OPPSpdf el editado."""
    return con("""Left(
    @R@,
    Len(@R@) - Len(Last(Split(@R@, "/")).Value)
)""", R=ruta)


def si_no_existe(guardar):
    """Ejecuta guardar solo si en la carpeta r no hay un archivo llamado b & sufijo (ni b-2.svg, si van dos)."""
    return con("""// Nunca se guarda con el nombre de un archivo que ya existe en la carpeta de destino. SharePoint no
// deja filtrar OPPSrepositorio por nombre ni por ruta (no es delegable): se piden los archivos del
// proyecto (por ProyID.Id, que sí lo es) y la ruta se compara aquí. Refresh trae lo último guardado.
Refresh(OPPSrepositorio);
With(
    {
        repetido: LookUp(
            Filter(OPPSrepositorio, ProyID.Id = varProyIDeditado),
            Lower('Full Path') = Lower(r & b & sufijo) ||
            (CountRows(colEditadas) > 1 && Lower('Full Path') = Lower(r & b & "-2.svg"))
        )
    },
    If(
        !IsBlank(repetido),
        Notify(
            "Ya existe un archivo con el nombre «" & repetido.'File name with extension' &
            "» en la carpeta de destino. Debe cambiar el nombre antes de continuar.",
            NotificationType.Error
        ),

        @GUARDAR@
    )
)""", GUARDAR=en_linea(guardar, 8))


def un_envio_a_la_vez(cuerpo):
    return con("""// Un envío a la vez: si ya se está enviando (doble clic), no se vuelve a mandar el archivo.
If(
    !gblGuardando,
    Set(gblGuardando, true);
    @CUERPO@;
    Set(gblGuardando, false)
)""", CUERPO=en_linea(cuerpo, 4))


DESPUES_ENVIAR = """Navigate(scrInicio);

Clear(colEditadas);

Reset(galEditadas_3)"""

DESPUES_OTRA_PAGINA = """Reset(galEditadas_3);

Navigate(
    scrEditorPdf,
    ScreenTransition.Fade,
    {
        varDisplayNamePDF: Label10.Text,
        varProyIDeditadoPDF: varProyIDeditado,
        varIdGetPDF: varIdentifier,
        InicioTimerPDF: true
    }
);

Clear(colEditadas);

Reset(galEditadas_3)"""


def enviar_onselect(despues):
    """OnSelect de "Enviar" (btnConfEnviar_2) y de "Editar otra pág y enviar" (Button1). Los dos guardan con el
    nombre que muestra "Se enviará como"; solo cambia lo que pasa después de guardar."""
    guardar = con("""OPPSpdf.Run(
    b & sufijo,
    First(colEditadas).Svg,
    If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
    If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
    r,
    varProyIDeditado,
    varIdentifier,
    Lower(User().Email),
    RichTextEditor1.HtmlText,
    varUserUnidad,
    Label4_4.Text
);

Set(gblRutaDestino, r);
Set(gblConfirmar, false);

Set(
    gblEstado,
    "Enviadas " & CountRows(colEditadas) &
    " imagen(es) a OPPSpdf como " & b & ".svg"
);

Notify(
    "Archivo editado creado en la carpeta asociada.",
    NotificationType.Success
);

Set(gblNombre,Blank());
Set(imgFullPath,Blank());
Set(imgFullPath2,Blank());

@DESPUES@""", DESPUES=despues)
    return un_envio_a_la_vez(con("""Set(varEditarRechazado,false);
Set(verContainerAttchments,false);

With(
    {
        b: @NOMBRE@,
        // Se toma antes de desbloquear el nombre (más abajo varEdición pasa a false).
        sufijo: @SUFIJO@,
        r: @CARPETA@
    },
    // Al intentar guardar, el nombre queda editable (varEdición controla el DisplayMode de
    // txtNombreDestino_2): si ya existe un archivo con ese nombre, se escribe otro.
    Set(varEdición, false);

    If(
        IsBlank(txtNombreDestino_2.Text) || IsBlank(Trim(txtNombreDestino_2.Text)),
        Notify(
            "Favor de completar/corregir el campo del Nombre del archivo",
            NotificationType.Error
        ),

        Set(varNombreEnviada,galEditadas_3);

        @SI_NO_EXISTE@
    )
)""", NOMBRE=en_linea(nombre_escrito("txtNombreDestino_2"), 8), SUFIJO=SUFIJO,
        CARPETA=en_linea(carpeta_de("imgFullPath2"), 8), SI_NO_EXISTE=en_linea(si_no_existe(guardar), 8)))


def aviso_onselect():
    """OnSelect de "Confirmar y enviar" del aviso de edición repetida (ctnAvisoCreacion): guarda sin "_img"."""
    guardar = """OPPSpdf.Run(
    b & sufijo,
    First(colEditadas).Svg,
    If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
    If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
    r,varProyIDeditado,varIdentifier,Lower(User().Email),RichTextEditor1.HtmlText,varUserUnidad,Label4_4.Text
);
Set(gblRutaDestino, r);
Set(varAviso, false);
Set(
    gblEstado,
    "Enviadas " & CountRows(colEditadas) &
    " imagen(es) a OPPSpdf como " & b & ".svg"
);
Notify(
    "Archivo editado creado en la carpeta asociada.",
    NotificationType.Success
)"""
    return un_envio_a_la_vez(con("""If(
    IsBlank(txtNombreDestino_3.Text) || IsBlank(Trim(txtNombreDestino_3.Text)),
    Notify(
        "Favor de completar/corregir el campo del Nombre del archivo",
        NotificationType.Error
    ),

    With(
        {
            b: @NOMBRE@,
            sufijo: ".svg",
            r: @CARPETA@
        },
        @SI_NO_EXISTE@
    )
)""", NOMBRE=en_linea(nombre_escrito("txtNombreDestino_3"), 12), CARPETA=en_linea(carpeta_de("imgFullPath"), 12),
        SI_NO_EXISTE=en_linea(si_no_existe(guardar), 8)))


def cambiar(viejo, nuevo):
    """Para cambiar_propiedad: reemplaza viejo (debe aparecer una vez) en la fórmula."""
    def aplicar(f):
        assert f.count(viejo) == 1, viejo
        return f.replace(viejo, nuevo)
    return aplicar


def piezas(f):
    """Variables asignadas y funciones llamadas en una fórmula (sin cadenas ni comentarios)."""
    s = u.quitar_comentarios_y_cadenas(f)
    return set(re.findall(r"\bSet\(\s*(\w+)", s)) | set(re.findall(r"([A-Za-z][\w.]*)\(", s))


def cambiar_propiedad(t, control, propiedad, nueva, app_dir=APP_ACTUAL, quita=frozenset()):
    """Cambia la fórmula de control.propiedad por nueva(actual) (textos sin '='). Antes comprueba que la de t sea
    la que tiene la app en app_dir (si el usuario la cambió en Studio, hay que unir los cambios a mano) y que la
    nueva conserve todas sus asignaciones y llamadas (salvo las de quita, que se dejan a propósito)."""
    actual = leer_texto(t)[(control, propiedad)]
    en_app = leer_archivo(f"{app_dir}/{PANTALLA}.pa.yaml")[(control, propiedad)]
    if " ".join(actual.split()) != " ".join(en_app.split()):
        raise SystemExit(f"{control}.{propiedad} cambió en la app: unir los cambios a mano")
    f = nueva(actual[1:])
    faltan = piezas(actual[1:]) - piezas(f) - set(quita)
    if faltan:
        raise SystemExit(f"{control}.{propiedad}: la fórmula nueva perdió {sorted(faltan)}")
    ini, fin, sang = ubicar_propiedad(t, control, propiedad)
    return t[:ini] + ed.propiedad_formula(propiedad, f, sang + 6) + t[fin:]


def nombre_unico(t):
    """28/10: nunca se guarda un archivo con el nombre de otro que ya existe en la carpeta de destino."""
    t = u.reemplazar(t, [(
        "\n        Set(gblConfirmar, false);\n",
        "\n        Set(gblConfirmar, false);\n"
        "        // gblGuardando: hay un envío a OPPSpdf en curso (los botones no lo repiten con un doble clic).\n"
        "        Set(gblGuardando, false);\n",
    )], PANTALLA)
    app = ENTREGAS[1][1]  # la app en que se hizo este cambio (editor del 27/10 por la tarde)
    t = cambiar_propiedad(t, "btnConfEnviar_2", "OnSelect", lambda f: enviar_onselect(DESPUES_ENVIAR), app)
    t = cambiar_propiedad(t, "Button1", "OnSelect", lambda f: enviar_onselect(DESPUES_OTRA_PAGINA), app)
    t = cambiar_propiedad(t, "btnConfEnviar_3", "OnSelect", lambda f: aviso_onselect(), app)
    # Las etiquetas del panel muestran el nombre real, con "_img" cuando corresponde.
    t = cambiar_propiedad(t, "lblConfFinal_2", "Text", cambiar(
        ') & ".svg" &\n',
        ') &\n// El nombre con el que guardan "Enviar" y "Editar otra pág y enviar".\n' + SUFIJO + ' &\n'), app)
    t = cambiar_propiedad(t, "lblRutaSel_2", "Text", cambiar(
        ') & txtNombreDestino_2.Text & ".svg"\n',
        ') &\nWith(\n    { n: Trim(txtNombreDestino_2.Text) },\n    If(\n        IsBlank(n),\n        gblNombre,\n'
        '        If(EndsWith(Lower(n), ".svg"), Left(n, Len(n) - 4), n)\n    )\n) & ' + SUFIJO + '\n'), app)
    return t


# ---------------------------------------------------------------- formas recuperables al volver a editar (28/10)

MARCA_INI, MARCA_FIN = "<!--opps-formas-->", "<!--/opps-formas-->"
METADATA = "<metadata id='opps-formas'>"

# lblSvg_3: copia de colFormas (y del encuadre y la leyenda) que viaja en el archivo. Se escapan &, < y > para
# que el JSON sea texto válido dentro del SVG.
METADATA_SVG = con("""// Copia de las formas para volver a editarlas (Timer3 la lee al abrir el archivo). rx, ry: esquina del
// encuadre, que en el lienzo nuevo pasa a ser 0, 0.
"@META@" &
Substitute(
    Substitute(
        Substitute(
            JSON(
                {
                    v: 1,
                    rx: Round(gblRecX, 0),
                    ry: Round(gblRecY, 0),
                    rw: Round(gblRecW, 0),
                    rh: Round(gblRecH, 0),
                    ley: gblVerLeyenda,
                    esq: gblLeyEsquina,
                    tam: gblLeyTam,
                    f: colFormas
                },
                JSONFormat.Compact
            ),
            "&", "&amp;"
        ),
        "<", "&lt;"
    ),
    ">", "&gt;"
) &
"</metadata>@FIN@" &""", META=METADATA, FIN=MARCA_FIN)

# Timer3.OnTimerEnd, antes de fijar el lienzo: separa las formas de una edición anterior.
FORMAS_PREVIAS_SEPARAR = con("""// 0) Archivo editado antes en este editor: trae sus formas, símbolos y leyenda entre @INI@ y
//    @FIN@, con una copia de colFormas en <metadata>. Se quitan del fondo (si no, quedarían
//    pegadas en la imagen, sin poder moverlas ni borrarlas) y vuelven a colFormas más abajo. El lienzo toma
//    el tamaño del archivo, así las formas quedan donde estaban. Los archivos guardados antes de este cambio
//    no traen la copia: sus formas siguen siendo parte de la imagen.
Set(gblFormasPrevias, "");
If(
    gblFondoEsSvg,
    With(
        {
            a: Find("@INI@", gblBase64),
            z: Find("@FIN@", gblBase64)
        },
        If(
            !IsBlank(a) && !IsBlank(z) && z > a,
            With(
                { m: Mid(gblBase64, a, z - a) },
                With(
                    {
                        i: Find("@META@", m),
                        k: Find("</metadata>", m)
                    },
                    With(
                        {
                            j: If(
                                !IsBlank(i) && !IsBlank(k) && k > i,
                                Substitute(
                                    Substitute(
                                        Substitute(
                                            Mid(m, i + Len("@META@"), k - i - Len("@META@")),
                                            "&lt;", "<"
                                        ),
                                        "&gt;", ">"
                                    ),
                                    "&amp;", "&"
                                ),
                                ""
                            )
                        },
                        With(
                            {
                                rw: IfError(Value(ParseJSON(j).rw), 0),
                                rh: IfError(Value(ParseJSON(j).rh), 0)
                            },
                            If(
                                rw > 0 && rh > 0,
                                Set(gblFormasPrevias, j);
                                Set(gblLienzoW, rw);
                                Set(gblLienzoH, rh);
                                Set(
                                    gblBase64,
                                    Left(gblBase64, a - 1) & Mid(gblBase64, z + Len("@FIN@"))
                                )
                            )
                        )
                    )
                )
            )
        )
    )
);

""", INI=MARCA_INI, FIN=MARCA_FIN, META=METADATA)

# Timer3.OnTimerEnd, después de vaciar colFormas: las formas de la edición anterior vuelven como objetos.
FORMAS_PREVIAS_RECUPERAR = """// Formas de la edición anterior (paso 0): vuelven a colFormas en las coordenadas del lienzo nuevo, que empieza
// en la esquina del encuadre con que se guardaron (rx, ry).
If(
    !IsBlank(gblFormasPrevias),
    With(
        { d: ParseJSON(gblFormasPrevias) },
        With(
            {
                dx: Coalesce(Value(d.rx), 0),
                dy: Coalesce(Value(d.ry), 0)
            },
            Collect(
                colFormas,
                ForAll(
                    Table(d.f),
                    {
                        Id: Value(ThisRecord.Value.Id),
                        Tipo: Text(ThisRecord.Value.Tipo),
                        X: Value(ThisRecord.Value.X) - dx,
                        Y: Value(ThisRecord.Value.Y) - dy,
                        W: Value(ThisRecord.Value.W),
                        H: Value(ThisRecord.Value.H),
                        Color: Text(ThisRecord.Value.Color),
                        Grosor: Value(ThisRecord.Value.Grosor),
                        Opacidad: Value(ThisRecord.Value.Opacidad),
                        Texto: Text(ThisRecord.Value.Texto),
                        Num: Value(ThisRecord.Value.Num),
                        Tam: Value(ThisRecord.Value.Tam),
                        Ang: Value(ThisRecord.Value.Ang)
                    }
                )
            );
            Set(gblVerLeyenda, Coalesce(Boolean(d.ley), true));
            Set(gblLeyEsquina, Coalesce(Text(d.esq), gblLeyEsquina));
            Set(gblLeyTam, Coalesce(Value(d.tam), gblLeyTam))
        )
    );
    // Los Id y los números nuevos siguen después de los recuperados.
    Set(gblContador, Coalesce(Max(colFormas, Id), 0));
    Set(gblNumero, Coalesce(Max(Filter(colFormas, Tipo = "number"), Num), 0))
);
"""


def formas_en_archivo(t):
    """28/10 (tarde): el archivo guarda sus formas para volver a editarlas; al abrirlo se recuperan."""
    app = ENTREGAS[2][1]
    marca = cambiar(
        '    ) &\n\n    Concat(\n        colFormas,\n',
        '    ) &\n\n'
        '    // ================== FORMAS (se pueden volver a editar) ==================\n'
        '    // Formas, símbolos y leyenda van entre dos marcas: al abrir el archivo otra vez, Timer3 los quita del\n'
        '    // fondo y los recupera de la copia en <metadata> como objetos.\n'
        f'    "{MARCA_INI}" &\n\n'
        '    Concat(\n        colFormas,\n')
    copia = cambiar(
        '    ) &\n\n    "</svg>"\n)',
        '    ) &\n\n' + sangrar(METADATA_SVG, 4) + '\n\n    "</svg>"\n)')
    t = cambiar_propiedad(t, "lblSvg_3", "Text", lambda f: copia(marca(f)), app)
    recuperar = cambiar(
        'Set(\n    gblNumero,\n    0\n);\n',
        'Set(\n    gblNumero,\n    0\n);\n' + FORMAS_PREVIAS_RECUPERAR)
    estado = cambiar(
        '" px. Ya puedes anotar: elige herramienta y toca el lienzo."',
        '" px. " &\n        If(\n            IsBlank(gblFormasPrevias),\n'
        '            "Ya puedes anotar: elige herramienta y toca el lienzo.",\n'
        '            "Se recuperaron " & CountRows(Filter(colFormas, Tipo <> "leyenda")) &\n'
        '            " formas de la edición anterior: tócalas para moverlas o bórralas en \'2. Ajuste fino\'."\n'
        '        )')
    t = cambiar_propiedad(t, "Timer3", "OnTimerEnd",
                          lambda f: FORMAS_PREVIAS_SEPARAR + estado(recuperar(f.lstrip("\n"))), app)
    return t


# ---------------------------------------------------------------- todo lo dibujado se vuelve a editar (28/10, 2.ª)
#
# - Los trazos del lápiz son formas (Tipo "trazo": X, Y, W, H = su caja; Texto = la imagen; Color = color nuevo
#   o "" para el original): salen en '2. Ajuste fino' y se eligen, mueven, estiran, cambian de color u opacidad
#   y eliminan como las demás. Todo se dibuja en el orden en que se creó (lo recuperado queda tapado o encima tal
#   como estaba, también lo tapado con el lápiz blanco).
# - Al abrir un SVG de este editor se recupera TODO lo dibujado como objetos: de la copia en <metadata> (archivos
#   desde el 28/10) o reconociendo el dibujo (archivos anteriores, también los editados sobre otro editado).
# - Una sola leyenda: la de la edición más reciente, que crece con los símbolos de las anteriores.
# - Papelera para la forma elegida en '2. Ajuste fino'.
# - La cámara PTZ es un círculo como el teclado de alarma, en rojo.

ROJO_PTZ = "#D13438"  # rojo de la paleta de colores (el mismo de la cámara fija)
PTZ_VIEJOS = ["#00EEFF"]  # color de la cámara PTZ cuando era un triángulo celeste
# Símbolos que comparten figura: se distinguen por el color con que nacen (galSimbolos_3).
COLORES_RECT = {"#22B14C": "contacto", "#FFD700": "lector"}
COLORES_TRI = {"#00EEFF": "camaraI", "#D13438": "camara"}
# Cada elemento con el texto que lo sigue (el contenido de un <text>; </text> es otro elemento). Vale también con
# las reglas de Power Fx 1.0 (sin "/" ni "-" sueltos entre corchetes ni grupos opcionales con cuantificador).
PATRON_ELEMENTO = "<(?<t>/?[a-z]+)(?<a>[^>]*)>(?<c>[^<]*)"
CABECERA = ("^<svg xmlns='http://www\\.w3\\.org/2000/svg' xmlns:xlink='http://www\\.w3\\.org/1999/xlink' "
            "width='(?<w>[0-9]+)' height='(?<h>[0-9]+)' viewBox='(?<x>-?[0-9]+) (?<y>-?[0-9]+) [0-9]+ [0-9]+'>")
CABECERA_COD = ("^data:image/svg\\+xml;utf8,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww\\.w3\\.org%2F2000%2Fsvg%27%20"
                "xmlns%3Axlink%3D%27http%3A%2F%2Fwww\\.w3\\.org%2F1999%2Fxlink%27%20width%3D%27(?<w>[0-9]+)%27%20"
                "height%3D%27(?<h>[0-9]+)%27%20viewBox%3D%27(?<x>-?[0-9]+)%20(?<y>-?[0-9]+)%20")
CAMPOS_RECUP = ["Clase", "Nivel", "Orden", "Tipo", "X", "Y", "W", "H", "Color", "Grosor", "Opacidad", "Texto", "Num",
                "Tam", "Ang", "Filas"]


def paleta(t):
    """(Cod, Nom, Col) de galSimbolos_3, en su orden."""
    items = leer_texto(t)[("galSimbolos_3", "Items")]
    filas = re.findall(r'Cod: "(\w+)",\s*Nom: "([^"]*)",\s*Col: "([^"]*)"', items)
    assert [c for c, _, _ in filas] == json_lista(SIMBOLOS), filas
    return filas


def json_lista(lista_pfx):
    return re.findall(r'"([^"]*)"', lista_pfx)


def at(e, n):
    """Valor (texto) del atributo n del elemento e (registro con la columna a = atributos)."""
    return f"Match({e}.a, \" {n}='(?<v>[^']*)'\").v"


def nu(e, n):
    return f'Value({at(e, n)}, "en-US")'


def opa(e, n):
    """Opacidad 0-100 desde un atributo 0-1 (100 si no está: 100 * Blank() daría 0)."""
    return f'If(IsBlank({at(e, n)}), 100, Round(100 * {nu(e, n)}, 0))'


def decodificar(expr):
    """Quita la codificación de EncodeUrl (%XX) de un SVG de este editor (todo ASCII: los textos van con
    EncodeHTML). Va por partes (MatchAll): una cadena de Substitute pasaría el límite de 50 niveles de Power Fx."""
    return con("""Concat(
    MatchAll(@X@, "%[0-9A-Fa-f]{2}|[^%]+"),
    If(
        Left(FullMatch, 1) = "%",
        Char(
            (Find(Upper(Mid(FullMatch, 2, 1)), "0123456789ABCDEF") - 1) * 16 +
            Find(Upper(Mid(FullMatch, 3, 1)), "0123456789ABCDEF") - 1
        ),
        FullMatch
    )
)""", X=expr)


def decodificar_utf8(expr):
    """Como decodificar, pero también las letras de varios bytes (UTF-8), que trae la copia JSON de los SVG guardados
    desde el 28/10 (el dibujo lleva sus textos con EncodeHTML): las de Latin-1 (tildes, eñes, ¿, ¡, °) con Char y
    las demás (rayas, comillas tipográficas, emojis) como \\uXXXX, que ParseJSON vuelve a convertir en la letra."""
    hexd = '"0123456789ABCDEF"'
    byte = lambda k: (f"((Find(Upper(Mid(s, {k}, 1)), {hexd}) - 1) * 16 + "  # noqa: E731
                      f"Find(Upper(Mid(s, {k + 1}, 1)), {hexd}) - 1)")
    u4 = lambda n: (f'"\\u" & Mid({hexd}, Int({n} / 4096) + 1, 1) & Mid({hexd}, Mod(Int({n} / 256), 16) + 1, 1) & '  # noqa: E731
                    f"Mid({hexd}, Mod(Int({n} / 16), 16) + 1, 1) & Mid({hexd}, Mod({n}, 16) + 1, 1)")
    return con("""Concat(
    MatchAll(
        @X@,
        "%[Ff][0-7]%[89ABab][0-9A-Fa-f]%[89ABab][0-9A-Fa-f]%[89ABab][0-9A-Fa-f]|%[Ee][0-9A-Fa-f]%[89ABab][0-9A-Fa-f]%[89ABab][0-9A-Fa-f]|%[CDcd][0-9A-Fa-f]%[89ABab][0-9A-Fa-f]|%[0-9A-Fa-f]{2}|[^%]+"
    ),
    With(
        { s: FullMatch },
        If(
            Left(s, 1) <> "%",
            s,
            Len(s) = 3,
            Char(@B2@),
            With(
                {
                    cp: If(
                        Len(s) = 6,
                        (@B2@ - 192) * 64 + @B5@ - 128,
                        Len(s) = 9,
                        (@B2@ - 224) * 4096 + (@B5@ - 128) * 64 + @B8@ - 128,
                        (@B2@ - 240) * 262144 + (@B5@ - 128) * 4096 + (@B8@ - 128) * 64 + @B11@ - 128
                    )
                },
                If(
                    cp < 256,
                    Char(cp),
                    cp < 65536,
                    @U@,
                    // Fuera del plano básico: par sustituto.
                    @UHI@ & @ULO@
                )
            )
        )
    )
)""", X=expr, B2=byte(2), B5=byte(5), B8=byte(8), B11=byte(11), U=u4("cp"),
               UHI=u4("(55296 + Int((cp - 65536) / 1024))"), ULO=u4("(56320 + Mod(cp - 65536, 1024))"))


def registro(campos):
    """Registro de colRecup (todas las columnas, en orden)."""
    return "{ " + ", ".join(f"{k}: {campos[k]}" for k in CAMPOS_RECUP) + " }"


def registro_elemento(nivel, nombres):
    """Switch(tipo, ...) con el registro de colRecup de cada clase de elemento reconocido. e es el elemento;
    n1 el siguiente. Coordenadas del lienzo nuevo: tx + kq * x (kq = escala del nivel)."""
    x, y = (lambda v: f"tx + kq * ({v})"), (lambda v: f"ty + kq * ({v})")
    k = lambda v: f"kq * ({v})"  # noqa: E731
    base = {"Clase": "1", "Nivel": str(nivel), "Orden": "e.i", "Tipo": "tipo", "X": "0", "Y": "0", "W": "0",
            "H": "0", "Color": '""', "Grosor": "0", "Opacidad": "100", "Texto": '""', "Num": "0", "Tam": "0",
            "Ang": "0", "Filas": "0"}

    def r(**c):
        d = dict(base)
        d.update(c)
        return registro(d)

    nombre = lambda: con("Switch(tipo, @PARES@)", PARES=", ".join(f'"{c}", "{n}"' for c, n in nombres))  # noqa: E731
    color_sim = con('If(tipo = "camaraI" && Upper(@F@) in @VIEJOS@, "@ROJO@", @F@)', F=at("e", "fill"),
                    VIEJOS="[" + ", ".join(f'"{v}"' for v in PTZ_VIEJOS) + "]", ROJO=ROJO_PTZ)
    caja_sim = dict(X=x(f"{nu('e', 'x')} + {nu('e', 'width')} / 2"), Y=y(f"{nu('e', 'y')} + {nu('e', 'height')} / 2"),
                    W=k(nu("e", "width")), H=k(nu("e", "height")), Color=at("e", "fill"),
                    Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "fill-opacity"), Texto=nombre())
    trazo = r(Clase="0", X=x(nu("e", "x")), Y=y(nu("e", "y")), W=k(nu("e", "width")), H=k(nu("e", "height")),
              Opacidad=opa("e", "opacity"), Texto=at("e", "xlink:href"))
    rect = r(X=x(nu("e", "x")), Y=y(nu("e", "y")), W=k(nu("e", "width")), H=k(nu("e", "height")),
             Color=at("e", "stroke"), Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "stroke-opacity"))
    elipse = r(X=x(f"{nu('e', 'cx')} - {nu('e', 'rx')}"), Y=y(f"{nu('e', 'cy')} - {nu('e', 'ry')}"),
               W=k(f"2 * {nu('e', 'rx')}"), H=k(f"2 * {nu('e', 'ry')}"), Color=at("e", "stroke"),
               Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "stroke-opacity"))
    linea = r(X=x(nu("e", "x1")), Y=y(nu("e", "y1")), W=k(f"{nu('e', 'x2')} - {nu('e', 'x1')}"),
              H=k(f"{nu('e', 'y2')} - {nu('e', 'y1')}"), Color=at("e", "stroke"), Grosor=k(nu("e", "stroke-width")),
              Opacidad=opa("e", "stroke-opacity"))
    camara = con("""With(
    {
        tr: Match(e.a, "transform='translate\\((?<x>[0-9.\\-]+),(?<y>[0-9.\\-]+)\\) rotate\\((?<r>[0-9.\\-]+)\\)'"),
        pts: Split(@PUNTOS@, " ")
    },
    @REG@
)""", PUNTOS=at("e", "points"), REG=r(
        X=x('Value(tr.x, "en-US")'), Y=y('Value(tr.y, "en-US")'),
        W=k('2 * Value(First(Split(Index(pts, 2).Value, ",")).Value, "en-US")'),
        H=k('-2 * Value(Last(Split(First(pts).Value, ",")).Value, "en-US")'),
        Color=color_sim, Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "fill-opacity"), Texto=nombre(),
        Ang='Value(tr.r, "en-US")'))
    # Estrella: el centro es el promedio de sus 10 vértices; el primero está a s / 2 del centro, a -90° + giro.
    sirena = con("""With(
    {
        ps: ForAll(
            Split(@PUNTOS@, " "),
            {
                px: Value(First(Split(ThisRecord.Value, ",")).Value, "en-US"),
                py: Value(Last(Split(ThisRecord.Value, ",")).Value, "en-US")
            }
        )
    },
    With(
        { mx: Average(ps, px), my: Average(ps, py), p0: First(ps) },
        @REG@
    )
)""", PUNTOS=at("e", "points"), REG=en_linea(r(
        X=x("mx"), Y=y("my"), W=k("2 * Sqrt(Power(p0.px - mx, 2) + Power(p0.py - my, 2))"),
        H=k("2 * Sqrt(Power(p0.px - mx, 2) + Power(p0.py - my, 2))"),
        Color=at("e", "fill"), Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "fill-opacity"), Texto=nombre(),
        Ang="Mod(Round(Degrees(Atan2(p0.px - mx, p0.py - my)) + 90, 0), 360)"), 8))
    presencia = r(X=x(nu("e", "cx")), Y=y(nu("e", "cy")), W=k(f"2 * {nu('n1', 'r')}"), H=k(f"2 * {nu('n1', 'r')}"),
                  Color=at("e", "stroke"), Grosor=k(nu("n1", "stroke-width")), Opacidad=opa("e", "stroke-opacity"),
                  Texto=nombre())
    teclado = r(X=x(nu("e", "cx")), Y=y(nu("e", "cy")), W=k(f"2 * {nu('e', 'r')}"), H=k(f"2 * {nu('e', 'r')}"),
                Color=at("e", "fill"), Grosor=k(nu("e", "stroke-width")), Opacidad=opa("e", "fill-opacity"),
                Texto=nombre())
    numero = r(X=x(nu("e", "cx")), Y=y(nu("e", "cy")), Color=at("e", "fill"), Opacidad=opa("e", "fill-opacity"),
               Tam=k(nu("n1", "font-size")), Num='Value(n1.c, "en-US")')
    texto = r(X=x(nu("e", "x")), Y=y(nu("e", "y")), Color=at("e", "fill"), Opacidad=opa("e", "fill-opacity"),
              Tam=k(nu("e", "font-size")), Texto="PlainText(e.c)")
    ramas = [("trazo", trazo), ("rect", rect), ("lector", r(**caja_sim)), ("contacto", r(**caja_sim)),
             ("biometrico", r(**caja_sim)), ("ellipse", elipse), ("line", linea), ("arrow", linea),
             ("camara", camara), ("camaraI", camara), ("sirena", sirena), ("presencia", presencia),
             ("teclado", teclado), ("number", numero), ("text", texto)]
    cuerpo = ",\n\n".join(f'"{c}",\n{v}' for c, v in ramas)
    return "Switch(\n    tipo,\n\n" + sangrar(cuerpo, 4) + ",\n\n    " + r() + "\n)"


# Clase de cada elemento del dibujo (e: t = etiqueta, a = atributos).
CLASE_ELEMENTO = """Switch(
    e.t,
    "image", If(!IsBlank(Find("preserveAspectRatio='none'", e.a)), "img", "?"),
    "rect", If(
        !IsBlank(Find(" rx='", e.a)), "rleg",
        !IsBlank(Find(" fill='none'", e.a)), "rbox",
        !IsBlank(Find(" stroke='#000000'", e.a)), "rsym",
        "?"
    ),
    "ellipse", "ell",
    "line", "line",
    "polygon", If(
        !IsBlank(Find("scale(", e.a)), "phead",
        !IsBlank(Find("transform='translate(", e.a)), "ptri",
        CountRows(Split(Match(e.a, " points='(?<v>[^']*)'").v, " ")) = 10, "pstar",
        "picon"
    ),
    "circle", If(
        !IsBlank(Find(" fill='none'", e.a)), If(!IsBlank(Find(" stroke='#000000'", e.a)), "cblk", "cring"),
        !IsBlank(Find(" stroke='#FFFFFF'", e.a)), "cnum",
        "csym"
    ),
    "text", If(!IsBlank(Find("text-anchor='middle'", e.a)), "tmid", "ttxt"),
    "g", "g",
    "/g", "/g",
    "/text", "/text",
    "?"
)"""


def tipo_elemento():
    """Tipo de forma de cada elemento: "" = parte de otra forma (cabeza de flecha, etiqueta de un número...);
    "?" = no se reconoce (entonces ese nivel queda como imagen). Los símbolos que comparten figura se distinguen
    por su color; si alguien les cambió el color, por el nombre de la fila de la leyenda con ese color."""
    def por_color(colores, etiqueta, si_nombre, defecto):
        pares = ", ".join(f'"{c}", "{t}"' for c, t in colores.items())
        prueba = " || ".join(f'!IsBlank(Find("{n}", ln))' for n in si_nombre[1])
        return con("""With(
    { cc: Upper(@FILL@) },
    Switch(
        cc,
        @PARES@,
        With(
            { ln: LookUp(filasLey, itag = "@ETQ@" && icol = cc).nm },
            If(@PRUEBA@, "@SI@", "@NO@")
        )
    )
)""", FILL=at("e", "fill"), PARES=pares, ETQ=etiqueta, PRUEBA=prueba, SI=si_nombre[0], NO=defecto)
    rect = por_color(COLORES_RECT, "rect", ("contacto", ["Contacto"]), "lector")
    tri = por_color(COLORES_TRI, "polygon", ("camaraI", ["PTZ", "Interior"]), "camara")
    return con("""Switch(
    e.k,
    // Un trazo sin imagen (los guardaba así el editor de septiembre) no se recupera.
    "img", If(IsBlank(@HREF@), "", "trazo"),
    "rbox", "rect",
    "rsym", If(
        n1.k = "tmid" && n1.c = "B",
        "biometrico",
        @RECT@
    ),
    "ell", "ellipse",
    "line", If(n1.k = "phead", "arrow", "line"),
    "phead", If(p1.k = "line", "", "?"),
    "ptri", @TRI@,
    "pstar", "sirena",
    "cnum", If(n1.k = "tmid", "number", "?"),
    "cring", If(n1.k = "cblk" && n2.k = "cblk", "presencia", "?"),
    "cblk", If(p1.k = "cring" || (p1.k = "cblk" && p2.k = "cring"), "", "?"),
    "csym", "teclado",
    "tmid", If(p1.k = "cnum" || (p1.k = "rsym" && e.c = "B"), "", "?"),
    "ttxt", "text",
    "/text", "",
    "?"
)""", RECT=en_linea(rect, 8), TRI=en_linea(tri, 4), HREF=at("e", "xlink:href"))


def leer_nivel(nivel, texto, exito, nombres):
    """Reconoce el dibujo de un nivel (texto: los elementos que van después de la imagen de fondo) y, si se
    reconoce TODO, lo agrega a colRecup y ejecuta exito. Necesita tx, ty, kq (posición y escala del nivel en el
    lienzo nuevo). La leyenda va al final del dibujo: lo que sigue a su inicio es parte de ella."""
    return con("""With(
    { els: MatchAll(@T@, "@PATRON@") },
    With(
        {
            fe: ForAll(
                Sequence(CountRows(els)),
                With(
                    { e: Index(els, ThisRecord.Value), i: ThisRecord.Value },
                    { i: i, t: e.t, a: e.a, c: e.c, lg: Len(e.FullMatch), k: @CLASE@ }
                )
            )
        },
        With(
            { ls: Coalesce(First(Filter(fe, k in ["g", "rleg"])).i, CountRows(fe) + 1) },
            With(
                {
                    // Filas de la leyenda: el ícono va justo antes del nombre.
                    filasLey: ForAll(
                        Filter(fe, i > ls && k = "ttxt"),
                        With(
                            { ic: Index(fe, ThisRecord.i - 1), nmx: ThisRecord.c },
                            { itag: ic.t, icol: Upper(@ICFILL@), nm: nmx }
                        )
                    )
                },
                With(
                    {
                        rs: ForAll(
                            Filter(fe, i < ls),
                            With(
                                {
                                    e: ThisRecord,
                                    p1: If(ThisRecord.i > 1, Index(fe, ThisRecord.i - 1)),
                                    p2: If(ThisRecord.i > 2, Index(fe, ThisRecord.i - 2)),
                                    n1: If(ThisRecord.i < CountRows(fe), Index(fe, ThisRecord.i + 1)),
                                    n2: If(ThisRecord.i < CountRows(fe) - 1, Index(fe, ThisRecord.i + 2))
                                },
                                With(
                                    { tipo: @TIPO@ },
                                    @REGISTRO@
                                )
                            )
                        ),
                        lr: First(Filter(fe, i >= ls && k = "rleg")),
                        lgr: LookUp(fe, i = ls && k = "g")
                    },
                    // Todo el texto son elementos conocidos (nada sin reconocer, nada suelto entre ellos).
                    If(
                        Coalesce(Sum(fe, lg), 0) = Len(@T@) && IsBlank(LookUp(rs, Tipo = "?")),
                        Collect(colRecup, Filter(rs, Tipo <> ""));
                        If(
                            !IsBlank(lr),
                            Collect(
                                colRecup,
                                @LEYENDA@
                            )
                        );
                        @EXITO@
                    )
                )
            )
        )
    )
)""", T=texto, PATRON=PATRON_ELEMENTO, CLASE=en_linea(CLASE_ELEMENTO, 20), ICFILL=at("ic", "fill"),
               TIPO=en_linea(tipo_elemento(), 40), REGISTRO=en_linea(registro_elemento(nivel, nombres), 36),
               LEYENDA=en_linea(registro({
                   # Clase 3: leyenda dibujada antes del 27/10 (sin <g>), con otras medidas.
                   "Clase": "If(IsBlank(lgr), 3, 2)", "Nivel": str(nivel), "Orden": "lr.i", "Tipo": '"leyenda"',
                   "X": f"tx + kq * {nu('lr', 'x')}", "Y": f"ty + kq * {nu('lr', 'y')}",
                   "W": f"kq * {nu('lr', 'width')}", "H": f"kq * {nu('lr', 'height')}", "Color": '""', "Grosor": "0",
                   "Opacidad": f"If(IsBlank(lgr), 100, {opa('lgr', 'opacity')})", "Texto": '"Leyenda"', "Num": "0",
                   "Tam": "0", "Ang": "0", "Filas": "CountRows(filasLey)"}), 32),
               EXITO=en_linea(exito, 24))


EXITO1 = 'Set(gblBase64, Left(gblBase64, hq + 11) & Left(ie, j2 + 8) & "%3C%2Fsvg%3E" & Mid(gblBase64, p2))'


def nivel_anterior(cuerpo, decod=decodificar):
    """c) del paso 0: el fondo es el SVG anterior (codificado). cuerpo recupera su dibujo: tiene a la vista T (lo
    que va después de la imagen de fondo del SVG anterior, ya decodificado con decod), kq, tx, ty (escala y posición
    en el lienzo nuevo) y hq, ie, j2, p2 (para quitar ese dibujo del fondo con EXITO1)."""
    return con("""// c) Archivo editado sobre otro editado: el fondo es el SVG anterior (codificado). Su dibujo se recupera
//    también, llevado al lienzo nuevo con la escala y el margen con que se encajó (preserveAspectRatio meet).
If(
    gblRecOk2,
    With(
        { p1: Find("<image ", gblBase64) },
        If(
            !IsBlank(p1),
            With(
                { p2: Find("'/>", gblBase64, p1), hq: Find("xlink:href='", gblBase64, p1) },
                If(
                    !IsBlank(p2) && !IsBlank(hq) && hq < p2,
                    With(
                        {
                            caja: Match(Mid(gblBase64, p1, hq - p1), " width='(?<w>[0-9.]+)' height='(?<h>[0-9.]+)'"),
                            ie: Mid(gblBase64, hq + 12, p2 - hq - 12)
                        },
                        With(
                            { ih: Match(ie, "@CABCOD@") },
                            If(
                                !IsBlank(ih) && !IsBlank(caja) && EndsWith(ie, "%3C%2Fsvg%3E"),
                                With(
                                    { j1: Find("%3Cimage%20", ie) },
                                    With(
                                        { j2: If(IsBlank(j1), Blank(), Find("%27%2F%3E", ie, j1)) },
                                        If(
                                            !IsBlank(j2),
                                            With(
                                                {
                                                    w1: Value(ih.w, "en-US"),
                                                    h1: Value(ih.h, "en-US"),
                                                    vx1: Value(ih.x, "en-US"),
                                                    vy1: Value(ih.y, "en-US"),
                                                    cw: Value(caja.w, "en-US"),
                                                    ch: Value(caja.h, "en-US"),
                                                    T: @DECOD@
                                                },
                                                With(
                                                    { kq: Min(cw / Max(w1, 1), ch / Max(h1, 1)) },
                                                    With(
                                                        {
                                                            tx: (cw - w1 * kq) / 2 - vx1 * kq - vx0,
                                                            ty: (ch - h1 * kq) / 2 - vy1 * kq - vy0
                                                        },
                                                        @NIVEL@
                                                    )
                                                )
                                            )
                                        )
                                    )
                                )
                            )
                        )
                    )
                )
            )
        )
    )
)""", CABCOD=CABECERA_COD, DECOD=decod("Mid(ie, j2 + 9, Len(ie) - j2 - 20)"),
               NIVEL=en_linea(cuerpo, 56))


def recuperar_a(nombres):
    """Timer3.OnTimerEnd, antes de fijar el lienzo: deja en colRecup todo lo dibujado por este editor y lo quita
    del fondo."""
    viejos = "[" + ", ".join(f'"{v}"' for v in PTZ_VIEJOS) + "]"
    copia = con("""// a) Copia en <metadata> (archivos guardados desde el 28/10). Los trazos traen su imagen en el dibujo
//    (<image id='opps-t...'>), no en la copia.
With(
    { a: Find("@INI@", gblBase64), z: Find("@FIN@", gblBase64) },
    If(
        !IsBlank(a) && !IsBlank(z) && z > a,
        With(
            { m: Mid(gblBase64, a, z - a) },
            With(
                { mi: Find("@META@", m), mk: Find("</metadata>", m) },
                With(
                    {
                        d: IfError(
                            ParseJSON(
                                If(
                                    !IsBlank(mi) && !IsBlank(mk) && mk > mi,
                                    Substitute(
                                        Substitute(
                                            Substitute(
                                                Mid(m, mi + Len("@META@"), mk - mi - Len("@META@")),
                                                "&lt;", "<"
                                            ),
                                            "&gt;", ">"
                                        ),
                                        "&amp;", "&"
                                    ),
                                    "{}"
                                )
                            ),
                            ParseJSON("{}")
                        )
                    },
                    If(
                        IfError(Value(d.rw), 0) > 0,
                        IfError(
                            With(
                                {
                                    imgs: MatchAll(m, "<image id='opps-t(?<tid>[0-9]+)'[^>]*xlink:href='(?<u>[^']*)'"),
                                    fs: Table(d.f)
                                },
                                Collect(
                                    colRecup,
                                    ForAll(
                                        Sequence(CountRows(fs)),
                                        With(
                                            { r: Index(fs, ThisRecord.Value).Value, o: ThisRecord.Value },
                                            With(
                                                { tp: Text(r.Tipo), id: Value(r.Id), cl: Text(r.Color) },
                                                {
                                                    Clase: Switch(tp, "trazo", 0, "leyenda", 2, 1),
                                                    Nivel: 3,
                                                    // Desde la copia v2 se dibuja por Id; antes, en el orden de la lista.
                                                    Orden: If(IfError(Value(d.v), 1) >= 2, id, o),
                                                    Tipo: tp,
                                                    X: Value(r.X) - vx0,
                                                    Y: Value(r.Y) - vy0,
                                                    W: Value(r.W),
                                                    H: Value(r.H),
                                                    Color: If(tp = "camaraI" && Upper(cl) in @VIEJOS@, "@ROJO@", cl),
                                                    Grosor: Value(r.Grosor),
                                                    Opacidad: Value(r.Opacidad),
                                                    Texto: If(tp = "trazo", LookUp(imgs, Value(tid) = id).u, Text(r.Texto)),
                                                    Num: Value(r.Num),
                                                    Tam: Value(r.Tam),
                                                    Ang: Value(r.Ang),
                                                    Filas: 0
                                                }
                                            )
                                        )
                                    )
                                )
                            );
                            Set(gblVerLeyenda, Coalesce(Boolean(d.ley), true));
                            Set(gblLeyEsquina, Coalesce(Text(d.esq), gblLeyEsquina));
                            Set(gblLeyTam, Coalesce(Value(d.tam), gblLeyTam));
                            Set(gblBase64, Left(gblBase64, a - 1) & Mid(gblBase64, z + Len("@FIN@")));
                            Set(gblRecupera, true),
                            Clear(colRecup);
                            Set(gblRecupera, false)
                        )
                    )
                )
            )
        )
    )
)""", INI=MARCA_INI, FIN=MARCA_FIN, META=METADATA, VIEJOS=viejos, ROJO=ROJO_PTZ)
    nivel2 = con("""// b) Lo dibujado después de la imagen de fondo (archivos guardados antes del 28/10; trazos de los del 28/10
//    por la mañana).
With(
    { p1: Find("<image ", gblBase64) },
    If(
        !IsBlank(p1) && EndsWith(gblBase64, "</svg>"),
        With(
            { p2: Find("'/>", gblBase64, p1) },
            If(
                !IsBlank(p2),
                With(
                    { T: Mid(gblBase64, p2 + 3, Len(gblBase64) - p2 - 8), kq: 1, tx: -vx0, ty: -vy0 },
                    @NIVEL@
                )
            )
        )
    )
)""", NIVEL=en_linea(leer_nivel(2, "T", "Set(gblBase64, Left(gblBase64, p2 + 2) & \"</svg>\");\n"
                                     "Set(gblRecOk2, true)", nombres), 20))
    nivel1 = nivel_anterior(leer_nivel(1, "T", EXITO1, nombres))
    leyenda = con("""// d) Una sola leyenda: la de la edición más reciente, que crece una fila por cada tipo de símbolo de las
//    anteriores (las otras sobran: sus símbolos quedan en esta).
If(
    !IsBlank(LookUp(colRecup, Tipo = "leyenda" && Nivel < 3)) && IsBlank(LookUp(colRecup, Tipo = "leyenda" && Nivel = 3)),
    Set(gblVerLeyenda, true)
);
With(
    { ley: First(Sort(Filter(colRecup, Tipo = "leyenda"), Nivel, SortOrder.Descending)) },
    If(
        !IsBlank(ley),
        With(
            {
                nt: CountRows(Distinct(Filter(colRecup, Tipo in @SIM@), Tipo)),
                np: If(
                    ley.Nivel = 3,
                    CountRows(Distinct(Filter(colRecup, Nivel = 3 && Tipo in @SIM@), Tipo)),
                    ley.Filas
                )
            },
            RemoveIf(colRecup, Tipo = "leyenda" && Nivel <> ley.Nivel);
            // Si crece, o si se dibujó antes del 27/10 (sus nombres podían salirse del recuadro), toma el ancho que
            // necesitan sus nombres con la letra del alto de sus filas.
            If(
                np > 0 && (nt > np || ley.Clase = 3),
                With(
                    { fh: ley.H / (np + 0.5) },
                    With(
                        {
                            hl: If(nt > np, Round(fh * (nt + 0.5), 0), ley.H),
                            wl: Max(
                                ley.W,
                                With(
                                    {
                                        fs: Max(Round(fh * 58 / 100, 0), 7),
                                        ic: Max(Round(fh * 68 / 100, 0), 8),
                                        pd: Max(Round(fh / 4, 0), 3),
                                        largo: Max(Filter(colRecup, Tipo in @SIM@), Len(Texto))
                                    },
                                    pd * 3 + ic + Round(largo * fs * 56 / 100, 0) + 15
                                )
                            )
                        },
                        // Conserva el borde más cercano al de la imagen y queda dentro de ella.
                        With(
                            {
                                x2: If(ley.X + ley.W / 2 > w0 / 2, ley.X + ley.W - wl, ley.X),
                                y2: If(ley.Y + ley.H / 2 > h0 / 2, ley.Y + ley.H - hl, ley.Y)
                            },
                            Patch(
                                colRecup,
                                LookUp(colRecup, Tipo = "leyenda"),
                                {
                                    X: Round(Max(0, Min(x2, w0 - wl)), 0),
                                    Y: Round(Max(0, Min(y2, h0 - hl)), 0),
                                    W: wl,
                                    H: hl
                                }
                            )
                        )
                    )
                )
            )
        )
    )
)""", SIM=SIMBOLOS)
    return con("""// 0) Objetos de una edición anterior (28/10). Un SVG guardado por este editor trae dibujados sus trazos del
//    lápiz, formas, símbolos y leyenda: se recuperan como objetos (se eligen, mueven, cambian y eliminan en
//    '2. Ajuste fino') y se quitan del fondo, para que no queden pegados ni repetidos. Si algo del dibujo no
//    se reconoce, esa parte queda como imagen, igual que antes. El lienzo toma el tamaño del archivo.
Clear(colRecup);
Set(gblRecupera, false);
Set(gblRecOk2, false);
If(
    gblFondoEsSvg,
    With(
        { hd: Match(gblBase64, "@CAB@") },
        If(
            !IsBlank(hd),
            With(
                {
                    w0: Value(hd.w, "en-US"),
                    h0: Value(hd.h, "en-US"),
                    vx0: Value(hd.x, "en-US"),
                    vy0: Value(hd.y, "en-US")
                },
                @COPIA@;
                @NIVEL2@;
                @NIVEL1@;
                If(
                    gblRecupera || CountRows(colRecup) > 0,
                    Set(gblRecupera, true);
                    Set(gblLienzoW, w0);
                    Set(gblLienzoH, h0);
                    @LEYENDA@;
                    @DESENVOLVER@
                )
            )
        )
    )
);

""", CAB=CABECERA, COPIA=en_linea(copia, 16), NIVEL2=en_linea(nivel2, 16), NIVEL1=en_linea(nivel1, 16),
               LEYENDA=en_linea(leyenda, 20), DESENVOLVER=en_linea(DESENVOLVER_FONDO, 20))


# Timer3 (paso 0, al final): sin recorte, lo que queda del archivo es solo su fondo (rectángulo blanco + imagen del
# tamaño del lienzo): se usa esa imagen directamente. Así, al volver a guardar, el archivo no envuelve otra vez al
# anterior (no crece ni se anida un nivel más con cada edición). El resultado se ve igual.
DESENVOLVER_FONDO = """// e) Sin recorte, el fondo es la imagen del archivo tal cual: se usa directamente (no se vuelve a envolver).
With(
    {
        pre: "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='" & w0 &
            "' height='" & h0 & "' viewBox='0 0 " & w0 & " " & h0 & "'><rect x='0' y='0' width='" & w0 &
            "' height='" & h0 & "' fill='#FFFFFF'/><image x='0' y='0' width='" & w0 & "' height='" & h0 &
            "' preserveAspectRatio='xMidYMid meet' xlink:href='"
    },
    If(
        // La primera comilla después del inicio de la imagen es la que la cierra, justo antes de '/></svg>.
        vx0 = 0 && vy0 = 0 && StartsWith(gblBase64, pre) && EndsWith(gblBase64, "'/></svg>") &&
        Find("'", gblBase64, Len(pre) + 1) = Len(gblBase64) - 8,
        Set(gblBase64, Mid(gblBase64, Len(pre) + 1, Len(gblBase64) - Len(pre) - 9));
        Set(gblFondoEsSvg, false)
    )
)"""

RECUPERAR_B = """// Objetos recuperados (paso 0) en el orden en que estaban dibujados: de la edición más antigua a la más nueva y,
// en cada una, en su orden; la leyenda al final.
If(
    gblRecupera,
    With(
        { ord: Sort(colRecup, If(Tipo = "leyenda", 1000000000, 0) + Nivel * 1000000 + Orden) },
        Collect(
            colFormas,
            ForAll(
                Sequence(CountRows(ord)),
                With(
                    { r: Index(ord, ThisRecord.Value), n: ThisRecord.Value },
                    {
                        Id: n, Tipo: r.Tipo, X: r.X, Y: r.Y, W: r.W, H: r.H, Color: r.Color, Grosor: r.Grosor,
                        Opacidad: r.Opacidad, Texto: r.Texto, Num: r.Num, Tam: r.Tam, Ang: r.Ang
                    }
                )
            )
        )
    );
    // Los Id y los números nuevos siguen después de los recuperados.
    Set(gblContador, Coalesce(Max(colFormas, Id), 0));
    Set(gblNumero, Coalesce(Max(Filter(colFormas, Tipo = "number"), Num), 0))
);
"""

ESTADO_RECUPERADOS = ('"Se recuperaron " & CountRows(Filter(colFormas, Tipo <> "leyenda")) &\n'
                      '            " elementos de la edición anterior (trazos, formas y símbolos): elígelos en \'2. Ajuste fino\' '
                      'para moverlos, cambiarlos o eliminarlos."')

# Rama "trazo" del dibujo de una forma (lblSvg_3 y la vista previa de imgFantasma_3). Todo se dibuja en el orden
# en que se creó (como en cualquier programa de dibujo): así lo recuperado de un archivo editado sobre otro queda
# tapado o encima tal como estaba (p. ej. lo que se tapó con el lápiz blanco). Cada trazo lleva su Id: al volver a
# abrir el archivo se toma de aquí su imagen (la copia en <metadata> no la repite). Color: tinta recoloreada con un
# filtro; "" = la original. El filtro se llama por su color (opps-fD13438): el informe final pone varios SVG en un
# mismo HTML y ahí los id se comparten; con este nombre, dos filtros iguales de nombre son iguales de contenido.
RAMA_TRAZO = """// Trazo del lápiz.
"trazo",
If(
    IsBlank(tx),
    "",
    If(
        IsBlank(col),
        "",
        "<filter id='opps-f" & Mid(col, 2) & "' x='0' y='0' width='1' height='1'><feFlood flood-color='" & col &
        "'/><feComposite in2='SourceAlpha' operator='in'/></filter>"
    ) &
    "<image id='opps-t" & idf & "' x='" & rx & "' y='" & ry & "' width='" & rw & "' height='" & rh &
    "' preserveAspectRatio='none'" &
    If(op = "1", "", " opacity='" & op & "'") &
    If(IsBlank(col), "", " filter='url(#opps-f" & Mid(col, 2) & ")'") &
    " xlink:href='" & tx & "'/>"
),
"""

METADATA_V2 = con("""// Copia de las formas para volver a editarlas (Timer3 la lee al abrir el archivo). rx, ry: esquina del
// encuadre, que en el lienzo nuevo pasa a ser 0, 0. Los trazos no repiten aquí su imagen (va en su <image>).
"@META@" &
Substitute(
    Substitute(
        Substitute(
            JSON(
                {
                    v: 2,
                    rx: Round(gblRecX, 0),
                    ry: Round(gblRecY, 0),
                    rw: Round(gblRecW, 0),
                    rh: Round(gblRecH, 0),
                    ley: gblVerLeyenda,
                    esq: gblLeyEsquina,
                    tam: gblLeyTam,
                    f: ForAll(
                        colFormas,
                        {
                            Id: ThisRecord.Id, Tipo: ThisRecord.Tipo, X: ThisRecord.X, Y: ThisRecord.Y,
                            W: ThisRecord.W, H: ThisRecord.H, Color: ThisRecord.Color, Grosor: ThisRecord.Grosor,
                            Opacidad: ThisRecord.Opacidad,
                            Texto: If(ThisRecord.Tipo = "trazo", "", ThisRecord.Texto),
                            Num: ThisRecord.Num, Tam: ThisRecord.Tam, Ang: ThisRecord.Ang
                        }
                    )
                },
                JSONFormat.Compact
            ),
            "&", "&amp;"
        ),
        "<", "&lt;"
    ),
    ">", "&gt;"
) &
"</metadata>@FIN@" &""", META=METADATA, FIN=MARCA_FIN)

# Tinta del lápiz fijada: una forma más, con su paso de 'Deshacer'.
CAPTURA_TRAZO = """// La tinta del lápiz queda como una forma más ("Trazo del lápiz" en '2. Ajuste fino'): se puede elegir,
// mover, estirar, cambiar de color u opacidad y eliminar. Una captura sin dibujo (igual a gblTintaVacia) no
// se guarda.
With(
    {
        u: With(
            { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
            Mid(j, 2, Len(j) - 2)
        )
    },
    If(
        !IsBlank(u) && u <> gblTintaVacia,
        Set(gblContador, gblContador + 1);
        Collect(
            colFormas,
            {
                Id: gblContador, Tipo: "trazo",
                X: gblVisX, Y: gblVisY, W: gblVisW, H: gblVisH,
                Color: "", Grosor: 0, Opacidad: 100, Texto: u, Num: 0, Tam: 0, Ang: 0
            }
        );
        Collect(
            colDeshacer,
            {
                Orden: Coalesce(Max(colDeshacer, Orden), 0) + 1,
                Accion: "alta",
                Origen: "",
                IdForma: gblContador,
                Trazos: CountRows(colTrazos)
            }
        )
    )
)"""

# imgLienzo_3: el trazo elegido se resalta en cian (solo en pantalla).
RESALTE_TRAZO = """// Trazo del lápiz elegido: se resalta en cian para ver qué tinta es (uno vacío no resalta nada).
With(
    { tz: LookUp(colFormas, Id = gblSel && Tipo = "trazo") },
    If(
        IsBlank(tz) || IsBlank(tz.Texto),
        "",
        "<filter id='opps-sel' x='-0.02' y='-0.02' width='1.04' height='1.04'><feFlood flood-color='#00E5FF'/>" &
        "<feComposite in2='SourceAlpha' operator='in'/><feMorphology operator='dilate' radius='" &
        Max(Round(gblVisW / 500, 0), 1) & "'/></filter>" &
        "<image x='" & Round(Min(tz.X, tz.X + tz.W), 0) & "' y='" & Round(Min(tz.Y, tz.Y + tz.H), 0) &
        "' width='" & Round(Abs(tz.W), 0) & "' height='" & Round(Abs(tz.H), 0) &
        "' preserveAspectRatio='none' opacity='0.8' filter='url(#opps-sel)' xlink:href='" & tz.Texto & "'/>"
    )
) &"""

NOMBRE_FORMA = ('Switch(f.Tipo, "rect", "Rectángulo", "ellipse", "Elipse", "line", "Línea", "arrow", "Flecha", '
                '"text", "Texto", "number", "Número " & f.Num, "trazo", "Trazo del lápiz", Coalesce(f.Texto, f.Tipo))')

BORRAR_SEL = con("""// Elimina la forma elegida (no la leyenda). 'Deshacer' la devuelve.
With(
    { f: LookUp(colFormas, Id = gblSel) },
    If(
        !IsBlank(f) && f.Tipo <> "leyenda",
        Collect(
            colDeshacer,
            {
                Orden: Coalesce(Max(colDeshacer, Orden), 0) + 1,
                Accion: "baja",
                Origen: "",
                IdForma: f.Id,
                Trazos: CountRows(colTrazos),
                Antes: f
            }
        );
        Remove(colFormas, f);
        Set(gblSel, 0);
        Set(gblCorteSerie, true);
        Set(gblMovArmado, false);
        Set(gblMovArrastre, false);
        Set(gblRegTam, false);
        Set(gblEstado, @NOMBRE@ & " eliminado. 'Deshacer' lo devuelve.")
    )
)""", NOMBRE=NOMBRE_FORMA)


def papelera():
    """Fila de '2. Ajuste fino' con la papelera de la forma elegida (aparece al elegir una)."""
    ico = control("icoBorrarSel_3", "Classic/Icon@2.5.0", {
        "BorderColor": "RGBA(0, 0, 0, 0)",
        "Color": "RGBA(184, 0, 0, 1)",
        "Height": "30",
        "Icon": "Icon.Trash",
        "OnSelect": BORRAR_SEL,
        "Tooltip": "\"Eliminar la forma elegida\"",
        "Width": "30",
    })
    etiqueta = control("lblBorrarSel_3", "Label@2.5.1", {
        "Color": "RGBA(184, 0, 0, 1)",
        "FillPortions": "1",
        "Font": "Font.'Segoe UI'",
        "Height": "30",
        "OnSelect": "Select(icoBorrarSel_3)",
        "Size": "10",
        "Text": con('With(\n    { f: LookUp(colFormas, Id = gblSel) },\n    "Eliminar " & f.Id & ". " & @NOMBRE@\n)',
                    NOMBRE=NOMBRE_FORMA),
    })
    return contenedor("ctnBorrarSel_3", {
        "FillPortions": "0",
        "Height": "34",
        "LayoutAlignItems": "LayoutAlignItems.Center",
        "LayoutDirection": "LayoutDirection.Horizontal",
        "LayoutGap": "6",
        "Visible": 'gblSel > 0 && !IsBlank(LookUp(colFormas, Id = gblSel)) && LookUp(colFormas, Id = gblSel, Tipo) <> "leyenda"',
    }, [ico, etiqueta])


def sustituir(t, patron, nuevo, cuantas, nombre, flags=0):
    """re.sub que exige exactamente 'cuantas' coincidencias."""
    t2, n = re.subn(patron, nuevo, t, flags=flags)
    if n != cuantas:
        raise SystemExit(f"{nombre}: se esperaban {cuantas} coincidencias y hay {n}")
    return t2


def capturas_a_formas(t):
    """La tinta del lápiz se fija como forma (CAPTURA_TRAZO) en vez de ir a colTrazos."""
    # Solo líneas más adentro que la llave: el patrón no puede pasar de un bloque a otro.
    bloque = r"Collect\(\n( *)colTrazos,\n\1\{\n\1    Id: CountRows\(colTrazos\) \+ 1,\n(?:\1 +\S.*\n)*?\1\}\n *\)"
    # 'Deshacer' con el lápiz descarta la tinta sin fijar: antes la capturaba y quitaba la última captura.
    t = sustituir(t, bloque + r";\n( *)Reset\(penTrazos_3\);\n\2Remove\(colTrazos, Last\(colTrazos\)\);",
                  r"Reset(penTrazos_3);", 1, "Deshacer con el lápiz")

    def una(m):
        return en_linea(CAPTURA_TRAZO, len(m.group(1)) - 4)
    t, n = re.subn(bloque, una, t)
    if n != 13:
        raise SystemExit(f"capturas del lápiz: se esperaban 13 y hay {n}")
    return t


def ptz_circulo(t):
    """La cámara PTZ (camaraI) se dibuja como el teclado de alarma (círculo), en rojo."""
    t = sustituir(
        t,
        r"( *)// Mismo triangulo que \"camara\". Se distingue por\n\1// el color, que viene de Col en galSimbolos_3.\n"
        r"\1\"camaraI\",\n\1\"<polygon points='0,\" & Round\(-sh / 2, 0\) & \" \" &\n(?:\1.*\n){5}"
        r"\1\"\) rotate\(\" & rot & \"\)'/>\",\n",
        lambda m: (f"{m.group(1)}// Cámara PTZ: círculo como el teclado de alarma (rojo: Col en galSimbolos_3).\n"
                   f"{m.group(1)}\"camaraI\",\n"
                   f"{m.group(1)}\"<circle cx='\" & x1 & \"' cy='\" & y1 & \"' r='\" & Round(s / 2, 0) &\n"
                   f"{m.group(1)}\"' fill='\" & col & \"' fill-opacity='\" & op &\n"
                   f"{m.group(1)}\"' stroke='#000000' stroke-width='\" & bw & \"'/>\",\n"),
        2, "dibujo de la cámara PTZ")
    t = sustituir(
        t,
        r"( *)\"camaraI\",\n\1\"<polygon points='\" & icx & \",\" &\n(?:\1.*\n){4}\1b & \"'/>\",\n",
        lambda m: (f"{m.group(1)}\"camaraI\",\n"
                   f"{m.group(1)}\"<circle cx='\" & icx & \"' cy='\" & iy &\n"
                   f"{m.group(1)}\"' r='\" & h & \"' fill='\" & cc &\n"
                   f"{m.group(1)}\"' stroke='#000000' stroke-width='\" &\n"
                   f"{m.group(1)}b & \"'/>\",\n"),
        2, "ícono de la cámara PTZ en la leyenda")
    t = sustituir(
        t,
        r"(Cod: \"camaraI\",\n( *)Nom: \"Cámara PTZ\",\n\2)Col: \"#00eeff\",\n\2Icono: \"[^\n]*\"\n",
        lambda m: (f"{m.group(1)}Col: \"{ROJO_PTZ}\",\n"
                   f"{m.group(2)}Icono: \"<circle cx='22' cy='22' r='13' fill='{ROJO_PTZ}' stroke='#000000' "
                   "stroke-width='2'/>\"\n"),
        1, "cámara PTZ en la lista de símbolos")
    # Un círculo no se gira (como el teclado).
    giro = '["camara", "camaraI", "sirena"]'
    return sustituir(t, re.escape(giro), '["camara", "sirena"]', max(t.count(giro), 1), "giro de la PTZ")


def trazos_como_cajas(t):
    """Un trazo se mueve y estira como una caja (centro, modo "Tamaño"), pero puede salir en parte de la imagen
    (su caja es toda la vista en que se dibujó): basta con que quede 1 px dentro. No se elige con un toque en la
    imagen (su caja lo cubre todo): se elige en '2. Ajuste fino'."""
    ct = '["rect", "ellipse", "line", "arrow", "leyenda"]'
    # Todas sus apariciones (vienen de las plantillas de anclaje, caja y modo "Tamaño"; hoy son 346).
    t = sustituir(t, re.escape(ct), ct[:-1] + ', "trazo"]', max(t.count(ct), 300), "lista de cajas")
    # Topes al mover: registro de cada sufijo (izq<s>: Switch(true, <r>.Tipo ...).
    def topes(m):
        formula = m.group(0)
        regs = dict(re.findall(r"izq(\w*): Switch\(true, (\w+)\.Tipo in ", formula))
        # El destino es "v - ox" o, al llevarla con un toque, "Round(px - ox, 0)".
        def x(mm):
            s, v = mm.group(1), mm.group(2)
            return (f"If({regs[s]}.Tipo = \"trazo\", Max(1 - der{s}, Min(gblAncho - 1 - izq{s}, {v})), "
                    f"Max(-izq{s}, Min(gblAncho - der{s}, {v})))")
        def y(mm):
            s, v = mm.group(1), mm.group(2)
            return (f"If({regs[s]}.Tipo = \"trazo\", Max(1 - aba{s}, Min(gblAlto - 1 - arr{s}, {v})), "
                    f"Max(-arr{s}, Min(gblAlto - aba{s}, {v})))")
        formula = re.sub(r"Max\(-izq(\w*), Min\(gblAncho - der\1, ((?:Round\()?[^()\n]+? - ox\1(?:, 0\))?)\)\)",
                         x, formula)
        return re.sub(r"Max\(-arr(\w*), Min\(gblAlto - aba\1, ((?:Round\()?[^()\n]+? - oy\1(?:, 0\))?)\)\)",
                      y, formula)
    antes = len(re.findall(r"Max\(-izq(\w*), Min\(gblAncho - der\1, ", t))
    # Cada fórmula (bloque de propiedad) por separado: los sufijos se repiten entre fórmulas.
    t = re.sub(r"(?m)^( +)[A-Za-z]+: \|-?\n(?:\1  .*\n|\n)+", topes, t)
    despues = len(re.findall(r"If\(\w+\.Tipo = \"trazo\", Max\(1 - der", t))
    if antes == 0 or antes != despues:
        raise SystemExit(f"topes de los trazos: {antes} topes y {despues} cambiados")
    # Tamaño mínimo de un trazo en modo "Tamaño".
    t = sustituir(t, r'If\((\w+)\.Tipo = "leyenda", (40|24), -\1\.(X|Y)\)',
                  r'If(\1.Tipo = "leyenda", \2, \1.Tipo = "trazo", 8, -\1.\3)',
                  len(re.findall(r'If\((\w+)\.Tipo = "leyenda", (40|24), -\1\.(X|Y)\)', t)) or -1, "tamaño mínimo")
    # Un toque en la imagen no elige trazos.
    t = sustituir(t, re.escape('!(ThisRecord.Tipo in cajas) && ThisRecord.Tipo <> "leyenda" &&'),
                  '!(ThisRecord.Tipo in cajas) && ThisRecord.Tipo <> "leyenda" && ThisRecord.Tipo <> "trazo" &&', 1,
                  "toque sobre un trazo")
    # Nombre en las listas y mensajes.
    t = sustituir(t, re.escape('"leyenda", "Leyenda", Coalesce('),
                  '"leyenda", "Leyenda", "trazo", "Trazo del lápiz", Coalesce(', 4, "nombre del trazo en mensajes")
    return sustituir(t, r'( *)"leyenda", "Leyenda",\n\1Coalesce\(ThisItem\.Texto, ThisItem\.Tipo\)',
                     r'\1"leyenda", "Leyenda",\n\1"trazo", "Trazo del lápiz",\n\1Coalesce(ThisItem.Texto, ThisItem.Tipo)',
                     1, "nombre del trazo en la lista")


def todo_editable(t):
    """28/10 (2.ª): todo lo dibujado se vuelve a editar, papelera, una sola leyenda y la cámara PTZ."""
    app = ENTREGAS[3][1]
    nombres = [(c, n) for c, n, _ in paleta(t)]
    # Primero los cambios de una fórmula (comprueban que esté como en la app); después, los de toda la pantalla.
    # Se dibuja por Id (orden de creación): una forma que vuelve con 'Deshacer' recupera su lugar.
    t = cambiar_propiedad(t, "lblSvg_3", "Text", lambda f: cambiar(
        f'    "{MARCA_INI}" &\n\n    Concat(\n        colFormas,\n',
        f'    "{MARCA_INI}" &\n\n    Concat(\n        Sort(colFormas, Id),\n')(
        cambiar(sangrar(METADATA_SVG, 4), sangrar(METADATA_V2, 4))(f)), app)
    t = cambiar_propiedad(t, "imgLienzo_3", "Image", cambiar(
        "                Mid(t, a + 1, Len(t) - a - 6)\n            ) &\n",
        "                Mid(t, a + 1, Len(t) - a - 6)\n            ) &\n" + sangrar(RESALTE_TRAZO, 12) + "\n"), app)

    def timer(f):
        f = cambiar(FORMAS_PREVIAS_SEPARAR, recuperar_a(nombres))(f)
        f = cambiar(FORMAS_PREVIAS_RECUPERAR, RECUPERAR_B)(f)
        f = cambiar("IsBlank(gblFormasPrevias)", "!gblRecupera")(f)
        return cambiar(
            '"Se recuperaron " & CountRows(Filter(colFormas, Tipo <> "leyenda")) &\n'
            '            " formas de la edición anterior: tócalas para moverlas o bórralas en \'2. Ajuste fino\'."',
            ESTADO_RECUPERADOS)(f)
    # gblFormasPrevias (la copia de v5) ya no hace falta: lo recuperado pasa por colRecup.
    t = cambiar_propiedad(t, "Timer3", "OnTimerEnd", timer, app, quita={"gblFormasPrevias"})
    # Colección de paso de lo recuperado (OnVisible).
    t = u.reemplazar(t, [(
        "        Clear(colDeshacer);\n        If(\n            IsEmpty(colEditadas),\n",
        "        Clear(colDeshacer);\n"
        "        // Lo recuperado de un archivo editado antes (Timer3), antes de pasar a colFormas: Clase (0 trazo,\n"
        "        // 1 forma, 2 leyenda), Nivel (1 edición anterior a la anterior, 2 anterior, 3 copia en <metadata>),\n"
        "        // Orden (en el dibujo) y Filas (de la leyenda).\n"
        "        ClearCollect(\n"
        "            colRecup,\n"
        "            " + registro({k: ('""' if k in ("Tipo", "Color", "Texto") else "0") for k in CAMPOS_RECUP}) + "\n"
        "        );\n"
        "        Clear(colRecup);\n"
        "        Set(gblRecupera, false);\n"
        "        Set(gblRecOk2, false);\n"
        "        If(\n            IsEmpty(colEditadas),\n",
    )], PANTALLA)
    # Papelera de la forma elegida, debajo de la lista de '2. Ajuste fino'.
    t = u.reemplazar(t, [("                        - lblAjusteX_2:\n",
                          sangrar(papelera(), 24) + "                        - lblAjusteX_2:\n")], PANTALLA)
    t = cambiar_propiedad(t, "lblFormasAyuda_3", "Text", cambiar(
        "cambia el tamaño de la leyenda, rectángulos, elipses, líneas y flechas.",
        "cambia el tamaño de la leyenda, rectángulos, elipses, líneas, flechas y trazos del lápiz. "
        "La papelera de abajo elimina la forma elegida."), app)
    # Un trazo puede quedar en parte fuera de la imagen: los deslizadores X, Y lo permiten.
    t = agregar_propiedad(t, "sldX_3", "Min", '=If(LookUp(colFormas, Id = gblSel, Tipo) = "trazo", -gblAncho, 0)')
    t = agregar_propiedad(t, "sldY_3", "Min", '=If(LookUp(colFormas, Id = gblSel, Tipo) = "trazo", -gblAlto, 0)')
    # Cambios de toda la pantalla.
    t = capturas_a_formas(t)
    t = ptz_circulo(t)
    t = trazos_como_cajas(t)
    # El trazo en el dibujo de las formas (lblSvg_3 y la vista previa de imgFantasma_3), con su Id.
    t = sustituir(t, r"(\n( *)tp: ThisRecord\.Tipo,\n)", lambda m: m.group(1) + m.group(2) + "idf: ThisRecord.Id,\n",
                  2, "Id en el dibujo de las formas")
    t = sustituir(t, r"(\n( *)Switch\(\n\2    tp,\n\n)",
                  lambda m: m.group(1) + sangrar(RAMA_TRAZO, len(m.group(2)) + 4) + "\n", 2, "rama del trazo")
    return t


# ---------------------------------------------------------------- la imagen se monta apenas llega (28/10, 3.ª)
#
# - Timer3 descargaba el archivo en OnTimerStart y montaba el lienzo en OnTimerEnd, a los 4 s fijos. El temporizador
#   no espera a OnTimerStart: si OPPSgetImg tardaba más (el 28/10 tardó 6 s), OnTimerEnd montaba un lienzo vacío y
#   después llegaba el archivo y se veía con los objetos de la edición anterior pegados al fondo, sin poder elegirlos
#   (y al guardar quedaba anidado tal cual). Ahora el montaje va en OnTimerStart, a continuación de la descarga.
# - Un archivo guardado en ese estado tiene de fondo otro SVG guardado desde el 28/10 (con sus objetos entre las marcas
#   y su copia en <metadata>): también se recuperan esos objetos, de la copia (c del paso 0).

MONTAJE = """

// ---- Montaje del lienzo ---------------------------------
// Va a continuación de la descarga, en esta misma fórmula:
// empieza apenas llega el archivo, tarde lo que tarde
// OPPSgetImg. Antes estaba en OnTimerEnd, a los 4 s fijos, y
// si el flujo tardaba más (el 28/10 tardó 6 s) la imagen se
// montaba vacía y luego aparecía con los objetos de la edición
// anterior pegados al fondo, sin poder elegirlos.

"""
DURACION = """// Solo pone en marcha la carga: OnTimerStart descarga el
// archivo y monta el lienzo apenas llega (antes lo montaba
// OnTimerEnd a los 4 s, hubiera llegado o no).
4000"""


def copia_nivel1(nombres):
    """Cuerpo de c) (ver nivel_anterior) que, además del dibujo, lee la copia en <metadata> del SVG anterior."""
    viejos = "[" + ", ".join(f'"{v}"' for v in PTZ_VIEJOS) + "]"
    campos = {
        "Clase": 'Switch(tp, "trazo", 0, "leyenda", 2, 1)', "Nivel": "1",
        "Orden": "500000 + If(IfError(Value(d1.v), 1) >= 2, id, o)", "Tipo": "tp",
        "X": "tx + kq * Value(r.X)", "Y": "ty + kq * Value(r.Y)", "W": "kq * Value(r.W)", "H": "kq * Value(r.H)",
        "Color": con('If(tp = "camaraI" && Upper(cl) in @VIEJOS@, "@ROJO@", cl)', VIEJOS=viejos, ROJO=ROJO_PTZ),
        "Grosor": "kq * Value(r.Grosor)", "Opacidad": "Value(r.Opacidad)",
        "Texto": 'If(tp = "trazo", LookUp(imgs, Value(tid) = id).u, Text(r.Texto))', "Num": "Value(r.Num)",
        "Tam": "kq * Value(r.Tam)", "Ang": "Value(r.Ang)", "Filas": 'If(tp = "leyenda", nsim, 0)'}
    registro_copia = "{\n" + ",\n".join(f"    {k}: {campos[k]}" for k in CAMPOS_RECUP) + "\n}"
    return con("""// El SVG anterior guardado desde el 28/10 trae sus objetos entre las marcas, con una copia en <metadata>: se
// toman de la copia (los trazos, con su imagen del dibujo), llevados al lienzo nuevo, y van después de lo que se
// reconozca en el dibujo fuera de las marcas (trazos de los archivos del 28/10 por la mañana). Sin marcas, todo el
// dibujo se reconoce como en los archivos anteriores. Si la copia no se puede leer, ese nivel queda como imagen.
With(
    { a1: Find("@INI@", T), z1: Find("@FIN@", T) },
    With(
        { m1: If(!IsBlank(a1) && !IsBlank(z1) && z1 > a1, Mid(T, a1, z1 - a1), "") },
        With(
            {
                d1: If(
                    m1 = "",
                    ParseJSON("{""rw"": 1, ""f"": []}"),
                    With(
                        { mi: Find("@META@", m1), mk: Find("</metadata>", m1) },
                        IfError(
                            ParseJSON(
                                If(
                                    !IsBlank(mi) && !IsBlank(mk) && mk > mi,
                                    Substitute(
                                        Substitute(
                                            Substitute(
                                                Mid(m1, mi + Len("@META@"), mk - mi - Len("@META@")),
                                                "&lt;", "<"
                                            ),
                                            "&gt;", ">"
                                        ),
                                        "&amp;", "&"
                                    ),
                                    "{}"
                                )
                            ),
                            ParseJSON("{}")
                        )
                    )
                )
            },
            If(
                IfError(Value(d1.rw), 0) > 0,
                With(
                    {
                        T2: If(m1 = "", T, Left(T, a1 - 1) & Mid(T, z1 + Len("@FIN@"))),
                        filas1: With(
                            {
                                imgs: MatchAll(m1, "<image id='opps-t(?<tid>[0-9]+)'[^>]*xlink:href='(?<u>[^']*)'"),
                                fs: Table(d1.f)
                            },
                            With(
                                // Filas de su leyenda: un tipo de símbolo por fila.
                                { nsim: CountRows(Distinct(Filter(ForAll(fs, { tp: Text(ThisRecord.Value.Tipo) }), tp in @SIM@), tp)) },
                                ForAll(
                                    Sequence(CountRows(fs)),
                                    With(
                                        { r: Index(fs, ThisRecord.Value).Value, o: ThisRecord.Value },
                                        With(
                                            { tp: Text(r.Tipo), id: Value(r.Id), cl: Text(r.Color) },
                                            @REG@
                                        )
                                    )
                                )
                            )
                        )
                    },
                    @NIVEL@
                )
            )
        )
    )
)""", INI=MARCA_INI, FIN=MARCA_FIN, META=METADATA, SIM=SIMBOLOS, REG=en_linea(registro_copia, 44),
               NIVEL=en_linea(leer_nivel(1, "T2", "Collect(colRecup, filas1);\n" + EXITO1, nombres), 20))


def abrir_al_llegar(t):
    """28/10 (3.ª): el lienzo se monta apenas llega el archivo y vuelven también los objetos de un SVG anterior
    guardado desde el 28/10 que haya quedado de fondo."""
    app = ENTREGAS[4][1]
    nombres = [(c, n) for c, n, _ in paleta(t)]
    viejo = en_linea(nivel_anterior(leer_nivel(1, "T", EXITO1, nombres)), 16)
    # La copia trae los nombres con tilde en UTF-8 (%C3%A9...): se decodifican para ParseJSON.
    nuevo = en_linea(nivel_anterior(copia_nivel1(nombres), lambda x: en_linea(decodificar_utf8(x), 52)), 16)
    t = cambiar_propiedad(t, "Timer3", "OnTimerEnd", cambiar(viejo, nuevo), app)
    montaje = leer_texto(t)[("Timer3", "OnTimerEnd")][1:]
    t = cambiar_propiedad(t, "Timer3", "OnTimerStart", lambda f: f.rstrip() + ";" + MONTAJE + montaje, app)
    t = cambiar_propiedad(t, "Timer3", "Duration", lambda f: DURACION, app)
    ini, fin, _ = ubicar_propiedad(t, "Timer3", "OnTimerEnd")
    return t[:ini] + t[fin:]


# ---------------------------------------------------------------- corregir un archivo rechazado (28/10, 4.ª)

# Inicio > Ver comentarios > Modificar > Editar (Button5_1 de scrInicio) abre el archivo rechazado con
# varEditarRechazado y varEdición en true. Desde que ningún nombre podía repetirse (21), "Enviar" pedía otro nombre y
# la corrección quedaba como un archivo nuevo (PA Sist_img2_img.svg, 28/10 19:21). Ahora la corrección se guarda
# encima del mismo archivo, con su mismo nombre, como antes del 28/10: OPPSpdf lo reemplaza y conserva su ID.
RECHAZO = """// Corrección de un archivo rechazado (Inicio > Ver comentarios > Modificar > Editar): se guarda encima
// de ese mismo archivo, con su nombre (OPPSpdf lo reemplaza y conserva su ID).
rechazo: varEditarRechazado = true && varEdición = true && !IsBlank(imgFullPath2) &&
    Lower(imgFullPath2) = Lower(varRutaReemplazo)"""
NOMBRE_RECHAZO = 'If(rechazo, Last(Split(imgFullPath2, "/")).Value, b & sufijo)'
CAMBIOS_RECHAZO = [
    # varEditarRechazado se apaga al guardar (más abajo), no antes: rechazo lo lee.
    ("    Set(gblGuardando, true);\n    Set(varEditarRechazado,false);\n",
     "    Set(gblGuardando, true);\n"),
    ('                Len(imgFullPath2) - Len(Last(Split(imgFullPath2, "/")).Value)\n            )\n        },\n',
     '                Len(imgFullPath2) - Len(Last(Split(imgFullPath2, "/")).Value)\n            ),\n'
     + sangrar(RECHAZO, 12) + "\n        },\n"),
    ("        // txtNombreDestino_2): si ya existe un archivo con ese nombre, se escribe otro.\n"
     "        Set(varEdición, false);\n",
     "        // txtNombreDestino_2): si ya existe un archivo con ese nombre, se escribe otro. Al corregir un\n"
     "        // archivo rechazado sigue bloqueado: se guarda con el nombre del rechazado.\n"
     "        If(!rechazo, Set(varEdición, false));\n"),
    ("            // Nunca se guarda con el nombre de un archivo que ya existe en la carpeta de destino. SharePoint no\n",
     "            // Nunca se guarda con el nombre de un archivo que ya existe en la carpeta de destino (salvo al\n"
     "            // corregir un rechazado, que va encima de ese mismo archivo). SharePoint no\n"),
    ("                    repetido: LookUp(\n"
     "                        Filter(OPPSrepositorio, ProyID.Id = varProyIDeditado),\n"
     "                        Lower('Full Path') = Lower(r & b & sufijo) ||\n"
     "                        (CountRows(colEditadas) > 1 && Lower('Full Path') = Lower(r & b & \"-2.svg\"))\n"
     "                    )\n",
     "                    repetido: If(\n"
     "                        !rechazo,\n"
     "                        LookUp(\n"
     "                            Filter(OPPSrepositorio, ProyID.Id = varProyIDeditado),\n"
     "                            Lower('Full Path') = Lower(r & b & sufijo) ||\n"
     "                            (CountRows(colEditadas) > 1 && Lower('Full Path') = Lower(r & b & \"-2.svg\"))\n"
     "                        )\n"
     "                    )\n"),
    ("                    OPPSpdf.Run(\n                        b & sufijo,\n",
     f"                    OPPSpdf.Run(\n                        {NOMBRE_RECHAZO},\n"),
    ("                    Set(imgFullPath2,Blank());\n",
     "                    Set(imgFullPath2,Blank());\n                    Set(varEditarRechazado,false);\n"),
]


def corregir_rechazado(t):
    """28/10 (4.ª): al corregir un archivo rechazado, "Enviar" y "Editar otra pág y enviar" lo guardan encima, con
    su nombre; el resto de las ediciones sigue sin poder repetir un nombre."""
    def aplicar(f):
        for viejo, nuevo in CAMBIOS_RECHAZO:
            f = cambiar(viejo, nuevo)(f)
        return f
    for boton in ("btnConfEnviar_2", "Button1"):
        t = cambiar_propiedad(t, boton, "OnSelect", aplicar, ENTREGAS[5][1])
    return t


def construir():
    # Zoom y desplazamiento: primero se confirma lo pendiente; después de mover la vista, las reglas se
    # vuelven a alinear con la forma (sus límites cambian con la vista).
    zoom_base, pan_base = ed.onselect_zoom, ed.onselect_pan
    ed.onselect_zoom = lambda z, e: CONFIRMAR + "\n" + zoom_base(z, e) + ";\n" + SINCRONIZAR
    ed.onselect_pan = lambda eje, s: CONFIRMAR + "\n" + pan_base(eje, s) + ";\n" + SINCRONIZAR
    try:
        t = ed.construir()
    finally:
        ed.onselect_zoom, ed.onselect_pan = zoom_base, pan_base

    cambios = []

    # 1) Encabezado.
    cambios.append(('                        Title: ="Editor de Imágenes - OPPS"\n',
                    '                        Title: ="Editor de Imágenes - OPP-S"\n'))

    # 2) Ajuste hecho por el usuario en Studio a la lista de símbolos.
    cambios.append(("                                    Width: =28\n"
                    "                                    X: =12\n"
                    "                                    Y: =2\n",
                    "                                    Width: =28\n"
                    "                                    Y: =2\n"))
    cambios.append(("                                    Width: =Parent.TemplateWidth - 52\n"
                    "                                    X: =52\n",
                    "                                    Width: =Parent.TemplateWidth - 52\n"
                    "                                    X: =28\n"))

    # 3) OnVisible: estado inicial de Mover y del historial de Deshacer.
    cambios.append((
        "        Set(gblFondoLienzo, \"#FFFFFF\");\n        Set(gblPulso, false);\n",
        "        Set(gblFondoLienzo, \"#FFFFFF\");\n        Set(gblPulso, false);\n"
        "        // ---- Mover con el mouse ----\n"
        "        // gblMovArrastre / gblMovId: el usuario movió una regla de esa forma y la posición\n"
        "        //   aún no se confirma.\n"
        "        // gblMovPrevX / gblMovPrevY: valor de las reglas en el tic anterior de tmrMover_3.\n"
        "        // gblPulsoMov: pulso que vuelve a alinear solo las reglas con la forma elegida.\n"
        "        // gblMovArmado: la forma elegida va al lugar del próximo toque (herramienta Mover).\n"
        "        Set(gblMovArrastre, false);\n"
        "        Set(gblMovId, 0);\n"
        "        Set(gblMovPrevX, -1);\n"
        "        Set(gblMovPrevY, -1);\n"
        "        Set(gblPulsoMov, false);\n"
        "        Set(gblMovArmado, false);\n"
        "        // gblRegTam: las reglas cambian el tamaño (modo \"Tamaño\", botón ⤡) en vez de mover.\n"
        "        Set(gblRegTam, false);\n"
        "        // gblCorteSerie: el próximo cambio empieza un paso nuevo de 'Deshacer'.\n"
        "        // gblTintaVacia: imagen del lápiz vacío (se toma al elegir el lápiz).\n"
        "        Set(gblCorteSerie, true);\n"
        "        Set(gblTintaVacia, \"\");\n",
    ))
    cambios.append((
        "        ClearCollect(colTrazos, { Id: 0, Uri: \"\", RX: 0, RY: 0, RW: 0, RH: 0 });\n"
        "        Clear(colTrazos);\n",
        "        ClearCollect(colTrazos, { Id: 0, Uri: \"\", RX: 0, RY: 0, RW: 0, RH: 0 });\n"
        "        Clear(colTrazos);\n"
        "        // Historial de 'Deshacer'. Accion: \"alta\" (forma agregada), \"cambio\" (Antes = la forma\n"
        "        // como estaba; Origen = qué la cambió) o \"recorte\" (Rec* = encuadre anterior). Trazos =\n"
        "        // cantidad de trazos del lápiz en ese momento, para deshacer en orden con los trazos.\n"
        "        ClearCollect(\n"
        "            colDeshacer,\n"
        "            {\n"
        "                Orden: 0, Accion: \"\", Origen: \"\", IdForma: 0, Trazos: 0,\n"
        "                Antes: First(colFormas),\n"
        "                RecX: 0, RecY: 0, RecW: 0, RecH: 0\n"
        "            }\n"
        "        );\n"
        "        Clear(colDeshacer);\n",
    ))

    # 4) Al montar una imagen nueva no queda historial ni movimiento pendiente.
    cambios.append((
        "              Clear(colFormas);\n              Clear(colTrazos);\n              Reset(penTrazos_3);\n",
        "              Clear(colFormas);\n              Clear(colTrazos);\n              Clear(colDeshacer);\n"
        "              Reset(penTrazos_3);\n"
        "              Set(gblMovArrastre, false);\n"
        "              Set(gblMovPrevX, -1);\n"
        "              Set(gblMovPrevY, -1);\n"
        "              Set(gblMovArmado, false);\n"
        "              Set(gblRegTam, false);\n"
        "              Set(gblCorteSerie, true);\n",
    ))

    # 5) Lista de herramientas: "Mover" (4 filas: 4 x 38 + 5 x 3 de separación = 167) y su OnSelect.
    cambios.append((
        "                              Height: =124\n"
        "                              Items: |-\n"
        "                                =Table(\n"
        "                                    { Cod: \"rect\",    Nom: \"Rectángulo\" },\n",
        "                              Height: =167\n"
        "                              Items: |-\n"
        "                                =Table(\n"
        "                                    { Cod: \"rect\",    Nom: \"Rectángulo\" },\n",
    ))
    cambios.append((
        "                                    { Cod: \"zoom\",    Nom: \"Zoom (ver)\" }\n",
        "                                    { Cod: \"zoom\",    Nom: \"Zoom (ver)\" },\n"
        "                                    { Cod: \"mover\",   Nom: \"Mover\" }\n",
    ))
    ini = t.index("                                    OnSelect: |-\n"
                  "                                      =Set(gblHerramienta, ThisItem.Cod);\n")
    fin = t.index("                                    RadiusBottomLeft: =6\n", ini)
    cambios.append((t[ini:fin], "                                    OnSelect: |-\n" + formula(HERRAMIENTA_ONSELECT, 38)))

    # 6) El botón que abría la copia "Mover" se reemplaza por la barra de estado (gblEstado no se veía).
    #    Alto fijo: si cambiara con cada mensaje, todo lo de abajo saltaría y un clic rápido fallaría.
    ini = t.index("                        - btnAbrirMover_3:\n")
    fin = t.index("                        - lblColorTit_3:\n", ini)
    cambios.append((t[ini:fin], sangrar(control("lblEstado_3", "Label@2.5.1", {
        "Color": "RGBA(0, 62, 108, 1)",
        "Fill": "RGBA(232, 244, 252, 1)",
        "Font": "Font.'Segoe UI'",
        "Height": "76",
        "PaddingBottom": "4",
        "PaddingLeft": "8",
        "PaddingRight": "8",
        "PaddingTop": "4",
        "Size": "10",
        "Text": "gblEstado",
        "VerticalAlign": "VerticalAlign.Top",
    }), 24)))

    # 7) Elegir un símbolo: primero se confirma lo pendiente; luego las reglas se alinean.
    cambios.append((
        ed.propiedad_formula("OnSelect", ed.SIMBOLOS_ONSELECT, 30),
        ed.propiedad_formula("OnSelect", CONFIRMAR + "\n" + ed.SIMBOLOS_ONSELECT + ";\n"
                             "Set(gblMovArmado, false);\nSet(gblRegTam, false);\n" + SINCRONIZAR, 30),
    ))

    # 8) Lista "2. Ajuste fino": ayuda, nombres legibles y elegir activa Mover. La leyenda aparece en la lista
    #    mientras se dibuja (hay símbolos y está visible), sin papelera.
    cambios.append(("                        - galFormas_3:\n", sangrar(control("lblFormasAyuda_3", "Label@2.5.1", {
        "AutoHeight": "true",
        "Color": "RGBA(96, 94, 92, 1)",
        "Font": "Font.'Segoe UI'",
        "Size": "9",
        "Text": "\"Toca una forma aquí (o un símbolo o la leyenda en la imagen) para moverla con el mouse: "
                "arrastra los círculos cian junto a la imagen o toca su nuevo lugar. ⤡, junto a los círculos, "
                "cambia el tamaño de la leyenda, rectángulos, elipses, líneas y flechas.\"",
    }), 24) + "                        - galFormas_3:\n"))
    cambios.append((
        "                              Text: =\"2. Ajuste fino (\" & CountRows(colFormas) & \" formas)\"\n",
        "                              Text: =\"2. Ajuste fino (\" & CountRows(Filter(colFormas, Tipo <> \"leyenda\")) & \" formas)\"\n",
    ))
    cambios.append((
        "                              FillPortions: =0.7\n"
        "                              Items: =colFormas\n",
        "                              FillPortions: =0.7\n"
        "                              Items: |-\n" + formula(con(
            "Filter(\n    colFormas,\n    Tipo <> \"leyenda\" ||\n"
            "    (gblVerLeyenda && !IsBlank(LookUp(colFormas, Tipo in @SIM@)))\n)", SIM=SIMBOLOS), 32),
    ))
    cambios.append((
        "                                    Width: =1\n"
        "                                    Y: =3\n"
        "                        - lblAjusteX_2:\n",
        "                                    Visible: =ThisItem.Tipo <> \"leyenda\"\n"
        "                                    Width: =1\n"
        "                                    Y: =3\n"
        "                        - lblAjusteX_2:\n",
    ))
    cambios.append((
        "                              OnSelect: |-\n"
        "                                =Set(gblSel, ThisItem.Id);\n"
        "                                Set(gblPulso, true);\n"
        "                                Set(gblPulso, false)\n",
        "                              OnSelect: |-\n" + formula(FORMAS_ONSELECT, 32),
    ))
    cambios.append((
        "                                    Text: |-\n"
        "                                      =ThisItem.Id & \". \" & ThisItem.Tipo &\n"
        "                                      If(ThisItem.Tipo = \"text\", \" - \" & ThisItem.Texto, \"\") &\n"
        "                                      If(ThisItem.Tipo = \"number\", \" - \" & ThisItem.Num, \"\")\n",
        "                                    Text: |-\n" + formula(
            "ThisItem.Id & \". \" &\n"
            "// Nombre legible: los símbolos guardan su nombre en Texto.\n"
            "Switch(\n"
            "    ThisItem.Tipo,\n"
            "    \"rect\", \"Rectángulo\",\n"
            "    \"ellipse\", \"Elipse\",\n"
            "    \"line\", \"Línea\",\n"
            "    \"arrow\", \"Flecha\",\n"
            "    \"text\", \"Texto - \" & ThisItem.Texto,\n"
            "    \"number\", \"Número \" & ThisItem.Num,\n"
            "    \"leyenda\", \"Leyenda\",\n"
            "    Coalesce(ThisItem.Texto, ThisItem.Tipo)\n"
            ")", 38),
    ))

    # 9) Rejilla de toques: confirma lo pendiente, rama "mover" primero, historial y mensajes al crear.
    cambios.append((
        "                                                OnSelect: |-\n"
        "                                                  =With(\n"
        "                                                      {\n"
        "                                                          nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),\n",
        "                                                OnSelect: |-\n"
        + formula(CONFIRMAR, 50) +
        "                                                  With(\n"
        "                                                      {\n"
        "                                                          nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),\n",
    ))
    ancla = ("                                                      Switch(\n"
             "                                                      true,\n"
             "\n")
    cambios.append((ancla + "                                                      gblHerramienta = \"text\",\n",
                    ancla + sangrar(RAMA_MOVER, 54) + "\n" + sangrar(RAMA_TOQUE_SIMBOLO, 54) + "\n"
                    "                                                      gblHerramienta = \"text\",\n"))
    s54 = " " * 54
    alta = sangrar(APILAR_ALTA, 54) + ";\n"
    cambios.append((
        "Texto: txtTexto_3.Text, Num: 0, Tam: gblTam\n"
        f"{s54}    }}\n{s54});\n{s54}Set(gblSel, gblContador);\n",
        "Texto: txtTexto_3.Text, Num: 0, Tam: gblTam\n"
        f"{s54}    }}\n{s54});\n{s54}Set(gblSel, gblContador);\n" + alta +
        f"{s54}Set(gblEstado, \"Texto colocado. Para moverlo, arrastra los círculos cian junto a la imagen.\");\n",
    ))
    cambios.append((
        "Texto: \"\", Num: gblNumero, Tam: gblTam\n"
        f"{s54}    }}\n{s54});\n{s54}Set(gblSel, gblContador);\n",
        "Texto: \"\", Num: gblNumero, Tam: gblTam\n"
        f"{s54}    }}\n{s54});\n{s54}Set(gblSel, gblContador);\n" + alta +
        f"{s54}Set(gblEstado, \"Número \" & gblNumero & \" colocado. Para moverlo, arrastra los círculos cian junto a la imagen.\");\n",
    ))
    # Símbolo: su alta recuerda la leyenda, que nace o crece con él.
    cambios.append((
        f"{s54}Set(gblSel, gblContador);\n{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, gblSimNombre & \" colocado.\");\n",
        f"{s54}Set(gblSel, gblContador);\n" + sangrar(APILAR_ALTA_SIMBOLO, 54) + ";\n"
        + sangrar(LEYENDA_TRAS_SIMBOLO, 54) + ";\n" + f"{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, gblSimNombre & \" colocado. Para moverlo, tócalo (se activa Mover) o arrastra los círculos cian junto a la imagen.\");\n",
    ))
    cambios.append((
        f"{s54}Set(gblSel, gblContador);\n{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, \"Forma \" & gblContador & \" creada.\");\n",
        f"{s54}Set(gblSel, gblContador);\n" + alta + f"{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, \"Forma \" & gblContador & \" creada. Para moverla, arrastra los círculos cian junto a la imagen.\");\n",
    ))
    # Recorte: queda en el historial. Recorte y zoom a una zona cambian la vista: las reglas se realinean.
    cambios.append((
        f"{s54}gblHerramienta = \"crop\",\n{s54}Set(gblRecX, sx1);\n",
        f"{s54}gblHerramienta = \"crop\",\n" + sangrar(APILAR_RECORTE, 54) + f";\n{s54}Set(gblRecX, sx1);\n",
    ))
    pulso_reglas = f"{s54}Set(gblPulsoMov, true);\n{s54}Set(gblPulsoMov, false);\n"
    cambios.append((
        f"{s54}Set(gblVisH, gblRecH);\n{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, \"Recorte aplicado. 'Borrar todo' lo deshace.\"),\n",
        f"{s54}Set(gblVisH, gblRecH);\n" + pulso_reglas + f"{s54}Set(gblHayP1, false);\n"
        f"{s54}Set(gblEstado, \"Recorte aplicado. 'Deshacer' vuelve al encuadre anterior.\"),\n",
    ))
    cambios.append((
        f"{s54});\n{s54}Set(gblHayP1, false);\n{s54}Set(\n{s54}    gblEstado,\n"
        f"{s54}    \"Zoom \" & Round(gblZoom * 100, 0) &\n",
        f"{s54});\n" + pulso_reglas + f"{s54}Set(gblHayP1, false);\n{s54}Set(\n{s54}    gblEstado,\n"
        f"{s54}    \"Zoom \" & Round(gblZoom * 100, 0) &\n",
    ))

    # 10) Ayudas de pantalla fuera del archivo guardado.
    ayudas_solo_en_pantalla(t, cambios)

    # 11) Lienzo con margen fijo para las reglas + vista previa, marco, guías y coordenadas.
    ini = t.index("                  Concat(\n                      colFormas,\n")
    fin = t.index("\n                  ) &\n", ini) + len("\n                  )")
    assert t.count("                  Concat(\n                      colFormas,\n") == 1
    render = textwrap.dedent(t[ini:fin])
    assert render.startswith("Concat(\n    colFormas,\n")
    # La vista previa dibuja g: la forma elegida con su posición o su tamaño nuevos.
    render = render.replace("Concat(\n    colFormas,\n", "Concat(\n    Table(g),\n", 1)
    iconos = iconos_leyenda(t)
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
        "                                      =// Margen fijo para las reglas de Mover: 12 px arriba y a la izquierda;\n"
        f"                                      // abajo y a la derecha, {SEPARACION} px de separación + la regla. Es fijo para\n"
        "                                      // que la rejilla no se vuelva a medir cuando las reglas aparecen.\n"
        "                                      Min(\n"
        f"                                          Parent.Width - {MARGEN},\n"
        f"                                          (Parent.Height - {MARGEN}) * gblRecW / Max(gblRecH, 1)\n"
        "                                      )\n"
        f"                                    X: =12 + (Parent.Width - {MARGEN} - Self.Width) / 2\n"
        f"                                    Y: =12 + (Parent.Height - {MARGEN} - Self.Height) / 2\n"
        + sangrar(controles_lienzo_abajo(render, iconos), 30) +
        "                              - galFilas_3:\n",
    ))

    # 11b) La leyenda del archivo sale del objeto "leyenda" de colFormas (se mueve y cambia de tamaño).
    ini = t.index("                  // ======================= LEYENDA =======================\n")
    fin = t.index("                  \"</svg>\"\n", ini)
    cambios.append((t[ini:fin], sangrar(leyenda_en_svg(iconos), 18) + "\n"))

    # 12) Reglas al final del lienzo (encima de todo, en el margen).
    cambios.append((
        "                                    Visible: =IsBlank(gblBase64)\n"
        "                                    Width: =Parent.Width\n"
        "                                    Y: =(Parent.Height - Self.Height) / 2\n"
        "                        - ctnZoom_3:\n",
        "                                    Visible: =IsBlank(gblBase64)\n"
        "                                    Width: =Parent.Width\n"
        "                                    Y: =(Parent.Height - Self.Height) / 2\n"
        + sangrar(reglas(), 30) +
        "                        - ctnZoom_3:\n",
    ))

    # 13) Deshacer.
    ini = t.index("                              - btnDeshacer_3:\n")
    ini = t.index("                                    OnSelect: |-\n", ini)
    fin = t.index("                                    RadiusBottomLeft: =6\n", ini)
    cambios.append((t[ini:fin], "                                    OnSelect: |-\n" + formula(DESHACER_ONSELECT, 38)))

    # 14) Borrar todo: también vacía el historial y lo pendiente.
    cambios.append((
        "                                      =Clear(colFormas);\n"
        "                                      Clear(colTrazos);\n",
        "                                      =Clear(colFormas);\n"
        "                                      Clear(colTrazos);\n"
        "                                      Clear(colDeshacer);\n",
    ))
    cambios.append((
        "                                      Set(gblEstado, \"Lienzo limpio, recorte y zoom deshechos.\")\n",
        "                                      Set(gblMovArrastre, false);\n"
        "                                      Set(gblMovPrevX, -1);\n"
        "                                      Set(gblMovPrevY, -1);\n"
        "                                      Set(gblMovArmado, false);\n"
        "                                      Set(gblRegTam, false);\n"
        "                                      Set(gblCorteSerie, true);\n"
        "                                      Set(gblEstado, \"Lienzo limpio, recorte y zoom deshechos.\")\n",
    ))

    # 15) Guardar edición: espera a que se confirme un movimiento de las reglas (dura menos de 1 s).
    cambios.append((
        "                                          IsBlank(gblBase64) || CountRows(colEditadas) >= 1,\n",
        "                                          IsBlank(gblBase64) || CountRows(colEditadas) >= 1 ||\n"
        "                                          // Hay un movimiento de las reglas sin confirmar (dura menos de 1 s).\n"
        "                                          imgFantasma_3.Visible,\n",
    ))

    # 16) 'Deshacer' de los cambios hechos con los controles que ya existían.
    instrumentar(cambios, 36)

    # 17) Temporizador de 500 ms (nivel de pantalla).
    cambios.append(("      - Label10:\n", sangrar(control("tmrMover_3", "Timer@2.1.0", {
        "AutoPause": "true",
        "AutoStart": "false",
        "Duration": "500",
        "OnTimerEnd": TEMPORIZADOR_FIN,
        "Repeat": "true",
        "Start": "// Solo corre mientras se usan las reglas.\nsldRegX_3.Visible && (gblMovArrastre || imgFantasma_3.Visible)",
        "Visible": "false",
    }), 6) + "      - Label10:\n"))

    # 18) Tamaño del símbolo: flechas y casilla en vez del deslizador.
    ini = t.index("                        - lblSimTam_3:\n")
    fin = t.index("                        - lblRotacion_3:\n", ini)
    cambios.append((t[ini:fin], sangrar(tamano_simbolo(), 24)))

    # 19) Sección Leyenda: las esquinas y los tamaños se aplican también a la leyenda que ya existe (y se
    #     resaltan según cómo está), y dos botones eligen la leyenda para moverla o cambiar su tamaño.
    color, relleno = colores_resaltado(EN_ESQUINA)
    cambios.append((
        "                                    Color: =If(gblLeyEsquina = ThisItem.Cod, RGBA(255, 255, 255, 1), RGBA(0, 62, 108, 1))\n"
        "                                    Fill: =If(gblLeyEsquina = ThisItem.Cod, RGBA(0, 62, 108, 1), RGBA(255, 255, 255, 1))\n"
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    Height: =30\n"
        "                                    OnSelect: =Set(gblLeyEsquina, ThisItem.Cod)\n",
        ed.propiedad_formula("Color", color, 36) + ed.propiedad_formula("Fill", relleno, 36) +
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    Height: =30\n"
        + ed.propiedad_formula("OnSelect", ESQUINA_ONSELECT, 36),
    ))
    color, relleno = colores_resaltado(EN_TAMANO)
    cambios.append((
        "                                    Color: =If(gblLeyTam = ThisItem.Px, RGBA(255, 255, 255, 1), RGBA(0, 62, 108, 1))\n"
        "                                    Fill: =If(gblLeyTam = ThisItem.Px, RGBA(0, 62, 108, 1), RGBA(255, 255, 255, 1))\n"
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    Height: =30\n"
        "                                    OnSelect: =Set(gblLeyTam, ThisItem.Px)\n",
        ed.propiedad_formula("Color", color, 36) + ed.propiedad_formula("Fill", relleno, 36) +
        "                                    Font: =Font.'Segoe UI'\n"
        "                                    Height: =30\n"
        + ed.propiedad_formula("OnSelect", TAMANO_LEY_ONSELECT, 36),
    ))
    cambios.append(("                        - lblRejilla_3:\n",
                    sangrar(acciones_leyenda(), 24) + "                        - lblRejilla_3:\n"))

    t = u.reemplazar(t, cambios, PANTALLA)
    # 20) Lo que el usuario cambió en Studio al editor del 27/10 (mañana), como se hizo entonces: el resultado es,
    #     byte a byte, el editor entregado el 27/10 por la tarde (borradores_v3).
    t, aplicados = ajustes_del_usuario(t, *ENTREGAS[0], solo_valores=True)
    if t != open(ENTREGAS[1][0], encoding="utf-8").read():
        raise SystemExit("El generador ya no reproduce el editor entregado el 27/10 (borradores_v3)")
    # 21) 28/10: nunca se guarda con el nombre de un archivo que ya existe en la carpeta de destino.
    t = nombre_unico(t)
    # 22) Lo que el usuario cambió en Studio al editor del 27/10 por la tarde (pegado y publicado el 28/10).
    t, mas = ajustes_del_usuario(t, *ENTREGAS[1])
    if t != open(ENTREGAS[2][0], encoding="utf-8").read():
        raise SystemExit("El generador ya no reproduce el editor entregado el 28/10 (borradores_v4)")
    # 23) 28/10 (tarde): el archivo guarda sus formas y al volver a editarlo se recuperan como objetos.
    t = formas_en_archivo(t)
    # 24) Lo que el usuario cambió en Studio al editor del 28/10 (mañana).
    t, mas2 = ajustes_del_usuario(t, *ENTREGAS[2])
    if t != open(ENTREGAS[3][0], encoding="utf-8").read():
        raise SystemExit("El generador ya no reproduce el editor entregado el 28/10 por la tarde (borradores_v5)")
    # 25) 28/10 (2.ª): todo lo dibujado se vuelve a editar, papelera, una sola leyenda y la cámara PTZ.
    t = todo_editable(t)
    # 26) Lo que el usuario cambió en Studio al editor del 28/10 por la tarde.
    t, mas3 = ajustes_del_usuario(t, *ENTREGAS[3])
    if t != open(ENTREGAS[4][0], encoding="utf-8").read():
        raise SystemExit("El generador ya no reproduce el editor entregado el 28/10 (2.ª, borradores_v6)")
    # 27) 28/10 (3.ª): el lienzo se monta apenas llega el archivo (no a los 4 s) y vuelven también los objetos de un
    #     SVG anterior guardado desde el 28/10 que haya quedado de fondo.
    t = abrir_al_llegar(t)
    # 28) Lo que el usuario cambió en Studio al editor del 28/10 (2.ª).
    t, mas4 = ajustes_del_usuario(t, *ENTREGAS[4])
    if t != open(ENTREGAS[5][0], encoding="utf-8").read():
        raise SystemExit("El generador ya no reproduce el editor entregado el 28/10 (3.ª, borradores_v7)")
    # 29) 28/10 (4.ª): la corrección de un archivo rechazado se guarda encima de él, con su mismo nombre.
    t = corregir_rechazado(t)
    # 30) Lo que el usuario cambió en Studio al editor del 28/10 (3.ª).
    t, mas5 = ajustes_del_usuario(t, *ENTREGAS[5])
    for a in aplicados + mas + mas2 + mas3 + mas4 + mas5:
        print("  ajuste del usuario conservado:", a)
    return t


# ---------------------------------------------------------------- validación

PREFIJOS = r"(btn|lbl|sld|img|gal|shp|tmr|ctn|txt|ico|rect|pen|cmb|scr|src)"


def referencias_a_controles(doc):
    """Identificadores con forma de nombre de control usados en las fórmulas."""
    usados = set()
    for c, p, v in u.formulas(doc):
        if not isinstance(v, str):
            continue
        limpio = u.quitar_comentarios_y_cadenas(v[1:])
        for m in re.finditer(r"(?<![A-Za-z0-9_.'])([A-Za-z_][A-Za-z0-9_]*)", limpio):
            n = m.group(1)
            if re.match(PREFIJOS + r"[A-Z]", n) or re.search(r"_(\d+|mv\d*)$", n):
                usados.add(n)
    return usados


def variables(docs):
    """Variables globales asignadas con Set( en las fórmulas (ya interpretadas) de los documentos."""
    return set(m.group(1) for d in docs for _, _, v in u.formulas(d) if isinstance(v, str)
               for m in re.finditer(r"\bSet\(\s*([A-Za-z_][A-Za-z0-9_]*)", v))


def cargar_app_pa(ruta):
    """App.pa.yaml tiene 'App:' en la raíz: se presenta como una pantalla para reutilizar u.formulas."""
    d = u.cargar(open(ruta, encoding="utf-8").read())
    return {"Screens": {"App": d["App"]}}


def validar_todo(t):
    doc, ctr, prob = u.validar(t, PANTALLA)
    prob += u.validar_esquema(doc)
    propios = {n for n, _, _ in ctr}
    otros = [u.cargar(open(f"{APP_ACTUAL}/{p}.pa.yaml", encoding="utf-8").read()) for p in OTRAS_PANTALLAS]
    todos = set(propios)
    for p, d in zip(OTRAS_PANTALLAS, otros):
        nombres = {n for n, _, _ in u.controles(d)}
        for n in sorted(propios & nombres):
            prob.append(f"Nombre repetido con {p}: {n}")
        todos |= nombres
    for n in CONTROLES_NUEVOS:
        if n not in propios:
            prob.append(f"Falta el control nuevo {n}")
    asignadas = variables([doc, cargar_app_pa(f"{APP_ACTUAL}/App.pa.yaml")] + otros)
    for n in sorted(referencias_a_controles(doc) - todos - asignadas):
        prob.append(f"Referencia a un control que no existe: {n}")
    for viejo in ("scrEditorImagenMover", "btnAbrirMover_3", "_mv", "sldSimTam_3"):
        if viejo in t:
            prob.append(f"Quedó una referencia a {viejo}")
    # Variables gbl* que se leen y nadie asigna (en esta pantalla, en las otras o en App.OnStart).
    leidas = set()
    for c, p, v in u.formulas(doc):
        if isinstance(v, str):
            leidas |= set(re.findall(r"\b(gbl[A-Za-z0-9_]+)", u.quitar_comentarios_y_cadenas(v[1:])))
    for n in sorted(leidas - asignadas):
        prob.append(f"Variable que se lee y nunca se asigna: {n}")
    # Todo envío a OPPSpdf revisa antes que el nombre no exista en la carpeta y que no haya otro envío en curso.
    envios = [(c, p, v) for c, p, v in u.formulas(doc) if isinstance(v, str) and "OPPSpdf.Run(" in v]
    if len(envios) != 3:
        prob.append(f"Se esperaban 3 botones que envían a OPPSpdf y hay {len(envios)}")
    for c, p, v in envios:
        for clave in ("Refresh(OPPSrepositorio)", "ProyID.Id = varProyIDeditado", "Lower('Full Path')",
                      "!gblGuardando", "Set(gblGuardando, false)"):
            if clave not in v:
                prob.append(f"{c}.{p} envía a OPPSpdf sin revisar antes: {clave}")
        if c != "btnConfEnviar_3" and "Set(varEdición, false)" not in v:
            prob.append(f"{c}.{p} no desbloquea el nombre (varEdición)")
        # 28/10 (4.ª): la corrección de un archivo rechazado va encima de él, con su nombre, sin pedir otro.
        if c != "btnConfEnviar_3" and not (
                "rechazo: varEditarRechazado = true && varEdición = true" in v and "Lower(varRutaReemplazo)" in v
                and "If(!rechazo, Set(varEdición, false))" in v and re.search(r"repetido: If\(\s*!rechazo,", v)
                and NOMBRE_RECHAZO in v and v.count("Set(varEditarRechazado,false)") == 1
                and v.index("OPPSpdf.Run(") < v.index("Set(varEditarRechazado,false)")):
            prob.append(f"{c}.{p} no guarda encima del archivo rechazado")
    # Las ayudas de pantalla ya no deben ir en el archivo (lblSvg_3).
    svg = next(v for c, p, v in u.formulas(doc) if c == "lblSvg_3" and p == "Text")
    # El archivo lleva sus formas entre las marcas (y su copia) y Timer3 las recupera.
    if not (svg.count(f'"{MARCA_INI}"') == 1 and svg.count(f'"</metadata>{MARCA_FIN}"') == 1 and
            svg.index(MARCA_INI) < svg.index("colFormas,") < svg.index("LEYENDA") < svg.index(MARCA_FIN)):
        prob.append("lblSvg_3 no deja las formas entre las marcas opps-formas")
    # 28/10 (3.ª): el lienzo se monta en OnTimerStart, después de la descarga (OnTimerEnd ya no existe).
    if any(c == "Timer3" and p == "OnTimerEnd" for c, p, v in u.formulas(doc)):
        prob.append("Timer3 todavía tiene OnTimerEnd (el lienzo debe montarse en OnTimerStart, tras la descarga)")
    ini_timer = next(v for c, p, v in u.formulas(doc) if c == "Timer3" and p == "OnTimerStart")
    if not (MONTAJE.strip() in ini_timer and
            ini_timer.index("OPPSgetImg.Run(") < ini_timer.index(MONTAJE.strip()) < ini_timer.index("Clear(colRecup)")):
        prob.append("Timer3.OnTimerStart no monta el lienzo a continuación de la descarga")
    fin_timer = ini_timer[ini_timer.index(MONTAJE.strip()):]
    for clave in ("ParseJSON(", "Collect(\n", "Set(gblLienzoW, w0)", MARCA_FIN, "colRecup", "Mid(ie, j2 + 9",
                  "Collect(colRecup, filas1)", "MatchAll(T2, "):
        if clave not in fin_timer:
            prob.append(f"Timer3 no recupera las formas: falta {clave!r}")
    if fin_timer.index("gblRecupera") > fin_timer.index("gblLienzoW\n"):
        prob.append("Timer3 fija el lienzo antes de leer las formas anteriores")
    # 28/10 (2.ª): la tinta del lápiz es una forma; la cámara PTZ es un círculo rojo; papelera.
    if re.search(r"(?<!Clear)Collect\(\s*colTrazos", t):
        prob.append("Queda una captura del lápiz que va a colTrazos (debe ser una forma 'trazo')")
    if re.search(r'"camaraI",\n *"<polygon', t) or 'Col: "#00eeff"' in t:
        prob.append("La cámara PTZ sigue siendo un triángulo celeste")
    if "<image id='opps-t" not in svg or "\"trazo\",\n" not in svg or "idf: ThisRecord.Id" not in svg:
        prob.append("lblSvg_3 no dibuja los trazos del lápiz guardados como formas")
    for ayuda in ("gblHayP1", "gblVerRejilla", "gblP1X"):
        if ayuda in u.quitar_comentarios_y_cadenas(svg):
            prob.append(f"lblSvg_3 todavía usa {ayuda} (ayuda de pantalla en el archivo)")
    return doc, ctr, prob


if __name__ == "__main__":
    salida = sys.argv[1]
    t = construir()
    doc, ctr, prob = validar_todo(t)
    open(salida, "w", encoding="utf-8", newline="\n").write(t)
    import verificar_pfx
    import verificar_tipos
    codigo, texto = verificar_pfx.revisar([salida])
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{salida}: {len(ctr)} controles, {len(prob)} problemas")
    for p in prob:
        print("  -", p)
    print("Sintaxis Power Fx:", texto.strip().splitlines()[-1])
    if codigo:
        print(texto)
    codigo_t, texto_t = verificar_tipos.revisar(salida)
    print("Nombres y tipos Power Fx:\n" + texto_t)
