# -*- coding: utf-8 -*-
"""
Verificación de que CADA archivo de salida se puede abrir y está completo.

Para cada archivo bajo la carpeta de resultados (excepto carpetas que empiezan por "_"):
  PNG/JPG   decodificación completa (Pillow) y tamaño en píxeles; imagen no vacía.
  CSV       lectura con pandas (comment='#', UTF-8 con BOM): filas y columnas.
  XLSX      apertura con openpyxl: hojas y filas.
  JSON      json.load.   TXT/MTL: lectura UTF-8.
  NPY       encabezado + memmap (forma y tipo); NPZ: encabezados de cada arreglo dentro del ZIP.
  PLY       encabezado + tamaño binario esperado = tamaño real; lectura del primer y último vértice.
  STL       tamaño = 84 + 50·n; primer triángulo finito.
  OBJ       conteo de vértices/caras e índices de caras dentro de rango (lectura completa).
  GLB       cabecera glTF 2.0, fragmentos JSON/BIN, accesores dentro del búfer e índices < nº de vértices.
  HTML      análisis sintáctico; enlaces e imágenes locales existentes; captura con navegador sin cabeza
            (Edge/Chrome) para comprobar que la página se dibuja (no en blanco).
  PDF       PyMuPDF: nº de páginas y dibujo de la primera página.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import csv
import html.parser
import json
import os
import shutil
import struct
import subprocess
import tempfile
import time
import zipfile

import numpy as np

AI = "Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)"
EDGE_CANDS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def _png(path):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        im.load()
        w, h = im.size
        small = im.convert("L").resize((max(1, w // 16), max(1, h // 16)))
        a = np.asarray(small, dtype=np.float32)
    if w < 10 or h < 10 or float(a.std()) < 1.0:
        raise ValueError(f"imagen vacía o uniforme ({w}×{h})")
    return f"{w}×{h} px"


def _csv(path):
    import pandas as pd
    df = pd.read_csv(path, comment="#", encoding="utf-8-sig", low_memory=False)
    return f"{len(df):,} filas × {df.shape[1]} columnas"


def _xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    parts = []
    for ws in wb.worksheets:
        parts.append(f"{ws.title}: {ws.max_row:,} filas")
    wb.close()
    return "; ".join(parts)


def _json(path):
    with open(path, "r", encoding="utf-8") as fh:
        obj = json.load(fh)
    return f"JSON {type(obj).__name__} con {len(obj)} claves" if isinstance(obj, dict) else f"JSON {type(obj).__name__}"


def _txt(path):
    with open(path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    if not txt.strip():
        raise ValueError("texto vacío")
    return f"{txt.count(chr(10)) + 1:,} líneas UTF-8"


def _npy(path):
    a = np.load(path, mmap_mode="r")
    if a.size:
        _ = a[0], a[-1]
    return f"{a.dtype} {tuple(a.shape)}"


def _npz(path):
    out = []
    with zipfile.ZipFile(path) as z:
        bad = z.testzip() if os.path.getsize(path) < 300 << 20 else None
        if bad:
            raise ValueError(f"miembro corrupto {bad}")
        for nm in z.namelist():
            with z.open(nm) as fh:
                ver = np.lib.format.read_magic(fh)
                shape, fortran, dtype = (np.lib.format.read_array_header_1_0(fh) if ver == (1, 0)
                                         else np.lib.format.read_array_header_2_0(fh))
            out.append(f"{nm[:-4]} {dtype} {shape}")
    return f"{len(out)} arreglos: " + ", ".join(out[:6]) + (" …" if len(out) > 6 else "")


_PLY_T = {"char": "i1", "uchar": "u1", "short": "<i2", "ushort": "<u2", "int": "<i4", "uint": "<u4",
          "float": "<f4", "double": "<f8", "int8": "i1", "uint8": "u1", "int32": "<i4", "float32": "<f4",
          "float64": "<f8"}


def _ply(path):
    with open(path, "rb") as fh:
        head = b""
        while not head.endswith(b"end_header\n"):
            ch = fh.read(1)
            if not ch:
                raise ValueError("encabezado PLY incompleto")
            head += ch
            if len(head) > 1 << 20:
                raise ValueError("encabezado PLY demasiado largo")
        hdr_len = len(head)
        lines = head.decode("ascii", "replace").splitlines()
        if lines[0] != "ply" or "binary_little_endian" not in lines[1]:
            raise ValueError("no es PLY binario little-endian")
        elems, cur = [], None
        for ln in lines:
            t = ln.split()
            if t and t[0] == "element":
                cur = {"name": t[1], "n": int(t[2]), "props": []}
                elems.append(cur)
            elif t and t[0] == "property":
                cur["props"].append(t[1:])
        expected = hdr_len
        nv = 0
        vdtype = None
        for e in elems:
            if e["name"] == "vertex":
                vdtype = np.dtype([(p[-1], _PLY_T[p[0]]) for p in e["props"]])
                expected += vdtype.itemsize * e["n"]
                nv = e["n"]
            elif e["name"] == "face":
                expected += e["n"] * (1 + 3 * 4)          # lista uchar + 3 int
        size = os.path.getsize(path)
        if size != expected:
            raise ValueError(f"tamaño {size} ≠ esperado {expected}")
        if nv:
            first = np.frombuffer(fh.read(vdtype.itemsize), vdtype)
            fh.seek(hdr_len + (nv - 1) * vdtype.itemsize)
            last = np.frombuffer(fh.read(vdtype.itemsize), vdtype)
            for r in (first, last):
                if not all(np.isfinite(float(r[c][0])) for c in ("x", "y", "z")):
                    raise ValueError("coordenadas no finitas")
        nf = sum(e["n"] for e in elems if e["name"] == "face")
    return f"{nv:,} vértices, {nf:,} caras"


def _stl(path):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        fh.read(80)
        n = struct.unpack("<I", fh.read(4))[0]
        if size != 84 + 50 * n:
            raise ValueError(f"tamaño {size} ≠ 84 + 50·{n}")
        rec = np.frombuffer(fh.read(50 * min(n, 1000)), dtype=[("n", "<f4", 3), ("v", "<f4", 9), ("a", "<u2")])
        if not np.isfinite(rec["v"]).all():
            raise ValueError("vértices no finitos")
    return f"{n:,} triángulos"


def _obj(path):
    nv = nf = 0
    max_idx = 0
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("v "):
                nv += 1
            elif line.startswith("f "):
                nf += 1
                for tok in line.split()[1:]:
                    k = int(tok.split("/")[0])
                    if k > max_idx:
                        max_idx = k
    if max_idx > nv:
        raise ValueError(f"índice de cara {max_idx} > vértices {nv}")
    mtl = path[:-4] + ".mtl"
    return f"{nv:,} vértices, {nf:,} caras; MTL {'presente' if os.path.exists(mtl) else 'AUSENTE'}"


def _glb(path):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        magic, ver, total = struct.unpack("<III", fh.read(12))
        if magic != 0x46546C67 or ver != 2 or total != size:
            raise ValueError("cabecera glTF inválida o longitud incorrecta")
        ln, typ = struct.unpack("<II", fh.read(8))
        if typ != 0x4E4F534A:
            raise ValueError("primer fragmento no es JSON")
        js = json.loads(fh.read(ln).decode("utf-8"))
        ln2, typ2 = struct.unpack("<II", fh.read(8))
        if typ2 != 0x004E4942:
            raise ValueError("segundo fragmento no es BIN")
        binary = fh.read(ln2)
    if len(binary) != js["buffers"][0]["byteLength"]:
        raise ValueError("longitud del búfer BIN incorrecta")
    comp = {5121: 1, 5123: 2, 5125: 4, 5126: 4}
    ncomp = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}
    acc = js["accessors"]
    bvs = js["bufferViews"]
    for a in acc:
        bv = bvs[a["bufferView"]]
        need = a["count"] * comp[a["componentType"]] * ncomp[a["type"]]
        if bv["byteOffset"] + bv["byteLength"] > len(binary) or need > bv["byteLength"]:
            raise ValueError("accesor fuera del búfer")
    for m in js["meshes"]:
        for pr in m["primitives"]:
            npos = acc[pr["attributes"]["POSITION"]]["count"]
            ia = acc[pr["indices"]]
            bv = bvs[ia["bufferView"]]
            idx = np.frombuffer(binary, dtype="<u4", count=ia["count"], offset=bv["byteOffset"])
            if len(idx) and int(idx.max()) >= npos:
                raise ValueError(f"índice fuera de rango en {m['name']}")
    return f"glTF 2.0: {len(js['nodes'])} nodos, {len(js['meshes'])} mallas, BIN {len(binary):,} bytes"


class _LinkParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.tags = 0

    def handle_starttag(self, tag, attrs):
        self.tags += 1
        for k, v in attrs:
            if k in ("src", "href") and v and not v.startswith(("http:", "https:", "data:", "#", "mailto:", "javascript:")):
                self.links.append(v)


def _browser_shot(path, tmp_root, wait_ms=20000):
    exe = next((c for c in EDGE_CANDS if os.path.exists(c)), None)
    if not exe:
        return None, "sin navegador para captura"
    prof = tempfile.mkdtemp(prefix="vprof_", dir=tmp_root)
    png = os.path.join(prof, "shot.png")
    url = "file:///" + os.path.abspath(path).replace("\\", "/")
    cmd = [exe, "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
           f"--user-data-dir={prof}", "--window-size=1600,1000", f"--virtual-time-budget={wait_ms}",
           "--hide-scrollbars", f"--screenshot={png}", url]
    try:
        subprocess.run(cmd, check=False, timeout=240, capture_output=True)
        if not os.path.exists(png):
            return False, "el navegador no produjo captura"
        from PIL import Image
        with Image.open(png) as im:
            a = np.asarray(im.convert("L"), dtype=np.float32)
        ok = float(a.std()) > 3.0
        return ok, f"captura {a.shape[1]}×{a.shape[0]} px, contraste σ={a.std():.0f}" + ("" if ok else " (en blanco)")
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def _browser_dom(path, tmp_root, hash_="", wait_ms=30000):
    """Abre la página en el navegador sin cabeza, deja correr su JavaScript y lee el DOM: estado de la página
    (#status = 'ok') y errores de JavaScript capturados (#jserr)."""
    import re
    exe = next((c for c in EDGE_CANDS if os.path.exists(c)), None)
    if not exe:
        return None, "sin navegador para el DOM"
    prof = tempfile.mkdtemp(prefix="vdom_", dir=tmp_root)
    url = "file:///" + os.path.abspath(path).replace("\\", "/") + (("#" + hash_) if hash_ else "")
    cmd = [exe, "--headless=new", "--disable-gpu-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
           f"--user-data-dir={prof}", "--window-size=1600,1000", f"--virtual-time-budget={wait_ms}", "--dump-dom", url]
    try:
        r = subprocess.run(cmd, check=False, timeout=300, capture_output=True)
        dom = r.stdout.decode("utf-8", "replace")
        m = re.search(r'id="status"[^>]*>([^<]*)<', dom)
        e = re.search(r'id="jserr"[^>]*>([^<]*)<', dom)
        st = m.group(1).strip() if m else ""
        err = e.group(1).strip() if e else ""
        ok = st == "ok" and not err
        tag = ("#" + hash_) if hash_ else "inicio"
        return ok, f"JS {tag}: " + ("sin errores" if ok else f"estado '{st}'" + (f", error: {err[:160]}" if err else ""))
    finally:
        shutil.rmtree(prof, ignore_errors=True)


DOM_CHECK = {"VISOR_BARRIDO_CONCRETO.html": ("", "3d", "xz")}


def _html(path, tmp_root, browser=True):
    with open(path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    p = _LinkParser()
    p.feed(txt)
    if "<html" not in txt.lower() or "</html>" not in txt.lower():
        raise ValueError("HTML incompleto")
    base = os.path.dirname(path)
    missing = []
    for ln in p.links:
        tgt = os.path.normpath(os.path.join(base, ln.split("#")[0].split("?")[0]))
        if not os.path.exists(tgt):
            missing.append(ln)
    if missing:
        raise ValueError(f"{len(missing)} enlaces locales rotos: {missing[:3]}")
    det = f"{p.tags:,} etiquetas; {len(p.links)} enlaces locales verificados"
    if browser:
        ok, msg = _browser_shot(path, tmp_root)
        if ok is False:
            raise ValueError(msg)
        det += f"; {msg}"
        for h_ in DOM_CHECK.get(os.path.basename(path), ()):
            ok, msg = _browser_dom(path, tmp_root, h_)
            if ok is False:
                raise ValueError(msg)
            det += f"; {msg}"
    return det


def _pdf(path):
    import fitz
    doc = fitz.open(path)
    n = doc.page_count
    if n < 1:
        raise ValueError("PDF sin páginas")
    pix = doc[0].get_pixmap(dpi=30)
    a = np.frombuffer(pix.samples, np.uint8)
    doc.close()
    if a.std() < 1.0:
        raise ValueError("primera página en blanco")
    return f"{n} páginas"


HANDLERS = {".png": _png, ".jpg": _png, ".jpeg": _png, ".csv": _csv, ".xlsx": _xlsx, ".json": _json,
            ".txt": _txt, ".mtl": _txt, ".npy": _npy, ".npz": _npz, ".ply": _ply, ".stl": _stl, ".obj": _obj,
            ".glb": _glb, ".pdf": _pdf}


def verify_outputs(root: str, log=print, tmp_root: str | None = None, browser_for=("technical_report.html",
                                                                                    "chamber_3D_viewer.html",
                                                                                    "VISOR_BARRIDO_CONCRETO.html")) -> list:
    rows = []
    tmp_root = tmp_root or root
    files = []
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if not d.startswith("_"))
        for fn in sorted(fns):
            files.append(os.path.join(dp, fn))
    t0 = time.time()
    for f in files:
        rel = os.path.relpath(f, root)
        ext = os.path.splitext(f)[1].lower()
        size = os.path.getsize(f)
        st, det = "OK", ""
        t1 = time.time()
        try:
            if ext == ".html":
                det = _html(f, tmp_root, browser=os.path.basename(f) in browser_for)
            elif ext in HANDLERS:
                det = HANDLERS[ext](f)
            else:
                st, det = "AVISO", "tipo no verificado"
            if size == 0:
                st, det = "FALLA", "archivo vacío"
        except Exception as ex:          # el error queda registrado; no detiene la verificación
            st, det = "FALLA", f"{type(ex).__name__}: {ex}"
        rows.append({"Archivo": rel.replace("\\", "/"), "Tipo": ext.lstrip(".").upper(), "Bytes": size,
                     "Estado": st, "Detalle": det, "Segundos": round(time.time() - t1, 2)})
    nok = sum(r["Estado"] == "OK" for r in rows)
    log(f"  Verificación: {nok} de {len(rows)} archivos se abren correctamente ({time.time() - t0:.0f} s); "
        f"fallas: {sum(r['Estado'] == 'FALLA' for r in rows)}")
    return rows


def write_verification(rows: list, out_dir: str):
    p_csv = os.path.join(out_dir, "VERIFICACION_ARCHIVOS.csv")
    with open(p_csv, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        hdr = ["Archivo", "Tipo", "Bytes", "Estado", "Detalle", "Segundos"]
        w.writerow(hdr)
        for r in rows:
            w.writerow([r[h] for h in hdr])
        fh.write("\r\n# " + AI.replace(",", ";") + "\r\n")
    by = {}
    for r in rows:
        k = (r["Tipo"], r["Estado"])
        by[k] = by.get(k, 0) + 1
    L = ["VERIFICACIÓN DE APERTURA DE ARCHIVOS DE SALIDA", "=" * 60,
         f"Archivos verificados: {len(rows)}; OK: {sum(r['Estado'] == 'OK' for r in rows)}; "
         f"AVISO: {sum(r['Estado'] == 'AVISO' for r in rows)}; FALLA: {sum(r['Estado'] == 'FALLA' for r in rows)}", ""]
    L.append("Por tipo:")
    for (t, s), n in sorted(by.items()):
        L.append(f"  {t:5s} {s:6s} {n}")
    L.append("")
    bad = [r for r in rows if r["Estado"] != "OK"]
    if bad:
        L.append("Archivos con observaciones:")
        for r in bad:
            L.append(f"  [{r['Estado']}] {r['Archivo']}: {r['Detalle']}")
    else:
        L.append("Todos los archivos se abrieron y leyeron completos.")
    L.append("")
    L.append("Método: cada archivo se abre con un lector independiente del que lo escribió (Pillow, pandas, openpyxl, "
             "PyMuPDF, lectura binaria de PLY/STL/GLB/OBJ, análisis HTML y captura con navegador sin cabeza).")
    L.append(AI + ".")
    with open(os.path.join(out_dir, "VERIFICACION_ARCHIVOS.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return p_csv
