# -*- coding: utf-8 -*-
"""Genera 05_PDF/Manual_Formlabs_Form_4_Editable.docx: versión editable (Word) de la guía resumida.

Convierte la misma composición que se imprime en PDF (../pdf_guia/guia_resumida.html, generada por generar_guia.js)
a un documento de Word con estilos reales (Título 1–3, listas, tablas con encabezado repetido, leyendas),
encabezado y pie de página con numeración, e índice automático.

El documento NO contiene el enlace del futuro manual web. Quedan preparados dos marcadores invisibles
(EnlaceManualWeb_Portada y EnlaceManualWeb_Cierre) para insertarlo después desde Word:
Insertar → Marcador → Ir a, y luego Insertar → Vínculo.

Requisitos: python-docx, Pillow, Chrome (para rasterizar el logotipo SVG y el diagrama LFD).
Opcional: Microsoft Word (COM) para actualizar el índice y exportar una vista previa en PDF.
Uso:  py -I generar_docx.py [--sin-word]
"""
import os, re, sys, subprocess, tempfile, shutil
from html.parser import HTMLParser
from PIL import Image
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
GUIA = os.path.normpath(os.path.join(AQUI, '..', 'pdf_guia'))
HTML = os.path.join(GUIA, 'guia_resumida.html')
MARCA = os.path.join(RAIZ, '02_Manual_Interactivo', 'assets', 'img', 'marca')
SALIDA = os.path.join(RAIZ, '05_PDF', 'Manual_Formlabs_Form_4_Editable.docx')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FUENTE = 'Segoe UI'
ANCHO = 7.0  # pulgadas útiles (carta, márgenes de 0,75")

AMB, AMB_OSC, AMB_TXT, AMB_CL = 'E99A17', 'B96808', '8F5005', 'FDF3E1'
NEGRO, GRAF, GRIS, LINEA, FONDO = '141414', '25272B', '5B5F66', 'DADDE2', 'F4F5F7'
TAGS = {'sds': ('FDECEA', 'B3261E'), 'tds': ('E8F0FA', '1F5FA8'), 'acp': ('FDF3E1', '8F5005'), 'op': ('F1EAFA', '6B3FA0'),
        'vf': ('FFF7DD', '8A6100'), 'tec': ('25272B', 'FFB42A')}
AVISOS = {'peligro': ('B3261E', 'FDECEA', 'FFFFFF'), 'adv': ('C25400', 'FFF1E5', 'FFFFFF'), 'prec': ('D4A000', 'FFF7DD', '141414'),
          'aviso': ('1F5FA8', 'E8F0FA', 'FFFFFF'), 'nota': ('1F5FA8', 'E8F0FA', 'FFFFFF')}


# ---------------------------------------------------------------- árbol HTML mínimo
class Nodo:
    def __init__(self, tag, attrs=None, padre=None):
        self.tag, self.attrs, self.hijos, self.padre = tag, dict(attrs or {}), [], padre

    @property
    def cls(self):
        return self.attrs.get('class', '').split()

    def texto(self):
        return ''.join(h if isinstance(h, str) else h.texto() for h in self.hijos)

    def elems(self, tag=None):
        return [h for h in self.hijos if isinstance(h, Nodo) and (tag is None or h.tag == tag)]


VACIOS = {'img', 'br', 'meta', 'link', 'hr', 'input', 'col', 'rect', 'path', 'circle', 'line', 'polygon', 'ellipse', 'stop'}


class Arbol(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo('raiz')
        self.act = self.raiz

    def handle_starttag(self, tag, attrs):
        n = Nodo(tag, attrs, self.act)
        self.act.hijos.append(n)
        if tag not in VACIOS:
            self.act = n

    def handle_startendtag(self, tag, attrs):
        self.act.hijos.append(Nodo(tag, attrs, self.act))

    def handle_endtag(self, tag):
        n = self.act
        while n is not None and n.tag != tag:
            n = n.padre
        if n is not None and n.padre is not None:
            self.act = n.padre

    def handle_data(self, data):
        if self.act.tag not in ('style', 'title', 'script'):
            self.act.hijos.append(data)


# ---------------------------------------------------------------- utilidades OOXML
def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def sombrear_run(run, fill):
    rpr = run._r.get_or_add_rPr()
    rpr.append(el('w:shd', val='clear', color='auto', fill=fill))


def sombrear_parrafo(p, fill):
    p._p.get_or_add_pPr().append(el('w:shd', val='clear', color='auto', fill=fill))


def borde_parrafo(p, **lados):  # lados: left=('E99A17', 24, 6)
    ppr = p._p.get_or_add_pPr()
    b = ppr.find(qn('w:pBdr'))
    if b is None:
        b = el('w:pBdr')
        ppr.append(b)
    for lado in ('top', 'left', 'bottom', 'right'):
        if lado in lados:
            color, sz, space = lados[lado]
            b.append(el('w:' + lado, val='single', sz=sz, space=space, color=color))


def sombrear_celda(celda, fill):
    tcpr = celda._tc.get_or_add_tcPr()
    tcpr.append(el('w:shd', val='clear', color='auto', fill=fill))


def bordes_celda(celda, **lados):
    tcpr = celda._tc.get_or_add_tcPr()
    b = el('w:tcBorders')
    for lado in ('top', 'left', 'bottom', 'right'):
        if lado in lados:
            v = lados[lado]
            b.append(el('w:' + lado, val='nil') if v is None else el('w:' + lado, val='single', sz=v[1], space=0, color=v[0]))
    tcpr.append(b)


def margenes_celda(celda, sup=40, izq=80, inf=40, der=80):
    tcpr = celda._tc.get_or_add_tcPr()
    m = el('w:tcMar')
    for lado, v in (('top', sup), ('left', izq), ('bottom', inf), ('right', der)):
        m.append(el('w:' + lado, w=v, type='dxa'))
    tcpr.append(m)


def bordes_tabla(tabla, color=LINEA, sz=4, interior=True, exterior=True):
    tblpr = tabla._tbl.tblPr
    b = el('w:tblBorders')
    for lado in ('top', 'left', 'bottom', 'right'):
        b.append(el('w:' + lado, val='single', sz=sz, space=0, color=color) if exterior else el('w:' + lado, val='nil'))
    for lado in ('insideH', 'insideV'):
        b.append(el('w:' + lado, val='single', sz=sz, space=0, color=color) if interior else el('w:' + lado, val='nil'))
    tblpr.append(b)


def anchos_tabla(tabla, anchos_in):
    tabla.autofit = False
    tblpr = tabla._tbl.tblPr
    tblpr.append(el('w:tblLayout', type='fixed'))
    tw = tblpr.find(qn('w:tblW'))
    if tw is None:
        tw = el('w:tblW')
        tblpr.append(tw)
    tw.set(qn('w:w'), str(int(sum(anchos_in) * 1440)))
    tw.set(qn('w:type'), 'dxa')
    grid = tabla._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn('w:gridCol'))):
        gc.set(qn('w:w'), str(int(anchos_in[i] * 1440)))
    for fila in tabla.rows:
        for i, c in enumerate(fila.cells):
            if i < len(anchos_in):
                c.width = Inches(anchos_in[i])


def encabezado_repetido(fila):
    trpr = fila._tr.get_or_add_trPr()
    trpr.append(el('w:tblHeader', val='true'))


def no_partir_fila(fila):
    fila._tr.get_or_add_trPr().append(el('w:cantSplit', val='true'))


def campo(parrafo, instr, valor='1', run_fmt=None):
    r = parrafo.add_run()
    if run_fmt:
        run_fmt(r)
    r._r.append(el('w:fldChar', fldCharType='begin'))
    r2 = parrafo.add_run()
    if run_fmt:
        run_fmt(r2)
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = ' %s ' % instr
    r2._r.append(it)
    r3 = parrafo.add_run()
    r3._r.append(el('w:fldChar', fldCharType='separate'))
    r4 = parrafo.add_run(valor)
    if run_fmt:
        run_fmt(r4)
    r5 = parrafo.add_run()
    r5._r.append(el('w:fldChar', fldCharType='end'))


def hipervinculo(parrafo, url, texto, tam=None):
    rid = parrafo.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement('w:hyperlink')
    h.set(qn('r:id'), rid)
    r = OxmlElement('w:r')
    rpr = OxmlElement('w:rPr')
    rpr.append(el('w:color', val=AMB_TXT))
    if tam:
        rpr.append(el('w:sz', val=int(tam * 2)))
    r.append(rpr)
    t = OxmlElement('w:t')
    t.set(qn('xml:space'), 'preserve')
    t.text = texto
    r.append(t)
    h.append(r)
    parrafo._p.append(h)


_bm = [900]


def marcador(parrafo, nombre):
    _bm[0] += 1
    parrafo._p.append(el('w:bookmarkStart', id=_bm[0], name=nombre))
    parrafo._p.append(el('w:bookmarkEnd', id=_bm[0]))


# ---------------------------------------------------------------- documento y estilos
def preparar_documento():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.left_margin = sec.right_margin = Inches(0.75)
    sec.top_margin, sec.bottom_margin = Inches(0.8), Inches(0.8)
    sec.header_distance = sec.footer_distance = Inches(0.4)
    st = doc.styles
    normal = st['Normal']
    normal.font.name, normal.font.size = FUENTE, Pt(10)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), FUENTE)
    normal.element.rPr.append(el('w:lang', val='es-PA'))
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.12
    for nombre, tam, color, antes, despues in (('Heading 1', 16, NEGRO, 14, 6), ('Heading 2', 12, AMB_TXT, 10, 3), ('Heading 3', 10.5, GRAF, 8, 3), ('Title', 26, NEGRO, 0, 4)):
        s = st[nombre]
        s.font.name, s.font.size, s.font.bold = FUENTE, Pt(tam), True
        s.font.color.rgb = RGBColor.from_string(color)
        s.element.rPr.rFonts.set(qn('w:eastAsia'), FUENTE)
        s.element.rPr.rFonts.set(qn('w:ascii'), FUENTE)
        s.element.rPr.rFonts.set(qn('w:hAnsi'), FUENTE)
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(antes), Pt(despues)
        s.paragraph_format.keep_with_next = True
    h1 = st['Heading 1']
    h1p = h1.element.get_or_add_pPr()
    b = el('w:pBdr')
    b.append(el('w:left', val='single', sz=36, space=8, color=AMB))
    h1p.append(b)
    h1p.append(el('w:shd', val='clear', color='auto', fill=AMB_CL))
    h1.paragraph_format.left_indent = Inches(0.12)
    cap = st['Caption']
    cap.font.name, cap.font.size, cap.font.italic, cap.font.bold = FUENTE, Pt(8), False, False
    cap.font.color.rgb = RGBColor.from_string(GRIS)
    cap.paragraph_format.space_after = Pt(6)
    for n in ('List Bullet', 'List Number'):
        st[n].font.name = FUENTE
        st[n].paragraph_format.space_after = Pt(2)
    cp = doc.core_properties
    cp.title = 'Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento'
    cp.subject = 'Guía resumida de operación y mantenimiento de la impresora Formlabs Form 4. Versión 1.0. Material de consulta interna.'
    cp.author = 'División de Ingeniería — Autoridad del Canal de Panamá'
    cp.keywords = 'Formlabs, Form 4, LFD, PreForm, Form Wash, Form Cure, resina, mantenimiento'
    cp.comments = ('Documento editable generado desde los datos verificados del manual interactivo. El enlace del manual web aún no existe: '
                   'use los marcadores EnlaceManualWeb_Portada y EnlaceManualWeb_Cierre para insertarlo cuando esté publicado.')
    cp.language = 'es-PA'
    cp.category = 'Material de consulta interna'
    # Word pregunta si actualizar campos (índice) al abrir
    settings = doc.settings.element
    settings.append(el('w:updateFields', val='true'))
    return doc


def encabezado_y_pie(doc):
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    def gris(r, tam=7.5, neg=False, color=GRIS):
        r.font.size, r.font.bold = Pt(tam), neg
        r.font.color.rgb = RGBColor.from_string(color)
    p = sec.header.paragraphs[0]
    p.paragraph_format.tab_stops.add_tab_stop(Inches(ANCHO), WD_TAB_ALIGNMENT.RIGHT)
    gris(p.add_run('Manual Formlabs Form 4 — Guía resumida de operación y mantenimiento'), neg=True)
    gris(p.add_run('\tVersión 1.0 · Material de consulta interna'))
    borde_parrafo(p, bottom=(LINEA, 4, 4))
    f = sec.footer.paragraphs[0]
    f.paragraph_format.tab_stops.add_tab_stop(Inches(ANCHO), WD_TAB_ALIGNMENT.RIGHT)
    gris(f.add_run('División de Ingeniería · Autoridad del Canal de Panamá\t'))
    fmt = lambda r: gris(r, 8, True, AMB_TXT)
    fmt(f.add_run('Página '))
    campo(f, 'PAGE', '1', fmt)
    fmt(f.add_run(' de '))
    campo(f, 'NUMPAGES', '1', fmt)


# ---------------------------------------------------------------- imágenes
def rasterizar(html, png, ancho, alto, transparente=False):
    perfil = tempfile.mkdtemp(prefix='fl4_docx_')
    tmp = os.path.join(perfil, 'x.html')
    open(tmp, 'w', encoding='utf-8').write(html)
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--user-data-dir=' + perfil,
           '--force-device-scale-factor=2', '--window-size=%d,%d' % (ancho, alto), '--screenshot=' + png,
           '--default-background-color=' + ('00000000' if transparente else 'FFFFFFFF'), 'file:///' + tmp.replace('\\', '/')]
    subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    shutil.rmtree(perfil, ignore_errors=True)


def preparar_raster(html_guia, tmpdir):
    logo = os.path.join(tmpdir, 'formlabs-logo.png')
    svg = open(os.path.join(MARCA, 'formlabs-logo-negro.svg'), encoding='utf-8').read()
    rasterizar('<html><body style="margin:0;background:transparent"><div style="width:600px">' + svg.replace('<svg', '<svg style="width:600px;height:auto;display:block"', 1) + '</div></body></html>',
               logo, 600, 120, True)
    im = Image.open(logo)
    bb = im.getbbox()
    if bb:
        im.crop(bb).save(logo)
    lfd = None
    m = re.search(r'<svg viewBox="0 0 640 330" class="diagram">.*?</svg>', html_guia, re.S)
    if m:
        lfd = os.path.join(tmpdir, 'diagrama-lfd.png')
        css = '.l{font:11px "Segoe UI",sans-serif;fill:#141414}.s{font:9px "Segoe UI",sans-serif;fill:#5B5F66}'
        rasterizar('<html><head><style>body{margin:0}' + css + '</style></head><body>' + m.group(0).replace('class="diagram"', 'width="640" height="330"') + '</body></html>', lfd, 640, 330)
    return logo, lfd


def ruta_img(src):
    return os.path.normpath(os.path.join(GUIA, src))


def tam_imagen(path, max_w, max_h):
    with Image.open(path) as im:
        w, h = im.size
    ancho = min(max_w, max_h * w / h)
    return Inches(ancho)


# ---------------------------------------------------------------- conversión
ESP = re.compile(r'\s+')


class Conversor:
    def __init__(self, doc, lfd_png):
        self.doc, self.lfd = doc, lfd_png
        self.primera_sec = True
        self.n_img = self.n_tab = self.n_h1 = self.n_proc = 0
        self.num_base = None

    # --- texto en línea
    def run(self, p, texto, f):
        if not texto:
            return None
        r = p.add_run(texto)
        if f.get('b'):
            r.bold = True
        if f.get('i'):
            r.italic = True
        if f.get('sz'):
            r.font.size = Pt(f['sz'])
        if f.get('color'):
            r.font.color.rgb = RGBColor.from_string(f['color'])
        if f.get('mono'):
            r.font.name = 'Consolas'
        return r

    def etiqueta(self, p, texto, tipo, f):
        fill, color = TAGS.get(tipo, ('EEEEEE', GRIS))
        p.add_run(' ')
        r = p.add_run('\u00a0' + texto.upper() + '\u00a0')
        r.bold = True
        r.font.size = Pt(max(6, (f.get('sz') or 10) - 2.5))
        r.font.color.rgb = RGBColor.from_string(color)
        sombrear_run(r, fill)

    def linea(self, p, nodo, f, saltar=()):
        for h in nodo.hijos:
            if isinstance(h, str):
                t = ESP.sub(' ', h)
                if not p.runs and not t.strip():
                    continue
                if not p.runs:
                    t = t.lstrip()
                self.run(p, t, f)
                continue
            c = h.cls
            if h.tag in saltar or (set(c) & set(saltar)):
                continue
            if h.tag == 'br':
                p.add_run().add_break()
            elif h.tag in ('b', 'strong'):
                self.linea(p, h, dict(f, b=True), saltar)
            elif h.tag in ('i', 'em'):
                self.linea(p, h, dict(f, i=True), saltar)
            elif h.tag == 'a':
                hipervinculo(p, h.attrs.get('href', ''), ESP.sub(' ', h.texto()).strip(), f.get('sz'))
            elif h.tag == 'img' or h.tag == 'svg':
                continue
            elif h.tag == 'span':
                if 'tg' in c:
                    self.etiqueta(p, h.texto().strip(), next((x for x in c if x != 'tg'), ''), f)
                elif 'da' in c:
                    p.add_run().add_break()
                    self.linea(p, h, dict(f, color=GRIS, sz=max(6.5, (f.get('sz') or 10) - 1.5), b=False), saltar)
                elif 'mono' in c:
                    self.linea(p, h, dict(f, mono=True), saltar)
                elif 'ok' in c:
                    self.linea(p, h, dict(f, b=True, color='1E7B45'), saltar)
                elif 'muted' in c or 'cr' in c:
                    self.linea(p, h, dict(f, color=GRIS), saltar)
                elif 'sn' in c or 'num' in c:
                    self.run(p, h.texto().strip() + ' ', dict(f, color=AMB_OSC, b=True))
                elif 'pm' in c or 'ref' in c:
                    self.run(p, '  ·  ' + h.texto().strip(), dict(f, color=GRIS, sz=8, b=False))
                elif 'pg' in c:
                    continue
                else:
                    self.linea(p, h, f, saltar)
            else:
                self.linea(p, h, f, saltar)

    # --- bloques
    def parrafo(self, cont, estilo=None):
        if hasattr(cont, 'paragraphs') and not hasattr(cont, 'sections'):  # celda
            ps = cont.paragraphs
            if len(ps) == 1 and not ps[0].runs and not ps[0]._p.findall(qn('w:hyperlink')) and not getattr(cont, '_usada', False):
                cont._usada = True
                if estilo:
                    ps[0].style = estilo
                return ps[0]
        return cont.add_paragraph(style=estilo)

    def bloque(self, n, cont, f=None):
        f = f or {}
        if isinstance(n, str):
            if n.strip():
                self.run(self.parrafo(cont), ESP.sub(' ', n).strip(), f)
            return
        c, t = n.cls, n.tag
        if t == 'section':
            if 'cover' in c or 'tocp' in c:
                return
            for h in n.hijos:
                self.bloque(h, cont, f)
        elif t == 'h2':
            p = cont.add_paragraph(style='Heading 1')
            self.n_h1 += 1
            if self.primera_sec or 'np' in (n.padre.cls if n.padre else []):
                p.paragraph_format.page_break_before = True
            self.primera_sec = False
            self.linea(p, n, {})
        elif t == 'h3':
            p = self.parrafo(cont, 'Heading 2')
            self.linea(p, n, {})
        elif t == 'h4':
            p = self.parrafo(cont, 'Heading 3')
            self.linea(p, n, {})
        elif t == 'p':
            p = self.parrafo(cont)
            g = dict(f)
            if set(c) & {'src', 'meta', 'small', 'muted', 'intro'}:
                g.update(color=GRIS)
                if set(c) & {'src', 'small'}:
                    g.update(sz=7.5)
                elif 'meta' in c:
                    g.update(sz=8.5)
            self.linea(p, n, g)
            if 'cierre' in (n.padre.cls if n.padre else []):
                marcador(p, 'EnlaceManualWeb_Cierre')
        elif t == 'ul':
            chk = 'chk' in c
            for li in n.elems('li'):
                if chk:
                    p = self.parrafo(cont)
                    p.paragraph_format.left_indent = Inches(0.25)
                    p.paragraph_format.first_line_indent = Inches(-0.2)
                    p.paragraph_format.space_after = Pt(2)
                    self.run(p, '☐  ', dict(f, color=AMB_OSC))
                else:
                    p = self.parrafo(cont, 'List Bullet')
                self.linea(p, li, f)
        elif t == 'ol':
            num = self.nueva_numeracion()
            for li in n.elems('li'):
                p = self.parrafo(cont, 'List Number')
                if num is not None:
                    numpr = p._p.get_or_add_pPr().get_or_add_numPr()
                    numpr.get_or_add_ilvl().val = 0
                    numpr.get_or_add_numId().val = num
                self.linea(p, li, f)
        elif t == 'table':
            self.tabla(n, cont)
        elif t == 'figure':
            self.figura(n, cont, ANCHO * 0.62, 2.6)
        elif t == 'svg':
            if self.lfd:
                p = self.parrafo(cont)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(self.lfd, width=Inches(5.6))
                self.leyenda(cont, 'Diagrama simplificado del principio LFD (ilustración propia de la ACP, no a escala).')
                self.n_img += 1
        elif t == 'div':
            if 'av' in c:
                self.aviso(n, cont)
            elif 'figs' in c or 'thumbs' in c:
                self.rejilla(n, cont, 'thumbs' in c)
            elif 'proc' in c:
                self.n_proc += 1
                for h in n.hijos:
                    self.bloque(h, cont, f)
            else:
                for h in n.hijos:
                    self.bloque(h, cont, f)
        elif t in ('a', 'b', 'span', 'strong'):
            p = self.parrafo(cont)
            self.linea(p, self._envolver(n), f)
        else:
            for h in n.hijos:
                self.bloque(h, cont, f)

    def _envolver(self, n):
        w = Nodo('x')
        w.hijos = [n]
        return w

    def nueva_numeracion(self):
        try:
            numbering = self.doc.part.numbering_part.numbering_definitions._numbering
            if self.num_base is None:
                ppr = self.doc.styles['List Number'].element.pPr
                base = ppr.numPr.numId.val
                for num in numbering.findall(qn('w:num')):
                    if num.get(qn('w:numId')) == str(base):
                        self.num_base = num.find(qn('w:abstractNumId')).get(qn('w:val'))
            nuevo = numbering.add_num(int(self.num_base))
            nuevo.add_lvlOverride(ilvl=0).add_startOverride(1)
            return nuevo.numId
        except Exception:
            return None

    def leyenda(self, cont, texto):
        p = self.parrafo(cont, 'Caption')
        self.run(p, texto, {})
        return p

    def figura(self, n, cont, max_w, max_h, centrada=True):
        img = next((h for h in n.elems('img')), None)
        if img is None:
            return
        path = ruta_img(img.attrs.get('src', ''))
        if not os.path.exists(path):
            return
        p = self.parrafo(cont)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True
        if centrada:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=tam_imagen(path, max_w, max_h))
        self.n_img += 1
        cap = next((h for h in n.elems('figcaption')), None)
        if cap is not None:
            q = self.parrafo(cont, 'Caption')
            if centrada:
                q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self.linea(q, cap, {'sz': 8, 'color': GRIS})

    def rejilla(self, n, cont, mini):
        figs = n.elems('figure')
        if not figs:
            return
        cols = 4 if mini else min(len(figs), 3 if len(figs) >= 3 else 2)
        filas = (len(figs) + cols - 1) // cols
        tab = cont.add_table(rows=filas, cols=cols)
        tab.alignment = WD_TABLE_ALIGNMENT.CENTER
        bordes_tabla(tab, exterior=False, interior=False)
        w = ANCHO / cols
        anchos_tabla(tab, [w] * cols)
        for i, fg in enumerate(figs):
            celda = tab.cell(i // cols, i % cols)
            margenes_celda(celda, 20, 40, 20, 40)
            self.figura(fg, celda, w - 0.15, 1.15 if mini else 2.3)
        self.n_tab += 0

    def aviso(self, n, cont):
        nivel = next((x for x in n.cls if x in AVISOS), 'nota')
        borde, fondo, txt = AVISOS[nivel]
        p = self.parrafo(cont)
        sombrear_parrafo(p, fondo)
        borde_parrafo(p, left=(borde, 24, 6))
        p.paragraph_format.left_indent = Inches(0.1)
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(3), Pt(6)
        p.paragraph_format.keep_together = True
        s = next((h for h in n.elems('span') if 's' in h.cls), None)
        if s is not None:
            r = p.add_run('\u00a0' + s.texto().strip() + '\u00a0')
            r.bold, r.font.size = True, Pt(8)
            r.font.color.rgb = RGBColor.from_string(txt)
            sombrear_run(r, borde)
            p.add_run('  ')
        self.linea(p, n, {'sz': 9.5}, saltar=('s',))

    def tabla(self, n, cont):
        cab = []
        thead = next((h for h in n.elems('thead')), None)
        if thead is not None:
            tr = thead.elems('tr')
            if tr:
                cab = tr[0].elems('th')
        tbody = next((h for h in n.elems('tbody')), n)
        filas = tbody.elems('tr')
        ncol = max([len(cab)] + [len(r.elems('td')) for r in filas if 'grp' not in r.cls] + [1])
        compacta = 'compact' in n.cls or ncol >= 4
        tam = 7.5 if compacta else 8.5
        # anchos proporcionales a la longitud media del contenido
        largos = [0.0] * ncol
        for r in filas:
            tds = r.elems('td')
            if len(tds) != ncol:
                continue
            for i, td in enumerate(tds):
                largos[i] += min(len(ESP.sub(' ', td.texto())), 220)
        for i, th in enumerate(cab):
            largos[i] = max(largos[i], len(th.texto()) * 3 * max(1, len(filas) / 10))
        # ancho mínimo: la palabra más larga de cada columna no debe partirse
        cw = 0.064 * tam / 7.5
        minw = [0.45] * ncol
        for r in filas + ([Nodo('tr')] if False else []):
            tds = r.elems('td')
            if len(tds) != ncol:
                continue
            for i, td in enumerate(tds):
                pal = max([len(x) for x in ESP.sub(' ', td.texto()).split(' ')] + [0])
                minw[i] = max(minw[i], min(pal, 18) * cw * (1.15 if 'k' in td.cls else 1) + 0.18)
        for i, th in enumerate(cab):
            pal = max([len(x) for x in ESP.sub(' ', th.texto()).split(' ')] + [0])
            minw[i] = max(minw[i], min(pal, 18) * cw * 1.12 + 0.18)
        if sum(minw) >= ANCHO:
            anchos = [a * ANCHO / sum(minw) for a in minw]
        else:
            resto = ANCHO - sum(minw)
            extra = [max(0.0, x) for x in largos]
            tot = sum(extra) or 1
            anchos = [minw[i] + resto * extra[i] / tot for i in range(ncol)]
        tab = cont.add_table(rows=0, cols=ncol)
        tab.alignment = WD_TABLE_ALIGNMENT.CENTER
        bordes_tabla(tab, LINEA, 4, interior=True, exterior=True)
        if cab:
            fila = tab.add_row()
            encabezado_repetido(fila)
            for i, th in enumerate(cab):
                celda = fila.cells[i]
                sombrear_celda(celda, GRAF)
                bordes_celda(celda, bottom=(AMB, 12))
                margenes_celda(celda)
                p = self.parrafo(celda)
                self.linea(p, th, {'b': True, 'color': 'FFFFFF', 'sz': tam})
        par = 0
        for r in filas:
            fila = tab.add_row()
            no_partir_fila(fila)
            tds = r.elems('td')
            if 'grp' in r.cls:
                celda = fila.cells[0].merge(fila.cells[ncol - 1]) if ncol > 1 else fila.cells[0]
                sombrear_celda(celda, AMB_CL)
                margenes_celda(celda)
                p = self.parrafo(celda)
                self.linea(p, tds[0] if tds else r, {'b': True, 'color': AMB_TXT, 'sz': tam + 0.5})
                par = 0
                continue
            par += 1
            for i in range(ncol):
                celda = fila.cells[i]
                margenes_celda(celda)
                if par % 2 == 0:
                    sombrear_celda(celda, FONDO)
                if i < len(tds):
                    td = tds[i]
                    p = self.parrafo(celda)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.0
                    g = {'sz': tam}
                    if 'k' in td.cls:
                        g['b'] = True
                    if 'ck' in td.cls:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        g['color'] = AMB_OSC
                    self.linea(p, td, g)
        anchos_tabla(tab, anchos)
        sp = cont.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        self.n_tab += 1


# ---------------------------------------------------------------- portada e índice
def portada(doc, cv, raiz, logo_fl):
    cover = buscar(raiz, lambda x: x.tag == 'section' and 'cover' in x.cls)
    t = doc.add_table(rows=1, cols=3)
    bordes_tabla(t, exterior=False, interior=False)
    anchos_tabla(t, [1.9, 3.2, 1.9])
    c0, c1, c2 = t.rows[0].cells
    for c in (c0, c1, c2):
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    c0.paragraphs[0].add_run().add_picture(os.path.join(MARCA, 'logo-acp.png'), width=Inches(1.75))
    p = c1.paragraphs[0]
    r = p.add_run('División de Ingeniería')
    r.bold, r.font.size = True, Pt(11)
    p.add_run().add_break()
    r = p.add_run('Autoridad del Canal de Panamá')
    r.font.size, r.font.color.rgb = Pt(9), RGBColor.from_string(GRIS)
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.add_run().add_picture(logo_fl, width=Inches(1.3))
    sep = doc.add_paragraph()
    borde_parrafo(sep, bottom=(AMB, 18, 1))
    sep.paragraph_format.space_after = Pt(10)
    # banda oscura
    b = doc.add_table(rows=1, cols=2)
    bordes_tabla(b, exterior=False, interior=False)
    anchos_tabla(b, [3.6, 3.4])
    izq, der = b.rows[0].cells
    for c in (izq, der):
        sombrear_celda(c, NEGRO)
        margenes_celda(c, 260, 260, 260, 200)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    def linea_banda(texto, tam, color, neg=False, despues=4):
        q = izq.add_paragraph() if izq.paragraphs[0].runs else izq.paragraphs[0]
        rr = q.add_run(texto)
        rr.font.size, rr.bold = Pt(tam), neg
        rr.font.color.rgb = RGBColor.from_string(color)
        q.paragraph_format.space_after = Pt(despues)
        return q
    linea_banda('IMPRESIÓN 3D DE RESINA · LOW FORCE DISPLAY™', 8, 'FFB42A', True, 8)
    linea_banda('Manual Formlabs Form 4', 26, 'FFFFFF', True, 6)
    linea_banda('Guía resumida de operación y mantenimiento', 13, 'E4E5E8', False, 10)
    linea_banda('Tecnología LFD (Low Force Display)  ·  Software PreForm  ·  Form Wash · Form Cure', 8.5, 'FFB42A', True, 0)
    foto = buscar(cover, lambda x: x.tag == 'img' and x.attrs.get('src', '').startswith('img/'))
    if foto is not None and os.path.exists(ruta_img(foto.attrs['src'])):
        q = der.paragraphs[0]
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.add_run().add_picture(ruta_img(foto.attrs['src']), width=Inches(3.0))
        q2 = der.add_paragraph()
        q2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = q2.add_run('Fotografía oficial © Formlabs')
        rr.font.size, rr.font.color.rgb = Pt(7), RGBColor.from_string('C9CDD3')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    # datos
    datos = [(c.elems('b')[0].texto(), ESP.sub(' ', c.texto()[len(c.elems('b')[0].texto()):]).strip()) for c in buscar_todos(cover, lambda x: x.tag == 'div' and 'caja' in x.cls and x.elems('b'))]
    if datos:
        d = doc.add_table(rows=1, cols=len(datos))
        bordes_tabla(d, LINEA, 4, interior=True, exterior=True)
        anchos_tabla(d, [ANCHO / len(datos)] * len(datos))
        for i, (k, v) in enumerate(datos):
            c = d.rows[0].cells[i]
            bordes_celda(c, top=(AMB, 18))
            margenes_celda(c, 80, 100, 80, 100)
            q = c.paragraphs[0]
            rr = q.add_run(k)
            rr.bold, rr.font.size = True, Pt(9)
            q.add_run().add_break()
            rr = q.add_run(v)
            rr.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    # bloques del contenido
    bls = buscar_todos(cover, lambda x: x.tag == 'div' and 'bl' in x.cls)
    if bls:
        tb = doc.add_table(rows=2, cols=3)
        bordes_tabla(tb, LINEA, 4, interior=True, exterior=True)
        anchos_tabla(tb, [ANCHO / 3] * 3)
        for i, bl in enumerate(bls[:6]):
            c = tb.cell(i // 3, i % 3)
            margenes_celda(c, 80, 100, 80, 100)
            q = c.paragraphs[0]
            rr = q.add_run(' ' + bl.elems('span')[0].texto() + ' ')
            rr.bold, rr.font.size = True, Pt(9)
            sombrear_run(rr, AMB)
            rr = q.add_run('  ' + bl.elems('b')[0].texto())
            rr.bold, rr.font.size = True, Pt(10)
            q2 = c.add_paragraph()
            rr = q2.add_run(ESP.sub(' ', bl.elems('p')[0].texto()).strip())
            rr.font.size, rr.font.color.rgb = Pt(8.5), RGBColor.from_string(GRIS)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    # flujo
    pasos = [ESP.sub(' ', s.texto()).strip() for s in buscar_todos(cover, lambda x: x.tag == 'span' and x.padre is not None and 'flujo' in x.padre.cls)]
    if pasos:
        fl = doc.add_table(rows=1, cols=len(pasos))
        bordes_tabla(fl, 'FFFFFF', 12, interior=True, exterior=False)
        anchos_tabla(fl, [ANCHO / len(pasos)] * len(pasos))
        for i, sp in enumerate(pasos):
            c = fl.rows[0].cells[i]
            sombrear_celda(c, FONDO)
            margenes_celda(c, 60, 50, 60, 50)
            q = c.paragraphs[0]
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rr = q.add_run(str(i + 1))
            rr.bold, rr.font.size = True, Pt(10)
            rr.font.color.rgb = RGBColor.from_string(AMB_OSC)
            q.add_run().add_break()
            rr = q.add_run(re.sub(r'^\d+', '', sp).strip())
            rr.bold, rr.font.size = True, Pt(7.5)
            rr.font.color.rgb = RGBColor.from_string(GRAF)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    # imágenes de portada
    # aviso y pie
    av = buscar(cover, lambda x: x.tag == 'div' and 'av' in x.cls)
    if av is not None:
        cv.aviso(av, doc)
    pie = buscar(cover, lambda x: x.tag == 'div' and 'pie' in x.cls)
    if pie is not None:
        q = doc.add_paragraph()
        borde_parrafo(q, top=(LINEA, 4, 4))
        rr = q.add_run(ESP.sub(' ', pie.texto()).strip())
        rr.font.size, rr.font.color.rgb = Pt(8), RGBColor.from_string(GRIS)
        marcador(q, 'EnlaceManualWeb_Portada')


def indice(doc):
    p = doc.add_paragraph()
    r = p.add_run('Contenido')
    r.bold, r.font.size = True, Pt(18)
    borde_parrafo(p, left=(AMB, 36, 8))
    sombrear_parrafo(p, AMB_CL)
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.page_break_before = True
    q2 = doc.add_paragraph()
    q2.paragraph_format.space_after = Pt(8)
    rr = q2.add_run('Las etiquetas de color indican el origen del dato: ')
    rr.font.size, rr.font.color.rgb = Pt(8), RGBColor.from_string(GRIS)
    for t, k in (('SDS', 'sds'), ('TDS', 'tds'), ('Recomendación ACP', 'acp'), ('Opcional', 'op'), ('Por verificar', 'vf'), ('Técnico autorizado', 'tec')):
        Conversor.etiqueta(None, q2, t, k, {'sz': 9})
    rr = q2.add_run('. El resto del contenido procede de la documentación oficial de Formlabs.')
    rr.font.size, rr.font.color.rgb = Pt(8), RGBColor.from_string(GRIS)
    q = doc.add_paragraph()
    campo(q, 'TOC \\o "1-1" \\h \\z \\u', 'Actualice el índice: clic derecho → Actualizar campo.')


def buscar(n, pred):
    for h in n.hijos:
        if isinstance(h, Nodo):
            if pred(h):
                return h
            r = buscar(h, pred)
            if r is not None:
                return r
    return None


def buscar_todos(n, pred, acc=None):
    acc = [] if acc is None else acc
    for h in n.hijos:
        if isinstance(h, Nodo):
            if pred(h):
                acc.append(h)
            buscar_todos(h, pred, acc)
    return acc


# ---------------------------------------------------------------- Word (opcional)
def actualizar_con_word(docx_path, pdf_vista=None):
    ps = ("$ErrorActionPreference='Stop'; $w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0; $d=$null;"
          "try { $d=$w.Documents.Open('%s',$false,$false,$false); try { $st=$d.Styles.Item(-20); $st.Font.Name='Segoe UI'; $st.Font.Size=9.5; $st.ParagraphFormat.SpaceBefore=0; $st.ParagraphFormat.SpaceAfter=2.5 } catch {}; foreach($t in $d.TablesOfContents){$t.Update()}; $d.Fields.Update() | Out-Null;"
          "$d.Save(); %s $n=$d.ComputeStatistics(2); Write-Output $n } finally { if($d){$d.Close(0)}; $w.Quit() }") % (
        docx_path.replace("'", "''"), ("$d.ExportAsFixedFormat('%s',17);" % pdf_vista.replace("'", "''")) if pdf_vista else '')
    r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print('Word no disponible o error al actualizar el índice:', (r.stderr or '')[:300])
        return None
    return r.stdout.strip()


def main():
    html = open(HTML, encoding='utf-8').read()
    a = Arbol()
    a.feed(html)
    tmpdir = tempfile.mkdtemp(prefix='fl4_docx_img_')
    logo_fl, lfd = preparar_raster(html, tmpdir)
    doc = preparar_documento()
    encabezado_y_pie(doc)
    cv = Conversor(doc, lfd)
    body = buscar(a.raiz, lambda x: x.tag == 'body')
    portada(doc, cv, body, logo_fl)
    indice(doc)
    # el primer párrafo vacío que crea python-docx al inicio se elimina
    secciones = [h for h in body.hijos if isinstance(h, Nodo) and h.tag == 'section' and 'sec' in h.cls]
    for s in secciones:
        cv.bloque(s, doc)
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    doc.save(SALIDA)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print('DOCX:', SALIDA, '| secciones:', cv.n_h1, '| tablas:', cv.n_tab, '| imágenes:', cv.n_img, '| procedimientos:', cv.n_proc,
          '| %.1f MB' % (os.path.getsize(SALIDA) / 1048576))
    if '--sin-word' not in sys.argv:
        vista = os.path.join(tempfile.gettempdir(), 'fl4_docx_vista.pdf') if '--vista' not in sys.argv else sys.argv[sys.argv.index('--vista') + 1]
        vista = os.path.normpath(vista)
        n = actualizar_con_word(SALIDA, vista)
        if n:
            print('Índice actualizado con Word · páginas:', n, '· vista previa:', vista)


if __name__ == '__main__':
    main()
