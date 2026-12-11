"""Diapositiva «Bóveda de planos» (Saúl) con el estilo de la presentación.
Uso: py -I diapositiva.py <completa.pptx> <solo_contenido.pptx>
- completa: etiqueta, título, logo y contenido (para revisar el aspecto).
- solo_contenido: solo lo que va dentro del espacio reservado (para pegarlo en Canva)."""
import sys

GEN = "D:/ClaudeTemp/PresentacionViernes/generar_ppt.py"
codigo = open(GEN, encoding="utf-8").read()
cabecera = codigo.split("# ================================================================= 1. Portada")[0]

CAPS = "D:/ClaudeTemp/PresentacionViernes/boveda/zip/BOVEDA DE PLANOS"
NOTAS = ("Bóveda de planos. Primera parte: se ordenó el catálogo de la bóveda (255,852 archivos de planos) con el índice "
         "de series madre; 74,879 planos quedaron ligados a su edificio o lugar (1,195 lugares) y el resto quedó "
         "marcado para revisión, sin forzar códigos dudosos. Segunda parte: la demostración Búsqueda de planos permite "
         "pulsar un edificio en el mapa, filtrar por disciplina, descargar el plano y comprobarlo con su cajetín. "
         "Caso de prueba: edificio 721 de Corozal Oeste, plano 2077-405. Pendiente: incorporarlo al visor "
         "Infraestructura de la ACP.")


def construir(salida, completa):
    g = {"__name__": "gen"}
    exec(cabecera, g)
    if completa:
        s = g["diapositiva"]("SAÚL", "Bóveda de planos", NOTAS)
    else:
        s = g["prs"].slides.add_slide(g["VACIO"])
        s.notes_slide.notes_text_frame.text = NOTAS
    g["lead"](s, "Ordena los planos de ingeniería por edificio y permite buscarlos desde un mapa.")
    g["vinetas"](s, 0.6, 3.05, 4.05, 3.8, [
        "Catálogo de la bóveda ordenado con el índice de series madre",
        "En el mapa se elige un edificio y aparecen sus planos por disciplina",
        "El plano se descarga y se comprueba con su cajetín (prueba: edificio 721)",
        "Próximo paso: incorporarlo al visor Infraestructura de la ACP"])
    g["imagen"](s, f"{CAPS}/Screenshot 2026-12-10 082735.png", 5.0, 1.78, 7.73, 3.76, "contain",
                recorte=(0, 0, 1, 792 / 876), alinear="l", arriba=True,
                pie="Búsqueda de planos: edificio 721 (Corozal Oeste), filtro por disciplina y listado")
    datos = [("255,852", "planos revisados del catálogo"), ("74,879", "ligados a su edificio o lugar"),
             ("1,195", "edificios y lugares con planos")]
    w = (7.73 - 2 * 0.16) / 3
    for i, (num, txt) in enumerate(datos):
        x = 5.0 + i * (w + 0.16)
        g["caja"](s, x, 6.0, w, 0.85, g["CLARO"], g["MSO_SHAPE"].ROUNDED_RECTANGLE, radio=0.12)
        g["texto"](s, x + 0.2, 6.0, w - 0.3, 0.85, [[(num, {"size": 22, "bold": True, "color": g["COLOR"]["SAÚL"]})],
                                                   [(txt, {"size": 11, "color": g["GRIS"]})]],
                   anchor=g["MSO_ANCHOR"].MIDDLE)
    g["prs"].save(salida)
    print("ok", salida)


construir(sys.argv[1], True)
construir(sys.argv[2], False)
