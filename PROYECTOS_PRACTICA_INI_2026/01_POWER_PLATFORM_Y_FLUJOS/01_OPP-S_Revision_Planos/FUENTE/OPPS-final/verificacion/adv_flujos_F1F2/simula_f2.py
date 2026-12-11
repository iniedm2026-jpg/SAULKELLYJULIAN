# Simula Tipo_de_aviso del flujo OPPSdiasFaltantesDiario (06:00 diario) para proyectos creados a las 10:00 del dia 0.
def tipo(dias, guardado, trans, fix=False):
    g = 0 if guardado == "" else float(guardado)
    cond = (dias == 7) or (g > 7) or (fix and trans <= 1)
    if dias <= 7 and dias >= 0 and cond:
        return "semana"
    if trans > 0 and trans % 7 == 0:
        return "atraso" if dias < 0 else "semanal"
    return ""
for fix in (False, True):
    print("== con correccion" if fix else "== borrador actual")
    for plazo in range(5, 23):
        guardado = str(plazo)          # OPPScreateFolderProy guarda Text(wDias)
        avisos = []
        for d in range(1, 30):        # ejecuciones de las 06:00 de los dias 1..29
            dias = plazo - d
            if guardado == str(dias):
                continue               # Cambio_desde_la_ultima_ejecucion = falso
            t = tipo(dias, guardado, d, fix)
            guardado = str(dias)
            if t:
                avisos.append(f"d{d}:{t}({dias})")
        print(f"plazo {plazo:2}:", " ".join(avisos[:4]))
