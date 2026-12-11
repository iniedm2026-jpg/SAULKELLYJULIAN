# REVISIÓN: 5029-* · rev PENDIENTE · 2026-10-29

Modo: REVISAR · Estado del informe: **pendiente de validación del senior** · Generado por Revisión de Planos por Visión Artificial 2.0.0 (JUEGO-20261029-173132)

> Este informe es un apoyo a la revisión: no certifica que el plano cumpla las normas ni aprueba su contenido técnico. Los hallazgos son pendientes hasta que el revisor los valida. Que una verificación «cumpla» no demuestra que el diseño sea correcto.

## 1. Alcance
- Plano y hojas revisadas: Juego LOTE-20261029-172940 (30 planos) (30 hoja(s))
- Tipo de dibujo: juego
- Lista aplicada: Diseño de Máquinas · Planos históricos
- NO APLICA: —

## 2. Entrada
| Archivo | Revisión | SHA-256 | Hojas | Formato |
|---|---|---|---|---|
| Juego LOTE-20261029-172940 (30 planos) | PENDIENTE | — | 30 | JUEGO |

## 3. Fuentes consultadas
| Fuente | Edición | Secciones/páginas consultadas |
|---|---|---|
| Instrucciones y criterios del piloto (CLAUDE.md) | 1.1 | Criterio del piloto; G §B; criterio del piloto |
| Guía para el desarrollo de planos (ACP) | 27-may-2025 | G p. 35 §5.2; G §B; criterio del piloto |

## 4. Método de lectura y limitaciones
- Formato de entrada: JUEGO; texto: 5029-200 - DRAWING LIST - 04.idw.
- No se miden cotas sobre el dibujo ni se deducen dimensiones de fabricación de la imagen (ASME Y14.5 §4.1(b)).
- No se inventan tolerancias, ajustes, materiales, espesores de pintura ni tamaños de soldadura: se formulan como pregunta.
- No se valida la resistencia de soldaduras ni la capacidad del conjunto.
- Los puntos «Asistido» requieren juicio del senior; la aplicación solo aporta evidencia.
- No se evalúa la estética de cajetines históricos (CLAUDE.md §4).
- Zonas NO VERIFICABLES: 2 punto(s), ver §9.

## 5. Datos del cajetín (solo información técnica)
| Dato | Valor observado | Consistencia |
|---|---|---|
| Unidades | no determinadas | ver E-01 |
| Escala | — | ver D-04 |
| Proyección | no detectada | ver B-05 |
| Tolerancia general | — | ver B-04 |
| Revisión | tabla vacía | ver L-01 |

## 6. Hallazgos
| ID | Hoja/vista/zona | Evidencia observada | Problema o duda | Consecuencia | Fundamento y referencia | Corrección propuesta | Prioridad | Certeza | Validación |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Hoja 1 · 5029-200 - DRAWING LIST - 04.idw | 5029-218: la lista de planos indica «EPDM RUBBER ASTM D2001 M4CA614, A25, C32 EA14, G22» y el plano dice «MATERIAL: EPDM RUBBER, ASTM D2000 M4CA614, A25, C32 EA14, G21, Z1 Z1: REINFORCE WITH STITCH-BONDED WEB FABRIC». No coinciden: ASTMD2001 (difieren en una unidad: posible error de copia). | M-02: El material de la lista coincide con la nota de material de cada plano (con equivalencias). | Compras y taller pueden recibir especificaciones distintas del mismo material. | Criterio del piloto (CP) | Confirme el material correcto y corrija la lista o el plano. | Alta | Observable | Pendiente |
| 2 | Hoja 19 · 5029-218 - CYLINDER SEAL - 02.idw | La nota de material no coincide con la lista de planos (5029-200 - DRAWING LIST - 04.idw): lista «EPDM RUBBER ASTM D2001 M4CA614, A25, C32 EA14, G22». | M-02: El material de la lista coincide con la nota de material de cada plano (con equivalencias). | — | Criterio del piloto (CP) | Verifique el material. | Alta | Observable | Pendiente |
| 3 | Doc. | 17 plano(s) con revisión en el nombre del archivo y tabla de revisiones vacía: 5029-200 (rev. 04), 5029-201 (rev. 03), 5029-203 (rev. 09), 5029-204 (rev. 07), 5029-205 (rev. 06), 5029-206 (rev. 04), 5029-207 (rev. 04), 5029-209 (rev. 01), 5029-214 (rev. 03), 5029-215 (rev. 03), 5029-216 (rev. 04), 5029-217 (rev. 02), 5029-218 (rev. 02), 5029-219 (rev. 03), 5029-220 (rev. 03), 5029-226 (rev. 01), 5029-227 (rev. 02). | M-04: Revisión coherente entre el nombre del archivo, la tabla de revisiones y la lista. | — | G p. 35 §5.2 (RP) | Registre las revisiones en la tabla o aclare qué indica el sufijo. | Media | Inferencia | Pendiente |
| 4 | Hoja 1 · 5029-200 - DRAWING LIST - 04.idw | Planos del juego que no aparecen en la lista: 5029-229. | M-01: La lista de planos coincide con los planos del juego (número y título). | — | G §B; criterio del piloto (CP) | Actualice la lista de planos. | Media | Observable | Pendiente |
| 5 | Hoja 1 · 5029-200 - DRAWING LIST - 04.idw | Ítems 18 y 19: «ASTM D2000» → «ASTM D2001»; «M4CA614, A25, C32 EA14, G21» → «M4CA614, A25, C32 EA14, G22». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar. | M-06: Tablas sin valores autoincrementados por error al copiar filas. | Una especificación inexistente o equivocada llega a compras. | Criterio del piloto (CP) | Verifique la especificación correcta de cada fila. | Media | Inferencia | Pendiente |
| 6 | Hoja 1 · 5029-200 - DRAWING LIST - 04.idw | Ítems 32 y 33: «ASTM A148, GRADE 90-60» → «ASTM A148, GRADE 90-61». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar. | M-06: Tablas sin valores autoincrementados por error al copiar filas. | Una especificación inexistente o equivocada llega a compras. | Criterio del piloto (CP) | Verifique la especificación correcta de cada fila. | Media | Inferencia | Pendiente |
| 7 | Hoja 1 · 5029-200 - DRAWING LIST - 04.idw | Ítems 52 y 53: «ASTM B164 UNS N°4400» → «ASTM B164 UNS N°4401». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar. | M-06: Tablas sin valores autoincrementados por error al copiar filas. | Una especificación inexistente o equivocada llega a compras. | Criterio del piloto (CP) | Verifique la especificación correcta de cada fila. | Media | Inferencia | Pendiente |
| 8 | Doc. | «DIMESIONAL» → ¿«DIMENSIONAL»? en 14 planos (5029-210, 5029-211, 5029-212, 5029-219, 5029-220, 5029-221, 5029-222, 5029-223, 5029-224, 5029-225, 5029-226, 5029-227…). Un error repetido suele venir de la plantilla. | M-08: Errores de ortografía repetidos en varios planos (posible error de plantilla). | — | Criterio del piloto (CP) | Corrija la plantilla y los planos afectados. | Baja | Inferencia | Pendiente |
| 9 | Hoja 2 · 5029-201 - GENERAL ASSEMBLY - 03.idw | Ítem 1O: «CYLINDER RING CASTLE NUT» remite a 5029-228, cuyo cajetín dice «CYLINDRICAL VALVES CV2010 / CYLINDER RING NUT / VIEWS AND NOTES». | M-07: Las listas de partes de los ensambles coinciden con los planos de partes referenciados. | — | Criterio del piloto (CP) | Unifique la denominación. | Baja | Inferencia | Pendiente |
| 10 | Hoja 30 · 5029-229 - ANODE BOLT.idw | El cajetín dice «CYLINDRICAL VALVES 2010 / ANODE BOLT / VIEW AND NOTES» y no incluye CV2010, que está en el resto del juego. | M-05: Datos comunes del cajetín coherentes en el juego (proyecto, fechas, firmantes). | — | Criterio del piloto (CP) | Unifique el nombre del proyecto en el cajetín. | Baja | Observable | Pendiente |

Prioridad: alta / media / baja · Certeza: observable / inferencia / no verificable · Validación: pendiente / confirmado / descartado / requiere datos

## 7. Lo que aprende el autor
- La lista de planos y la nota de material deben salir de la misma fuente; si se copian filas, revisar que los números no se autoincrementen.

## 8. Aciertos reutilizables
-

## 9. No comprobado
- M-03 (hoja doc.): Referencias a planos fuera del juego (no comprobables): 5029-33, 5029-34, 5029-39, 5029-54, 5029-56, 5029-58, 5029-90, L5029-40, L5029-89.
- M-01 (hoja 1): Lista «UNDERWATER PARTS (STANDARIZED ITEMS)» con 48 filas: 29 del juego (5029-…), 19 de otros planos (5029-33, 5029-34, L5029-40, L5029-51A, M5029-39, M5029-54…). Los planos de otras familias no se pueden comprobar con este juego.

## 10. Preguntas para el responsable / senior
1. M-04: 17 plano(s) con revisión en el nombre del archivo y tabla de revisiones vacía: 5029-200 (rev. 04), 5029-201 (rev. 03), 5029-203 (rev. 09), 5029-204 (rev. 07), 5029-205 (rev. 06), 5029-206 (rev. 04), 5029-207 (rev. 04), 5029-209 (rev. 01), 5029-214 (rev. 03), 5029-215 (rev. 03), 5029-216 (rev. 04), 5029-217 (rev. 02), 5029-218 (rev. 02), 5029-219 (rev. 03), 5029-220 (rev. 03), 5029-226 (rev. 01), 5029-227 (rev. 02).
2. M-06: Ítems 18 y 19: «ASTM D2000» → «ASTM D2001»; «M4CA614, A25, C32 EA14, G21» → «M4CA614, A25, C32 EA14, G22». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar.
3. M-06: Ítems 32 y 33: «ASTM A148, GRADE 90-60» → «ASTM A148, GRADE 90-61». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar.
4. M-06: Ítems 52 y 53: «ASTM B164 UNS N°4400» → «ASTM B164 UNS N°4401». Valores consecutivos que difieren en una unidad: posible arrastre de celdas al copiar.
5. M-08: «DIMESIONAL» → ¿«DIMENSIONAL»? en 14 planos (5029-210, 5029-211, 5029-212, 5029-219, 5029-220, 5029-221, 5029-222, 5029-223, 5029-224, 5029-225, 5029-226, 5029-227…). Un error repetido suele venir de la plantilla.
6. M-07: Ítem 1O: «CYLINDER RING CASTLE NUT» remite a 5029-228, cuyo cajetín dice «CYLINDRICAL VALVES CV2010 / CYLINDER RING NUT / VIEWS AND NOTES».

## 11. Lista de verificación aplicada
| Bloque | Cumple | Hallazgo | No verificable | No aplica |
|---|---|---|---|---|
| M. Juego de planos | 0 | 10 | 2 | 0 |
