# -*- coding: utf-8 -*-
"""
Lectura de archivos .PTS (ASCII) y conversión a una caché binaria columnar.

- El archivo .PTS original NUNCA se modifica (solo lectura).
- Cada columna se guarda como un .npy independiente (memmap), sin pérdida:
  X, Y, Z en float64 (precisión completa), intensidad int32, RGB uint8, normales float32.
- La lectura se hace por bloques (streaming) para no cargar el ASCII completo en memoria.

Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2).
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass, field

import numpy as np

try:
    import pyarrow as pa
    import pyarrow.csv as pacsv
except ImportError:  # pragma: no cover - pyarrow es dependencia obligatoria
    pa = None
    pacsv = None


@dataclass
class PtsLayout:
    header_count: int | None          # número de puntos declarado en la 1a línea (si existe)
    skip_rows: int                    # líneas de encabezado a omitir
    n_columns: int                    # columnas por línea
    names: list                       # nombre asignado a cada columna
    int_columns: list                 # columnas que en la muestra son enteras
    decimals: dict = field(default_factory=dict)
    notes: list = field(default_factory=list)


def _is_int_token(tok: str) -> bool:
    try:
        int(tok)
        return True
    except ValueError:
        return False


def sniff_pts(path: str, n_sample: int = 20000) -> tuple[PtsLayout, np.ndarray]:
    """Lee el encabezado y una muestra de líneas para inferir la estructura de columnas."""
    header_count = None
    skip = 0
    rows = []
    with open(path, "rb") as fh:
        first = fh.readline().decode("ascii", "replace").strip()
        toks = first.split()
        if len(toks) == 1 and _is_int_token(toks[0]):
            header_count = int(toks[0])
            skip = 1
        else:
            rows.append(toks)
        for _ in range(n_sample):
            line = fh.readline()
            if not line:
                break
            t = line.decode("ascii", "replace").split()
            if t:
                rows.append(t)
    ncols = max(set(len(r) for r in rows), key=[len(r) for r in rows].count)
    rows = [r for r in rows if len(r) == ncols]
    int_cols = [j for j in range(ncols) if all(_is_int_token(r[j]) for r in rows[:2000])]
    decimals = {}
    for j in range(ncols):
        if j in int_cols:
            decimals[j] = 0
        else:
            d = [len(r[j].split(".")[1]) if "." in r[j] else 0 for r in rows[:2000]]
            decimals[j] = int(max(d))
    sample = np.array([[float(v) for v in r] for r in rows], dtype=np.float64)

    notes = []
    names = [f"c{j}" for j in range(ncols)]
    names[0:3] = ["x", "y", "z"]
    ints = [j for j in int_cols if j >= 3]
    floats_after = [j for j in range(3, ncols) if j not in int_cols]
    if len(ints) == 4 and ints == list(range(ints[0], ints[0] + 4)):
        a = ints

        def mcorr(cols):
            c = np.corrcoef(sample[:, cols].T)
            return (c[0, 1] + c[0, 2] + c[1, 2]) / 3.0
        c_first = mcorr([a[1], a[2], a[3]])   # I R G B
        c_last = mcorr([a[0], a[1], a[2]])    # R G B I
        if c_first >= c_last:
            names[a[0]], names[a[1]], names[a[2]], names[a[3]] = "intensity", "r", "g", "b"
            notes.append(f"Columnas enteras {a}: orden I R G B (corr. media RGB={c_first:.3f} vs "
                         f"alternativa R G B I={c_last:.3f}); coincide con la convención PTS (Leica).")
        else:
            names[a[0]], names[a[1]], names[a[2]], names[a[3]] = "r", "g", "b", "intensity"
            notes.append(f"Columnas enteras {a}: orden R G B I (corr. media RGB={c_last:.3f} vs "
                         f"I R G B={c_first:.3f}).")
    elif len(ints) == 3:
        names[ints[0]], names[ints[1]], names[ints[2]] = "r", "g", "b"
        notes.append(f"Columnas enteras {ints}: interpretadas como R G B.")
    elif len(ints) == 1:
        names[ints[0]] = "intensity"
        notes.append(f"Columna entera {ints}: interpretada como intensidad.")
    elif len(ints) > 0:
        notes.append(f"Columnas enteras {ints}: sin interpretación estándar; se conservan como c#.")
    if len(floats_after) >= 3:
        cand = floats_after[-3:]
        nrm = np.linalg.norm(sample[:, cand], axis=1)
        frac_unit = float(np.mean(np.abs(nrm - 1.0) < 1e-3))
        if frac_unit > 0.99:
            names[cand[0]], names[cand[1]], names[cand[2]] = "nx", "ny", "nz"
            notes.append(f"Columnas {cand}: vectores unitarios ({frac_unit*100:.2f}% con |n|=1±0.001) "
                         f"-> normales Nx Ny Nz.")
        else:
            notes.append(f"Columnas flotantes {floats_after}: no son unitarias; se conservan como c#.")
    for j, nm in enumerate(["x", "y", "z"]):
        v = sample[:, j]
        frac_mm = np.round((v * 1000.0 - np.floor(v * 1000.0)) * 1000.0) / 1000.0
        vals, cnt = np.unique(np.round(frac_mm, 3), return_counts=True)
        top = vals[np.argmax(cnt)]
        share = cnt.max() / len(v)
        notes.append(f"Coordenada {nm.upper()}: {decimals[j]} decimales en el ASCII; fracción sub-mm "
                     f"dominante {top:.3f} mm en el {share*100:.1f}% de la muestra "
                     f"(retícula efectiva de 1 mm si ~100%).")
    layout = PtsLayout(header_count=header_count, skip_rows=skip, n_columns=ncols, names=names,
                       int_columns=int_cols, decimals=decimals, notes=notes)
    return layout, sample


def file_fingerprint(path: str, nbytes: int = 16 << 20) -> dict:
    st = os.stat(path)
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read(nbytes))
        if st.st_size > 2 * nbytes:
            fh.seek(st.st_size - nbytes)
            h.update(fh.read(nbytes))
    return {"path": os.path.abspath(path), "size_bytes": st.st_size,
            "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
            "sha256_head_tail_16MB": h.hexdigest()}


_DTYPES = {"x": np.float64, "y": np.float64, "z": np.float64,
           "intensity": np.int32, "r": np.uint8, "g": np.uint8, "b": np.uint8,
           "nx": np.float32, "ny": np.float32, "nz": np.float32}


def _count_lines(path: str, chunk: int = 256 << 20) -> int:
    n = 0
    with open(path, "rb") as fh:
        while True:
            buf = fh.read(chunk)
            if not buf:
                break
            n += buf.count(b"\n")
    return n


class PointCache:
    """Acceso a la caché columnar (memmap de solo lectura por defecto)."""

    def __init__(self, cache_dir: str, mode: str = "r"):
        self.dir = cache_dir
        with open(os.path.join(cache_dir, "cache_meta.json"), "r", encoding="utf-8") as fh:
            self.meta = json.load(fh)
        self.n = int(self.meta["n_points"])
        self.columns = list(self.meta["columns"])
        self._mode = mode
        self._arrays = {}

    def has(self, name: str) -> bool:
        return name in self.columns

    def __getitem__(self, name: str) -> np.ndarray:
        if name not in self._arrays:
            arr = np.load(os.path.join(self.dir, f"original_{name}.npy"), mmap_mode=self._mode)
            self._arrays[name] = arr[: self.n]
        return self._arrays[name]

    def chunks(self, size: int = 8_000_000):
        for s in range(0, self.n, size):
            yield s, min(self.n, s + size)


def cache_is_valid(cache_dir: str, fingerprint: dict) -> bool:
    p = os.path.join(cache_dir, "cache_meta.json")
    if not os.path.exists(p):
        return False
    try:
        with open(p, "r", encoding="utf-8") as fh:
            meta = json.load(fh)
        ok = (meta.get("complete") is True and
              meta["fingerprint"]["size_bytes"] == fingerprint["size_bytes"] and
              meta["fingerprint"]["sha256_head_tail_16MB"] == fingerprint["sha256_head_tail_16MB"])
        if ok:
            for c in meta["columns"]:
                if not os.path.exists(os.path.join(cache_dir, f"original_{c}.npy")):
                    return False
        return ok
    except Exception:
        return False


def convert_pts_to_cache(path: str, cache_dir: str, layout: PtsLayout, log=print,
                         block_size: int = 64 << 20, max_rows: int | None = None) -> PointCache:
    """Convierte el .PTS a columnas .npy. Registra filas inválidas en lugar de descartarlas en silencio."""
    if pacsv is None:
        raise RuntimeError("pyarrow es necesario para leer archivos .PTS grandes.")
    os.makedirs(cache_dir, exist_ok=True)
    meta_p = os.path.join(cache_dir, "cache_meta.json")
    if os.path.exists(meta_p):
        os.remove(meta_p)              # una caché anterior incompleta o de otro archivo deja de ser válida
    fp = file_fingerprint(path)
    t0 = time.time()
    n_alloc = layout.header_count
    if n_alloc is None:
        log("  El .PTS no declara número de puntos: contando líneas...")
        n_alloc = _count_lines(path) - layout.skip_rows
    if max_rows is not None:
        n_alloc = min(n_alloc, max_rows)
    names = layout.names
    keep = [nm for nm in names if nm in _DTYPES]
    mm = {}
    for nm in keep:
        mm[nm] = np.lib.format.open_memmap(os.path.join(cache_dir, f"original_{nm}.npy"),
                                           mode="w+", dtype=_DTYPES[nm], shape=(n_alloc,))
    col_types = {}
    for nm in names:
        if nm in ("x", "y", "z"):
            col_types[nm] = pa.float64()
        elif nm in ("nx", "ny", "nz"):
            col_types[nm] = pa.float32()
        elif nm in ("intensity", "r", "g", "b"):
            col_types[nm] = pa.int32()
        else:
            col_types[nm] = pa.float64()
    invalid = {"count": 0, "examples": []}

    def _invalid_row(row):
        invalid["count"] += 1
        if len(invalid["examples"]) < 20:
            invalid["examples"].append(row.text[:200])
        return "skip"

    ropts = pacsv.ReadOptions(skip_rows=layout.skip_rows, column_names=names,
                              block_size=block_size, use_threads=True)
    popts = pacsv.ParseOptions(delimiter=" ", ignore_empty_lines=True, invalid_row_handler=_invalid_row)
    copts = pacsv.ConvertOptions(column_types=col_types, include_columns=keep)
    stats_rgb_clip = 0
    pos = 0
    last_report = 0.0
    size = os.path.getsize(path)
    with pa.memory_map(path, "r") as src:
        reader = pacsv.open_csv(src, read_options=ropts, parse_options=popts, convert_options=copts)
        for batch in reader:
            m = batch.num_rows
            if pos + m > n_alloc:
                m = n_alloc - pos
                if m <= 0:
                    log("  AVISO: el archivo contiene más filas que las declaradas; se truncan las excedentes.")
                    break
            for nm in keep:
                col = batch.column(batch.schema.get_field_index(nm)).to_numpy(zero_copy_only=False)[:m]
                if nm in ("r", "g", "b"):
                    bad = (col < 0) | (col > 255)
                    if bad.any():
                        stats_rgb_clip += int(bad.sum())
                        col = np.clip(col, 0, 255)
                    col = col.astype(np.uint8)
                mm[nm][pos:pos + m] = col
            pos += m
            now = time.time()
            if now - last_report > 15:
                last_report = now
                frac = pos / n_alloc
                rate = pos / max(now - t0, 1e-6)
                log(f"  leídos {pos:,} puntos ({frac*100:5.1f}%), {rate/1e6:.2f} M pts/s, "
                    f"transcurrido {now - t0:6.0f} s")
            if max_rows is not None and pos >= max_rows:
                break
    for nm in keep:
        mm[nm].flush()
    del mm
    meta = {
        "source": os.path.abspath(path), "fingerprint": fp, "header_count": layout.header_count,
        "n_points": int(pos), "n_allocated": int(n_alloc), "columns": keep, "names_in_file": names,
        "decimals": {str(k): v for k, v in layout.decimals.items()}, "invalid_rows": invalid,
        "rgb_values_clipped": stats_rgb_clip, "layout_notes": layout.notes,
        "seconds": round(time.time() - t0, 1), "complete": max_rows is None, "file_bytes": size,
    }
    with open(meta_p, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2, ensure_ascii=False)
    log(f"  Conversión terminada: {pos:,} puntos en {meta['seconds']:.0f} s; filas inválidas: {invalid['count']}")
    return PointCache(cache_dir)
