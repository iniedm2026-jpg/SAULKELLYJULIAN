# CONFIGURACIÓN DEL PROYECTO

Creado: 2026-10-13 · Estado: **inicial, sin validaciones del senior**.

## 1. Entorno de procesamiento

| Aspecto | Valor | Estado |
|---|---|---|
| Herramienta | Claude Code (CLI) sobre Windows 10, carpeta local | Observado |
| Modelo | Servicio de modelo de Claude (procesamiento fuera del equipo local) | Observado |
| Autorización del entorno para planos reales (`CLAUDE.md` §2) | Entorno de trabajo definido: Claude (cuenta institucional ACP). Declarado por el usuario operador el 2026-10-13 | Declarado por el usuario |
| Lectura de PDF | PyMuPDF 1.27 (render y texto vectorial), local | Verificado 2026-10-13 |
| Visión / OCR | Revisión visual de imágenes renderizadas; no hay Tesseract instalado. La aplicación usa el OCR integrado de Windows (ver «Lectura de escaneos») | Verificado 2026-10-13; OCR de Windows 2026-10-30 |
| Lectura nativa Inventor (.ipt/.iam/.idw) | `.idw`: disponible sin Inventor ni FreeCAD en la aplicación «Revisión de Planos» 2.0 (`../rvp/idw`, InventorLoader GPL-2.0), con 31/31 planos 5029 idénticos a la lectura con FreeCAD; texto, fuentes, vistas con escala real y objetos de anotación. `.ipt`/`.iam`: no disponible. Lectura por ingeniería inversa: conviene recibir también el PDF oficial | Verificado 2026-10-29 |
| Aplicación de revisión | `../salida/RevisionPlanos_Setup_2.6.0.exe`. La 2.6 deja solo dos pantallas de trabajo, «Analizar planos» (uno o varios planos, o una carpeta completa, y el juego) y «Hallazgos» (planos analizados, hoja con el número de cada hallazgo, validación y reportes), más la configuración; se quitaron el panel, las listas, los proyectos, el aprendizaje y la IA de la interfaz. La 2.5 marca en la hoja cada número de la lista de hallazgos (visor y reporte) y agrega la lectura OCR de contraste: en los PDF vectoriales cada dato se compara con lo que el OCR lee impreso en su zona (también el texto vertical e inclinado), se lee con OCR una capa de texto que no corresponde a lo impreso y se agrega el texto dibujado con trazos que no está en la capa. La 2.4 lee cada parte del PDF y se mide contra una verdad transcrita a mano: 18 PDF reales de desarrollo (`../pruebas/verdad`, `../pruebas/probar_reales.py`) y 4 hojas de control del juego 5184-0002-M que no se usaron para ajustar (`../entrenamiento/control`). Agrega la orientación automática de hojas leídas por OCR, los caracteres de AutoCAD sin Unicode, el formato de cajetín ACP 2025 en español, las escalas arquitectónicas, las cotas en pies y pulgadas, los ítems y globos alfanuméricos y las soldaduras de Inventor leídas de los trazos. Antes: lista DM como datos (perfiles «Guía ACP 2025» y «Planos históricos»), análisis de juego, comparación de revisiones, decisiones y base de verdad. Desde la 2.2, inventario de las partes de cada plano (qué se leyó, cómo y qué puntos la verifican) y segunda lectura de escaneos por celdas y recortes. Desde la 2.3, verificación de cada dato del cajetín, de cada fecha y de cada cota; puntos propuestos B-10 (fechas) y B-11 (coherencia del cajetín), y E-14 automático con `.idw` (valor de la cota frente a la geometría del CAD). Procesamiento local; IA opcional desactivada | Construida 2026-10-29; 2.1 y 2.2 el 2026-10-30; 2.3 y 2.3.1 (lectura de PDF vectoriales y escaneos corregida) el 2026-11-02; 2.4.0 (lectura de cada parte medida con verdad y control) 2.5.0 (marcas de los hallazgos y contraste OCR) y 2.6.0 (interfaz centrada en analizar y en los hallazgos) el 2026-11-11 |
| Lectura de escaneos | OCR integrado de Windows (es-MX) con segunda lectura en la aplicación 2.2 (`../rvp/relectura.py`): líneas, marco y celdas tomados de la imagen; relectura de tablas y cajetín sin líneas; números de ítem, de globo y rótulos de zona leídos en filas de recortes. Desde la 2.3, la hoja se lee también girada (cotas verticales) y ampliada (textos pequeños) y las fechas mal leídas se corrigen solo si resultan fechas reales. Probada con los Anexos 32-34 de la Guía (`../pruebas/probar_partes.py`), con la lectura visual del desarrollo como referencia. **No validada con escaneos reales de la División revisados por el senior** | Verificado 2026-10-30 |
| Detector de símbolos (escaneos y PDF) | Red neuronal propia en la aplicación 2.1 (`../rvp/detector.py`, modelo ONNX ejecutado con OpenCV en el equipo, sin servicios externos): globos, marcos GD&T, símbolos de dato, soldaduras y símbolo de proyección con su ángulo. Entrenada en este equipo (`../entrenamiento/`) con etiquetas tomadas de los objetos de Inventor de los 30 planos 5029 y con símbolos sintéticos. Sus detecciones tienen certeza «Inferencia». **No validada con escaneos reales de la División** | Entrenada 2026-10-30 |
| Python | 3.12.10 (`py` launcher) + PyMuPDF, OpenCV 4.13, Pillow 12.3 | Verificado 2026-10-13 |

## 2. Responsables

| Rol | Nombre | Estado |
|---|---|---|
| Responsable del piloto | PENDIENTE | PENDIENTE |
| Senior revisor (Diseño de Máquinas) | PENDIENTE | PENDIENTE |
| Contacto TI | PENDIENTE | PENDIENTE |
| Usuario operador | jlmunoz@pancanal.com | Observado |

## 3. Alcance

- Disciplina: **Diseño de Máquinas** (Guía ACP 2025 §2.8; disciplina NCS "M - Mecánica", que incluye diseño de máquinas, p. 37).
- Tipos de plano dentro del alcance: plano de ensamble/mecanismo (a.1, Anexo 32), plano de partes (a.2, Anexo 33), plano hidráulico/neumático (b, Anexo 34). Subtipos que pueden aparecer: fabricación soldada, hojalatería (plan de desarrollo).
- Fuera de alcance: topografía, geotecnia, civil, arquitectura, estructural, sistemas mecánicos (HVAC/plomería/incendio), eléctrica.
- Modos: REVISAR y PROPONER (`CLAUDE.md` §7-8).

## 4. Convenciones técnicas aplicables (requisitos según Guía ACP 2025)

| Tema | Requisito o dato | Fuente | Clasificación |
|---|---|---|---|
| Norma de dibujo y acotación | ASME Y14.X, preferiblemente métrica; pulgadas cuando el diseño lo justifique | Guía §2.8 a, p. 27; §2.8 b, p. 28 | Requisito de proyecto |
| Tolerancias geométricas | ISO 2768 o ASME Y14.5 "según el sistema de medidas correspondiente" | Guía §2.8, p. 28 | Requisito de proyecto |
| Proyección | Tercer cuadrante (tercer ángulo) en todas las vistas y secciones; símbolo en el cajetín de cada hoja | Guía §2.8, p. 28 | Requisito de proyecto |
| Simbología hidráulica/neumática | Última versión de ISO 1219 | Guía §2.8 b, p. 28 | Requisito de proyecto (norma no disponible en biblioteca) |
| Pintura/anticorrosivo | Procedimientos según notas técnicas de INOA-AI | Guía §2.8 a.1, p. 28 | Requisito de proyecto |
| Escalas DM | Plantas y elevaciones/secciones: 1:20, 1:25, 1:33 1/3, 1:50, 1:80, 1:100; detalles: 1:2.5, 1:5, 1:10, 1:15 | Guía Tabla 2, p. 31 | Requisito de proyecto ("recomendadas") |
| Espesor de línea DM | El que trae establecido Autodesk Inventor con sus normas y estilos | Guía §B.3, p. 31 | Requisito de proyecto |
| Tipo de letra | Calibri; tamaños impresos según Tabla 3 (6.0 / 4.0 / 3.0 / 2.5 / 2.0 / 1.5 / 10.0 mm) | Guía §B.4, p. 32 | Requisito de proyecto |
| Tamaño de hoja | Arch D (610x914 mm) oficial; Arch C y ANSI B para planos SK o de taller "siempre que se justifique" | Guía §B.5 Tabla 4, p. 32 | Requisito de proyecto |
| Numeración de planos | Raíz del proyecto - consecutivo - inicial de disciplina - hoja (0001...) (ej. Anexo 33: 4005-0040-M-0001) | Guía §B.6, pp. 36-37 | Requisito de proyecto |
| Unidades (general de la Guía) | SI; metros con tres decimales o milímetros enteros sin decimales | Guía §B.1, p. 30 | Requisito general; ver conflicto C-02 |

## 5. Conflictos o vacíos detectados entre fuentes (para decisión del senior)

| ID | Conflicto | Fuente A | Fuente B | Estado |
|---|---|---|---|---|
| C-01 | Tamaño de hoja: la Guía fija Arch D como oficial, pero los Anexos 32 y 33 de Diseño de Máquinas usan A3 y la denominación interna comunicada incluye A3/B2/D | Guía Tabla 4, p. 32 | Anexo 32 (cajetín "A3"), Anexo 33 ("Tamaño: A3") | PENDIENTE |
| C-02 | Unidades: §B.1 pide metros con 3 decimales o mm enteros; los Anexos DM y los estilos ISO de Inventor usan mm (precisión de estilo 0.01) y los estilos B usan pulgadas | Guía §B.1, p. 30 | Anexos 32/33; `REGLAS_PLANTILLAS.md` | PENDIENTE |
| C-03 | Tipo de letra: la Guía exige Calibri; el Anexo 32 y los estilos `ISO español`, `ISO Inglés`, `B español` y `B inglés` usan ISOCPEUR; solo los estilos "2021" usan Calibri en notas | Guía §B.4, p. 32 | `.styxml` | PENDIENTE |
| C-04 | Escalas: la Tabla 2 no incluye 1:1, 1:2 ni ampliaciones, pero el libro de escalas las recomienda para partes de máquinas, y la lista de escalas de los `.styxml` contiene 1/4, 1/2, 1:1, 2:1, 3:1, 4:1, 5:1 y 10:1 sin 1:5, 1:10 ni 1:20 | Guía Tabla 2, p. 31 | Escalas métricas y pulgadas, p. 30; `.styxml` | PENDIENTE |
| C-05 | ISO 2768 frente a ASME Y14.5: el Anexo 33 declara "Gen. ISO 2768: -mK" junto con norma ASME Y14.X para dibujo. Hay que confirmar la combinación aceptada para planos métricos (ASME Y14.5-2018 §1.3 exige declarar la norma en la que se basa el plano) | Guía p. 28 | ASME Y14.5-2018 §1.3, p. 1 | PENDIENTE |
| C-06 | Formato del cajetín: los Anexos 32 y 33 tienen cajetines distintos entre sí y del pie de plano Arch D del Anexo 37 | Anexos 32, 33 y 37 | — | PENDIENTE (`CLAUDE.md` §4: no evaluar estética del cajetín) |
| C-07 | Ediciones: la Guía remite a "la última versión" de AWS D1.1 e ISO 1219 y a "ASME Y14.X" sin edición. La biblioteca solo tiene ASME Y14.5-2018 | Guía pp. 28, Anexos 32/33 | — | PENDIENTE |

## 6. Plantillas

- Estilos de dibujo Inventor: `04_plantillas_vigentes/inventor_styxml/` (6 archivos), resumidos en `REGLAS_PLANTILLAS.md`.
- Plantilla de hoja Inventor (.idw/.dwg con cajetín y marco): **no recibida**. El cumplimiento de cajetín y formato queda **NO VERIFICABLE** hasta tenerla.
- Formato de hoja ACP Arch D: Anexos 37 y 38 (solo imagen); plantilla DWG en ProjectWise `IA-02\Documents\Plantillas\Version 2024` (Guía p. 34), no disponible aquí.
