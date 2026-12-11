import numpy as np, sys, os, trimesh
from skimage import measure
work, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
files = {"trofeo": "Musculo_trofeo_55mm", "kit_figura": "Musculo_kit_A_figura_plana", "kit_base": "Musculo_kit_B_base"}
for key, fname in files.items():
    d = np.load(f"{work}/{key}.npz")
    m = trimesh.Trimesh(d["v"].astype(np.float64), d["f"].astype(np.int64), process=True)
    m.metadata["units"] = "mm"
    m.export(f"{out}/{fname}.stl")
    if key == "trofeo":
        m.export(f"{out}/{fname}.3mf")
    chk = trimesh.load(f"{out}/{fname}.stl")
    e = chk.extents
    print(f"{fname}.stl  tri={len(chk.faces):,}  estanco={chk.is_watertight}  normales_ok={chk.is_winding_consistent}  "
          f"vol={chk.volume/1000:.2f} cm3  dims X×Y×Z = {e[0]:.2f} × {e[1]:.2f} × {e[2]:.3f} mm  "
          f"zmin={chk.bounds[0][2]:.3f}  {os.path.getsize(f'{out}/{fname}.stl')/1e6:.1f} MB")
chk3 = trimesh.load(f"{out}/{files['trofeo']}.3mf", force="mesh")
print("3mf recargado: extents", np.round(chk3.extents, 3), "watertight", chk3.is_watertight)
# perfil 2D vectorial (SVG en mm) de la figura, para edición en CAD / corte láser
d = np.load(f"{work}/figmask_clean.npz"); mask = d["mask"]; x0, z1, RES = float(d["x0"]), float(d["z1"]), float(d["res"])
mask = mask.copy(); zrows = z1 - (np.arange(mask.shape[0]) + 0.5) * RES
mask[zrows < 6.0] = False                                  # perfil visible (sobre la base)
cs = measure.find_contours(np.pad(mask, 1).astype(float), 0.5)
paths = []
for c in cs:
    c = measure.approximate_polygon(c, tolerance=0.6)       # 0.6 px fino = 0.0075 mm
    xs = x0 + (c[:, 1] - 1 + 0.5) * RES; zs = z1 - (c[:, 0] - 1 + 0.5) * RES
    paths.append("M " + " L ".join(f"{x:.4f},{55.0 - z:.4f}" for x, z in zip(xs, zs)) + " Z")
minx = min(float(p.split()[1].split(",")[0]) for p in paths)
W = 36.0; Hh = 49.2; ox = 18.0
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{Hh}mm" viewBox="{-ox} 0 {W} {Hh}">\n'
       f'<!-- Perfil frontal de la figura (sin base). Unidades: mm. Origen X = eje central de la base; Y=0 en la cima (Z=55 mm). -->\n'
       f'<path fill="black" fill-rule="evenodd" stroke="none" d="{" ".join(paths)}"/>\n</svg>\n')
open(f"{out}/Musculo_perfil_figura_mm.svg", "w", encoding="utf-8").write(svg)
print("svg contornos:", len(paths))
