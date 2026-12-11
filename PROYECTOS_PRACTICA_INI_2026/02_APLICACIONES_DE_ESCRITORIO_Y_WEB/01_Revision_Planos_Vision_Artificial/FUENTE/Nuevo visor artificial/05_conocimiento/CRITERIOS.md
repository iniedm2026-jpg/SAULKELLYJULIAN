# CRITERIOS

Actualizado: 2026-10-29 (CR-008 a CR-013 propuestos desde el análisis del juego 5029 con la aplicación).

## A. Criterios validados

**Aún no hay criterios validados por el senior.**

## B. Criterios candidatos (pendientes de decisión del senior)

Ficha: ID | versión | estado | familia y tipo de dibujo | condición de aplicación | regla observable | por qué | fuente/edición/sección | caso y revisión de origen | ejemplo antes/después | excepciones | validado por y fecha | criterio sustituido

| ID | Ver. | Estado | Familia / tipo | Condición | Regla observable | Por qué | Fuente | Origen | Antes/después | Excepciones | Validado | Sustituye |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CR-001 | 0.1 | Candidato | Diseño de Máquinas / E, P | Siempre | Símbolo de tercer ángulo en el cajetín de cada hoja y vistas dispuestas en tercer ángulo | Evita que el lector interprete al revés la posición de las vistas | Guía ACP 2025 §2.8, p. 28 | Guía (sin caso) | — | — | — | — |
| CR-002 | 0.1 | Candidato | DM / E, P | Plano con cotas | Nota de unidades explícita ("Todas las medidas están en milímetros, a menos que se indique lo contrario") | ASME exige la nota cuando todo el plano usa la misma unidad | ASME Y14.5-2018 §4.2.3, p. 13; Anexos 32-33 | Guía | — | — | — | — |
| CR-003 | 0.1 | Candidato | DM / P | Plano en mm | Formato mm: 0.5 (no .5), 32 (no 32.0), 32.5 (no 32.50) | Lectura sin ambigüedad del valor | ASME Y14.5-2018 §4.3.1, p. 13 | Guía | — | Tolerancias bilaterales/límites (§5.3.1) | — | — |
| CR-004 | 0.1 | Candidato | DM / E, P, H | Toda vista | Título de vista subrayado con su escala debajo; "Sin escala" en isométricos y esquemas | Permite ubicar e interpretar cada vista | Anexos 32, 33, 34 | Guía | — | — | — | — |
| CR-005 | 0.1 | Candidato | DM / E, P | Lista de partes | Columnas Ítem / Cant. / Componente / Descripción; la descripción incluye material o especificación | Adquisición y fabricación sin consultas adicionales | Guía §2.8 a.1, p. 28; Anexos 32-33; estilo ISO español | Guía | — | — | — | — |
| CR-006 | 0.1 | Candidato | DM / E | Ensamble de equipo con pintura | Procedimiento de preparación de superficie y pintura en el plano según INOA-AI | Requisito explícito de la Guía | Guía §2.8 a.1, p. 28; Anexo 33 | Guía | — | Partes sin recubrimiento | — | — |
| CR-007 | 0.1 | Candidato | DM / E, P | Escalas | Escalas de vistas dentro de la Tabla 2 DM; otras escalas justificadas | Uniformidad y legibilidad | Guía Tabla 2, p. 31 | Guía | — | Pendiente decisión C-04 (1:1, 1:2, ampliaciones) | — | — |
| CR-008 | 0.1 | Candidato | DM / juego | Juego con lista de planos | El material de la lista de planos coincide con la nota de material de cada plano (con equivalencias validadas, p. ej. AISI 4140 = UNS G41400) | Compras y taller no reciben dos especificaciones del mismo material | Criterio del piloto (aplicación, M-02) | cv2010_5029 rev PENDIENTE: lista 5029-200 ítem 19 «ASTM D2001 … G22» vs plano 5029-218 «ASTM D2000 … G21» | — | Designaciones equivalentes; listas que resumen normas | — | — |
| CR-009 | 0.1 | Candidato | DM / juego | Tablas copiadas fila a fila | Valores consecutivos que solo difieren en una unidad (D2000→D2001, 90-60→90-61, N°4400→N°4401) se revisan como posible arrastre de celdas | Una especificación inexistente llega a compras | Criterio del piloto (M-06) | cv2010_5029: lista 5029-200, ítems 18-19, 32-33, 52-53 | — | Referencias y pesos consecutivos («SEE NOTE 5/6») | — | — |
| CR-010 | 0.1 | Candidato | DM / E, P, H | Archivo nativo (.idw) | Sin bloques de notas ni vistas fuera del área de la hoja | El contenido oculto puede traer datos de otro plano (5029-202: notas de un reductor con acero JIS SCM435) | Criterio del piloto (N-03, N-05) | cv2010_5029: 5029-202, 5029-203 | — | — | — | — |
| CR-011 | 0.1 | Candidato | DM / E, P, H | Siempre | Sin marcas de borrador ni notas internas («PRELIMINAR», «REVISAR», «?????») en el plano emitido | Indica que el plano no está terminado | Criterio del piloto (N-02) | cv2010_5029: 5029-200 «REVISAR PLANO», 5029-208 «3.WELD ?????» | — | — | — | — |
| CR-012 | 0.1 | Candidato | DM / E, P, H | Cajetín con dibujante y verificador | La verificación la firma una persona distinta de quien dibujó | Revisión independiente | Criterio del piloto (N-04) | cv2010_5029: 5029-201 | — | Procedimiento interno que lo permita | — | — |
| CR-013 | 0.1 | Candidato | DM / E, P, H | Plano en pulgadas | Valores menores que 1 sin cero a la izquierda, también en el bloque de tolerancias (.040, no 0.040) | Coherencia con ASME Y14.5 | ASME Y14.5-2018 §4.3.2, p. 13 | cv2010_5029: bloque de tolerancias de 25 planos | — | — | — | — |

## C. Criterios sustituidos

Ninguno.
