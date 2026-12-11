"""Video explicativo de la Bóveda de planos (1920x1080, 30 fps).
Tarjetas animadas para el catálogo + las dos grabaciones narradas (V1 demostración, V2 acceso) con subtítulos.
Uso: py -I video.py video <salida.mp4>   |   py -I video.py muestras   (PNG de control en video/qa)"""
import json
import math
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FF = r"C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe"
B = "D:/ClaudeTemp/PresentacionViernes/boveda"
Z = B + "/zip/BOVEDA DE PLANOS"
V1 = Z + "/Screen Recording 2026-12-10 092525.mp4"
V2 = Z + "/Portal Interno - Home and 3 more pages - Work - Microsoft_ Edge 2026-12-10 09-38-10 (1).mp4"
ASSETS = "C:/Users/FABLAB/Downloads/Presentación viernes/Kelly/OBS manager/obs_manager/assets"
OUTD = B + "/video"
os.makedirs(OUTD + "/qa", exist_ok=True)
MODO = sys.argv[1] if len(sys.argv) > 1 else "muestras"
SALIDA = sys.argv[2] if len(sys.argv) > 2 else OUTD + "/boveda_de_planos.mp4"

W, H, FPS, SR = 1920, 1080, 30, 48000
SPF = SR // FPS
NAVY = (11, 37, 64); PANEL = (24, 56, 89); AZUL = (0, 62, 107); CLARO = (238, 243, 248); TEXTO = (31, 42, 55)
GRIS = (91, 107, 123); BLANCO = (255, 255, 255); CELESTE = (141, 187, 232); SUAVE = (214, 226, 238)
SAUL = (180, 71, 15); NARANJA = (240, 140, 70); VERDE = (26, 127, 69); BORDE = (201, 211, 222)

# ------------------------------------------------------------------ utilidades de dibujo
_F = {}


def F(size, w="r"):
    k = (size, w)
    if k not in _F:
        _F[k] = ImageFont.truetype("C:/Windows/Fonts/" + {"r": "arial.ttf", "b": "arialbd.ttf", "i": "ariali.ttf"}[w], size)
    return _F[k]


def envolver(txt, font, maxw):
    out = []
    for par in txt.split("\n"):
        linea = ""
        for p in par.split(" "):
            prueba = (linea + " " + p).strip()
            if maxw and font.getlength(prueba) > maxw and linea:
                out.append(linea)
                linea = p
            else:
                linea = prueba
        out.append(linea)
    return out


def bloque(txt, size, color, w="r", maxw=None, inter=1.25, align="l"):
    f = F(size, w)
    lineas = envolver(txt, f, maxw)
    lh = int(size * inter)
    asc, desc = f.getmetrics()
    ancho = int(max(f.getlength(l) for l in lineas)) + 4
    if align in ("c", "r") and maxw:
        ancho = int(maxw)
    alto = lh * (len(lineas) - 1) + asc + desc + 2
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        x = 0 if align == "l" else ((ancho - f.getlength(l)) / 2 if align == "c" else ancho - f.getlength(l) - 2)
        d.text((x, i * lh), l, font=f, fill=tuple(color) + (255,))
    return im


def forma(w, h, fill, r=0, borde=None, grosor=0, circulo=False):
    s = 3
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fl = tuple(fill) + (255,) if len(fill) == 3 else tuple(fill)
    ol = tuple(borde) + (255,) if borde else None
    if circulo:
        d.ellipse((0, 0, w * s - 1, h * s - 1), fill=fl, outline=ol, width=grosor * s)
    else:
        d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=r * s, fill=fl, outline=ol, width=grosor * s)
    return im.resize((w, h), Image.LANCZOS)


def circulo_num(n, d=64, fill=SAUL, size=34):
    im = forma(d, d, fill, circulo=True)
    t = bloque(str(n), size, BLANCO, "b")
    im.alpha_composite(t, ((d - t.width) // 2 + 1, (d - t.height) // 2 + 1))
    return im


def circulo_check(d=56, fill=VERDE):
    s = 3
    im = forma(d, d, fill, circulo=True).resize((d * s, d * s), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    dr.line([(d * s * 0.28, d * s * 0.52), (d * s * 0.44, d * s * 0.68), (d * s * 0.73, d * s * 0.34)],
            fill=(255, 255, 255, 255), width=int(d * s * 0.11), joint="curve")
    return im.resize((d, d), Image.LANCZOS)


def circulo_flecha(d=56, fill=SAUL):
    s = 3
    im = forma(d, d, fill, circulo=True).resize((d * s, d * s), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    w = int(d * s * 0.11)
    dr.line([(d * s * 0.26, d * s * 0.5), (d * s * 0.72, d * s * 0.5)], fill=(255, 255, 255, 255), width=w)
    dr.line([(d * s * 0.52, d * s * 0.3), (d * s * 0.73, d * s * 0.5), (d * s * 0.52, d * s * 0.7)],
            fill=(255, 255, 255, 255), width=w, joint="curve")
    return im.resize((d, d), Image.LANCZOS)


def icono_archivo(letra, color, d=80):
    im = forma(d, d, color, r=14)
    t = bloque(letra, int(d * 0.5), BLANCO, "b")
    im.alpha_composite(t, ((d - t.width) // 2 + 1, (d - t.height) // 2 + 2))
    return im


def pegar(frame, rgba, x, y, alpha=1.0):
    a = rgba if isinstance(rgba, np.ndarray) else np.asarray(rgba)
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    if sub.shape[2] == 3:
        al = np.full(sub.shape[:2] + (1,), alpha, np.float32)
        rgb = sub
    else:
        al = sub[..., 3:4].astype(np.float32) * (alpha / 255.0)
        rgb = sub[..., :3]
    reg = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (reg + (rgb.astype(np.float32) - reg) * al).astype(np.uint8)


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def fmt(n):
    return f"{int(round(n)):,}"


def cover(img, w, h, fx=0.5, fy=0.5):
    """Recorta un array RGB al aspecto w:h (centro relativo fx, fy) sin escalar."""
    ih, iw = img.shape[:2]
    if iw / ih > w / h:
        nw = int(ih * w / h); x0 = int((iw - nw) * fx); return img[:, x0:x0 + nw]
    nh = int(iw * h / w); y0 = int((ih - nh) * fy); return img[y0:y0 + nh, :]


def leer_rgb(ruta):
    return np.asarray(Image.open(ruta).convert("RGB"))


LOGO_C = Image.open(ASSETS + "/CP_hor_800px (1).png").convert("RGBA")
LOGO_B = Image.new("RGBA", LOGO_C.size, (255, 255, 255, 0))
LOGO_B.putalpha(LOGO_C.split()[-1])


def logo(img, alto):
    return img.resize((int(img.width * alto / img.height), alto), Image.LANCZOS)


# ------------------------------------------------------------------ tarjetas
class Tarjeta:
    def __init__(self, dur, fondo, nombre):
        self.dur, self.fondo, self.nombre, self.els, self.din = dur, fondo, nombre, [], []

    def add(self, img, x, y, t0, dy=26, d=0.6):
        self.els.append((np.asarray(img), int(x), int(y), t0, dy, d))
        return img

    def frame(self, t):
        f = self.fondo(t) if callable(self.fondo) else self.fondo.copy()
        for a, x, y, t0, dy, d in self.els:
            p = (t - t0) / d
            if p <= 0:
                continue
            e = ease(p)
            pegar(f, a, x, int(round(y + (1 - e) * dy)), e)
        for fn in self.din:
            fn(f, t)
        return f

    def n(self):
        return int(round(self.dur * FPS))

    def frames(self):
        for i in range(self.n()):
            yield self.frame(i / FPS)


def fondo_navy(con_logo=True):
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = NAVY
    if con_logo:
        lg = logo(LOGO_B, 40)
        pegar(f, lg, W - 110 - lg.width, 86)
    return f


def tarjeta_base(etiqueta, titulo, dur):
    t = Tarjeta(dur, fondo_navy(), titulo)
    t.add(bloque(etiqueta, 24, CELESTE, "b"), 110, 92, 0.05, dy=14)
    t.add(bloque(titulo, 54, BLANCO, "b", maxw=1450), 110, 132, 0.2)
    return t


def contador(t, x, y, valor, size, color, t0, d=1.3, sufijo="", w="b", ancla="l"):
    f = F(size, w)

    def fn(frame, tt):
        p = (tt - t0) / d
        if p <= 0:
            return
        txt = fmt(valor * ease(p)) + sufijo
        im = bloque(txt, size, color, w)
        xx = x if ancla == "l" else x - im.width
        pegar(frame, im, xx, y, min(1.0, ease(p * 3)))
    t.din.append(fn)


def kenburns(img, w, h, dur, z0=1.0, z1=1.07, fx=0.5, fy=0.5):
    base = cover(img, w, h, fx, fy)
    bh, bw = base.shape[:2]

    def fn(t):
        z = z0 + (z1 - z0) * min(t / dur, 1)
        cw, ch = bw / z, bh / z
        x0, y0 = (bw - cw) * fx, (bh - ch) * fy
        m = np.float32([[w / cw, 0, -x0 * w / cw], [0, h / ch, -y0 * h / ch]])
        return cv2.warpAffine(base, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return fn


def degradado(ancho, alto, color):
    a = np.zeros((alto, ancho, 4), np.uint8)
    a[..., :3] = color
    a[..., 3] = np.linspace(255, 0, ancho, dtype=np.float32)[None, :].astype(np.uint8)
    return a


def divisor(num, titulo, sub, img, dur=4.5, panel=760, fx=0.5, fy=0.5, etiqueta="SAÚL BARRIA"):
    kb = kenburns(img, W - panel, H, dur, fx=fx, fy=fy)
    grad = degradado(180, H, NAVY)
    lg = logo(LOGO_B, 44)

    def fondo(t):
        f = np.zeros((H, W, 3), np.uint8)
        f[:] = NAVY
        f[:, panel:] = kb(t)
        pegar(f, grad, panel, 0)
        pegar(f, lg, 90, 86)
        return f
    t = Tarjeta(dur, fondo, titulo)
    y = 330
    if num:
        t.add(bloque(num, 120, CELESTE, "b"), 90, y, 0.1)
        y += 150
    ti = t.add(bloque(titulo, 84 if not num else 58, BLANCO, "b", maxw=panel - 150, inter=1.08), 90, y, 0.3)
    t.add(bloque(sub, 30, SUAVE, maxw=panel - 160, inter=1.3), 90, y + ti.height + 28, 0.55)
    t.add(bloque(etiqueta, 24, CELESTE, "b"), 90, 960, 0.7, dy=10)
    return t


# ------------------------------------------------------------------ grabaciones
CAL = json.load(open(B + "/calibra.json"))
MUESTRA = {int(round(t * 2)): (lab, sc) for t, lab, sc in json.load(open(B + "/v1_match.json"))}
CAPS = sorted(f for f in os.listdir(Z) if f.endswith(".png"))
PNG = {f"C{i + 1:02d}": Z + "/" + c for i, c in enumerate(CAPS)}
STILL = {}
for k, c in CAL.items():
    a = leer_rgb(PNG[k])
    STILL[k] = np.ascontiguousarray(a[c["top"]:c["bottom"], 0:c["size"][0] - 3])

CAJA = (40, 96, 1840, 872)   # x, y, w, h del área de la grabación

V1_PLAN = [(0, 34.3, "C18"), (34.3, 62.3, "C07"), (62.3, 68.8, "C06"), (68.8, 73.8, "C08"), (73.8, 76.3, "C09"),
           (76.3, 88.3, "C08"), (88.3, 90.3, "C09"), (90.3, 97.0, "ZOOM"), (97.0, 101.8, "C09"), (101.8, 129.3, "C10"),
           (129.3, 146.8, "C11"), (146.8, 163.3, "C01"), (163.3, 182.3, "C12"), (182.3, 190.8, "C13"),
           (190.8, 203.3, "C14"), (203.3, 216.3, "C17"), (216.3, 999, "C18")]
V1_SUB = [(0, 28, "«Búsqueda de planos»: mapa de edificios y listado de planos en una misma pantalla"),
          (28, 52, "Se elige el edificio 721 y aparece su ficha: número, nombre y localidad (Corozal Oeste)"),
          (52, 68.8, "«Planos por disciplina»: Arquitectónica, Civil, Eléctrica, Mecánica… o todas («- All -»)"),
          (68.8, 88.3, "«View» descarga el archivo del plano y se abre desde el navegador"),
          (88.3, 101.8, "En el cajetín del plano, el número 2077-405 coincide con el de la tabla"),
          (101.8, 129.3, "Con la disciplina «Eléctrica y Mecánica», el listado muestra solo esa especialidad"),
          (129.3, 146.8, "Más datos de cada plano: ubicación, escala, responsables y fecha del registro"),
          (146.8, 173.8, "Cada disciplina muestra sus propios planos (ejemplo: Estructura)"),
          (173.8, 182.3, "«Actions»: opciones para el plano seleccionado o para todos los datos"),
          (182.3, 190.8, "Se eligen las columnas que se muestran en la tabla"),
          (190.8, 203.3, "Se puede mostrar solo el plano seleccionado"),
          (203.3, 999, "La tabla se puede exportar a CSV o JSON para trabajarla en Excel")]
V2_SUB = [(0, 15.5, "Se entra al Portal Interno del Canal de Panamá"),
          (15.5, 22.6, "Aplicaciones → Otras Aplicaciones → Sistemas de Información Geográfica"),
          (22.6, 26.5, "Sistema de Información Geográfica → Infraestructura del Canal"),
          (26.5, 30.6, "Aviso de límite de responsabilidad: se acepta para continuar"),
          (30.6, 79.6, "Visor «Infraestructura de la ACP»: se acerca el mapa a Corozal Oeste"),
          (79.6, 83.0, "Página de Ingeniería de Proyectos (INI-PY) en SharePoint"),
          (83.0, 86.5, "Visor «Infraestructura de la ACP»: se acerca el mapa a Corozal Oeste"),
          (86.5, 999, "Aquí se incorporará la «Búsqueda de planos»: la integración está pendiente")]


def en(tabla, s):
    for a, b, v in tabla:
        if a <= s < b:
            return v
    return tabla[-1][2]


def v1_visual(s, raw):
    k = en(V1_PLAN, s)
    if k == "ZOOM":
        return raw[52:996, 0:1918] if raw is not None else STILL["C09"]
    if raw is not None:
        i0, i1 = math.floor(s * 2), math.ceil(s * 2)
        if all(MUESTRA.get(i, ("-", 0))[0] == k and MUESTRA[i][1] > 0.9 for i in (i0, i1)):
            c = CAL[k]
            x, y = c["pos"]
            return raw[y + c["top"]:y + c["bottom"], x:x + c["size"][0] - 3]
    return STILL[k]


_v2 = {"ultimo": None}


def v2_visual(s, raw):
    if s >= 105.4 and _v2["ultimo"] is not None:
        return _v2["ultimo"]
    fr = raw[114:1040, :].copy()
    p1, p2 = raw[135, 500].astype(int), raw[135, 1200].astype(int)
    if p1[2] > 70 and p1[0] < 40 and p2[2] > 70 and p2[0] < 40:   # barra de SharePoint: tapar la cuenta
        fr[0:44, 1600:] = raw[117, 1590]
    _v2["ultimo"] = fr
    return fr


def silencios(ruta):
    r = subprocess.run([FF, "-hide_banner", "-i", ruta, "-vn", "-af", "silencedetect=noise=-38dB:d=0.8", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(ini, fin))


def tramos(sil, fin, minimo=1.4, deja=0.4):
    cortes = [((0.0 if s < 0.05 else s + deja), e - deja) for s, e in sil if e - s > minimo]
    keep, cur = [], 0.0
    for a, b in cortes:
        if b <= cur:
            continue
        if a > cur:
            keep.append((cur, min(a, fin)))
        cur = max(cur, b)
        if cur >= fin:
            break
    if cur < fin:
        keep.append((cur, fin))
    return [(a, int(round((b - a) * FPS))) for a, b in keep if b - a > 0.1]


def subtitulo_img(txt):
    w, h = CAJA[2], 72
    im = forma(w, h, NAVY, r=14)
    im.alpha_composite(forma(10, 38, SAUL, r=4), (22, (h - 38) // 2))
    size = 30
    while F(size).getlength(txt) > w - 80 and size > 22:
        size -= 1
    t = bloque(txt, size, BLANCO)
    im.alpha_composite(t, (50, (h - t.height) // 2 + 1))
    return np.asarray(im)


def fondo_grabacion(seccion):
    f = np.zeros((H, W, 3), np.uint8)
    f[:] = CLARO
    pill = forma(96, 38, SAUL, r=19)
    tx = bloque("SAÚL", 20, BLANCO, "b")
    pill.alpha_composite(tx, ((96 - tx.width) // 2, (38 - tx.height) // 2 + 1))
    pegar(f, pill, 40, 30)
    ti = bloque("Bóveda de planos", 32, AZUL, "b")
    pegar(f, ti, 152, 31)
    se = bloque("|   " + seccion, 28, GRIS)
    pegar(f, se, 152 + ti.width + 22, 34)
    lg = logo(LOGO_C, 44)
    pegar(f, lg, W - 40 - lg.width, 26)
    x, y, w, h = CAJA
    f[y:y + h, x:x + w] = (226, 233, 240)
    return f


class Grabacion:
    def __init__(self, ruta, fin, visual, subs, seccion, nombre):
        self.ruta, self.visual, self.subs, self.nombre = ruta, visual, subs, nombre
        self.tramos = tramos(silencios(ruta), fin)
        self.base = fondo_grabacion(seccion)
        self.subimg = {}
        self.cache = {}

    def n(self):
        return sum(n for _, n in self.tramos)

    def sub(self, s):
        txt = en(self.subs, s)
        if txt not in self.subimg:
            self.subimg[txt] = subtitulo_img(txt)
        return txt, self.subimg[txt]

    def componer(self, s, raw, estado):
        f = self.base.copy()
        img = self.visual(s, raw)
        x, y, w, h = CAJA
        ih, iw = img.shape[:2]
        esc = min(w / iw, h / ih)
        tw, th = int(round(iw * esc)), int(round(ih * esc))
        clave = (id(img), tw, th)
        if raw is not None and any(img is v for v in STILL.values()):
            r = self.cache.get(clave)
            if r is None:
                r = self.cache[clave] = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC)
        else:
            r = cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC)
        px, py = x + (w - tw) // 2, y + (h - th) // 2
        f[py:py + th, px:px + tw] = r
        f[py - 1, px - 1:px + tw + 1] = BORDE; f[py + th, px - 1:px + tw + 1] = BORDE
        f[py - 1:py + th + 1, px - 1] = BORDE; f[py - 1:py + th + 1, px + tw] = BORDE
        # subtítulo con fundido al cambiar
        txt, sim = self.sub(s)
        if estado.get("txt") != txt:
            estado["prev"] = estado.get("img")
            estado["txt"], estado["img"], estado["t"] = txt, sim, estado["k"]
        p = (estado["k"] - estado["t"]) / (0.35 * FPS)
        if estado.get("prev") is not None and p < 1:
            pegar(f, estado["prev"], CAJA[0], 980)
            pegar(f, sim, CAJA[0], 980, ease(p))
        else:
            pegar(f, sim, CAJA[0], 980)
        return f

    def frames(self):
        ancho = 1918 if self.ruta == V1 else 1920
        tam = ancho * 1040 * 3
        p = subprocess.Popen([FF, "-loglevel", "error", "-i", self.ruta, "-vf", "fps=30", "-f", "rawvideo",
                              "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=tam * 2)
        idx, estado = 0, {"k": 0}
        raw = None
        for s0, n in self.tramos:
            i0 = int(round(s0 * FPS))
            while idx < i0:
                p.stdout.read(tam); idx += 1
            for j in range(n):
                b = p.stdout.read(tam)
                if len(b) == tam:
                    raw = np.frombuffer(b, np.uint8).reshape(1040, ancho, 3)
                idx += 1
                yield self.componer((i0 + j) / FPS, raw, estado)
                estado["k"] += 1
        p.kill()

    def muestra(self, s):
        b = subprocess.run([FF, "-loglevel", "error", "-ss", str(s), "-i", self.ruta, "-frames:v", "1", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        ancho = 1918 if self.ruta == V1 else 1920
        raw = np.frombuffer(b, np.uint8).reshape(1040, ancho, 3)
        return self.componer(s, raw, {"k": 0})


# ------------------------------------------------------------------ contenido
def construir():
    seg = []
    C05 = leer_rgb(PNG["C05"]); C07 = leer_rgb(PNG["C07"]); C09 = leer_rgb(PNG["C09"])
    v2f = subprocess.run([FF, "-loglevel", "error", "-ss", "52", "-i", V2, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    V2F = np.frombuffer(v2f, np.uint8).reshape(1040, 1920, 3)[160:1040, 60:1520]

    # 1. Portada
    t = divisor(None, "Bóveda de planos", "Planos de ingeniería ordenados por edificio y una búsqueda desde el mapa",
                C05[40:560, 470:1010], dur=6.0, panel=860, etiqueta="PRÁCTICA PROFESIONAL 2026 · SAÚL BARRIA")
    seg.append(t)

    # 2. De qué se trata
    t = tarjeta_base("BÓVEDA DE PLANOS", "¿De qué se trata?", 7.5)
    t.add(bloque("La bóveda reúne planos de ingeniería que deben poder encontrarse por su número, su edificio y su "
                 "localidad. Así se trabajó:", 40, BLANCO, maxw=1560, inter=1.3), 110, 280, 0.5)
    pasos = [("Ordenar el catálogo", "Cada plano con su edificio o lugar"),
             ("Buscar desde el mapa", "Elegir un edificio y abrir sus planos"),
             ("Llegar desde el Portal Interno", "Hasta el visor Infraestructura de la ACP")]
    for i, (a, b) in enumerate(pasos):
        x = 110 + i * 580
        caja = forma(540, 250, PANEL, r=18)
        caja.alpha_composite(circulo_num(i + 1), (36, 34))
        ta = bloque(a, 34, BLANCO, "b", maxw=470, inter=1.15)
        caja.alpha_composite(ta, (36, 118))
        caja.alpha_composite(bloque(b, 26, SUAVE, maxw=470), (36, 118 + ta.height + 12))
        t.add(caja, x, 540, 1.4 + i * 0.5)
    seg.append(t)

    # 3. Divisor 01
    seg.append(divisor("01", "Ordenar el catálogo", "Del listado de la bóveda a planos ubicados por edificio o lugar",
                       C09, dur=4.5))

    # 4. Dos fuentes
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "Se partió de dos fuentes", 7.5)
    fuentes = [("CATÁLOGO DE LA BÓVEDA (QUERY)", 256010, "registros, con número, título, edificio, ubicación y ruta de cada documento"),
               ("ÍNDICE DE SERIES MADRE", 7358, "claves de edificios y lugares con su descripción, en 19 hojas")]
    for i, (lab, val, desc) in enumerate(fuentes):
        x = 110 + i * 900
        caja = forma(800, 380, PANEL, r=18)
        caja.alpha_composite(bloque(lab, 26, CELESTE, "b"), (44, 40))
        caja.alpha_composite(bloque(desc, 30, SUAVE, maxw=712, inter=1.3), (44, 236))
        t0 = 0.6 + i * 0.6
        t.add(caja, x, 300, t0)
        contador(t, x + 44, 300 + 92, val, 100, BLANCO, t0 + 0.3)
    mas = forma(70, 70, SAUL, circulo=True)
    tx = bloque("+", 52, BLANCO, "b")
    mas.alpha_composite(tx, ((70 - tx.width) // 2 + 1, (70 - tx.height) // 2 - 2))
    t.add(mas, 925, 455, 1.0)
    t.add(bloque("Al cruzarlas, cada plano puede ubicarse en su edificio o lugar.", 36, BLANCO, "b", maxw=1700, align="c"),
          110, 760, 2.6)
    seg.append(t)

    # 5. Preparación
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "Preparación sin alterar los datos", 8.0)
    chips = [("256,010", "registros del catálogo", PANEL), ("− 158", "carpetas (no son planos)", PANEL),
             ("255,852", "archivos de planos", SAUL)]
    for i, (a, b, col) in enumerate(chips):
        x = 110 + i * 580
        caja = forma(520, 140, col, r=18)
        caja.alpha_composite(bloque(a, 54, BLANCO, "b"), (34, 18))
        caja.alpha_composite(bloque(b, 26, BLANCO if col == SAUL else SUAVE), (34, 88))
        t.add(caja, x, 290, 0.5 + i * 0.55)
        if i < 2:
            t.add(bloque("→", 48, CELESTE, "b"), x + 530, 330, 0.8 + i * 0.55, dy=0)
    vin = ["Se comparan textos sin importar mayúsculas, acentos ni espacios",
           "Se reconocen abreviaturas de lugares, como CO = Corozal Oeste",
           "Los datos originales se conservan tal cual: no se corrigen ni se borran"]
    for i, v in enumerate(vin):
        y = 530 + i * 100
        t.add(forma(18, 18, NARANJA, circulo=True), 118, y + 16, 2.4 + i * 0.6)
        t.add(bloque(v, 36, BLANCO, maxw=1600), 160, y, 2.4 + i * 0.6)
    seg.append(t)

    # 6. Reglas
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "¿Cómo se identifica el lugar de cada plano?", 9.5)
    reglas = ["Número de edificio y zona que coinciden con el índice",
              "Varios documentos del mismo edificio y zona que apuntan a un mismo código (al menos 3, con 95 %)",
              "Serie numerada con separador y sufijo, por ejemplo 2077-3",
              "Título idéntico al de planos ya clasificados con un mismo código"]
    for i, r in enumerate(reglas):
        y = 280 + i * 130
        caja = forma(1700, 112, PANEL, r=16)
        caja.alpha_composite(circulo_num(i + 1), (26, 24))
        tx = bloque(r, 33, BLANCO, maxw=1540)
        caja.alpha_composite(tx, (120, (112 - tx.height) // 2 + 2))
        t.add(caja, 110, y, 0.6 + i * 0.7)
    t.add(bloque("Si hay duda, el plano queda pendiente de revisión: no se fuerza un código.", 32, NARANJA, "b",
                 maxw=1700), 110, 830, 3.8)
    seg.append(t)

    # 7. Localidad
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "Por qué importa la localidad", 8.0)
    casos = [("Edificio 721 · Corozal Oeste", "2077", "Edif. 721, CO (Div. de Ingeniería)", NARANJA),
             ("Edificio 721 · Balboa", "4614", "Addition - Balboa Dispensary, Bldg. 721", CELESTE)]
    for i, (a, num, desc, col) in enumerate(casos):
        x = 110 + i * 900
        caja = forma(800, 330, PANEL, r=18)
        caja.alpha_composite(bloque(a, 36, BLANCO, "b"), (44, 40))
        caja.alpha_composite(bloque("Código en el índice", 24, SUAVE), (44, 110))
        caja.alpha_composite(bloque(num, 92, col, "b"), (44, 140))
        caja.alpha_composite(bloque(desc, 28, SUAVE, maxw=712), (44, 262))
        t.add(caja, x, 290, 0.6 + i * 0.8)
    t.add(bloque("El mismo número de edificio existe en dos lugares distintos: por eso se usan juntos el edificio y la "
                 "localidad.", 36, BLANCO, "b", maxw=1700, align="c", inter=1.3), 110, 690, 2.6)
    t.add(bloque("Al código 2077 (edificio 721, Corozal Oeste) se asociaron 277 archivos de planos.", 30, CELESTE,
                 maxw=1700, align="c"), 110, 850, 3.6)
    seg.append(t)

    # 8. Resultados
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "Resultados del cruce", 9.5)
    contador(t, 110, 262, 255852, 56, BLANCO, 0.4, sufijo=" archivos procesados")
    BX, BY, BW, BH = 110, 370, 1700, 96
    pista = np.asarray(forma(BW, BH, (52, 82, 112), r=16))

    def barra(f, tt, t0=1.2, d=1.6):
        pegar(f, pista, BX, BY, min(1, ease((tt - 0.8) / 0.4)))
        p = ease((tt - t0) / d)
        if p <= 0:
            return
        ww = max(34, int(BW * 0.2927 * p))
        pegar(f, forma(ww, BH, SAUL, r=16), BX, BY)
        if p > 0.6:
            tx = bloque("29 %", 40, BLANCO, "b")
            pegar(f, tx, BX + 26, BY + (BH - tx.height) // 2 + 2, ease((p - 0.6) / 0.4))
    t.din.append(barra)
    t.add(bloque("74,879 con código de lugar (29.27 %)", 34, NARANJA, "b"), 110, 490, 2.6)
    t.add(bloque("180,973 pendientes de revisión (70.73 %)", 34, SUAVE, "b", maxw=900, align="r"), 910, 490, 2.9)
    tiles = [(1195, "edificios y lugares con planos"), (57274, "planos identificados por su serie"),
             (3731, "recuperados por título idéntico")]
    for i, (val, lab) in enumerate(tiles):
        x = 110 + i * 580
        caja = forma(540, 190, PANEL, r=18)
        caja.alpha_composite(bloque(lab, 28, SUAVE, maxw=470), (34, 116))
        t.add(caja, x, 590, 3.5 + i * 0.45)
        contador(t, x + 34, 590 + 26, val, 66, BLANCO, 3.7 + i * 0.45)
    t.add(bloque("Los pendientes no se descartan: quedan marcados con su motivo y, si existen, con sus códigos candidatos.",
                 30, CELESTE, maxw=1700), 110, 850, 5.4)
    seg.append(t)

    # 9. Validación y entregables
    t = tarjeta_base("1 · ORDENAR EL CATÁLOGO", "Validación y entregables", 9.5)
    checks = ["Los 14 campos originales de los 255,852 archivos se compararon uno a uno: sin cambios",
              "Se conservaron los 65,380 enlaces a los planos",
              "Los totales por estado y por código cuadran"]
    y = 300
    for i, c in enumerate(checks):
        t.add(circulo_check(), 110, y, 0.6 + i * 0.7)
        tx = t.add(bloque(c, 34, BLANCO, maxw=760, inter=1.28), 190, y + 6, 0.6 + i * 0.7)
        y += max(tx.height, 56) + 52
    t.add(bloque("ENTREGABLES", 26, CELESTE, "b"), 1060, 300, 2.6)
    archivos = [("X", VERDE, "Planos_con_codigo_de_lugar.xlsx", "Catálogo completo: 255,852 archivos y 20 columnas"),
                ("X", VERDE, "Codigos_y_lugares_con_planos.xlsx", "Resumen de 1,195 códigos y hoja de revisión"),
                ("PDF", (190, 40, 40), "Manual de la bóveda de planos", "Manual de usuario y documentación técnica")]
    for i, (le, col, nom, desc) in enumerate(archivos):
        caja = forma(750, 150, PANEL, r=16)
        caja.alpha_composite(icono_archivo(le, col), (30, 35))
        caja.alpha_composite(bloque(nom, 28, BLANCO, "b", maxw=600), (130, 36))
        caja.alpha_composite(bloque(desc, 25, SUAVE, maxw=600), (130, 84))
        t.add(caja, 1060, 350 + i * 175, 2.9 + i * 0.5)
    seg.append(t)

    # 10. Divisor 02 + grabación V1
    seg.append(divisor("02", "Búsqueda desde el mapa", "Demostración: elegir un edificio, filtrar por disciplina y abrir el plano",
                       C07[0:806, 560:1663], dur=4.5, fx=0.4))
    seg.append(Grabacion(V1, 219.3, v1_visual, V1_SUB, "Búsqueda desde el mapa", "V1"))

    # 11. Divisor 03 + grabación V2
    seg.append(divisor("03", "Acceso desde el Portal Interno", "El recorrido hasta el visor Infraestructura de la ACP, donde se "
                       "integrará la búsqueda", V2F, dur=4.5))
    seg.append(Grabacion(V2, 108.7, v2_visual, V2_SUB, "Acceso desde el Portal Interno", "V2"))

    # 12. Cierre
    t = tarjeta_base("ESTADO DEL PROYECTO", "Qué se logró y qué sigue", 11.0)
    logros = ["Catálogo de la bóveda clasificado y verificado (2 archivos de Excel)",
              "Demostración «Búsqueda de planos» probada con el edificio 721",
              "Manual de usuario y documentación técnica"]
    for i, l in enumerate(logros):
        y = 300 + i * 120
        t.add(circulo_check(), 110, y, 0.6 + i * 0.7)
        t.add(bloque(l, 38, BLANCO, maxw=1600), 190, y + 6, 0.6 + i * 0.7)
    t.add(circulo_flecha(), 110, 700, 3.0)
    t.add(bloque("Siguiente paso: incorporar la búsqueda al visor Infraestructura de la ACP y probarla con más "
                 "edificios (por ejemplo, el 711).", 38, NARANJA, "b", maxw=1600, inter=1.3), 190, 704, 3.0)
    seg.append(t)

    # 13. Final
    t = Tarjeta(4.5, fondo_navy(False), "fin")
    lg = logo(LOGO_B, 70)
    t.add(lg, (W - lg.width) // 2, 330, 0.1)
    t.add(bloque("Bóveda de planos", 76, BLANCO, "b", maxw=1600, align="c"), 160, 470, 0.35)
    t.add(bloque("Saúl Barria · Práctica profesional 2026", 32, CELESTE, maxw=1600, align="c"), 160, 590, 0.6)
    seg.append(t)
    return seg


def barra_progreso(f, p, oscuro):
    y = 1070
    f[y:y + 6, 0:W] = (40, 70, 100) if oscuro else (214, 222, 230)
    f[y:y + 6, 0:int(W * p)] = SAUL


def audio(seg):
    def leer(ruta):
        b = subprocess.run([FF, "-loglevel", "error", "-i", ruta, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True).stdout
        return np.frombuffer(b, np.float32).reshape(-1, 2)
    src = {V1: leer(V1), V2: leer(V2)}
    rms = {}
    for s in seg:
        if isinstance(s, Grabacion):
            partes = [src[s.ruta][int(round(a * SR)):int(round(a * SR)) + n * SPF] for a, n in s.tramos]
            x = np.concatenate(partes)
            rms[s.ruta] = float(np.sqrt(np.mean(x[np.abs(x).max(axis=1) > 0.01] ** 2)))
    ref = rms[V1]
    out = []
    fade = int(0.012 * SR)
    rampa = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
    for s in seg:
        if isinstance(s, Tarjeta):
            out.append(np.zeros((s.n() * SPF, 2), np.float32))
            continue
        g = ref / rms[s.ruta]
        for a, n in s.tramos:
            i0 = int(round(a * FPS)) * SPF
            x = src[s.ruta][i0:i0 + n * SPF].copy() * g
            if len(x) < n * SPF:
                x = np.vstack([x, np.zeros((n * SPF - len(x), 2), np.float32)])
            x[:fade] *= rampa; x[-fade:] *= rampa[::-1]
            out.append(x)
    a = np.concatenate(out).astype(np.float32)
    ruta = OUTD + "/audio.f32"
    a.tofile(ruta)
    print("audio", round(len(a) / SR, 2), "s; ganancia V2", round(ref / rms[V2], 2))
    return ruta


def main():
    seg = construir()
    total = sum(s.n() for s in seg)
    t = 0.0
    for s in seg:
        print(f"{t:7.1f}s  {s.n() / FPS:6.1f}s  {s.nombre}")
        t += s.n() / FPS
    print("total", round(total / FPS, 1), "s")
    if MODO == "muestras":
        k = 0
        for s in seg:
            if isinstance(s, Tarjeta):
                for tt in (s.dur * 0.35, s.dur - 0.3):
                    f = s.frame(tt); barra_progreso(f, 0.3, True)
                    Image.fromarray(f).save(f"{OUTD}/qa/m{k:02d}_t{tt:.1f}.png"); k += 1
            else:
                pts = [5, 50, 80, 93, 99, 115, 138, 160, 178, 186, 197, 210] if s.ruta == V1 else [5, 18, 25, 29, 52, 81, 95, 107]
                for ss in pts:
                    f = s.muestra(ss); barra_progreso(f, 0.5, False)
                    Image.fromarray(f).save(f"{OUTD}/qa/m{k:02d}_{s.nombre}_{ss}.png"); k += 1
        return
    ruta_a = audio(seg)
    cmd = [FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", ruta_a, "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR),
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", SALIDA]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    k, last = 0, None
    for s in seg:
        oscuro = isinstance(s, Tarjeta)
        j = 0
        for f in s.frames():
            if last is not None and j < 10:
                a = (j + 1) / 11
                f = (last.astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
            barra_progreso(f, k / total, oscuro)
            enc.stdin.write(f.tobytes())
            k += 1; j += 1
            prev = f
            if k % 900 == 0:
                print("frames", k, "de", total, flush=True)
        last = prev
    enc.stdin.close()
    enc.wait()
    print("listo", SALIDA, round(os.path.getsize(SALIDA) / 1e6, 1), "MB")


main()
