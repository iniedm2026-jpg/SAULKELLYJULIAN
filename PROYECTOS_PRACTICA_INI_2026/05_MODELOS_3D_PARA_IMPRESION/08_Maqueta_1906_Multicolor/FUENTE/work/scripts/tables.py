# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Tablas CSV: maestra de colores, por pieza, intervalos por pieza, transformaciones, hashes y uniones.
import sys, json, csv, pickle, os, re
import numpy as np
sys.path.insert(0, 'scripts')
from produce import names
from colormodel import RED_BANDS, Z0, PALETTE

OUT = 'deliver3/TABLAS'
os.makedirs(OUT, exist_ok=True)
LH1, LH = 0.2, 0.2   # perfil detectado (H2S 0.4, 0.20 mm Standard) - PROVISIONAL, sin confirmar por el usuario
PROV = 'PROVISIONAL (perfil H2S 0.4 / 0.20 mm detectado en Bambu Studio, sin confirmar)'


def layers(h0, h1):
    """capas cuyo plano medio cae en [h0,h1): capa k cubre [LH1+(k-2)LH, LH1+(k-1)LH]"""
    ks = [k for k in range(1, 400) if h0 <= (LH1 / 2 if k == 1 else LH1 + (k - 1.5) * LH) < h1]
    return (ks[0], ks[-1]) if ks else ('', '')


def w(name, rows, header):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f, delimiter=';')
        wr.writerow(header)
        for r in rows: wr.writerow(r)


EVID_RED = ('Panoramica 20260930_110318.jpg registrada sobre la malla: maximo local de la proporcion de rojo por altura en toda la planta (ventana de 1 mm); '
            'fotogramas de video f05-f16; fotos 20260930_110648.jpg y 20260930_110700.jpg')
EVID_BLUE = ('Panoramica registrada (pixeles azules) ajustada a los surcos reales de la malla (<=5 mm); '
             'fotogramas f01-f04 y f09-f16; foto 20260930_110700.jpg (Rio Chagres)')
EVID_GREEN = ('Foto 20260930_110642.jpg (estuario del Rio Grande / La Boca en verde); fotogramas f17-f18; '
              'parches verdes aislados de la panoramica')
master = [
    ['B0', 'Crema', 'F1', PALETTE[1][1], 0.0, 48.78, round(Z0, 2), round(48.78 + Z0, 2), 1, layers(0, 48.78)[1], 'General (color base de todas las piezas)',
     'Todas las fotografias (carton crema/ocre de la maqueta)', 'Ocre, amarillo y lineas oscuras de curvas de nivel se imprimen en crema (paleta de 4 colores)'],
]
for i, (a, b) in enumerate(RED_BANDS, 1):
    l0, l1 = layers(a, b)
    master.append(['R%d' % i, 'Rojo', 'F2', PALETTE[2][1], a, b, round(a + Z0, 3), round(b + Z0, 3), l0, l1,
                   'Franja horizontal de CAPA COMPLETA (toda la seccion de la pieza), espesor 1,0 mm: rango de altura con filamento F2 (laminado) + pintura roja visible en la vista de preparacion; prioridad sobre zonas locales',
                   EVID_RED, {1: 'Evidencia fuerte (2,6x la proporcion media de rojo)', 2: 'Evidencia fuerte (2,1x la media)', 3: 'Evidencia moderada (1,25x la media)'}.get(i, '')
                   + '; la malla procede de reconstruccion fotografica: alturas absolutas aproximadas'])
master.append(['A', 'Azul', 'F3', PALETTE[3][1], '', '', '', '', '', '', 'Zona local (rios, lagos, canal frances, bahia), piel superior, fuera de las franjas rojas', EVID_BLUE,
               'Rios dibujados en gris oscuro en la foto no siempre se detectan como azul; tramos ocultos por barras y reflejos'])
master.append(['V', 'Verde', 'F4', PALETTE[4][1], '', '', '', '', '', '', 'Zona local (estuario del Pacifico y parches verdes), piel superior, fuera de las franjas rojas', EVID_GREEN,
               'El verde de la panoramica es apagado (grisaceo); limite azul/verde del cauce en Y~395 mm (pieza r2) por evidencia de 110642 y video'])
w('tabla_maestra_colores.csv', master,
  ['id_intervalo', 'color', 'filamento', 'hex', 'h_inicial_mm_sobre_base', 'h_final_mm_sobre_base', 'Z_inicial_STL_mm', 'Z_final_STL_mm',
   'capa_inicial ' + PROV, 'capa_final ' + PROV, 'aplicacion', 'respaldo_referencia', 'incertidumbre'])

geo = {g['pieza']: g for g in json.load(open('cache/geo.json'))}
bands = {b['pieza']: b for b in json.load(open('cache/bands_per_piece.json'))}
unc = json.load(open('cache/uncertainty_per_piece.json'))
d = np.load('cache/leaves_all.npz'); st = d['state']
ib = np.load('cache/top_0.50.npz')['ib']; pid = np.load('cache/top_pid_0.50.npy')
S = np.load('cache/top_state_0.50.npy').astype(int)
FRAMES = {10: 'f01-f02', 9: 'f02-f04', 8: 'f04-f06', 7: 'f05-f08', 6: 'f08-f10', 5: 'f09-f11', 4: 'f11-f13', 3: 'f13-f15', 2: 'f15-f17', 1: 'f17-f18'}
PHOTOS = {1: '110642', 2: '110642', 4: '110648', 5: '110648; 110700', 6: '110648; 110700', 7: '110648'}
rows, irows, trows = [], [], []
for k, n in enumerate(names()):
    c = int(re.search(r'c(\d+)', n).group(1)); r = int(re.search(r'r(\d+)', n).group(1))
    rec = pickle.load(open('cache3/%s.pkl' % n, 'rb'))
    g = geo[n]; b = bands[n]
    V = rec['V']
    mn, mx = V.min(0), V.max(0)
    m = pid == k
    frac = {s: round(100 * float((S[m] == s).mean()), 2) for s in (1, 2, 3, 4)}
    locales = ', '.join(nm for s, nm in ((3, 'azul'), (4, 'verde')) if frac[s] > 0)
    u = unc[n]
    fotos = 'panoramica 110318' + ('; ' + '; '.join(x for x in PHOTOS.get(r, '').split('; ') if x) if r in PHOTOS else '')
    rows.append([n, 'c%d' % c, 'r%d' % r, round(mn[0], 3), round(mx[0], 3), round(mn[1], 3), round(mx[1], 3),
                 '0;0;24.39 (solo traslacion Z)', '0 grados (sin rotacion en ensamblaje)', round(Z0, 2), round(b['h_max_mm'], 3), round(mx[2], 3),
                 '%.3f x %.3f x %.3f' % tuple((mx - mn).tolist()), round(rec['rot'], 1), '%.1f x %.1f' % (rec['fit_w'], rec['fit_h']),
                 'si' if rec['margin'] >= 0 else 'NO (excede %.1f mm)' % -rec['margin'],
                 len(rec['F']), sum(1 for p in rec['paint'] if p), frac[1], frac[2], frac[3], frac[4],
                 ' '.join('R%d' % (i + 1) for i, ab in enumerate(RED_BANDS) if list(ab) in [list(x) for x in b['franjas_alcanzables']]) or '-',
                 ' '.join('R%d' % (i + 1) for i, ab in enumerate(RED_BANDS) if list(ab) in [list(x) for x in b['franjas_alcanzables']]) or '-',
                 locales or '-', fotos, 'video ' + FRAMES[r] + ' (aprox.)',
                 'barras %.1f%%; neblina %.1f%%; reflejo oscuro %.1f%%; registro debil %.1f%%' % (u['barras'], u['neblina_reflejo_claro'], u['reflejo_oscuro_observador'], u['registro_debil'])])
    for i, (a, bb) in enumerate(RED_BANDS, 1):
        reach = b['h_max_mm'] > a
        has = reach
        l0, l1 = layers(a, min(bb, b['h_max_mm'])) if reach else ('', '')
        irows.append([n, 'R%d' % i, 'Rojo', 'F2', a, bb, round(a + Z0, 3), round(bb + Z0, 3), l0, l1,
                      'si' if reach else 'no (la pieza termina antes: h_max %.2f mm)' % b['h_max_mm'], 'si' if has else 'no',
                      'capa completa (rango de altura)' + (' - truncada: la pieza termina a %.2f mm' % b['h_max_mm'] if reach and b['h_max_mm'] < bb else ''), EVID_RED])
    irows.append([n, 'B0', 'Crema', 'F1', 0.0, round(b['h_max_mm'], 3), round(Z0, 2), round(mx[2], 3), 1, layers(0, b['h_max_mm'])[1], 'si', 'si', 'general', 'todas'])
    for s, idn, nm, fl, ev in ((3, 'A', 'Azul', 'F3', EVID_BLUE), (4, 'V', 'Verde', 'F4', EVID_GREEN)):
        if frac[s] > 0:
            irows.append([n, idn, nm, fl, '', '', '', '', '', '', 'si', 'si (%.2f%% de la planta)' % frac[s], 'zona local', ev])
    M = rec['M']
    trows.append([n, 'traslacion (0, 0, 24.39); rotacion 0', round(rec['rot'], 3), round(M[0, 3], 4), round(M[1, 3], 4), round(M[2, 3], 4),
                  ' '.join('%.9g' % x for x in M[:3].ravel()), 'si' if rec['margin'] >= 0 else 'no'])
w('tabla_por_pieza.csv', rows,
  ['pieza', 'columna', 'fila', 'X_min_mm', 'X_max_mm', 'Y_min_mm', 'Y_max_mm', 'posicion_ensamblaje (transformacion)', 'orientacion_ensamblaje',
   'referencia_vertical_Z_base_mm', 'altura_max_sobre_base_mm', 'Z_max_STL_mm', 'dimensiones_mm', 'giro_en_cama_deg', 'huella_girada_mm',
   'cabe_en_H2S_340x320', 'caras', 'caras_pintadas', 'planta_crema_%', 'planta_rojo_%', 'planta_azul_%', 'planta_verde_%',
   'franjas_rojas_de_capa_completa_presentes', 'franjas_alcanzables_por_altura', 'zonas_locales', 'fotografias', 'fotogramas_video', 'incertidumbre_referencia_%_planta'])
w('intervalos_por_pieza.csv', irows,
  ['pieza', 'id_intervalo', 'color', 'filamento', 'h_inicial_mm', 'h_final_mm', 'Z_inicial_STL_mm', 'Z_final_STL_mm',
   'capa_inicial ' + PROV, 'capa_final ' + PROV, 'la_pieza_alcanza_el_intervalo', 'color_presente', 'aplicacion', 'respaldo'])
w('transformaciones.csv', trows,
  ['pieza', 'transformacion_ensamblaje', 'giro_Z_en_cama_deg', 'traslacion_cama_X', 'traslacion_cama_Y', 'traslacion_cama_Z',
   'matriz_3x4_cama (filas)', 'cabe_en_H2S'])
hs = json.load(open('cache/hashes.json'))
w('hashes_stl.csv', [[h['pieza'], h['bytes'], h['sha256_zip'], h['sha256_entregado'], 'si' if h['identico'] else 'NO'] for h in hs],
  ['pieza', 'bytes', 'sha256_en_ZIP_original', 'sha256_STL_ORIGINALES', 'identico'])
j = json.load(open('cache/joints.json'))
w('uniones.csv', [[x['union'], x['muestras'], x['color_igual'], x['muestras_con_color_local'], x['color_local_igual'], x['salto_altura_p50_mm'], x['salto_altura_p95_mm']] for x in j],
  ['union', 'muestras_borde_0.5mm', 'fraccion_color_igual', 'muestras_con_color_local', 'fraccion_color_local_igual', 'salto_altura_p50_mm', 'salto_altura_p95_mm'])
print('tablas ok', len(rows), len(irows))
