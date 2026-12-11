# LISTA DE VERIFICACIÓN: Planos de Diseño de Máquinas

Versión 0.1 · 2026-10-13 · **Borrador: ningún punto está validado por el senior.**

Aplica a: **E** = plano de ensamble/mecanismo (Guía §2.8 a.1, Anexo 32) · **P** = plano de partes (§2.8 a.2, Anexo 33) · **H** = hidráulico/neumático (§2.8 b, Anexo 34).

Clasificación del fundamento (`CLAUDE.md` §5): **RP** = requisito de proyecto (Guía ACP) · **AX** = práctica del anexo de referencia (por instrucción del usuario se sigue al pie de la letra) · **NA** = norma aplicable (ASME Y14.5-2018) · **RT** = referencia técnica · **HP** = hipótesis pendiente (norma no disponible).

Abreviaturas de fuente: G = Guía ACP 2025 (página PDF) · Y = ASME Y14.5-2018 (§, página impresa) · ESC = *Escalas métricas y pulgadas* (página del libro).

Uso: en cada revisión se marca cada punto como **Cumple / Hallazgo / NO APLICA (motivo) / NO VERIFICABLE (motivo)**. Una casilla marcada "Cumple" no certifica el plano.

---

## A. Identificación y tipo de plano

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| A-01 | Identificar el tipo: ensamble/mecanismo, partes o hidráulico/neumático (un juego puede combinarlos) | E P H | G p. 27-28 | RP |
| A-02 | Indica en qué equipo(s), instalación o lugar se instalará o utilizará | E P H | G p. 28 (a.1, a.2), p. 29 (b) | RP |
| A-03 | Número de plano con la estructura raíz-consecutivo-disciplina-hoja; disciplina **M** para diseño de máquinas (ej. 4005-0040-M-0001) | E P H | G p. 36-37, Fig. 21; Anexo 33 | RP |
| A-04 | Hoja "n de N" coherente en todo el juego (ej. "1/4", "1 de 2") | E P H | Anexos 32, 33, 34 | AX |
| A-05 | Si hay relación con un sistema existente o un reemplazo: lista de **planos de referencia** | E H | G p. 28 (a.1), p. 29 (b); Anexo 33 nota 5; Anexo 34 nota 1 | RP |

## B. Hoja, cajetín y formato (aspecto del cajetín histórico excluido, `CLAUDE.md` §4)

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| B-01 | Tamaño de hoja identificado y justificado (Arch D oficial; Arch C / ANSI B para SK o taller; los anexos DM usan A3). **Ver conflicto C-01** | E P H | G p. 32 Tabla 4; Anexos 32-33 | RP/AX |
| B-02 | Marco con zonas de referencia (cuadrícula letras/números) para ubicar vistas | E P H | Anexos 32, 33, 34, 37 | AX |
| B-03 | Cajetín contiene: proyecto/título, contenido de la hoja, escala ("Indicada" si hay varias), fecha, dibujado/diseñado/verificado, revisado/presentado/aprobado, número de hoja | E P H | G p. 34 §5.1; Anexos 32-33 | RP |
| B-04 | Cajetín declara **tolerancia general** (en anexos: "Gen. ISO 2768: -mK") | E P | Anexos 32, 33 | AX (HP: ISO 2768 no disponible) |
| B-05 | **Símbolo de proyección** presente en el cajetín de **cada hoja** | E P | G p. 28 | RP |
| B-06 | Tamaño de hoja declarado en el cajetín (Anexo 33 "Tamaño: A3", Anexo 32 "A3") | E P | Anexos 32-33 | AX |
| B-07 | Espacio/tabla de revisiones presente con: Rev., fecha, descripción, dib./ver., pres./aprob. | E P H | G p. 35 §5.2; Anexos 32-34 | RP |
| B-08 | Sello/licencia del profesional responsable cuando corresponda (Anexo 33: Ley 15 de 1959, Junta Técnica de Ingeniería y Arquitectura) | E P H | Anexo 33 | AX (aplicabilidad PENDIENTE) |
| B-09 | Comparación con la plantilla vigente de Inventor (.idw) | E P H | — | **NO VERIFICABLE** hasta recibir la plantilla |
| B-10 | Fechas del cajetín y de la tabla de revisiones reales (existen en el calendario, no son futuras), en el orden de las revisiones y con un mismo formato | E P H | G p. 34 §5.1 (escala y fecha), p. 35 §5.2 | CP (propuesto 2026-11-02, aplicación 2.3) |
| B-11 | Datos del cajetín coherentes entre sí: consecutivo de hoja del número = hoja; revisión del cajetín = última de la tabla; escala y tamaño reconocibles y coincidentes con la hoja; clase ISO 2768 válida; bloque de tolerancias que se estrecha con los decimales | E P H | G pp. 36-37 §B.6; Anexos 32-33 | CP (propuesto 2026-11-02, aplicación 2.3) |

## C. Proyección, vistas, cortes y detalles

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| C-01 | Todas las vistas y secciones en **tercer ángulo (tercer cuadrante)**; la disposición de vistas es coherente con el símbolo | E P | G p. 28 | RP |
| C-02 | Ensamble: vistas, secciones, detalles, isométricos y/o **explosión** suficientes para entender acoplamiento e instalación | E | G p. 28 (a.1); Anexo 32 (vista de explosión + sección típica) | RP |
| C-03 | Partes: vistas, secciones, detalles e isométricos suficientes para definir la geometría | P | G p. 28 (a.2); Anexo 33 (planta, lateral, secciones A-A y B-B, detalles A y B, modelo 3D) | RP |
| C-04 | Cada vista lleva **título subrayado + escala debajo** ("Sección A-A / Escala 1:20", "Vista de explosión / Sin escala") | E P H | Anexos 32, 33, 34 | AX |
| C-05 | Cortes: línea de corte con letras y flechas de dirección y su sección rotulada con las mismas letras (A-A, B-B) | E P | Anexo 33 | AX |
| C-06 | Detalles: contorno circular identificado con letra y vista de detalle rotulada con escala propia | E P | Anexo 33 (Detalle A, B, escala 1:10) | AX |
| C-07 | Isométrico/modelo 3D marcado como "Sin escala"; en partes puede indicar **peso estimado** | E P H | Anexo 33 ("Modelo 3D, sin escala, peso estimado 125 kg"); G p. 28 (pesos) | AX/RP |
| C-08 | Sin vistas redundantes ni ocultamientos que impidan acotar; un corte o detalle resuelve una ambigüedad concreta | E P | `CLAUDE.md` §7; Y §4.1(h) p. 12: acotar en vistas de perfil verdadero, a contornos visibles | NA |
| C-09 | Hojalatería: plano de partes con **plan de desarrollo** (desarrollo plano) | P | G p. 28 (a.2) | RP |

## D. Escalas

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| D-01 | Escalas de vistas/secciones dentro de la Tabla 2 DM: 1:20, 1:25, 1:33 1/3, 1:50, 1:80, 1:100; detalles: 1:2.5, 1:5, 1:10, 1:15 | E P | G p. 31 Tabla 2 | RP (recomendadas) |
| D-02 | Si se usa 1:1, 1:2 o ampliación (2:1, 5:1, 10:1) para piezas pequeñas: justificar (fuera de la Tabla 2). **Ver C-04** | P | ESC p. 30 (reducción 1:2, 1:3, 1:5, 1:10; ampliación 2:1, 3:1, 5:1, 10:1; ing. mecánico 1:2.5 a 1:100) | RT |
| D-03 | Planos en pulgadas: escalas de ingeniero mecánico (tamaño natural, 1/2, 3/8, 1/4) | P | ESC p. 29 | RT |
| D-04 | Escala de cada vista declarada; "Indicada" en el cajetín cuando varían | E P H | Anexos 32-34 | AX |
| D-05 | La escala permite acotación fácil y clara (legibilidad), no solo encajar el objeto en la hoja | E P | G p. 30 §B.2; `CLAUDE.md` §4 | RP |
| D-06 | **No se miden cotas sobre el dibujo** (no se escala el plano) | E P | Y §4.1(b) p. 12 | NA |

## E. Cotas y unidades

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| E-01 | Nota de unidades: "Todas las medidas están en milímetros, a menos que se indique lo contrario" (o pulgadas) | E P | Y §4.2.3 p. 13; Anexos 32-33 nota | NA/AX |
| E-02 | Sistema métrico preferente; pulgadas solo si el diseño lo justifica | E P H | G p. 27-28 | RP |
| E-03 | Valores en pulgadas dentro de un plano en mm llevan "IN" (o abreviatura declarada); valores en mm dentro de un plano en pulgadas llevan "mm" | E P | Y §4.2.4 p. 13 | NA |
| E-04 | mm: cero antes del punto si < 1; enteros sin punto ni ceros; sin ceros a la derecha; sin separadores de miles | P E | Y §4.3.1 p. 13 | NA |
| E-05 | Pulgadas: sin cero inicial (.500); mismos decimales que la tolerancia | P E | Y §4.3.2 p. 13 | NA |
| E-06 | Acotación decimal (las fracciones solo para tamaños nominales comerciales: tubería, perfiles, etc.) | P E | Y §4.3 p. 13 | NA |
| E-07 | Cada cota necesaria está presente; sin cotas duplicadas ni sobreacotación; se minimizan las cotas de referencia | P | Y §4.1(c) p. 12 | NA |
| E-08 | Cotas de referencia entre paréntesis | P E | Y §4.4.6 p. 15 | NA |
| E-09 | Si hay cota total, una intermedia se omite o se marca de referencia | P | Y §4.4.7 p. 15 | NA |
| E-10 | Cotas elegidas según función y ajuste, con una sola interpretación | P | Y §4.1(d) p. 12 | NA |
| E-11 | El plano no impone el método de fabricación, salvo que sea esencial para el requisito | P | Y §4.1(e) p. 12 | NA |
| E-12 | El símbolo de diámetro precede a todo valor de diámetro | P E | Y §4.5.1 p. 15 | NA |
| E-13 | Ángulos con símbolo de grado; los valores < 1° llevan 0° | P E | Y §4.2.5 p. 13 | NA |
| E-14 | Cotas fuera de escala (cuando no se actualiza la vista) subrayadas. Desde la aplicación 2.3, con un .idw se compara el valor de cada cota lineal o de diámetro con la distancia entre sus flechas a la escala de la vista (dato extraído del CAD, no medida sobre imagen) | P E | Y §4.4.9 p. 15 | NA |
| E-15 | Ensamble: medidas generales del ensamble o sistema y dimensiones para fabricación, manejo, traslado e instalación | E | G p. 28 (a.1) | RP |
| E-16 | Coherencia de unidades con el estilo de Inventor usado (ISO = mm; B = pulgadas) | E P | `04_plantillas_vigentes/REGLAS_PLANTILLAS.md` | RP |

## F. Tolerancias

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| F-01 | Cada característica está tolerada (directa, FCF, nota o tolerancia general del cajetín), salvo cotas de referencia, máx./mín. o de material comercial | P | Y §4.1(a) p. 12 | NA |
| F-02 | Tolerancias geométricas reguladas por ISO 2768 o ASME Y14.5 según el sistema de medidas, sin mezclar convenciones sin declararlo | E P | G p. 28; `CLAUDE.md` §5 | RP |
| F-03 | Si el plano se basa en ASME Y14.5, lo declara con su edición ("ASME Y14.5-2018") en el plano o en un documento referenciado | E P | Y §1.3 p. 1 | NA (ver C-05) |
| F-04 | Tolerancias en mm: unilateral con "0" sin signo; bilateral con igual número de decimales; límites uniformes | P | Y §5.3.1 p. 34 | NA |
| F-05 | Tolerancias en pulgadas: cota y tolerancias con igual número de decimales | P | Y §5.3.2 p. 34 | NA |
| F-06 | Piezas recubiertas o pintadas: indicar si las dimensiones aplican antes o después del recubrimiento | P | Y §5.4.1 p. 35 | NA |
| F-07 | No se inventan ajustes ni tolerancias funcionales sin requisitos: se formulan como pregunta | P | `CLAUDE.md` §7 | Criterio del piloto |

## G. Soldadura (fabricación soldada)

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| G-01 | Cotas y notas de soldadura donde se requiera | E P | G p. 28 (a.1, a.2) | RP |
| G-02 | Nota: los trabajos de soldadura cumplen AWS D1.1 (los anexos la citan como "última versión") | E P | Anexos 32 (nota 6), 33 (nota 4) | AX (HP: AWS no disponible; ver C-07) |
| G-03 | Proceso/electrodo cuando aplique (Anexo 32: arco eléctrico, bajo hidrógeno, 480 MPa (70 000 psi)) | E P | Anexo 32 nota 7 | AX |
| G-04 | Símbolos de soldadura legibles, con flecha a la junta, tamaño y tipo; "Típ." cuando se repite | E P | Anexo 33 (6/6, "Típ.") | AX (HP: AWS A2.4 no disponible) |
| G-05 | No se dimensiona ni se valida la resistencia de las soldaduras sin datos y análisis | E P | `CLAUDE.md` §7 | Criterio del piloto |

## H. Lista de partes y globos

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| H-01 | El ensamble incluye lista de partes, ferretería y componentes | E | G p. 28 (a.1) | RP |
| H-02 | Columnas: **Ítem / Cant. / Componente (Parte) / Descripción**, con título "Lista de partes para …" | E P | Anexos 32-33; estilos ISO español | AX |
| H-03 | Descripción con material y especificación (ej. "Acero ASTM A36, espesor 1/2 in"; tornillería: tipo, rosca, longitud, norma, grado) | E P | Anexos 32-33 | AX |
| H-04 | Partes con plano propio referenciadas ("Ver hoja 3 de 4") | E | Anexo 32 | AX |
| H-05 | Comerciales identificados por modelo o número de inventario ACP | E H | Anexo 32 (ítem 5, nota 8); Anexo 34 (modelo, fabricante "o similar aprobado") | AX |
| H-06 | Partes existentes identificadas como "Parte existente" | E P | Anexo 33 (ítem 3) | AX |
| H-07 | Cada globo corresponde a un ítem y viceversa; sin faltantes ni duplicados; las cantidades cuadran con la vista **solo si** la lista o el conjunto está completo | E | `CLAUDE.md` §7 | Criterio del piloto |
| H-08 | Ítems numerados de abajo hacia arriba, con la lista sobre el cajetín | E P | Anexos 32-33 | AX (preferencia de presentación) |

## I. Notas generales y abreviaturas

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| I-01 | Bloque "Notas generales" numerado | E P H | Anexos 32-34 | AX |
| I-02 | Nota de unidades (ver E-01) | E P | Anexos 32-33 | AX |
| I-03 | Nota de aristas: "Biselar y redondear todas las aristas y cantos vivos" | E P | Anexos 32-33 | AX |
| I-04 | Nota de verificación de dimensiones en campo cuando se interviene un equipo existente | E P | Anexo 32 (notas 4-5), Anexo 33 (nota 1) | AX |
| I-05 | Notas de instalación, operación y especificación técnica (ensamble) | E | G p. 28 (a.1) | RP |
| I-06 | Lista de abreviaturas usadas en el plano (ej. Típ., ℄, in.) dentro de las notas; las abreviaturas son coherentes con la Tabla 5 de la Guía | E P H | Anexos 32-34; G pp. 38-46 Tabla 5 | AX/RP |
| I-07 | Fuente Calibri y alturas impresas según la Tabla 3 (notas 2.5 mm; títulos 6.0 mm; escala 3.0 mm). **Ver C-03** | E P H | G p. 32 Tabla 3; Anexo 36 | RP |

## J. Pintura y protección anticorrosiva

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| J-01 | Procedimiento de preparación de superficie y aplicación del sistema anticorrosivo en el plano, según notas técnicas de INOA-AI | E (P si aplica) | G p. 28 (a.1) | RP |
| J-02 | Estructura del procedimiento: preparación de superficie (pasos), aplicación (capas, espesores), notas de equipo y colores (código) | E P | Anexo 33 | AX |
| J-03 | No se inventan espesores, productos ni colores: si faltan, se registran como datos a confirmar con INOA-AI | E P | `CLAUDE.md` §1, §7 | Criterio del piloto |

## K. Hidráulicos y neumáticos

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| K-01 | Simbología según la última versión de ISO 1219 | H | G p. 28 (b) | RP (HP: ISO 1219 no disponible) |
| K-02 | Esquema lógico del funcionamiento del circuito y diagrama | H | G p. 29 | RP |
| K-03 | Lista de partes con cantidades y descripción técnica | H | G p. 29 | RP |
| K-04 | Notas de instalación, preparación y operación (Anexo 34: "Operación", "Procedimiento de instalación", "Notas generales") | H | G p. 29; Anexo 34 | RP/AX |
| K-05 | Isométrico para instalación; vistas, secciones, detalles o explosión si se requiere | H | G p. 29; Anexo 34 | RP |
| K-06 | Mejora de un equipo existente: lista de planos de referencia de las piezas modificadas o reemplazadas | H | G p. 29 | RP |
| K-07 | Valores de ajuste (presión de alivio, tiempos) y componentes con modelo/fabricante "o similar aprobado" cuando corresponda | H | Anexo 34 | AX |

## L. Revisiones y trazabilidad

| ID | Verificación | Aplica | Fuente | Clas. |
|---|---|---|---|---|
| L-01 | La tabla de revisiones refleja los cambios respecto a la revisión anterior (descripción, fecha, responsables) | E P H | G p. 35 §5.2 | RP |
| L-02 | La revisión del cajetín coincide con la revisión registrada en `INDICE.md` | E P H | `CLAUDE.md` §10 | Criterio del piloto |
| L-03 | Cambios entre revisiones del mismo plano: comparar render rev N contra rev N-1 y verificar que cada cambio esté declarado | E P H | `CLAUDE.md` §9 | Criterio del piloto |
