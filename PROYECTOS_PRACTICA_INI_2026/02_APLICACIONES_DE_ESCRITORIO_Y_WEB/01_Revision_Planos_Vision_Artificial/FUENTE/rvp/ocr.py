"""OCR local con el motor integrado de Windows (sin servicios externos).

El motor admite imágenes de hasta 10 000 px por lado. Una hoja grande con texto pequeño (ARCH E a 300 ppp: 13 200 px)
se lee en mosaicos que se solapan (mosaicos y unir): cada palabra se toma del mosaico donde queda completa y los
renglones que cruzan de un mosaico a otro se vuelven a unir. Varias imágenes se reparten entre procesos del motor que
corren a la vez. Una hoja leída a dos tamaños de letra se combina por zonas (combinar) y los renglones que el motor
partió se vuelven a unir (renglones).
Los procesos del motor (PowerShell) quedan abiertos entre llamadas: arrancar PowerShell y cargar el motor tarda de 2 a
7 s y una hoja escaneada pide tres lecturas (orientación, hoja y segunda lectura). Se cierran tras ESPERA_LIBRE s sin
uso y al salir; si un proceso falla, ese lote se lee con un proceso de una sola vez, como antes.
"""
import atexit
import json
import math
import os
import queue
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .rutas import recurso

SIN_VENTANA = 0x08000000  # CREATE_NO_WINDOW
LADO_MAXIMO = 9800  # lado máximo de una imagen para el OCR de Windows (10 000 px), con margen
SOLAPE = 640  # px de solape entre mosaicos: más que una palabra larga a 300 ppp (5 cm), que queda entera en uno
# procesos del OCR a la vez: con 4 mosaicos de un ARCH E, 3 procesos tardan un 30 % menos que uno (más no gana: el
# motor ya usa más de un núcleo)
PROCESOS = max(1, min(3, (os.cpu_count() or 2) // 2))
ESPERA_LIBRE = 180  # s sin pedidos tras los que se cierran los procesos abiertos (memoria del motor)
FALLAS_MAXIMAS = 3  # procesos abiertos seguidos que mueren sin responder: desde ahí, solo procesos de una sola vez


def reconocer(imagenes, idioma="es-MX", tiempo_espera=600, procesos=None):
    """Devuelve, por imagen, una lista de líneas {texto, caja_px:(x0,y0,x1,y1), palabras:[...]}.

    Las imágenes se reparten por peso del archivo entre varios procesos del OCR de Windows. Si un proceso falla, sus
    imágenes quedan sin líneas y con el error; si fallan todos, se lanza el error como antes.
    """
    imagenes = [str(Path(i).resolve()) for i in imagenes]
    if not imagenes:
        return {}
    n = max(1, min(procesos or PROCESOS, len(imagenes)))
    peso = {r: _peso(r) for r in imagenes}
    lotes, cargas = [[] for _ in range(n)], [0] * n
    for ruta in sorted(imagenes, key=peso.get, reverse=True):  # el archivo más pesado al proceso menos cargado
        k = cargas.index(min(cargas))
        lotes[k].append(ruta)
        cargas[k] += peso[ruta]
    resultado, errores = {}, []
    with _POOL.reservar(idioma, n) as abiertos:
        if n == 1:
            return _leer_lote(abiertos[0], lotes[0], idioma, tiempo_espera)
        with ThreadPoolExecutor(n) as ex:
            futuros = [ex.submit(_leer_lote, p, lote, idioma, tiempo_espera) for p, lote in zip(abiertos, lotes)]
            for futuro in futuros:
                try:
                    resultado.update(futuro.result())
                except Exception as exc:  # noqa: BLE001 - se informa por imagen
                    errores.append(exc)
    if errores and not resultado:
        raise errores[0]
    for ruta in imagenes:
        resultado.setdefault(ruta, {"lineas": [], "error": str(errores[0]) if errores else "sin respuesta del OCR"})
    return resultado


def _peso(ruta):
    try:
        return os.path.getsize(ruta)
    except OSError:
        return 0


def _leer_lote(proceso, imagenes, idioma, tiempo_espera):
    """Un lote en un proceso abierto del motor; si no hay proceso o falla, en un proceso de una sola vez."""
    if proceso is not None:
        try:
            res = _resultado(proceso.leer(imagenes, tiempo_espera))
            _POOL.anotar(proceso, True)
            if any(r in res for r in imagenes):
                return res
        except TimeoutError:
            raise  # sin respuesta en el plazo: otro intento tardaría lo mismo
        except Exception:  # noqa: BLE001 - el proceso se cerró: se lee con un proceso de una sola vez
            _POOL.anotar(proceso, False)
    return _reconocer_lote(imagenes, idioma, tiempo_espera)


class _Proceso:
    """PowerShell con el motor OCR cargado (ocr_windows.ps1 -Servidor), que atiende un pedido a la vez."""

    def __init__(self, idioma):
        self.idioma = idioma
        self.carpeta = Path(tempfile.mkdtemp(prefix="rvp_ocr_"))
        self.pedido = 0
        self.atendidos = 0  # pedidos respondidos
        comando = ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                   "-File", str(recurso("ocr_windows.ps1")), "-Servidor", str(self.carpeta), "-Idioma", idioma]
        self.proc = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     text=True, encoding="ascii", errors="replace", creationflags=SIN_VENTANA)
        self.respuestas = queue.Queue()
        threading.Thread(target=self._escuchar, daemon=True).start()

    def _escuchar(self):
        try:
            for linea in self.proc.stdout:
                self.respuestas.put(linea.strip())
        except (OSError, ValueError):
            pass
        self.respuestas.put(None)  # el proceso terminó

    def vivo(self):
        return self.proc.poll() is None

    def leer(self, imagenes, tiempo_espera):
        """Datos de ocr_windows.ps1 para una lista de imágenes. Si el proceso se cierra (RuntimeError) o no responde a
        tiempo (TimeoutError), lo termina y lanza el error."""
        self.pedido += 1
        n = str(self.pedido)
        entrada, salida = self.carpeta / f"{n}.json", self.carpeta / f"{n}.salida.json"
        entrada.write_text(json.dumps(imagenes, ensure_ascii=False), encoding="utf-8")
        try:
            self.proc.stdin.write(n + "\n")
            self.proc.stdin.flush()
            limite = time.monotonic() + tiempo_espera
            while True:
                try:
                    r = self.respuestas.get(timeout=max(0.1, limite - time.monotonic()))
                except queue.Empty:
                    raise TimeoutError(f"El OCR de Windows no respondió en {tiempo_espera:.0f} s") from None
                if r is None:
                    raise RuntimeError("El proceso del OCR de Windows se cerró")
                if r == n:
                    break
            datos = json.loads(salida.read_text(encoding="utf-8-sig") or "[]")
            self.atendidos += 1
        except Exception:
            self.cerrar()
            raise
        finally:
            for archivo in (entrada, salida):
                try:
                    archivo.unlink()
                except OSError:
                    pass
        return datos

    def cerrar(self):
        try:
            if self.vivo():
                try:
                    self.proc.stdin.write("FIN\n")
                    self.proc.stdin.flush()
                    self.proc.wait(timeout=3)
                except (OSError, ValueError, subprocess.TimeoutExpired):
                    self.proc.kill()
        finally:
            shutil.rmtree(self.carpeta, ignore_errors=True)


class _Pool:
    """Procesos abiertos del motor, por idioma. Una llamada a reconocer() los reserva todos mientras dura: las
    llamadas de hilos distintos se atienden una tras otra."""

    def __init__(self):
        self.bloqueo = threading.Lock()  # una llamada a la vez
        self.estado = threading.Lock()  # la lista de procesos y el reloj de cierre
        self.procesos = []
        self.reloj = None
        self.fallas = 0  # procesos seguidos que se cerraron sin responder ningún pedido

    def anotar(self, proceso, ok):
        """Resultado de un pedido: con FALLAS_MAXIMAS procesos seguidos que mueren sin responder (PowerShell sin
        memoria, el script bloqueado), no se abren más y cada lote se lee con un proceso de una sola vez."""
        with self.estado:
            if ok:
                self.fallas = 0
            elif not proceso.atendidos:
                self.fallas += 1

    def reservar(self, idioma, n):
        pool = self

        class Reserva:
            def __enter__(self):
                pool.bloqueo.acquire()
                try:
                    return pool._abiertos(idioma, n)
                except BaseException:
                    pool.bloqueo.release()
                    raise

            def __exit__(self, *_):
                pool.bloqueo.release()
                pool._programar_cierre()
        return Reserva()

    def _abiertos(self, idioma, n):
        """n procesos vivos del idioma (None donde no se pudo abrir uno: ese lote se lee como antes)."""
        with self.estado:
            if self.reloj is not None:
                self.reloj.cancel()
                self.reloj = None
            viejos = [p for p in self.procesos if not p.vivo() or p.idioma != idioma]
            self.procesos = [p for p in self.procesos if p not in viejos]
            while len(self.procesos) < n and self.fallas < FALLAS_MAXIMAS:
                try:
                    self.procesos.append(_Proceso(idioma))
                except OSError:
                    break
            abiertos = self.procesos[:n]
        for p in viejos:
            p.cerrar()
        return abiertos + [None] * (n - len(abiertos))

    def preparar(self, idioma, n):
        """Abre los procesos sin esperar a que carguen el motor (si hay una llamada en curso, no hace nada)."""
        if self.bloqueo.acquire(blocking=False):
            try:
                self._abiertos(idioma, n)
            finally:
                self.bloqueo.release()
            self._programar_cierre()

    def _programar_cierre(self):
        with self.estado:
            if self.reloj is not None:
                self.reloj.cancel()
            self.reloj = threading.Timer(ESPERA_LIBRE, self._cerrar_si_libre)
            self.reloj.daemon = True
            self.reloj.start()

    def _cerrar_si_libre(self):
        if self.bloqueo.acquire(blocking=False):  # una llamada en curso: se cierran después de ella
            try:
                self.cerrar()
            finally:
                self.bloqueo.release()

    def cerrar(self):
        with self.estado:
            procesos, self.procesos = self.procesos, []
            if self.reloj is not None:
                self.reloj.cancel()
                self.reloj = None
        for p in procesos:
            p.cerrar()


_POOL = _Pool()
atexit.register(_POOL.cerrar)


def preparar(idioma="es-MX", procesos=None):
    """Abre de antemano los procesos del motor: PowerShell arranca mientras se dibuja la hoja que se va a leer."""
    _POOL.preparar(idioma, max(1, procesos or PROCESOS))


def cerrar():
    """Cierra los procesos abiertos del motor (la aplicación los cierra también al salir)."""
    _POOL.cerrar()


def _reconocer_lote(imagenes, idioma, tiempo_espera):
    """Un proceso del OCR de Windows para una lista de imágenes, que termina al leerlas (sin proceso abierto)."""
    with tempfile.TemporaryDirectory(prefix="rvp_ocr_") as tmp:
        entrada = Path(tmp) / "entrada.json"
        salida = Path(tmp) / "salida.json"
        entrada.write_text(json.dumps(imagenes, ensure_ascii=False), encoding="utf-8")
        comando = [
            "powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
            "-File", str(recurso("ocr_windows.ps1")),
            "-Entrada", str(entrada), "-Salida", str(salida), "-Idioma", idioma,
        ]
        proceso = subprocess.run(
            comando, capture_output=True, text=True, timeout=tiempo_espera, creationflags=SIN_VENTANA
        )
        if not salida.exists():
            raise RuntimeError("El OCR de Windows no respondió: " + (proceso.stderr or proceso.stdout).strip()[:400])
        datos = json.loads(salida.read_text(encoding="utf-8-sig") or "[]")
    return _resultado(datos)


def _resultado(datos):
    """{ruta: {lineas, error}} a partir del JSON de ocr_windows.ps1."""
    if isinstance(datos, dict):
        datos = [datos]
    resultado = {}
    for item in datos:
        lineas = []
        for linea in item.get("lineas") or []:
            palabras = linea.get("palabras") or []
            if isinstance(palabras, dict):
                palabras = [palabras]
            if not palabras:
                continue
            x0 = min(p["x"] for p in palabras)
            y0 = min(p["y"] for p in palabras)
            x1 = max(p["x"] + p["w"] for p in palabras)
            y1 = max(p["y"] + p["h"] for p in palabras)
            lineas.extend(_dividir_linea(linea.get("texto", ""), palabras, (x0, y0, x1, y1)))
        resultado[item.get("ruta")] = {"lineas": lineas, "error": item.get("error", "")}
    return resultado


def _caja_palabra(p):
    return (p["x"], p["y"], p["x"] + p["w"], p["y"] + p["h"])


def _dividir_linea(texto, palabras, caja):
    """Separa una línea OCR en segmentos cuando hay huecos grandes (celdas distintas del rótulo).

    Cada segmento conserva sus palabras con su caja («palabras»: [{texto, caja_px}]).
    """
    if len(palabras) < 2:
        return [{"texto": texto, "caja_px": caja,
                 "palabras": [{"texto": p["t"], "caja_px": _caja_palabra(p)} for p in palabras]}]
    alto = max(1, sum(p["h"] for p in palabras) / len(palabras))
    grupos, actual = [], [palabras[0]]
    for anterior, p in zip(palabras, palabras[1:]):
        if p["x"] - (anterior["x"] + anterior["w"]) > alto * 2.2:
            grupos.append(actual)
            actual = [p]
        else:
            actual.append(p)
    grupos.append(actual)
    salida = []
    for g in grupos:
        salida.append({
            "texto": " ".join(p["t"] for p in g),
            "caja_px": (
                min(p["x"] for p in g), min(p["y"] for p in g),
                max(p["x"] + p["w"] for p in g), max(p["y"] + p["h"] for p in g),
            ),
            "palabras": [{"texto": p["t"], "caja_px": _caja_palabra(p)} for p in g],
        })
    return salida


# ------------------------------------------------------------------ imágenes grandes en mosaicos
def mosaicos(ancho, alto, lado=LADO_MAXIMO, solape=SOLAPE):
    """Rectángulos (x0, y0, x1, y1) en px que cubren una imagen de ancho × alto, de hasta ``lado`` px y con ``solape``
    px entre vecinos. Una imagen que cabe entera da un solo rectángulo."""
    def tramos(total):
        if total <= lado:
            return [(0, total)]
        n = math.ceil((total - solape) / (lado - solape))
        paso = (total - solape) / n
        return [(round(i * paso), min(total, round(i * paso + paso + solape))) for i in range(n)]
    return [(x0, y0, x1, y1) for y0, y1 in tramos(alto) for x0, x1 in tramos(ancho)]


def _cubre(a, b):
    """Fracción de la caja menor que queda dentro de la otra."""
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    menor = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return ix * iy / menor if menor > 0 else 0.0


def unir(partes, ancho, alto):
    """Líneas de los mosaicos de una imagen, en px de la imagen entera y sin duplicados.

    ``partes``: [(rectángulo del mosaico, líneas de reconocer() en px del mosaico)]. Una palabra que cae en el solape
    aparece en dos mosaicos: queda la lectura más alejada de un borde interior (ahí la palabra está entera; en el otro
    puede estar cortada). Después se vuelven a unir los trozos de un renglón que cruza de un mosaico a otro, con el
    mismo criterio de hueco que separa las celdas de un rótulo (_dividir_linea).
    """
    if len(partes) == 1:
        (x0, y0, _, _), lineas = partes[0]
        if not x0 and not y0:
            return lineas
    lecturas = []  # (margen, mosaico, línea, texto, caja)
    for k, ((x0, y0, x1, y1), lineas) in enumerate(partes):
        for j, linea in enumerate(lineas):
            for p in linea.get("palabras") or []:
                a, b, c, d = p["caja_px"]
                caja = (a + x0, b + y0, c + x0, d + y0)
                bordes = [caja[0] - x0 if x0 > 0 else math.inf, x1 - caja[2] if x1 < ancho else math.inf,
                          caja[1] - y0 if y0 > 0 else math.inf, y1 - caja[3] if y1 < alto else math.inf]
                lecturas.append((min(bordes), k, j, p["texto"], caja))
    rects = [r for r, _ in partes]

    def mosaicos_de(c):
        return [m for m, r in enumerate(rects) if c[0] < r[2] and r[0] < c[2] and c[1] < r[3] and r[1] < c[3]]
    aceptadas = {}  # mosaico → [caja] de sus palabras aceptadas que caen en un solape
    trozos = {}  # (mosaico, línea) → [(texto, caja)]
    for margen, k, j, texto, caja in sorted(lecturas, key=lambda x: -x[0]):
        otros = [m for m in mosaicos_de(caja) if m != k]
        if any(_cubre(caja, c) >= 0.3 for m in otros for c in aceptadas.get(m, ())):
            continue  # la misma palabra ya se tomó de un mosaico donde estaba entera
        if otros:
            aceptadas.setdefault(k, []).append(caja)
        trozos.setdefault((k, j), []).append((texto, caja))
    # renglones partidos entre mosaicos: trozos de mosaicos distintos en la misma línea, sin hueco grande ni encimados
    def caja_de(ps):
        return (min(c[0] for _, c in ps), min(c[1] for _, c in ps), max(c[2] for _, c in ps), max(c[3] for _, c in ps))
    cajas = {q: caja_de(ps) for q, ps in trozos.items()}
    altos = {q: sum(c[3] - c[1] for _, c in ps) / len(ps) for q, ps in trozos.items()}
    padre = {q: q for q in trozos}

    def raiz(q):
        while padre[q] != q:
            padre[q] = padre[padre[q]]
            q = padre[q]
        return q
    en_solape = [q for q in trozos if len(mosaicos_de(cajas[q])) > 1]  # solo ahí puede cortarse un renglón
    for n, p in enumerate(en_solape):
        for q in en_solape[n + 1:]:
            if p[0] == q[0]:
                continue
            a, b = cajas[p], cajas[q]
            h = (altos[p] + altos[q]) / 2
            if min(a[3], b[3]) - max(a[1], b[1]) < 0.5 * min(a[3] - a[1], b[3] - b[1]) \
                    or not 0.6 <= altos[p] / max(1, altos[q]) <= 1.6:
                continue  # otra línea
            if -1.0 * h <= max(a[0], b[0]) - min(a[2], b[2]) <= 2.2 * h:
                padre[raiz(p)] = raiz(q)
    grupos = {}
    for q in trozos:
        grupos.setdefault(raiz(q), []).extend(trozos[q])
    salida = [_linea(palabras) for palabras in grupos.values()]
    salida.sort(key=lambda l: (l["caja_px"][1], l["caja_px"][0]))
    return salida


def _linea(palabras):
    """Línea {texto, caja_px, palabras} a partir de [(texto, caja)] de un mismo renglón."""
    palabras = sorted(palabras, key=lambda p: p[1][0])
    return {"texto": " ".join(t for t, _ in palabras),
            "caja_px": (min(c[0] for _, c in palabras), min(c[1] for _, c in palabras),
                        max(c[2] for _, c in palabras), max(c[3] for _, c in palabras)),
            "palabras": [{"texto": t, "caja_px": c} for t, c in palabras]}


def _palabras(linea):
    return [(p["texto"], tuple(p["caja_px"])) for p in linea.get("palabras") or []] or \
        [(linea["texto"], tuple(linea["caja_px"]))]


def _alto_letra(linea):
    """Alto típico de las palabras de una línea (px): la mediana, para que una palabra con «(» o «g» no lo cambie."""
    altos = sorted(c[3] - c[1] for _, c in _palabras(linea))
    return max(1.0, altos[len(altos) // 2])


# ------------------------------------------------------------------ renglones partidos y lecturas combinadas
def renglones(lineas, hueco=1.25, separadas=None):
    """Vuelve a unir las líneas que el OCR partió dentro de un mismo renglón.

    El OCR de Windows devuelve a veces cada palabra de un título espaciado o en letra monoespaciada como una línea
    aparte («ROLLING» «GATES» «AND VALVES» «NUMBERING»; ahí el hueco llega al alto de la letra). Se unen las líneas de
    la misma altura, alineadas y separadas por menos de ``hueco`` veces el alto de la letra, salvo que
    ``separadas(caja_a, caja_b)`` diga que hay una raya entre ellas: en una tabla chica dos celdas vecinas («30-MAY-2016»
    y «AS-BUILT DRAWING») pueden quedar igual de cerca.
    """
    if len(lineas) < 2:
        return lineas
    orden = sorted(range(len(lineas)), key=lambda i: lineas[i]["caja_px"][0])
    altos = [_alto_letra(l) for l in lineas]
    siguiente = {}
    for n, i in enumerate(orden):
        a, ha = lineas[i]["caja_px"], altos[i]
        mejor = None
        for j in orden[n + 1:]:
            b, hb = lineas[j]["caja_px"], altos[j]
            if b[0] - a[2] > hueco * max(ha, hb):
                if b[0] - a[2] > 3 * hueco * max(ha, hb, 1):
                    break  # ordenadas por x: las que siguen están aún más lejos
                continue
            if not 0.75 <= ha / hb <= 1.33 or b[0] - a[2] < -0.2 * min(ha, hb):
                continue
            centro_a, centro_b = (a[1] + a[3]) / 2, (b[1] + b[3]) / 2
            if abs(centro_a - centro_b) > 0.3 * min(ha, hb):
                continue  # otro renglón
            if mejor is None or b[0] < lineas[mejor]["caja_px"][0]:
                mejor = j
        if mejor is not None and separadas is not None and separadas(lineas[i]["caja_px"], lineas[mejor]["caja_px"]):
            mejor = None  # celdas vecinas de una tabla
        if mejor is not None and mejor not in siguiente.values():
            siguiente[i] = mejor
    if not siguiente:
        return lineas
    previas = set(siguiente.values())
    salida = []
    for i in range(len(lineas)):
        if i in previas:
            continue  # se agrega con la línea que la precede
        palabras, k = _palabras(lineas[i]), i
        while k in siguiente:
            k = siguiente[k]
            palabras += _palabras(lineas[k])
        salida.append(_linea(palabras) if k != i else lineas[i])
    salida.sort(key=lambda l: (l["caja_px"][1], l["caja_px"][0]))
    return salida


def _solapan(a, b, ha, hb):
    """Dos líneas de lecturas distintas leen el mismo texto: comparten la mitad de la altura y se tocan a lo ancho."""
    if min(a[3], b[3]) - max(a[1], b[1]) < 0.5 * min(a[3] - a[1], b[3] - b[1]):
        return False
    return min(a[2], b[2]) - max(a[0], b[0]) > -0.3 * min(ha, hb)


def combinar(lecturas):
    """Una sola lectura de una hoja leída a varios tamaños de letra.

    ``lecturas``: [(líneas, factor)], con las cajas de cada lectura en px de su imagen y el factor que las lleva a los px
    de la primera, que es la preferida. El OCR de Windows no lee igual el mismo texto a distinto tamaño de letra
    («SCALE: 1:5» con la letra a 15 px; solo «SCALE:» a 30 px). Las líneas de lecturas distintas que se solapan forman
    un grupo y de cada grupo queda la lectura que reconoce más (ortografia.calidad; en un empate, la preferida). Una
    línea que solo trae otra lectura se agrega si reconoce algo (una cifra o una palabra).
    Devuelve las líneas en px de la primera lectura.
    """
    from .ortografia import calidad
    if len(lecturas) == 1:
        lineas, f = lecturas[0]
        return lineas if f == 1 else [_escalar(l, f) for l in lineas]
    todas = [[_escalar(l, f) for l in lineas] for lineas, f in lecturas]
    nodos = [(k, i) for k, ls in enumerate(todas) for i in range(len(ls))]
    altos = {(k, i): _alto_letra(todas[k][i]) for k, i in nodos}
    padre = {q: q for q in nodos}

    def raiz(q):
        while padre[q] != q:
            padre[q] = padre[padre[q]]
            q = padre[q]
        return q
    for k in range(len(todas)):
        for j in range(k + 1, len(todas)):
            otras = sorted(range(len(todas[j])), key=lambda m: todas[j][m]["caja_px"][1])
            ys = [todas[j][m]["caja_px"][1] for m in otras]
            for i, a in enumerate(todas[k]):
                ca = a["caja_px"]
                for m in otras[:_primero_mayor(ys, ca[3])]:  # solo las que empiezan antes del final de esta
                    cb = todas[j][m]["caja_px"]
                    if cb[3] > ca[1] and _solapan(ca, cb, altos[(k, i)], altos[(j, m)]):
                        padre[raiz((k, i))] = raiz((j, m))
    grupos = {}
    for q in nodos:
        grupos.setdefault(raiz(q), []).append(q)
    salida = []
    for g in grupos.values():
        por = {}
        for k, i in g:
            por.setdefault(k, []).append(todas[k][i])
        puntos = {k: calidad([l["texto"] for l in ls]) for k, ls in por.items()}
        mejor = max(por, key=lambda k: (puntos[k], -k))
        if len(por) == 1 and mejor > 0 and puntos[mejor] < 1:
            continue  # solo la lee una lectura de apoyo y no reconoce nada: ruido de esa resolución
        salida += por[mejor]
    salida.sort(key=lambda l: (l["caja_px"][1], l["caja_px"][0]))
    return salida


def _primero_mayor(valores, limite):
    """Índice del primer valor (lista ordenada) mayor que ``limite``."""
    import bisect
    return bisect.bisect_right(valores, limite)


def _escalar(linea, f):
    if f == 1:
        return linea

    def caja(c):
        return tuple(v * f for v in c)
    return {"texto": linea["texto"], "caja_px": caja(linea["caja_px"]),
            "palabras": [{"texto": p["texto"], "caja_px": caja(p["caja_px"])} for p in linea.get("palabras") or []]}
