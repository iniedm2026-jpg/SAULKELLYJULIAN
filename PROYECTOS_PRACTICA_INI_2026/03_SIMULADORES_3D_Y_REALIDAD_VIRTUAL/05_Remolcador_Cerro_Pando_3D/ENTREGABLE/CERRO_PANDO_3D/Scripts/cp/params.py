# -*- coding: utf-8 -*-
"""
params.py - Parámetros del CERRO PANDO (1 unidad = 1 m).

Sistema del asset: origen en el centro de la eslora máxima (sobre defensas) y en el plano de flotación
de referencia (calado máximo); +X proa, -X popa, +Y babor, -Y estribor, +Z arriba.

Etiquetas de procedencia usadas en los comentarios:
  [OF]  dato oficial de la ficha ACP (Remolcadores-CerroPando.pdf, pág. 15/46)
  [PL]  medido en el plano de perfil oficial, calibrado (ver CALIBRACION)
  [FO]  estimado a partir de las fotografías 01-04 / foto oficial
  [GE]  plano y foto del gemelo CERRO JEFE (casco 724, mismo proyecto Armon; ficha ACP pág. 12/46)
  [ES]  estimación proporcional sin documentación directa (declarada en el informe)
"""

# ------------------------------------------------------------------------------------------
# Datos oficiales [OF] (no modificar)
# ------------------------------------------------------------------------------------------
OFICIAL = {
    'nombre': 'CERRO PANDO',
    'armador': 'Autoridad del Canal de Panamá',
    'tipo': 'Tractor (azimutal)',
    'clasificacion': 'Remolcador de puerto',
    'anio': 2013,
    'astillero': 'Astilleros Armon S. A., España',
    'casco_n': 723,
    'bandera': 'Panameña',
    'puerto_registro': 'Balboa, Panamá',
    'distintivo': 'HP-8132',
    'eslora_maxima_m': 28.90,
    'manga_m': 13.50,
    'calado_maximo_m': 6.18,
    'puntal_m': 5.17,
    'desplazamiento_t': 805,
    'tiro_t': 82,
    'velocidad_kn': 12,
    'motores': '2 x GE 8L250, 2 x 2330 kW @ 1050 rpm (6250 HP)',
    'propulsion': '2 x Schottel SRP 2020 FP, azimutal tractor, hélice de paso fijo D = 2.80 m',
    'chigres_popa': '2 x Ibercisa MR-H/5/150-80/1 (hidráulicos)',
    'cabestrante_proa': 'Ibercisa C-H/20/6-15, tambor D = 0.45 m',
    'monitor_ci': 'Jason Engineering FM200HJF-V-C-02; bomba 1200 m3/h @ 1830 rpm',
}

ESLORA = 28.90
MANGA = 13.50
CALADO = 6.18
PUNTAL = 5.17
D_HELICE = 2.80
D_TAMBOR_CABESTRANTE = 0.45

# ------------------------------------------------------------------------------------------
# Calibración de planos
# ------------------------------------------------------------------------------------------
CALIBRACION = {
    # Plano oficial del CERRO PANDO (628 x 338 px). Horizontal: cuadernas cada 500 mm (0..50) y extremos
    # de defensas (x = 49..569 px = 28.90 m) -> 17.99 px/m. Vertical: flotación (y = 214.5) a canto bajo
    # patín (y = 306) = 6.18 m -> 14.81 px/m. El ráster está comprimido verticalmente (factor 0.823);
    # lo confirman la elipse del tambor del chigre (0.825), el puntal y el plano isótropo del gemelo.
    'CP': {'px_m_x': 17.99, 'px_m_z': 14.81, 'x_mid': 309.0, 'y_wl': 214.5},
    # Plano del gemelo CERRO JEFE (1075 x 679 px, mismo dibujo; isótropo): 852 px = 28.90 m.
    # Comprobación: línea base -> patín 86 px = 2.92 m (cota "2940"); flotación -> patín 182 px = 6.17 m.
    'CJ': {'px_m': 29.48, 'x_mid': 513.0, 'y_wl': 428.0},
}

# ------------------------------------------------------------------------------------------
# Alturas de referencia
# ------------------------------------------------------------------------------------------
Z_FONDO = -CALADO              # [OF][PL] canto bajo de skeg y patín de propulsores = -6.18
Z_BASE = Z_FONDO + 2.94        # [PL] línea base: cota "2940" sobre el canto bajo del patín -> -3.24
Z_CUBIERTA_MED = Z_BASE + PUNTAL   # [OF] puntal 5.17 desde línea base -> cubierta en costado a media eslora
Z_PINTURA = 0.15               # [FO] línea de pintura roja (franja roja visible sobre el agua)

# ------------------------------------------------------------------------------------------
# Casco [PL][FO][ES]
# ------------------------------------------------------------------------------------------
X_POPA = -14.00                # extremo del casco en popa (sin defensas); se recalibra al construir
X_PROA = 14.03                 # extremo del casco en proa (canto de roda en cubierta); se recalibra
X_MANGA_MAX = -0.5             # sección de manga máxima [ES]
B_MAX = 6.32                   # semimanga de casco (sin defensas); se recalibra para manga 13.50 [OF]
N_PLANTA_POPA = 3.2            # exponente de superelipse en planta, popa ancha y redondeada [FO foto 01]
N_PLANTA_PROA = 2.6            # proa más afinada [FO foto 01]
ESTRECH_FLOT = 0.06            # el casco es algo más estrecho en la flotación que en la regala [ES]

# Perfil de crujía (roda / quilla / espejo) medido en el plano [PL] (x, z)
PERFIL_PROA_OFF = [  # desplazamientos respecto a X_PROA por encima del codillo de la roda
    (0.00, 3.10), (-0.07, 2.60), (-0.20, 2.10), (-0.42, 1.40), (-0.71, 0.70), (-1.03, 0.00),
    (-1.31, -0.55), (-1.58, -1.05)]
PERFIL_PROA_PIE = [(12.15, -1.65), (11.6, -2.20), (10.8, -2.55), (9.8, -2.82), (8.5, -3.05),
                   (7.0, -3.18), (5.6, -3.24)]
PERFIL_POPA_OFF = [  # respecto a X_POPA: espejo lanzado (codillo inferior a -1.0)
    (0.00, 1.00), (0.35, 0.00), (0.70, -1.00)]
PERFIL_POPA_PIE = [(-12.6, -1.55), (-11.5, -2.10), (-10.0, -2.55), (-8.5, -2.85), (-7.0, -3.08),
                   (-5.8, -3.20), (-5.0, -3.24)]

# Arrufo de la cubierta principal en el costado (x, z) [PL][ES] (puntal 5.17 a media eslora)
ARRUFO = [(-14.05, 2.12), (-10.0, 2.03), (-6.0, 1.97), (-2.0, 1.93), (2.0, 1.93), (5.0, 1.97),
          (8.0, 2.18), (10.5, 2.48), (12.5, 2.80), (14.10, 3.10)]
BOMBEO = 0.10                  # bombeo de la cubierta en crujía [ES]

# Borda (amurada): altura de la regala (x, z) [PL][FO]
REGALA = [(-14.05, 3.62), (-11.0, 3.60), (-7.6, 3.45), (-7.15, 3.40), (-6.95, 2.66), (-4.45, 2.66),
          (-4.05, 3.04), (0.0, 3.08), (4.5, 3.22), (7.0, 3.55), (9.0, 3.95), (11.0, 4.22), (12.7, 4.30),
          (13.45, 4.02), (14.10, 3.48)]
REGALA_SUAVIZADO = 0.35
T_AMURADA = 0.16               # espesor visual de la amurada [ES]
RETRANQUEO_POPA = 0.30         # la amurada de popa se retranquea por encima de cubierta (paquete de defensas)

# Sección transversal: exponente de superelipse (bilge) a lo largo de la eslora [ES][PL]
N_SECCION = [(-14.0, 2.4), (-11.0, 3.0), (-6.0, 4.2), (3.0, 4.2), (8.0, 3.0), (11.5, 2.1), (14.1, 1.8)]

# Quillas de balance [PL]: banda oscura en el plano a z ~ -2.0 entre x -6.0 y +4.9
QUILLA_BALANCE = {'x0': -6.0, 'x1': 4.9, 'z': -2.05, 'alto': 0.35}

# Skeg de popa [PL] (polígono en XZ, línea de crujía) y espesor [ES]
SKEG = {'pts': [(-13.25, -0.95), (-10.95, Z_FONDO), (-7.00, Z_FONDO), (-6.55, -3.20), (-7.0, -3.06),
                (-9.0, -2.72), (-11.0, -2.20), (-12.6, -1.52)], 'espesor': 0.42}

# Patín (bastidor de protección de los propulsores) [PL]; posición transversal en crujía [ES]
PATIN = {'pata_popa': ((2.0, -3.15), (2.85, Z_FONDO)), 'pata_proa': ((6.3, -3.15), (5.4, Z_FONDO)),
         'espesor': 0.30, 'ancho': 0.36}

# ------------------------------------------------------------------------------------------
# Defensas [PL][FO]
#   Dos hileras laterales (D ~0.45 m) que rodean todo el casco siguiendo el arrufo; una tercera corta en
#   la nariz de proa; en popa, paquete de dos rollos gruesos (D 0.75 / 0.85 m) más una hilera intermedia.
# ------------------------------------------------------------------------------------------
DEF_X = [-14.2, -12.0, -8.0, -5.0, 0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 13.0, 14.2]
DEF_SUP_Z = [1.80, 1.76, 1.68, 1.64, 1.70, 1.82, 1.95, 2.10, 2.32, 2.56, 2.85, 3.00, 3.16]
DEF_INF_Z = [0.92, 0.92, 0.95, 0.86, 0.92, 1.03, 1.15, 1.35, 1.52, 1.77, 2.05, 2.20, 2.40]
R_DEF_LAT = 0.225
DEF_POPA = [  # rollos del paquete de popa: radio, z en popa, z en el extremo de proa, x final
    {'nombre': 'Defensa_Popa_Rollo_Superior', 'r': 0.38, 'z_popa': 3.22, 'z_fin': 2.98, 'x_fin': -7.15},
    {'nombre': 'Defensa_Popa_Rollo_Inferior', 'r': 0.42, 'z_popa': 2.44, 'z_fin': 2.25, 'x_fin': -7.35},
    {'nombre': 'Defensa_Popa_Hilera_Media', 'r': 0.21, 'z_popa': 1.36, 'z_fin': 1.30, 'x_fin': -9.2},
]
DEF_PROA_3 = {'r': 0.21, 'z': 1.80, 'x_ini': 12.2}

# ------------------------------------------------------------------------------------------
# Superestructura [PL][FO][GE]
# ------------------------------------------------------------------------------------------
CASETA = {'x_popa': -3.00, 'x_proa': 8.20, 'semi': 4.20, 'z_techo': 5.00, 'chaflan': 0.50,
          'proa_semi': 3.75, 'x_ahusado': 7.55}
CASETA_PROA_BAJA = {'x0': 8.20, 'x1': 9.45, 'semi': 2.55, 'z_techo': 4.35}
PEDESTAL = {'x0': -0.40, 'x1': 3.85, 'semi': 2.05, 'z0': 5.00, 'z1': 6.20}
PUENTE = {   # anillos del puente panorámico (plano XZ del perfil oficial; Y estimada de fotos 01-03)
    'base': {'z': 6.20, 'x0': -0.60, 'x1': 4.05, 'semi': 2.25, 'cx': 0.45, 'cy': 0.70},
    'ancho': {'z': 8.85, 'x0': -1.20, 'x1': 4.95, 'semi': 2.85, 'cx': 0.65, 'cy': 0.90},
    'techo': {'z': 9.55, 'x0': -0.55, 'x1': 4.30, 'semi': 2.25, 'cx': 0.45, 'cy': 0.65},
    'z_vent0': 6.82, 'z_vent1': 8.72,
}
CASING = {'x0': 4.60, 'x1': 6.30, 'x0_top': 4.95, 'x1_top': 6.15, 'z0': 4.35, 'z1': 6.40,
          'y_in': 2.95, 'y_out': 4.25}
CHIMENEA = {   # [FO] forma: galería de pruebas de mar de Armon (2013, 8 fotos), fotos 01-06.
    # Alturas [OF]: ajustadas a la foto oficial de la ficha ACP 2026 con cámara calibrada (13 puntos de control,
    # error medio 7.8 px ~ 0.26 m): óvalo negro de la boca entre z 10.53 y 11.89 m. Proporciones vertical /
    # inclinado / remate (22/54/24 %) de la foto 06 de proa. Antes la boca quedaba ~1 m más alta.
    'x': 5.55, 'y': 3.45, 'z0': 6.40, 'r': 0.33, 'codo_r': 0.18,
    'z_codo1': 7.45,          # fin del tramo vertical (bronce)
    'incl_deg': 45.0,         # tramo inclinado hacia crujía (segundo codo a ~10.10 m)
    'y_codo2': 0.80,          # distancia a crujía del segundo codo (los tubos no se cruzan)
    'remate_deg': 30.0,       # remate abierto hacia fuera, respecto a la vertical
    'remate_largo': 1.33,     # longitud del remate hasta el centro de la boca (boca a ~11.25 m)
    'boca_elev_deg': 0.0,     # corte vertical: la boca mira hacia fuera (óvalo negro de 2 D = 1.32 m)
    'z_tirante': 9.55,        # tirante horizontal al techo del puente
    'r_aux': 0.085, 'off_aux': (0.36, 0.25), 'z_aux_top': 10.2}   # auxiliar: tope ~10.4 m (foto ACP 2026)
TECHO_PUENTE = {'z': 9.55, 'mastil_x': 2.35, 'mastil_top': 13.55, 'verga_z': 10.45}

# ------------------------------------------------------------------------------------------
# Equipos [OF][PL][FO]
# ------------------------------------------------------------------------------------------
CHIGRES = {'x': -5.45, 'y': 1.85, 'eje_z_sobre_cubierta': 1.22, 'r_brida': 0.95, 'r_tambor': 0.42,
           'largo_tambor': 1.05}
CABESTRANTE = {'x': 11.85, 'y': 0.0}
PROPULSORES = {'x': 4.10, 'y': 2.85, 'z_eje': -4.62, 'r_tobera_ext': 1.56, 'r_tobera_int': 1.44,
               'largo_tobera': 1.40, 'n_palas': 4, 'x_helice_local': -0.95}

# ------------------------------------------------------------------------------------------
# Emblema ACP trazado de la foto del costado del gemelo (contorno blanco), coordenadas normalizadas
# ------------------------------------------------------------------------------------------
EMBLEMA_ACP = None  # se carga de emblema_acp.json (junto a este archivo)

# ------------------------------------------------------------------------------------------
# Colores PBR (lineales aproximados) [FO]
# ------------------------------------------------------------------------------------------
COLORES = {
    'azul_casco': (0.012, 0.022, 0.065),
    'rojo_fondo': (0.22, 0.025, 0.02),
    'caucho': (0.018, 0.018, 0.019),
    'blanco': (0.80, 0.81, 0.80),
    'gris_cubierta': (0.30, 0.32, 0.31),
    'gris_equipo': (0.36, 0.38, 0.39),
    'rojo_ci': (0.55, 0.03, 0.02),
    'amarillo': (0.80, 0.55, 0.02),
    'vidrio': (0.07, 0.095, 0.09),
    'negro': (0.012, 0.012, 0.012),
    'cabo_verde': (0.20, 0.42, 0.10),
    'marron_rotulo': (0.10, 0.035, 0.02),
}
