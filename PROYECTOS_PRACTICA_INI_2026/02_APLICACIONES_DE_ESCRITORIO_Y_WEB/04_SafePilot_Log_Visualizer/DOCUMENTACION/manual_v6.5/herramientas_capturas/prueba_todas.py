"""Observación: cuánto tarda «Todas» con un tránsito de muchas embarcaciones (sin mostrar ventanas)."""
import sys
import time

sys.path.insert(0, r"D:\SafePilot_Documentacion\herramientas_capturas")
import capturas_base as B  # noqa: E402

v = B.v
v.zona_archivos.agregar([sys.argv[1]])
v.procesar()
B.E.esperar(500)
B.E.esperar_hasta(lambda: v.worker is None and v.resultados)
B.E.esperar(2000)
print("cargado; buques:", len(v.vessels), flush=True)
v.panel_buques.btn_todas.click()
t0 = time.time()
ultimo = ""
while time.time() - t0 < 600:
    B.E.esperar(2000)
    estado = v.lbl_estado.text()
    if estado != ultimo:
        print("%6.1f s  %s" % (time.time() - t0, estado), flush=True)
        ultimo = estado
    if "Preparando" not in estado and time.time() - t0 > 5:
        break
print("fin a los %.1f s; visibles en escena: %d" % (time.time() - t0, len([p for p in v.escena.pistas if len(p)])), flush=True)
v.panel_escala.btn_centrar.click()
B.E.esperar(4000)
B.guardar("p24_todas", v)
