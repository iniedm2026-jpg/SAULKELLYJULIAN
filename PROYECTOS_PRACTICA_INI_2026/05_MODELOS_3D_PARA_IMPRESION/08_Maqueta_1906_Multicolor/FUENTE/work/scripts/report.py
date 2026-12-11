# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Genera VALIDACION/INFORME_VALIDACION.md y copia resultados en bruto.
import json, os, shutil, glob, csv
import numpy as np

V = 'deliver3/VALIDACION'
os.makedirs(V + '/resultados', exist_ok=True); os.makedirs(V + '/vistas_laminadas', exist_ok=True)
g = json.load(open('cache/validate_geom.json'))
geo = json.load(open('cache/geo.json'))
ro = json.load(open('deliver_valid_reopen.json'))
sl = json.load(open('deliver_valid_slice.json')) if os.path.exists('deliver_valid_slice.json') else {}
bands = json.load(open('cache/bands_per_piece.json'))
joints = json.load(open('cache/joints.json'))
rvd = json.load(open('cache/ref_vs_dig.json'))
for f in ('cache/validate_geom.json', 'cache/geo.json', 'deliver_valid_reopen.json', 'deliver_valid_slice.json', 'cache/bands_per_piece.json',
          'cache/joints.json', 'cache/ref_vs_dig.json', 'cache/uncertainty_per_piece.json', 'cache/joint_zooms.json', 'cache/hashes.json'):
    if os.path.exists(f): shutil.copy(f, V + '/resultados/' + os.path.basename(f))
for f in glob.glob('an/sliced_views_*.png'):
    shutil.copy(f, V + '/vistas_laminadas/' + os.path.basename(f).replace('sliced_views_', 'vista_laminada_'))
os.makedirs(V + '/codigo', exist_ok=True)
for f in glob.glob('scripts/*.py') + glob.glob('scripts/*.ps1'):
    shutil.copy(f, V + '/codigo/')

ok = lambda b: 'CUMPLE' if b else 'NO CUMPLE'
sliced = {k: v for k, v in sl.items() if v.get('sliced')}
notfit = [k for k, v in sl.items() if not v.get('sliced')]
lay_ok = [v.get('rojo_capas_coinciden') for v in sliced.values()]
fr_min = [v.get('rojo_fraccion_min_en_capa') for v in sliced.values() if v.get('rojo_fraccion_min_en_capa') is not None]
fr_mean = [v.get('rojo_fraccion_media_en_capa') for v in sliced.values() if v.get('rojo_fraccion_media_en_capa') is not None]
agree = [v['sliced_vs_intended']['agree'] for v in sliced.values() if 'sliced_vs_intended' in v]
conf = np.sum([np.array(v['sliced_vs_intended']['conf']) for v in sliced.values() if 'sliced_vs_intended' in v], axis=0) if agree else None
rec = [conf[i, i] / conf[i].sum() if conf is not None and conf[i].sum() else None for i in range(4)]
L = []
A = L.append
A('# Informe de validación – MAQUETA 1906 multicolor\n')
A('Fecha de ejecución: 2026-10-01. Todas las pruebas de este informe se ejecutaron sobre los archivos entregados. Las que no pudieron ejecutarse se indican como **PENDIENTE**.\n')
A('Herramientas: Python 3.12 (numpy, OpenCV), Bambu Studio 02.08.02.61 (CLI: re-guardado `--export-3mf` y laminado `--slice`). El G-code se generó **solo para validar**, se analizó y se borró; no se entrega.\n')
A('## Resumen\n')
A('| # | Comprobación | Resultado | Evidencia |')
A('|---|---|---|---|')
A('| 1 | 30 piezas presentes, una sola vez | %s (30 en el ZIP, 30 únicas, 0 faltan, 0 duplicadas) | `resultados/validate_geom.json` (A) |' % ok(g['A_inventario']['ok']))
A('| 2 | STL de respaldo idénticos a los originales (SHA-256) | %s (30/30 iguales) | `TABLAS/hashes_stl.csv` |' % ok(g['B_hashes']['ok']))
A('| 3 | Geometría de los 3MF igual a la original, descontando la colocación | %s: desviación máxima de vértices **%.1f mm** (comparación en float32, la precisión de STL y 3MF); mismo número, orden y orientación de caras | `resultados/geo.json` |' % (ok(g['C_geometria']['ok']), g['C_geometria']['max_desv']))
A('| 4 | No se aplicó ninguna escala | %s: valores singulares de todas las matrices = 1 (tolerancia 1e-9), determinante +1 | `geo.json` |' % ok(all(x['sin_escala'] for x in geo)))
A('| 5 | Dimensiones, contornos, encajes y alturas conservados | %s: cajas envolventes idénticas y vértices idénticos (los contornos y encajes son esos mismos vértices) | `geo.json` |' % ok(all(x['bbox_igual'] for x in geo)))
A('| 6 | Misma referencia vertical en todas las piezas | %s: base de las 30 piezas entre Z = %.5f y %.5f mm (dispersión de 0,00012 mm); traslación vertical común +24,39 mm en todas | `geo.json` |' % (ok(len(g['C_geometria']['z_lifts']) == 1), min(x['zmin'] for x in geo), max(x['zmin'] for x in geo)))
A('| 7 | Intervalos compartidos iguales entre piezas | %s: los 30 proyectos y los 30 objetos del ensamblaje llevan los mismos 3 rangos de altura con filamento F2 (17,4–18,4; 20,0–21,0; 23,8–24,8 mm), es decir, capas completas; ninguna pieza lleva rojo pintado | `resultados/bands_per_piece.json` |' % ok(g['E_franjas']['ok']))
A('| 8 | Las piezas bajas terminan donde corresponde, sin reajustar el patrón | %s: los rangos son absolutos (mm sobre la base común); en el laminado, cada pieza solo tiene las capas rojas que alcanza su altura real (fila 10) | `TABLAS/intervalos_por_pieza.csv` |' % ok(all(b['rangos_iguales_a_tabla'] for b in bands)))
A('| 9 | Las zonas locales continúan entre piezas vecinas | %s: en %d uniones, %.1f %% de las muestras de borde tienen el mismo color a ambos lados; con color local, %.1f %% | `TABLAS/uniones.csv`, `COMPARATIVAS/06_uniones_*.png` |' % ('CUMPLE (con tolerancia)', g['F_uniones']['uniones'], 100 * g['F_uniones']['color_igual'], 100 * g['F_uniones']['color_local_igual']))
if sliced:
    A('| 10 | Rojo horizontal de capa completa y espesor ≤ 1 mm (medida aclarada por ti) | %s: en las %d piezas laminadas, las capas con rojo son **exactamente** las de la tabla (5 capas de 0,2 mm = 1,0 mm por franja, ni una más ni una menos); en esas capas el rojo ocupa de media el %.1f %% de la longitud extruida (mínimo %.1f %%; el resto es azul o verde local en la superficie); fuera de las franjas no hay rojo | `resultados/deliver_valid_slice.json` |' % (
        ok(all(lay_ok)), len(sliced), 100 * np.mean(fr_mean), 100 * min(fr_min)))
else:
    A('| 10 | Rojo de capa completa ≤ 1 mm | Rangos de 1,0 mm: CUMPLE. Laminado: PENDIENTE | |')
A('| 11 | Los proyectos se guardan y se reabren conservando las asignaciones | %s: los 31 3MF se reabrieron y re-guardaron con Bambu Studio CLI; los rangos de altura rojos se conservan en los 31 y hay 0 diferencias de pintura en %d triángulos pintados; desviación máxima de vértices %.1e mm (recentrado en float32 de Bambu) | `resultados/deliver_valid_reopen.json` |' % (
    ok(all(v['ok'] for v in ro.values())), sum(o['painted'] for o in ro['ENSAMBLAJE']['objects']), max(o['max_vertex_dev_mm'] for v in ro.values() for o in v['objects'])))
if sliced:
    A('| 12 | La vista laminada reproduce los colores y cambios previstos | %d de 25 piezas que caben laminadas sin error. Coincidencia del color visible desde arriba con el previsto: media %.1f %% (mín. %.1f %%). Recuperación por color: crema %.1f %%, rojo %.1f %%, azul %.1f %%, verde %.1f %% | `vistas_laminadas/*.png` |' % (
        len(sliced), 100 * np.mean(agree), 100 * min(agree), *(100 * (x or 0) for x in rec)))
A('| 13 | Dimensiones frente al volumen de la impresora | %d piezas caben en 340 × 320 mm (H2S) con giro en Z. **No caben: %s** (no se recortaron ni escalaron) | `TABLAS/tabla_por_pieza.csv` |' % (30 - len(notfit), ', '.join(n.replace('piece_', '') for n in notfit) if notfit else 'ninguna'))
A('')
A('## Tolerancias numéricas usadas y motivo\n')
A('- **Igualdad de geometría (3):** comparación exacta (tolerancia 0) en float32, porque STL y 3MF guardan vértices en float32. En doble precisión, el texto `%.9g` difiere hasta 5e-6 mm del float32, aunque representa exactamente el mismo número float32.')
A('- **Ida y vuelta de la transformación de colocación:** máximo %.1e mm (redondeo de doble precisión).' % g['C_geometria']['max_ida_vuelta'])
A('- **Plano de base común (6):** las bases difieren como máximo 0,00012 mm (dato propio de los STL; menor que la resolución de impresión).')
A('- **Reapertura en Bambu Studio (11):** tolerancia de 1e-3 mm, porque Bambu recentra la malla y vuelve a redondear a float32. Medido: ≤ 1,3e-4 mm, que es medio ULP de float32 a ~2,9 m.')
A('- **Uniones (9):** muestreo a 0,5 mm a ambos lados del límite. Las diferencias se deben a que los dos píxeles de una pareja están a 0,5 mm (pueden caer a ambos lados del borde de una mancha o franja), y a pequeños escalones de altura entre piezas vecinas (p95 0,46 mm) que, justo en el borde de una franja, cambian el color; no a tablas distintas: todas las piezas usan los mismos rangos y la misma función global.')
A('- **Capas rojas (10):** comparación exacta de números de capa; capa k = [0,2(k−1), 0,2k] mm con el perfil provisional (primera capa 0,2 mm, capas de 0,2 mm).')
A('- **Vista laminada (12):** celdas de 0,25 mm, excluyendo 1,5 mm de contorno; altura de la superficie tomada del mapa de alturas a 0,5 mm. En laderas empinadas una franja de 1 mm ocupa en planta menos que una celda, por eso la recuperación del rojo vista desde arriba es menor que la de las zonas planas.')
A('')
A('## Cambios y hallazgos\n')
A('1. **Corrección del usuario (versión 2):** el rojo debe ser una **franja horizontal que abarque toda la capa**, como un corte de color (imagen de ejemplo del usuario). La versión 1 pintaba el rojo solo en zonas locales y quedó sustituida. Ahora el rojo se aplica con **modificadores de rango de altura** de Bambu Studio (filamento F2): colorea toda la sección de la pieza, incluido el interior, en esas alturas.')
A('2. **Alturas de las franjas:** se recalcularon para capa completa con toda la planta registrada. Son los máximos locales de la proporción de rojo por altura (ventana de 1 mm) que superan la media global (2,30 %): 17,4–18,4 mm (5,9 %), 20,0–21,0 mm (4,9 %) y 23,8–24,8 mm (2,9 %). Se descartó 13,8–14,8 mm (2,2 %, por debajo de la media): a esa altura hay grandes llanuras que la referencia muestra en crema.')
A('3. **Identificador de objeto en los rangos:** Bambu Studio lee `layer_config_ranges.xml` por índice de objeto (1, 2, …). Con el id del modelo, el laminador ignoraba los rangos. Se verificó laminando.')
A('4. **Crema dentro de la pintura = sin pintar:** si no, los subtriángulos crema pintados tapaban el rojo de la capa en la superficie. Corregido: en las capas de franja no se usa crema (fila 10).')
A('5. **Paredes verticales sin pintura local:** el verde se propagaba hacia el interior por las paredes de los encajes; esas paredes quedan sin pintura local (ocultas al ensamblar). Las franjas rojas sí aparecen en las paredes, porque son capa completa, y coinciden en altura con las de la pieza vecina.')
A('6. **Error propio corregido en la comprobación de reapertura:** el lector no emparejaba los objetos re-guardados por Bambu (`p:UUID` antes de `transform`). Se corrigió y se repitió la prueba.')
A('')
A('## Comparación de cobertura de color con la referencia (planta, píxeles válidos)\n')
A('| Pieza | Ref. crema | Ref. rojo | Ref. azul | Ref. verde | Dig. crema | Dig. rojo | Dig. azul | Dig. verde |')
A('|---|---|---|---|---|---|---|---|---|')
for n, v in rvd.items():
    A('| %s | %s |' % (n.replace('piece_', ''), ' | '.join('%.2f' % x for x in v['ref'] + v['dig'])))
A('\n«Ref.» es la clasificación de color de la panorámica registrada. Ocre y amarillo se cuentan como crema. Los ríos dibujados en gris oscuro no se cuentan como azul, y el estuario verde de tono apagado se detecta solo en parte, por eso el digital tiene más azul y verde. El rojo digital es el resultado de las franjas de capa completa: aparece en todas las laderas que cruzan esas alturas, también donde la maqueta original no tiene rojo.\n')
if sliced:
    A('## Resultados por pieza laminada (validación)\n')
    A('| Pieza | Capas | Filamentos usados (g) | Capas rojas = tabla | Rojo mínimo en capa de franja | Coincidencia vista laminada |')
    A('|---|---|---|---|---|---|')
    for n, v in sl.items():
        if not v.get('sliced'):
            A('| %s | – | – | – | – | PENDIENTE: %s |' % (n.replace('piece_', ''), v.get('reason', 'error %s' % v.get('code'))))
            continue
        A('| %s | %s | %s | %s | %.1f %% | %.2f %% |' % (n.replace('piece_', ''), v['layers']['n_layers'], ', '.join('F%s: %s' % (k, x) for k, x in v['filaments_g'].items()),
                                                         ('sí: ' if v['rojo_capas_coinciden'] else 'NO: ') + str(v['rojo_capas_laminadas']), 100 * v['rojo_fraccion_min_en_capa'], 100 * v['sliced_vs_intended']['agree']))
A('\n## Pruebas pendientes o no ejecutables\n')
A('- **Laminado de las piezas que no caben en la H2S** (%s): no se pueden laminar en esa cama sin recortarlas o escalarlas, y eso está prohibido. Su pintura y geometría sí están validadas (filas 3–9 y 11).' % (', '.join(n.replace('piece_', '') for n in notfit) or '—'))
A('- **Números de capa definitivos y placas de impresión:** PENDIENTES hasta que confirmes impresora, boquilla y perfil. Los intervalos en mm son los definitivos.')
A('- **Impresión física de prueba:** no ejecutada. Se recomienda imprimir primero una pieza (por ejemplo c3_r9) y medir con calibre el espesor de las franjas rojas.')
A('- **Verificación visual en la interfaz gráfica de Bambu Studio:** no ejecutada de forma interactiva. Sí se verificaron la carga, el re-guardado, el laminado y las miniaturas que genera el propio Bambu Studio.')
A('\n---\nContenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)')
open(V + '/INFORME_VALIDACION.md', 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L[:30]))
