"""Vuelca el texto de word/document.xml con estilo de párrafo, numeración y marcas de tablas/imágenes."""
import re
import sys
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
base = sys.argv[1]

estilos = {}
st = ET.parse(f"{base}/word/styles.xml").getroot()
for s in st.iter(W + "style"):
    sid = s.get(W + "styleId")
    nombre = s.find(W + "name")
    estilos[sid] = nombre.get(W + "val") if nombre is not None else sid

doc = ET.parse(f"{base}/word/document.xml").getroot()
body = doc.find(W + "body")


def texto(p):
    partes = []
    for n in p.iter():
        if n.tag == W + "t":
            partes.append(n.text or "")
        elif n.tag == W + "tab":
            partes.append("\t")
        elif n.tag == W + "br":
            partes.append(" / ")
        elif n.tag.endswith("}drawing"):
            partes.append("[IMAGEN]")
    return "".join(partes)


def info_parrafo(p):
    ppr = p.find(W + "pPr")
    estilo, num = "", ""
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        if ps is not None:
            estilo = estilos.get(ps.get(W + "val"), ps.get(W + "val"))
        np_ = ppr.find(W + "numPr")
        if np_ is not None:
            il = np_.find(W + "ilvl")
            ni = np_.find(W + "numId")
            num = f"[num {ni.get(W + 'val') if ni is not None else '?'}/{il.get(W + 'val') if il is not None else '0'}]"
    return estilo, num


i = 0
for el in body:
    if el.tag == W + "p":
        estilo, num = info_parrafo(el)
        t = texto(el)
        secc = " [FIN SECCIÓN]" if el.find(f"{W}pPr/{W}sectPr") is not None else ""
        if t.strip() or secc or "[IMAGEN]" in t:
            print(f"{i:04d} P {estilo:<22} {num} {t}{secc}")
        else:
            print(f"{i:04d} P {estilo:<22} (vacío)")
    elif el.tag == W + "tbl":
        filas = el.findall(W + "tr")
        print(f"{i:04d} TABLA {len(filas)} filas")
        for r, tr in enumerate(filas):
            celdas = [" ".join(texto(p) for p in tc.iter(W + "p")).strip() for tc in tr.findall(W + "tc")]
            print(f"       | " + " | ".join(c[:70] for c in celdas))
    elif el.tag == W + "sdt":
        print(f"{i:04d} SDT (control de contenido / índice) :: " + texto(el)[:300])
    elif el.tag == W + "sectPr":
        print(f"{i:04d} SECTPR final")
    i += 1
