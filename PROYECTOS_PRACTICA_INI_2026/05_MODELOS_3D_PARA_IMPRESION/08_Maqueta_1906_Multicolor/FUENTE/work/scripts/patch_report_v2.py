# Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
# Actualiza report.py al esquema v2 (rojo de capa completa).
s = open('scripts/report.py', encoding='utf-8').read()
a = s.index("red_max_raw = max(")
b = s.index("agree = [v['sliced_vs_intended']")
s = s[:a] + """lay_ok = [v.get('rojo_capas_coinciden') for v in sliced.values()]
fr_min = [v.get('rojo_fraccion_min_en_capa') for v in sliced.values() if v.get('rojo_fraccion_min_en_capa') is not None]
fr_mean = [v.get('rojo_fraccion_media_en_capa') for v in sliced.values() if v.get('rojo_fraccion_media_en_capa') is not None]
""" + s[b:]

a = s.index("A('| 7 |"); b = s.index("A('| 9 |")
s = s[:a] + """A('| 7 | Intervalos compartidos iguales entre piezas | %s: los 30 proyectos y los 30 objetos del ensamblaje llevan los mismos 3 rangos de altura con filamento F2 (17,4–18,4; 20,0–21,0; 23,8–24,8 mm), es decir, capas completas; ninguna pieza lleva rojo pintado | `resultados/bands_per_piece.json` |' % ok(g['E_franjas']['ok']))
A('| 8 | Las piezas bajas terminan donde corresponde, sin reajustar el patrón | %s: los rangos son absolutos (mm sobre la base común); en el laminado, cada pieza solo tiene las capas rojas que alcanza su altura real (fila 10) | `TABLAS/intervalos_por_pieza.csv` |' % ok(all(b['rangos_iguales_a_tabla'] for b in bands)))
""" + s[b:]

a = s.index("if sliced:\n    A('| 10 |"); b = s.index("A('| 11 |")
s = s[:a] + """if sliced:
    A('| 10 | Rojo horizontal de capa completa y espesor ≤ 1 mm (medida aclarada por ti) | %s: en las %d piezas laminadas, las capas con rojo son **exactamente** las de la tabla (5 capas de 0,2 mm = 1,0 mm por franja, ni una más ni una menos); en esas capas el rojo ocupa de media el %.1f %% de la longitud extruida (mínimo %.1f %%; el resto es azul o verde local en la superficie); fuera de las franjas no hay rojo | `resultados/deliver_valid_slice.json` |' % (
        ok(all(lay_ok)), len(sliced), 100 * np.mean(fr_mean), 100 * min(fr_min)))
else:
    A('| 10 | Rojo de capa completa ≤ 1 mm | Rangos de 1,0 mm: CUMPLE. Laminado: PENDIENTE | |')
""" + s[b:]

s = s.replace("re-guardaron con Bambu Studio CLI; 0 diferencias de pintura en %d triángulos pintados;",
              "re-guardaron con Bambu Studio CLI; los rangos de altura rojos se conservan en los 31 y hay 0 diferencias de pintura en %d triángulos pintados;")

a = s.index("A('- **Espesor del rojo laminado (10):**"); b = s.index("A('- **Vista laminada (12):**")
s = s[:a] + "A('- **Capas rojas (10):** comparación exacta de números de capa; capa k = [0,2(k−1), 0,2k] mm con el perfil provisional (primera capa 0,2 mm, capas de 0,2 mm).')\n" + s[b:]
s = s.replace("Las franjas muy finas en laderas empinadas ocupan menos que una celda vista desde arriba, lo que reduce la recuperación del rojo.')",
              "En laderas empinadas una franja de 1 mm ocupa en planta menos que una celda, por eso la recuperación del rojo vista desde arriba es menor que la de las zonas planas.')")

a = s.index("A('## Hallazgos relevantes"); b = s.index("A('## Comparación de cobertura")
s = s[:a] + """A('## Cambios y hallazgos\\n')
A('1. **Corrección del usuario (versión 2):** el rojo debe ser una **franja horizontal que abarque toda la capa**, como un corte de color (imagen de ejemplo del usuario). La versión 1 pintaba el rojo solo en zonas locales y quedó sustituida. Ahora el rojo se aplica con **modificadores de rango de altura** de Bambu Studio (filamento F2): colorea toda la sección de la pieza, incluido el interior, en esas alturas.')
A('2. **Alturas de las franjas:** se recalcularon para capa completa con toda la planta registrada. Son los máximos locales de la proporción de rojo por altura (ventana de 1 mm) que superan la media global (2,30 %): 17,4–18,4 mm (5,9 %), 20,0–21,0 mm (4,9 %) y 23,8–24,8 mm (2,9 %). Se descartó 13,8–14,8 mm (2,2 %, por debajo de la media): a esa altura hay grandes llanuras que la referencia muestra en crema.')
A('3. **Identificador de objeto en los rangos:** Bambu Studio lee `layer_config_ranges.xml` por índice de objeto (1, 2, …). Con el id del modelo, el laminador ignoraba los rangos. Se verificó laminando.')
A('4. **Crema dentro de la pintura = sin pintar:** si no, los subtriángulos crema pintados tapaban el rojo de la capa en la superficie. Corregido: en las capas de franja no se usa crema (fila 10).')
A('5. **Paredes verticales sin pintura local:** el verde se propagaba hacia el interior por las paredes de los encajes; esas paredes quedan sin pintura local (ocultas al ensamblar). Las franjas rojas sí aparecen en las paredes, porque son capa completa, y coinciden en altura con las de la pieza vecina.')
A('6. **Error propio corregido en la comprobación de reapertura:** el lector no emparejaba los objetos re-guardados por Bambu (`p:UUID` antes de `transform`). Se corrigió y se repitió la prueba.')
A('')
""" + s[b:]
s = s.replace("El rojo digital es menor porque las franjas se limitan a 1 mm de espesor.",
              "El rojo digital es el resultado de las franjas de capa completa: aparece en todas las laderas que cruzan esas alturas, también donde la maqueta original no tiene rojo.")
s = s.replace("""    A('| Pieza | Capas | Filamentos usados (g) | Rojo bruto máx. (mm) | Rojo corregido máx. (mm) | Coincidencia vista laminada |')""",
              """    A('| Pieza | Capas | Filamentos usados (g) | Capas rojas = tabla | Rojo mínimo en capa de franja | Coincidencia vista laminada |')""")
a = s.index("        A('| %s | %s | %s | %.2f | %.2f | %.2f %% |'")
b = s.index("A('\\n## Pruebas pendientes")
s = s[:a] + """        A('| %s | %s | %s | %s | %.1f %% | %.2f %% |' % (n.replace('piece_', ''), v['layers']['n_layers'], ', '.join('F%s: %s' % (k, x) for k, x in v['filaments_g'].items()),
                                                         ('sí: ' if v['rojo_capas_coinciden'] else 'NO: ') + str(v['rojo_capas_laminadas']), 100 * v['rojo_fraccion_min_en_capa'], 100 * v['sliced_vs_intended']['agree']))
""" + s[b:]
s = s.replace("Se recomienda imprimir primero una pieza pequeña con rojo y azul (por ejemplo c1_r4 o c3_r9) y revisar el espesor del rojo con calibre.",
              "Se recomienda imprimir primero una pieza (por ejemplo c3_r9) y medir con calibre el espesor de las franjas rojas.")
open('scripts/report.py', 'w', encoding='utf-8').write(s)
print('ok')
