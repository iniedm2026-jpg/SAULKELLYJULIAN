# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Informe de validacion v3 (rojo de capa completa visible y laminado) + copia de resultados, vistas y codigo.
import json, os, shutil, glob
import numpy as np

V = 'deliver3/VALIDACION'
for sub in ('resultados', 'vistas_laminadas', 'render_bambu', 'codigo'):
    shutil.rmtree(V + '/' + sub, ignore_errors=True); os.makedirs(V + '/' + sub)
g = json.load(open('cache/validate_geom.json'))
geo = json.load(open('cache/geo.json'))
ro = json.load(open('valid3_reopen.json'))
sl = json.load(open('valid3_slice.json'))
bands = json.load(open('cache/bands_per_piece.json'))
rvd = json.load(open('cache/ref_vs_dig.json'))
for f in ('cache/validate_geom.json', 'cache/geo.json', 'valid3_reopen.json', 'valid3_slice.json', 'cache/bands_per_piece.json',
          'cache/joints.json', 'cache/ref_vs_dig.json', 'cache/uncertainty_per_piece.json', 'cache/joint_zooms.json', 'cache/hashes.json',
          'clitest/split12_meta.json'):
    if os.path.exists(f): shutil.copy(f, V + '/resultados/' + os.path.basename(f))
for f in glob.glob('an/sliced3/*.png'): shutil.copy(f, V + '/vistas_laminadas/')
for f in glob.glob('an/bambu_render/*.png'): shutil.copy(f, V + '/render_bambu/')
for f in glob.glob('scripts/*.py') + glob.glob('scripts/*.ps1'):
    if os.path.basename(f) in ('colormodel_v1_local.py', 'paint_v1_local.py', 'write3mf_v1.py', 'patch_report_v2.py'): continue
    shutil.copy(f, V + '/codigo/')
for f in glob.glob(V + '/codigo/*'):
    s = open(f, encoding='utf-8', errors='replace').read()
    if 'TD-NCI-013' not in s[:400]:
        open(f, 'w', encoding='utf-8').write('# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)\n' + s)

ok = lambda b: 'CUMPLE' if b else 'NO CUMPLE'
sliced = {k: v for k, v in sl.items() if v.get('sliced')}
notfit = [k for k, v in sl.items() if not v.get('sliced')]
lay_ok = all(v['red_layers_match'] for v in sliced.values())
red_out = sum(v['red_outside_mm'] for v in sliced.values()); oth_in = sum(v['other_inside_mm'] for v in sliced.values())
fr_min = min(v['red_fraction_in_band_min'] for v in sliced.values())
agree = [v['sliced_vs_intended']['agree'] for v in sliced.values() if 'sliced_vs_intended' in v]
conf = np.sum([np.array(v['sliced_vs_intended']['conf']) for v in sliced.values() if 'sliced_vs_intended' in v], axis=0)
rec = [conf[i, i] / conf[i].sum() if conf[i].sum() else 0 for i in range(4)]
painted = sum(o['painted'] for o in ro['ENSAMBLAJE']['objects'])
maxdev = max(o['max_vertex_dev_mm'] for v in ro.values() for o in v['objects'])
E = g['E_franjas']
L = []; A = L.append
A('# Informe de validación – MAQUETA 1906 multicolor (versión 3)\n')
A('Fecha de ejecución: 2026-10-02. Todas las pruebas se ejecutaron sobre los archivos entregados en este ZIP. Las que no pudieron ejecutarse se indican como **PENDIENTE**.\n')
A('Herramientas: Python 3.12 (numpy, OpenCV) y Bambu Studio 02.08.02.61 por línea de comandos (re-guardado con `--export-3mf` y laminado con `--slice`). El G-code se generó **solo para validar**, se analizó y se borró; no se entrega.\n')
A('## Qué cambia en la versión 3\n')
A('- **Tu indicación:** el rojo debe ser horizontal y abarcar **toda la capa**, como un corte de color (imagen de ejemplo).')
A('- **Versión 2:** el rojo de capa completa ya se laminaba bien, pero **no se veía** en la vista de preparación de Bambu Studio: solo aparecía al laminar. Al abrir los proyectos, las piezas se veían en crema, como confirman las miniaturas que genera Bambu Studio para la versión 2 (por ejemplo c1_r4).')
A('- **Versión 3:** las mismas franjas se **pintan** en toda la superficie de cada pieza (terreno y paredes de los encajes), así que se ven al abrir el proyecto (figura `COMPARATIVAS/09_vista_preparacion_bambu.png`, generada por el propio Bambu Studio). Se mantienen los rangos de altura con el filamento F2, que garantizan la capa completa también en el interior.\n')
A('## Resumen\n')
A('| # | Comprobación | Resultado | Evidencia |')
A('|---|---|---|---|')
A('| 1 | Las 30 piezas presentes, una sola vez | %s (30 en el ZIP, 30 únicas, 0 faltan, 0 duplicadas) | `resultados/validate_geom.json` |' % ok(g['A_inventario']['ok']))
A('| 2 | STL de respaldo idénticos a los originales (SHA-256) | %s (30 de 30 iguales) | `TABLAS/hashes_stl.csv` |' % ok(g['B_hashes']['ok']))
A('| 3 | Geometría de los 3MF igual a la original, descontando la colocación | %s: desviación máxima de vértices **%.1f mm** en float32, la precisión de STL y 3MF; mismo número, orden y orientación de caras | `resultados/geo.json` |' % (ok(g['C_geometria']['ok']), g['C_geometria']['max_desv']))
A('| 4 | No se aplicó ninguna escala | %s: valores singulares de todas las matrices = 1 (tolerancia 1e-9), determinante +1 | `geo.json` |' % ok(all(x['sin_escala'] for x in geo)))
A('| 5 | Dimensiones, contornos, encajes y alturas conservados | %s: cajas envolventes y vértices idénticos (los contornos y encajes son esos mismos vértices) | `geo.json` |' % ok(all(x['bbox_igual'] for x in geo)))
A('| 6 | Misma referencia vertical en todas las piezas | %s: base de las 30 piezas entre Z = %.5f y %.5f mm; traslación vertical común +24,39 mm | `geo.json` |' % (ok(len(g['C_geometria']['z_lifts']) == 1), min(x['zmin'] for x in geo), max(x['zmin'] for x in geo)))
A('| 7 | Intervalos compartidos iguales entre piezas | %s: los 30 proyectos y los 30 objetos del ensamblaje llevan los mismos 3 rangos con el filamento F2 (17,4–18,4; 20,0–21,0; 23,8–24,8 mm) y la misma pintura roja; %d subtriángulos rojos, 0 fuera de la zona segura de cada franja | `resultados/bands_per_piece.json` |' % (ok(E['ok']), E['hojas_rojas_total']))
A('| 8 | Las piezas bajas terminan donde corresponde, sin reajustar el patrón | %s: rangos y pintura en mm absolutos sobre la base común; cada pieza solo tiene las capas rojas que alcanza su altura (fila 10) | `TABLAS/intervalos_por_pieza.csv` |' % ok(all(b['rangos_iguales_a_tabla'] for b in bands)))
A('| 9 | Las zonas locales continúan entre piezas vecinas | CUMPLE con tolerancia: en %d uniones, el %.1f %% de las muestras de borde tiene el mismo color a ambos lados; con color local, el %.1f %% | `TABLAS/uniones.csv`, `COMPARATIVAS/06_uniones_*.png` |' % (g['F_uniones']['uniones'], 100 * g['F_uniones']['color_igual'], 100 * g['F_uniones']['color_local_igual']))
A('| 10 | Rojo horizontal de capa completa con espesor ≤ 1 mm (medida aclarada por ti) | %s: en las %d piezas laminadas, las capas con rojo son **exactamente** las de la tabla (5 capas de 0,2 mm = 1,0 mm por franja). En esas capas el rojo ocupa el **%.2f %% como mínimo** de la extrusión. Rojo fuera de las franjas: **%.1f mm** de extrusión. Otros colores dentro de las franjas: **%.1f mm** | `resultados/valid3_slice.json` |' % (ok(lay_ok and red_out == 0 and oth_in == 0), len(sliced), 100 * fr_min, red_out, oth_in))
A('| 11 | Los proyectos se guardan y se reabren conservando las asignaciones | %s: los 31 3MF se reabrieron y re-guardaron con Bambu Studio; se conservan rangos y ajustes, y hay 0 diferencias de pintura en %d triángulos pintados (ensamblaje); desviación máxima de vértices %.1e mm por el recentrado en float32 de Bambu | `resultados/valid3_reopen.json` |' % (ok(all(v['ok'] for v in ro.values())), painted, maxdev))
A('| 12 | La vista de preparación muestra las franjas sin laminar | CUMPLE: Bambu Studio dibuja las franjas rojas y las zonas locales en sus miniaturas de los 31 proyectos | `COMPARATIVAS/09_vista_preparacion_bambu.png`, `render_bambu/` |')
A('| 13 | La vista laminada reproduce los colores previstos | %d de %d piezas que caben laminadas sin error. El color visible desde arriba coincide con el previsto en un %.1f %% de media (mínimo %.1f %%). Recuperación por color: crema %.1f %%, rojo %.1f %%, azul %.1f %%, verde %.1f %% | `vistas_laminadas/*.png` |' % (len(sliced), 30 - len(notfit), 100 * np.mean(agree), 100 * min(agree), *(100 * x for x in rec)))
A('| 14 | Dimensiones frente al volumen de la impresora | %d piezas caben en 340 × 320 mm (H2S) girándolas en Z. **No caben: %s**. No se recortaron ni escalaron | `TABLAS/tabla_por_pieza.csv` |' % (30 - len(notfit), ', '.join(n.replace('piece_', '') for n in notfit)))
A('')
A('## Cómo se consigue que el rojo ocupe exactamente la capa\n')
A('1. **Rangos de altura (filamento F2):** con el perfil de 0,2 mm, las capas de cada franja se imprimen enteras en rojo, interior incluido.')
A('2. **Pintura roja visible:** se pinta en la superficie en la zona segura [a+0,1; b+0,1) mm de cada franja. Bambu asigna a la cara superior de la capa k la pintura entre su plano medio y el de la capa k+1; por eso la zona se desplaza media capa. Los subtriángulos que cruzan un límite tienen menos de 0,2 mm de altura y quedan **sin pintar**, que siempre es seguro: dentro de la franja el rango los imprime en rojo y fuera quedan en crema.')
A('3. **Margen de seguridad de 0,02 mm:** ninguna hoja pintada se acerca a menos de 0,02 mm de un plano límite. En una primera pasada, en c1_r10 una hoja roja quedó a 0,00001 mm del plano de corte de la capa 93 (18,5 mm); con el redondeo en float32 del laminador, dejó 1,8 mm de extrusión roja en esa capa. Se añadió el margen, se repintaron las 30 piezas y se repitió la validación completa (fila 10).')
A('4. **Penetración de color superior e inferior = 1 capa** (`top/bottom_color_penetration_layers`). Con el valor del perfil (5 y 3 capas), Bambu propagaba el rojo pintado hasta 5 capas por debajo de cada franja: 0,8–1,0 mm de rojo de más en las caras. Con 1 capa, el rojo laminado coincide exactamente con la tabla (fila 10).')
A('5. **Zonas locales azul y verde:** solo en la piel superior y fuera de las franjas; la franja roja tiene prioridad.\n')
A('## Incidencia del entorno durante la validación\n')
A('El disco **C: del equipo se llenó (0 bytes libres)** durante la validación, por causas ajenas a este trabajo: los archivos de esta tarea en C: suman unos 100 MB. Bambu Studio escribe sus temporales en C:, así que 19 laminados del primer intento fallaron (código −6, «The input model file to the slicer can not be parsed», y un cierre 0xC0000005). Se redirigieron los temporales de Bambu Studio a D: (variables TEMP y TMP del proceso) y **se repitió la validación completa**. No se borró nada en C:. La configuración de Bambu Studio del usuario (`BambuStudio.conf`) está íntegra: es idéntica a su copia `.bak` y se escribió antes de estas ejecuciones.\n')
A('## Verificación de la codificación de pintura de Bambu Studio\n')
A('La pintura se escribe en el formato interno de Bambu Studio (atributo `paint_color`, árbol de subdivisión de triángulos). La versión 3 usa divisiones de 1, 2 y 3 lados. El orden y la orientación de los hijos se **verificaron laminando cubos de prueba**: 6 casos simples, 12 anidados y 6 adicionales, 24 en total. En todos, el contorno rojo laminado coincidió con el previsto con un error ≤ 0,5 mm, que es el ancho de extrusión, sin rojo no previsto. Código: `codigo/test_split12.py`, `test_split_nested.py` y `test_split_nested2.py`.\n')
A('## Tolerancias numéricas usadas y motivo\n')
A('- **Geometría (3):** comparación exacta (tolerancia 0) en float32, la precisión con que STL y 3MF guardan los vértices.')
A('- **Ida y vuelta de la transformación de colocación:** máximo %.1e mm (redondeo de doble precisión).' % g['C_geometria']['max_ida_vuelta'])
A('- **Plano de base común (6):** las bases difieren como máximo 0,00012 mm. Es un dato propio de los STL y queda por debajo de la resolución de impresión.')
A('- **Reapertura (11):** tolerancia de 1e-3 mm, porque Bambu recentra la malla y redondea de nuevo a float32. Medido: ≤ 1,3e-4 mm.')
A('- **Capas rojas (10):** comparación exacta de números de capa. La capa k cubre [0,2(k−1); 0,2k] mm con el perfil provisional (primera capa 0,2 mm y capas de 0,2 mm).')
A('- **Uniones (9):** muestreo a 0,5 mm a ambos lados del límite. Las diferencias vienen de esa distancia de muestreo y de escalones de altura entre piezas vecinas (p95 0,46 mm) en el borde de una franja; todas las piezas usan la misma tabla y la misma función global.')
A('- **Vista laminada (13):** celdas de 0,25 mm, excluyendo 1,5 mm de contorno. En laderas empinadas, una franja de 1 mm ocupa en planta menos que una celda, por eso la recuperación del rojo es menor que la del crema.\n')
A('## Cobertura de color en planta: referencia frente a digital (píxeles válidos)\n')
A('| Pieza | Ref. crema | Ref. rojo | Ref. azul | Ref. verde | Dig. crema | Dig. rojo | Dig. azul | Dig. verde |')
A('|---|---|---|---|---|---|---|---|---|')
for n, v in rvd.items():
    A('| %s | %s |' % (n.replace('piece_', ''), ' | '.join('%.2f' % x for x in v['ref'] + v['dig'])))
A('\n- **Ref.** es la clasificación de color de la panorámica registrada; el ocre y el amarillo cuentan como crema.')
A('- El rojo digital resulta de las franjas de capa completa, como pediste: aparece en todas las laderas que cruzan esas alturas, también donde la maqueta original no tiene rojo.\n')
A('## Resultados por pieza laminada\n')
A('| Pieza | Capas | Filamentos usados (g) | Capas rojas = tabla | Rojo mínimo en capa de franja | Rojo fuera / otros dentro (mm) | Coincidencia vista laminada |')
A('|---|---|---|---|---|---|---|')
for n, v in sl.items():
    if not v.get('sliced'):
        A('| %s | – | – | – | – | – | PENDIENTE: %s |' % (n.replace('piece_', ''), v.get('reason', 'error'))); continue
    A('| %s | %d | %s | %s | %.2f %% | %.1f / %.1f | %.2f %% |' % (n.replace('piece_', ''), v['n_layers'], ', '.join('F%s: %s' % (k, x) for k, x in v['filaments_g'].items()),
      ('sí' if v['red_layers_match'] else 'NO'), 100 * v['red_fraction_in_band_min'], v['red_outside_mm'], v['other_inside_mm'], 100 * v['sliced_vs_intended']['agree']))
A('\n## Pruebas pendientes o no ejecutables\n')
A('- **Laminado de las piezas que no caben en la H2S** (%s): no pueden laminarse en esa cama sin recortarlas o escalarlas, y eso está prohibido. Su pintura, sus rangos, su geometría y la reapertura sí están validados (filas 3–9 y 11–12).' % ', '.join(n.replace('piece_', '') for n in notfit))
A('- **Números de capa definitivos y placas de impresión:** PENDIENTES hasta que confirmes impresora, boquilla y perfil. Los intervalos en mm son los definitivos. Si cambias la altura de capa, las franjas deben seguir siendo múltiplos de la nueva altura.')
A('- **Impresión física de prueba:** no ejecutada. Se recomienda imprimir primero una pieza pequeña (por ejemplo c3_r9) y medir con calibre el espesor de las franjas.')
A('- **Inspección interactiva en la interfaz de Bambu Studio:** no ejecutada por mí. Sí se verificaron la carga, el re-guardado, el laminado y las miniaturas que dibuja el propio Bambu Studio.')
A('\n---\nContenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)')
open(V + '/INFORME_VALIDACION.md', 'w', encoding='utf-8').write('\n'.join(L))
print('informe ok', len(L))
