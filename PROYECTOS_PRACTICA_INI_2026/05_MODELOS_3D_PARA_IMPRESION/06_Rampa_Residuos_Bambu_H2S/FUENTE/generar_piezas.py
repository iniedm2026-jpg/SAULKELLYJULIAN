"""
Rampa H2S en PIEZAS PLANAS que se ensamblan a presión (clips de flecha).

Piezas (carpeta piezas/), todas listas para imprimir planas, sin soportes:
  1_suelo.stl              suelo con las 4 escotillas y el hueco de salida
  2_pared_union.stl        pared lateral trasera + placa de unión a la impresora
  3_pared_frontal.stl      pared lateral delantera con la ranura del tornillo
  4_tapa_extremo_alto.stl  tapa del extremo alto (lado impresora)
  5_pared_final.stl        pared final (vertical con la rampa instalada)
  6_tapas_escotilla_x4.stl tapas de las escotillas (las mismas de antes)
  montaje_vista_previa.stl todo montado, solo para revisar (NO imprimir)

Unión: cada clip es una lengüeta partida (flecha) que sale del canto de una pieza,
atraviesa una ranura de la pared y se engancha en un rebaje de su cara exterior,
quedando a ras (no sobresale nada por fuera).

Sistema de coordenadas del montaje = el de generar_rampa.py
    X a lo largo (0 = extremo bajo), Y ancho, Z altura (Z=0 cara inferior del suelo)

Uso:  py generar_piezas.py
"""
from pathlib import Path

import numpy as np
import manifold3d as m3

import generar_rampa as g

box, cbox, rot_y, save_stl = g.box, g.cbox, g.rot_y, g.save_stl

OUT = g.HERE / "piezas"

# ---------------------------------------------------------------- medidas del kit
L, H, ANG = g.LARGO, g.ALTO, g.ANGULO
YI0, YI1 = 1.0, 52.0          # canal interior (51 mm, igual que antes)
E_PARED = 2.0                 # paredes laterales: 1 mm -> 2 mm (hacia fuera) para alojar los clips
E_EXT   = 2.0                 # tapa alta y pared final
E_SUELO = g.E_SUELO           # 3.0
Z_BASE  = -2.5                # las paredes bajan 2.5 mm por debajo del suelo para cerrar sus ranuras
YA0, YA1 = YI0 - E_PARED, YI0          # pared de unión (trasera):  y -1..1
YB0, YB1 = YI1, YI1 + E_PARED          # pared frontal:              y 52..54

a  = np.radians(ANG)
sa, ca, ta = np.sin(a), np.cos(a), np.tan(a)
V_VERT = np.array([sa, 0.0, ca])       # vertical del mundo en el sistema de la rampa
N_FIN  = np.array([ca, 0.0, -sa])      # normal de la pared final hacia dentro

# ---------------------------------------------------------------- clip de flecha
CLIP_ANCHO   = 7.0     # ancho de la lengüeta
CLIP_RANURA  = 2.2     # corte central que la divide en dos patas elásticas
CLIP_PROF    = 10.0    # cuánto entra ese corte en la pieza (largo elástico)
CLIP_GANCHO  = 0.5     # saliente de cada gancho
CLIP_HOLG    = 0.15    # holgura de la ranura de la pared
CLIP_REBAJE  = 0.8     # profundidad del rebaje exterior donde se enganchan

# posiciones de los clips
CLIPS_SUELO_X  = [54.0, 112.5, 167.5, 222.5, 290.0, 330.0]   # entre escotillas, a ambos lados
CLIPS_TAPA_Z   = [10.0, 28.0]
CLIPS_FINAL_S  = [12.0, 32.0]          # medido a lo largo de la pared final desde Z=0


def frame(e, d, o):
    """Matriz 3x4: x_local->e (a lo largo del canto), y_local->d (hacia la pared),
    z_local->n (espesor). Origen o = centro del canto de la pieza."""
    e, d = np.asarray(e, float), np.asarray(d, float)
    n = np.cross(e, d)
    return np.column_stack([e, d, n, np.asarray(o, float)])


def clip(M, T, Tw):
    """Devuelve (lengüeta, corte_en_pieza, corte_en_pared) ya colocados con la matriz M.
    T = espesor de la pieza que lleva la lengüeta, Tw = espesor de la pared que la recibe."""
    W, s, b, c, Rd = CLIP_ANCHO, CLIP_RANURA, CLIP_GANCHO, CLIP_HOLG, CLIP_REBAJE
    lengueta = box(-W / 2, W / 2, -0.5, Tw - 0.05, -T / 2, T / 2)
    yc = Tw - Rd + 0.05                                 # cara de enganche, justo pasado el escalón
    for sx in (-1, 1):
        pts = []
        for (x, y) in ((W / 2 - 0.3, yc), (W / 2 + b, yc), (W / 2, Tw - 0.05), (W / 2 - 0.3, Tw - 0.05)):
            for z in (-T / 2, T / 2):
                pts.append([sx * x, y, z])
        lengueta = lengueta + m3.Manifold.hull_points(pts)
    corte_pieza = box(-s / 2, s / 2, -CLIP_PROF, Tw + 1, -T / 2 - 1, T / 2 + 1)
    hz = T / 2 + c
    corte_pared = (box(-(W / 2 + c), W / 2 + c, -1, Tw + 1, -hz, hz)
                   + box(-(W / 2 + b + c + 0.15), W / 2 + b + c + 0.15, Tw - Rd, Tw + 1, -hz, hz))
    return lengueta.transform(M), corte_pieza.transform(M), corte_pared.transform(M)


def lado_dentro_final(T=0.0):
    """Semiespacio por dentro del plano (exterior + T) de la pared final."""
    return rot_y(box(T, g.BIG, -g.BIG, g.BIG, -g.BIG, g.BIG), ANG)


def construir():
    zs = (0.0 + E_SUELO) / 2                    # centro del espesor del suelo
    lim_z = box(-g.BIG, g.BIG, -g.BIG, g.BIG, Z_BASE, H)

    # ---------------- piezas en bruto
    x_suelo0 = E_SUELO * ta + E_EXT / ca + g.SALIDA_LARGO     # empieza tras el hueco de salida
    suelo = box(x_suelo0, L - E_EXT, YI0, YI1, 0, E_SUELO)
    for cx in g.ESCOTILLAS:
        suelo = suelo - g.hueco_escotilla(cx, (YI0 + YI1) / 2)

    pared_a = box(-10, L, YA0, YA1, Z_BASE, H) ^ lado_dentro_final()
    pared_b = box(-10, L, YB0, YB1, Z_BASE, H) ^ lado_dentro_final()
    tapa_alta = box(L - E_EXT, L, YI0, YI1, Z_BASE, H)
    final = (rot_y(box(0, E_EXT, YI0, YI1, -50, H + 50), ANG)) ^ lim_z

    # ---------------- detalles de la pared de unión (igual que el diseño anterior)
    (d0, z0), (d1, z1), (d2, z2) = g.RECORTE
    pts = []
    for y in (YA0 - 1, YA1 + 0.01):
        pts += [[L - d0, y, z0], [L - d1, y, z1], [L - d2, y, z2]]
        for (da, za) in ((d0, z0), (d2, z2)):
            k = 5.0 / (za - z1)
            pts.append([L - (d1 + (da - d1) * (1 + k)), y, za + 5.0])
    pared_a = pared_a - m3.Manifold.hull_points(pts)
    # placa de unión: su espalda (y=-30.594 en el original) queda en el plano exterior y=-1
    placa = g.a_marco_rampa(g.UNION_STL, 29.594) ^ box(-g.BIG, g.BIG, -g.BIG, g.BIG, Z_BASE, g.BIG)
    pared_a = pared_a + placa
    firma = g.firma_original()
    if firma is not None:
        pared_a = pared_a + firma
    xh, zh = g.eje_tornillo()
    ra = g.AGUJERO[2]
    pared_a = pared_a - m3.Manifold.cylinder(10, ra, ra, 48).rotate([-90, 0, 0]).translate([xh, -5, zh])

    # ---------------- ranura del tornillo en la pared frontal (vertical con la rampa instalada)
    r = g.RANURA_TORN_ANCHO / 2
    cil = m3.Manifold.cylinder(E_PARED + 2, r, r, 48).rotate([-90, 0, 0])
    pared_b = pared_b - m3.Manifold.batch_hull([cil.translate([xh, YB0 - 1, zh]),
                                                cil.translate([xh + 60 * sa, YB0 - 1, zh + 60 * ca])])

    # ---------------- clips
    def aplicar(pieza, receptora, M, T, Tw):
        lg, cp, cw = clip(M, T, Tw)
        return (pieza + lg) - cp, receptora - cw

    for x in CLIPS_SUELO_X:
        suelo, pared_a = aplicar(suelo, pared_a, frame([-1, 0, 0], [0, -1, 0], [x, YI0, zs]), E_SUELO, E_PARED)
        suelo, pared_b = aplicar(suelo, pared_b, frame([1, 0, 0], [0, 1, 0], [x, YI1, zs]), E_SUELO, E_PARED)
    suelo, tapa_alta = aplicar(suelo, tapa_alta, frame([0, 1, 0], [1, 0, 0], [L - E_EXT, (YI0 + YI1) / 2, zs]),
                               E_SUELO, E_EXT)
    for z in CLIPS_TAPA_Z:
        xc = L - E_EXT / 2
        tapa_alta, pared_a = aplicar(tapa_alta, pared_a, frame([0, 0, 1], [0, -1, 0], [xc, YI0, z]), E_EXT, E_PARED)
        tapa_alta, pared_b = aplicar(tapa_alta, pared_b, frame([0, 0, 1], [0, 1, 0], [xc, YI1, z]), E_EXT, E_PARED)
    for s in CLIPS_FINAL_S:
        o = s * V_VERT + (E_EXT / 2) * N_FIN
        final, pared_a = aplicar(final, pared_a, frame(V_VERT, [0, -1, 0], o + [0, YI0, 0]), E_EXT, E_PARED)
        final, pared_b = aplicar(final, pared_b, frame(V_VERT, [0, 1, 0], o + [0, YI1, 0]), E_EXT, E_PARED)

    return {"1_suelo": suelo, "2_pared_union": pared_a, "3_pared_frontal": pared_b,
            "4_tapa_extremo_alto": tapa_alta, "5_pared_final": final}


# ---------------------------------------------------------------- piezas planas para imprimir
def aplanar(nombre, m):
    if nombre == "1_suelo":
        p = m                                            # cara inferior del suelo en la cama
    elif nombre == "2_pared_union":
        p = m.rotate([90, 0, 0])                         # espalda (contra la impresora) en la cama
    elif nombre == "3_pared_frontal":
        p = m.rotate([-90, 0, 0])                        # cara exterior en la cama
    elif nombre == "4_tapa_extremo_alto":
        p = m.rotate([0, -90, 0])
    elif nombre == "5_pared_final":
        p = m.rotate([0, 90 - ANG, 0])                   # su normal queda vertical
    bb = p.bounding_box()
    return p.translate([-bb[0], -bb[1], -bb[2]])


def cabe_en_cama(m, cama=(340, 320), margen=5):
    V = np.asarray(m.to_mesh().vert_properties)[:, :2]
    ok = []
    for th in np.arange(0, 90.01, 0.5):
        t = np.radians(th)
        P = V @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
        ext = P.max(0) - P.min(0)
        if ext[0] <= cama[0] - margen and ext[1] <= cama[1] - margen:
            ok.append(th)
    return ok


def comprobar(piezas, tapas):
    ok = True
    nombres = list(piezas)
    print("interferencias entre piezas montadas (deben ser 0):")
    todas = dict(piezas)
    for i, cx in enumerate(g.ESCOTILLAS):
        todas[f"tapa_esc_{i + 1}"] = tapas[i]
    ks = list(todas)
    peor = 0.0
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            v = (todas[ks[i]] ^ todas[ks[j]]).volume()
            if v > 1e-3:
                print(f"  ** {ks[i]} x {ks[j]}: {v:.3f} mm3")
            peor = max(peor, v)
    print(f"  mayor interferencia: {peor:.4f} mm3")
    ok &= peor < 1e-3
    for n in nombres:
        k = len(piezas[n].decompose())
        if k != 1:
            print(f"  ** {n} tiene {k} trozos sueltos")
            ok = False
    conj = None
    for m in todas.values():
        conj = m if conj is None else conj + m
    xh, zh = g.eje_tornillo()
    linea = m3.Manifold.cylinder(80, 0.9, 0.9, 32).rotate([-90, 0, 0]).translate([xh, -10, zh])
    paso = m3.Manifold.cylinder(80, 3.5, 3.5, 48).rotate([-90, 0, 0]).translate([xh, YI0 + 0.05, zh])
    v1, v2 = (conj ^ linea).volume(), (conj ^ paso).volume()
    print(f"eje del tornillo libre: choque {v1:.4f} mm3 | paso destornillador Ø7: choque {v2:.4f} mm3")
    ok &= v1 < 1e-3 and v2 < 1e-3
    bb = conj.bounding_box()
    print("montaje: Y %.2f..%.2f (espalda de la placa en Y=%.2f)  Z %.2f..%.2f" % (bb[1], bb[4], YA0, bb[2], bb[5]))
    ok &= abs(bb[1] - YA0) < 1e-3
    # retención de los clips: si una pieza intenta salirse 0.3 mm, sus ganchos chocan
    # con el escalón del rebaje de la pared (choque > 0 = el clip sujeta)
    pruebas = [("suelo hacia la pared frontal", "1_suelo", "2_pared_union", [0, 0.3, 0]),
               ("suelo hacia la pared de unión", "1_suelo", "3_pared_frontal", [0, -0.3, 0]),
               ("suelo hacia el extremo bajo", "1_suelo", "4_tapa_extremo_alto", [-0.3, 0, 0]),
               ("tapa alta hacia la pared frontal", "4_tapa_extremo_alto", "2_pared_union", [0, 0.3, 0]),
               ("pared final hacia la pared frontal", "5_pared_final", "2_pared_union", [0, 0.3, 0])]
    print("retención de los clips (choque al intentar salirse 0.3 mm, debe ser > 0):")
    for txt, p, w, dv in pruebas:
        v = (piezas[p].translate(dv) ^ piezas[w]).volume()
        print(f"  {txt:36s} {v:7.3f} mm3")
        ok &= v > 0.05
    return ok, conj


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    piezas = construir()
    yc = (YI0 + YI1) / 2
    tapas = [g.tapa(cx, yc) for cx in g.ESCOTILLAS]
    ok, conj = comprobar(piezas, tapas)
    print("comprobaciones:", "TODO OK" if ok else "*** HAY PROBLEMAS ***")
    print("\npiezas para imprimir (planas):")
    for nombre, m in piezas.items():
        p = aplanar(nombre, m)
        bb = p.bounding_box()
        ang = cabe_en_cama(p)
        if 0.0 in ang:
            cabe = "cabe recta"
        elif ang:
            giro = ang[len(ang) // 2]            # se guarda ya girada y centrada en la cama
            p = p.rotate([0, 0, giro])
            b2 = p.bounding_box()
            p = p.translate([170 - (b2[0] + b2[3]) / 2, 160 - (b2[1] + b2[4]) / 2, 0])
            cabe = f"guardada girada {giro:.0f}° (cabe entre {ang[0]:.0f}° y {ang[-1]:.0f}°)"
        else:
            cabe = "*** NO CABE EN LA CAMA ***"
        n = save_stl(p, OUT / f"{nombre}.stl", f"Rampa H2S - {nombre}")
        print(f"  {nombre:22s} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:5.1f} mm  "
              f"{p.volume()/1000:5.1f} cm3  {cabe}")
    # pieza de prueba: un trozo de suelo con un clip y el trozo de pared que lo recibe
    x0 = CLIPS_SUELO_X[0]
    t_suelo = piezas["1_suelo"] ^ box(x0 - 10, x0 + 10, -5, 20, -5, 10)
    t_pared = piezas["2_pared_union"] ^ box(x0 - 10, x0 + 10, -5, 5, Z_BASE, 12)
    t_pared = t_pared.rotate([90, 0, 0])
    bb = t_pared.bounding_box()
    t_pared = t_pared.translate([0, -bb[1] - 30, -bb[2]])
    prueba = t_suelo.translate([0, 0, 0]) + t_pared
    bb = prueba.bounding_box()
    save_stl(prueba.translate([-bb[0], -bb[1], -bb[2]]), OUT / "0_prueba_clip.stl", "Rampa H2S - prueba de clip")
    print(f"  {'0_prueba_clip':22s} {prueba.volume()/1000:5.1f} cm3  (imprime esto primero)")
    tp = g.tapas_para_imprimir(4)
    save_stl(tp, OUT / "6_tapas_escotilla_x4.stl", "Rampa H2S - tapas escotilla x4")
    print(f"  {'6_tapas_escotilla_x4':22s} {tp.volume()/1000:5.1f} cm3")
    save_stl(conj, OUT / "montaje_vista_previa.stl", "Rampa H2S - montaje (solo vista previa)")
    print("\nguardado en", OUT)
