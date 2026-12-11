"""Etiquetas de entrenamiento a partir de los .idw: cada símbolo de Inventor trae su tipo y su geometría exacta.

Para cada hoja guarda una imagen a 10 px/mm y las cajas (en mm, y hacia abajo) de:
- globo: el círculo del globo, sin la línea guía;
- marco_gdt: el recuadro del marco de tolerancia geométrica;
- simbolo_dato: el recuadro de la letra de dato (sin el triángulo ni la guía);
- soldadura: el símbolo completo (línea de referencia, flecha, símbolo y cola).
Los objetos fuera del papel no se etiquetan.

Uso: entrenamiento\\.venv\\Scripts\\python.exe entrenamiento\\etiquetas.py <carpeta con .idw> [salida]
"""
import collections
import json
import statistics
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import fitz  # noqa: E402

from rvp import inventor  # noqa: E402

PX_MM = 10
CLASES_IDW = {"globo", "marco_gdt", "simbolo_dato", "soldadura"}


def _caja(puntos):
    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    return min(xs), min(ys), max(xs), max(ys)


def _recuadro(ops, hoja):
    """Recuadro que encierra los textos del objeto: segmentos horizontales o verticales cercanos a los textos."""
    textos = [d for t, d, _ in ops if t == "text"]
    if not textos:
        return None
    alturas = [inventor._datos_fuente(hoja, d[3])["h"] * d[4] for d in textos]
    hc = max(alturas)
    tx0 = min(d[0][0] for d in textos)
    tx1 = max(d[0][0] for d in textos) + hc
    ty0 = min(d[0][1] for d in textos)
    ty1 = max(d[0][1] for d in textos) + hc
    ex, ey = 2.2 * hc, 1.2 * hc
    puntos = []
    for t, d, st in ops:
        if t != "line" or len(d) != 2 or st.get("curva"):
            continue
        (x0, y0), (x1, y1) = d[0][:2], d[1][:2]
        if abs(x0 - x1) > 1e-3 and abs(y0 - y1) > 1e-3:
            continue
        if all(tx0 - ex <= x <= tx1 + ex and ty0 - ey <= y <= ty1 + ey for x, y in ((x0, y0), (x1, y1))):
            puntos += [(x0, y0), (x1, y1)]
    if len(puntos) < 8:
        return None
    return _caja(puntos)


def cajas_objeto(clase, ops, hoja):
    """Cajas (x0, y0, x1, y1) en cm con y hacia arriba; lista vacía si la geometría no permite una caja fiable.

    Un globo de Inventor con varios ítems es un solo objeto con varios círculos que se tocan: cada círculo es un globo.
    """
    if clase == "globo":
        circulos = [st for t, d, st in ops if t == "line" and st.get("curva") == "circulo" and st.get("centro")]
        if not circulos:
            return []
        r_max = max(st["radio"] for st in circulos)
        salida = []
        for c in circulos:
            if c["radio"] >= 0.8 * r_max:  # sin puntos de flecha ni marcas pequeñas
                (cx, cy), r = c["centro"][:2], c["radio"]
                salida.append((cx - r, cy - r, cx + r, cy + r))
        return salida
    if clase in ("marco_gdt", "simbolo_dato"):
        caja = _recuadro(ops, hoja)
        return [caja] if caja else []
    puntos = [q[:2] for t, d, st in ops if t != "text" for q in d]
    puntos += [d[0][:2] for t, d, st in ops if t == "text"]
    return [_caja(puntos)] if puntos else []


def objetos_hoja(hoja):
    W, H = hoja.tamano
    grupos = collections.defaultdict(list)
    for t, d, st in hoja.ops:
        src = st.get("src", "")
        if src.startswith("SM") and ":" in src:
            grupos[src].append((t, d, st))
    salida, sin_caja = [], collections.Counter()
    for src, ops in grupos.items():
        clase = inventor.TIPOS_SM.get(src.split(":")[1])
        if clase not in CLASES_IDW:
            continue
        cajas = cajas_objeto(clase, ops, hoja)
        if not cajas:
            sin_caja[clase] += 1
        for x0, y0, x1, y1 in cajas:
            if not (0 <= (x0 + x1) / 2 <= W and 0 <= (y0 + y1) / 2 <= H):
                continue  # fuera del papel
            salida.append({"clase": clase, "sm": src.split(":")[0],
                           "caja_mm": [round(x0 * 10, 2), round((H - y1) * 10, 2), round(x1 * 10, 2), round((H - y0) * 10, 2)]})
    return salida, sin_caja


def main():
    origen = Path(sys.argv[1])
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "datos"
    (salida / "hojas").mkdir(parents=True, exist_ok=True)
    registro, total, faltan = [], collections.Counter(), collections.Counter()
    for ruta in sorted(origen.rglob("*.idw")):
        if ruta.name.lower().startswith("copy of"):
            continue
        plano = ruta.stem.split(" - ")[0].strip()
        segmentos = inventor.cargar_segmentos(ruta)
        fuentes = inventor.tabla_fuentes(segmentos)
        hojas = [inventor.HojaIdw(segmentos, n, fuentes).construir() for n in inventor.hojas_del_idw(segmentos)]
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "hoja.pdf"
            inventor.escribir_pdf(hojas, pdf)
            with fitz.open(str(pdf)) as doc:
                for k, (hoja, pagina) in enumerate(zip(hojas, doc), start=1):
                    objetos, sin_caja = objetos_hoja(hoja)
                    faltan.update(sin_caja)
                    archivo = f"{plano}_h{k}.png"
                    z = PX_MM * 25.4 / 72
                    pix = pagina.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False, colorspace=fitz.csGRAY)
                    pix.save(str(salida / "hojas" / archivo))
                    W, H = hoja.tamano
                    registro.append({"archivo": archivo, "plano": plano, "hoja": k, "ancho_mm": round(W * 10, 1),
                                     "alto_mm": round(H * 10, 1), "ancho_px": pix.width, "alto_px": pix.height, "objetos": objetos})
                    conteo = collections.Counter(o["clase"] for o in objetos)
                    total.update(conteo)
                    print(f"{archivo:18} {pix.width}x{pix.height}  " + ", ".join(f"{c} {n}" for c, n in sorted(conteo.items())))
    (salida / "etiquetas.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Total:", dict(total), "| sin caja fiable:", dict(faltan))
    for clase in sorted(total):
        lados = [(o["caja_mm"][2] - o["caja_mm"][0], o["caja_mm"][3] - o["caja_mm"][1])
                 for r in registro for o in r["objetos"] if o["clase"] == clase]
        print(f"  {clase:13} ancho mm mediana {statistics.median(a for a, _ in lados):.1f} "
              f"[{min(a for a, _ in lados):.1f}-{max(a for a, _ in lados):.1f}]  alto {statistics.median(b for _, b in lados):.1f} "
              f"[{min(b for _, b in lados):.1f}-{max(b for _, b in lados):.1f}]")


if __name__ == "__main__":
    main()
