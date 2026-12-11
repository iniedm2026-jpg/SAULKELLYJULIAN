# Informe de validación – MAQUETA 1906 multicolor (versión 3)

Fecha de ejecución: 2026-10-02. Todas las pruebas se ejecutaron sobre los archivos entregados en este ZIP. Las que no pudieron ejecutarse se indican como **PENDIENTE**.

Herramientas: Python 3.12 (numpy, OpenCV) y Bambu Studio 02.08.02.61 por línea de comandos (re-guardado con `--export-3mf` y laminado con `--slice`). El G-code se generó **solo para validar**, se analizó y se borró; no se entrega.

## Qué cambia en la versión 3

- **Tu indicación:** el rojo debe ser horizontal y abarcar **toda la capa**, como un corte de color (imagen de ejemplo).
- **Versión 2:** el rojo de capa completa ya se laminaba bien, pero **no se veía** en la vista de preparación de Bambu Studio: solo aparecía al laminar. Al abrir los proyectos, las piezas se veían en crema, como confirman las miniaturas que genera Bambu Studio para la versión 2 (por ejemplo c1_r4).
- **Versión 3:** las mismas franjas se **pintan** en toda la superficie de cada pieza (terreno y paredes de los encajes), así que se ven al abrir el proyecto (figura `COMPARATIVAS/09_vista_preparacion_bambu.png`, generada por el propio Bambu Studio). Se mantienen los rangos de altura con el filamento F2, que garantizan la capa completa también en el interior.

## Resumen

| # | Comprobación | Resultado | Evidencia |
|---|---|---|---|
| 1 | Las 30 piezas presentes, una sola vez | CUMPLE (30 en el ZIP, 30 únicas, 0 faltan, 0 duplicadas) | `resultados/validate_geom.json` |
| 2 | STL de respaldo idénticos a los originales (SHA-256) | CUMPLE (30 de 30 iguales) | `TABLAS/hashes_stl.csv` |
| 3 | Geometría de los 3MF igual a la original, descontando la colocación | CUMPLE: desviación máxima de vértices **0.0 mm** en float32, la precisión de STL y 3MF; mismo número, orden y orientación de caras | `resultados/geo.json` |
| 4 | No se aplicó ninguna escala | CUMPLE: valores singulares de todas las matrices = 1 (tolerancia 1e-9), determinante +1 | `geo.json` |
| 5 | Dimensiones, contornos, encajes y alturas conservados | CUMPLE: cajas envolventes y vértices idénticos (los contornos y encajes son esos mismos vértices) | `geo.json` |
| 6 | Misma referencia vertical en todas las piezas | CUMPLE: base de las 30 piezas entre Z = -24.38985 y -24.38973 mm; traslación vertical común +24,39 mm | `geo.json` |
| 7 | Intervalos compartidos iguales entre piezas | CUMPLE: los 30 proyectos y los 30 objetos del ensamblaje llevan los mismos 3 rangos con el filamento F2 (17,4–18,4; 20,0–21,0; 23,8–24,8 mm) y la misma pintura roja; 2916123 subtriángulos rojos, 0 fuera de la zona segura de cada franja | `resultados/bands_per_piece.json` |
| 8 | Las piezas bajas terminan donde corresponde, sin reajustar el patrón | CUMPLE: rangos y pintura en mm absolutos sobre la base común; cada pieza solo tiene las capas rojas que alcanza su altura (fila 10) | `TABLAS/intervalos_por_pieza.csv` |
| 9 | Las zonas locales continúan entre piezas vecinas | CUMPLE con tolerancia: en 47 uniones, el 96.5 % de las muestras de borde tiene el mismo color a ambos lados; con color local, el 81.8 % | `TABLAS/uniones.csv`, `COMPARATIVAS/06_uniones_*.png` |
| 10 | Rojo horizontal de capa completa con espesor ≤ 1 mm (medida aclarada por ti) | CUMPLE: en las 25 piezas laminadas, las capas con rojo son **exactamente** las de la tabla (5 capas de 0,2 mm = 1,0 mm por franja). En esas capas el rojo ocupa el **100.00 % como mínimo** de la extrusión. Rojo fuera de las franjas: **0.0 mm** de extrusión. Otros colores dentro de las franjas: **0.0 mm** | `resultados/valid3_slice.json` |
| 11 | Los proyectos se guardan y se reabren conservando las asignaciones | CUMPLE: los 31 3MF se reabrieron y re-guardaron con Bambu Studio; se conservan rangos y ajustes, y hay 0 diferencias de pintura en 269075 triángulos pintados (ensamblaje); desviación máxima de vértices 1.3e-04 mm por el recentrado en float32 de Bambu | `resultados/valid3_reopen.json` |
| 12 | La vista de preparación muestra las franjas sin laminar | CUMPLE: Bambu Studio dibuja las franjas rojas y las zonas locales en sus miniaturas de los 31 proyectos | `COMPARATIVAS/09_vista_preparacion_bambu.png`, `render_bambu/` |
| 13 | La vista laminada reproduce los colores previstos | 25 de 25 piezas que caben laminadas sin error. El color visible desde arriba coincide con el previsto en un 94.2 % de media (mínimo 89.8 %). Recuperación por color: crema 97.2 %, rojo 81.9 %, azul 60.6 %, verde 65.3 % | `vistas_laminadas/*.png` |
| 14 | Dimensiones frente al volumen de la impresora | 25 piezas caben en 340 × 320 mm (H2S) girándolas en Z. **No caben: c1_r5, c2_r3, c2_r9, c3_r2, c3_r7**. No se recortaron ni escalaron | `TABLAS/tabla_por_pieza.csv` |

## Cómo se consigue que el rojo ocupe exactamente la capa

1. **Rangos de altura (filamento F2):** con el perfil de 0,2 mm, las capas de cada franja se imprimen enteras en rojo, interior incluido.
2. **Pintura roja visible:** se pinta en la superficie en la zona segura [a+0,1; b+0,1) mm de cada franja. Bambu asigna a la cara superior de la capa k la pintura entre su plano medio y el de la capa k+1; por eso la zona se desplaza media capa. Los subtriángulos que cruzan un límite tienen menos de 0,2 mm de altura y quedan **sin pintar**, que siempre es seguro: dentro de la franja el rango los imprime en rojo y fuera quedan en crema.
3. **Margen de seguridad de 0,02 mm:** ninguna hoja pintada se acerca a menos de 0,02 mm de un plano límite. En una primera pasada, en c1_r10 una hoja roja quedó a 0,00001 mm del plano de corte de la capa 93 (18,5 mm); con el redondeo en float32 del laminador, dejó 1,8 mm de extrusión roja en esa capa. Se añadió el margen, se repintaron las 30 piezas y se repitió la validación completa (fila 10).
4. **Penetración de color superior e inferior = 1 capa** (`top/bottom_color_penetration_layers`). Con el valor del perfil (5 y 3 capas), Bambu propagaba el rojo pintado hasta 5 capas por debajo de cada franja: 0,8–1,0 mm de rojo de más en las caras. Con 1 capa, el rojo laminado coincide exactamente con la tabla (fila 10).
5. **Zonas locales azul y verde:** solo en la piel superior y fuera de las franjas; la franja roja tiene prioridad.

## Incidencia del entorno durante la validación

El disco **C: del equipo se llenó (0 bytes libres)** durante la validación, por causas ajenas a este trabajo: los archivos de esta tarea en C: suman unos 100 MB. Bambu Studio escribe sus temporales en C:, así que 19 laminados del primer intento fallaron (código −6, «The input model file to the slicer can not be parsed», y un cierre 0xC0000005). Se redirigieron los temporales de Bambu Studio a D: (variables TEMP y TMP del proceso) y **se repitió la validación completa**. No se borró nada en C:. La configuración de Bambu Studio del usuario (`BambuStudio.conf`) está íntegra: es idéntica a su copia `.bak` y se escribió antes de estas ejecuciones.

## Verificación de la codificación de pintura de Bambu Studio

La pintura se escribe en el formato interno de Bambu Studio (atributo `paint_color`, árbol de subdivisión de triángulos). La versión 3 usa divisiones de 1, 2 y 3 lados. El orden y la orientación de los hijos se **verificaron laminando cubos de prueba**: 6 casos simples, 12 anidados y 6 adicionales, 24 en total. En todos, el contorno rojo laminado coincidió con el previsto con un error ≤ 0,5 mm, que es el ancho de extrusión, sin rojo no previsto. Código: `codigo/test_split12.py`, `test_split_nested.py` y `test_split_nested2.py`.

## Tolerancias numéricas usadas y motivo

- **Geometría (3):** comparación exacta (tolerancia 0) en float32, la precisión con que STL y 3MF guardan los vértices.
- **Ida y vuelta de la transformación de colocación:** máximo 9.1e-13 mm (redondeo de doble precisión).
- **Plano de base común (6):** las bases difieren como máximo 0,00012 mm. Es un dato propio de los STL y queda por debajo de la resolución de impresión.
- **Reapertura (11):** tolerancia de 1e-3 mm, porque Bambu recentra la malla y redondea de nuevo a float32. Medido: ≤ 1,3e-4 mm.
- **Capas rojas (10):** comparación exacta de números de capa. La capa k cubre [0,2(k−1); 0,2k] mm con el perfil provisional (primera capa 0,2 mm y capas de 0,2 mm).
- **Uniones (9):** muestreo a 0,5 mm a ambos lados del límite. Las diferencias vienen de esa distancia de muestreo y de escalones de altura entre piezas vecinas (p95 0,46 mm) en el borde de una franja; todas las piezas usan la misma tabla y la misma función global.
- **Vista laminada (13):** celdas de 0,25 mm, excluyendo 1,5 mm de contorno. En laderas empinadas, una franja de 1 mm ocupa en planta menos que una celda, por eso la recuperación del rojo es menor que la del crema.

## Cobertura de color en planta: referencia frente a digital (píxeles válidos)

| Pieza | Ref. crema | Ref. rojo | Ref. azul | Ref. verde | Dig. crema | Dig. rojo | Dig. azul | Dig. verde |
|---|---|---|---|---|---|---|---|---|
| c1_r1 | 97.73 | 2.27 | 0.00 | 0.00 | 90.86 | 6.89 | 0.00 | 2.25 |
| c1_r2 | 97.51 | 2.48 | 0.01 | 0.01 | 79.97 | 19.13 | 0.01 | 0.89 |
| c1_r3 | 98.58 | 1.18 | 0.00 | 0.24 | 94.91 | 4.82 | 0.00 | 0.27 |
| c1_r4 | 98.99 | 1.01 | 0.00 | 0.00 | 88.00 | 12.00 | 0.00 | 0.00 |
| c1_r5 | 95.70 | 4.28 | 0.00 | 0.03 | 76.03 | 23.89 | 0.09 | 0.00 |
| c1_r6 | 90.37 | 8.95 | 0.66 | 0.02 | 72.84 | 23.87 | 2.83 | 0.45 |
| c1_r7 | 87.61 | 11.72 | 0.49 | 0.18 | 79.09 | 18.26 | 2.14 | 0.51 |
| c1_r8 | 94.01 | 4.39 | 1.38 | 0.22 | 87.33 | 8.85 | 3.63 | 0.19 |
| c1_r9 | 95.63 | 0.42 | 3.94 | 0.01 | 92.47 | 0.89 | 6.52 | 0.12 |
| c1_r10 | 97.56 | 2.41 | 0.03 | 0.00 | 85.70 | 14.25 | 0.05 | 0.00 |
| c2_r1 | 99.62 | 0.22 | 0.00 | 0.17 | 91.03 | 1.57 | 0.00 | 7.39 |
| c2_r2 | 96.92 | 2.59 | 0.32 | 0.17 | 84.32 | 11.51 | 1.06 | 3.11 |
| c2_r3 | 97.31 | 1.85 | 0.61 | 0.23 | 78.26 | 20.17 | 1.38 | 0.20 |
| c2_r4 | 98.17 | 1.78 | 0.00 | 0.05 | 76.85 | 22.47 | 0.68 | 0.00 |
| c2_r5 | 97.89 | 0.74 | 1.35 | 0.03 | 71.26 | 26.37 | 2.37 | 0.00 |
| c2_r6 | 97.50 | 2.26 | 0.24 | 0.00 | 69.29 | 29.94 | 0.77 | 0.00 |
| c2_r7 | 97.21 | 2.78 | 0.00 | 0.01 | 89.59 | 9.34 | 0.99 | 0.08 |
| c2_r8 | 97.01 | 2.71 | 0.25 | 0.03 | 79.89 | 15.97 | 4.01 | 0.13 |
| c2_r9 | 99.16 | 0.49 | 0.34 | 0.00 | 95.37 | 3.70 | 0.93 | 0.00 |
| c2_r10 | 98.09 | 1.31 | 0.58 | 0.02 | 88.81 | 9.71 | 1.35 | 0.13 |
| c3_r1 | 98.82 | 1.15 | 0.00 | 0.03 | 89.48 | 8.38 | 0.00 | 2.14 |
| c3_r2 | 98.15 | 1.74 | 0.00 | 0.11 | 85.01 | 13.81 | 0.26 | 0.92 |
| c3_r3 | 98.80 | 0.81 | 0.00 | 0.39 | 83.40 | 15.90 | 0.01 | 0.69 |
| c3_r4 | 98.57 | 0.82 | 0.00 | 0.61 | 84.45 | 13.65 | 0.11 | 1.79 |
| c3_r5 | 97.27 | 0.83 | 1.89 | 0.00 | 75.62 | 21.37 | 3.01 | 0.00 |
| c3_r6 | 96.91 | 2.80 | 0.00 | 0.29 | 84.64 | 15.00 | 0.00 | 0.36 |
| c3_r7 | 97.66 | 2.34 | 0.00 | 0.00 | 70.56 | 29.44 | 0.00 | 0.00 |
| c3_r8 | 98.11 | 1.81 | 0.00 | 0.08 | 77.95 | 19.68 | 2.16 | 0.21 |
| c3_r9 | 99.53 | 0.44 | 0.01 | 0.02 | 90.42 | 9.27 | 0.27 | 0.04 |
| c3_r10 | 99.59 | 0.24 | 0.05 | 0.12 | 81.91 | 15.95 | 1.51 | 0.63 |

- **Ref.** es la clasificación de color de la panorámica registrada; el ocre y el amarillo cuentan como crema.
- El rojo digital resulta de las franjas de capa completa, como pediste: aparece en todas las laderas que cruzan esas alturas, también donde la maqueta original no tiene rojo.

## Resultados por pieza laminada

| Pieza | Capas | Filamentos usados (g) | Capas rojas = tabla | Rojo mínimo en capa de franja | Rojo fuera / otros dentro (mm) | Coincidencia vista laminada |
|---|---|---|---|---|---|---|
| c1_r1 | 182 | F1: 336.2, F2: 13.99, F4: 10.55 | sí | 100.00 % | 0.0 / 0.0 | 96.63 % |
| c1_r2 | 179 | F1: 405.57, F2: 46.31, F3: 1.81, F4: 11.1 | sí | 100.00 % | 0.0 / 0.0 | 92.77 % |
| c1_r3 | 194 | F1: 496.23, F2: 46.07, F4: 6.4 | sí | 100.00 % | 0.0 / 0.0 | 98.31 % |
| c1_r4 | 197 | F1: 454.32, F2: 51.54 | sí | 100.00 % | 0.0 / 0.0 | 95.64 % |
| c1_r5 | – | – | – | – | – | PENDIENTE: no cabe en 340x320 (exceso 0.9 mm) |
| c1_r6 | 140 | F1: 345.13, F2: 32.12, F3: 5.82, F4: 12.27 | sí | 100.00 % | 0.0 / 0.0 | 90.70 % |
| c1_r7 | 137 | F1: 347.61, F2: 24.14, F3: 7.86, F4: 8.39 | sí | 100.00 % | 0.0 / 0.0 | 92.99 % |
| c1_r8 | 137 | F1: 338.35, F2: 11.06, F3: 4.54, F4: 0.88 | sí | 100.00 % | 0.0 / 0.0 | 95.37 % |
| c1_r9 | 96 | F1: 321.23, F2: 0.83, F3: 5.48, F4: 5.78 | sí | 100.00 % | 0.0 / 0.0 | 96.88 % |
| c1_r10 | 178 | F1: 403.16, F2: 39.84, F3: 3.4 | sí | 100.00 % | 0.0 / 0.0 | 94.24 % |
| c2_r1 | 154 | F1: 272.6, F2: 3.75, F4: 7.27 | sí | 100.00 % | 0.0 / 0.0 | 96.89 % |
| c2_r2 | 162 | F1: 339.46, F2: 16.77, F3: 4.13, F4: 26.51 | sí | 100.00 % | 0.0 / 0.0 | 94.28 % |
| c2_r3 | – | – | – | – | – | PENDIENTE: no cabe en 340x320 (exceso 3.0 mm) |
| c2_r4 | 172 | F1: 395.99, F2: 40.59, F3: 13.85 | sí | 100.00 % | 0.0 / 0.0 | 91.82 % |
| c2_r5 | 225 | F1: 414.7, F2: 48.64, F3: 9.34 | sí | 100.00 % | 0.0 / 0.0 | 89.80 % |
| c2_r6 | 156 | F1: 394.49, F2: 47.67, F3: 7.97 | sí | 100.00 % | 0.0 / 0.0 | 90.35 % |
| c2_r7 | 106 | F1: 336.09, F2: 6.62, F3: 5.12, F4: 6.11 | sí | 100.00 % | 0.0 / 0.0 | 97.16 % |
| c2_r8 | 108 | F1: 329.28, F2: 16.09, F3: 8.8, F4: 5.43 | sí | 100.00 % | 0.0 / 0.0 | 93.22 % |
| c2_r9 | – | – | – | – | – | PENDIENTE: no cabe en 340x320 (exceso 3.6 mm) |
| c2_r10 | 157 | F1: 346.77, F2: 15.53, F3: 3.73, F4: 2.57 | sí | 100.00 % | 0.0 / 0.0 | 96.24 % |
| c3_r1 | 132 | F1: 332.93, F2: 12.38, F4: 5.46 | sí | 100.00 % | 0.0 / 0.0 | 95.69 % |
| c3_r2 | – | – | – | – | – | PENDIENTE: no cabe en 340x320 (exceso 1.7 mm) |
| c3_r3 | 218 | F1: 442.21, F2: 50.3, F3: 0.41, F4: 13.11 | sí | 100.00 % | 0.0 / 0.0 | 93.94 % |
| c3_r4 | 208 | F1: 458.86, F2: 44.27, F3: 5.17, F4: 31.74 | sí | 100.00 % | 0.0 / 0.0 | 94.40 % |
| c3_r5 | 244 | F1: 459.06, F2: 45.95, F3: 10.86 | sí | 100.00 % | 0.0 / 0.0 | 91.76 % |
| c3_r6 | 207 | F1: 442.05, F2: 48.07, F3: 0.2, F4: 2.09 | sí | 100.00 % | 0.0 / 0.0 | 95.03 % |
| c3_r7 | – | – | – | – | – | PENDIENTE: no cabe en 340x320 (exceso 1.5 mm) |
| c3_r8 | 118 | F1: 343.3, F2: 21.65, F3: 2.73, F4: 10.1 | sí | 100.00 % | 0.0 / 0.0 | 92.62 % |
| c3_r9 | 115 | F1: 344.15, F2: 10.0, F3: 3.01, F4: 0.85 | sí | 100.00 % | 0.0 / 0.0 | 96.87 % |
| c3_r10 | 118 | F1: 351.62, F2: 20.6, F3: 3.49, F4: 8.72 | sí | 100.00 % | 0.0 / 0.0 | 91.97 % |

## Pruebas pendientes o no ejecutables

- **Laminado de las piezas que no caben en la H2S** (c1_r5, c2_r3, c2_r9, c3_r2, c3_r7): no pueden laminarse en esa cama sin recortarlas o escalarlas, y eso está prohibido. Su pintura, sus rangos, su geometría y la reapertura sí están validados (filas 3–9 y 11–12).
- **Números de capa definitivos y placas de impresión:** PENDIENTES hasta que confirmes impresora, boquilla y perfil. Los intervalos en mm son los definitivos. Si cambias la altura de capa, las franjas deben seguir siendo múltiplos de la nueva altura.
- **Impresión física de prueba:** no ejecutada. Se recomienda imprimir primero una pieza pequeña (por ejemplo c3_r9) y medir con calibre el espesor de las franjas.
- **Inspección interactiva en la interfaz de Bambu Studio:** no ejecutada por mí. Sí se verificaron la carga, el re-guardado, el laminado y las miniaturas que dibuja el propio Bambu Studio.

---
Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)