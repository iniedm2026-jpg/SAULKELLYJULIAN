"""Evalúa el modelo exportado con el mismo código de la aplicación (rvp/detector.py + OpenCV DNN) y lo instala.

1. Compara la salida de OpenCV con la de PyTorch en un mosaico real (deben coincidir).
2. Mide el modelo validado (entrenado sin las hojas de validación) en esas hojas, degradadas como un escaneo a 6 px/mm,
   y en los recortes sintéticos de validación.
3. Con --instalar, copia el modelo a rvp/recursos/detector/simbolos.onnx y escribe clases.json (clases, umbrales,
   resolución, métricas y procedencia).

Uso: entrenamiento\\.venv\\Scripts\\python.exe entrenamiento\\evaluar.py [--modelo validado|final] [--instalar]
"""
import argparse
import datetime
import hashlib
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ))

import entrenar as E  # noqa: E402
import muestras as M  # noqa: E402
import red as R  # noqa: E402
from rvp import detector  # noqa: E402


def forward_opencv(ruta_onnx):
    red = cv2.dnn.readNetFromONNX(np.fromfile(str(ruta_onnx), np.uint8))

    def f(x):
        red.setInput(np.ascontiguousarray(x, dtype=np.float32))
        return red.forward()
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelos", default=str(AQUI / "modelos"))
    ap.add_argument("--modelo", default="validado", choices=["validado", "final"],
                    help="modelo que se instala: el validado (sus métricas son de hojas que no vio) o el final")
    ap.add_argument("--sinteticos", type=int, default=400)
    ap.add_argument("--instalar", action="store_true")
    a = ap.parse_args()
    carpeta = Path(a.modelos)
    datos = AQUI / "datos"
    registro = json.loads((datos / "etiquetas.json").read_text(encoding="utf-8"))
    cache = M.preparar_cache(registro, datos / "hojas")
    va = [r for r in registro if r["plano"] in E.VALIDACION]
    val_hojas = E.hojas_validacion(va, datos / "hojas")

    # 1. paridad OpenCV / PyTorch
    modelo = R.Detector(len(M.CLASES))
    modelo.load_state_dict(torch.load(carpeta / "validado.pt", map_location="cpu"))
    modelo.eval()
    img = val_hojas[0][1]
    x = ((255 - img[:detector.MOSAICO, :detector.MOSAICO]).astype(np.float32) / 255.0)[None, None]
    x = np.pad(x, ((0, 0), (0, 0), (0, detector.MOSAICO - x.shape[2]), (0, detector.MOSAICO - x.shape[3])))
    cv = forward_opencv(carpeta / "validado.onnx")
    with torch.no_grad():
        yt = R.Exportable(modelo)(torch.from_numpy(x)).numpy()
    yc = cv(x)
    dif = float(np.abs(yt - yc).max())
    print(f"Paridad OpenCV / PyTorch en un mosaico real: diferencia máxima {dif:.2e}")
    if dif > 1e-3:
        raise SystemExit("La salida de OpenCV no coincide con la de PyTorch.")

    # 2. métricas con el código de la aplicación; los umbrales por clase se eligen aquí, con OpenCV
    val_sint = E.recortes_sinteticos(va, cache, a.sinteticos)
    acum_h = {c: ([], 0) for c in M.CLASES}
    for nombre, img, verdad in val_hojas:
        det = detector.detectar_gris(img, E.PX_MM_RED, cv, M.CLASES, [0.05] * len(M.CLASES), E.PX_MM_RED, fijo=True)
        for c, (lista, total) in E.emparejar(det, verdad).items():
            acum_h[c] = (acum_h[c][0] + lista, acum_h[c][1] + total)
    acum_s = {c: ([], 0) for c in M.CLASES}
    for img, s, verdad in val_sint:
        det = detector.detectar_gris(img, s, cv, M.CLASES, [0.05] * len(M.CLASES), s, fijo=True)
        for c, (lista, total) in E.emparejar(det, verdad).items():
            acum_s[c] = (acum_s[c][0] + lista, acum_s[c][1] + total)
    umbrales = E.elegir_umbrales(acum_h, acum_s)
    mh, ms = E.metricas(acum_h, umbrales), E.metricas(acum_s, umbrales)
    informe = {"clases": M.CLASES, "px_mm": E.PX_MM_RED, "mosaico": detector.MOSAICO, "solape": detector.SOLAPE,
               "umbrales": umbrales, "validacion_planos": E.VALIDACION, "metricas_hojas": mh, "metricas_sinteticas": ms,
               "paridad_opencv_pytorch": dif}
    (carpeta / "informe_validacion.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Umbrales:", umbrales)
    print("Hojas reales de validación (OpenCV):")
    for c, m in mh.items():
        if m["verdad"]:
            print(f"  {c:18} verdad {m['verdad']:3}  aciertos {m['aciertos']:3}  falsas {m['falsas']:3}  omitidos {m['omitidos']:3}  "
                  f"precisión {m['precision']:.2f}  sensibilidad {m['sensibilidad']:.2f}  AP50 {m['ap50']:.2f}")
    falsas = {c: m["falsas"] for c, m in mh.items() if not m["verdad"] and m["falsas"]}
    print("  Detecciones de clases ausentes en esas hojas (falsas):", falsas or "ninguna")
    print("Recortes sintéticos de validación (OpenCV):")
    for c, m in ms.items():
        print(f"  {c:18} verdad {m['verdad']:3}  aciertos {m['aciertos']:3}  falsas {m['falsas']:3}  "
              f"precisión {m['precision']:.2f}  sensibilidad {m['sensibilidad'] or 0:.2f}  AP50 {m['ap50']:.2f}")

    if a.instalar:
        origen = carpeta / f"{a.modelo}.onnx"
        destino = RAIZ / "rvp" / "recursos" / "detector"
        destino.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origen, destino / "simbolos.onnx")
        resumen = {
            "version": f"detector de símbolos {datetime.date.today():%Y-%m-%d}",
            "clases": M.CLASES, "px_mm": E.PX_MM_RED, "mosaico": detector.MOSAICO, "solape": detector.SOLAPE,
            "umbrales": umbrales,
            "entrenamiento": "5029 (30 hojas; etiquetas de los objetos de Inventor)" if a.modelo == "final" else
                             f"5029 sin {', '.join(E.VALIDACION)}",
            "modelo": a.modelo,
            "validacion": {
                "planos": E.VALIDACION,
                "nota": "Métricas del modelo entrenado sin esas hojas, medidas con OpenCV sobre las hojas degradadas como un "
                        "escaneo a 6 px/mm y sobre recortes con símbolos sintéticos. Proyección y soldadura solo tienen "
                        "validación sintética. No hay escaneos reales de la División para validar.",
                "hojas": mh, "sinteticas": ms},
            "sha256": hashlib.sha256((destino / "simbolos.onnx").read_bytes()).hexdigest(),
        }
        (destino / "clases.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Instalado en", destino)


if __name__ == "__main__":
    main()
