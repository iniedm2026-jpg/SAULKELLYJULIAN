"""Lectura por partes de escaneos reales: Anexos 32, 33 y 34 de la Guía ACP (pp. 112-114).

Comprueba que la aplicación lea cada parte del plano: cajetín, tabla de revisiones, lista de partes, notas, tolerancia
general, vistas, globos, zonas del marco, cotas (también las verticales) y que las fechas resulten reales. Los valores esperados son la lectura visual de las tres hojas hecha durante el
desarrollo (2026-10-30), sin revisión del senior. Las tres hojas son distintas:
- Anexo 32: A3 escaneado a 300 ppp, binarizado, con firmas sobre el cajetín.
- Anexo 33: A3 impreso en A4 y escaneado en color a 150 ppp (texto de 1,5 mm en la copia).
- Anexo 34: ARCH E1 con una capa de texto de otro OCR (tipo ClearScan) que la aplicación debe descartar.
Algunas lecturas toleran un faltante (un ítem o un globo) porque el OCR de Windows no siempre lee un carácter aislado.
Uso: py -3.12 pruebas\\probar_partes.py
"""
import json
import re
import sys
import tempfile
import time
from pathlib import Path

import fitz

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import modelo_plano, motor  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.documento import normalizar  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

GUIA = RAIZ / "Nuevo visor artificial" / "03_normas_y_bibliografia" / "Guía para el desarrollo de planos.pdf"


def campo(d, clave):
    return normalizar((d["campos"].get(clave) or "")).replace(" ", "")


def items(d):
    return {f.get("item") for t in d["tablas"] if t["tipo"] == "lista_partes" for f in t["filas"] if f.get("item")}


def tabla(d, tipo):
    return next((t for t in d["tablas"] if t["tipo"] == tipo), None)


def rotulos_margen(modelo_hoja, d):
    """Letras y números leídos fuera del marco (rótulos de zona)."""
    marco = next((p["caja"] for p in d.get("partes", []) if p["clave"] == "marco"), None)
    if not marco:
        return set(), set()
    fuera = [t[0] for t in modelo_hoja["textos"] if not (marco[0] <= (t[1][0] + t[1][2]) / 2 <= marco[2]
                                                         and marco[1] <= (t[1][1] + t[1][3]) / 2 <= marco[3])]
    return {x for x in fuera if re.fullmatch(r"[A-K]", x)}, {x for x in fuera if re.fullmatch(r"\d{1,2}", x)}


def comprobar(nombre, d, modelo_hoja, hallazgos):
    globos = {g["numero"] for g in modelo_hoja["globos"]}
    vistas = [v["tipo"] for v in d["vistas"]]
    # las notas generales son el bloque con esa cabecera; las listas de procedimientos (pintura, operación, instalación)
    # son bloques aparte, cada uno con su título y su numeración
    notas = sum(len(n["items"]) for n in d["notas"] if re.match(r"(NOTAS|NOTES|GENERAL\s+NOTES)\b", normalizar(n["titulo"])))
    letras, numeros = rotulos_margen(modelo_hoja, d)
    b05 = next((h for h in hallazgos if h["criterio_codigo"] == "B-05"), None)
    tol = d.get("tolerancias") or {}
    b10 = next((h for h in hallazgos if h["criterio_codigo"] == "B-10"), None)
    verificados = (d.get("verificacion") or {}).get("datos", [])
    valores_cota = [c["cota"] for c in (d.get("verificacion") or {}).get("cotas", [])]
    casos = {
        "Anexo 32": [
            ("número de plano SK-55-17", campo(d, "numero_plano") == "SK-55-17"),
            ("título «Puerta Giratoria … Ensamble General»", "PUERTAGIRATORIA" in campo(d, "titulo") and "ENSAMBLEGENERAL" in campo(d, "titulo")),
            ("hoja 1/4", campo(d, "hoja") == "1/4"),
            ("tamaño A3 (sin etiqueta)", campo(d, "tamano") == "A3"),
            ("fecha 16-Nov-2016", campo(d, "fecha") == "16-NOV-2016"),
            ("tolerancia general ISO 2768-mK", tol.get("iso2768", "").lower() == "mk"),
            ("tabla de revisiones (vacía)", tabla(d, "revisiones") is not None),
            ("lista de partes: ítems 1-3 y 5-8 (el 4 puede faltar)", {"1", "2", "3", "5", "6", "7", "8"} <= items(d)),
            ("lista de partes: 8 filas", tabla(d, "lista_partes") is not None and len(tabla(d, "lista_partes")["filas"]) == 8),
            ("globos 1 a 8 (9 globos)", {str(i) for i in range(1, 9)} <= globos),
            ("zonas: letras A-F y números 1-8", set("ABCDEF") <= letras and {str(i) for i in range(1, 9)} <= numeros),
            ("9 notas generales", notas == 9),
            ("vistas: explosión y sección típica", "explosion" in vistas and "seccion" in vistas),
            ("símbolo de tercer ángulo (B-05 Cumple)", bool(b05) and b05["resultado"] == "Cumple"),
            ("fecha real 16 de noviembre de 2016 (B-10 Cumple)", bool(b10) and b10["resultado"] == "Cumple"),
            ("datos del cajetín verificados uno por uno (8 o más)", len(verificados) >= 8),
            ("cota 100 de la sección típica", "100" in valores_cota),
        ],
        "Anexo 33": [
            ("número de plano 4005-0040-M-0001", campo(d, "numero_plano") == "4005-0040-M-0001"),
            ("título «Base para Cabestrante Horizontal»", "BASEPARACABESTRANTEHORIZONTAL" in campo(d, "titulo")),
            ("título sin el recuadro del sello", "AVILA" not in campo(d, "titulo") and "LEY15" not in campo(d, "titulo")),
            ("fecha 27-Ago-2024 (el OCR lee «27-480-2024»)", campo(d, "fecha") == "27-AGO-2024"),
            ("tolerancia general ISO 2768", "2768" in tol.get("texto", "")),
            ("tabla de revisiones (vacía)", tabla(d, "revisiones") is not None),
            ("lista de partes: ítems 1, 2 y 3", items(d) == {"1", "2", "3"}),
            ("globos 1, 2 y 3", globos == {"1", "2", "3"}),
            ("6 notas generales", notas == 6),
            ("vistas: secciones A-A y B-B, detalles A y B", vistas.count("seccion") >= 2 and vistas.count("detalle") >= 2),
            ("8 vistas o más", len(vistas) >= 8),
            ("tamaño A3 (leído con la hoja ampliada)", campo(d, "tamano") == "A3"),
            ("cotas verticales 585 y 600 (leídas con la hoja girada) y cota 200", valores_cota.count("585") >= 2
             and {"600", "200", "235"} <= set(valores_cota)),
            ("tamaños de soldadura «6» fuera de las cotas", "6" not in valores_cota),
            ("fecha real 27 de agosto de 2024 (B-10 Cumple)", bool(b10) and b10["resultado"] == "Cumple"),
        ],
        "Anexo 34": [
            ("capa de texto de otro OCR descartada", d.get("capa_ocr") == "descartada"),
            ("número de plano 5807-421", campo(d, "numero_plano") == "5807-421"),
            ("hoja 1 de 2", campo(d, "hoja").replace("DE", "/") in ("1/2",)),
            ("fecha 25 junio 2012", "2012" in campo(d, "fecha") and "JUNIO" in campo(d, "fecha")),
            ("tabla de revisiones", tabla(d, "revisiones") is not None),
            ("8 notas generales", notas == 8),
            ("zonas: letras A-E y números 1-5", set("ABCDE") <= letras and {str(i) for i in range(1, 6)} <= numeros),
            ("vistas: esquema hidráulico e isométrico", len(vistas) >= 2 and "isometrico" in vistas),
            ("tipo de plano hidráulico (H)", d.get("tipo_plano") == "H"),
            ("fecha real 25 de junio de 2012 (B-10 Cumple)", bool(b10) and b10["resultado"] == "Cumple"),
        ],
    }
    resultado = True
    for descripcion, ok in casos[nombre]:
        resultado &= bool(ok)
        print(f"   {'OK   ' if ok else 'FALLA'} {descripcion}")
    print("   Partes: " + "; ".join(f"{p['parte']} {p['estado'].lower()}" for p in d.get("partes", [])))
    return resultado


def main():
    if not GUIA.exists():
        print("Guía no disponible: se omite la prueba.")
        return 0
    tmp = Path(tempfile.mkdtemp(prefix="rvp_partes_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 150})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "Guía" in l["nombre"])
    ok = True
    for pagina, nombre in ((112, "Anexo 32"), (113, "Anexo 33"), (114, "Anexo 34")):
        ruta = tmp / f"{nombre}.pdf"
        with fitz.open(str(GUIA)) as guia, fitz.open() as pdf:
            pdf.insert_pdf(guia, from_page=pagina - 1, to_page=pagina - 1)
            pdf.save(str(ruta))
        inicio = time.time()
        aid = motor.ejecutar(db, config, ruta, {"lista_id": lista})
        a = db.obtener_analisis(aid)
        d = a["datos_rotulo"]["1"]
        modelo = modelo_plano.cargar(a["carpeta"])["hojas"][0]
        print(f"{nombre} (p. {pagina}, {time.time() - inicio:.0f} s)")
        ok &= comprobar(nombre, d, modelo, db.hallazgos(aid))
    print("OK" if ok else "FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
