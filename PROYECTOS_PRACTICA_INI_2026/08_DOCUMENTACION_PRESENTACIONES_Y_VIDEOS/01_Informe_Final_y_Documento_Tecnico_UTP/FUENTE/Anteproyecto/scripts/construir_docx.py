# -*- coding: utf-8 -*-
"""Agrega el informe de avance al final del anteproyecto (edición directa de WordprocessingML)."""
import os
import re
import shutil
import sys
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from contenido import PORTADA, C  # noqa: E402

BASE = "D:/ClaudeTemp/Anteproyecto"
ORIG = f"{BASE}/unpacked"
TRAB = f"{BASE}/trabajo"
SALIDA = sys.argv[1]

if os.path.exists(TRAB):
    shutil.rmtree(TRAB)
shutil.copytree(ORIG, TRAB)

ARIAL = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
ID_BULLET = 90
ID_NUM_ABS = 91
siguiente_num = [91]
nums_numeradas = []
docpr = [900001]
rels_nuevas = []
media_nuevas = []
cont_tabla = [0]
cont_fig = [0]


def rpr(b=False, i=False, sz=24, color="auto"):
    return ("<w:rPr>" + ARIAL + ("<w:b/><w:bCs/>" if b else "") + ("<w:i/><w:iCs/>" if i else "") +
            f'<w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>')


def run(texto, b=False, i=False, sz=24):
    return f'<w:r>{rpr(b, i, sz)}<w:t xml:space="preserve">{escape(texto)}</w:t></w:r>'


def runs_md(texto, sz=24, i=False, b_base=False):
    """Admite **negrita** dentro del texto."""
    partes = re.split(r"(\*\*.+?\*\*)", texto)
    out = []
    for p in partes:
        if not p:
            continue
        if p.startswith("**") and p.endswith("**"):
            out.append(run(p[2:-2], b=True, i=i, sz=sz))
        else:
            out.append(run(p, b=b_base, i=i, sz=sz))
    return "".join(out)


def ppr(jc="both", line=360, before=0, after=160, extra="", estilo=None, keep_next=False, salto=False, ind=""):
    s = "<w:pPr>"
    if estilo:
        s += f'<w:pStyle w:val="{estilo}"/>'
    if keep_next:
        s += "<w:keepNext/>"
    if salto:
        s += "<w:pageBreakBefore/>"
    s += extra
    s += f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>'
    if ind:
        s += ind
    if jc:
        s += f'<w:jc w:val="{jc}"/>'
    s += rpr() + "</w:pPr>"
    return s


def parrafo(texto, **kw):
    sz = kw.pop("sz", 24)
    it = kw.pop("i", False)
    b = kw.pop("b", False)
    return f"<w:p>{ppr(**kw)}{runs_md(texto, sz=sz, i=it, b_base=b)}</w:p>"


def titulo(texto, estilo, nivel_salto=False, jc="left", before=240, after=120):
    return (f"<w:p>{ppr(jc=jc, line=360, before=before, after=after, estilo=estilo, keep_next=True, salto=nivel_salto)}"
            f"{run(texto, b=True)}</w:p>")


def lista(items, num_id):
    out = []
    for t in items:
        extra = f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'
        sangria = '<w:ind w:left="720" w:hanging="360"/>'
        out.append(f'<w:p>{ppr(jc="both", line=360, after=80, extra=extra, estilo="Prrafodelista", ind=sangria)}'
                   f"{runs_md(t)}</w:p>")
    return "".join(out)


def leyenda(tipo, titulo_txt, contador):
    contador[0] += 1
    n = contador[0]
    f = rpr(b=True, sz=20)
    campo = (f'<w:r>{f}<w:fldChar w:fldCharType="begin"/></w:r>'
             f'<w:r>{f}<w:instrText xml:space="preserve"> SEQ {tipo} \* ARABIC \* MERGEFORMAT </w:instrText></w:r>'
             f'<w:r>{f}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{f}<w:t>{n}</w:t></w:r>'
             f'<w:r>{f}<w:fldChar w:fldCharType="end"/></w:r>')
    return (f'<w:p>{ppr(jc="center", line=240, before=120, after=60, keep_next=(tipo == "Tabla"))}'
            f'{run(tipo + " ", b=True, sz=20)}{campo}{run(". ", b=True, sz=20)}{run(titulo_txt, sz=20)}</w:p>')


def fuente(texto):
    return (f'<w:p>{ppr(jc="center", line=240, before=40, after=240)}{run("Fuente: ", i=True, sz=18)}'
            f'{run(texto, sz=18)}</w:p>')


def celda(texto, ancho, cabecera=False):
    sombra = '<w:shd w:val="clear" w:color="auto" w:fill="D9E2F3"/>' if cabecera else ""
    jc = '<w:jc w:val="center"/>' if cabecera else '<w:jc w:val="left"/>'
    contenido = runs_md(texto, sz=20, b_base=cabecera)
    return (f'<w:tc><w:tcPr><w:tcW w:w="{ancho}" w:type="dxa"/>{sombra}<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>{jc}{rpr(sz=20)}</w:pPr>'
            f"{contenido}</w:p></w:tc>")


def tabla(titulo_txt, anchos, cabecera, filas, fuente_txt):
    assert sum(anchos) == 9720, (titulo_txt, sum(anchos))
    s = leyenda("Tabla", titulo_txt, cont_tabla)
    s += ('<w:tbl><w:tblPr><w:tblStyle w:val="Tablaconcuadrcula"/><w:tblW w:w="9720" w:type="dxa"/>'
          '<w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
          '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
          '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>'
          '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
          "</w:tblPr><w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in anchos) + "</w:tblGrid>")
    s += "<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>" + "".join(celda(t, w, True) for t, w in zip(cabecera, anchos)) + "</w:tr>"
    for f in filas:
        assert len(f) == len(anchos), (titulo_txt, f)
        s += "<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(celda(t, w) for t, w in zip(f, anchos)) + "</w:tr>"
    s += "</w:tbl>"
    s += fuente(fuente_txt)
    return s


def figura(titulo_txt, ruta, ancho_in, fuente_txt):
    n = len(media_nuevas) + 1
    nombre = f"informe_fig{n:02d}.png"
    rid = f"rId9{n:02d}"
    media_nuevas.append((ruta, nombre))
    rels_nuevas.append((rid, nombre))
    w, h = Image.open(ruta).size
    cx = int(ancho_in * 914400)
    cy = int(cx * h / w)
    did = docpr[0]
    docpr[0] += 1
    dibujo = (
        f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{did}" name="Figura {n}" descr="{escape(titulo_txt)}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{did}" name="{nombre}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing>")
    s = f'<w:p>{ppr(jc="center", line=240, before=120, after=0, keep_next=True)}<w:r>{rpr()}{dibujo}</w:r></w:p>'
    s += leyenda("Figura", titulo_txt, cont_fig)
    s += fuente(fuente_txt)
    return s


def campo_toc(instr):
    return (f'<w:p>{ppr(jc="left", line=276, after=0)}<w:r>{rpr()}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{rpr()}<w:instrText xml:space="preserve"> {escape(instr)} </w:instrText></w:r>'
            f'<w:r>{rpr()}<w:fldChar w:fldCharType="separate"/></w:r>{run("Índice")}'
            f'<w:r>{rpr()}<w:fldChar w:fldCharType="end"/></w:r></w:p>')


def referencias(refs):
    out = []
    for i, r in enumerate(refs, 1):
        ind = '<w:ind w:left="720" w:hanging="720"/>'
        out.append(f'<w:p>{ppr(jc="left", line=276, after=120, ind=ind)}{run(f"[{i}]")}<w:r>{rpr()}<w:tab/></w:r>{run(r)}</w:p>')
    return "".join(out)


# ------------------------------------------------------------------ construir el bloque nuevo
xml = []
primera = True
for e in PORTADA:
    if e[0] == "titulo_portada":
        xml.append(parrafo(e[1], jc="center", line=360, before=2400, after=480, salto=True, b=True, sz=32))
    elif e[0] == "sub_portada":
        xml.append(parrafo(e[1], jc="center", line=360, after=240, sz=24))
    elif e[0] == "vacio":
        xml.append(f'<w:p>{ppr(jc="center")}</w:p>')

for e in C:
    t = e[0]
    if t == "h1":
        xml.append(titulo(e[1], "Ttulo1", nivel_salto=True, jc="center", before=0, after=360))
    elif t in ("h1_sin_indice", "titulo_indice"):
        xml.append(parrafo(e[1], jc="center", line=360, before=0, after=360, salto=True, b=True, keep_next=True))
    elif t == "subtitulo_indice":
        xml.append(parrafo(e[1], jc="left", line=360, before=240, after=120, b=True, keep_next=True))
    elif t == "h2":
        xml.append(titulo(e[1], "Ttulo2", before=360, after=120))
    elif t == "h3":
        xml.append(titulo(e[1], "Ttulo3", before=240, after=120))
    elif t == "h4":
        xml.append(titulo(e[1], "Ttulo4", before=200, after=100))
    elif t == "p":
        xml.append(parrafo(e[1]))
    elif t == "dedicatoria":
        xml.append(parrafo(e[1], jc="right", line=360, before=0, after=240, i=True))
    elif t == "bullets":
        xml.append(lista(e[1], ID_BULLET))
    elif t == "numerada":
        siguiente_num[0] += 1
        nid = siguiente_num[0]
        nums_numeradas.append(nid)
        xml.append(lista(e[1], nid))
    elif t == "table":
        xml.append(tabla(*e[1:]))
    elif t == "fig":
        xml.append(figura(*e[1:]))
    elif t == "toc":
        xml.append(campo_toc(e[1]))
    elif t == "referencias":
        xml.append(referencias(e[1]))
    elif t == "inicio_marcador":
        xml.append('<w:bookmarkStart w:id="9001" w:name="InformeAvance"/>')
    elif t == "fin_marcador":
        xml.append('<w:bookmarkEnd w:id="9001"/>')
    else:
        raise SystemExit("Tipo desconocido: " + t)

bloque = "".join(xml)

# ------------------------------------------------------------------ document.xml
ruta_doc = f"{TRAB}/word/document.xml"
doc = open(ruta_doc, encoding="utf-8").read()
for ns in ("xmlns:wp=", "xmlns:r="):
    assert ns in doc[:3000], ns

# Índice del anteproyecto limitado a su propio contenido
viejo = ' TOC \\o "1-3" \\h \\z \\u '
assert doc.count(viejo) == 1
doc = doc.replace(viejo, ' TOC \\o "1-3" \\h \\z \\u \\b Anteproyecto ')
marca_intro = '<w:bookmarkStart w:id="0" w:name="_Toc228826997"/>'
pos = doc.index(marca_intro)
inicio_p = doc.rfind("<w:p ", 0, pos)
doc = doc[:inicio_p] + '<w:bookmarkStart w:id="9000" w:name="Anteproyecto"/>' + doc[inicio_p:]

# La entrada de nivel 3 del índice del anteproyecto conserva su posición original
viejo_toc3 = '<w:p w14:paraId="40FCD003" w14:textId="653D8654" w:rsidR="009E651A" w:rsidRDefault="009E651A"><w:pPr><w:pStyle w:val="TDC3"/>'
assert doc.count(viejo_toc3) == 1
doc = doc.replace(viejo_toc3, viejo_toc3 + '<w:ind w:left="0"/>')

fin_body = doc.rindex("</w:body>")
pos_sect = doc.rindex("<w:sectPr", 0, fin_body)
doc = doc[:pos_sect] + '<w:bookmarkEnd w:id="9000"/>' + bloque + doc[pos_sect:]
open(ruta_doc, "w", encoding="utf-8").write(doc)

# ------------------------------------------------------------------ numbering.xml
ruta_num = f"{TRAB}/word/numbering.xml"
num = open(ruta_num, encoding="utf-8").read()
abstractos = (
    f'<w:abstractNum w:abstractNumId="{ID_BULLET}"><w:multiLevelType w:val="hybridMultilevel"/>'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#xF0B7;"/><w:lvlJc w:val="left"/>'
    '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>'
    f'<w:abstractNum w:abstractNumId="{ID_NUM_ABS}"><w:multiLevelType w:val="hybridMultilevel"/>'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:lvlText w:val="%1."/><w:lvlJc w:val="left"/>'
    '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial" w:hint="default"/></w:rPr></w:lvl></w:abstractNum>')
pos_num = num.index("<w:num ")
num = num[:pos_num] + abstractos + num[pos_num:]
instancias = f'<w:num w:numId="{ID_BULLET}"><w:abstractNumId w:val="{ID_BULLET}"/></w:num>'
for nid in nums_numeradas:
    instancias += (f'<w:num w:numId="{nid}"><w:abstractNumId w:val="{ID_NUM_ABS}"/>'
                   '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>')
num = num.replace("</w:numbering>", instancias + "</w:numbering>")
open(ruta_num, "w", encoding="utf-8").write(num)

# ------------------------------------------------------------------ imágenes y relaciones
for ruta, nombre in media_nuevas:
    shutil.copy(ruta, f"{TRAB}/word/media/{nombre}")
ruta_rels = f"{TRAB}/word/_rels/document.xml.rels"
rels = open(ruta_rels, encoding="utf-8").read()
for rid, nombre in rels_nuevas:
    assert f'Id="{rid}"' not in rels
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{nombre}"/></Relationships>')
open(ruta_rels, "w", encoding="utf-8").write(rels)

# ------------------------------------------------------------------ styles.xml (sangría de los niveles del índice)
ruta_est = f"{TRAB}/word/styles.xml"
est = open(ruta_est, encoding="utf-8").read()
m = re.search(r'(<w:style [^>]*w:styleId="TDC3".*?<w:pPr>)(.*?)(</w:pPr>)', est, re.S)
assert m and "<w:ind" not in m.group(2)
est = est[:m.start(3)] + '<w:ind w:left="480"/>' + est[m.start(3):]
if 'w:styleId="TDC2"' not in est:
    tdc2 = ('<w:style w:type="paragraph" w:styleId="TDC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/>'
            '<w:next w:val="Normal"/><w:autoRedefine/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
            '<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9394"/></w:tabs><w:spacing w:after="100"/>'
            '<w:ind w:left="240"/></w:pPr><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
            '<w:noProof/></w:rPr></w:style>')
    est = est.replace("</w:styles>", tdc2 + "</w:styles>")
open(ruta_est, "w", encoding="utf-8").write(est)

# ------------------------------------------------------------------ empaquetar
orden = zipfile.ZipFile(f"{BASE}/original_2026-10-23.docx").namelist()
todos = []
for raiz, _, archivos in os.walk(TRAB):
    for a_ in archivos:
        todos.append(os.path.relpath(os.path.join(raiz, a_), TRAB).replace("\\", "/"))
final = [n for n in orden if n in todos] + sorted(n for n in todos if n not in orden)
with zipfile.ZipFile(SALIDA, "w", zipfile.ZIP_DEFLATED) as z:
    for n in final:
        z.write(os.path.join(TRAB, n), n)
print("Tablas:", cont_tabla[0], "| Figuras:", cont_fig[0], "| Listas numeradas:", len(nums_numeradas), "| Archivo:", SALIDA)
