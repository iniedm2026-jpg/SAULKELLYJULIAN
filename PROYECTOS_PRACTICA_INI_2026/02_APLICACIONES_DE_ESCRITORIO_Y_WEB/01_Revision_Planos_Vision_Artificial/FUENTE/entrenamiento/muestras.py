"""Muestras de entrenamiento del detector (sin PyTorch: los procesos que las generan no cargan CUDA).

Cada muestra es un recorte de 384 px de una hoja real a una escala al azar (3,5 a 9 px/mm), con símbolos sintéticos
pegados, distractores, giro leve y degradación de escaneo, más sus objetivos (mapa de calor, tamaño y desplazamiento).
Las hojas se leen como archivos .npy mapeados en memoria: todos los procesos comparten la misma copia.
"""
import math
from pathlib import Path

import cv2
import numpy as np

import sinteticos

CLASES = sinteticos.CLASES
LADO = 384
STRIDE = 4
PX_MM_HOJA = 10
PESO_SINTETICO = {"globo": 1.0, "marco_gdt": 1.0, "simbolo_dato": 1.0, "soldadura": 1.6, "proyeccion_tercer": 1.0,
                  "proyeccion_primer": 1.0}


def leer_gris(ruta):
    return cv2.imdecode(np.fromfile(str(ruta), np.uint8), cv2.IMREAD_GRAYSCALE)


def preparar_cache(registro, carpeta):
    """Copia cada hoja PNG a .npy (una vez) para leerla mapeada en memoria."""
    cache = Path(carpeta).parent / "cache_npy"
    cache.mkdir(exist_ok=True)
    for r in registro:
        destino = cache / (Path(r["archivo"]).stem + ".npy")
        if not destino.exists():
            np.save(destino, leer_gris(Path(carpeta) / r["archivo"]))
    return cache


class Hojas:
    def __init__(self, cache):
        self.cache = Path(cache)
        self.imgs = {}

    def imagen(self, r):
        if r["archivo"] not in self.imgs:
            self.imgs[r["archivo"]] = np.load(self.cache / (Path(r["archivo"]).stem + ".npy"), mmap_mode="r")
        return self.imgs[r["archivo"]]


def degradar(tinta, rng, fuerte=True):
    """tinta: uint8 (tinta = 255). Simula un escaneo. Devuelve uint8 con la misma convención."""
    x = tinta.astype(np.float32) / 255.0
    if rng.random() < 0.3:
        k = np.ones((2, 2), np.uint8)
        x = cv2.dilate(x, k) if rng.random() < 0.6 else cv2.erode(x, k)
    if rng.random() < 0.25:  # pérdida de resolución
        f = rng.uniform(0.45, 0.8)
        h, w = x.shape
        x = cv2.resize(cv2.resize(x, (max(8, int(w * f)), max(8, int(h * f))), interpolation=cv2.INTER_AREA), (w, h))
    x *= rng.uniform(0.55, 1.0) if fuerte else 0.9  # tinta pálida
    if rng.random() < 0.6:
        s = rng.uniform(0.3, 1.3) if fuerte else 0.6
        x = cv2.GaussianBlur(x, (0, 0), s)
    fondo = rng.uniform(0.0, 0.18) if fuerte else 0.05  # papel gris o amarillento
    if rng.random() < 0.4:  # iluminación desigual
        h, w = x.shape
        gx = np.linspace(0, 1, w, dtype=np.float32)[None, :] * rng.uniform(-0.15, 0.15)
        gy = np.linspace(0, 1, h, dtype=np.float32)[:, None] * rng.uniform(-0.15, 0.15)
        fondo = np.clip(fondo + gx + gy, 0, 0.35)
    x = x + (1 - x) * fondo
    ruido = rng.uniform(0.0, 0.08) if fuerte else 0.03
    x = x + rng.normal(0, ruido, x.shape).astype(np.float32)
    if fuerte and rng.random() < 0.3:  # sal y pimienta
        m = rng.random(x.shape) < rng.uniform(0.0005, 0.003)
        x[m] = rng.random(int(m.sum())).astype(np.float32)
    x = np.clip(x, 0, 1)
    if fuerte and rng.random() < 0.2:  # binarizado (fax o fotocopia)
        x = (x > rng.uniform(0.3, 0.6)).astype(np.float32)
    u = (x * 255).astype(np.uint8)
    if rng.random() < 0.5 or not fuerte:
        q = int(rng.integers(30, 95)) if fuerte else 70
        papel = cv2.imdecode(cv2.imencode(".jpg", 255 - u, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_GRAYSCALE)
        u = 255 - papel
    return u


def recorte(hojas, r, rng, lado=LADO):
    """Recorte de una hoja a una escala al azar, con sus cajas en px del recorte."""
    s = math.exp(rng.uniform(math.log(3.5), math.log(9.0)))
    ancho_mm = lado / s
    if r["objetos"] and rng.random() < 0.6:
        o = r["objetos"][int(rng.integers(len(r["objetos"])))]
        cx = (o["caja_mm"][0] + o["caja_mm"][2]) / 2 + rng.uniform(-0.4, 0.4) * ancho_mm
        cy = (o["caja_mm"][1] + o["caja_mm"][3]) / 2 + rng.uniform(-0.4, 0.4) * ancho_mm
    else:
        cx, cy = rng.uniform(0, r["ancho_mm"]), rng.uniform(0, r["alto_mm"])
    x0, y0 = cx - ancho_mm / 2, cy - ancho_mm / 2
    img = hojas.imagen(r)
    a, b = int(round(x0 * PX_MM_HOJA)), int(round(y0 * PX_MM_HOJA))
    n = int(round(ancho_mm * PX_MM_HOJA))
    lienzo = np.full((n, n), 255, np.uint8)
    ia, ib = max(0, a), max(0, b)
    ic, id_ = min(img.shape[1], a + n), min(img.shape[0], b + n)
    if ic > ia and id_ > ib:
        lienzo[ib - b:id_ - b, ia - a:ic - a] = img[ib:id_, ia:ic]
    tinta = 255 - cv2.resize(lienzo, (lado, lado), interpolation=cv2.INTER_AREA)
    cajas, ignorar = [], []
    for o in r["objetos"]:
        bx0, by0, bx1, by1 = [(v - o0) * s for v, o0 in zip(o["caja_mm"], (x0, y0, x0, y0))]
        area = (bx1 - bx0) * (by1 - by0)
        vx0, vy0, vx1, vy1 = max(0, bx0), max(0, by0), min(lado, bx1), min(lado, by1)
        visible = max(0, vx1 - vx0) * max(0, vy1 - vy0) / area if area > 0 else 0
        if visible >= 0.75:
            cajas.append((CLASES.index(o["clase"]), vx0, vy0, vx1, vy1))
        elif visible > 0:
            ignorar.append((vx0, vy0, vx1, vy1))
    return tinta, cajas, ignorar, s


def _cruza(c, cajas, margen=3):
    return any(c[0] < k[3] + margen and c[2] > k[1] - margen and c[1] < k[4] + margen and c[3] > k[2] - margen for k in cajas)


def pegar_sinteticos(tinta, cajas, ignorar, s, rng, n_simbolos, n_distractores, lado=LADO):
    clases = list(PESO_SINTETICO)
    p = np.array([PESO_SINTETICO[c] for c in clases])
    p /= p.sum()
    pedidos = [clases[int(rng.choice(len(clases), p=p))] for _ in range(n_simbolos)] + ["distractor"] * n_distractores
    ocupado = [(0, *c) for c in ignorar] + list(cajas)
    for clase in pedidos:
        img, cajas_simbolo = sinteticos.generar(clase, s, rng)
        if img is None or img.shape[0] >= lado or img.shape[1] >= lado:
            continue
        for _ in range(12):
            ox = int(rng.integers(0, lado - img.shape[1]))
            oy = int(rng.integers(0, lado - img.shape[0]))
            region = (ox, oy, ox + img.shape[1], oy + img.shape[0])
            if not _cruza(region, ocupado):
                break
        else:
            continue
        zona = tinta[oy:oy + img.shape[0], ox:ox + img.shape[1]]
        if rng.random() < 0.5:  # el símbolo tapa lo que tiene debajo (máscara de fondo, como en CAD)
            halo = cv2.dilate((img > 40).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            zona[halo] = 0
        np.maximum(zona, img, out=zona)
        for nombre, caja in cajas_simbolo:
            cajas.append((CLASES.index(nombre), ox + caja[0], oy + caja[1], ox + caja[2], oy + caja[3]))
        ocupado.append((0, *region))
    return tinta, cajas


def girar(tinta, cajas, ignorar, rng, lado=LADO):
    ang = rng.uniform(-2.0, 2.0)
    M = cv2.getRotationMatrix2D((lado / 2, lado / 2), ang, 1.0)
    tinta = cv2.warpAffine(tinta, M, (lado, lado), flags=cv2.INTER_LINEAR, borderValue=0)

    def rot(c):
        pts = np.array([[c[0], c[1], 1], [c[2], c[1], 1], [c[0], c[3], 1], [c[2], c[3], 1]], np.float32) @ M.T
        return (max(0, pts[:, 0].min()), max(0, pts[:, 1].min()), min(lado, pts[:, 0].max()), min(lado, pts[:, 1].max()))
    return tinta, [(c[0], *rot(c[1:])) for c in cajas], [rot(c) for c in ignorar]


def codificar(cajas, ignorar, n_clases, lado=LADO):
    """cajas: [(clase, x0, y0, x1, y1)] en px de la entrada. ignorar: [(x0, y0, x1, y1)] zonas sin pérdida."""
    s = lado // STRIDE
    calor = np.zeros((n_clases, s, s), np.float32)
    tam = np.zeros((2, s, s), np.float32)
    desp = np.zeros((2, s, s), np.float32)
    mascara = np.zeros((s, s), np.float32)
    peso = np.ones((s, s), np.float32)
    for x0, y0, x1, y1 in ignorar:
        a, b = max(0, int(x0 / STRIDE)), max(0, int(y0 / STRIDE))
        c, d = min(s, int(math.ceil(x1 / STRIDE)) + 1), min(s, int(math.ceil(y1 / STRIDE)) + 1)
        peso[b:d, a:c] = 0
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    for k, x0, y0, x1, y1 in cajas:
        w, h = (x1 - x0) / STRIDE, (y1 - y0) / STRIDE
        if w <= 0.5 or h <= 0.5:
            continue
        cx, cy = (x0 + x1) / 2 / STRIDE, (y0 + y1) / 2 / STRIDE
        ix, iy = int(cx), int(cy)
        if not (0 <= ix < s and 0 <= iy < s):
            continue
        sx, sy = max(0.7, 0.1 * w), max(0.7, 0.1 * h)
        g = np.exp(-((xx - ix) ** 2 / (2 * sx * sx) + (yy - iy) ** 2 / (2 * sy * sy)))
        np.maximum(calor[k], g, out=calor[k])
        calor[k, iy, ix] = 1.0
        tam[:, iy, ix] = (math.log(w), math.log(h))
        desp[:, iy, ix] = (cx - ix, cy - iy)
        mascara[iy, ix] = 1.0
        peso[iy, ix] = 1.0
    return calor, tam, desp, mascara, peso


# ------------------------------------------------------------------ procesos generadores
_estado = {}


def iniciar(registro, cache, semilla):
    area = np.array([math.sqrt(r["ancho_mm"] * r["alto_mm"]) for r in registro])
    _estado.update(registro=registro, hojas=Hojas(cache), p=area / area.sum(), semilla=semilla)
    cv2.setNumThreads(1)


def muestra(i):
    """Muestra i: (imagen uint8 de tinta, calor, tamaño, desplazamiento, máscara, peso)."""
    rng = np.random.default_rng([_estado["semilla"], i])
    registro = _estado["registro"]
    r = registro[int(rng.choice(len(registro), p=_estado["p"]))]
    tinta, cajas, ignorar, s = recorte(_estado["hojas"], r, rng)
    tinta, cajas = pegar_sinteticos(tinta, cajas, ignorar, s, rng, int(rng.choice([0, 1, 1, 2, 2, 3])),
                                    int(rng.choice([0, 1, 2])))
    if rng.random() < 0.3:
        tinta, cajas, ignorar = girar(tinta, cajas, ignorar, rng)
    tinta = degradar(tinta, rng)
    return (tinta,) + codificar(cajas, ignorar, len(CLASES))
