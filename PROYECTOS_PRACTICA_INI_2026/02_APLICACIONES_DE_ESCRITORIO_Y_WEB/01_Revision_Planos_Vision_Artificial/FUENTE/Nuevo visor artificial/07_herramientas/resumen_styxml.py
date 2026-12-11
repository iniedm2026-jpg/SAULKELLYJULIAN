"""Resume los estilos de dibujo de Inventor exportados (.styxml) sin modificarlos.

Uso:
    py -I 07_herramientas/resumen_styxml.py <carpeta_o_archivo> [--md salida.md]

Extrae del elemento <Standard>: proyección, unidad lineal, marcador decimal, lista de
escalas, estilos de cota, texto, lista de partes, soldadura y control de forma, y de
cada estilo de cota sus valores de unidad/precisión/tolerancia. Inventor guarda las
longitudes en cm; aquí se muestran también en mm.

Los códigos numéricos (Projection, LinearUnit, DecimalMarker, etc.) se reportan tal
cual; su interpretación debe confirmarse abriendo el estilo en Inventor.
"""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


CLAVES_COTA = {
    "LengthUnit", "LinearPrecision", "DecimalPoint", "LeadingZero", "TrailingZero",
    "AngularPrecision", "ShowUnitString", "FractionalFormat",
    "TolMethod", "TolLinearPrecision", "TolUpper", "TolLower",
    "ShowAlternate", "AltLengthUnit", "AltLinearPrecision",
}


def nombre(e):
    n = e.find("Name")
    return (n.text or "").strip() if n is not None else ""


def subestilos(style, lista):
    nodo = style.find(lista)
    return [(s.text or "").strip() for s in nodo.findall("SubStyle")] if nodo is not None else []


def resumir(ruta):
    raiz = ET.parse(ruta).getroot()
    comentario = ""
    texto = ruta.read_text(encoding="utf-16", errors="replace")
    i = texto.find("Exported by")
    if i >= 0:
        comentario = texto[i:texto.find("-->", i)].strip()
    std = raiz.find("Standard").find("Style")
    r = {
        "archivo": ruta.name,
        "exportado": comentario,
        "standard": std.get("InternalName", "").split(":", 1)[-1].strip(),
        "Projection": std.get("Projection"),
        "LinearUnit": std.get("LinearUnit"),
        "DecimalMarker": std.get("DecimalMarker"),
        "Type": std.get("Type"),
        "escalas": [i.get("Val") for i in std.find("ScaleList").findall("Item")] if std.find("ScaleList") is not None else [],
        "alturas_texto_mm": [round(float(i.get("Val")) * 10, 3) for i in std.find("TextHeightList").findall("Item")],
        "grosores_linea_mm": [round(float(i.get("Val")) * 10, 3) for i in std.find("LineWeightList").findall("Item")],
        "cotas": subestilos(std, "DimensionList"),
        "textos": subestilos(std, "TextList"),
        "lista_partes": subestilos(std, "PartsListList"),
        "soldadura": subestilos(std, "WeldList"),
        "control_forma": subestilos(std, "FeatureControlFrameList"),
        "tabla_revision": subestilos(std, "RevisionTableList"),
        "detalle_cotas": [],
        "fuentes_texto": {},
    }
    vistos = set()
    for dim in raiz.findall("Dimension"):
        st = dim.find("Style")
        if st is None or nombre(st) not in r["cotas"] or nombre(st) in vistos:
            continue
        vistos.add(nombre(st))
        d = {"nombre": nombre(st)}
        for etiqueta in ("UnitVals", "TolVals", "AltVals"):
            nodo = st.find(etiqueta)
            if nodo is not None:
                d[etiqueta] = {k: v for k, v in nodo.attrib.items() if k in CLAVES_COTA}
        r["detalle_cotas"].append(d)
    for tx in raiz.findall("Text"):
        st = tx.find("Style")
        if st is not None and nombre(st) in r["textos"]:
            r["fuentes_texto"][nombre(st)] = (st.get("FontFace"), round(float(st.get("FontSize")) * 10, 3))
    return r


def a_md(res):
    lineas = ["| Archivo | Estándar | Projection | LinearUnit | DecimalMarker | Estilos de cota | Escalas |",
              "|---|---|---|---|---|---|---|"]
    for r in res:
        lineas.append(f"| {r['archivo']} | {r['standard']} | {r['Projection']} | {r['LinearUnit']} | "
                      f"{r['DecimalMarker']} | {'; '.join(r['cotas'])} | {', '.join(r['escalas'])} |")
    lineas.append("")
    for r in res:
        lineas.append(f"### {r['archivo']}")
        lineas.append(f"- Exportación: {r['exportado']}")
        lineas.append(f"- Textos (fuente, altura mm): {r['fuentes_texto']}")
        lineas.append(f"- Lista de partes: {r['lista_partes']} · Soldadura: {r['soldadura']} · "
                      f"Control de forma: {r['control_forma']} · Tabla de revisiones: {r['tabla_revision']}")
        lineas.append(f"- Alturas de texto disponibles (mm): {r['alturas_texto_mm']}")
        lineas.append(f"- Grosores de línea disponibles (mm): {r['grosores_linea_mm']}")
        for d in r["detalle_cotas"]:
            uv = d.get("UnitVals", {})
            tv = d.get("TolVals", {})
            av = d.get("AltVals", {})
            lineas.append(f"  - Cota «{d['nombre']}»: UnitVals={uv} | TolVals={tv} | AltVals={av}")
        lineas.append("")
    return "\n".join(lineas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ruta")
    ap.add_argument("--md")
    a = ap.parse_args()
    p = Path(a.ruta)
    archivos = sorted(p.glob("*.styxml")) if p.is_dir() else [p]
    md = a_md([resumir(f) for f in archivos])
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
        print(f"Escrito: {a.md}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(md)


if __name__ == "__main__":
    main()
