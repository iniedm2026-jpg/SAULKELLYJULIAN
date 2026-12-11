"""Detector de símbolos en escaneos: prueba de integración con la aplicación.

1. Escaneo simulado del 5029-201 (76 globos) y del 5029-204 (9 marcos GD&T y 5 símbolos de dato). La hoja vectorial se
   rasteriza a 150 ppp con desenfoque, ruido y JPEG, y se guarda como PDF de imagen. Se analiza con la lista DM y se
   cuentan los símbolos del detector cuyo centro cae dentro de un objeto de Inventor del mismo tipo (tomado del .idw).
   El modelo incluido se entrenó con las 30 hojas 5029: esta parte verifica la integración, no la generalización
   (la validación con hojas no vistas está en entrenamiento/evaluar.py).
2. Símbolo de proyección dibujado en el 5029-211, en tercer y en primer ángulo:
   - en el PDF vectorial, B-05 lo lee por geometría (círculos junto al extremo angosto del cono = tercer ángulo);
   - en el escaneo simulado, lo encuentra el detector con el ángulo correcto.
3. Escaneos reales: Anexos 32 (SK-55-17) y 33 (4005-0040-M-0001) de la Guía ACP, planos de Diseño de Máquinas con el
   símbolo de tercer ángulo en el cajetín. El detector debe encontrarlo y B-05 debe quedar «Cumple» con certeza Inferencia.
Uso: py -3.12 pruebas\\probar_detector.py
"""
import json
import sys
import tempfile
import zipfile
from pathlib import Path

import cv2
import fitz
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import detector, inventor, modelo_plano, motor  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

PDF = RAIZ / "Planos" / "PDF"
GUIA = RAIZ / "Nuevo visor artificial" / "03_normas_y_bibliografia" / "Guía para el desarrollo de planos.pdf"
MM = 72 / 25.4
MINIMOS = {"globo": 0.85, "marco_gdt": 0.7, "simbolo_dato": 0.6}  # sensibilidad mínima esperada
# Fracción máxima de detecciones sin objeto de Inventor del mismo tipo. El símbolo de dato del detector no alimenta
# ninguna regla (solo se muestra en la capa) y se confunde con cotas giradas dentro de un recuadro: se informa sin exigirlo.
MAX_FALSAS = {"globo": 0.1, "marco_gdt": 0.2, "simbolo_dato": 1.0}


def escanear(origen, destino, dpi=150, semilla=0):
    """PDF de imagen con desenfoque, ruido y compresión JPEG, como un escaneo."""
    rng = np.random.default_rng(semilla)
    with fitz.open(str(origen)) as doc, fitz.open() as salida:
        for pagina in doc:
            pix = pagina.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY, alpha=False)
            img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).astype(np.float32)
            img = cv2.GaussianBlur(img, (0, 0), 0.7) + rng.normal(0, 8, img.shape)
            img = np.clip(img * 0.92 + 14, 0, 255).astype(np.uint8)
            jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 70])[1].tobytes()
            nueva = salida.new_page(width=pagina.rect.width, height=pagina.rect.height)
            nueva.insert_image(nueva.rect, stream=jpg)
        salida.save(str(destino))


def dibujar_proyeccion(origen, destino, angulo, cx_mm=200, cy_mm=100, D=10.0):
    """Símbolo de proyección vectorial: cono con el extremo angosto a la izquierda; círculos a la izquierda (tercer
    ángulo) o a la derecha (primer ángulo)."""
    d, L, g = D * 0.5, D * 1.2, D * 0.4
    with fitz.open(str(origen)) as doc:
        p = doc[0]
        if angulo == "tercer":
            centro, x0 = (cx_mm, cy_mm), cx_mm + D / 2 + g
        else:
            x0 = cx_mm - D / 2 - g - L
            centro = (cx_mm, cy_mm)
        for r in (D / 2, d / 2):
            s = p.new_shape()
            s.draw_circle(fitz.Point(centro[0] * MM, centro[1] * MM), r * MM)
            s.finish(color=(0, 0, 0), width=0.7)
            s.commit()
        s = p.new_shape()
        pts = [(x0, cy_mm - d / 2), (x0 + L, cy_mm - D / 2), (x0 + L, cy_mm + D / 2), (x0, cy_mm + d / 2), (x0, cy_mm - d / 2)]
        s.draw_polyline([fitz.Point(x * MM, y * MM) for x, y in pts])
        s.finish(color=(0, 0, 0), width=0.7)
        s.commit()
        doc.save(str(destino))


def verdad_idw(carpeta_idw, prefijo):
    ruta = next(p for p in carpeta_idw.rglob("*.idw") if p.name.startswith(prefijo))
    modelos, _ = inventor.convertir(ruta, carpeta_idw / f"{prefijo}.pdf")
    m = modelos[0]
    return [(a["tipo"], a["caja"]) for a in m["anotaciones"] if a["tipo"] in MINIMOS and not a["fuera"]], m["tamano_mm"]


def comparar(simbolos, verdad, tamano_mm):
    margen = (1.5 / tamano_mm[0], 1.5 / tamano_mm[1])
    salida = {}
    for tipo in MINIMOS:
        v = [c for t, c in verdad if t == tipo]
        if not v:
            continue
        dets = [s for s in simbolos if s["tipo"] == tipo and s.get("origen") == "detector"]
        hallados = sum(1 for c in v if any(c[0] - margen[0] <= (s["caja"][0] + s["caja"][2]) / 2 <= c[2] + margen[0] and
                                           c[1] - margen[1] <= (s["caja"][1] + s["caja"][3]) / 2 <= c[3] + margen[1] for s in dets))
        falsas = sum(1 for s in dets if not any(c[0] - margen[0] <= (s["caja"][0] + s["caja"][2]) / 2 <= c[2] + margen[0] and
                                                c[1] - margen[1] <= (s["caja"][1] + s["caja"][3]) / 2 <= c[3] + margen[1] for c in v))
        salida[tipo] = (hallados, len(v), falsas, len(dets))
    return salida


def main():
    if not detector.disponible():
        print("FALLA: el modelo del detector no está en rvp/recursos/detector.")
        return 1
    tmp = Path(tempfile.mkdtemp(prefix="rvp_det_"))
    with zipfile.ZipFile(RAIZ / "Planos" / "Planos.zip") as z:
        for n in z.namelist():
            if n.split("/")[-1].startswith(("5029-201", "5029-204")) and n.endswith(".idw"):
                z.extract(n, tmp / "idw")
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config.update({"carpeta_datos": str(tmp / "datos"), "dpi_render": 150})
    db = BaseDatos(tmp / "datos")
    lista = next(l["id"] for l in db.listas() if "Guía" in l["nombre"])
    ok = True

    print("1. Escaneo simulado de planos con globos, marcos GD&T y símbolos de dato")
    for prefijo, nombre in (("5029-201", "5029-201 - GENERAL ASSEMBLY - 03.pdf"), ("5029-204", "5029-204 - LARGE PEDESTAL (DRI) - 07.pdf")):
        verdad, tamano = verdad_idw(tmp / "idw", prefijo)
        escaneo = tmp / f"{prefijo} escaneado.pdf"
        escanear(PDF / nombre, escaneo)
        aid = motor.ejecutar(db, config, escaneo, {"lista_id": lista})
        a = db.obtener_analisis(aid)
        hoja = modelo_plano.cargar(a["carpeta"])["hojas"][0]
        for tipo, (hallados, total, falsas, dets) in comparar(hoja["simbolos"], verdad, tamano).items():
            sens = hallados / total
            frac = falsas / max(dets, 1)
            bien = sens >= MINIMOS[tipo] and frac <= MAX_FALSAS[tipo]
            ok &= bien
            print(f"   {prefijo} {tipo:13} hallados {hallados:3} de {total:3} ({sens:.0%})  detecciones {dets:3}, "
                  f"sin objeto {falsas} ({frac:.0%})  {'OK' if bien else 'FALLA'}")
        print(f"   {prefijo} globos con número leído para H-02: {len(hoja['globos'])}; capa de símbolos: "
              f"{len(list((Path(a['carpeta']) / 'simbolos').glob('hoja_*.png')))} imagen(es)")

    print("2. Símbolo de proyección (5029-211)")
    base = PDF / "5029-211 - STEM PIN.pdf"
    for angulo in ("tercer", "primer"):
        vectorial = tmp / f"5029-211 {angulo}.pdf"
        dibujar_proyeccion(base, vectorial, angulo)
        escaneo = tmp / f"5029-211 {angulo} escaneado.pdf"
        escanear(vectorial, escaneo, semilla=1)
        for ruta, origen_esperado in ((vectorial, "vector"), (escaneo, "detector")):
            aid = motor.ejecutar(db, config, ruta, {"lista_id": lista})
            a = db.obtener_analisis(aid)
            hoja = modelo_plano.cargar(a["carpeta"])["hojas"][0]
            s = next((x for x in hoja["simbolos"] if x["tipo"] == "proyeccion"), None)
            b05 = next((x for x in db.hallazgos(aid) if x["criterio_codigo"] == "B-05"), None)
            esperado = "Cumple" if angulo == "tercer" else "Hallazgo"
            bien = bool(s) and s.get("angulo") == angulo and s.get("origen") == origen_esperado and b05 and b05["resultado"] == esperado
            ok &= bien
            desc = "no encontrado"
            if s:
                desc = f"{s.get('angulo') or 'sin ángulo'} ({s.get('origen')})"
                if s.get("confianza") is not None:
                    desc += f", confianza {s['confianza']:.2f}"
            desc_b05 = f"{b05['resultado']} [{b05['certeza']}]" if b05 else "—"
            print(f"   {angulo:6} {origen_esperado:8}: símbolo {desc}; B-05 {desc_b05}  {'OK' if bien else 'FALLA'}")

    print("3. Escaneos reales de la Guía ACP (Anexos 32 y 33)")
    if not GUIA.exists():
        print("   Guía no disponible: se omite.")
    for pagina, nombre in ((112, "Anexo 32 SK-55-17"), (113, "Anexo 33 4005-0040-M-0001")) if GUIA.exists() else ():
        ruta = tmp / f"{nombre}.pdf"
        with fitz.open(str(GUIA)) as guia, fitz.open() as pdf:
            pdf.insert_pdf(guia, from_page=pagina - 1, to_page=pagina - 1)
            pdf.save(str(ruta))
        aid = motor.ejecutar(db, config, ruta, {"lista_id": lista})
        a = db.obtener_analisis(aid)
        hoja = modelo_plano.cargar(a["carpeta"])["hojas"][0]
        s = next((x for x in hoja["simbolos"] if x["tipo"] == "proyeccion"), None)
        b05 = next((x for x in db.hallazgos(aid) if x["criterio_codigo"] == "B-05"), None)
        bien = bool(s) and s.get("angulo") == "tercer" and b05 and b05["resultado"] == "Cumple"
        ok &= bien
        conteo = {}
        for x in hoja["simbolos"]:
            conteo[x["tipo"]] = conteo.get(x["tipo"], 0) + 1
        desc = f"{s.get('angulo')} ({s.get('origen')}, confianza {s.get('confianza') or 0:.2f})" if s else "no encontrado"
        print(f"   {nombre}: proyección {desc}; B-05 {b05['resultado'] if b05 else '—'}; símbolos {conteo}  {'OK' if bien else 'FALLA'}")
        print(f"      capa: {Path(a['carpeta']) / 'simbolos' / 'hoja_001.png'}")
    print("OK" if ok else "FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
