"""
Generador paramétrico de la rampa de residuos para Bambu Lab H2S.

Genera:
  - Rampa_35cm_escotillas.stl  -> la rampa (una sola pieza)
  - Tapas_escotilla_x4.stl     -> 4 tapas a presión con clip (intercambiables)

Sistema de coordenadas de la rampa (orientación de impresión):
    X = a lo largo de la rampa (0 = extremo bajo / pared final, X+ = hacia la impresora)
    Y = ancho de la rampa
    Z = altura (Z=0 es la cara inferior del suelo, apoyada en la cama)

El extremo alto (X = LARGO) es el que pasa por la ventana de la pieza
"Rampa unión a bambulabh2s" (ventana de 62 x 124 mm). La sección exterior
(53 x 40 mm) y el extremo alto se mantienen iguales que en la rampa original.

Uso:  py generar_rampa.py
Requiere: numpy, manifold3d  (py -m pip install --user manifold3d)
"""
import struct
from pathlib import Path

import numpy as np
import manifold3d as m3

HERE = Path(__file__).parent

# ---------------------------------------------------------------- rampa
LARGO        = 350.0   # largo total medido a lo largo del suelo (mm)
ANCHO        = 53.0    # ancho exterior (igual que la original)
ALTO         = 40.0    # alto de las paredes, perpendicular al suelo (igual que la original)
ANGULO       = 24.0    # inclinación de la rampa instalada (grados) -> pared final vertical
E_LATERAL    = 1.0     # espesor paredes laterales (igual que la original)
E_TAPA       = 1.0     # espesor de la tapa del extremo alto (igual que la original)
E_FINAL      = 1.6     # espesor de la pared final vertical (medido perpendicular a ella)
E_SUELO      = 3.0     # espesor del suelo (la original 1.0; hace falta para alojar tapa + clip)
SALIDA_LARGO = 39.0    # hueco de salida junto a la pared final (igual que la original)

# Recorte de encaje en la pared lateral Y=0, copiado de la rampa original.
# Medidas desde el extremo alto (X = LARGO) y Z sobre la base. Con la rampa a 24°
# el borde inferior queda horizontal y el borde del lado de la impresora vertical.
RECORTE      = [(61.64, 40.0), (18.90, 20.97), (10.42, 40.0)]
AGUJERO      = (51.155, 25.0, 1.0)   # (distancia al extremo alto, Z, radio) agujero Ø2 en la misma pared

# Pieza de unión a la impresora (placa con ventana). Se une a la rampa pegada a
# la pared Y=0: su ventana coincide con el recorte de encaje y su agujero inferior
# (Ø2) con el AGUJERO de la rampa, tal como estaban diseñadas.
UNION_STL        = HERE / "Rampa unión a bambulabh2s.stl"
# Ranura en la pared opuesta (Y=ANCHO), alineada con el tornillo inferior, para
# poder meter el tornillo y el destornillador. Va vertical (con la rampa instalada)
# desde el borde superior de la pared hasta el eje del tornillo.
RANURA_TORN_ANCHO = 8.0

# Cama de la H2S y giro con el que se guarda el conjunto (cabe entre ~42° y ~51°)
CAMA      = (340, 320)
GIRO_CAMA = 47.0

# Ventana de la pieza de unión (para comprobar el paso)
VENTANA_ANCHO = 62.2
VENTANA_ALTO  = 124.0

# ---------------------------------------------------------------- escotillas
# Centros medidos desde el extremo bajo (X=0). Los últimos 80 mm del extremo
# alto quedan libres porque esa zona pasa por la ventana y entra en la impresora.
ESCOTILLAS   = [85.0, 140.0, 195.0, 250.0]
ESC_LARGO    = 40.0    # rebaje superior a lo largo de la rampa (X)
ESC_ANCHO    = 41.0    # rebaje superior a lo ancho (Y)
REPISA       = 3.0     # ancho de la repisa donde apoya la tapa
Z_REPISA_INF = 1.0     # bajo la repisa (0..1.0) hay un rebaje donde engancha el clip
Z_REPISA_SUP = 1.8     # cara superior de la repisa (la tapa apoya aquí)
REBAJE_CLIP  = 0.8     # cuánto se ensancha el hueco bajo la repisa

# Tapa
HOLGURA_PLACA = 0.2    # holgura lateral de la placa superior de la tapa
HOLGURA_TACO  = 0.15   # holgura lateral del taco inferior
GANCHO        = 0.6    # saliente del gancho del clip
CLIP_LARGO    = 30.0   # largo de la ranura que forma la lengüeta elástica
RANURA        = 0.8    # ancho de las ranuras
LENGUETA      = 1.2    # ancho de la lengüeta (parte del taco)

ORIGINAL   = HERE / "Rampa.stl"   # para copiar la firma en relieve
SALIDA     = HERE / "Rampa_35cm_escotillas.stl"
SALIDA_UNI = HERE / "Rampa_35cm_con_union.stl"
SALIDA_TAP = HERE / "Tapas_escotilla_x4.stl"

BIG = 2000.0
t = np.tan(np.radians(ANGULO))
c = np.cos(np.radians(ANGULO))


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cbox(cx, cy, lx, ly, z0, z1):
    return box(cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, z0, z1)


def rot_y(man, deg):
    return man.rotate([0.0, deg, 0.0])


def load_stl(path):
    d = path.read_bytes()
    n = struct.unpack("<I", d[80:84])[0]
    a = np.frombuffer(d[84:84 + n * 50],
                      dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(np.float64)


def to_manifold(tris):
    pts = tris.reshape(-1, 3)
    uniq, inv = np.unique(np.round(pts, 4), axis=0, return_inverse=True)
    mesh = m3.Mesh(vert_properties=uniq.astype(np.float32),
                   tri_verts=inv.reshape(-1, 3).astype(np.uint32))
    return m3.Manifold(mesh)


def save_stl(man, path, title):
    mesh = man.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(np.float64)
    f = np.asarray(mesh.tri_verts)
    tri = v[f]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(f), dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    rec["n"] = nrm
    rec["v"] = tri.reshape(-1, 9)
    with open(path, "wb") as fh:
        fh.write(title.encode("ascii").ljust(80, b" "))
        fh.write(struct.pack("<I", len(f)))
        fh.write(rec.tobytes())
    return len(f)


# ---------------------------------------------------------------- medidas derivadas
# Hueco escalonado en el suelo (por escotilla, centrado en la escotilla):
#   z = Z_REPISA_SUP..E_SUELO : rebaje superior  ESC_LARGO x ESC_ANCHO (aloja la placa)
#   z = Z_REPISA_INF..Z_REPISA_SUP : repisa, hueco interior más pequeño
#   z = 0..Z_REPISA_INF : rebaje para el gancho (más ancho que la repisa)
REP_L = ESC_LARGO - 2 * REPISA
REP_W = ESC_ANCHO - 2 * REPISA


def hueco_escotilla(cx, cy):
    return (cbox(cx, cy, ESC_LARGO, ESC_ANCHO, Z_REPISA_SUP, E_SUELO + 1)
            + cbox(cx, cy, REP_L, REP_W, -1, Z_REPISA_SUP + 0.01)
            + cbox(cx, cy, REP_L + 2 * REBAJE_CLIP, REP_W + 2 * REBAJE_CLIP, -1, Z_REPISA_INF))


def tapa(cx=0.0, cy=0.0):
    """Tapa en posición montada (misma Z que la rampa). Placa superior a ras del
    suelo, taco que rellena el hueco de la repisa y dos lengüetas elásticas con
    gancho que se enganchan bajo la repisa."""
    pl_L, pl_W = ESC_LARGO - 2 * HOLGURA_PLACA, ESC_ANCHO - 2 * HOLGURA_PLACA
    tc_L, tc_W = REP_L - 2 * HOLGURA_TACO, REP_W - 2 * HOLGURA_TACO
    hw = tc_W / 2                                   # cara lateral del taco (Y)

    cuerpo = (cbox(0, 0, pl_L, pl_W, Z_REPISA_SUP, E_SUELO)
              + cbox(0, 0, tc_L, tc_W, 0, Z_REPISA_SUP + 0.01))

    x0, x1 = -CLIP_LARGO / 2, CLIP_LARGO / 2
    for s in (-1, 1):
        # ranura longitudinal que separa la lengüeta del resto de la tapa
        y_in = hw - LENGUETA - RANURA
        cuerpo = cuerpo - box(x0, x1, *(sorted([s * y_in, s * (hw - LENGUETA)])), -1, E_SUELO + 1)
        # corte transversal en un extremo -> la lengüeta queda libre por ese lado
        cuerpo = cuerpo - box(x1 - RANURA, x1, *(sorted([s * y_in, s * (pl_W / 2 + 1)])), -1, E_SUELO + 1)
        # gancho cerca del extremo libre (perfil: entra a ~50°, sale a ~50° al empujar desde abajo)
        gx0, gx1 = x1 - RANURA - 12.0, x1 - RANURA - 1.0
        prof = [(-0.3, 0.0), (0.0, 0.0), (GANCHO, Z_REPISA_INF / 2), (0.0, Z_REPISA_INF), (-0.3, Z_REPISA_INF)]
        pts = [[gx, s * (hw + dy), z] for gx in (gx0, gx1) for dy, z in prof]
        cuerpo = cuerpo + m3.Manifold.hull_points(pts)
    return cuerpo.translate([cx, cy, 0])


def firma_original():
    """Copia la firma en relieve de la pared interior de la rampa original en la
    misma posición respecto al extremo alto."""
    if not ORIGINAL.exists():
        return None
    v = load_stl(ORIGINAL)
    a = np.arctan2(0.407, 0.914)                       # inclinación del archivo original
    ca, sa = np.cos(a), np.sin(a)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    orig = to_manifold(v @ R.T)
    sel = orig ^ box(135.0, 155.0, -7.62, -6.9, -82.0, -67.0)
    # original: tapa alta exterior en x'=168.63, cara exterior lateral en y=-8.594, suelo en z'=-86.55
    return sel.translate([LARGO - 168.63, 8.594, 86.55])


def a_marco_rampa(path, dy):
    """Carga un STL del ensamblaje original y lo pasa al sistema de la rampa nueva
    (misma transformación que la rampa original; dy = desplazamiento en Y)."""
    v = load_stl(path)
    a = np.arctan2(0.407, 0.914)                       # inclinación del archivo original
    ca, sa = np.cos(a), np.sin(a)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    return to_manifold(v @ R.T).translate([LARGO - 168.63, dy, 86.55])


def pieza_union():
    """Placa de unión a la Bambu Lab H2S pegada por fuera a la pared Y=0.
    En el archivo original su cara con el texto está en y=-29.594 (texto hasta
    -29.094) y su espalda en y=-30.594: la cara del texto pasa a Y=0, tocando la
    pared, y la espalda (plana, contra la impresora) queda en Y=-1."""
    placa = a_marco_rampa(UNION_STL, 29.594 + 0.02)   # 0.02 mm de solape para que se fusione con la pared
    # recortar lo poco que queda por debajo de la cama (esquina inferior, ~3 mm)
    return placa ^ box(-BIG, BIG, -BIG, BIG, 0, BIG)


def eje_tornillo():
    """(x, z) del eje del tornillo inferior en el sistema de la rampa."""
    da, za, _ = AGUJERO
    return LARGO - da, za


def construir_conjunto(rampa):
    """Rampa + placa de unión en un solo objeto, con la ranura para el tornillo."""
    conj = rampa + pieza_union()
    # Ranura en la pared opuesta, vertical con la rampa instalada (dirección
    # vertical del mundo en el sistema de la rampa = (sin a, 0, cos a)).
    xh, zh = eje_tornillo()
    r = RANURA_TORN_ANCHO / 2
    sv, cv = np.sin(np.radians(ANGULO)), np.cos(np.radians(ANGULO))
    y0 = ANCHO - E_LATERAL - 0.5
    cil = m3.Manifold.cylinder(E_LATERAL + 2, r, r, 48).rotate([-90, 0, 0])
    ranura = m3.Manifold.batch_hull([cil.translate([xh, y0, zh]),
                                     cil.translate([xh + 40 * sv, y0, zh + 40 * cv])])
    return conj - ranura


def construir_rampa():
    W, H, L = ANCHO, ALTO, LARGO
    yi0, yi1 = E_LATERAL, W - E_LATERAL
    yc = W / 2

    body = (box(0, L, 0, W, 0, E_SUELO)
            + box(0, L, 0, E_LATERAL, 0, H)
            + box(0, L, W - E_LATERAL, W, 0, H)
            + box(L - E_TAPA, L, 0, W, 0, H))

    # Pared final VERTICAL con la rampa instalada a ANGULO grados
    body = body + rot_y(box(0, E_FINAL, 0, W, -50, H + 50), ANGULO)
    body = body ^ rot_y(box(0, BIG, -1, W + 1, -BIG, BIG), ANGULO)
    body = body ^ box(-BIG, BIG, -1, W + 1, 0, H)

    # Hueco de salida junto a la pared final
    dentro_pared = rot_y(box(E_FINAL, BIG, -1, W + 1, -BIG, BIG), ANGULO)
    u_pared_suelo = E_SUELO * t + E_FINAL / c
    body = body - (box(-10, u_pared_suelo + SALIDA_LARGO, yi0, yi1, -1, E_SUELO + 0.01) ^ dentro_pared)

    for cx in ESCOTILLAS:
        body = body - hueco_escotilla(cx, yc)

    # Recorte de encaje y agujero en la pared lateral Y=0 (igual que la original)
    (d0, z0), (d1, z1), (d2, z2) = RECORTE
    pts = []
    for y in (-1.0, E_LATERAL + 0.01):
        pts += [[L - d0, y, z0], [L - d1, y, z1], [L - d2, y, z2]]
        # prolongar los dos bordes por encima de la pared para que el corte sea limpio
        for (da, za) in ((d0, z0), (d2, z2)):
            k = 5.0 / (za - z1)
            pts.append([L - (d1 + (da - d1) * (1 + k)), y, za + 5.0])
    body = body - m3.Manifold.hull_points(pts)
    da, za, ra = AGUJERO
    body = body - m3.Manifold.cylinder(E_LATERAL + 2, ra, ra, 48).rotate([-90, 0, 0]).translate([L - da, -1, za])

    firma = firma_original()
    if firma is not None and not firma.is_empty():
        body = body + firma
    return body


def tapas_para_imprimir(n=4):
    """Tapas boca abajo (cara superior lisa sobre la cama), en fila."""
    out = None
    paso = ESC_ANCHO + 6
    for i in range(n):
        tp = tapa().rotate([180.0, 0.0, 0.0]).translate([0, i * paso, E_SUELO])
        out = tp if out is None else out + tp
    return out


def comprobar(rampa):
    ok = True
    yc = ANCHO / 2
    # 1) tapas montadas no deben chocar con la rampa
    for cx in ESCOTILLAS:
        choque = (rampa ^ tapa(cx, yc)).volume()
        print(f"  escotilla x={cx:5.1f}: interferencia tapa/rampa = {choque:.4f} mm3")
        ok &= choque < 1e-3
    # 2) con las tapas puestas nada sobresale por debajo ni por los lados
    conj = rampa
    for cx in ESCOTILLAS:
        conj = conj + tapa(cx, yc)
    bb = conj.bounding_box()
    print("  conjunto con tapas: Y %.2f..%.2f  Z %.2f..%.2f" % (bb[1], bb[4], bb[2], bb[5]))
    ok &= bb[1] >= -1e-6 and bb[4] <= ANCHO + 1e-6 and bb[2] >= -1e-6
    # 3) paso por la ventana de la pieza de unión (corte vertical de la rampa a ANGULO)
    alto_vertical = ALTO / c
    print(f"  paso por la ventana {VENTANA_ANCHO} x {VENTANA_ALTO}: ancho {ANCHO} "
          f"(holgura {(VENTANA_ANCHO - ANCHO) / 2:.1f} mm por lado), alto vertical {alto_vertical:.1f} mm")
    ok &= ANCHO < VENTANA_ANCHO and alto_vertical < VENTANA_ALTO
    # 4) el tramo que pasa por la ventana no tiene escotillas
    libre = LARGO - (max(ESCOTILLAS) + ESC_LARGO / 2)
    print(f"  tramo alto sin escotillas: {libre:.0f} mm")
    ok &= libre > max(d for d, _ in RECORTE)
    # 5) comparar con la rampa original en todo el tramo común (desde el extremo alto
    #    hasta donde empezaba su zona de salida), por encima del suelo
    if ORIGINAL.exists():
        v = load_stl(ORIGINAL)
        a = np.arctan2(0.407, 0.914)
        ca, sa = np.cos(a), np.sin(a)
        R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
        orig = to_manifold(v @ R.T).translate([LARGO - 168.63, 8.594, 86.55])
        zona = box(LARGO - 268.0, LARGO + 1, -1, ANCHO + 1, E_SUELO, ALTO + 1)
        o, n = orig ^ zona, rampa ^ zona
        # Cortes horizontales cada 0.5 mm con apertura morfológica (encoger y volver a
        # crecer 0.1 mm): elimina las láminas de redondeo (la original medía
        # 40.02 x 53.015) y deja cualquier diferencia real (agujero, recorte).
        peor = 0.0
        jt = m3.JoinType.Miter
        for diff in (n - o, o - n):
            for z in np.arange(E_SUELO + 0.5, ALTO - 0.4, 0.5):
                resto = diff.slice(float(z)).offset(-0.1, jt).offset(0.1, jt)
                peor = max(peor, resto.area())
        print(f"  vs. rampa original (últimos 268 mm, sobre el suelo): área diferente {peor:.3f} mm2")
        ok &= peor < 0.05
    return ok


def comprobar_conjunto(conj):
    ok = True
    piezas = len(conj.decompose())
    print(f"  objetos separados: {piezas}")
    ok &= piezas == 1
    xh, zh = eje_tornillo()
    # 1) línea del tornillo libre: placa + pared Y=0 + interior + ranura (Ø1.8 en un agujero de Ø2)
    linea = m3.Manifold.cylinder(ANCHO + 6, 0.9, 0.9, 32).rotate([-90, 0, 0]).translate([xh, -3, zh])
    v1 = (conj ^ linea).volume()
    print(f"  eje del tornillo (Ø1.8) a través de placa, pared y ranura: choque {v1:.4f} mm3")
    ok &= v1 < 1e-3
    # 2) paso del destornillador / cabeza (Ø7) desde la cara interior de la pared Y=0 hacia fuera
    paso = (m3.Manifold.cylinder(ANCHO + 10, 3.5, 3.5, 48).rotate([-90, 0, 0])
            .translate([xh, E_LATERAL + 0.05, zh]))
    v2 = (conj ^ paso).volume()
    print(f"  paso del destornillador Ø7 por la ranura: choque {v2:.4f} mm3")
    ok &= v2 < 1e-3
    # 3) la ventana de la placa queda libre (coincide con el recorte de la pared)
    # ventana (X 101.25..163.46, Z 1..125 en el archivo original), reducida 0.2 mm por
    # borde, desde la espalda de la placa hasta 10 mm dentro de la rampa; misma
    # transformación que la placa
    a = np.arctan2(0.407, 0.914)
    ca, sa = np.cos(a), np.sin(a)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    esq = np.array([[x, y, z] for x in (101.45, 163.26) for y in (-31.0, -20.0) for z in (1.2, 124.8)])
    esq = esq @ R.T + np.array([LARGO - 168.63, 29.614, 86.55])
    ventana = m3.Manifold.hull_points(esq.tolist())
    v3 = (conj ^ ventana).volume()
    print(f"  material dentro de la ventana de la placa (hasta 10 mm delante): {v3:.3f} mm3")
    ok &= v3 < 1.0
    return ok


if __name__ == "__main__":
    rampa = construir_rampa()
    print("rampa  -> estado:", rampa.status(), " volumen: %.1f cm3" % (rampa.volume() / 1000))
    bb = rampa.bounding_box()
    print("         caja (mm): X %.2f..%.2f  Y %.2f..%.2f  Z %.2f..%.2f" % (bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]))
    print("comprobaciones:")
    print("  TODO OK" if comprobar(rampa) else "  *** HAY PROBLEMAS ***")
    n = save_stl(rampa, SALIDA, "Rampa 35cm escotillas - Bambu Lab H2S")
    print("guardado:", SALIDA.name, f"({n} triangulos)")
    if UNION_STL.exists():
        conj = construir_conjunto(rampa)
        print("rampa + unión -> estado:", conj.status(), " volumen: %.1f cm3" % (conj.volume() / 1000),
              " piezas:", len(conj.decompose()))
        bb = conj.bounding_box()
        print("         caja (mm): X %.2f..%.2f  Y %.2f..%.2f  Z %.2f..%.2f" % (bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]))
        print("comprobaciones del conjunto:")
        print("  TODO OK" if comprobar_conjunto(conj) else "  *** HAY PROBLEMAS ***")
        # Girar en la cama para que quepa (H2S: 340 x 320) y centrar
        conj_cama = conj.rotate([0.0, 0.0, GIRO_CAMA])
        bb = conj_cama.bounding_box()
        conj_cama = conj_cama.translate([CAMA[0] / 2 - (bb[0] + bb[3]) / 2, CAMA[1] / 2 - (bb[1] + bb[4]) / 2, -bb[2]])
        bb = conj_cama.bounding_box()
        print("  en la cama (girado %.0f°): huella %.1f x %.1f mm, alto %.1f mm (cama %d x %d)"
              % (GIRO_CAMA, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2], *CAMA))
        n = save_stl(conj_cama, SALIDA_UNI, "Rampa 35cm + union Bambu Lab H2S")
        print("guardado:", SALIDA_UNI.name, f"({n} triangulos)")
    tp = tapas_para_imprimir(4)
    print("tapas  -> estado:", tp.status(), " volumen: %.1f cm3" % (tp.volume() / 1000))
    n = save_stl(tp, SALIDA_TAP, "Tapas escotilla x4 - rampa H2S")
    print("guardado:", SALIDA_TAP.name, f"({n} triangulos)")
