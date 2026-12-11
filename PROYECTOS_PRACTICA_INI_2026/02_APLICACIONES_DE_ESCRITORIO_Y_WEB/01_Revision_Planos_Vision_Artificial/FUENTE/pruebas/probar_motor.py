"""Prueba de extremo a extremo del motor sobre las muestras sintéticas (sin interfaz), con la lista general."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rvp import motor, reporte  # noqa: E402
from rvp.datos import BaseDatos  # noqa: E402
from rvp.rutas import CONFIG_PREDETERMINADA  # noqa: E402

MUESTRAS = Path(__file__).parent / "muestras"
MARCAS = {"Cumple": "  ok", "Hallazgo": "  XX", "No verificable": "  ??", "No aplica": "  --"}


def main():
    tmp = Path(tempfile.mkdtemp(prefix="rvp_prueba_"))
    config = json.loads(json.dumps(CONFIG_PREDETERMINADA))
    config["carpeta_datos"] = str(tmp)
    db = BaseDatos(tmp)
    general = next(l["id"] for l in db.listas() if "general" in l["nombre"].lower())
    archivos = sys.argv[1:] or sorted(str(p) for p in MUESTRAS.iterdir() if p.suffix.lower() in (".pdf", ".png", ".dxf"))
    for ruta in archivos:
        aid = motor.ejecutar(db, config, ruta, {"numero": "", "revision": "B" if "RevB" in ruta else "", "lista_id": general},
                             progreso=lambda t, a=None: None)
        a = db.obtener_analisis(aid)
        print(f"\n=== {Path(ruta).name}: {a['resultado']} (alta {a['altas']}, media {a['medias']}, baja {a['bajas']})"
              f"  ({a['duracion']} s, {a['hojas']} hoja/s)")
        for adv in a["advertencias"]:
            print("  ! ", adv)
        for hoja, d in a["datos_rotulo"].items():
            print(f"  hoja {hoja} [{d['texto']}, rótulo {d['rotulo_confianza']}%]: {d['campos']}")
            if d["revisiones"]:
                print("     revisiones:", d["revisiones"])
        for h in db.hallazgos(aid):
            print(f"{MARCAS.get(h['resultado'], '  ..')} #{h['numero']:>2} h{h['hoja']} {h['criterio_codigo']} [{h['prioridad']}] "
                  f"{h['evidencia'][:110]}")
        pdf = reporte.generar_pdf(db, aid, tmp / f"{a['codigo']}.pdf")
        xls = reporte.generar_excel(db, aid, tmp / f"{a['codigo']}.xlsx")
        md = reporte.generar_markdown(db, aid, tmp / f"{a['codigo']}.md")
        print("  reportes:", pdf.name, xls.name, md.name)
    print("\nDatos de prueba en", tmp)


if __name__ == "__main__":
    main()
