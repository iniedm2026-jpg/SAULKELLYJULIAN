# -*- coding: utf-8 -*-
"""Genera el documento editable «Manual_Modix_BIG_Meter_V4_Editable.docx» a partir de la misma plantilla
del PDF resumido (pdf_resumen/guia_resumida.html). Solo usa la biblioteca estándar de Python y PyMuPDF
(para convertir a PNG las ilustraciones SVG); escribe el formato Office Open XML directamente.

- Misma preparación que el PDF (generar_pdf.preparar): imágenes por clave con su código MDX-### y la
  ranura de la URL del manual web. Sin URL, el DOCX no contiene ningún enlace ni texto del manual web.
- El índice del HTML se sustituye por un campo de tabla de contenido de Word (se actualiza al abrir).
- Encabezados: h2 → Título 1 (nueva página), h3 → Título 2, h4 → Título 3.

Uso:  py -I generar_docx.py [--url https://...] [--salida archivo.docx]
"""
import datetime
import io
import os
import re
import struct
import sys
import zipfile
from html import escape as _esc
from html.parser import HTMLParser

AQUI = os.path.dirname(os.path.abspath(__file__))
PDFDIR = os.path.join(AQUI, 'pdf_resumen')
sys.dont_write_bytecode = True  # no deja __pycache__ en el proyecto
sys.path.insert(0, PDFDIR)
import generar_pdf  # noqa: E402  (misma preparación que el PDF)

RAIZ = generar_pdf.RAIZ
SALIDA_DEF = os.path.join(RAIZ, '05_PDF', 'Manual_Modix_BIG_Meter_V4_Editable.docx')
PROHIBIDO_SIN_URL = generar_pdf.PROHIBIDO_SIN_URL

ROJO, GRAFITO, GRIS = 'C00000', '24272B', '5F6670'
ANCHO_UTIL = 6.5 * 914400  # EMU (carta con márgenes de 1 in)
EMU_PX = 9525

VACIOS = {'img', 'br', 'hr', 'meta', 'link', 'input', 'source', 'col', 'wbr', 'area', 'base'}
BLOQUES = {'p', 'div', 'section', 'article', 'header', 'footer', 'main', 'aside', 'nav', 'h1', 'h2', 'h3', 'h4', 'h5',
           'h6', 'ul', 'ol', 'li', 'table', 'figure', 'figcaption', 'blockquote', 'pre', 'hr', 'dl', 'dt', 'dd', 'thead',
           'tbody', 'tr', 'td', 'th', 'caption'}
OMITIR = {'style', 'script', 'head', 'title', 'noscript', 'template'}
# Clases del HTML que indican recuadros de aviso (se ajustan a la plantilla) → estilo de Word
AVISOS = [({'peligro', 'danger', 'av-peligro'}, 'AvisoPeligro'),
          ({'advertencia', 'warning', 'precaucion', 'caution', 'av-advertencia', 'av-precaucion'}, 'AvisoPrecaucion'),
          ({'importante', 'acp', 'av-acp'}, 'AvisoImportante'),
          ({'callout', 'aviso', 'av', 'nota', 'info', 'tip', 'consejo', 'recuadro', 'box', 'av-info', 'av-nota'}, 'AvisoInfo')]
CLASES_OMITIR = {'solo-con-url', 'no-docx', 'solo-pdf', 'toc-pg', 'toc-grupo', 'enl', 'rr'}
CLASES_INDICE = {'toc'}  # la primera lista del índice se sustituye por un campo TOC; las demás se omiten


# ---------------------------------------------------------------- árbol HTML
class Nodo:
    __slots__ = ('tag', 'attrs', 'hijos', 'padre', 'texto')

    def __init__(self, tag, attrs=None, padre=None, texto=None):
        self.tag, self.attrs, self.hijos, self.padre, self.texto = tag, dict(attrs or {}), [], padre, texto

    @property
    def clases(self):
        return set((self.attrs.get('class') or '').split())

    def texto_plano(self):
        if self.texto is not None:
            return self.texto
        return ''.join(h.texto_plano() for h in self.hijos)


class Arbol(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = Nodo('#raiz')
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
        while n is not self.raiz and n.tag != tag:
            n = n.padre
        if n is not self.raiz:
            self.act = n.padre

    def handle_data(self, data):
        self.act.hijos.append(Nodo('#texto', padre=self.act, texto=data))


# ---------------------------------------------------------------- utilidades OOXML
def x(s):
    s = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', s)
    return _esc(s, quote=True)


def tam_imagen(datos):
    if datos[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', datos[16:24])
    if datos[:2] == b'\xff\xd8':
        i = 2
        while i < len(datos):
            if datos[i] != 0xFF:
                i += 1
                continue
            marca = datos[i + 1]
            if marca in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack('>HH', datos[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack('>H', datos[i + 2:i + 4])[0]
    raise ValueError('Formato de imagen no reconocido')


class Docx:
    def __init__(self):
        self.medios = []      # (nombre, bytes)
        self.rels = []        # (rid, tipo, destino, externo)
        self.nums = []        # (numId, abstractId)
        self.id_dibujo = 0
        self.cache_img = {}

    def rel(self, tipo, destino, externo=False):
        rid = 'rId%d' % (len(self.rels) + 10)
        self.rels.append((rid, tipo, destino, externo))
        return rid

    def imagen(self, datos, ext):
        clave = hash(datos)
        if clave not in self.cache_img:
            nombre = 'img%03d.%s' % (len(self.medios) + 1, ext)
            self.medios.append((nombre, datos))
            self.cache_img[clave] = self.rel('http://schemas.openxmlformats.org/officeDocument/2006/relationships/image', 'media/' + nombre)
        return self.cache_img[clave]

    def hipervinculo(self, url):
        return self.rel('http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', url, True)

    def nueva_lista(self, ordenada):
        num = len(self.nums) + 1
        self.nums.append((num, 1 if ordenada else 0))
        return num

    def dibujo(self, rid, w_emu, h_emu, alt):
        self.id_dibujo += 1
        i = self.id_dibujo
        return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/>'
                '<wp:docPr id="%d" name="Imagen %d" descr="%s"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr>'
                '<pic:cNvPr id="%d" name="Imagen %d" descr="%s"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="%s"/>'
                '<a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
                % (w_emu, h_emu, i, i, x(alt), i, i, x(alt), rid, w_emu, h_emu))


# ---------------------------------------------------------------- conversión
class Conversor:
    def __init__(self, doc, base_dir, url):
        self.d = doc
        self.base = base_dir
        self.url = url
        self.svgs = []
        self.cuerpo = []
        self.portada = True     # hasta el primer h2
        self.estadist = {'imagenes': 0, 'tablas': 0, 'titulos': 0, 'avisos': 0}
        self.hay_indice = False

    # --- runs
    def runs(self, nodo, fmt=None):
        fmt = dict(fmt or {})
        out = []
        if nodo.texto is not None:
            t = nodo.texto if fmt.get('pre') else re.sub(r'\s+', ' ', nodo.texto)
            if t:
                out.append(('t', t, fmt))
            return out
        tag = nodo.tag
        if tag in OMITIR or (nodo.clases & CLASES_OMITIR):
            return out
        if tag == 'br':
            return [('br', None, fmt)]
        if tag == 'img':
            return [('img', nodo, fmt)]
        if tag in ('b', 'strong'):
            fmt['b'] = True
        elif tag in ('i', 'em', 'cite'):
            fmt['i'] = True
        elif tag in ('code', 'kbd', 'samp'):
            fmt['code'] = True
        elif tag == 'sup':
            fmt['sup'] = True
        elif tag == 'sub':
            fmt['sub'] = True
        elif tag == 'u':
            fmt['u'] = True
        elif tag == 'a' and (nodo.attrs.get('href') or '').startswith(('http://', 'https://', 'mailto:')):
            fmt['href'] = nodo.attrs['href']
        if 'cod' in nodo.clases:
            fmt['small'] = True
        if 'tg' in nodo.clases:  # etiqueta de origen (MODIX, ACP, POR VERIFICAR...)
            fmt['tag'] = True
            return [('t', ' ', {})] + [r for h in nodo.hijos for r in self.runs(h, fmt)] + [('t', ' ', {})]
        for h in nodo.hijos:
            out.extend(self.runs(h, fmt))
        return out

    def rpr(self, fmt, base=''):
        p = [base] if base else []
        if fmt.get('code'):
            p.append('<w:rStyle w:val="CodigoCar"/>')
        if fmt.get('href'):
            p.append('<w:rStyle w:val="Hipervinculo"/>')
        if fmt.get('b'):
            p.append('<w:b/>')
        if fmt.get('i'):
            p.append('<w:i/>')
        if fmt.get('u'):
            p.append('<w:u w:val="single"/>')
        if fmt.get('tag'):
            p.append('<w:b/><w:color w:val="%s"/><w:sz w:val="13"/><w:shd w:val="clear" w:color="auto" w:fill="F3F3F4"/>' % ROJO)
        if fmt.get('small'):
            p.append('<w:color w:val="%s"/><w:sz w:val="16"/>' % GRIS)
        if fmt.get('sup'):
            p.append('<w:vertAlign w:val="superscript"/>')
        if fmt.get('sub'):
            p.append('<w:vertAlign w:val="subscript"/>')
        return '<w:rPr>%s</w:rPr>' % ''.join(p) if p else ''

    def runs_xml(self, runs, rbase=''):
        # recorta espacios al inicio y al final del párrafo
        while runs and runs[0][0] == 't' and not runs[0][1].strip() and not runs[0][2].get('pre'):
            runs = runs[1:]
        while runs and runs[-1][0] == 't' and not runs[-1][1].strip() and not runs[-1][2].get('pre'):
            runs = runs[:-1]
        if runs and runs[0][0] == 't' and not runs[0][2].get('pre'):
            runs[0] = ('t', runs[0][1].lstrip(), runs[0][2])
        if runs and runs[-1][0] == 't' and not runs[-1][2].get('pre'):
            runs[-1] = ('t', runs[-1][1].rstrip(), runs[-1][2])
        out = []
        for tipo, val, fmt in runs:
            if tipo == 'br':
                out.append('<w:r><w:br/></w:r>')
            elif tipo == 'img':
                out.append(self.img_run(val, en_linea=True))
            else:
                partes = val.split('\n') if fmt.get('pre') else [val]
                xml = ''
                for j, parte in enumerate(partes):
                    if j:
                        xml += '<w:br/>'
                    xml += '<w:t xml:space="preserve">%s</w:t>' % x(parte)
                r = '<w:r>%s%s</w:r>' % (self.rpr(fmt, rbase), xml)
                if fmt.get('href'):
                    href = fmt['href']
                    if not self.url and any(t in href.lower() for t in ('github',)):
                        out.append(r)
                    else:
                        out.append('<w:hyperlink r:id="%s">%s</w:hyperlink>' % (self.d.hipervinculo(href), r))
                else:
                    out.append(r)
        return ''.join(out)

    def parrafo(self, runs, estilo=None, ppr_extra='', rbase=''):
        xml = self.runs_xml(list(runs), rbase)
        if not xml:
            return
        ppr = ('<w:pStyle w:val="%s"/>' % estilo if estilo else '') + ppr_extra
        self.cuerpo.append('<w:p>%s%s</w:p>' % ('<w:pPr>%s</w:pPr>' % ppr if ppr else '', xml))

    # --- imágenes
    def datos_img(self, nodo):
        if nodo.attrs.get('data-svg') is not None:
            import fitz
            svg = self.svgs[int(nodo.attrs['data-svg'])]
            d = fitz.open(stream=svg.encode('utf-8'), filetype='svg')
            pm = d[0].get_pixmap(dpi=150, alpha=False)
            return pm.tobytes('png'), 'png', pm.width / 1.5625, pm.height / 1.5625
        src = nodo.attrs.get('src') or ''
        if src.startswith('data:'):
            import base64
            cab, b64 = src.split(',', 1)
            datos = base64.b64decode(b64)
            ext = 'png' if 'png' in cab else 'jpeg'
        else:
            ruta = os.path.normpath(os.path.join(self.base, src.replace('/', os.sep)))
            datos = open(ruta, 'rb').read()
            ext = 'png' if ruta.lower().endswith('.png') else 'jpeg'
        w, h = tam_imagen(datos)
        return datos, ext, w, h

    def img_run(self, nodo, en_linea=False, ancho_max=None):
        datos, ext, w, h = self.datos_img(nodo)
        rid = self.d.imagen(datos, ext)
        alto_css = re.search(r'height:\s*(\d+)px', nodo.attrs.get('style', ''))
        if en_linea:
            alto = int(alto_css.group(1)) if alto_css else min(h, 40)
            w_emu, h_emu = int(w * alto / h * EMU_PX), int(alto * EMU_PX)
        else:
            maxw = ancho_max or ANCHO_UTIL * 0.6
            w_emu = min(maxw, w * EMU_PX * 0.75)
            w_emu = max(w_emu, min(maxw, ANCHO_UTIL * 0.4))
            h_emu = w_emu * h / w
            if h_emu > 4.6 * 914400:  # limita el alto
                h_emu = 4.6 * 914400
                w_emu = h_emu * w / h
        self.estadist['imagenes'] += 1
        return self.d.dibujo(rid, int(w_emu), int(h_emu), nodo.attrs.get('alt', ''))

    # --- bloques
    def bloques(self, nodo, ctx):
        pend = []

        def vaciar():
            if pend:
                self.parrafo(pend, ctx.get('pstyle'), ctx.get('ppr', ''))
                pend.clear()

        for h in nodo.hijos:
            if h.texto is not None or (h.tag not in BLOQUES and h.tag != 'img'):
                if h.tag in OMITIR or (h.texto is None and h.clases & CLASES_OMITIR):
                    continue
                pend.extend(self.runs(h, ctx.get('fmt')))
                continue
            if h.tag == 'img':
                # imagen suelta: en línea si es pequeña (logotipos), como figura si no
                if ctx.get('en_linea'):
                    pend.append(('img', h, {}))
                else:
                    vaciar()
                    self.cuerpo.append('<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>%s</w:p>' % self.img_run(h))
                continue
            vaciar()
            self.bloque(h, ctx)
        vaciar()

    def bloque(self, n, ctx):
        tag, cl = n.tag, n.clases
        if tag in OMITIR or cl & CLASES_OMITIR:
            return
        if cl & CLASES_INDICE:
            if not self.hay_indice:
                self.hay_indice = True
                self.indice()
            return
        if 'tit-pag' in cl and n.texto_plano().strip() == 'Contenido':
            return
        if 'tit-pag' in cl:
            self.parrafo(self.runs(n), 'TOCHeading')
            return
        if 'logos' in cl:  # logotipos de la portada: en línea y a 40 px de alto
            self.bloques(n, dict(ctx, en_linea=True))
            return
        if 'datos' in cl and self.portada:  # «Etiqueta: valor»
            for d in n.hijos:
                if d.texto is None:
                    r = []
                    for h in d.hijos:
                        r += self.runs(h, {'b': True} if h.tag == 'b' else None) + ([('t', ': ', {'b': True})] if h.tag == 'b' else [])
                    self.parrafo(r)
            return
        if 'sobre' in cl:
            self.parrafo(self.runs(n, {'b': True}), 'Sobretitulo')
            return
        if 'sub' in cl and self.portada:
            self.parrafo(self.runs(n), 'Subtitle')
            return
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            nivel = int(tag[1])
            if nivel == 1:
                estilo = 'Title'
            else:
                if nivel == 2:
                    self.portada = False
                estilo = 'Heading%d' % min(nivel - 1, 3)
                self.estadist['titulos'] += 1
            self.parrafo(self.runs(n), estilo)
            return
        if tag in ('ul', 'ol'):
            num = self.d.nueva_lista(tag == 'ol')
            nivel = ctx.get('nivel_lista', -1) + 1
            for li in n.hijos:
                if li.tag != 'li':
                    continue
                ctx2 = dict(ctx, nivel_lista=nivel, pstyle='ListParagraph',
                            ppr='<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>' % (min(nivel, 2), num))
                inicio = len(self.cuerpo)
                self.bloques(li, ctx2)
                # solo el primer párrafo del elemento lleva viñeta
                for j in range(inicio + 1, len(self.cuerpo)):
                    self.cuerpo[j] = self.cuerpo[j].replace(ctx2['ppr'], '<w:ind w:left="%d"/>' % (720 + 360 * nivel), 1)
            return
        if tag == 'table':
            self.tabla(n, ctx)
            return
        if tag == 'figure':
            self.figura(n, ctx)
            return
        if tag == 'pre':
            self.parrafo(self.runs(n, {'pre': True, 'code': False}), 'Codigo')
            return
        if tag == 'hr':
            self.cuerpo.append('<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="DADDE2"/></w:pBdr></w:pPr></w:p>')
            return
        if tag == 'blockquote':
            self.bloques(n, dict(ctx, pstyle='Cita'))
            return
        if tag == 'dt':
            self.parrafo(self.runs(n, {'b': True}), ctx.get('pstyle'))
            return
        estilo_aviso = None
        for conj, est in AVISOS:
            if cl & conj:
                estilo_aviso = est
                break
        if estilo_aviso and tag in ('div', 'aside', 'section', 'p') and not ctx.get('aviso'):
            self.estadist['avisos'] += 1
            if tag == 'p':
                self.parrafo(self.runs(n), estilo_aviso)
            else:
                self.bloques(n, dict(ctx, pstyle=estilo_aviso, aviso=True))
            return
        if tag == 'p' or tag == 'dd' or tag == 'figcaption' or tag == 'caption':
            if tag == 'p' and self.solo_imagenes(n):
                self.cuerpo.append('<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>%s</w:p>' % self.runs_xml(
                    [('img', i, {}) if i.tag == 'img' else ('t', ' ', {}) for i in n.hijos if i.tag == 'img']))
                return
            estilo = 'Caption' if tag in ('figcaption', 'caption') else ctx.get('pstyle')
            self.parrafo(self.runs(n, ctx.get('fmt')), estilo, ctx.get('ppr', '') if tag == 'p' else '')
            return
        # div, section, header, etc.: contenedor
        self.bloques(n, ctx)

    def solo_imagenes(self, n):
        return n.hijos and all(h.tag == 'img' or (h.texto is not None and not h.texto.strip()) for h in n.hijos) \
            and any(h.tag == 'img' for h in n.hijos)

    def figura(self, n, ctx):
        imgs = [h for h in self.recorrer(n) if h.tag == 'img']
        cap = [h for h in n.hijos if h.tag == 'figcaption']
        if len(imgs) > 1:
            ancho = ANCHO_UTIL * 0.9 / len(imgs)
            runs = ''.join(self.img_run(i, ancho_max=ancho) + '<w:r><w:t xml:space="preserve">  </w:t></w:r>' for i in imgs)
            self.cuerpo.append('<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>%s</w:p>' % runs)
        elif imgs:
            self.cuerpo.append('<w:p><w:pPr><w:pStyle w:val="Figura"/></w:pPr>%s</w:p>' % self.img_run(imgs[0]))
        for c in cap:
            self.parrafo(self.runs(c), 'Caption')

    def recorrer(self, n):
        for h in n.hijos:
            yield h
            if h.texto is None:
                yield from self.recorrer(h)

    def tabla(self, n, ctx):
        filas = []
        for h in self.recorrer(n):
            if h.tag == 'tr':
                filas.append(h)
        if not filas:
            return
        self.estadist['tablas'] += 1
        ncol = max(sum(int(c.attrs.get('colspan', 1)) for c in f.hijos if c.tag in ('td', 'th')) for f in filas)
        partes = ['<w:tbl><w:tblPr><w:tblStyle w:val="TablaManual"/><w:tblW w:w="5000" w:type="pct"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>']
        partes += ['<w:gridCol w:w="%d"/>' % (9360 // ncol)] * ncol
        partes.append('</w:tblGrid>')
        cuerpo_prev = self.cuerpo
        for f in filas:
            encabezado = f.padre.tag == 'thead' or all(c.tag == 'th' for c in f.hijos if c.tag in ('td', 'th'))
            partes.append('<w:tr>%s' % ('<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' if encabezado else '<w:trPr><w:cantSplit/></w:trPr>'))
            for c in f.hijos:
                if c.tag not in ('td', 'th'):
                    continue
                self.cuerpo = []
                fmt = {'b': True} if encabezado else None
                self.bloques(c, dict(ctx, pstyle='TablaTexto', fmt=fmt, ppr='', en_linea=True))
                cont = ''.join(self.cuerpo) or '<w:p><w:pPr><w:pStyle w:val="TablaTexto"/></w:pPr></w:p>'
                span = int(c.attrs.get('colspan', 1))
                tcpr = ('<w:gridSpan w:val="%d"/>' % span if span > 1 else '') + \
                       ('<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % GRAFITO if encabezado else '')
                if encabezado:
                    cont = cont.replace('<w:rPr>', '<w:rPr><w:color w:val="FFFFFF"/>').replace(
                        '<w:r><w:t', '<w:r><w:rPr><w:color w:val="FFFFFF"/><w:b/></w:rPr><w:t')
                partes.append('<w:tc><w:tcPr>%s</w:tcPr>%s</w:tc>' % (tcpr, cont))
            partes.append('</w:tr>')
        self.cuerpo = cuerpo_prev
        partes.append('</w:tbl>')
        self.cuerpo.append(''.join(partes))
        self.cuerpo.append('<w:p><w:pPr><w:spacing w:before="0" w:after="60"/></w:pPr></w:p>')

    def indice(self):
        self.cuerpo.append('<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Contenido</w:t></w:r></w:p>')
        self.cuerpo.append('<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-1" \\h \\z \\u </w:instrText></w:r>'
                           '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:color w:val="%s"/></w:rPr><w:t>Actualice el índice: clic derecho › Actualizar campo (o F9).</w:t></w:r>'
                           '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>' % GRIS)


# ---------------------------------------------------------------- partes fijas del paquete
def estilos():
    def p(sid, nombre, ppr='', rpr='', base='Normal', sig=None, tipo='paragraph', extra=''):
        return ('<w:style w:type="%s" w:styleId="%s"><w:name w:val="%s"/>%s%s%s<w:qFormat/>%s%s</w:style>'
                % (tipo, sid, nombre, '<w:basedOn w:val="%s"/>' % base if base else '', '<w:next w:val="%s"/>' % sig if sig else '',
                   extra, '<w:pPr>%s</w:pPr>' % ppr if ppr else '', '<w:rPr>%s</w:rPr>' % rpr if rpr else ''))

    def aviso(sid, nombre, borde, fondo):
        return p(sid, nombre, '<w:pBdr><w:left w:val="single" w:sz="24" w:space="8" w:color="%s"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="%s"/>'
                 '<w:spacing w:before="40" w:after="40"/><w:ind w:left="200" w:right="120"/>' % (borde, fondo))

    fuente = '<w:rFonts w:ascii="Segoe UI" w:hAnsi="Segoe UI" w:cs="Segoe UI" w:eastAsia="Segoe UI"/>'
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:docDefaults><w:rPrDefault><w:rPr>%s<w:sz w:val="20"/><w:szCs w:val="20"/><w:color w:val="1B1D21"/><w:lang w:val="es-PA"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="100" w:line="264" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>' % fuente
            + p('Normal', 'Normal', base=None)
            + p('Title', 'Title', '<w:spacing w:before="240" w:after="120"/>', '<w:b/><w:color w:val="%s"/><w:sz w:val="56"/>' % GRAFITO, sig='Normal')
            + p('Heading1', 'heading 1', '<w:keepNext/><w:pageBreakBefore/><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="%s"/></w:pBdr><w:spacing w:before="0" w:after="160"/><w:outlineLvl w:val="0"/>' % ROJO,
                '<w:b/><w:color w:val="%s"/><w:sz w:val="34"/>' % ROJO, sig='Normal')
            + p('Heading2', 'heading 2', '<w:keepNext/><w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="1"/>', '<w:b/><w:color w:val="%s"/><w:sz w:val="26"/>' % GRAFITO, sig='Normal')
            + p('Heading3', 'heading 3', '<w:keepNext/><w:spacing w:before="160" w:after="60"/><w:outlineLvl w:val="2"/>', '<w:b/><w:color w:val="%s"/><w:sz w:val="22"/>' % ROJO, sig='Normal')
            + p('Subtitle', 'Subtitle', '<w:spacing w:after="240"/>', '<w:color w:val="%s"/><w:sz w:val="28"/>' % GRIS, sig='Normal')
            + p('Sobretitulo', 'Sobretítulo', '<w:spacing w:before="480" w:after="0"/>', '<w:caps/><w:color w:val="%s"/><w:sz w:val="18"/><w:spacing w:val="20"/>' % ROJO, sig='Normal')
            + p('ListParagraph', 'List Paragraph', '<w:spacing w:after="40"/><w:ind w:left="720"/><w:contextualSpacing/>')
            + p('Caption', 'caption', '<w:jc w:val="center"/><w:spacing w:before="40" w:after="160"/>', '<w:i/><w:color w:val="%s"/><w:sz w:val="17"/>' % GRIS)
            + p('Figura', 'Figura', '<w:keepNext/><w:jc w:val="center"/><w:spacing w:before="80" w:after="0"/>')
            + p('Codigo', 'Código', '<w:shd w:val="clear" w:color="auto" w:fill="F4F4F5"/><w:spacing w:after="120" w:line="240" w:lineRule="auto"/><w:ind w:left="200"/>',
                '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="18"/>')
            + p('Cita', 'Cita', '<w:ind w:left="400"/>', '<w:i/>')
            + p('TablaTexto', 'Texto de tabla', '<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>', '<w:sz w:val="18"/>')
            + aviso('AvisoPeligro', 'Aviso · Peligro', ROJO, 'FBE9EA')
            + aviso('AvisoPrecaucion', 'Aviso · Precaución', 'B88600', 'FEF5DC')
            + aviso('AvisoImportante', 'Aviso · ACP', GRAFITO, 'EEEFF1')
            + aviso('AvisoInfo', 'Aviso · Nota', '3A6EA5', 'EAF1F8')
            + p('TOCHeading', 'TOC Heading', '<w:pageBreakBefore/><w:spacing w:after="160"/>', '<w:b/><w:color w:val="%s"/><w:sz w:val="34"/>' % ROJO, sig='Normal')
            + p('TOC1', 'toc 1', '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9350"/></w:tabs><w:spacing w:after="60"/>', sig='Normal')
            + p('Footer', 'footer', '<w:tabs><w:tab w:val="right" w:pos="9360"/></w:tabs><w:spacing w:after="0"/>', '<w:color w:val="%s"/><w:sz w:val="16"/>' % GRIS)
            + p('CodigoCar', 'Código (carácter)', rpr='<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="18"/><w:shd w:val="clear" w:color="auto" w:fill="F1F1F3"/>', base=None, tipo='character')
            + p('Hipervinculo', 'Hyperlink', rpr='<w:color w:val="95151E"/><w:u w:val="single"/>', base=None, tipo='character')
            + '<w:style w:type="table" w:styleId="TablaManual"><w:name w:val="Tabla del manual"/><w:tblPr><w:tblBorders>'
              '<w:top w:val="single" w:sz="4" w:color="DADDE2"/><w:left w:val="single" w:sz="4" w:color="DADDE2"/><w:bottom w:val="single" w:sz="4" w:color="DADDE2"/>'
              '<w:right w:val="single" w:sz="4" w:color="DADDE2"/><w:insideH w:val="single" w:sz="4" w:color="DADDE2"/><w:insideV w:val="single" w:sz="4" w:color="DADDE2"/>'
              '</w:tblBorders><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
            + '</w:styles>')


def numeracion(nums):
    def abst(i, ordenada):
        niveles = ''
        for lv in range(3):
            fmt, txt = ('decimal', '%%%d.' % (lv + 1)) if ordenada else ('bullet', ['•', '–', '·'][lv])
            niveles += ('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/><w:lvlText w:val="%s"/><w:lvlJc w:val="left"/>'
                        '<w:pPr><w:ind w:left="%d" w:hanging="360"/></w:pPr>%s</w:lvl>'
                        % (lv, fmt, txt, 720 + 360 * lv, '' if ordenada else '<w:rPr><w:color w:val="%s"/></w:rPr>' % ROJO))
        return '<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="hybridMultilevel"/>%s</w:abstractNum>' % (i, niveles)
    nums_xml = ''.join('<w:num w:numId="%d"><w:abstractNumId w:val="%d"/>%s</w:num>'
                       % (n, a, '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride>' if a == 1 else '') for n, a in nums)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            + abst(0, False) + abst(1, True) + nums_xml + '</w:numbering>')


NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')


def pie(texto):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr %s><w:p><w:pPr><w:pStyle w:val="Footer"/>'
            '<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="DADDE2"/></w:pBdr></w:pPr>'
            '<w:r><w:t xml:space="preserve">%s</w:t></w:r><w:r><w:tab/><w:t xml:space="preserve">Página </w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
            '<w:r><w:t xml:space="preserve"> de </w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
            '</w:p></w:ftr>' % (NS, x(texto)))


def empaquetar(doc, cuerpo, salida, titulo):
    ahora = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    rid_pie = doc.rel('http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer', 'footer1.xml')
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="%s"/><w:pgSz w:w="12240" w:h="15840"/>'
            '<w:pgMar w:top="1300" w:right="1440" w:bottom="1300" w:left="1440" w:header="600" w:footer="600" w:gutter="0"/>'
            '<w:titlePg/></w:sectPr>' % rid_pie)
    documento = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s><w:body>%s%s</w:body></w:document>'
                 % (NS, ''.join(cuerpo), sect))
    rels = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>']
    for rid, tipo, dest, ext in doc.rels:
        rels.append('<Relationship Id="%s" Type="%s" Target="%s"%s/>' % (rid, tipo, x(dest), ' TargetMode="External"' if ext else ''))
    tipos = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
             '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
             '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
             '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
             '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
             '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
             '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
             '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
             '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>')
    core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>%s</dc:title><dc:subject>Versión editable de la guía resumida. Material de consulta interna; no aprobado oficialmente.</dc:subject>'
            '<dc:creator>División de Ingeniería — Autoridad del Canal de Panamá</dc:creator><cp:keywords>Modix, BIG-Meter V4, IDEX, Duet 2 WiFi, mantenimiento</cp:keywords>'
            '<dc:language>es-PA</dc:language><dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified>'
            '</cp:coreProperties>' % (x(titulo), ahora, ahora))
    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
           '<Application>generar_docx.py</Application></Properties>')
    settings = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:updateFields w:val="true"/><w:defaultTabStop w:val="720"/><w:characterSpacingControl w:val="doNotCompress"/>'
                '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', tipos)
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                   '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>')
        z.writestr('word/document.xml', documento)
        z.writestr('word/styles.xml', estilos())
        z.writestr('word/numbering.xml', numeracion(doc.nums))
        z.writestr('word/settings.xml', settings)
        z.writestr('word/footer1.xml', pie('Modix BIG-Meter V4 · Guía resumida editable · v1.0 · Consulta interna'))
        z.writestr('word/_rels/document.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + ''.join(rels) + '</Relationships>')
        for nombre, datos in doc.medios:
            z.writestr('word/media/' + nombre, datos)
        z.writestr('docProps/core.xml', core)
        z.writestr('docProps/app.xml', app)
    return documento


def main():
    url = (generar_pdf.arg('--url') or generar_pdf.URL_MANUAL_WEB).strip()
    salida = generar_pdf.arg('--salida', SALIDA_DEF)
    html = generar_pdf.preparar(open(generar_pdf.HTML, encoding='utf-8').read(), url)
    if not url:
        html = re.sub(r'<[^>]+class="[^"]*\bsolo-con-url\b[^"]*"[^>]*>.*?</[a-z0-9]+>', '', html, flags=re.S)
    conv = None
    svgs = []

    def guardar_svg(m):
        svgs.append(m.group(0))
        return '<img data-svg="%d" alt="Ilustración">' % (len(svgs) - 1)
    cuerpo_html = re.search(r'<body[^>]*>(.*)</body>', html, flags=re.S).group(1)
    cuerpo_html = re.sub(r'<svg\b.*?</svg>', guardar_svg, cuerpo_html, flags=re.S)
    arbol = Arbol()
    arbol.feed(cuerpo_html)
    doc = Docx()
    conv = Conversor(doc, PDFDIR, url)
    conv.svgs = svgs
    conv.bloques(arbol.raiz, {})
    xml = empaquetar(doc, conv.cuerpo, salida, generar_pdf.TITULO + ' (editable)')
    texto = re.sub(r'<[^>]+>', ' ', xml).lower()
    if not url:
        malos = [t for t in PROHIBIDO_SIN_URL if t in texto]
        if malos:
            os.remove(salida)
            raise SystemExit('El DOCX contiene referencias al manual web: %r' % malos)
    print('DOCX:', salida)
    print('Imágenes: %(imagenes)d | tablas: %(tablas)d | títulos: %(titulos)d | avisos: %(avisos)d' % conv.estadist,
          '| tamaño: %.1f MB' % (os.path.getsize(salida) / 1048576))


if __name__ == '__main__':
    main()
