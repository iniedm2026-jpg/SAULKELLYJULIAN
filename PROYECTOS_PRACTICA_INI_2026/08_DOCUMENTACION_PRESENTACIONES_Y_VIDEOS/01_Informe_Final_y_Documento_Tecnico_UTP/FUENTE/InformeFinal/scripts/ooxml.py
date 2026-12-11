# -*- coding: utf-8 -*-
"""Generador de documentos Word (WordprocessingML) con el formato del reglamento de trabajo de graduación FISC-UTP.

Elementos del contenido (tuplas):
  ("portada", [...líneas...])            ("pagina_titulo", [...])      ("salto",)
  ("seccion", fmt, inicio, sin_numero_primera)  -> cierra la sección anterior
  ("h1", texto) ("h1_centro", texto) ("h1_sin_indice", texto) ("h2", t) ("h3", t) ("h4", t)
  ("portadilla", "CAPÍTULO I", "TÍTULO")  -> página de título de capítulo (sin número visible)
  ("p", texto) ("p_centro", texto) ("dedicatoria", texto) ("nota", texto)
  ("bullets", [..]) ("numerada", [..]) ("bullets2", [..])
  ("tabla", titulo, anchos, cabecera, filas, fuente)
  ("fig", titulo, ruta_png, ancho_pulgadas, fuente)
  ("codigo", texto, titulo_opcional)
  ("toc", instr) ("bibliografia",) ("marcador_inicio", nombre) ("marcador_fin", nombre)
  ("espacio", twips)
Dentro del texto: **negrita**, *cursiva*, `código`, {cite:Tag} o {cite:Tag1,Tag2}.
"""
import os
import re
import shutil
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

W_NS = ('xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
        'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        'xmlns:o="urn:schemas-microsoft-com:office:office" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
        'xmlns:v="urn:schemas-microsoft-com:vml" '
        'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'xmlns:w10="urn:schemas-microsoft-com:office:word" '
        'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
        'xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup" '
        'xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk" '
        'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
        'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
        'mc:Ignorable="w14 wp14"')

ANCHO_TEXTO = 8640  # 12240 - 2160 (izq. 1.5") - 1440 (der. 1")
LANG = '<w:lang w:val="es-PA" w:eastAsia="en-US" w:bidi="ar-SA"/>'


class Documento:
    def __init__(self, cuerpo_pt=12, interlineado=360, tabla_pt=10, after=160):
        self.sz = cuerpo_pt * 2
        self.line = interlineado
        self.tsz = tabla_pt * 2
        self.after = after
        self.xml = []
        self.media = []  # (ruta, nombre, rid)
        self.docpr = 1000
        self.ntabla = 0
        self.nfig = 0
        self.num_listas = []  # ids de listas numeradas
        self.bm = 100
        self.sdt = 500000
        self.citas_usadas = set()
        self.seccion_actual = None  # dict con fmt, inicio, titulo_pg

    # ------------------------------------------------------------- utilidades de texto
    def rpr(self, b=False, i=False, sz=None, mono=False, color=None, caps=False):
        sz = sz or self.sz
        f = ('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>' if mono
             else '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>')
        return ("<w:rPr>" + f + ("<w:b/><w:bCs/>" if b else "") + ("<w:i/><w:iCs/>" if i else "") +
                ("<w:caps/>" if caps else "") + (f'<w:color w:val="{color}"/>' if color else "") +
                f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{LANG}</w:rPr>')

    def run(self, t, **kw):
        return f'<w:r>{self.rpr(**kw)}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'

    def cita(self, tags, sz=None):
        out = []
        for k, tag in enumerate(tags):
            tag = tag.strip()
            self.citas_usadas.add(tag)
            self.sdt += 1
            r = self.rpr(sz=sz)
            if k:
                out.append(self.run(", ", sz=sz))
            out.append(
                f'<w:sdt><w:sdtPr>{r}<w:id w:val="{self.sdt}"/><w:citation/></w:sdtPr><w:sdtContent>'
                f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r>'
                f'<w:r>{r}<w:instrText xml:space="preserve"> CITATION {tag} \\l 3082 </w:instrText></w:r>'
                f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r>'
                f'<w:r>{r}<w:t>[{escape(tag)}]</w:t></w:r>'
                f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r></w:sdtContent></w:sdt>')
        return "".join(out)

    def runs(self, texto, sz=None, b=False, i=False):
        """Convierte marcas ligeras en runs: **negrita**, *cursiva*, `código`, {cite:...}.
        {tab+1}/{fig+1} = número de la siguiente tabla/figura; {tab0}/{fig0} = la última ya insertada."""
        texto = re.sub(r"\{(tab|fig)([+-]?\d+)\}",
                       lambda m: str((self.ntabla if m.group(1) == "tab" else self.nfig) + int(m.group(2))), texto)
        partes = re.split(r"(\*\*.+?\*\*|\{cite:[^}]+\}|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))", texto)
        out = []
        for p in partes:
            if not p:
                continue
            if p.startswith("**") and p.endswith("**"):
                out.append(self.run(p[2:-2], b=True, i=i, sz=sz))
            elif p.startswith("{cite:"):
                out.append(self.cita(p[6:-1].split(","), sz=sz))
            elif p.startswith("`") and p.endswith("`"):
                out.append(self.run(p[1:-1], mono=True, sz=(sz or self.sz) - 2, b=b, i=i))
            elif p.startswith("*") and p.endswith("*") and len(p) > 2:
                out.append(self.run(p[1:-1], i=True, b=b, sz=sz))
            else:
                out.append(self.run(p, b=b, i=i, sz=sz))
        return "".join(out)

    def ppr(self, estilo=None, jc="both", line=None, before=0, after=None, keep_next=False, salto=False,
            ind="", extra="", sz=None, keep_lines=False):
        line = self.line if line is None else line
        after = self.after if after is None else after
        s = "<w:pPr>"
        if estilo:
            s += f'<w:pStyle w:val="{estilo}"/>'
        if keep_next:
            s += "<w:keepNext/>"
        if keep_lines:
            s += "<w:keepLines/>"
        if salto:
            s += "<w:pageBreakBefore/>"
        s += extra
        s += f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
        s += ind
        if jc:
            s += f'<w:jc w:val="{jc}"/>'
        s += self.rpr(sz=sz) + "</w:pPr>"
        return s

    # ------------------------------------------------------------- bloques
    def p(self, texto, **kw):
        b = kw.pop("b", False)
        i = kw.pop("i", False)
        sz = kw.get("sz")
        self.xml.append(f"<w:p>{self.ppr(**kw)}{self.runs(texto, sz=sz, b=b, i=i)}</w:p>")

    def vacio(self, n=1):
        for _ in range(n):
            self.xml.append(f'<w:p>{self.ppr(jc="center", after=0)}</w:p>')

    def salto_pagina(self):
        self.xml.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0"/></w:pPr><w:r><w:br w:type="page"/></w:r></w:p>')

    def titulo(self, texto, nivel, salto=False, jc="left", before=None, after=120, mayus=False):
        estilo = {1: "Ttulo1", 2: "Ttulo2", 3: "Ttulo3", 4: "Ttulo4"}[nivel]
        before = {1: 0, 2: 360, 3: 240, 4: 200}[nivel] if before is None else before
        i = nivel == 4
        self.xml.append(f"<w:p>{self.ppr(estilo=estilo, jc=jc, before=before, after=after, keep_next=True, salto=salto)}"
                        f"{self.run(texto, b=True, i=i)}</w:p>")

    def titulo_sin_indice(self, texto, salto=True):
        self.xml.append(f"<w:p>{self.ppr(jc='center', before=0, after=360, keep_next=True, salto=salto)}"
                        f"{self.run(texto, b=True)}</w:p>")

    def portadilla(self, linea1, linea2):
        """Página de título de capítulo: cuenta pero no muestra número (primera página de su sección)."""
        self.vacio(7)
        self.xml.append(f'<w:p>{self.ppr(estilo="Ttulo1", jc="center", before=0, after=240, keep_next=True)}'
                        f'{self.run(linea1 + " - " + linea2, b=True, sz=28)}</w:p>')

    def lista(self, items, tipo="bullet", nivel=0):
        if tipo == "bullet":
            nid = 1
        else:
            nid = 100 + len(self.num_listas)
            self.num_listas.append(nid)
        izq = 720 + 360 * nivel
        for t in items:
            extra = f'<w:numPr><w:ilvl w:val="{nivel}"/><w:numId w:val="{nid}"/></w:numPr>'
            ind = f'<w:ind w:left="{izq}" w:hanging="360"/>'
            self.xml.append(f'<w:p>{self.ppr(estilo="Prrafodelista", after=80, extra=extra, ind=ind)}{self.runs(t)}</w:p>')

    def leyenda(self, tipo, texto):
        if tipo == "Tabla":
            self.ntabla += 1
            n = self.ntabla
        else:
            self.nfig += 1
            n = self.nfig
        r = self.rpr(b=True)
        campo = (f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r>'
                 f'<w:r>{r}<w:instrText xml:space="preserve"> SEQ {tipo} \\* ARABIC </w:instrText></w:r>'
                 f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{r}<w:t>{n}</w:t></w:r>'
                 f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>')
        self.xml.append(f'<w:p>{self.ppr(estilo="Descripcin", jc="center", line=240, before=160, after=100, keep_next=(tipo == "Tabla"))}'
                        f'{self.run(tipo + " ", b=True)}{campo}{self.run(". ", b=True)}{self.runs(texto)}</w:p>')

    def fuente(self, texto):
        self.xml.append(f'<w:p>{self.ppr(jc="center", line=240, before=60, after=240, sz=self.tsz)}'
                        f'{self.run("Fuente: ", i=True, sz=self.tsz)}{self.runs(texto, sz=self.tsz)}</w:p>')

    def celda(self, texto, ancho, cab=False, sombra=None):
        sh = sombra or ("D9E2F3" if cab else None)
        shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{sh}"/>' if sh else ""
        jc = "center" if cab else "left"
        parrafos = str(texto).split("\n")
        cont = ""
        for t in parrafos:
            if t.startswith("• "):
                cont += (f'<w:p><w:pPr><w:spacing w:before="0" w:after="20" w:line="240" w:lineRule="auto"/>'
                         f'<w:ind w:left="200" w:hanging="200"/><w:jc w:val="left"/>{self.rpr(sz=self.tsz)}</w:pPr>'
                         f'{self.run("• ", sz=self.tsz)}{self.runs(t[2:], sz=self.tsz)}</w:p>')
            else:
                cont += (f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
                         f'<w:jc w:val="{jc}"/>{self.rpr(sz=self.tsz)}</w:pPr>{self.runs(t, sz=self.tsz, b=cab)}</w:p>')
        return (f'<w:tc><w:tcPr><w:tcW w:w="{ancho}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
                f"{cont}</w:tc>")

    def tabla(self, titulo, anchos, cabecera, filas, fuente):
        total = sum(anchos)
        assert abs(total - ANCHO_TEXTO) <= 10, (titulo, total)
        self.leyenda("Tabla", titulo)
        s = ('<w:tbl><w:tblPr><w:tblStyle w:val="Tablaconcuadrcula"/>'
             f'<w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
             '<w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
             '<w:bottom w:w="30" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
             '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
             "</w:tblPr><w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in anchos) + "</w:tblGrid>")
        s += ("<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>" +
              "".join(self.celda(t, w, True) for t, w in zip(cabecera, anchos)) + "</w:tr>")
        for f in filas:
            assert len(f) == len(anchos), (titulo, f)
            s += "<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(self.celda(t, w) for t, w in zip(f, anchos)) + "</w:tr>"
        s += "</w:tbl>"
        self.xml.append(s)
        self.fuente(fuente)

    def imagen_xml(self, ruta, ancho_in, nombre_desc, max_alto_in=7.6):
        nombre = f"img{len(self.media) + 1:03d}{os.path.splitext(ruta)[1].lower()}"
        rid = f"rIdImg{len(self.media) + 1:03d}"
        self.media.append((ruta, nombre, rid))
        w, h = Image.open(ruta).size
        cx = int(ancho_in * 914400)
        cy = int(cx * h / w)
        if cy > max_alto_in * 914400:
            cy = int(max_alto_in * 914400)
            cx = int(cy * w / h)
        self.docpr += 1
        did = self.docpr
        return (
            f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{did}" name="Imagen {did}" descr="{escape(nombre_desc)}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{did}" name="{nombre}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>")

    def figura(self, titulo, ruta, ancho_in, fuente):
        dib = self.imagen_xml(ruta, ancho_in, titulo)
        self.xml.append(f'<w:p>{self.ppr(jc="center", line=240, before=120, after=0, keep_next=True)}<w:r>{self.rpr()}{dib}</w:r></w:p>')
        self.leyenda("Figura", titulo)
        self.fuente(fuente)

    def imagen_suelta(self, ruta, ancho_in, before=0, after=0):
        dib = self.imagen_xml(ruta, ancho_in, "logo")
        self.xml.append(f'<w:p>{self.ppr(jc="center", line=240, before=before, after=after)}<w:r>{self.rpr()}{dib}</w:r></w:p>')

    def codigo(self, texto, titulo=None):
        if titulo:
            self.leyenda("Tabla", titulo) if False else None
        lineas = texto.rstrip("\n").split("\n")
        filas = ""
        for k, ln in enumerate(lineas):
            borde_sup = '<w:top w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>' if k == 0 else ""
            borde_inf = '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>' if k == len(lineas) - 1 else ""
            pbdr = (f'<w:pBdr>{borde_sup}<w:left w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/>{borde_inf}'
                    '<w:right w:val="single" w:sz="4" w:space="4" w:color="A6A6A6"/></w:pBdr>')
            ppr = (f'<w:pPr><w:keepLines/>{pbdr}<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
                   f'<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="113" w:right="113"/>'
                   f'<w:jc w:val="left"/>{self.rpr(mono=True, sz=17)}</w:pPr>')
            filas += f"<w:p>{ppr}{self.run(ln if ln else ' ', mono=True, sz=17)}</w:p>"
        self.xml.append(filas)
        self.xml.append(f'<w:p>{self.ppr(after=60, line=240)}</w:p>')

    def campo(self, instr, texto="Actualice este campo (F9).", jc="left"):
        r = self.rpr()
        self.xml.append(f'<w:p>{self.ppr(jc=jc, after=0)}<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r>'
                        f'<w:r>{r}<w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
                        f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r>{self.run(texto)}'
                        f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r></w:p>')

    def bibliografia(self):
        self.sdt += 1
        r = self.rpr()
        self.xml.append(
            f'<w:sdt><w:sdtPr><w:id w:val="{self.sdt}"/><w:bibliography/></w:sdtPr><w:sdtContent>'
            f'<w:p>{self.ppr(estilo="Bibliografa", jc="left")}<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{r}<w:instrText xml:space="preserve"> BIBLIOGRAPHY \\l 3082 </w:instrText></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r>{self.run("Actualice este campo (F9).")}'
            f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r></w:p></w:sdtContent></w:sdt>')

    def marcador(self, nombre, inicio=True):
        if inicio:
            self.bm += 1
            self._bm_ids = getattr(self, "_bm_ids", {})
            self._bm_ids[nombre] = self.bm
            self.xml.append(f'<w:bookmarkStart w:id="{self.bm}" w:name="{nombre}"/>')
        else:
            self.xml.append(f'<w:bookmarkEnd w:id="{self._bm_ids[nombre]}"/>')

    # ------------------------------------------------------------- secciones
    def sectpr(self, fmt, inicio, titulo_pg):
        num = f'<w:pgNumType w:fmt="{fmt}"' + (f' w:start="{inicio}"' if inicio else "") + "/>"
        return ('<w:sectPr><w:footerReference w:type="default" r:id="rIdPie1"/>'
                '<w:footerReference w:type="first" r:id="rIdPie2"/>'
                '<w:type w:val="nextPage"/><w:pgSz w:w="12240" w:h="15840" w:code="1"/>'
                '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="2160" w:header="708" w:footer="708" w:gutter="0"/>'
                f'{num}<w:cols w:space="708"/>' + ("<w:titlePg/>" if titulo_pg else "") +
                '<w:docGrid w:linePitch="360"/></w:sectPr>')

    def nueva_seccion(self, fmt="decimal", inicio=None, titulo_pg=True):
        if self.seccion_actual is not None:
            s = self.seccion_actual
            self.xml.append(f'<w:p><w:pPr><w:spacing w:before="0" w:after="0"/>{self.sectpr(s["fmt"], s["inicio"], s["titulo_pg"])}</w:pPr></w:p>')
        self.seccion_actual = {"fmt": fmt, "inicio": inicio, "titulo_pg": titulo_pg}

    # ------------------------------------------------------------- procesar contenido
    def procesar(self, contenido):
        for e in contenido:
            t = e[0]
            if t == "seccion":
                self.nueva_seccion(e[1], e[2], e[3])
            elif t == "portadilla":
                self.portadilla(e[1], e[2])
            elif t == "h1":
                self.titulo(e[1], 1, salto=True, jc="center", after=360)
            elif t == "h1_nosalto":
                self.titulo(e[1], 1, salto=False, jc="center", after=360)
            elif t == "h1_sin_indice":
                self.titulo_sin_indice(e[1])
            elif t == "h2":
                self.titulo(e[1], 2)
            elif t == "h3":
                self.titulo(e[1], 3)
            elif t == "h4":
                self.titulo(e[1], 4)
            elif t == "h5":
                self.p(e[1], b=True, i=True, keep_next=True, before=160, after=80)
            elif t == "p":
                self.p(e[1])
            elif t == "p_centro":
                self.p(e[1], jc="center")
            elif t == "p_der":
                self.p(e[1], jc="right", i=True)
            elif t == "linea":  # línea de portada: (texto, tamaño, negrita, antes, después)
                _, texto, sz, b, before, after = e
                self.p(texto, jc="center", sz=sz * 2, b=b, before=before, after=after, line=276)
            elif t == "bullets":
                self.lista(e[1], "bullet")
            elif t == "bullets2":
                self.lista(e[1], "bullet", nivel=1)
            elif t == "numerada":
                self.lista(e[1], "num")
            elif t == "tabla":
                self.tabla(*e[1:])
            elif t == "fig":
                self.figura(*e[1:])
            elif t == "logo":
                self.imagen_suelta(e[1], e[2], e[3] if len(e) > 3 else 0, e[4] if len(e) > 4 else 0)
            elif t == "codigo":
                self.codigo(e[1])
            elif t == "toc":
                self.campo(e[1])
            elif t == "bibliografia":
                self.bibliografia()
            elif t == "salto":
                self.salto_pagina()
            elif t == "vacio":
                self.vacio(e[1] if len(e) > 1 else 1)
            elif t == "marcador_inicio":
                self.marcador(e[1], True)
            elif t == "marcador_fin":
                self.marcador(e[1], False)
            else:
                raise ValueError("Elemento desconocido: " + t)

    # ------------------------------------------------------------- partes del paquete
    def estilos(self):
        sz = self.sz
        tdc = lambda n, izq, b: (
            f'<w:style w:type="paragraph" w:styleId="TDC{n}"><w:name w:val="toc {n}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr>'
            f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{ANCHO_TEXTO - 10}"/></w:tabs>'
            f'<w:spacing w:before="0" w:after="60" w:line="{self.line}" w:lineRule="auto"/><w:ind w:left="{izq}" w:right="400"/><w:jc w:val="left"/></w:pPr>'
            f'<w:rPr>{"<w:b/><w:bCs/>" if b else ""}<w:noProof/></w:rPr></w:style>')
        h = lambda n, nombre, lvl, extra="": (
            f'<w:style w:type="paragraph" w:styleId="{n}"><w:name w:val="{nombre}"/><w:basedOn w:val="Normal"/>'
            f'<w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/><w:keepLines/>'
            f'<w:spacing w:before="240" w:after="120"/><w:jc w:val="left"/><w:outlineLvl w:val="{lvl}"/></w:pPr>'
            f'<w:rPr><w:b/><w:bCs/>{extra}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr></w:style>')
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:styles {W_NS}>'
            '<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Calibri" w:hAnsi="Arial" w:cs="Arial"/>'
            f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{LANG}</w:rPr></w:rPrDefault>'
            f'<w:pPrDefault><w:pPr><w:spacing w:after="{self.after}" w:line="{self.line}" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>'
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>'
            '<w:style w:type="character" w:default="1" w:styleId="Fuentedeprrafopredeter"><w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/><w:unhideWhenUsed/></w:style>'
            '<w:style w:type="table" w:default="1" w:styleId="Tablanormal"><w:name w:val="Normal Table"/><w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
            '<w:style w:type="numbering" w:default="1" w:styleId="Sinlista"><w:name w:val="No List"/><w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/></w:style>'
            + h("Ttulo1", "heading 1", 0) + h("Ttulo2", "heading 2", 1) + h("Ttulo3", "heading 3", 2) + h("Ttulo4", "heading 4", 3, "<w:i/><w:iCs/>")
            + tdc(1, 0, True) + tdc(2, 240, False) + tdc(3, 480, False)
            + '<w:style w:type="paragraph" w:styleId="Tabladeilustraciones"><w:name w:val="table of figures"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/>'
            f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{ANCHO_TEXTO - 10}"/></w:tabs><w:spacing w:after="60"/><w:ind w:left="0" w:right="400"/><w:jc w:val="left"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Descripcin"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="35"/><w:unhideWhenUsed/><w:qFormat/>'
            '<w:pPr><w:spacing w:after="100" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Prrafodelista"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="34"/><w:qFormat/><w:pPr><w:ind w:left="720"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Bibliografa"><w:name w:val="Bibliography"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="37"/><w:unhideWhenUsed/><w:pPr><w:jc w:val="left"/></w:pPr></w:style>'
            '<w:style w:type="paragraph" w:styleId="Piedepgina"><w:name w:val="footer"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="center" w:pos="4320"/><w:tab w:val="right" w:pos="8640"/></w:tabs><w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr></w:style>'
            '<w:style w:type="table" w:styleId="Tablaconcuadrcula"><w:name w:val="Table Grid"/><w:basedOn w:val="Tablanormal"/><w:uiPriority w:val="39"/>'
            '<w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:tblPr><w:tblBorders>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="808080"/><w:left w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="808080"/><w:right w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="808080"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
            '</w:tblBorders></w:tblPr></w:style>'
            '</w:styles>')

    def numeracion(self):
        bullet = ('<w:abstractNum w:abstractNumId="1"><w:multiLevelType w:val="hybridMultilevel"/>'
                  '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#xF0B7;"/><w:lvlJc w:val="left"/>'
                  '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr></w:lvl>'
                  '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="o"/><w:lvlJc w:val="left"/>'
                  '<w:pPr><w:ind w:left="1080" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New" w:hint="default"/></w:rPr></w:lvl>'
                  '</w:abstractNum>')
        dec = ('<w:abstractNum w:abstractNumId="2"><w:multiLevelType w:val="hybridMultilevel"/>'
               '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/>'
               '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:hint="default"/></w:rPr></w:lvl>'
               '</w:abstractNum>')
        nums = '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num>'
        for nid in self.num_listas:
            nums += (f'<w:num w:numId="{nid}"><w:abstractNumId w:val="2"/>'
                     '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>')
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<w:numbering {W_NS}>{bullet}{dec}{nums}</w:numbering>')

    def pie(self, con_numero):
        r = self.rpr()
        cont = (f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{r}<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
                f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{r}<w:t>1</w:t></w:r><w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>'
                if con_numero else "")
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<w:ftr {W_NS}><w:p><w:pPr><w:pStyle w:val="Piedepgina"/><w:jc w:val="center"/></w:pPr>{cont}</w:p></w:ftr>')

    def guardar(self, salida, fuentes_xml, titulo, autor, temas=""):
        # cerrar la última sección
        s = self.seccion_actual or {"fmt": "decimal", "inicio": None, "titulo_pg": False}
        cuerpo = "".join(self.xml) + self.sectpr(s["fmt"], s["inicio"], s["titulo_pg"])
        documento = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     f'<w:document {W_NS}><w:body>{cuerpo}</w:body></w:document>')
        rels = ['<Relationship Id="rIdEst" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
                '<Relationship Id="rIdNum" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
                '<Relationship Id="rIdSet" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
                '<Relationship Id="rIdPie1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
                '<Relationship Id="rIdPie2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer2.xml"/>',
                '<Relationship Id="rIdCx" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml" Target="../customXml/item1.xml"/>']
        for ruta, nombre, rid in self.media:
            rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{nombre}"/>')
        settings = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    f'<w:settings {W_NS}><w:zoom w:percent="100"/><w:updateFields w:val="true"/><w:defaultTabStop w:val="708"/>'
                    '<w:hyphenationZone w:val="425"/><w:characterSpacingControl w:val="doNotCompress"/>'
                    '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
                    '<w:themeFontLang w:val="es-PA"/><w:decimalSymbol w:val="."/><w:listSeparator w:val=","/></w:settings>')
        ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Default Extension="png" ContentType="image/png"/><Default Extension="jpg" ContentType="image/jpeg"/>'
              '<Default Extension="jpeg" ContentType="image/jpeg"/>'
              '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
              '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
              '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
              '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
              '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/word/footer2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '<Override PartName="/customXml/itemProps1.xml" ContentType="application/vnd.openxmlformats-officedocument.customXmlProperties+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
              '</Types>')
        raiz_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                     '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                     '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                     '</Relationships>')
        core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
                'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                f'<dc:title>{escape(titulo)}</dc:title><dc:subject>{escape(temas)}</dc:subject><dc:creator>{escape(autor)}</dc:creator>'
                f'<cp:lastModifiedBy>{escape(autor)}</cp:lastModifiedBy><dc:language>es-PA</dc:language>'
                '<dcterms:created xsi:type="dcterms:W3CDTF">2026-12-03T12:00:00Z</dcterms:created>'
                '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-03T12:00:00Z</dcterms:modified></cp:coreProperties>')
        app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
               'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Microsoft Office Word</Application></Properties>')
        item_props = ('<?xml version="1.0" encoding="UTF-8" standalone="no"?>'
                      '<ds:datastoreItem ds:itemID="{6A1B2C3D-4E5F-4A6B-8C7D-9E0F1A2B3C4D}" '
                      'xmlns:ds="http://schemas.openxmlformats.org/officeDocument/2006/customXml">'
                      '<ds:schemaRefs><ds:schemaRef ds:uri="http://schemas.openxmlformats.org/officeDocument/2006/bibliography"/></ds:schemaRefs></ds:datastoreItem>')
        item_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                     '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps" Target="itemProps1.xml"/></Relationships>')
        doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(rels) + "</Relationships>")
        os.makedirs(os.path.dirname(salida), exist_ok=True)
        with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", ct)
            z.writestr("_rels/.rels", raiz_rels)
            z.writestr("docProps/core.xml", core)
            z.writestr("docProps/app.xml", app)
            z.writestr("word/document.xml", documento)
            z.writestr("word/styles.xml", self.estilos())
            z.writestr("word/numbering.xml", self.numeracion())
            z.writestr("word/settings.xml", settings)
            z.writestr("word/footer1.xml", self.pie(True))
            z.writestr("word/footer2.xml", self.pie(False))
            z.writestr("word/_rels/document.xml.rels", doc_rels)
            z.writestr("customXml/item1.xml", fuentes_xml)
            z.writestr("customXml/itemProps1.xml", item_props)
            z.writestr("customXml/_rels/item1.xml.rels", item_rels)
            for ruta, nombre, rid in self.media:
                z.write(ruta, "word/media/" + nombre)
        return salida
