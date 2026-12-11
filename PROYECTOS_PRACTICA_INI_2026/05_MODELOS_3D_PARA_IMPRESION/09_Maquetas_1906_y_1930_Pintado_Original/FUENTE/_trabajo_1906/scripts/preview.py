"""Genera miniaturas por placa, vista general desarmada y vista de la maqueta reensamblada."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from layout import BED_X, BED_Y, load_layout, plate_origin  # noqa: E402
from render import draw, piece_polys  # noqa: E402

WORK = Path(sys.argv[1])
OUT = WORK / "out"
CACHE = OUT / "poly_cache"
CACHE.mkdir(exist_ok=True)
THUMBS = OUT / "thumbs"
THUMBS.mkdir(exist_ok=True)
BG = "#2B2B2B"
PLATE = "#4A4A4A"


def get_polys(it):
    f = CACHE / f'{it["name"]}.npz'
    if f.exists():
        d = np.load(f)
        return d["p"], d["c"]
    data = (WORK / "3mf_src" / it["model_path"].lstrip("/")).read_bytes()
    p, c = piece_polys(data, it["R"], it["t_plate"])
    np.savez_compressed(f, p=p.astype(np.float32), c=c.astype(np.float32))
    return p, c


def plate_png(it, polys, cols, path, px, label=True):
    fig = plt.figure(figsize=(px / 100, px / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(BG)
    fig.patch.set_facecolor(BG)
    ax.add_patch(Rectangle((0, 0), BED_X, BED_Y, facecolor=PLATE, edgecolor="#888888", lw=1))
    draw(ax, polys, cols)
    if it.get("tower_xy"):
        tx, ty = it["tower_xy"][0] + 3, it["tower_xy"][1] + 3
        ax.add_patch(Rectangle((tx, ty), 60, 60, facecolor="none", edgecolor="#BBBBBB", lw=0.8, ls="--"))
    if label:
        ax.text(6, BED_Y - 8, it["name"], color="white", fontsize=px / 40, va="top", family="DejaVu Sans")
    m = 10
    ax.set_xlim(-m, BED_X + m)
    ax.set_ylim(-m - (BED_X - BED_Y) / 2, BED_Y + m + (BED_X - BED_Y) / 2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(path, dpi=100, facecolor=BG)
    plt.close(fig)


def main():
    items = load_layout(WORK)
    n = len(items)
    data = {}
    for it in items:
        p, c = get_polys(it)
        data[it["name"]] = (p, c)
        plate_png(it, p, c, THUMBS / f'plate_{it["plate"] + 1}.png', 512)
        print("render", it["name"], len(p), flush=True)
    # vista general: todas las placas
    org = [plate_origin(i, n) for i in range(n)]
    xs = [o[0] for o in org]
    ys = [o[1] for o in org]
    W = max(xs) + BED_X - min(xs)
    H = max(ys) + BED_Y - min(ys)
    fig = plt.figure(figsize=(24, 24 * (H + 120) / (W + 60)), dpi=110)
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.94])
    fig.patch.set_facecolor(BG)
    for it in items:
        o = org[it["plate"]]
        ax.add_patch(Rectangle((o[0], o[1]), BED_X, BED_Y, facecolor=PLATE, edgecolor="#888888", lw=0.8))
        p, c = data[it["name"]]
        draw(ax, p + o[:2], c)
        ax.text(o[0] + 5, o[1] + BED_Y + 8, f'Placa {it["plate"] + 1}: {it["name"]}', color="white", fontsize=11)
    ax.set_xlim(min(xs) - 30, max(xs) + BED_X + 30)
    ax.set_ylim(min(ys) - 30, max(ys) + BED_Y + 40)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.suptitle("MAQUETA 1906 - 30 piezas desarmadas con pintado original (1 pieza por placa, Bambu Lab H2S)",
                 color="white", fontsize=18)
    fig.savefig(OUT / "VISTA_PREVIA_PIEZAS_DESARMADAS.png", facecolor=BG)
    plt.close(fig)
    # vista reensamblada en el marco original de los STL (comprobación de encaje y pintado)
    fig = plt.figure(figsize=(9, 24), dpi=110)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.93])
    fig.patch.set_facecolor(BG)
    allp, allc, allz = [], [], []
    for it in items:
        p, c = data[it["name"]]
        R2 = it["R"][:2, :2]
        q = (p - it["t_plate"][:2]) @ R2 + it["stl_shift"][:2]  # inversa de la rotación + desplazamiento al STL
        draw(ax, q, c)
        cx, cy = q.reshape(-1, 2).mean(0)
        ax.text(cx, cy, it["name"].replace("piece_", ""), color="black", fontsize=8, ha="center", va="center",
                bbox=dict(facecolor="white", alpha=0.6, lw=0, pad=1))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    fig.suptitle("Reensamblado con las coordenadas originales de los STL", color="white", fontsize=14)
    fig.savefig(OUT / "VISTA_PREVIA_MAQUETA_REENSAMBLADA.png", facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
