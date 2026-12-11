"""Entrena el detector de símbolos y lo exporta a ONNX para la aplicación (rvp/recursos/detector).

Datos (sin marcar nada a mano):
- Hojas reales: imágenes de los planos 5029 a 10 px/mm y cajas tomadas de los objetos de Inventor (etiquetas.py).
- Símbolos sintéticos (sinteticos.py) pegados sobre recortes de las hojas, más distractores sin etiqueta.
- Degradación de escaneo: desenfoque, ruido, JPEG, binarizado, papel gris, iluminación desigual, grosor de línea y giro leve.
Las muestras las generan procesos sin PyTorch (muestras.py).

Validación: hojas completas de planos que no se usan para entrenar, degradadas como un escaneo a 6 px/mm (~150 dpi), y
un juego fijo de recortes con símbolos sintéticos (única validación posible para proyección y soldadura).

Uso:
  entrenamiento\\.venv\\Scripts\\python.exe entrenamiento\\entrenar.py                 # entrena con validación
  entrenamiento\\.venv\\Scripts\\python.exe entrenamiento\\entrenar.py --final         # además entrena con todas las hojas
"""
import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ))

import muestras as M  # noqa: E402
from rvp import detector  # noqa: E402

# Windows: los procesos que generan muestras importan este archivo como «__mp_main__». Sin PyTorch no cargan las
# bibliotecas de CUDA (más de 1 GB de memoria comprometida por proceso).
if __name__ != "__mp_main__":
    import torch
    import red as R

CLASES = M.CLASES
VALIDACION = ["5029-201", "5029-204", "5029-214", "5029-219", "5029-211", "5029-229"]
PX_MM_RED = 6.0
IOU_MIN = {"soldadura": 0.3}  # la caja de la soldadura incluye la flecha: su extensión es más ambigua


# ------------------------------------------------------------------ validación
def hojas_validacion(registro, carpeta, semilla=7):
    """Hojas de validación degradadas como un escaneo a 6 px/mm, con su verdad en px."""
    rng = np.random.default_rng(semilla)
    salida = []
    for r in registro:
        img = M.leer_gris(carpeta / r["archivo"])
        f = PX_MM_RED / M.PX_MM_HOJA
        img = cv2.resize(img, (round(img.shape[1] * f), round(img.shape[0] * f)), interpolation=cv2.INTER_AREA)
        img = 255 - M.degradar(255 - img, rng, fuerte=False)
        verdad = [(o["clase"], [v * PX_MM_RED for v in o["caja_mm"]]) for o in r["objetos"]]
        salida.append((r["archivo"], img, verdad))
    return salida


def recortes_sinteticos(registro, cache, n=400, semilla=11):
    """Recortes fijos de hojas de validación con símbolos sintéticos de todas las clases."""
    rng = np.random.default_rng(semilla)
    hojas = M.Hojas(cache)
    salida = []
    for i in range(n):
        r = registro[i % len(registro)]
        tinta, cajas, ignorar, s = M.recorte(hojas, r, rng)
        tinta, cajas = M.pegar_sinteticos(tinta, list(cajas), ignorar, s, rng, 2, 1)
        tinta = M.degradar(tinta, rng)
        salida.append((255 - tinta, s, [(CLASES[k], [a, b, c, d]) for k, a, b, c, d in cajas]))
    return salida


def emparejar(detecciones, verdad):
    """detecciones [(clase, puntaje, x0, y0, x1, y1)], verdad [(clase, caja)] → por clase: ([(puntaje, acierto)], total)."""
    por_clase = {}
    for c in CLASES:
        v = [b for k, b in verdad if k == c]
        usados = [False] * len(v)
        lista = []
        for _, s, *b in sorted([d for d in detecciones if d[0] == c], key=lambda d: -d[1]):
            mejor, j = 0.0, -1
            for i, g in enumerate(v):
                o = detector._iou(b, g)
                if o > mejor and not usados[i]:
                    mejor, j = o, i
            ok = bool(mejor >= IOU_MIN.get(c, 0.5))
            if ok:
                usados[j] = True
            lista.append((float(s), ok))
        por_clase[c] = (lista, len(v))
    return por_clase


def metricas(acumulado, umbrales):
    salida = {}
    for c, (lista, total) in acumulado.items():
        lista = sorted(lista, key=lambda x: -x[0])
        ap = 0.0
        if total and lista:
            tp = np.cumsum([ok for _, ok in lista])
            fp = np.cumsum([not ok for _, ok in lista])
            rec, prec = tp / total, tp / np.maximum(tp + fp, 1)
            for t in np.linspace(0, 1, 11):
                ap += (prec[rec >= t].max() if (rec >= t).any() else 0) / 11
        u = umbrales.get(c, 0.3)
        tp_u = int(sum(ok for s, ok in lista if s >= u))
        fp_u = int(sum(not ok for s, ok in lista if s >= u))
        salida[c] = {"verdad": total, "ap50": round(float(ap), 3), "aciertos": tp_u, "falsas": fp_u, "omitidos": total - tp_u,
                     "precision": round(tp_u / max(tp_u + fp_u, 1), 3), "sensibilidad": round(tp_u / total, 3) if total else None}
    return salida


def evaluar(forward, val_hojas, val_sint):
    acum_h = {c: ([], 0) for c in CLASES}
    for _, img, verdad in val_hojas:
        det = detector.detectar_gris(img, PX_MM_RED, forward, CLASES, [0.05] * len(CLASES), PX_MM_RED)
        for c, (lista, total) in emparejar(det, verdad).items():
            acum_h[c] = (acum_h[c][0] + lista, acum_h[c][1] + total)
    acum_s = {c: ([], 0) for c in CLASES}
    for img, s, verdad in val_sint:
        det = detector.detectar_gris(img, s, forward, CLASES, [0.05] * len(CLASES), s)
        for c, (lista, total) in emparejar(det, verdad).items():
            acum_s[c] = (acum_s[c][0] + lista, acum_s[c][1] + total)
    return acum_h, acum_s


def elegir_umbrales(acum_h, acum_s):
    """Umbral por clase que maximiza F1 sobre las hojas reales y los recortes sintéticos juntos.

    Las clases que no aparecen en las hojas reales de validación (soldadura, proyección) usan esas hojas como negativos:
    el umbral queda por encima de la falsa detección de mayor puntaje. Una proyección en primer ángulo falsa produciría
    un hallazgo de prioridad alta.
    """
    umbrales = {}
    for c in CLASES:
        lista, total = acum_h[c][0] + acum_s[c][0], acum_h[c][1] + acum_s[c][1]
        f1s = []
        for u in np.arange(0.15, 0.86, 0.05):
            tp = sum(ok for s, ok in lista if s >= u)
            fp = sum(not ok for s, ok in lista if s >= u)
            f1s.append((2 * tp / max(2 * tp + fp + (total - tp), 1), round(float(u), 2)))
        # con pocos ejemplos el F1 máximo suele ser una meseta: se toma su punto medio, no su extremo inferior
        mejor = max(f for f, _ in f1s)
        meseta = [u for f, u in f1s if f >= mejor - 1e-9]
        u_mejor = meseta[len(meseta) // 2]
        if acum_h[c][1] == 0:
            falsas = [s for s, ok in acum_h[c][0] if not ok]
            if falsas:
                u_mejor = max(u_mejor, round(max(falsas) + 0.05, 2))
        umbrales[c] = min(0.9, max(0.25, u_mejor))
    return umbrales


def forward_torch(modelo, dispositivo):
    def f(x):
        with torch.no_grad(), torch.autocast("cuda", enabled=dispositivo.type == "cuda"):
            calor, tam, desp = modelo(torch.from_numpy(np.ascontiguousarray(x)).to(dispositivo))
            return torch.cat([torch.sigmoid(calor.float()), tam.float(), desp.float()], 1).cpu().numpy()
    return f


# ------------------------------------------------------------------ entrenamiento
def lotes(pool, inicio, n, lote):
    grupo = []
    for m in pool.imap_unordered(M.muestra, range(inicio, inicio + n), chunksize=8):
        grupo.append(m)
        if len(grupo) == lote:
            x = torch.from_numpy(np.stack([g[0] for g in grupo]).astype(np.float32) / 255.0)[:, None]
            yield (x,) + tuple(torch.from_numpy(np.stack([g[k] for g in grupo])) for k in range(1, 6))
            grupo = []


def entrenar(registro_tr, cache, epocas, muestras_epoca, lote, dispositivo, procesos, val=None, etiqueta="", semilla=0):
    modelo = R.Detector(len(CLASES)).to(dispositivo)
    opt = torch.optim.AdamW(modelo.parameters(), lr=2e-3, weight_decay=1e-4)
    por_epoca = muestras_epoca // lote
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=epocas * por_epoca, pct_start=0.05)
    escalador = torch.amp.GradScaler(enabled=dispositivo.type == "cuda")
    mejor, historia = None, []
    with mp.get_context("spawn").Pool(procesos, initializer=M.iniciar, initargs=(registro_tr, str(cache), semilla)) as pool:
        for ep in range(1, epocas + 1):
            modelo.train()
            t0, suma, n = time.time(), np.zeros(4), 0
            for x, *obj in lotes(pool, ep * 1_000_000, por_epoca * lote, lote):
                x = x.to(dispositivo, non_blocking=True)
                obj = [o.to(dispositivo, non_blocking=True) for o in obj]
                with torch.autocast("cuda", enabled=dispositivo.type == "cuda"):
                    salida = modelo(x)
                loss, partes = R.perdida(salida, obj)
                opt.zero_grad(set_to_none=True)
                escalador.scale(loss).backward()
                escalador.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(modelo.parameters(), 10.0)
                escalador.step(opt)
                escalador.update()
                if n < por_epoca:
                    sched.step()
                suma += (loss.item(), *partes)
                n += 1
            linea = f"{etiqueta}época {ep:3d}/{epocas}  pérdida {suma[0] / n:.3f} (calor {suma[1] / n:.3f}, " \
                    f"tam {suma[2] / n:.3f}, desp {suma[3] / n:.3f})  {time.time() - t0:.0f} s"
            if val and (ep % 5 == 0 or ep == epocas):
                modelo.eval()
                acum_h, acum_s = evaluar(forward_torch(modelo, dispositivo), val[0], val[1])
                mh, ms = metricas(acum_h, {}), metricas(acum_s, {})
                # detecciones seguras (≥ 0,5) de clases que no existen en las hojas reales: falsas alarmas reales
                ausentes = sum(1 for c in CLASES if not acum_h[c][1] for s, _ in acum_h[c][0] if s >= 0.5)
                puntaje = float(np.mean([mh[c]["ap50"] for c in CLASES if mh[c]["verdad"] >= 5] + [ms[c]["ap50"] for c in CLASES]))
                puntaje -= 0.01 * ausentes
                linea += "\n    AP50 hojas " + " ".join(f"{c}={mh[c]['ap50']:.2f}" for c in CLASES if mh[c]["verdad"]) + \
                         "\n    AP50 sintético " + " ".join(f"{c}={ms[c]['ap50']:.2f}" for c in CLASES) + \
                         f"\n    falsas de clases ausentes ≥ 0,5: {ausentes}\n    media {puntaje:.3f}"
                historia.append({"epoca": ep, "hojas": mh, "sintetico": ms, "falsas_ausentes": ausentes, "media": round(puntaje, 4)})
                maximo = max(puntaje, mejor[0] if mejor else puntaje)
                if mejor is None or puntaje >= maximo - 0.003:  # entre épocas casi empatadas, la más reciente
                    mejor = (maximo, ep, {k: v.detach().clone() for k, v in modelo.state_dict().items()})
            print(linea, flush=True)
    if mejor:
        modelo.load_state_dict(mejor[2])
        print(f"{etiqueta}mejor época {mejor[1]} (media AP50 {mejor[0]:.3f})", flush=True)
    return modelo.eval(), historia


def exportar(modelo, destino_onnx):
    """Entrada fija de un mosaico: OpenCV DNN no infiere bien las formas con ejes dinámicos y Resize."""
    modelo = modelo.float().cpu().eval()
    x = torch.zeros(1, 1, detector.MOSAICO, detector.MOSAICO)
    torch.onnx.export(R.Exportable(modelo), x, str(destino_onnx), input_names=["imagen"], output_names=["salida"],
                      opset_version=13, dynamo=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", default=str(AQUI / "datos"))
    ap.add_argument("--epocas", type=int, default=60)
    ap.add_argument("--muestras", type=int, default=3200)
    ap.add_argument("--lote", type=int, default=16)
    ap.add_argument("--procesos", type=int, default=6)
    ap.add_argument("--sinteticos", type=int, default=400, help="recortes sintéticos de validación")
    ap.add_argument("--final", action="store_true", help="después de validar, entrena otra vez con todas las hojas")
    ap.add_argument("--salida", default=str(AQUI / "modelos"))
    a = ap.parse_args()
    carpeta = Path(a.datos) / "hojas"
    registro = json.loads((Path(a.datos) / "etiquetas.json").read_text(encoding="utf-8"))
    cache = M.preparar_cache(registro, carpeta)
    tr = [r for r in registro if r["plano"] not in VALIDACION]
    va = [r for r in registro if r["plano"] in VALIDACION]
    dispositivo = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True
    print(f"Dispositivo: {dispositivo}. Hojas de entrenamiento {len(tr)}, de validación {len(va)}.", flush=True)
    for nombre, grupo in (("entrenamiento", tr), ("validación", va)):
        conteo = {c: sum(1 for r in grupo for o in r["objetos"] if o["clase"] == c) for c in CLASES}
        print(f"  Objetos reales ({nombre}): {conteo}", flush=True)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    val = (hojas_validacion(va, carpeta), recortes_sinteticos(va, cache, a.sinteticos))
    modelo, historia = entrenar(tr, cache, a.epocas, a.muestras, a.lote, dispositivo, a.procesos, val)
    acum_h, acum_s = evaluar(forward_torch(modelo, dispositivo), val[0], val[1])
    umbrales = elegir_umbrales(acum_h, acum_s)
    mh, ms = metricas(acum_h, umbrales), metricas(acum_s, umbrales)
    torch.save(modelo.state_dict(), salida / "validado.pt")
    exportar(modelo, salida / "validado.onnx")
    informe = {"clases": CLASES, "px_mm": PX_MM_RED, "mosaico": detector.MOSAICO, "solape": detector.SOLAPE,
               "umbrales": umbrales, "validacion_planos": VALIDACION, "metricas_hojas": mh, "metricas_sinteticas": ms,
               "historia": historia, "epocas": a.epocas, "muestras_por_epoca": a.muestras, "lote": a.lote}
    (salida / "informe_validacion.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Umbrales:", umbrales)
    print("Hojas reales de validación:", json.dumps(mh, ensure_ascii=False))
    print("Recortes sintéticos de validación:", json.dumps(ms, ensure_ascii=False))
    if a.final:
        modelo, _ = entrenar(registro, cache, a.epocas, a.muestras, a.lote, dispositivo, a.procesos, None, "[final] ", semilla=1)
        torch.save(modelo.state_dict(), salida / "final.pt")
        exportar(modelo, salida / "final.onnx")
    print("Listo:", salida)


if __name__ == "__main__":
    main()
