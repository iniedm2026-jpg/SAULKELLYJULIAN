"""Genera el catálogo de proyectos (HTML y PDF) de la práctica INI 2026.

  py -3 -I -X utf8 _HERRAMIENTAS_REPO\\catalogo\\generar_catalogo.py

Salida: catalogo\\Catalogo_Proyectos_Practica_INI_2026.html y .pdf, y copia del PDF en la raíz del repositorio.
"""
import html
import io
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import catalogo_datos as D  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

REPO_LOCAL = os.path.dirname(os.path.dirname(AQUI))
PROY = os.path.join(REPO_LOCAL, D.RAIZ)
MINI = os.path.join(AQUI, "miniaturas")
NOMBRE = "Catalogo_Proyectos_Practica_INI_2026"
PORTADA = r"C:\Users\FABLAB\Downloads\Presentación viernes\Saul\miraflores locks aerea.png"
LOGO_BLANCO = os.path.join(PROY, r"06_DASHBOARDS_POWER_BI\01_Dashboard_Asignaciones_RMCID\FUENTE\Dashboard Asignaciones.Report\StaticResources\RegisteredResources\logotipo-canal-panama-blanco29607129283065103.png")
LOGO_COLOR = r"D:\SafePilot_Documentacion\fuentes_manual\img\logo_canal.png"
FUENTE_TITULOS = r"D:\SafePilot_Documentacion\fuentes_manual\LeagueSpartan.ttf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ANCHO, ALTO = 760, 380      # miniaturas 2:1
avisos = []


def L(p):
    p = os.path.abspath(p)
    return p if p.startswith("\\\\?\\") else "\\\\?\\" + p


def e(t):
    return html.escape(t, quote=True)


def q(ruta):
    return urllib.parse.quote(ruta, safe="/")


# ---------------- enlaces ----------------
def url_github(p, tipo="tree", archivo=""):
    base = f"{D.GITHUB}/{tipo}/main/{q(D.RAIZ + '/' + p['ruta'])}"
    return base + ("/" + q(archivo) if archivo else "")


def url_repo(p):
    """Repositorio propio del proyecto o, si no tiene, su carpeta en el repositorio de la práctica."""
    return p.get("repo") or url_github(p)


def url_continuar(p):
    return p.get("continuar") or url_github(p, "blob", "REPLICAR_CON_CLAUDE.md")


def url_ver(p, tipo, destino):
    if tipo == "sitio":
        return f"{D.SITIO}/{q(D.RAIZ + '/' + p['ruta'] + '/' + destino)}"
    if tipo == "conv":
        return f"{D.SITIO}/{q(D.RAIZ + '/' + p['ruta'] + '/' + os.path.splitext(destino)[0] + '.pdf')}"
    if tipo == "url":
        return destino
    if tipo == "readme":
        return url_github(p, "blob", "README.md")
    if tipo == "blob":
        return url_github(p, "blob", destino)
    raise ValueError(tipo)


# ---------------- miniaturas ----------------
def fondo(ancho=ANCHO, alto=ALTO):
    im = Image.new("RGB", (ancho, alto), "#0b3a5e")
    d = ImageDraw.Draw(im)
    for y in range(alto):
        t = y / alto
        d.line([(0, y), (ancho, y)], fill=(int(9 + 10 * t), int(52 + 40 * t), int(88 + 50 * t)))
    return im


def cubrir(im):
    """Recorta al centro para llenar 2:1."""
    im = im.convert("RGB")
    r = ANCHO / ALTO
    w, h = im.size
    if w / h > r:
        nw = int(h * r)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / r)
        top = max(0, int((h - nh) * 0.25))
        im = im.crop((0, top, w, top + nh))
    return im.resize((ANCHO, ALTO), Image.LANCZOS)


def contener(im, claro=False):
    """Encaja completa sobre un fondo (para imágenes verticales, portadas de PDF o modelos)."""
    im = im.convert("RGBA")
    base = fondo() if not claro else Image.new("RGB", (ANCHO, ALTO), "#eef2f6")
    if not claro:
        borroso = cubrir(im.convert("RGB")).filter(ImageFilter.GaussianBlur(18))
        base = Image.blend(base, borroso, 0.35)
    im.thumbnail((ANCHO - 40, ALTO - 30), Image.LANCZOS)
    x, y = (ANCHO - im.width) // 2, (ALTO - im.height) // 2
    sombra = Image.new("RGBA", (im.width + 16, im.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((8, 8, im.width + 8, im.height + 8), fill=(0, 0, 0, 90))
    base.paste(sombra.filter(ImageFilter.GaussianBlur(6)), (x - 4, y - 2), sombra.filter(ImageFilter.GaussianBlur(6)))
    base.paste(im, (x, y), im)
    return base


def leer_stl(ruta):
    import numpy as np
    datos = open(L(ruta), "rb").read()
    n = int.from_bytes(datos[80:84], "little")
    if len(datos) == 84 + 50 * n:
        arr = np.frombuffer(datos[84:84 + 50 * n], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
        return arr["v"].astype(float)
    tri, act = [], []
    for linea in datos.decode("utf-8", "ignore").splitlines():
        t = linea.split()
        if t and t[0] == "vertex":
            act.append([float(x) for x in t[1:4]])
            if len(act) == 3:
                tri.append(act)
                act = []
    return np.array(tri)


def render_stl(ruta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    v = leer_stl(ruta)
    if len(v) > 60000:
        v = v[:: len(v) // 60000 + 1]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    luz = np.array([0.4, -0.5, 0.75]); luz /= np.linalg.norm(luz)
    k = np.clip(n @ luz, 0, 1) * 0.65 + 0.3
    color = np.stack([0.85 * k, 0.88 * k, 0.92 * k, np.ones_like(k)], axis=1).clip(0, 1)
    fig = plt.figure(figsize=(7.6, 3.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    ax.add_collection3d(Poly3DCollection(v, facecolors=color, edgecolors="none"))
    mn, mx = v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)
    c, r = (mn + mx) / 2, (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r * 0.6, c[2] + r * 0.6)
    ax.set_box_aspect((1, 1, 0.6)); ax.view_init(elev=28, azim=-55); ax.set_axis_off()
    fig.patch.set_facecolor("#0b3a5e"); ax.set_facecolor("#0b3a5e")
    buf = io.BytesIO(); fig.savefig(buf, format="png", facecolor=fig.get_facecolor()); plt.close(fig)
    return Image.open(buf)


def miniatura(i, p):
    img = p["img"]
    if img.startswith("icono:"):
        return None
    dest = os.path.join(MINI, f"{i:02d}.jpg")
    base = os.path.join(PROY, p["ruta"].replace("/", os.sep))
    try:
        if img.startswith("pres:"):
            im = cubrir(Image.open(L(os.path.join(PROY, D.PRES.replace("/", os.sep), img[5:]))))
        elif img.startswith("ext:"):
            im = cubrir(Image.open(L(img[4:])))
        elif img.startswith("3mf:"):
            arch, miembro = img[4:].split("!")
            raw = Image.open(io.BytesIO(zipfile.ZipFile(L(os.path.join(base, arch))).read(miembro))).convert("RGB")
            bbox = Image.eval(raw.convert("L"), lambda x: 255 if x > 18 else 0).getbbox()
            im = contener(raw.crop(bbox) if bbox else raw)
        elif img.startswith("stl:"):
            r = render_stl(os.path.join(base, img[4:])).convert("RGB")
            caja = Image.eval(Image.eval(r, lambda x: abs(x - 0)).convert("L"), lambda x: 255 if x > 70 else 0).getbbox()
            im = contener(r.crop(caja) if caja else r)
        elif img.startswith("pdf:"):
            import fitz
            with open(L(os.path.join(base, img[4:])), "rb") as f:
                doc = fitz.open(stream=f.read(), filetype="pdf")
            pix = doc[0].get_pixmap(dpi=90)
            im = contener(Image.open(io.BytesIO(pix.tobytes("png"))))
        else:
            fuente = Image.open(L(os.path.join(base, img.replace("/", os.sep))))
            w, h = fuente.size
            diapositiva = "diapositiva" in img
            im = cubrir(fuente) if w / h >= 1.25 and not diapositiva else contener(fuente)
        im.convert("RGB").save(dest, quality=84, optimize=True)
        return f"miniaturas/{i:02d}.jpg"
    except Exception as ex:
        avisos.append(f"miniatura {p['ruta']}: {ex}")
        return None


ICONOS = {
    "flujo": '<circle cx="14" cy="24" r="6"/><circle cx="50" cy="12" r="6"/><circle cx="50" cy="36" r="6"/><path d="M20 22 L44 13 M20 26 L44 35"/>',
    "tabla": '<rect x="8" y="8" width="48" height="32" rx="3"/><path d="M8 18 H56 M8 29 H56 M24 8 V40 M40 8 V40"/>',
    "codigo": '<path d="M22 12 L10 24 L22 36 M42 12 L54 24 L42 36 M36 8 L28 40"/>',
    "grafico": '<path d="M8 40 H56"/><rect x="12" y="24" width="8" height="16"/><rect x="26" y="14" width="8" height="26"/><rect x="40" y="20" width="8" height="20"/>',
    "wifi": '<path d="M10 20 Q32 2 54 20 M17 27 Q32 15 47 27 M24 34 Q32 28 40 34"/><circle cx="32" cy="40" r="3"/>',
    "servidor": '<rect x="12" y="8" width="40" height="12" rx="2"/><rect x="12" y="24" width="40" height="12" rx="2"/><circle cx="20" cy="14" r="1.5"/><circle cx="20" cy="30" r="1.5"/><path d="M32 36 V44 M20 44 H44"/>',
}


def icono(nombre, cat):
    return (f'<div class="icono"><svg viewBox="0 0 64 48" fill="none" stroke="#ffffff" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>'
            f'<span>{e(cat)}</span></div>')


def imagen_portada():
    im = Image.open(L(PORTADA)).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, int(w * 0.80), int(h * 0.86)))     # sin el minimapa de la esquina
    r = 210 / 297
    w, h = im.size
    nw = int(h * r)
    x0 = max(0, int((w - nw) * 0.42))
    im = im.crop((x0, 0, x0 + nw, h)).resize((1240, int(1240 / r)), Image.LANCZOS)
    os.makedirs(os.path.join(AQUI, "img"), exist_ok=True)
    im.save(os.path.join(AQUI, "img", "portada.jpg"), quality=85, optimize=True)


def qr_svg(texto):
    import qrcode
    import qrcode.image.svg
    img = qrcode.make(texto, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1)
    s = img.to_string(encoding="unicode")
    return s[s.find("<svg"):]


# ---------------- HTML ----------------
CSS = r"""
@font-face { font-family: 'Spartan'; src: url('fuentes/LeagueSpartan.ttf'); font-weight: 100 900; }
@page { size: A4; margin: 13mm 12mm 15mm 12mm;
  @bottom-left { content: "Catálogo de proyectos · Práctica profesional INI 2026"; font: 7.5pt 'Segoe UI', Arial; color: #6b7a8a; }
  @bottom-right { content: "Página " counter(page) " de " counter(pages); font: 7.5pt 'Segoe UI', Arial; color: #6b7a8a; } }
@page :first { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
:root { --azul: #003b66; --azul2: #0a5a96; --agua: #1593c4; --oro: #e2a527; --tinta: #1d2733; --gris: #5d6b7a;
        --J: #1d5fbf; --S: #0d8a68; --K: #c2560c; --E: #5b6878; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; color: var(--tinta); font-size: 9pt; line-height: 1.42; background: #fff; }
a { color: var(--azul2); text-decoration: none; }
h1, h2, h3, .spartan { font-family: 'Spartan', 'Segoe UI', sans-serif; letter-spacing: -0.01em; }

/* portada */
.portada { width: 210mm; height: 297mm; position: relative; overflow: hidden; color: #fff; break-after: page;
           background: #062a47 url('img/portada.jpg') center / cover no-repeat; }
.portada::before { content: ""; position: absolute; inset: 0;
   background: linear-gradient(180deg, rgba(0,31,56,.92) 0%, rgba(0,40,70,.55) 34%, rgba(0,40,70,.25) 55%, rgba(0,22,40,.93) 82%, rgba(0,22,40,.98) 100%); }
.portada > * { position: relative; }
.portada .logo { position: absolute; top: 18mm; left: 18mm; height: 17mm; }
.portada .kicker { position: absolute; top: 46mm; left: 18mm; right: 18mm; font-size: 9.5pt; letter-spacing: .18em; font-weight: 600;
   color: #ffd27a; text-transform: uppercase; }
.portada h1 { position: absolute; top: 54mm; left: 18mm; right: 18mm; margin: 0; font-size: 46pt; line-height: .98; font-weight: 700; }
.portada .sub { position: absolute; top: 101mm; left: 18mm; width: 140mm; font-size: 12.5pt; line-height: 1.45; color: #e6eef6; }
.portada .pie { position: absolute; left: 18mm; right: 18mm; bottom: 16mm; }
.portada .equipo { display: flex; gap: 6mm; margin-bottom: 9mm; }
.portada .persona { flex: 1; border-top: 3px solid var(--c); padding-top: 3mm; }
.portada .persona b { display: block; font-family: 'Spartan'; font-size: 14pt; font-weight: 600; }
.portada .persona span { font-size: 8.6pt; color: #c9d6e3; }
.portada .datos { display: flex; justify-content: space-between; align-items: flex-end; border-top: 1px solid rgba(255,255,255,.35); padding-top: 4mm; font-size: 8.8pt; color: #c9d6e3; }
.portada .cifras { display: flex; gap: 8mm; }
.portada .cifras b { display: block; font-family: 'Spartan'; font-size: 20pt; color: #fff; line-height: 1; }

/* encabezados de página interior */
.cabecera { display: flex; align-items: center; justify-content: space-between; border-bottom: 2px solid var(--azul); padding-bottom: 2.5mm; margin-bottom: 5mm; }
.cabecera img { height: 9mm; }
.cabecera span { font-size: 7.8pt; color: var(--gris); letter-spacing: .08em; text-transform: uppercase; }
.hoja { break-before: page; }
h2.titulo { font-size: 22pt; color: var(--azul); margin: 0 0 1mm; line-height: 1.05; }
p.entrada { font-size: 10pt; color: #33475b; margin: 0 0 5mm; max-width: 170mm; }

/* cómo usar */
.botones-guia { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin: 2mm 0 6mm; }
.guia { border: 1px solid #d6dfe8; border-radius: 3mm; padding: 4mm; background: #f7fafc; }
.guia h3 { margin: 2.5mm 0 1mm; font-size: 11pt; color: var(--azul); }
.guia p { margin: 0; font-size: 8.6pt; color: #3c4e60; }
.repo { display: grid; grid-template-columns: 1fr 34mm 34mm; gap: 5mm; align-items: center; background: var(--azul); color: #fff; border-radius: 3mm; padding: 5mm 6mm; margin-bottom: 6mm; }
.repo h3 { margin: 0 0 1.5mm; font-size: 12.5pt; }
.repo p { margin: 0 0 1.5mm; font-size: 8.8pt; color: #d5e3f0; }
.repo a { color: #ffd27a; font-weight: 600; word-break: break-all; }
.repo .qr { background: #fff; border-radius: 2mm; padding: 2mm; text-align: center; color: var(--azul); font-size: 7pt; font-weight: 600; }
.repo .qr svg { width: 100%; height: auto; display: block; }
.integrantes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; }
.integrante { border-radius: 3mm; border: 1px solid #d6dfe8; overflow: hidden; }
.integrante .top { background: var(--c); color: #fff; padding: 3.5mm 4mm; display: flex; gap: 3mm; align-items: center; }
.integrante .ini { width: 11mm; height: 11mm; border-radius: 50%; background: rgba(255,255,255,.2); display: grid; place-items: center; font-family: 'Spartan'; font-size: 15pt; font-weight: 700; }
.integrante b { font-family: 'Spartan'; font-size: 11.5pt; display: block; }
.integrante .top span { font-size: 8pt; opacity: .9; }
.integrante p { margin: 0; padding: 3mm 4mm; font-size: 8.4pt; color: #3c4e60; }
.nota-equipo { margin-top: 4mm; font-size: 8pt; color: var(--gris); }

/* índice por integrante */
.indice { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4mm; }
.col h3 { margin: 0 0 2mm; font-size: 11pt; color: #fff; background: var(--c); padding: 2mm 3mm; border-radius: 2mm; }
.col ol { margin: 0; padding-left: 0; list-style: none; counter-reset: n; }
.col li { font-size: 7.5pt; line-height: 1.25; padding: .9mm 0; border-bottom: 1px dotted #ccd6e0; break-inside: avoid; }
.col li a { color: var(--tinta); }
.col li small { color: var(--gris); font-size: 6.6pt; }

/* categorías y tarjetas */
.categoria { break-before: page; }
.cat-cab { position: relative; background: linear-gradient(100deg, var(--azul) 0%, #064f84 60%, #0b6aa6 100%); color: #fff; border-radius: 3mm;
           padding: 4mm 6mm; margin-bottom: 4.5mm; overflow: hidden; height: 24mm; }
.cat-cab .num { font-family: 'Spartan'; font-size: 27pt; font-weight: 700; color: #ffd27a; line-height: 1; float: left; margin-right: 5mm; }
.cat-cab h2 { margin: .5mm 0 .8mm; font-size: 15.5pt; line-height: 1.05; }
.cat-cab p { margin: 0; font-size: 8.8pt; color: #d5e3f0; max-width: 120mm; }
.cat-cab svg.esclusa { position: absolute; right: 0; bottom: 0; height: 24mm; opacity: .55; }
.rejilla { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }
.tarjeta { border: 1px solid #d3dde7; border-radius: 3mm; overflow: hidden; break-inside: avoid; height: 101mm; display: flex; flex-direction: column; background: #fff; }
.tarjeta .mini { height: 41mm; background: #0b3a5e; position: relative; flex: none; }
.tarjeta .mini img { width: 100%; height: 100%; object-fit: cover; display: block; }
.tarjeta .mini .ruta { position: absolute; left: 2.5mm; top: 2.5mm; background: rgba(0,32,58,.82); color: #fff; font-size: 6.8pt; padding: .6mm 2mm; border-radius: 1.2mm; letter-spacing: .04em; }
.icono { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2mm;
         background: linear-gradient(135deg, #003b66 0%, #0a5a96 60%, #1593c4 100%); }
.icono svg { width: 26mm; height: auto; }
.icono span { color: #cfe3f3; font-size: 7.6pt; letter-spacing: .1em; text-transform: uppercase; }
.tarjeta .cuerpo { padding: 3mm 4mm 3.2mm; display: flex; flex-direction: column; flex: 1; }
.chips { display: flex; flex-wrap: wrap; gap: 1.2mm; margin-bottom: 1.6mm; }
.chip { font-size: 6.9pt; font-weight: 600; color: #fff; background: var(--c); border-radius: 5mm; padding: .5mm 2.2mm; }
.tarjeta h3 { margin: 0 0 .8mm; font-size: 11.6pt; line-height: 1.12; color: var(--azul); }
.tec { font-size: 7.3pt; color: var(--agua); font-weight: 600; margin: 0 0 1.4mm; text-transform: uppercase; letter-spacing: .03em; }
.desc { margin: 0; font-size: 8.2pt; color: #33475b; }
.nota { margin: 1mm 0 0; font-size: 7.2pt; color: var(--gris); font-style: italic; }
.acciones { margin-top: auto; padding-top: 2mm; }
.btns { display: flex; gap: 1.6mm; flex-wrap: wrap; }
.btn { font-size: 7.3pt; font-weight: 600; border: 1.2px solid var(--azul2); color: var(--azul2); padding: 1mm 2.2mm; border-radius: 1.6mm; white-space: nowrap; }
.btn.prim { background: var(--azul); border-color: var(--azul); color: #fff; }
.extra { font-size: 7.1pt; color: var(--gris); margin-top: 1.4mm; }
.extra a { font-weight: 600; }

/* cierre */
.pasos { counter-reset: paso; display: grid; gap: 3mm; margin-bottom: 6mm; }
.paso { display: grid; grid-template-columns: 9mm 1fr; gap: 3mm; align-items: start; }
.paso::before { counter-increment: paso; content: counter(paso); width: 9mm; height: 9mm; border-radius: 50%; background: var(--azul); color: #fff;
                display: grid; place-items: center; font-family: 'Spartan'; font-weight: 700; font-size: 12pt; }
.paso b { display: block; font-size: 10pt; color: var(--azul); }
.paso p { margin: .5mm 0 0; font-size: 8.6pt; color: #33475b; }
code { font-family: Consolas, monospace; font-size: 8pt; background: #eef3f8; padding: 0 1mm; border-radius: 1mm; }
.dos { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }
.caja { border: 1px solid #d6dfe8; border-radius: 3mm; padding: 4mm; background: #f7fafc; }
.caja h3 { margin: 0 0 2mm; font-size: 11pt; color: var(--azul); }
.caja ul { margin: 0; padding-left: 4mm; }
.caja li { font-size: 8.4pt; margin-bottom: 1mm; }
.minichip { display: inline-block; font-size: 6.6pt; font-weight: 700; color: #fff; border-radius: 3mm; padding: 0 1.6mm; margin-right: .6mm; background: var(--c); }

@media screen {
  body { background: #e8eef4; }
  .portada, .hoja, .categoria, .contenido { width: 210mm; margin: 0 auto 8mm; background: #fff; }
  .hoja, .categoria { padding: 13mm 12mm; box-shadow: 0 2px 12px rgba(0,0,0,.12); }
  .tarjeta .mini img { transition: transform .2s; }
  @media (max-width: 820px) { .portada, .hoja, .categoria { width: 100%; } .rejilla, .indice, .integrantes, .botones-guia, .dos { grid-template-columns: 1fr; }
    .tarjeta { height: auto; } .repo { grid-template-columns: 1fr; } .portada { height: auto; min-height: 297mm; } }
}
"""

ESCLUSA = ('<svg class="esclusa" viewBox="0 0 220 100" preserveAspectRatio="xMaxYMax meet">'
           '<g fill="none" stroke="#9fd3ee" stroke-width="2">'
           '<path d="M0 92 H60 V70 H120 V48 H180 V26 H220"/>'
           '<path d="M60 92 V70 M120 70 V48 M180 48 V26" stroke-width="4" stroke="#ffd27a"/></g>'
           '<g fill="#1593c4" opacity=".7"><rect x="0" y="80" width="60" height="12"/><rect x="60" y="60" width="60" height="32"/>'
           '<rect x="120" y="38" width="60" height="54"/><rect x="180" y="16" width="40" height="76"/></g></svg>')


def chips(autores):
    return "".join(f'<span class="chip" style="--c:var(--{a})">{e(D.PERSONAS[a])}</span>' for a in autores)


def minichips(autores):
    return "".join(f'<span class="minichip" style="--c:var(--{a})">{a if a != "E" else "Eq."}</span>' for a in autores)


def tarjeta(i, p, mini, cat_nombre):
    slug = f"p{i:02d}"
    if mini:
        visual = f'<img src="{mini}" alt="">'
    else:
        visual = icono(p["img"][6:], cat_nombre)
    numero = p["ruta"].split("/")
    etiqueta = f"{numero[0][:2]} · {numero[1][:2]}"
    ver = p["ver"]
    t0, tipo0, d0 = ver[0]
    btns = [f'<a class="btn prim" href="{e(url_ver(p, tipo0, d0))}">▶ {e(t0)}</a>',
            f'<a class="btn" href="{e(url_repo(p))}">GitHub</a>',
            f'<a class="btn" href="{e(url_continuar(p))}">Continuarlo</a>']
    extra = ""
    if len(ver) > 1:
        extra = '<div class="extra">También: ' + " · ".join(f'<a href="{e(url_ver(p, t, d))}">{e(x)}</a>' for x, t, d in ver[1:]) + "</div>"
    nota = f'<p class="nota">{e(p["nota"])}</p>' if p.get("nota") else ""
    return (f'<article class="tarjeta" id="{slug}"><div class="mini">{visual}<span class="ruta">{etiqueta}</span></div>'
            f'<div class="cuerpo"><div class="chips">{chips(p["autores"])}</div><h3><a href="{e(url_repo(p))}" style="color:inherit">{e(p["titulo"])}</a></h3>'
            f'<p class="tec">{e(p["tec"])}</p><p class="desc">{e(p["desc"])}</p>{nota}'
            f'<div class="acciones"><div class="btns">{"".join(btns)}</div>{extra}</div></div></article>')


def cabecera(texto):
    return f'<div class="cabecera"><img src="img/logo_color.png" alt="Canal de Panamá"><span>{e(texto)}</span></div>'


def generar():
    os.makedirs(MINI, exist_ok=True)
    os.makedirs(os.path.join(AQUI, "img"), exist_ok=True)
    os.makedirs(os.path.join(AQUI, "fuentes"), exist_ok=True)
    shutil.copy2(FUENTE_TITULOS, os.path.join(AQUI, "fuentes", "LeagueSpartan.ttf"))
    shutil.copy2(L(LOGO_BLANCO), os.path.join(AQUI, "img", "logo_blanco.png"))
    shutil.copy2(LOGO_COLOR, os.path.join(AQUI, "img", "logo_color.png"))
    imagen_portada()

    cats = {c[0]: c for c in D.CATEGORIAS}
    minis = {}
    for i, p in enumerate(D.PROYECTOS, 1):
        if not os.path.isdir(L(os.path.join(PROY, p["ruta"].replace("/", os.sep)))):
            avisos.append(f"no existe la carpeta {p['ruta']}")
        minis[i] = miniatura(i, p)
    total = len(D.PROYECTOS)
    cuenta = {a: sum(1 for p in D.PROYECTOS if a in p["autores"]) for a in "JSKE"}

    h = [f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
         f'<title>Catálogo de proyectos INI 2026</title><style>{CSS}</style></head><body>']
    # portada
    h.append(f'''<section class="portada"><img class="logo" src="img/logo_blanco.png" alt="Canal de Panamá">
<div class="kicker">Práctica profesional 2026 · División de Ingeniería (INI)</div>
<h1>Catálogo de<br>proyectos</h1>
<div class="sub">Todo lo que construimos durante la práctica en la Autoridad del Canal de Panamá. Cada proyecto tiene un enlace
para verlo, otro a su carpeta en GitHub y otro con la guía para continuarlo.</div>
<div class="pie"><div class="equipo">
<div class="persona" style="--c:#5b9cf0"><b>Julián Fumarola</b><span>Aplicaciones y automatización</span></div>
<div class="persona" style="--c:#2fd1a2"><b>Saúl Barría</b><span>Datos, simulación y modelos 3D</span></div>
<div class="persona" style="--c:#ff9a4d"><b>Kelly Reyes</b><span>Pantallas, prototipos y manuales</span></div></div>
<div class="datos"><div>Autoridad del Canal de Panamá<br>División de Ingeniería · Diciembre de 2026<br><span style="font-size:7pt;opacity:.75">Portada: esclusas de Miraflores en el simulador Miraflores Locks</span></div>
<div class="cifras"><div><b>{total}</b>proyectos</div><div><b>{len(D.CATEGORIAS)}</b>áreas</div><div><b>3</b>practicantes</div></div></div></div></section>''')

    # cómo usar
    h.append('<section class="hoja">' + cabecera("Cómo usar este catálogo"))
    h.append('<h2 class="titulo">Cómo usar este catálogo</h2><p class="entrada">Los enlaces abren el trabajo en el navegador. '
             'No hace falta cuenta de GitHub ni iniciar sesión: el repositorio y el sitio son públicos.</p>')
    h.append('<div class="botones-guia">'
             '<div class="guia"><span class="btn prim">▶ Ver el trabajo</span><h3>Ver el trabajo</h3><p>Abre la aplicación, el juego, el manual, el informe o el video. '
             'Si el proyecto no se puede abrir en el navegador (por ejemplo, un programa de Windows o un tablero de Power BI), abre su ficha con capturas y explicación.</p></div>'
             '<div class="guia"><span class="btn">GitHub</span><h3>Revisar los archivos</h3><p>Muestra la carpeta del proyecto: entregable, código fuente, documentación y datos. '
             'Desde ahí se puede descargar cada archivo. El manual de OBS y LUMA con ESP32 tienen repositorio propio en la cuenta de Kelly Reyes.</p></div>'
             '<div class="guia"><span class="btn">Continuarlo</span><h3>Seguir el proyecto</h3><p>Abre <code>REPLICAR_CON_CLAUDE.md</code>: explica cómo reconstruir o mejorar el proyecto '
             'y trae un prompt listo para pegar en Claude Code.</p></div></div>')
    h.append(f'<div class="repo"><div><h3>Repositorio público</h3><p>Todos los proyectos, con su código y su documentación:</p>'
             f'<p><a href="{D.GITHUB}">{D.GITHUB.replace("https://", "")}</a></p>'
             f'<p>Catálogo en línea: <a href="{D.SITIO}/">{D.SITIO.replace("https://", "")}</a></p>'
             f'<p>Para descargarlo todo: botón «Code» → «Download ZIP», o <code style="background:#0a5a96;color:#fff">git clone {D.GITHUB}.git</code></p></div>'
             f'<div class="qr">{qr_svg(D.GITHUB)}Repositorio</div><div class="qr">{qr_svg(D.SITIO + "/")}Catálogo en línea</div></div>')
    h.append('<div class="integrantes">')
    for a, color, foco, texto in [
            ("J", "var(--J)", "Aplicaciones y automatización", "Power Apps y Power Automate (OPP-S, Gestión de Entregables, marcaciones, VMO), revisión de planos con visión artificial e informe final de la práctica."),
            ("S", "var(--S)", "Datos, simulación y modelos 3D", "SafePilot, tableros de horas hombre e INI, página de INI-PY, bóveda de planos, maquetas topográficas, el simulador de Miraflores y, con Kelly, LUMA con ESP32."),
            ("K", "var(--K)", "Pantallas, prototipos y manuales", "OBS Automation Manager, su manual interactivo y la red de pantallas, la Bitácora y el SIGSI, los manuales de la Form 3+ y la UltiMaker S5 y, con Saúl, LUMA con ESP32.")]:
        h.append(f'<div class="integrante" style="--c:{color}"><div class="top"><div class="ini">{D.PERSONAS[a][0]}</div><div><b>{D.PERSONAS[a]}</b>'
                 f'<span>{foco} · {cuenta[a]} proyectos</span></div></div><p>{texto}</p></div>')
    h.append('</div><p class="nota-equipo">La etiqueta <span class="minichip" style="--c:var(--E)">Equipo INI 2026</span> indica un trabajo hecho durante la práctica '
             'en el que no consta cuál de los tres lo llevó. Los proyectos en conjunto llevan el nombre de los tres.</p></section>')

    # índice por integrante
    h.append('<section class="hoja">' + cabecera("Proyectos por integrante"))
    h.append('<h2 class="titulo">Proyectos por integrante</h2><p class="entrada">Cada título lleva a su ficha dentro de este documento. '
             'Los trabajos en conjunto aparecen en la lista de cada participante.</p><div class="indice">')
    for a in "JSKE":
        h.append(f'<div class="col" style="--c:var(--{a})"><h3>{e(D.PERSONAS[a])}</h3><ol>')
        for i, p in enumerate(D.PROYECTOS, 1):
            if a in p["autores"]:
                otros = [D.PERSONAS[x].split()[0] for x in p["autores"] if x != a and x != "E"]
                extra = (" · con " + " y ".join(otros)) if otros else ""
                h.append(f'<li><a href="#p{i:02d}">{e(p["titulo"])}</a><small>{e(extra)}</small></li>')
        h.append('</ol></div>')
    h.append('</div></section>')

    # categorías
    i = 0
    for clave, nombre, texto in D.CATEGORIAS:
        h.append(f'<section class="categoria">{cabecera(nombre)}<div class="cat-cab"><div class="num">{clave[:2]}</div>'
                 f'<h2>{e(nombre)}</h2><p>{e(texto)}</p>{ESCLUSA}</div><div class="rejilla">')
        for j, p in enumerate(D.PROYECTOS, 1):
            if p["ruta"].startswith(clave + "/"):
                h.append(tarjeta(j, p, minis[j], nombre))
        h.append('</div></section>')

    # cierre
    h.append('<section class="hoja">' + cabecera("Cómo continuar un proyecto"))
    h.append('<h2 class="titulo">Cómo continuar un proyecto</h2><p class="entrada">Cada carpeta está pensada para que otra persona '
             'pueda retomar el trabajo, con o sin los autores.</p><div class="pasos">'
             '<div class="paso"><div><b>Abra la carpeta en GitHub</b><p>Lea su <code>README.md</code>: qué es, qué versión se incluye, cómo se usa y qué archivos se quedaron fuera.</p></div></div>'
             f'<div class="paso"><div><b>Descargue el proyecto</b><p>Con <code>git clone {D.GITHUB}.git</code> o con «Code» → «Download ZIP». El repositorio completo pesa unos 3,9 GB.</p></div></div>'
             '<div class="paso"><div><b>Siga la guía de continuación</b><p>Abra <code>REPLICAR_CON_CLAUDE.md</code> del proyecto y pegue su prompt en Claude Code: '
             'trae el contexto del equipo, las limitaciones del PC y las reglas de trabajo.</p></div></div>'
             '<div class="paso"><div><b>Archivos grandes</b><p>GitHub no acepta archivos de más de 100 MB (algunos instaladores, videos y compilaciones). '
             'Cada README dice cuáles son y dónde está el original; se pueden pedir a la División de Ingeniería.</p></div></div></div>')
    h.append('<div class="dos"><div class="caja"><h3>Otros aportes</h3><ul>')
    for a, t in D.OTROS:
        h.append(f'<li>{minichips(a)} {e(t)}</li>')
    h.append('</ul></div><div class="caja"><h3>Actividades extracurriculares</h3><ul>')
    for t, d in D.ACTIVIDADES.items():
        h.append(f'<li><b>{e(t)}:</b> {e(d)}</li>')
    h.append('</ul><p style="font-size:8pt;color:#5d6b7a;margin:2mm 0 0">Las fotos están en la '
             f'<a href="{url_ver(D.PROYECTOS[[p["ruta"] for p in D.PROYECTOS].index("08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/02_Presentacion_Practica_INI_2026")], "conv", "ENTREGABLE/Presentación práctica INI 2026 - Julián, Saúl y Kelly.pptx")}">presentación de la práctica</a>.</p></div></div>')
    h.append('<p style="margin-top:8mm;font-size:8pt;color:#5d6b7a">Proyectos de Julián Fumarola, Saúl Barría y Kelly Reyes, practicantes de la '
             'División de Ingeniería de la Autoridad del Canal de Panamá, 2026. Catálogo del 17 de diciembre de 2026.</p></section>')
    h.append('</body></html>')

    ruta_html = os.path.join(AQUI, NOMBRE + ".html")
    open(ruta_html, "w", encoding="utf-8").write("\n".join(h))
    # índice del sitio web
    shutil.copy2(ruta_html, os.path.join(AQUI, "index.html"))
    return ruta_html


def a_pdf(ruta_html):
    pdf = os.path.join(AQUI, NOMBRE + ".pdf")
    if os.path.exists(pdf):
        os.remove(pdf)
    perfil = tempfile.mkdtemp(prefix="edge_catalogo_")
    url = "file:///" + ruta_html.replace("\\", "/")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                    "--virtual-time-budget=20000", f"--user-data-dir={perfil}", f"--print-to-pdf={pdf}", url], check=False, timeout=300)
    shutil.rmtree(perfil, ignore_errors=True)
    if not os.path.exists(pdf):
        raise SystemExit("Edge no generó el PDF")
    shutil.copy2(pdf, os.path.join(REPO_LOCAL, NOMBRE + ".pdf"))
    return pdf


if __name__ == "__main__":
    r = generar()
    pdf = a_pdf(r)
    import fitz
    with fitz.open(pdf) as d:
        enlaces = sum(len(p.get_links()) for p in d)
        print(f"PDF: {pdf} · {d.page_count} páginas · {enlaces} enlaces · {os.path.getsize(pdf) / 1e6:.1f} MB")
    for a in avisos:
        print("  aviso:", a)
