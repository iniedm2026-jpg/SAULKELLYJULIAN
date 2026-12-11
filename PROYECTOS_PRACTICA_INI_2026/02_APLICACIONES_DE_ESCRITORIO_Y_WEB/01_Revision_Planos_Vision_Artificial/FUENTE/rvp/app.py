"""Punto de entrada: interfaz gráfica o análisis por línea de comandos.

Uso por línea de comandos:
    RevisionPlanos.exe --analizar <archivo|carpeta> [--salida <carpeta>] [--lista "<nombre o parte>"] [--juego]
                       [--numero 5029-211] [--revision B]

Con --juego, los archivos se analizan como un lote y al final se cruzan entre sí (lista de planos, materiales,
referencias, revisiones). Genera por plano un PDF, un Excel y un informe Markdown, y resumen_analisis.json.
"""
import argparse
import json
import sys
from pathlib import Path


def _cli(args):
    from . import motor, reporte
    from .datos import BaseDatos
    from .documento import EXTENSIONES
    from .rutas import cargar_config, carpeta_datos

    config = cargar_config()
    db = BaseDatos(carpeta_datos(config))
    origen = Path(args.analizar)
    archivos = sorted(p for p in origen.rglob("*") if p.suffix.lower() in EXTENSIONES
                      and not p.name.lower().startswith("copy of")) if origen.is_dir() else [origen]
    salida = Path(args.salida) if args.salida else Path.cwd()
    salida.mkdir(parents=True, exist_ok=True)
    lista_id = None
    if args.lista:
        lista_id = next((l["id"] for l in db.listas(solo_activas=True) if args.lista.lower() in l["nombre"].lower()), None)
        if lista_id is None:
            print(f"No existe una lista que contenga «{args.lista}».", file=sys.stderr)
            return 2
    lote = db.nuevo_codigo("LOTE") if args.juego or len(archivos) > 1 else ""
    opciones = {"numero": args.numero or "", "revision": args.revision or "", "lista_id": lista_id, "lote": lote}
    resumen = []

    def reportes(aid, base):
        a = db.obtener_analisis(aid)
        return a, {"reporte_pdf": str(reporte.generar_pdf(db, aid, salida / f"{base}.pdf")),
                   "reporte_excel": str(reporte.generar_excel(db, aid, salida / f"{base}.xlsx")),
                   "informe_md": str(reporte.generar_markdown(db, aid, salida / f"{base}.md"))}

    for ruta in archivos:
        try:
            aid = motor.ejecutar(db, config, ruta, opciones)
            a, rutas = reportes(aid, f"Revision_{ruta.stem}")
            resumen.append({"archivo": str(ruta), "codigo": a["codigo"], "numero_plano": a["numero_plano"], "resumen": a["resultado"],
                            "alta": a["altas"], "media": a["medias"], "baja": a["bajas"], "no_verificables": a["no_verificables"],
                            **rutas})
        except Exception as exc:
            resumen.append({"archivo": str(ruta), "error": str(exc)})
    if args.juego and sum(1 for r in resumen if "error" not in r) >= 2:
        try:
            jid = motor.ejecutar_juego(db, config, lote, opciones)
            a, rutas = reportes(jid, f"Revision_juego_{lote}")
            resumen.append({"juego": lote, "codigo": a["codigo"], "resumen": a["resultado"], "alta": a["altas"], "media": a["medias"],
                            "baja": a["bajas"], **rutas})
        except Exception as exc:
            resumen.append({"juego": lote, "error": str(exc)})
    texto = json.dumps(resumen, ensure_ascii=False, indent=2)
    (salida / "resumen_analisis.json").write_text(texto, encoding="utf-8")
    if sys.stdout:
        print(texto)
    return 0 if all("error" not in r for r in resumen) else 1


def main():
    parser = argparse.ArgumentParser(description="Revisión de Planos por Visión Artificial")
    parser.add_argument("--analizar", help="Archivo o carpeta a analizar sin abrir la interfaz")
    parser.add_argument("--salida", help="Carpeta para los reportes (modo línea de comandos)")
    parser.add_argument("--lista", help="Nombre (o parte) de la lista de verificación a aplicar")
    parser.add_argument("--juego", action="store_true", help="Cruzar los planos como un juego al terminar")
    parser.add_argument("--numero", help="Número de plano declarado")
    parser.add_argument("--revision", help="Revisión declarada")
    args, _ = parser.parse_known_args()
    if args.analizar:
        return _cli(args)

    from PySide6.QtCore import Qt
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication, QMessageBox

    from .rutas import cargar_config, recurso
    from .ui.estilo import QSS
    from .ui.ventana import VentanaPrincipal

    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("Revisión de Planos")
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    icono = recurso("rvp.ico")
    if icono.exists():
        app.setWindowIcon(QIcon(str(icono)))
    try:
        ventana = VentanaPrincipal(cargar_config())
    except Exception as exc:
        QMessageBox.critical(None, "Revisión de Planos", f"No fue posible iniciar la aplicación:\n{exc}")
        return 1
    ventana.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
