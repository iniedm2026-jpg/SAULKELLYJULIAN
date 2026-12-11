# -*- coding: utf-8 -*-
"""PP-12 (26/11/2026): símbolos estándar del editor (imagen «símbolos y sus divisiones para su visualización.png»).

Cada símbolo es una plantilla SVG en un cuadro de 100 x 100 unidades con centro en 0,0 (el cuerpo ocupa el cuadro; las
letras C, B, F, M, E, W, V, G y DR van por fuera, como en la imagen). En el editor se dibuja dos veces, en blanco y negro
y sin colores:
  1) contorno blanco (halo) más grueso, para que el símbolo no se confunda con las líneas negras del plano;
  2) el dibujo en negro sobre fondo blanco.
Marcas dentro de la plantilla:
  {k} = tinta (negro en el dibujo, blanco en el halo)   {n} = grosor de los detalles interiores
  {t} = contorno de las letras (0 en el dibujo, ancho del halo en el halo)
Grosores: contorno exterior de 1 px nítido desde 12,5 px (8 % del tamaño en los más chicos) y 4 % en los grandes; detalles
interiores al 5 % en los chicos, para que al acercar no se empasten. El cuadro se alinea a píxeles enteros y el contorno
queda dentro de él.

Código que se guarda en colFormas.Tipo: "s|e:<clave>||#000000|e". Empieza con "s|", así que el editor lo trata como
cualquier símbolo (colocar, mover, tamaño, deshacer, leyenda, guardar y volver a editar).
"""

CATEGORIAS = ["Control de acceso", "Alarma", "Video"]


def L(x, y, txt, fs):
    return f"<text x='{x}' y='{y}' font-size='{fs}'>{txt}</text>"


def letras(*ls):
    return "<g fill='{k}' stroke-width='{t}'>" + "".join(ls) + "</g>"


CUADRO = "<rect x='-50' y='-50' width='100' height='100'/>"
ROMBO = "<path d='M0-50L50 0 0 50-50 0Z'/>"
ROMBO_ARRIBA = ROMBO + "<path d='M0-50L50 0H-50Z' fill='{k}'/>"
CAMARA = "<rect x='-50' y='-20' width='66' height='40' rx='7'/><path d='M16 0L50-20V20Z'/>"

# (clave, categoría, nombre en la leyenda, gira con el deslizador de rotación, plantilla)
# El contorno exterior usa el grosor del grupo; los detalles interiores llevan stroke-width='{n}'.
SIMBOLOS = [
    # ---------------------------------------------------------------- Control de acceso
    ("lectorTarjeta", "Control de acceso", "Lector de tarjeta", False,
     CUADRO + "<path d='M-38 0H40' fill='none' stroke-width='{n}'/>" + letras(L(72, -31, "C", 32), L(72, 72, "B", 32))),
    ("lectorBio", "Control de acceso", "Lector biométrico", False,
     CUADRO + "<path d='M-39 2H-30L-15 27 14-24 29 2H38' fill='none' stroke-width='{n}'/>"
     + letras(L(72, -31, "C", 32), L(72, 72, "F", 32))),
    ("cerradura", "Control de acceso", "Cerradura electrónica", False,
     CUADRO + "<g stroke-width='{n}'><path d='M39-36H-27Q-34-36-34-29V32Q-34 39-27 39H39' fill='none'/>"
     "<ellipse cx='-23' cy='-19' rx='11' ry='5'/><ellipse cx='-23' cy='0' rx='11' ry='5'/>"
     "<ellipse cx='-23' cy='19' rx='11' ry='5'/></g>" + letras(L(72, -31, "C", 32), L(74, 72, "M", 32))),
    ("pulsador", "Control de acceso", "Pulsador", False,
     CUADRO + "<circle r='25' fill='{k}' stroke-width='{n}'/>"),
    ("estrobo", "Control de acceso", "Luz estroboscópica", False,
     "<path d='M0-25V-50M0 25V50M-25 0H-50M25 0H50M18-18L34-34M-18-18L-34-34M18 18L34 34M-18 18L-34 34' fill='none'/>"
     "<circle r='23'/>"),
    ("torniquete", "Control de acceso", "Torniquete", False,
     "<path d='M-26-43A50 50 0 0 0-26 43M25-44A50 50 0 0 1 25 44M11-48L0 2-48 14M0 2L33 35' fill='none'/>"),
    ("camIntercom", "Control de acceso", "Cámara con intercomunicador", False,
     "<rect x='-40' y='-50' width='80' height='100'/><g stroke-width='{n}'><rect x='-32' y='-39' width='50' height='31'/>"
     "<rect x='18' y='-33' width='15' height='17'/><rect x='-21' y='-1' width='42' height='43'/><circle cy='21' r='15'/>"
     "<path d='M-6 7V35M6 7V35M-14 15H14M-14 27H14' fill='none'/></g>"),
    ("barrera", "Control de acceso", "Barrera vehicular", True,
     "<rect x='-50' y='-18' width='45' height='43'/><rect x='-28' y='-25' width='78' height='7'/>"),
    ("lazoVehicular", "Control de acceso", "Detector de lazo vehicular", True,
     "<path d='M-50-33H50V34H-39V-23H-50'/><path d='M-6 37V-23H-11L0-37 11-23H6V37Z'/>"),
    ("dispSalida", "Control de acceso", "Dispositivo de salida", False,
     "<rect x='-37' y='-13' width='87' height='26'/><rect x='-50' y='-4' width='87' height='8' stroke-width='{n}'/>"
     + letras(L(59, 27, "E", 22))),
    # ---------------------------------------------------------------- Alarma
    ("contactoVentana", "Alarma", "Sensor de contacto de ventana", False, ROMBO_ARRIBA + letras(L(56, 58, "W", 26))),
    ("vibracion", "Alarma", "Sensor de vibración / impacto", False, ROMBO_ARRIBA + letras(L(54, 58, "V", 26))),
    ("roturaVidrio", "Alarma", "Detector de rotura de vidrio", False, ROMBO_ARRIBA + letras(L(55, 58, "G", 26))),
    ("contactoPuerta", "Alarma", "Sensor de contacto de puerta", False, ROMBO_ARRIBA + letras(L(62, 58, "DR", 26))),
    ("sirena", "Alarma", "Sirena / bocina", True,
     "<path d='M-50-9H-41L3-30V30L-41 9H-50Z'/>"
     "<path d='M8-14Q20 0 8 14M22-23Q44 0 22 23M36-30Q64 0 36 30' fill='none'/>"),
    ("dualTec", "Alarma", "Dispositivo de tecnología dual", False, ROMBO + "<path d='M0-50L50 0 0 50Z' fill='{k}'/>"),
    ("contactoSuperficie", "Alarma", "Contacto de superficie", False, ROMBO_ARRIBA),
    ("teclado", "Alarma", "Teclado de alarma", False,
     CUADRO + "<path d='M-17-50V50M17-50V50M-50-17H50M-50 17H50' fill='none' stroke-width='{n}'/>" + letras(L(72, -31, "C", 32))),
    ("panico", "Alarma", "Botón de pánico", False,
     "<circle r='50'/><g fill='{k}' stroke-width='{n}'><path d='M-6-33H6L3 13H-3Z'/><circle cy='27' r='6'/></g>"),
    ("infrarrojo", "Alarma", "Detector infrarrojo", True,
     "<g stroke-width='{n}'><path d='M-21 11V-45Q-21-50-16-50H16Q21-50 21-45V11'/><rect x='-15' y='-40' width='30' height='26'/>"
     "<path d='M0-29L-41 50H-31ZM0-29L-24 50H-14ZM0-29L-4 50H4ZM0-29L13 50H22ZM0-29L32 50H41Z'/>"
     "<path d='M0-29L-7-13H7Z' fill='{k}'/></g>"),
    # ---------------------------------------------------------------- Video
    ("cctv", "Video", "Cámara CCTV", True, CAMARA),
    ("ptz", "Video", "Cámara PTZ", False,
     "<circle r='50'/><g stroke-width='{n}'><rect x='-40' y='-16' width='52' height='32' rx='5.5'/>"
     "<path d='M12 0L39-16V16Z'/></g>"),
]

GIRAN = [c for c, _, _, g, _ in SIMBOLOS if g]


def codigo(clave):
    return f"s|e:{clave}||#000000|e"


# --------------------------------------------------------------------------------------------------------------------
# Dibujo (mismo cálculo que la expresión Power Fx de estandar_pfx): para las pruebas en Python.
# --------------------------------------------------------------------------------------------------------------------
def _q(v, patron):
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(repr(v)).quantize(Decimal(patron), rounding=ROUND_HALF_UP))


def f1(v):
    # Text(v, "0.0", "en-US") de Power Fx (redondeo lejos de cero).
    return _q(v, "0.1")


def f4(v):
    return _q(v, "0.0001")


def rnd(v):
    return int(_q(v, "1"))


def dibujar(d, x, y, s, sh, rot=0, op="1"):
    m = min(s, sh)
    p = max(min(1, m * 8 / 100), rnd(m / 25))    # contorno en px: 1 px nítido desde 12,5 px (8 % en los chicos), 4 % en los grandes
    pn = max(min(1, m * 5 / 100), rnd(m / 25))   # detalles interiores: 5 % en los chicos (no se empastan al acercar)
    q = 100 / (m - p)                            # unidades de la plantilla por px: el contorno queda dentro del cuadro
    w, n = p * q, pn * q
    u = 2 * max(min(1, m / 4), m * 3 / 100) * q  # halo blanco: 1 px por lado (s/4 en los más chicos), 3 % en los grandes
    cx = rnd(x - s / 2) + s / 2
    cy = rnd(y - sh / 2) + sh / 2
    g = (f"<g transform='translate({f1(cx)},{f1(cy)}) rotate({rot}) scale({f4((s - p) / 100)},{f4((sh - p) / 100)})' "
         f"stroke-linejoin='round' stroke-linecap='round' font-family='Segoe UI, Arial, sans-serif' text-anchor='middle'"
         + ("" if op == "1" else f" opacity='{op}'") + ">")
    halo = d.replace("{k}", "#FFFFFF").replace("{t}", f1(u)).replace("{n}", f1(n + u))
    tinta = d.replace("{k}", "#000000").replace("{t}", "0").replace("{n}", f1(n))
    return (g + f"<g fill='#FFFFFF' stroke='#FFFFFF' stroke-width='{f1(w + u)}'>" + halo + "</g>"
            + f"<g fill='#FFFFFF' stroke='#000000' stroke-width='{f1(w)}'>" + tinta + "</g></g>")
