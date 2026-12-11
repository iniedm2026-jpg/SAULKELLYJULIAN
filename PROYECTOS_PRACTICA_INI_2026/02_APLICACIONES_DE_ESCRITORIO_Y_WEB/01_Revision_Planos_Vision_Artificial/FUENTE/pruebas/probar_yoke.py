"""Plano «25119 - Yoke Panquiaco 2» (Inventor 2025, formato «Canal de Panamá», 2 hojas): el análisis completo con la lista
«Guía ACP 2025» da los hallazgos que se ven en el plano y no los que salían de leerlo mal.

Lo que trae el plano y debe salir:
- sin número de plano (A-03, las dos hojas) y la casilla de escala en blanco con varias escalas en las vistas (D-04);
- dos vistas con el mismo título «Filler Ring B: Vista Frontal» en la hoja 2 (C-04);
- 3 cotas con ajuste y desviaciones entre paréntesis («⌀8.68 H11 (+.01/-.00)»: F-01) y 3 soldaduras en la hoja 1 (G-04).
Lo que no debe salir (errores de lectura corregidos en 2.7.3):
- los tamaños y ángulos de las soldaduras apiladas como cotas en fracciones (E-06) o ángulos (E-13);
- «EQUIPO DE» (del cargo «Equipo de Diseño de Máquinas») como lugar de uso (A-02) y el apellido del sello como abreviatura
  (I-06, «TREJOS.»);
- el tamaño «B» con dudas, la tabla de revisiones con dudas por comparar su descripción con lo impreso, y los nombres
  subrayados del cajetín con dudas por el OCR de la hoja entera.
Uso: py -3.12 pruebas\\probar_yoke.py
"""
import json
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import motor, referencia  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

PDF = RAIZ / "pruebas" / "reales" / "25119 - Yoke Panquiaco 2.pdf"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    datos = Path(tempfile.mkdtemp(prefix="rvp_yoke_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config["carpeta_datos"] = str(datos)
    db = BaseDatos(datos)
    lista = next(l["id"] for l in db.listas() if "2025" in l["nombre"])
    aid = motor.ejecutar(db, config, PDF, {"lista_id": lista})
    a = db.obtener_analisis(aid)
    hallazgos = db.hallazgos(aid)

    def de(codigo, hoja):
        return [x for x in hallazgos if x["criterio_codigo"] == codigo and str(x["hoja"]) == str(hoja)]

    def resultado(codigo, hoja):
        return {x["resultado"] for x in de(codigo, hoja)}

    def evidencia(codigo, hoja):
        return " ".join(x["evidencia"] for x in de(codigo, hoja))

    def dato(hoja, nombre):
        filas = ((a["datos_rotulo"] or {}).get(str(hoja)) or {}).get("verificacion", {}).get("datos", [])
        return next((f for f in filas if f.get("dato") == nombre), {})

    def cotas(hoja):
        return ((a["datos_rotulo"] or {}).get(str(hoja)) or {}).get("verificacion", {}).get("cotas", [])

    general = {(es, en): v for _, es, en, v in referencia.informacion_general(a, hallazgos)}

    pruebas = [
        ("sin número de plano (A-03, hoja 1)", resultado("A-03", 1) == {"Hallazgo"}),
        ("sin número de plano (A-03, hoja 2)", resultado("A-03", 2) == {"Hallazgo"}),
        ("escala del cajetín en blanco con varias escalas (D-04, hoja 1)",
         "Hallazgo" in resultado("D-04", 1) and "en blanco" in evidencia("D-04", 1)),
        ("escala del cajetín en blanco, no tomada de una vista «1/8» (D-04, hoja 2)",
         "Hallazgo" in resultado("D-04", 2) and "en blanco" in evidencia("D-04", 2)),
        ("dos vistas con el mismo título (C-04, hoja 2)",
         "Hallazgo" in resultado("C-04", 2) and "Filler Ring B: Vista Frontal" in evidencia("C-04", 2)),
        ("las 9 vistas de la hoja 2", len(((a["datos_rotulo"] or {}).get("2") or {}).get("vistas", [])) == 9),
        ("3 cotas con ajuste y tolerancia propia (F-01, hoja 2)", "3 cota(s) con tolerancia propia" in evidencia("F-01", 2)),
        ("cotas con ajuste completas", sum(1 for c in cotas(2) if c["cota"].startswith(("⌀8.68 H11 (", "⌀7.51 H11 (",
                                                                                         "⌀8.68 H12 ("))) == 3),
        ("42 cotas en la hoja 2 y 9 en la hoja 1", len(cotas(2)) == 42 and len(cotas(1)) == 9),
        ("3 soldaduras con sus datos (G-04, hoja 1)", "3 símbolo(s) de soldadura" in evidencia("G-04", 1)),
        ("los datos de las soldaduras no son cotas en fracciones (E-06, hoja 1)", resultado("E-06", 1) == {"Cumple"}),
        ("ni ángulos (E-13, hoja 1)", "Hallazgo" not in resultado("E-13", 1) and "ángulo(s)" not in evidencia("E-13", 1)),
        ("A-02 no toma «EQUIPO DE» del cargo de quien revisa", "EQUIPO DE" not in evidencia("A-02", 1).upper()),
        ("I-06 no toma el apellido del sello como abreviatura", "TREJOS" not in evidencia("I-06", 1).upper()),
        ("tamaño «B» = ANSI B, como la hoja medida", dato(1, "Tamaño de hoja").get("estado") == "Correcto"),
        ("la tabla de revisiones coincide con lo impreso", dato(1, "Tabla de revisiones").get("estado") == "Correcto"),
        ("los nombres subrayados del cajetín coinciden con lo impreso (hoja 1)",
         dato(1, "Revisado por").get("estado") == "Correcto" and dato(1, "Presentado por").get("estado") == "Correcto"),
        ("la nota 6 lleva sus abreviaturas", any("CJP: Soldadura de penetración completa" in i.get("texto", "")
                                                 for n in (((a["datos_rotulo"] or {}).get("1") or {}).get("notas") or [])
                                                 for i in n.get("items", []))),
        # 2.7.4: el plano modelo de la aplicación se compara consigo mismo y la información general sale en dos idiomas
        ("el plano modelo tiene todos sus elementos (B-09, hoja 1)", resultado("B-09", 1) == {"Cumple"}),
        ("el plano modelo tiene todos sus elementos (B-09, hoja 2)", resultado("B-09", 2) == {"Cumple"}),
        ("información general: responsables con su cargo",
         "Supervisor Interino" in general.get(("Revisado por", "Reviewed by"), "")
         and "Gerente, División de Ingeniería" in general.get(("Aprobado por", "Approved by"), "")
         and "Ingeniería Electromecánica" in general.get(("Presentado por", "Submitted by"), "")
         and "Gerente, División" not in general.get(("Presentado por", "Submitted by"), "")),
        ("información general: verificado en blanco, sello sin firmar",
         general.get(("Verificado por", "Checked by")) == referencia.EN_BLANCO
         and "LICENCIA No. 2023-024-051" in general.get(("Sello de idoneidad", "Professional seal"), "")
         and "Hoja 1: no" in general.get(("Firmado", "Signed"), "")),
        ("información general: peso, materiales y normas",
         "2230 lb" in general.get(("Peso", "Weight"), "") and general.get(("Materiales", "Materials")) == "Acero ASTM A36"
         and all(x in general.get(("Normas citadas", "Standards cited"), "") for x in ("AWS D1.1", "ASTM A36", "ISO 2768"))),
        ("datos del cajetín en español y en inglés", referencia.bilingue("Dibujado por") == "Dibujado por / Drawn by"
         and referencia.bilingue("Aprobado por") == "Aprobado por / Approved by"),
        # 2.7.4: solo errores; lo que el plano modelo hace (pulgadas, fuentes, escalas, sin zonas…) no es un hallazgo
        ("los hallazgos son solo errores", {x["criterio_codigo"] for x in hallazgos if x["resultado"] == "Hallazgo"}
         == {"A-03", "B-03", "B-08", "D-04", "C-04", "N-01", "D-07"}),
        # 2.7.5: las escalas con dos puntos, como «Escala 1 : 18»; la «Escala 1/8» de una vista es un hallazgo
        ("la escala «1/8» es un hallazgo (D-07, hoja 2)", resultado("D-07", 2) == {"Hallazgo"}
         and "«1/8» (es 1:8)" in evidencia("D-07", 2)),
        ("las escalas «1 : 18» cumplen (D-07, hoja 1)", resultado("D-07", 1) == {"Cumple"}),
        ("las pulgadas no son un hallazgo (E-02)", "Hallazgo" not in resultado("E-02", 1) | resultado("E-02", 2)),
        ("ortografía: «Tip.» sin tilde y la nota «1.Verificar»", "«Tip» → «Típ»" in evidencia("N-01", 1)
         and "1.Verificar" in evidencia("N-01", 1) and "1.Verificar" in evidencia("N-01", 2)),
        ("ortografía: «Bearing plate» y «Bearing Plate»", "Bearing plate" in evidencia("N-01", 2)),
        ("los 3 ajustes con las desviaciones de su clase ISO 286 (F-08)", resultado("F-08", 2) == {"Cumple"}
         and evidencia("F-08", 2).startswith("3 ajuste(s)")),
        ("espesores de la lista de partes en las cotas (E-17)", resultado("E-17", 0) == {"Cumple"}
         and all(x in evidencia("E-17", 0) for x in ("= cota 3.00", "= cota 2.00", "(⌀8.00 − ⌀7.51)/2"))),
        ("las notas no se juzgan por el material (N-05)", "material" not in (evidencia("N-05", 1) + evidencia("N-05", 2)).lower()),
    ]
    fallos = [n for n, ok in pruebas if not ok]
    for n, ok in pruebas:
        print(f"  {'OK   ' if ok else 'FALLA'} {n}")
    print(f"Yoke Panquiaco: {len(pruebas) - len(fallos)}/{len(pruebas)} comprobaciones; hallazgos A{a['altas']} M{a['medias']} "
          f"B{a['bajas']}" + ("" if not fallos else f". Fallan: {'; '.join(fallos)}"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
