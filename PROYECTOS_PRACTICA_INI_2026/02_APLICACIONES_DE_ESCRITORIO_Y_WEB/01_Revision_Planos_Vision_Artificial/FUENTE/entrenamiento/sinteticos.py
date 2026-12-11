"""Símbolos sintéticos para entrenar el detector.

Dibuja globos, marcos de tolerancia geométrica, símbolos de dato, símbolos de soldadura y símbolos de proyección
(tercer y primer ángulo) con tamaños, grosores de línea y tipografías variadas (Arial, ISOCPEUR, RomanS, Simplex,
fuentes de trazo Hershey y AIGDT). También dibuja distractores que no se etiquetan: cotas básicas en recuadro,
triángulos de revisión, marcas de centro, hexágonos y círculos con texto.

Símbolo de proyección: la vista lateral (círculos) se dibuja junto al extremo angosto del cono en tercer ángulo y junto
al extremo ancho en primer ángulo. En la forma habitual el extremo angosto queda a la izquierda: tercer ángulo = círculos
a la izquierda, como en los cajetines de los Anexos 32 y 33 de la Guía ACP; primer ángulo = círculos a la derecha.

Convención de imagen: tinta = 255 sobre fondo 0. Medidas en mm; y hacia abajo.
"""
import math
import os
import re
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CLASES = ["globo", "marco_gdt", "simbolo_dato", "soldadura", "proyeccion_tercer", "proyeccion_primer"]
CARPETA_FUENTES = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
FUENTES_TTF = ["arial.ttf", "ARIALN.TTF", "isocpeur.ttf", "isocp___.ttf", "romans__.ttf", "simplex_.ttf", "isoct___.ttf",
               "tahoma.ttf", "GOTHIC.TTF", "verdana.ttf", "calibri.ttf"]
FUENTES_HERSHEY = [cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_PLAIN, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX_SMALL]
AIGDT = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "RevisionPlanos" / "fuentes" / "AIGDT_unicode.ttf"
SIMBOLOS_GDT = {"posicion": "⌖", "planitud": "⏥", "perpendicularidad": "⊥", "paralelismo": "∥", "concentricidad": "◎",
                "circularidad": "○", "cilindricidad": "⌭", "perfil_linea": "⌒", "perfil_superficie": "⌓",
                "angularidad": "∠", "simetria": "⌯", "cabeceo": "↗", "cabeceo_total": "⌰", "rectitud": "⏤"}
SS = 2  # sobremuestreo del dibujo


def fuentes_disponibles():
    return [f for f in FUENTES_TTF if (CARPETA_FUENTES / f).exists()] + [f"hershey:{h}" for h in FUENTES_HERSHEY]


@lru_cache(maxsize=256)
def _ttf(nombre, tam):
    ruta = AIGDT if nombre == "aigdt" else CARPETA_FUENTES / nombre
    return ImageFont.truetype(str(ruta), tam)


@lru_cache(maxsize=64)
def _relacion_mayusculas(nombre):
    f = _ttf(nombre, 200)
    l, t, r, b = f.getbbox("H", anchor="ls")
    return max(1, -t) / 200


class Lienzo:
    def __init__(self, ancho_mm, alto_mm, px_mm):
        self.px_mm = px_mm
        self.k = px_mm * SS
        self.img = np.zeros((int(alto_mm * self.k) + 2, int(ancho_mm * self.k) + 2), np.uint8)

    def _p(self, x, y):
        return int(round(x * self.k * 16)), int(round(y * self.k * 16))

    def _g(self, w):
        return max(1, int(round(w * self.k)))

    def linea(self, a, b, w):
        cv2.line(self.img, self._p(*a), self._p(*b), 255, self._g(w), cv2.LINE_AA, shift=4)

    def polilinea(self, pts, w, cerrada=False):
        cv2.polylines(self.img, [np.array([self._p(*q) for q in pts], np.int32)], cerrada, 255, self._g(w), cv2.LINE_AA, shift=4)

    def relleno(self, pts):
        cv2.fillPoly(self.img, [np.array([self._p(*q) for q in pts], np.int32)], 255, cv2.LINE_AA, shift=4)

    def circulo(self, c, r, w, relleno=False):
        cv2.circle(self.img, self._p(*c), int(round(r * self.k * 16)), 255, -1 if relleno else self._g(w), cv2.LINE_AA, shift=4)

    def discontinua(self, a, b, w, patron=(6, 1.5, 1, 1.5)):
        """Línea de trazos (por omisión trazo-punto, como un eje)."""
        largo = math.dist(a, b)
        if largo <= 0:
            return
        ux, uy = (b[0] - a[0]) / largo, (b[1] - a[1]) / largo
        s, i = 0.0, 0
        while s < largo:
            d = patron[i % len(patron)]
            if i % 2 == 0:
                e = min(largo, s + d)
                self.linea((a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e), w)
            s += d
            i += 1

    def ancho_texto(self, s, alto, fuente):
        if fuente.startswith("hershey:"):
            h = int(fuente.split(":")[1])
            (w1, h1), _ = cv2.getTextSize(s, h, 1.0, 1)
            return w1 * alto / max(h1, 1)
        tam = max(4, int(round(alto * self.k / _relacion_mayusculas(fuente))))
        return _ttf(fuente, tam).getlength(s) / self.k

    def texto(self, s, x, y, alto, fuente, ancla="c"):
        """Escribe s con altura de mayúsculas «alto» (mm). ancla «c»: centro en (x, y); «i»: borde izquierdo en x."""
        if not s:
            return None
        ancho = self.ancho_texto(s, alto, fuente)
        x0 = x - ancho / 2 if ancla == "c" else x
        if fuente.startswith("hershey:"):
            h = int(fuente.split(":")[1])
            (w1, h1), _ = cv2.getTextSize(s, h, 1.0, 1)
            escala = alto * self.k / max(h1, 1)
            grosor = max(1, int(round(escala * 1.4)))
            cv2.putText(self.img, s, (int(x0 * self.k), int((y + alto / 2) * self.k)), h, escala, 255, grosor, cv2.LINE_AA)
            return x0, y - alto / 2, x0 + ancho, y + alto / 2
        tam = max(4, int(round(alto * self.k / _relacion_mayusculas(fuente))))
        f = _ttf(fuente, tam)
        l, t, r, b = f.getbbox(s, anchor="ls")
        if r - l <= 0 or b - t <= 0:
            return None
        capa = Image.new("L", (r - l + 4, b - t + 4), 0)
        ImageDraw.Draw(capa).text((2 - l, 2 - t), s, font=f, fill=255, anchor="ls")
        ox = int(round(x0 * self.k)) + l - 2
        oy = int(round((y + alto / 2) * self.k)) + t - 2
        self._pegar(np.asarray(capa), ox, oy)
        return x0, y - alto / 2, x0 + ancho, y + alto / 2

    def _pegar(self, parche, ox, oy):
        H, W = self.img.shape
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(W, ox + parche.shape[1]), min(H, oy + parche.shape[0])
        if x1 <= x0 or y1 <= y0:
            return
        zona = self.img[y0:y1, x0:x1]
        np.maximum(zona, parche[y0 - oy:y1 - oy, x0 - ox:x1 - ox], out=zona)

    def final(self, cajas_mm, margen_mm=1.5):
        """Recorta al contenido y reduce el sobremuestreo. cajas_mm: [(clase, caja en mm)].
        Devuelve (imagen, [(clase, caja en px de la imagen)])."""
        ys, xs = np.nonzero(self.img)
        if len(xs) == 0:
            return None, []
        m = int(margen_mm * self.k)
        x0, y0 = max(0, xs.min() - m), max(0, ys.min() - m)
        x1, y1 = min(self.img.shape[1], xs.max() + m), min(self.img.shape[0], ys.max() + m)
        rec = self.img[y0:y1, x0:x1]
        salida = cv2.resize(rec, (max(1, rec.shape[1] // SS), max(1, rec.shape[0] // SS)), interpolation=cv2.INTER_AREA)
        cajas = [(clase, ((cx0 * self.k - x0) / SS, (cy0 * self.k - y0) / SS, (cx1 * self.k - x0) / SS, (cy1 * self.k - y0) / SS))
                 for clase, (cx0, cy0, cx1, cy1) in cajas_mm]
        return salida, cajas


# ------------------------------------------------------------------ piezas comunes
def _flecha(lz, punta, desde, largo, ancho, w, rng, tipo=None):
    tipo = tipo or rng.choice(["llena", "llena", "abierta", "punto"])
    d = math.dist(punta, desde) or 1
    ux, uy = (desde[0] - punta[0]) / d, (desde[1] - punta[1]) / d
    base = (punta[0] + ux * largo, punta[1] + uy * largo)
    a = (base[0] - uy * ancho / 2, base[1] + ux * ancho / 2)
    b = (base[0] + uy * ancho / 2, base[1] - ux * ancho / 2)
    if tipo == "llena":
        lz.relleno([punta, a, b])
    elif tipo == "abierta":
        lz.polilinea([a, punta, b], w)
    else:
        lz.circulo(punta, ancho * 0.35, w, relleno=True)


def _guia(lz, origen, rng, w, largo=None, angulo=None):
    """Línea guía desde un símbolo hasta un punto, con flecha o punto al final."""
    largo = largo or rng.uniform(6, 35)
    angulo = rng.uniform(0, 2 * math.pi) if angulo is None else angulo
    fin = (origen[0] + largo * math.cos(angulo), origen[1] + largo * math.sin(angulo))
    if rng.random() < 0.3:  # guía con quiebre
        medio = (origen[0] + largo * 0.4 * math.cos(angulo), origen[1])
        lz.polilinea([origen, medio, fin], w)
        desde = medio
    else:
        lz.linea(origen, fin, w)
        desde = origen
    _flecha(lz, fin, desde, rng.uniform(2.2, 3.5), rng.uniform(0.8, 1.3), w, rng)


def glifo_gdt(lz, tipo, cx, cy, s, w, rng):
    """Símbolo de característica geométrica dibujado con líneas (tamaño s mm)."""
    h = s / 2
    if tipo == "posicion":
        lz.circulo((cx, cy), h * 0.62, w)
        lz.linea((cx - h, cy), (cx + h, cy), w)
        lz.linea((cx, cy - h), (cx, cy + h), w)
    elif tipo == "planitud":
        lz.polilinea([(cx - h, cy + h * 0.45), (cx - h * 0.4, cy - h * 0.45), (cx + h, cy - h * 0.45), (cx + h * 0.4, cy + h * 0.45)], w, True)
    elif tipo == "perpendicularidad":
        lz.linea((cx - h, cy + h * 0.8), (cx + h, cy + h * 0.8), w)
        lz.linea((cx, cy + h * 0.8), (cx, cy - h * 0.8), w)
    elif tipo == "paralelismo":
        lz.linea((cx - h * 0.7, cy + h * 0.8), (cx - h * 0.1, cy - h * 0.8), w)
        lz.linea((cx + h * 0.1, cy + h * 0.8), (cx + h * 0.7, cy - h * 0.8), w)
    elif tipo == "concentricidad":
        lz.circulo((cx, cy), h * 0.8, w)
        lz.circulo((cx, cy), h * 0.4, w)
    elif tipo == "circularidad":
        lz.circulo((cx, cy), h * 0.7, w)
    elif tipo == "cilindricidad":
        lz.circulo((cx, cy), h * 0.55, w)
        lz.linea((cx - h * 0.55, cy + h * 0.8), (cx + h * 0.1, cy - h * 0.8), w)
        lz.linea((cx - h * 0.1, cy + h * 0.8), (cx + h * 0.55, cy - h * 0.8), w)
    elif tipo in ("perfil_linea", "perfil_superficie"):
        pts = [(cx + h * 0.8 * math.cos(a), cy + h * 0.3 - h * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, 16)]
        if tipo == "perfil_superficie":
            pts.append(pts[0])
        lz.polilinea(pts, w)
    elif tipo == "angularidad":
        lz.linea((cx - h, cy + h * 0.7), (cx + h, cy + h * 0.7), w)
        lz.linea((cx - h, cy + h * 0.7), (cx + h * 0.7, cy - h * 0.7), w)
    elif tipo == "simetria":
        lz.linea((cx - h * 0.9, cy), (cx + h * 0.9, cy), w)
        lz.linea((cx - h * 0.55, cy - h * 0.5), (cx + h * 0.55, cy - h * 0.5), w)
        lz.linea((cx - h * 0.55, cy + h * 0.5), (cx + h * 0.55, cy + h * 0.5), w)
    elif tipo in ("cabeceo", "cabeceo_total"):
        lz.linea((cx - h * 0.5, cy + h * 0.8), (cx + h * 0.5, cy - h * 0.6), w)
        _flecha(lz, (cx + h * 0.55, cy - h * 0.7), (cx - h * 0.5, cy + h * 0.8), h * 0.6, h * 0.5, w, rng, "llena")
        if tipo == "cabeceo_total":
            lz.linea((cx - h * 0.5, cy + h * 0.8), (cx + h * 0.5, cy + h * 0.8), w)
    else:  # rectitud
        lz.linea((cx - h, cy), (cx + h, cy), w)


def _texto_gdt(lz, s, x, y, alto, fuente, fuente_simbolos):
    """Texto con símbolos (⌀, Ⓜ) desde el borde izquierdo x: con AIGDT si está disponible; si no, los símbolos se
    dibujan con líneas (círculo con barra; letra dentro de un círculo)."""
    if fuente_simbolos == "aigdt":
        return lz.texto(s, x, y, alto, "aigdt", "i")
    w = max(0.12, alto * 0.09)
    cajas = []
    for parte in re.findall(r"⌀|[ⓂⓁⓈ]|[^⌀ⓂⓁⓈ]+", s):
        if parte == "⌀":
            r = alto * 0.42
            lz.circulo((x + r, y), r, w)
            lz.linea((x - r * 0.1, y + r * 1.25), (x + r * 2.1, y - r * 1.25), w)
            cajas.append((x, y - alto / 2, x + 2 * r, y + alto / 2))
            x += 2 * r + alto * 0.15
        elif parte in "ⓂⓁⓈ":
            r = alto * 0.62
            lz.circulo((x + r, y), r, w)
            lz.texto({"Ⓜ": "M", "Ⓛ": "L", "Ⓢ": "S"}[parte], x + r, y, alto * 0.62, fuente)
            cajas.append((x, y - r, x + 2 * r, y + r))
            x += 2 * r + alto * 0.15
        else:
            c = lz.texto(parte, x, y, alto, fuente, "i")
            if c:
                cajas.append(c)
                x = c[2] + alto * 0.1
    if not cajas:
        return None
    return min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas)


def _tolerancia(rng):
    valor = rng.choice([".001", ".002", ".005", ".010", ".015", ".020", ".030", ".060", "0.01", "0.02", "0.05", "0.1", "0.2", "0.5"])
    pre = "⌀" if rng.random() < 0.45 else ""
    mod = rng.choice(["", "", "", "Ⓜ", "Ⓛ"])
    return pre + valor + mod


# ------------------------------------------------------------------ símbolos
def globo(lz, x, y, w, rng, fuente):
    d = rng.uniform(5.5, 14)
    r = d / 2
    numero = str(rng.integers(1, 100)) + (rng.choice(list("ABCDEFG")) if rng.random() < 0.2 else "")
    lz.circulo((x, y), r, w)
    if rng.random() < 0.12:  # globo dividido: ítem arriba y cantidad abajo
        lz.linea((x - r, y), (x + r, y), w)
        lz.texto(numero, x, y - r * 0.45, r * 0.55, fuente)
        lz.texto(str(rng.integers(1, 12)), x, y + r * 0.45, r * 0.55, fuente)
    else:
        lz.texto(numero, x, y, d * rng.uniform(0.32, 0.48), fuente)
    a = rng.uniform(0, 2 * math.pi)
    _guia(lz, (x + r * math.cos(a), y + r * math.sin(a)), rng, w, angulo=a)
    return x - r, y - r, x + r, y + r


def globos_agrupados(lz, x, y, w, rng, fuente):
    """Globos que se tocan, en fila o en columna, con una sola guía (ítems que se montan juntos). Una caja por globo."""
    d = rng.uniform(5.5, 11)
    r = d / 2
    n = int(rng.integers(2, 5))
    horizontal = rng.random() < 0.75
    cajas = []
    for i in range(n):
        cx, cy = (x + i * d, y) if horizontal else (x, y + i * d)
        lz.circulo((cx, cy), r, w)
        texto = str(rng.integers(1, 40)) + (rng.choice(list("ABCDEFGHJKLMNPQR")) if rng.random() < 0.6 else "")
        lz.texto(texto, cx, cy, d * rng.uniform(0.32, 0.45), fuente)
        cajas.append((cx - r, cy - r, cx + r, cy + r))
    a = rng.uniform(0, 2 * math.pi)
    if horizontal:
        origen = (x - r, y) if math.cos(a) < 0 else (x + (n - 1) * d + r, y)
    else:
        origen = (x, y - r) if math.sin(a) < 0 else (x, y + (n - 1) * d + r)
    _guia(lz, origen, rng, w, angulo=a)
    return cajas


def marco_gdt(lz, x, y, w, rng, fuente):
    h = rng.uniform(4.2, 8.0)
    alto = h * rng.uniform(0.45, 0.62)
    simb_aigdt = AIGDT.exists() and rng.random() < 0.5
    fuente_s = "aigdt" if simb_aigdt else fuente
    filas = 2 if rng.random() < 0.15 else 1
    x0 = x
    ancho_max = 0
    renglones = []
    for fila in range(filas):
        yy = y + fila * h
        tipo = rng.choice(list(SIMBOLOS_GDT))
        cx = x0 + h / 2
        if simb_aigdt:
            lz.texto(SIMBOLOS_GDT[tipo], cx, yy + h / 2, alto * 1.05, "aigdt")
        else:
            glifo_gdt(lz, tipo, cx, yy + h / 2, h * 0.62, w, rng)
        bordes = [x0, x0 + h]
        tol = _tolerancia(rng)
        caja = _texto_gdt(lz, tol, x0 + h + h * 0.25, yy + h / 2, alto, fuente, fuente_s)
        fin = (caja[2] if caja else x0 + 2 * h) + h * 0.25
        bordes.append(fin)
        for _ in range(int(rng.choice([0, 1, 1, 2, 2, 3]))):
            letra = rng.choice(list("ABCDEFGHJKLMNP"))
            if rng.random() < 0.15:
                letra += rng.choice(["Ⓜ", "Ⓛ"])
            c = _texto_gdt(lz, letra, fin + h * 0.22, yy + h / 2, alto, fuente, fuente_s)
            fin = (c[2] if c else fin + h * 0.6) + h * 0.22
            bordes.append(fin)
        renglones.append((yy, bordes))
        ancho_max = max(ancho_max, fin - x0)
    for yy, bordes in renglones:  # los renglones de un marco compuesto comparten el ancho
        lz.polilinea([(x0, yy), (x0 + ancho_max, yy), (x0 + ancho_max, yy + h), (x0, yy + h)], w, True)
        for b in bordes[1:]:
            lz.linea((b, yy), (b, yy + h), w)
    caja = (x0, y, x0 + ancho_max, y + filas * h)
    if rng.random() < 0.5:
        lado = rng.choice([0, 1])
        origen = (caja[0], y + h / 2) if lado == 0 else (caja[2], y + h / 2)
        _guia(lz, origen, rng, w, angulo=(math.pi if lado == 0 else 0) + rng.uniform(-1.0, 1.0))
    return caja


def simbolo_dato(lz, x, y, w, rng, fuente):
    s = rng.uniform(4.2, 9)
    letra = rng.choice(list("ABCDEFGHJKLMNPRSTUVWXYZ"))
    lz.polilinea([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], w, True)
    lz.texto(letra, x + s / 2, y + s / 2, s * rng.uniform(0.5, 0.7), fuente)
    direccion = rng.choice(["abajo", "abajo", "arriba", "izq", "der"])
    largo = rng.uniform(0.8, 12)
    t = s * rng.uniform(0.45, 0.75)  # lado del triángulo
    cx, cy = x + s / 2, y + s / 2
    if direccion == "abajo":
        a, b, n = (cx, y + s), (cx, y + s + largo), (1, 0)
    elif direccion == "arriba":
        a, b, n = (cx, y), (cx, y - largo), (1, 0)
    elif direccion == "izq":
        a, b, n = (x, cy), (x - largo, cy), (0, 1)
    else:
        a, b, n = (x + s, cy), (x + s + largo, cy), (0, 1)
    lz.linea(a, b, w)
    d = math.dist(a, b) or 1
    u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
    vertice = b
    base = (b[0] + u[0] * t * 0.87, b[1] + u[1] * t * 0.87)
    tri = [vertice, (base[0] + n[0] * t / 2, base[1] + n[1] * t / 2), (base[0] - n[0] * t / 2, base[1] - n[1] * t / 2)]
    if rng.random() < 0.7:
        lz.relleno(tri)
    else:
        lz.polilinea(tri, w, True)
    if rng.random() < 0.6:  # superficie o línea de extensión donde se apoya el triángulo
        e = rng.uniform(4, 15)
        lz.linea((base[0] + n[0] * e, base[1] + n[1] * e), (base[0] - n[0] * e, base[1] - n[1] * e), w)
    return x, y, x + s, y + s


def soldadura(lz, x, y, w, rng, fuente):
    largo = rng.uniform(14, 40)
    izquierda = rng.random() < 0.5  # la flecha sale del extremo izquierdo
    x_flecha = x if izquierda else x + largo
    x_cola = x + largo if izquierda else x
    lz.linea((x, y), (x + largo, y), w)
    ang = rng.uniform(math.radians(25), math.radians(75)) * rng.choice([-1, 1])
    lf = rng.uniform(6, 20)
    sx = -1 if izquierda else 1
    punta = (x_flecha + sx * lf * math.cos(ang) * 0.6, y + lf * math.sin(ang))
    lz.linea((x_flecha, y), punta, w)
    _flecha(lz, punta, (x_flecha, y), rng.uniform(2.2, 3.5), rng.uniform(0.9, 1.4), w, rng, "llena")
    puntos = [(x, y), (x + largo, y), punta]
    alto = rng.uniform(2.2, 3.5)
    lados = rng.choice(["abajo", "arriba", "ambos"], p=[0.5, 0.3, 0.2])
    xs = x_flecha + (largo * rng.uniform(0.25, 0.45)) * (1 if izquierda else -1)
    tipo = rng.choice(["filete", "filete", "filete", "v", "bisel", "recto", "tapon"])
    for lado in (["abajo", "arriba"] if lados == "ambos" else [lados]):
        sg = 1 if lado == "abajo" else -1
        t = rng.uniform(2.5, 4.5)
        if tipo == "filete":
            pts = [(xs, y), (xs, y + sg * t), (xs + t, y)]
            lz.polilinea(pts, w)
        elif tipo == "v":
            pts = [(xs - t / 2, y + sg * t), (xs, y), (xs + t / 2, y + sg * t)]
            lz.polilinea(pts, w)
        elif tipo == "bisel":
            pts = [(xs, y + sg * t), (xs, y), (xs + t * 0.7, y + sg * t)]
            lz.polilinea([pts[0], pts[1]], w)
            lz.linea(pts[1], pts[2], w)
        elif tipo == "recto":
            pts = [(xs - t * 0.25, y), (xs - t * 0.25, y + sg * t), (xs + t * 0.25, y + sg * t), (xs + t * 0.25, y)]
            lz.linea(pts[0], pts[1], w)
            lz.linea(pts[3], pts[2], w)
        else:
            pts = [(xs - t / 2, y), (xs - t / 2, y + sg * t * 0.6), (xs + t / 2, y + sg * t * 0.6), (xs + t / 2, y)]
            lz.polilinea(pts, w)
        puntos += pts
        if rng.random() < 0.8:  # tamaño a la izquierda del símbolo
            s = rng.choice(["1/4", "3/16", "5/16", "3/8", "1/2(3/8)", "6", "8", "5"])
            ancho = lz.ancho_texto(s, alto, fuente)
            c = lz.texto(s, xs - 0.8 - ancho, y + sg * (t / 2 + 0.3), alto, fuente, "i")
            if c:
                puntos += [(c[0], c[1]), (c[2], c[3])]
        if rng.random() < 0.4:
            c = lz.texto(rng.choice(["2-6", "3-12", "50-150", "1-4", "2-8"]), xs + t + 1.2, y + sg * (t / 2 + 0.3), alto, fuente, "i")
            if c:
                puntos += [(c[0], c[1]), (c[2], c[3])]
    if rng.random() < 0.2:  # soldadura en todo el contorno
        lz.circulo((x_flecha, y), 1.2, w)
        puntos += [(x_flecha - 1.2, y - 1.2), (x_flecha + 1.2, y + 1.2)]
    if rng.random() < 0.2:  # soldadura de campo
        lz.linea((x_flecha, y), (x_flecha, y - 5), w)
        lz.relleno([(x_flecha, y - 5), (x_flecha + 3 * sx * -1, y - 4.2), (x_flecha, y - 3.4)])
        puntos += [(x_flecha, y - 5), (x_flecha - 3 * sx, y - 3.4)]
    if rng.random() < 0.55:  # cola
        sc = 1 if izquierda else -1
        a, b = (x_cola + sc * 2.5, y - 2.2), (x_cola + sc * 2.5, y + 2.2)
        lz.linea((x_cola, y), a, w)
        lz.linea((x_cola, y), b, w)
        puntos += [a, b]
        if rng.random() < 0.7:
            s = rng.choice(["TYP.", "TYP", "E7018", "SMAW", "GMAW", "E70XX", "TÍP."])
            ancho = lz.ancho_texto(s, alto, fuente)
            xt = x_cola + sc * 3.2 if izquierda else x_cola - 3.2 - ancho
            c = lz.texto(s, xt, y, alto, fuente, "i")
            if c:
                puntos += [(c[0], c[1]), (c[2], c[3])]
    xs_ = [p[0] for p in puntos]
    ys_ = [p[1] for p in puntos]
    return min(xs_), min(ys_), max(xs_), max(ys_)


def proyeccion(lz, x, y, w, rng, angulo):
    """Símbolo de proyección. angulo: «tercer» o «primer». Devuelve la caja de círculos y cono (sin ejes)."""
    D = rng.uniform(5, 14)
    d = D * rng.uniform(0.42, 0.62)
    L = D * rng.uniform(0.9, 1.4)
    g = D * rng.uniform(0.25, 0.7)
    angosto_izq = rng.random() < 0.8
    # círculos junto al extremo angosto en tercer ángulo, junto al ancho en primer ángulo
    circulos_izq = (angulo == "tercer") == angosto_izq
    if circulos_izq:
        cc = (x + D / 2, y)
        xc0 = x + D + g
    else:
        xc0 = x
        cc = (x + L + g + D / 2, y)
    x1c = xc0 + L
    h_izq, h_der = (d, D) if angosto_izq else (D, d)
    lz.polilinea([(xc0, y - h_izq / 2), (x1c, y - h_der / 2), (x1c, y + h_der / 2), (xc0, y + h_izq / 2)], w, True)
    lz.circulo(cc, D / 2, w)
    lz.circulo(cc, d / 2, w)
    x0, x1 = min(xc0, cc[0] - D / 2), max(x1c, cc[0] + D / 2)
    if rng.random() < 0.6:  # ejes (los cajetines de la ACP los dibujan)
        we = w * 0.6
        lz.discontinua((x0 - 1.5, y), (x1 + 1.5, y), we, (D * 0.5, D * 0.08, D * 0.06, D * 0.08))
        lz.discontinua((cc[0], y - D / 2 - 1.5), (cc[0], y + D / 2 + 1.5), we, (D * 0.5, D * 0.08, D * 0.06, D * 0.08))
    return x0, y - D / 2, x1, y + D / 2


# ------------------------------------------------------------------ distractores (sin etiqueta)
def distractor(lz, x, y, w, rng, fuente):
    tipo = rng.choice(["basica", "revision", "centro", "hexagono", "circulo_texto", "letra_suelta", "cuadro_numero"])
    if tipo == "basica":
        alto = rng.uniform(2.2, 4)
        c = lz.texto(rng.choice(["1.250", "2.500", "45°", "0.75", "12.0", "3X 1.125"]), x + 1, y, alto, fuente, "i")
        if c:
            lz.polilinea([(c[0] - 1, c[1] - 1), (c[2] + 1, c[1] - 1), (c[2] + 1, c[3] + 1), (c[0] - 1, c[3] + 1)], w, True)
    elif tipo == "revision":
        s = rng.uniform(5, 9)
        lz.polilinea([(x, y + s * 0.8), (x + s / 2, y - s * 0.1), (x + s, y + s * 0.8)], w, True)
        lz.texto(rng.choice(list("ABCD123")), x + s / 2, y + s * 0.45, s * 0.4, fuente)
    elif tipo == "centro":
        r = rng.uniform(3, 12)
        lz.circulo((x, y), r, w)
        lz.linea((x - 1, y), (x + 1, y), w)
        lz.linea((x, y - 1), (x, y + 1), w)
        lz.discontinua((x - r - 3, y), (x + r + 3, y), w * 0.6)
        lz.discontinua((x, y - r - 3), (x, y + r + 3), w * 0.6)
    elif tipo == "hexagono":
        r = rng.uniform(3.5, 6)
        lz.polilinea([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], w, True)
        lz.texto(str(rng.integers(1, 30)), x, y, r * 0.8, fuente)
    elif tipo == "circulo_texto":
        r = rng.uniform(1.5, 3)  # demasiado chico para globo: marcas, notas, etc.
        lz.circulo((x, y), r, w)
        lz.texto(str(rng.integers(1, 9)), x, y, r * 0.9, fuente)
    elif tipo == "letra_suelta":
        lz.texto(rng.choice(list("ABCDEFGH")), x, y, rng.uniform(4, 9), fuente)
    else:
        s = rng.uniform(5, 10)
        lz.polilinea([(x, y), (x + s * 1.6, y), (x + s * 1.6, y + s), (x, y + s)], w, True)
        lz.texto(str(rng.integers(10, 999)), x + s * 0.8, y + s / 2, s * 0.45, fuente)


def generar(clase, px_mm, rng):
    """Dibuja un símbolo y devuelve (imagen con tinta 255, [(clase, caja en px)]); lista vacía para distractores."""
    lz = Lienzo(120, 90, px_mm)
    w = rng.uniform(0.18, 0.5)
    fuentes = fuentes_disponibles()
    fuente = fuentes[int(rng.integers(len(fuentes)))]
    x, y = 60.0, 45.0
    if clase == "globo" and rng.random() < 0.35:
        cajas = [("globo", c) for c in globos_agrupados(lz, x - 15, y - 10, w, rng, fuente)]
    elif clase == "globo":
        cajas = [(clase, globo(lz, x, y, w, rng, fuente))]
    elif clase == "marco_gdt":
        cajas = [(clase, marco_gdt(lz, x - 20, y, w, rng, fuente))]
    elif clase == "simbolo_dato":
        cajas = [(clase, simbolo_dato(lz, x, y, w, rng, fuente))]
    elif clase == "soldadura":
        cajas = [(clase, soldadura(lz, x - 20, y, w, rng, fuente))]
    elif clase in ("proyeccion_tercer", "proyeccion_primer"):
        cajas = [(clase, proyeccion(lz, x - 10, y, w, rng, clase.split("_")[1]))]
    else:
        distractor(lz, x, y, w, rng, fuente)
        img, _ = lz.final([])
        return img, []
    return lz.final(cajas)
