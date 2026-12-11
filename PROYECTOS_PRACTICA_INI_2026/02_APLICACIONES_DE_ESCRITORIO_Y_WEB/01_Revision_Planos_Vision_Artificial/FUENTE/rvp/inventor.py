"""Planos de Autodesk Inventor (.idw) sin Inventor.

1. Los segmentos del archivo se leen con InventorLoader (paquete ``rvp.idw``, sin FreeCAD).
2. ``HojaIdw`` reconstruye cada hoja:
   - segmento DL: marco, cajetín, geometría de las vistas (coordenadas de modelo) y rayados;
   - segmento SM: cotas, notas, globos, símbolos y tablas en coordenadas de hoja;
   - las raíces DL con borde de vista se enlazan por orden con los nodos de vista del SM, que traen la escala.
3. ``escribir_pdf`` dibuja las hojas en un PDF vectorial y ``modelo_hoja`` entrega el modelo del plano:
   textos con fuente y altura exactas, vistas con escala real y anotaciones agrupadas por objeto.

Unidades internas: cm de hoja, origen abajo a la izquierda.
"""
from __future__ import annotations

import collections
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import fitz

from .fuentes import a_unicode_aigdt, archivo_fuente

CAP = 0.716  # altura de mayúsculas / em (Inventor guarda la altura de mayúsculas)
PT = 72 / 2.54  # puntos por cm
I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
PRIMS = {"A79EACC7", "A79EACCB", "A79EACD2", "A79EACCC", "A79EACCD", "A79EACD5",
         "AFD5CEEB", "87E26131", "D3A55701", "D3A55702"}

# Tipos de objeto del segmento SM (identificados en los planos 5029 de la ACP)
TIPOS_SM = {
    "5E4E86C7": "cota_lineal", "028C9254": "cota_diametro", "648CD16A": "cota_radio", "9B3499D1": "cota_angular",
    "EF7D412D": "chaflan", "CDB613FA": "nota_agujero", "B86459E3": "nota_guia", "5EB510C2": "texto",
    "8DEAF986": "texto_recuadro", "025E3388": "globo", "502678E8": "marco_gdt", "F3F435A2": "simbolo_dato",
    "4E52B139": "linea_corte", "1513AE96": "soldadura", "D0EEE1BA": "lista_partes", "EA9293EA": "tabla",
    "45A1B92D": "eje", "C0CA9B69": "marca_centro", "5CBE01A1": "flecha", "8A6D1381": "vista",
}
TIPOS_COTA = {"cota_lineal", "cota_diametro", "cota_radio", "cota_angular", "chaflan", "nota_agujero"}


# ------------------------------------------------------------------ geometría
def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def xf(m, p):
    x, y, z = p[0], p[1], (p[2] if len(p) > 2 else 0.0)
    w = m[3][0] * x + m[3][1] * y + m[3][2] * z + m[3][3]
    return ((m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3]) / w,
            (m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3]) / w)


def xf_dir(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
            m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2])


def escala_de(m):
    return math.sqrt(abs(m[0][0] * m[1][1] - m[0][1] * m[1][0])) / (m[3][3] or 1)


def _cruz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    largo = math.sqrt(sum(c * c for c in a)) or 1.0
    return tuple(c / largo for c in a)


def _perp(n):
    n = _unit(n)
    t = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    return _unit(_cruz(n, t))


def _conica(c, u, v, r1, r2, a0, a1):
    n = max(8, min(720, int(abs(a1 - a0) / (math.pi / 90)) + 1))
    return [tuple(c[j] + r1 * math.cos(a0 + (a1 - a0) * k / n) * u[j] + r2 * math.sin(a0 + (a1 - a0) * k / n) * v[j]
                  for j in range(3)) for k in range(n + 1)]


def _bspline(nudos, ctrl, grado, pesos=None, n=120):
    dim = len(ctrl[0])
    w = pesos if pesos and len(pesos) == len(ctrl) else [1.0] * len(ctrl)
    lo, hi = nudos[grado], nudos[len(nudos) - grado - 1]
    salida = []
    for s in range(n + 1):
        t = lo + (hi - lo) * s / n
        k = grado
        while k < len(ctrl) - 1 and t >= nudos[k + 1]:
            k += 1
        d = [[ctrl[j][c] * w[j] for c in range(dim)] + [w[j]] for j in range(k - grado, k + 1)]
        for r in range(1, grado + 1):
            for j in range(grado, r - 1, -1):
                i = j + k - grado
                den = nudos[i + grado - r + 1] - nudos[i]
                a = 0.0 if den == 0 else (t - nudos[i]) / den
                d[j] = [(1 - a) * d[j - 1][c] + a * d[j][c] for c in range(dim + 1)]
        salida.append(tuple(d[grado][c] / (d[grado][dim] or 1) for c in range(dim)))
    return salida


def dentro(p, poligono):
    x, y = p
    c = False
    j = len(poligono) - 1
    for i in range(len(poligono)):
        xi, yi = poligono[i]
        xj, yj = poligono[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-300) + xi:
            c = not c
        j = i
    return c


def recortar(pts, poligono):
    """Tramos de la polilínea que quedan dentro del polígono."""
    salida, actual = [], []
    n = len(poligono)
    for a, b in zip(pts, pts[1:]):
        ts = [0.0, 1.0]
        dx, dy = b[0] - a[0], b[1] - a[1]
        for i in range(n):
            p, q = poligono[i], poligono[(i + 1) % n]
            ex, ey = q[0] - p[0], q[1] - p[1]
            den = dx * ey - dy * ex
            if abs(den) < 1e-15:
                continue
            t = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
            u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
            if 0 < t < 1 and 0 <= u <= 1:
                ts.append(t)
        ts.sort()
        for t0, t1 in zip(ts, ts[1:]):
            if t1 - t0 < 1e-12:
                continue
            tm = (t0 + t1) / 2
            p0 = (a[0] + dx * t0, a[1] + dy * t0)
            p1 = (a[0] + dx * t1, a[1] + dy * t1)
            if dentro((a[0] + dx * tm, a[1] + dy * tm), poligono):
                if actual and math.dist(actual[-1], p0) < 1e-9:
                    actual.append(p1)
                else:
                    if len(actual) > 1:
                        salida.append(actual)
                    actual = [p0, p1]
            elif len(actual) > 1:
                salida.append(actual)
                actual = []
            else:
                actual = []
    if len(actual) > 1:
        salida.append(actual)
    return salida


# ------------------------------------------------------------------ lectura de segmentos
def cargar_segmentos(ruta, config=None) -> dict:
    """Segmentos del .idw como dict {segmento: {indice: {t, p, size, rest}}}."""
    try:
        from .idw import leer_segmentos
    except ImportError:
        leer_segmentos = None
    if leer_segmentos is not None:
        return leer_segmentos(str(ruta))
    return _segmentos_freecad(ruta, (config or {}).get("freecadcmd", ""))


def _segmentos_freecad(ruta, freecadcmd):
    """Alternativa de desarrollo: FreeCAD portable + conversor_idw/fc_idw_dump.py en un subproceso."""
    script = Path(__file__).resolve().parent.parent / "conversor_idw" / "fc_idw_dump.py"
    if not freecadcmd or not Path(freecadcmd).exists() or not script.exists():
        raise RuntimeError("No está disponible el lector de archivos .idw de la aplicación.")
    carpeta = Path(tempfile.mkdtemp(prefix="rvp_idw_"))
    try:
        copia = carpeta / "plano.idw"
        shutil.copy2(ruta, copia)
        shutil.copy2(script, carpeta / "dump.py")
        salida = carpeta / "plano.json"
        entorno = dict(os.environ, INV_FILE=str(copia), OUT_JSON=str(salida))
        subprocess.run([freecadcmd, str(carpeta / "dump.py")], cwd=str(carpeta), env=entorno, capture_output=True,
                       timeout=900, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if not salida.exists():
            raise RuntimeError("FreeCAD no pudo leer el archivo .idw.")
        return json.loads(salida.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)


def hojas_del_idw(segmentos) -> list:
    """Nombres de las hojas (DLSheetNN) en orden."""
    nombres = [k[:-len("DLSegment")] for k in segmentos if k.startswith("DLSheet") and k.endswith("DLSegment")]
    return sorted(nombres, key=lambda n: int(re.sub(r"\D", "", n) or 0))


def tabla_fuentes(segmentos) -> dict:
    fuentes = {}
    for n in segmentos.get("DlDirectorySegment", {}).values():
        lista = n["p"].get("lst0")
        for f in lista if isinstance(lista, list) else []:
            if isinstance(f, list) and len(f) >= 6 and isinstance(f[5], str):
                fuentes[f[0]] = {"peso": f[2], "h": f[3], "wf": f[4] or 1.0, "nombre": f[5]}
    return fuentes


# ------------------------------------------------------------------ reconstrucción de una hoja
class HojaIdw:
    def __init__(self, segmentos, nombre_hoja, fuentes=None):
        self.nombre = nombre_hoja
        self.dl = {int(k): v for k, v in segmentos[nombre_hoja + "DLSegment"].items()}
        self.sm = {int(k): v for k, v in segmentos.get(nombre_hoja + "SMSegment", {}).items()}
        self.fuentes = fuentes if fuentes is not None else tabla_fuentes(segmentos)
        self.ops = []  # (tipo, datos, estilo)
        self.vistas = []  # [{id, nombre, escala, poligono, raiz}]
        self.avisos = []
        self.tamano = None

    # ---------- estilos
    def _estilo(self, nodos, ref):
        st = {}
        if not isinstance(ref, dict) or ref.get("ref") not in nodos:
            return st
        for a in nodos[ref["ref"]]["p"].get("lst0", []) or []:
            a = nodos.get(a["ref"]) if isinstance(a, dict) else None
            if not a:
                continue
            p = a["p"]
            if a["t"] == "B32BF6AC":
                f0 = p.get("f0")
                if isinstance(f0, (int, float)) and 0 < f0 < 0.5:
                    st["w"] = f0
                trazo = [abs(x) for x in p.get("a1") or [] if isinstance(x, (int, float))]
                if trazo and any(trazo):
                    st["dash"] = trazo
        return st

    # ---------- árbol DL
    def _arbol(self):
        hijos = collections.defaultdict(list)
        for i, n in self.dl.items():
            par = n["p"].get("parent")
            if isinstance(par, dict) and par.get("ref") is not None:
                hijos[par["ref"]].append(i)
        for v in hijos.values():
            v.sort()
        raices = sorted(i for i, n in self.dl.items() if n["t"] == "A79EACCF"
                        and not (isinstance(n["p"].get("parent"), dict) and n["p"]["parent"].get("ref") is not None))
        return hijos, raices

    def vistas_sm(self):
        raiz = next((i for i, n in self.sm.items() if n["t"] == "F4A2F948"), None)
        if raiz is None:
            return []
        salida = []
        for r in self.sm[raiz]["p"].get("objects", []):
            n = self.sm.get(r["ref"]) if isinstance(r, dict) else None
            if n and n["t"] == "8A6D1381" and "transformation" in n["p"]:
                salida.append((r["ref"], (n["p"].get("txt_0") or "").strip(), n["p"]["transformation"]["mat"]))
        return salida

    def _caja_local(self, hijos, i, m=I4, acc=None):
        acc = acc if acc is not None else []
        n = self.dl[i]
        tr = n["p"].get("transformation")
        if isinstance(tr, dict):
            m = matmul(m, tr["mat"])
        p = n["p"]
        if n["t"] == "A79EACC7":
            acc += [xf(m, p["a1"]), xf(m, p["a2"])]
        elif n["t"] == "A79EACCB" and p.get("s32_0", 0) >= 0:
            acc += [xf(m, q) for q in p.get("lst0", [])]
        for k in hijos.get(i, []):
            self._caja_local(hijos, k, m, acc)
        return acc

    def _construir_dl(self):
        hijos, raices = self._arbol()
        vistas = self.vistas_sm()
        vi = 0
        actual = None  # (matriz SM, caja del borde, polígono en hoja, índice de vista)
        for r in raices:
            n = self.dl[r]
            ch = hijos.get(r, [])
            for k in ch:
                if self.dl[k]["t"] == "A79EACCB" and self.dl[k]["p"].get("s32_0") == -2:
                    pts = self.dl[k]["p"]["lst0"]
                    self.tamano = (max(q[0] for q in pts), max(q[1] for q in pts))
            propia = "transformation" in n["p"]
            formato = any(self.dl[k]["t"] == "A79EACCF" and self.dl[k]["p"].get("s32_0") == -555 for k in ch)
            borde = [k for k in ch if self.dl[k]["t"] == "A79EACCB" and self.dl[k]["p"].get("s32_0") == -1]
            m, cat, recorte, vista = I4, None, None, None
            if n["p"].get("s32_0") == -5 and propia and actual is not None:
                # etiqueta de la vista guardada como raíz propia (coordenadas de la vista actual)
                k_s = escala_de(n["p"]["transformation"]["mat"])
                if abs(k_s * escala_de(actual[0]) - 1) > 1e-3:
                    self.avisos.append("escala de etiqueta DL %d no coincide con la vista" % r)
                m, vista = actual[0], actual[3]
            elif propia or formato:
                pass
            elif borde:
                if vi < len(vistas):
                    vid, vnombre, vm = vistas[vi]
                    vi += 1
                    pts = self.dl[borde[0]]["p"]["lst0"]
                    caja = (min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts))
                    poligono = [xf(vm, q) for q in pts]
                    self.vistas.append({"id": vid, "nombre": vnombre, "escala": escala_de(vm), "poligono": poligono, "raiz": r})
                    actual = (vm, caja, poligono, len(self.vistas) - 1)
                    m, cat, recorte, vista = vm, "vista", poligono, actual[3]
                else:
                    self.avisos.append("vista DL %d sin vista SM" % r)
                    actual = None
                    continue
            elif actual is not None and ch:
                pts = self._caja_local(hijos, r)
                caja = actual[1]
                margen = 0.05 * max(caja[2] - caja[0], caja[3] - caja[1])
                if pts and all(caja[0] - margen <= x <= caja[2] + margen and caja[1] - margen <= y <= caja[3] + margen
                               for x, y in pts):
                    m, recorte, vista = actual[0], actual[2], actual[3]
            if m is I4 and self._etiqueta_sin_posicion(hijos, r):
                self.avisos.append("etiqueta sin posición omitida (DL %d)" % r)
                continue
            base = {"src": "DL%d" % r}
            if recorte:
                base["clip"] = recorte
            if cat:
                base["cat"] = cat
            if vista is not None:
                base["vista"] = vista
            self._recorrer_dl(hijos, r, m, base)
        if vi != len(vistas):
            self.avisos.append("vistas SM sin geometría DL: %d de %d" % (len(vistas) - vi, len(vistas)))

    def _etiqueta_sin_posicion(self, hijos, r):
        # Plantilla de etiqueta oculta: raíz solo con textos, sin traslación propia y junto al origen.
        tr = self.dl[r]["p"].get("transformation")
        if isinstance(tr, dict) and (abs(tr["mat"][0][3]) > 1e-6 or abs(tr["mat"][1][3]) > 1e-6):
            return False
        posiciones = []

        def recorrer(i):
            n = self.dl[i]
            if n["t"] == "A79EACD5":
                posiciones.append(n["p"].get("a1") or [99, 99, 0])
            elif n["t"] in PRIMS:
                return False
            elif n["t"] == "A79EACCF" and i != r and "transformation" in n["p"]:
                return False
            return all(recorrer(k) is not False for k in hijos.get(i, []))

        if recorrer(r) is False or not posiciones:
            return False
        return all(abs(q[0]) < 5 and abs(q[1]) < 5 for q in posiciones)

    def _recorrer_dl(self, hijos, i, m, st):
        n = self.dl[i]
        p = n["p"]
        tr = p.get("transformation")
        if isinstance(tr, dict):
            m = matmul(m, tr["mat"])
        st = dict(st, **self._estilo(self.dl, p.get("ref_0")))
        if n["t"] == "A79EACCF" and p.get("s32_0") == -5:
            st.pop("cat", None)  # etiqueta de la vista (texto a escala de hoja)
            st.pop("clip", None)
            st["etiqueta"] = True
        if n["t"] in PRIMS:
            q = dict(p)
            if n["t"] in ("A79EACC7", "A79EACD5"):
                q["a0"], q["a1"] = p.get("a1"), p.get("a2")
                if n["t"] == "A79EACD5":
                    q["font"] = p.get("u32_1")
            elif n["t"] == "A79EACCD":
                a = p.get("a1") or []
                if len(a) >= 7:
                    q["a0"], q["a1"], q["f"] = a[0:3], a[3:6], a[6]
            self._primitiva(n["t"], q, m, st)
        for k in hijos.get(i, []):
            self._recorrer_dl(hijos, k, m, st)

    # ---------- árbol SM
    def _construir_sm(self):
        raiz = next((i for i, n in self.sm.items() if n["t"] == "F4A2F948"), None)
        if raiz is None:
            return
        vistos = set()

        def recorrer(i, m, st, nivel=0):
            if i in vistos or i not in self.sm or nivel > 60:
                return
            vistos.add(i)
            n = self.sm[i]
            p = n["p"]
            tr = p.get("transformation")
            if isinstance(tr, dict) and n["t"] != "8A6D1381":
                m = matmul(m, tr["mat"])
            st = dict(st, **self._estilo(self.sm, p.get("ref_0")))
            if nivel == 1:
                st["src"] = "SM%d:%s" % (i, n["t"])
            if n["t"] in PRIMS:
                q = dict(p)
                if n["t"] == "A79EACD5":
                    q["font"] = p.get("u32_2")
                self._primitiva(n["t"], q, m, st)
                return
            for clave in ("ref_1", "lst0", "objects"):
                v = p.get(clave)
                for r in (v if isinstance(v, list) else [v]):
                    if isinstance(r, dict) and r.get("ref") is not None:
                        recorrer(r["ref"], m, st, nivel + 1)

        recorrer(raiz, I4, {})

    def _agregar(self, tipo, datos, st):
        poligono = st.get("clip")
        if poligono and tipo == "line":
            for parte in recortar(datos, poligono):
                self.ops.append((tipo, parte, st))
            return
        if poligono and tipo == "fill" and not dentro((sum(q[0] for q in datos) / 3, sum(q[1] for q in datos) / 3), poligono):
            return
        if poligono and tipo == "text" and not dentro(datos[0], poligono):
            return
        self.ops.append((tipo, datos, st))

    def _primitiva(self, t, p, m, st):
        try:
            if t == "A79EACC7":
                self._agregar("line", [xf(m, p["a0"]), xf(m, p["a1"])], st)
            elif t == "87E26131":
                trazo = [abs(x) for x in p.get("a3") or []]
                self._agregar("line", [xf(m, p["a1"]), xf(m, p["a2"])],
                              dict(st, dash=trazo or [0.3175, 0.15875], cat="oculta" if st.get("cat") else None))
            elif t == "A79EACCB":
                if p.get("s32_0", 0) < 0:
                    return
                pts = [xf(m, q) for q in p.get("lst0", [])]
                if len(pts) > 1:
                    self._agregar("line", pts, st)
            elif t == "A79EACD2":
                v = p.get("lst0") or []
                idx = p.get("indices") if isinstance(p.get("indices"), list) and p.get("indices") else p.get("lst1")
                if not idx and len(v) == 3:
                    idx = [0, 1, 2]
                for k in range(0, len(idx or []) - 2, 3):
                    self._agregar("fill", [xf(m, v[idx[k + j]]) for j in range(3)], st)
            elif t == "A79EACCC":
                a = p["a1"]
                c, nrm, u, r, a0, a1 = a[0:3], a[3:6], _unit(a[6:9]), a[9], a[10], a[11]
                v = _unit(_cruz(nrm, u))
                self._agregar("line", [xf(m, q) for q in _conica(c, u, v, r, r, a0, a1)], dict(st, curva="arco", radio=r))
            elif t == "A79EACCD":
                c, nrm, r = p["a0"], p["a1"], p["f"]
                u = _perp(nrm)
                v = _unit(_cruz(nrm, u))
                centro = xf(m, c)
                self._agregar("line", [xf(m, q) for q in _conica(c, u, v, r, r, 0, 2 * math.pi)],
                              dict(st, curva="circulo", radio=r * escala_de(m), centro=centro))
            elif t == "AFD5CEEB":
                a = p["a1"]
                c, r1, r2, u, nrm, a0, a1 = a[0:3], a[3], a[4], _unit(a[5:8]), a[8:11], a[11], a[12]
                v = _unit(_cruz(nrm, u))
                self._agregar("line", [xf(m, q) for q in _conica(c, u, v, r1, r2, a0, a1)], dict(st, curva="elipse"))
            elif t in ("D3A55701", "D3A55702"):
                ctrl = p.get("knots") or []
                nudos = p.get("a4") or []
                grado = (p.get("a1") or [0, 0, 3])[2]
                if ctrl and nudos and len(nudos) == len(ctrl) + grado + 1:
                    self._agregar("line", [xf(m, q) for q in _bspline(nudos, ctrl, grado, p.get("a6"))], dict(st, curva="spline"))
                elif ctrl:
                    self._agregar("line", [xf(m, q) for q in ctrl], dict(st, curva="spline"))
            elif t == "A79EACD5":
                txt = p.get("txt_0") or ""
                if txt.strip():
                    pos = xf(m, p["a0"])
                    d = xf_dir(m, p["a1"] or (1, 0, 0))
                    sc = math.hypot(*d) or 1.0
                    self._agregar("text", (pos, math.atan2(d[1], d[0]), txt, p.get("font"), sc), st)
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as exc:
            self.avisos.append("%s: %s" % (t, exc))

    def construir(self):
        self._construir_dl()
        self._construir_sm()
        if not self.tamano:
            self.tamano = (27.94, 21.59)
            self.avisos.append("la hoja no trae su tamaño; se supone carta horizontal")
        return self


# ------------------------------------------------------------------ PDF
class _Fuentes:
    def __init__(self):
        self.cache = {}

    def obtener(self, nombre, negrita):
        ruta = archivo_fuente(nombre, negrita)
        if ruta not in self.cache:
            self.cache[ruta] = fitz.Font(fontfile=str(ruta))
        return self.cache[ruta]


def _datos_fuente(hoja, indice):
    return hoja.fuentes.get(indice) or {"h": 0.3048, "peso": 400, "wf": 1.0, "nombre": "Arial"}


def _texto_visible(f, txt):
    return a_unicode_aigdt(txt) if (f.get("nombre") or "").lower() == "aigdt" else txt


def escribir_pdf(hojas, ruta_pdf, titulo=""):
    """PDF vectorial con una página por hoja."""
    doc = fitz.open()
    fuentes = _Fuentes()
    for hoja in hojas:
        W, H = hoja.tamano
        pagina = doc.new_page(width=W * PT, height=H * PT)
        grupos = collections.OrderedDict()
        for tipo, datos, st in hoja.ops:
            if tipo == "text":
                continue
            w = st.get("w", {"vista": 0.04, "oculta": 0.025}.get(st.get("cat"), 0.018))
            trazo = tuple(round(x * PT, 2) for x in st.get("dash", ()) if x > 0)
            grupos.setdefault((tipo, round(w, 4), trazo), []).append(datos)
        buf = ["q 1 J 1 j 0 0 0 RG 0 0 0 rg"]
        f = lambda v: ("%.3f" % (v * PT)).rstrip("0").rstrip(".")
        for (tipo, w, trazo), elementos in grupos.items():
            if tipo == "fill":
                buf.append("0 w [] 0 d")
            else:
                buf.append("%s w [%s] 0 d" % ("%.3f" % max(w * PT, 0.25), " ".join("%g" % x for x in trazo)))
            for pts in elementos:
                camino = "%s %s m " % (f(pts[0][0]), f(pts[0][1])) + " ".join("%s %s l" % (f(x), f(y)) for x, y in pts[1:])
                buf.append(camino + (" h f" if tipo == "fill" else " S"))
        buf.append("Q")
        xref = doc.get_new_xref()
        doc.update_object(xref, "<<>>")
        doc.update_stream(xref, "\n".join(buf).encode("latin-1"))
        previos = pagina.get_contents()
        doc.xref_set_key(pagina.xref, "Contents", "[%s]" % " ".join("%d 0 R" % x for x in previos + [xref]))
        for tipo, datos, st in hoja.ops:
            if tipo != "text":
                continue
            pos, ang, txt, fidx, sc = datos
            fd = _datos_fuente(hoja, fidx)
            negrita = (fd["peso"] & 0xFFFF) >= 600
            fuente = fuentes.obtener(fd["nombre"], negrita)
            tam = fd["h"] / CAP * PT * sc
            escritor = fitz.TextWriter(pagina.rect)
            o = fitz.Point(pos[0] * PT, (H - pos[1]) * PT)
            try:
                escritor.append(o, _texto_visible(fd, txt), font=fuente, fontsize=tam)
            except Exception:
                escritor.append(o, txt, font=fuentes.obtener("arial", negrita), fontsize=tam)
            mat = fitz.Matrix(fd["wf"] or 1.0, 0, 0, 1, 0, 0) * fitz.Matrix(math.degrees(ang))
            escritor.write_text(pagina, color=(0, 0, 0), morph=(o, mat))
    try:
        doc.subset_fonts()
    except Exception:
        pass
    _corregir_tounicode(doc)
    if titulo:
        doc.set_metadata({"title": titulo, "creator": "Revisión de Planos (lector .idw)"})
    doc.save(str(ruta_pdf), garbage=3, deflate=True)
    doc.close()


def _corregir_tounicode(doc):
    # Arial comparte glifo entre espacio y espacio duro y entre guion y guion blando; MuPDF elige U+00A0 y U+00AD
    # y el texto no se puede buscar. Se fuerzan U+0020 y U+002D.
    rx = re.compile(rb"^(<[0-9A-Fa-f]{4}>)\s*<00(?:a0|A0)>$", re.M)
    rh = re.compile(rb"^(<[0-9A-Fa-f]{4}>)\s*<00(?:ad|AD)>$", re.M)
    for x in range(1, doc.xref_length()):
        v = doc.xref_get_key(x, "ToUnicode")
        if v[0] != "xref":
            continue
        tu = int(v[1].split()[0])
        s = doc.xref_stream(tu)
        s2 = rh.sub(rb"\1 <002d>", rx.sub(rb"\1 <0020>", s))
        if s2 != s:
            doc.update_stream(tu, s2)


# ------------------------------------------------------------------ modelo del plano
def _norm_punto(p, W, H):
    return (min(1.0, max(0.0, p[0] / W)), min(1.0, max(0.0, 1 - p[1] / H)))


def _caja_puntos(puntos, W, H):
    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    return (max(0.0, min(xs) / W), max(0.0, 1 - max(ys) / H), min(1.0, max(xs) / W), min(1.0, 1 - min(ys) / H))


def _fuera(puntos, W, H):
    """El centro de los puntos queda fuera del papel (contenido que no se imprime)."""
    cx = sum(p[0] for p in puntos) / len(puntos)
    cy = sum(p[1] for p in puntos) / len(puntos)
    return not (0 <= cx <= W and 0 <= cy <= H)


def modelo_hoja(hoja: HojaIdw) -> dict:
    """Textos, vistas, anotaciones y segmentos de la hoja en coordenadas normalizadas (y hacia abajo)."""
    W, H = hoja.tamano
    fuentes = _Fuentes()
    textos, lineas, circulos = [], [], []
    por_objeto = collections.defaultdict(lambda: {"textos": [], "puntos": [], "lineas": 0, "rellenos": 0, "triangulos": []})
    etiquetas = collections.defaultdict(list)
    for tipo, datos, st in hoja.ops:
        src = st.get("src", "")
        if tipo == "text":
            pos, ang, txt, fidx, sc = datos
            fd = _datos_fuente(hoja, fidx)
            negrita = (fd["peso"] & 0xFFFF) >= 600
            visible = _texto_visible(fd, txt)
            em = fd["h"] / CAP * sc
            fuente = fuentes.obtener(fd["nombre"], negrita)
            sin_izq = visible.lstrip()
            inicio = fuente.text_length(visible[:len(visible) - len(sin_izq)], fontsize=em) * (fd["wf"] or 1.0)
            ancho = fuente.text_length(sin_izq.rstrip(), fontsize=em) * (fd["wf"] or 1.0)
            ux, uy = math.cos(ang), math.sin(ang)
            vx, vy = -uy, ux
            esquinas = [(pos[0] + ux * a + vx * b, pos[1] + uy * a + vy * b)
                        for a in (inicio, inicio + ancho) for b in (-0.21 * em, fd["h"] * sc)]
            t = {"texto": visible.strip(), "caja": _caja_puntos(esquinas, W, H), "altura_mm": round(fd["h"] * sc * 10, 2),
                 "fuente": fd["nombre"], "negrita": negrita, "rotacion": round(math.degrees(ang), 1) % 360,
                 "grupo": src.split(":")[0], "etiqueta": bool(st.get("etiqueta")), "vista": st.get("vista"),
                 "fuera": _fuera(esquinas, W, H)}
            if not t["texto"]:
                continue
            textos.append(t)
            if src.startswith("SM"):
                por_objeto[src]["textos"].append(t)
                por_objeto[src]["puntos"] += esquinas
            if st.get("etiqueta") and st.get("vista") is not None:
                etiquetas[st["vista"]].append(t)
        else:
            if src.startswith("SM"):
                por_objeto[src]["puntos"] += list(datos)
                por_objeto[src]["lineas" if tipo == "line" else "rellenos"] += 1
                if tipo == "fill" and TIPOS_SM.get(src.split(":")[1]) in TIPOS_COTA:
                    por_objeto[src]["triangulos"].append(datos)
            if tipo == "line" and (st.get("vista") is None or st.get("etiqueta")):  # sin geometría de las vistas
                if len(datos) == 2:
                    a, b = _norm_punto(datos[0], W, H), _norm_punto(datos[1], W, H)
                    lineas.append((a[0], a[1], b[0], b[1], st.get("cat") or "", src.split(":")[0]))
                elif st.get("curva") == "circulo" and st.get("centro"):
                    c = _norm_punto(st["centro"], W, H)
                    circulos.append((c[0], c[1], st["radio"] / W, st.get("cat") or "", src.split(":")[0]))
                elif not st.get("curva"):
                    for p, q in zip(datos, datos[1:]):
                        a, b = _norm_punto(p, W, H), _norm_punto(q, W, H)
                        lineas.append((a[0], a[1], b[0], b[1], st.get("cat") or "", src.split(":")[0]))
    vistas = []
    for i, v in enumerate(hoja.vistas):
        etq = sorted(etiquetas.get(i, []), key=lambda t: (t["caja"][1], t["caja"][0]))
        vistas.append({"nombre": v["nombre"], "escala": v["escala"], "caja": _caja_puntos(v["poligono"], W, H),
                       "etiqueta": [t["texto"] for t in etq], "caja_etiqueta": _union([t["caja"] for t in etq]),
                       "fuera": _fuera(v["poligono"], W, H), "origen": "idw"})
    anotaciones = []
    for src, o in por_objeto.items():
        sm_id, codigo = src[2:].split(":")
        if not o["puntos"]:
            continue
        anotaciones.append({"id": "SM" + sm_id, "tipo": TIPOS_SM.get(codigo, "otro"), "codigo": codigo,
                            "textos": [t["texto"] for t in sorted(o["textos"], key=lambda t: (round(t["caja"][1], 3), t["caja"][0]))],
                            "caja": _caja_puntos(o["puntos"], W, H), "lineas": o["lineas"], "rellenos": o["rellenos"],
                            "fuera": _fuera(o["puntos"], W, H), "origen": "idw",
                            "flechas": [(p[0] / W, 1 - p[1] / H) for p in _puntas(o["triangulos"])]})
    return {"tamano_mm": (round(W * 10, 1), round(H * 10, 1)), "textos": textos, "vistas": vistas,
            "anotaciones": anotaciones, "lineas": lineas, "circulos": circulos, "avisos": list(hoja.avisos)}


def _puntas(triangulos):
    """Puntas de flecha de una cota: el vértice opuesto al lado más corto de cada triángulo relleno, sin repetir
    (cm de papel). Se usan para comparar el valor de la cota con la longitud dibujada (cotas.py)."""
    puntas = []
    for tri in triangulos:
        if len(tri) != 3:
            continue
        lados = sorted((math.dist(tri[(i + 1) % 3][:2], tri[(i + 2) % 3][:2]), i) for i in range(3))
        if lados[0][0] <= 0 or lados[1][0] < 1.3 * lados[0][0]:
            continue  # no es una punta de flecha (triángulo casi equilátero o degenerado)
        p = tri[lados[0][1]]
        if not any(math.dist(p[:2], q) < 0.03 for q in puntas):
            puntas.append((p[0], p[1]))
    return puntas


def _union(cajas):
    cajas = [c for c in cajas if c]
    if not cajas:
        return None
    return (min(c[0] for c in cajas), min(c[1] for c in cajas), max(c[2] for c in cajas), max(c[3] for c in cajas))


def convertir(ruta_idw, ruta_pdf, config=None):
    """Lee el .idw, escribe su PDF vectorial y devuelve (modelos por hoja, fuentes, avisos)."""
    segmentos = cargar_segmentos(ruta_idw, config)
    nombres = hojas_del_idw(segmentos)
    if not nombres:
        raise ValueError("El archivo .idw no contiene hojas de dibujo.")
    fuentes = tabla_fuentes(segmentos)
    hojas = [HojaIdw(segmentos, n, fuentes).construir() for n in nombres]
    escribir_pdf(hojas, ruta_pdf, Path(ruta_idw).stem)
    modelos = [modelo_hoja(h) for h in hojas]
    tabla = [{"indice": k, "nombre": f["nombre"], "altura_mm": round(f["h"] * 10, 2), "negrita": (f["peso"] & 0xFFFF) >= 600}
             for k, f in sorted(fuentes.items())]
    return modelos, tabla
