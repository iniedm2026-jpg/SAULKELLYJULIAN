"""Datos de ingeniería mecánica y ortografía de la versión 2.7.4, sin analizar planos:
- grados IT y desviaciones ISO 286 conocidos (⌀25 H7 = +0.021/0, ⌀25 h6 = 0/−0.013, ⌀8.68 in H11 = +.0114 in);
- espesores de plancha escritos en la lista de partes («Plancha de 3" A36», «PL 3/4», «Placa de 12.7 mm»);
- tildes y eñes en español («Tip.», «LAMINAS», «SECCION», «DISENO»), sin avisar de lo que está bien ni de un nombre
  en inglés («TENSION ROD»);
- escalas con el formato «1:N» (2.7.5);
- las prácticas del plano modelo 25119 (pulgadas, fuentes, escalas) quedan «No aplica» y un error no.
Uso: py -3.12 pruebas\\probar_ingenieria.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from rvp import ingenieria, ortografia, referencia  # noqa: E402
from rvp.modelos import Hallazgo  # noqa: E402
from rvp.reglas_dm import FORMATO_ESCALA  # noqa: E402


def cerca(a, b, tol=1e-6):
    return a is not None and abs(a - b) <= tol


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    h7 = ingenieria.desviaciones_iso286(25, "H7")
    h6 = ingenieria.desviaciones_iso286(25, "h6")
    js7 = ingenieria.desviaciones_iso286(25, "JS7")
    h11 = ingenieria.desviaciones_iso286(8.68 * 25.4, "H11")

    def hallazgo(codigo, evidencia):
        return Hallazgo(criterio_codigo=codigo, categoria="", criterio="", prioridad="Baja", resultado="Hallazgo", hoja=1,
                        evidencia=evidencia, ubicacion="", caja=None, recomendacion="Algo", confianza=80, origen="Regla",
                        certeza="Observable")

    practicas = [hallazgo("E-02", "Plano en pulgadas (según la nota de unidades): …"),
                 hallazgo("I-07", "Fuentes distintas de Calibri en el dibujo y las notas: Tahoma (3 textos)"),
                 hallazgo("I-07", "4 texto(s) de menos de 1.5 mm: «A» 1.2 mm."),
                 hallazgo("A-03", "No se encontró el número de plano en el cajetín.")]
    referencia.aceptar_practicas_del_modelo(practicas)
    pruebas = [
        ("IT7 de 18 a 30 mm = 21 µm", ingenieria.grado_it(25, 7) == 21),
        ("IT11 de 180 a 250 mm = 290 µm", ingenieria.grado_it(220.5, 11) == 290),
        ("IT12 de 180 a 250 mm = 460 µm", ingenieria.grado_it(220.5, 12) == 460),
        ("⌀25 H7 = +0.021/0", h7 and cerca(h7[0], 0.021) and cerca(h7[1], 0.0)),
        ("⌀25 h6 = 0/−0.013", h6 and cerca(h6[0], 0.0) and cerca(h6[1], -0.013)),
        ("⌀25 JS7 = ±0.0105", js7 and cerca(js7[0], 0.0105) and cerca(js7[1], -0.0105)),
        ("⌀8.68 in H11 = +.0114 in (a dos decimales, +.01)", h11 and round(h11[0] / 25.4, 2) == 0.01),
        ("clase sin comprobar (g6)", ingenieria.desviaciones_iso286(25, "g6") is None),
        ("«Plancha de 3\" A36» = 3 in", ingenieria.espesor('Plancha de 3" A36') == (3.0, "in")),
        ("«Plancha de 1/4\" A36» = 0.25 in", ingenieria.espesor('Plancha de 1/4" A36') == (0.25, "in")),
        ("«PL 3/4» = 0.75", ingenieria.espesor("PL 3/4") == (0.75, "")),
        ("«Placa de 12.7 mm» = 12.7 mm", ingenieria.espesor("Placa de 12.7 mm") == (12.7, "mm")),
        ("«Acero ASTM A36» no es un espesor", ingenieria.espesor("Acero ASTM A36") is None),
        ("«Tip.» → «Típ.»", ortografia.tildes("Detalle C Tip.") == [("Tip", "Típ")]),
        ("«LAMINAS», «SEGUN», «SECCION»", ortografia.tildes("LAMINAS SEGUN SECCION A-A")
         == [("LAMINAS", "LÁMINAS"), ("SEGUN", "SEGÚN"), ("SECCION", "SECCIÓN")]),
        ("«Revision del DISENO»", ortografia.tildes("Revision del DISENO") == [("Revision", "Revisión"), ("DISENO", "DISEÑO")]),
        ("lo que está bien no se marca", ortografia.tildes("Sección B-B Típ. Diseñado Ingeniería") == []),
        ("«esta» y «limite» (otras palabras) no se marcan", ortografia.tildes("esta pieza al limite") == []),
        ("un nombre en inglés no se marca («TENSION ROD»)", ortografia.tildes("TENSION ROD") == []),
        ("hoja en español o en inglés", ortografia.es_espanol(["Todas las medidas están en pulgadas"])
         and not ortografia.es_espanol(["ALL DIMENSIONS ARE IN INCHES"])),
        ("escalas «1:10», «1 : 18» y «2:1» con dos puntos", all(FORMATO_ESCALA.match(x) for x in ("1:10", "1 : 18", "2:1"))),
        ("escalas «1/10», «1/4\"=1'» y «FULL SIZE» en otro formato",
         not any(FORMATO_ESCALA.match(x) for x in ("1/10", "1/4\"=1'", "FULL SIZE"))),
        ("pulgadas y fuentes del plano modelo: No aplica", [x.resultado for x in practicas[:2]] == ["No aplica", "No aplica"]),
        ("letra chica y sin número: siguen siendo errores", [x.resultado for x in practicas[2:]] == ["Hallazgo", "Hallazgo"]),
    ]
    fallos = [n for n, ok in pruebas if not ok]
    for n, ok in pruebas:
        print(f"  {'OK   ' if ok else 'FALLA'} {n}")
    print(f"Ingeniería y ortografía: {len(pruebas) - len(fallos)}/{len(pruebas)} comprobaciones"
          + ("" if not fallos else f". Fallan: {'; '.join(fallos)}"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
