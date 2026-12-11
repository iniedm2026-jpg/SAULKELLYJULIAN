# -*- coding: utf-8 -*-
"""
propulsion.py - Dos unidades azimutales tipo tractor Schottel SRP 2020 FP (hélice de paso fijo D 2.80 m,
tobera Kort según la ficha del gemelo CERRO JEFE).

Jerarquía por banda (pivote en el eje vertical de giro, a la altura del eje de la hélice):
  Azimutal_<Banda>_Pivote (Empty, giro Z)
    ├─ Azimutal_<Banda>_Unidad  (columna, góndola, aletas y tobera)
    └─ Azimutal_<Banda>_Helice  (origen en el cubo; giro sobre su eje X local)
  Azimutal_<Banda>_Carcasa_Fija (brida de casco, no gira)
Número de palas (4), perfil de tobera y longitudes de góndola: inferencia (no documentados).
Hélice: D = 2.80 m exacto en la punta de pala (ficha oficial); palas tipo Ka (punta ancha) con secciones
helicoidales envueltas sobre el cilindro de cada radio.
"""
import bpy, math
from mathutils import Vector, Matrix
from . import params as P
from .geo import MB


def _foil(L, t, n=14):
    """Perfil simétrico tipo NACA (en planta) de longitud L y espesor t, centrado; puntos CCW."""
    up, lo = [], []
    for k in range(n + 1):
        x = (1 - math.cos(math.pi * k / n)) / 2
        yt = 5 * t * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        up.append((L / 2 - x * L, yt))
        lo.append((L / 2 - x * L, -yt))
    return up + lo[::-1][1:-1]


# Pala de hélice en tobera, tipo Kaplan (serie Ka): punta ancha y recta que sigue la tobera [ES: forma
# típica de la serie, la ficha solo da D y paso fijo]. Cuerda c/D y espesor máximo t/D según r/R.
KA_XR = (0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00)
KA_CD = (0.240, 0.270, 0.298, 0.322, 0.342, 0.356, 0.364, 0.366, 0.360)    # relación de áreas ~0.67
KA_TD = (0.040, 0.036, 0.032, 0.028, 0.024, 0.020, 0.016, 0.012, 0.008)


def _interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + (ys[i + 1] - ys[i]) * t
    return ys[-1]


CUBO_PERFIL = [(0.0, -0.32), (0.10, -0.318), (0.22, -0.30), (0.28, -0.25), (0.30, -0.18), (0.31, -0.10),
               (0.31, 0.15), (0.29, 0.22), (0.24, 0.28), (0.14, 0.325), (0.0, 0.34)]   # (r, x) del cubo


def _blade(mb, mat, ang0, r_root, R, D, pitch, n_r=26, m=18, skew_tip=math.radians(10.0), t_min=0.0):
    """Pala de hélice alrededor del eje X local, en coordenadas del cubo. ang0: posición angular de la pala.

    Las secciones son helicoidales de verdad: cada punto del perfil se envuelve sobre el cilindro de su
    radio (ángulo = arco / r), así que la punta (r = R) queda exactamente en el diámetro D, sin que la
    cuerda recta de la punta sobresalga. Perfil: espesor NACA de 4 cifras (borde de ataque redondeado) con
    curvatura parabólica; la cara (presión) casi plana y el dorso abombado. Malla cerrada (raíz y punta).
    t_min > 0 (solo impresión 3D): el espesor no baja de t_min; los bordes de ataque y de salida pasan a ser
    cantos redondeados de diámetro t_min."""
    # estaciones radiales concentradas en la raíz y en la punta
    rs = [r_root + (R - r_root) * (0.5 - 0.5 * math.cos(math.pi * k / n_r)) for k in range(n_r + 1)]
    # puntos de cuerda con espaciado coseno (u = 0 borde de ataque, u = 1 borde de salida)
    us = [0.5 - 0.5 * math.cos(math.pi * j / m) for j in range(m + 1)]
    loops = []
    for r in rs:
        xr = r / R
        c = _interp(KA_XR, KA_CD, xr) * D
        t = _interp(KA_XR, KA_TD, xr) * D
        # esquinas de la punta redondeadas: la cuerda se estrecha en el último 4 % del radio
        if xr > 0.96:
            c *= 1.0 - 0.25 * ((xr - 0.96) / 0.04) ** 2
        f = (0.022 - 0.012 * (xr - 0.2) / 0.8) * c              # curvatura máxima
        phi = math.atan2(pitch, 2 * math.pi * r)               # ángulo de paso
        a_mid = ang0 + skew_tip * ((r - r_root) / (R - r_root)) ** 2
        ct, sa = math.cos(phi), math.sin(phi)
        back, face = [], []
        for u in us:
            yt = 5 * (t / c) * (0.2969 * math.sqrt(u) - 0.1260 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3
                                - 0.1015 * u ** 4) * c
            if t_min > 0:
                h, e = t_min / 2, min(0.5, t_min / 2 / c)
                d = (e - u) * c if u < e else ((u - (1 - e)) * c if u > 1 - e else 0.0)
                yt = max(yt, math.sqrt(max(0.0, h * h - d * d)))
            yc = 4 * f * u * (1 - u)
            xi = (0.5 - u) * c          # sobre la cuerda, + hacia el borde de ataque
            for eta, lst in ((yc + yt, back), (yc - yt, face)):
                s_t = xi * ct - eta * sa      # arco tangencial (desarrollado)
                s_a = xi * sa + eta * ct      # desplazamiento axial
                th = a_mid + s_t / r
                lst.append((s_a, r * math.cos(th), r * math.sin(th)))
        # lazo cerrado: dorso del borde de ataque al de salida y cara de vuelta; el borde de ataque es un
        # único punto (espesor 0) y el de salida conserva su pequeño espesor NACA (~2 % de t)
        loop = back + face[-1:0:-1]
        loops.append(mb.vs(loop))
    mb.grid(loops, mat, close_u=True)
    # tapas: raíz (dentro del cubo) y punta (sobre el cilindro de radio R), como tira de cuadriláteros
    # dorso <-> cara (un polígono único de 37 lados sobre el cilindro daba manchas de sombreado)
    for L, flip in ((loops[0], True), (loops[-1], False)):
        dorso = [L[j] for j in range(m + 1)]
        cara = [L[0]] + [L[2 * m + 1 - j] for j in range(1, m + 1)]
        mb.grid([dorso, cara], mat, flip=flip)


def build(M, coll, hull_recess=None):
    pr = P.PROPULSORES
    objs = []
    R = P.D_HELICE / 2
    for side, banda in ((1, 'Babor'), (-1, 'Estribor')):
        pivot_loc = Vector((pr['x'], side * pr['y'], pr['z_eje']))
        piv = bpy.data.objects.new(f'Azimutal_{banda}_Pivote', None)
        piv.empty_display_type = 'ARROWS'
        piv.empty_display_size = 1.2
        piv.location = pivot_loc
        coll.objects.link(piv)
        objs.append(piv)
        # ---- unidad (coordenadas locales del pivote) ----
        mb = MB()
        z_hull = -2.95 - pr['z_eje']           # techo del alojamiento en el casco (local)
        # columna de gobierno (perfil hidrodinámico)
        foil = _foil(1.25, 0.42)
        mb.prism(foil, 0.25, z_hull + 0.05, 0)
        # brida giratoria superior
        mb.cyl((0, 0, z_hull - 0.12), (0, 0, z_hull + 0.02), 0.72, 0, segs=32)
        # góndola (torpedo) a lo largo de X local
        prof = [(0.0, 1.20), (0.18, 1.12), (0.32, 0.95), (0.42, 0.70), (0.47, 0.35), (0.48, 0.0),
                (0.46, -0.40), (0.40, -0.62), (0.34, -0.70)]
        Mx = Matrix.Rotation(math.radians(90), 4, 'Y')       # Z local de lathe -> X
        mb.lathe([(r, z) for (r, z) in reversed(prof)], 28, 0, Mx)
        # tobera Kort (perfil 19A aproximado) centrada en la hélice
        xh = pr['x_helice_local']
        Lt = pr['largo_tobera']
        ri, re = pr['r_tobera_int'], pr['r_tobera_ext']
        xs = [xh - 0.40 * Lt, xh - 0.25 * Lt, xh, xh + 0.30 * Lt, xh + 0.60 * Lt]
        # el lado de entrada (+x) es más grueso
        outer = [(re - 0.08, xs[0]), (re - 0.05, xs[1]), (re - 0.02, xs[2]), (re, xs[3]), (re - 0.03, xs[4])]
        inner = [(ri + 0.10, xs[4]), (ri + 0.02, xs[3]), (ri, xs[2]), (ri + 0.005, xs[1]), (ri + 0.03, xs[0])]
        tob = outer + inner
        tob.append(tob[0])
        rows = mb.lathe([(r, z) for (r, z) in tob], 48, 1, Mx)
        # aletas de unión tobera-góndola (arriba y abajo)
        for sgn in (1, -1):
            mb.box((xh + 0.1, 0, sgn * (0.48 + ri) / 2), (0.9, 0.08, ri - 0.45), 0)
        unidad = mb.to_object(f'Azimutal_{banda}_Unidad', [M['fondo'], M['fondo']], coll, smooth=40)
        unidad.parent = piv
        unidad.location = (0, 0, 0)
        objs.append(unidad)
        # ---- hélice (origen en el cubo, eje X local) ----
        mh = MB()
        mh.lathe(CUBO_PERFIL, 48, 0, Mx)
        pitch = 0.95 * P.D_HELICE
        for k in range(pr['n_palas']):
            # raíz a r = 0.27 m, dentro del cubo (r 0.30-0.31): unión limpia pala-cubo
            _blade(mh, 0, 2 * math.pi * k / pr['n_palas'] + 0.3, 0.27, R, P.D_HELICE, pitch)
        hel = mh.to_object(f'Azimutal_{banda}_Helice', [M['bronce']], coll, smooth=40)
        hel.parent = piv
        hel.location = (xh, 0, 0)
        objs.append(hel)
        # ---- carcasa fija en el casco ----
        mf = MB()
        mf.cyl((pr['x'], side * pr['y'], -2.97), (pr['x'], side * pr['y'], -2.80), 0.95, 0, segs=36)
        fija = mf.to_object(f'Azimutal_{banda}_Carcasa_Fija', [M['fondo']], coll, smooth=40)
        objs.append(fija)
    return objs


def hull_recess_z(x, y, z):
    """Alojamiento de los propulsores en el fondo: eleva el fondo a z -2.92 en un radio que permite el
    giro de 360° de la tobera (radio de barrido ~2.3 m)."""
    pr = P.PROPULSORES
    zr = -2.92
    if z >= zr:
        return z
    d = math.hypot(x - pr['x'], abs(y) - pr['y'])
    R0, R1 = 2.35, 3.0
    if d >= R1:
        return z
    t = 1.0 if d <= R0 else (R1 - d) / (R1 - R0)
    t = t * t * (3 - 2 * t)
    return z + (zr - z) * t
