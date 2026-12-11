# Revisión de Planos por Visión Artificial · versión 2.7.5

Aplicación de escritorio para Windows que apoya la revisión de planos de **Diseño de Máquinas** de la ACP. Lee el plano (Inventor `.idw`, PDF, imágenes o DXF), extrae su contenido (cajetín, vistas con su escala, cotas, tablas, notas, tolerancias y símbolos) y aplica la lista de verificación DM. Para cada parte del plano (cajetín, revisiones, lista de partes, notas, tolerancia general, vistas, cotas, globos, símbolos y zonas del marco) informa qué leyó, cómo y qué puntos de la lista la verifican. Verifica uno por uno los datos del cajetín, las fechas y las cotas; en un `.idw` compara cada cota con la longitud dibujada. En escaneos hace una segunda lectura por celdas, por recortes y con la hoja girada y ampliada. En escaneos y PDF, un detector de símbolos entrenado (red neuronal propia, ejecutada en el equipo) ubica globos, marcos GD&T, símbolos de dato, soldaduras y el símbolo de proyección. La lista DM se basa en:

- Guía para el desarrollo de planos 2025: §2.8, §B y Anexos 32 a 34.
- ASME Y14.5-2018.

Cada hallazgo trae lo que pide `CLAUDE.md` §7 del proyecto «Nuevo visor artificial»:

- evidencia y ubicación;
- consecuencia;
- fundamento y clasificación;
- corrección propuesta;
- prioridad (alta, media o baja);
- certeza (observable, inferencia o no verificable).

Los hallazgos quedan pendientes hasta que el revisor los valida. La aplicación **no emite dictámenes de conformidad**: entrega hallazgos y lo que no pudo comprobar.

Todo el procesamiento es local. Desde la 2.6 la aplicación se centra en lo esencial: **analizar los planos** y **revisar sus hallazgos** (ver «Pantallas»).

## Instalación

Ejecutar `salida\RevisionPlanos_Setup_2.7.5.exe`. Requiere Windows 10/11 de 64 bits; no pide permisos de administrador ni Python. Las bases de datos de versiones anteriores se migran solas: la 2.3 agrega los puntos B-10 y B-11 y actualiza E-14 si no se había editado; la 2.5 agrega a los hallazgos sus zonas precisas (columna `cajas`). Los análisis guardados antes de la 2.5 no traen la lectura OCR de contraste: aparece al reanalizarlos. La 2.6.1 deja inactiva la «Verificación general de planos» de la versión 1: leía el cajetín con el lector antiguo, que solo toma el título si lleva la etiqueta «TÍTULO»/«TITLE», y en los planos de la ACP (que lo escriben sin etiqueta) decía «No se encontró la etiqueta Título del plano». Los análisis hechos con ella conservan su lista; «Reanalizar» propone la Guía ACP 2025 (o elija «Planos históricos»). La 2.6.1 también reconoce «LISTADO DE PARTES…» como título de la lista de partes (H-02 decía «Lista sin título»). La 2.7.0 ubica en cada hoja el espacio de las revisiones (`rvp/revisiones.py`): la tabla de revisiones completa, con sus filas vacías, y la casilla REV. del cajetín; en «Cajetín y fechas» siempre aparecen las filas «Revisión» y «Tabla de revisiones» (vacía, con revisiones, solo casilla o no encontrada) y al elegirlas se marcan en la hoja. En el formato ACP 2025 (Anexos 32-33, Draga AAZ) «HOJA» y «TAMAÑO:» ya no se toman como columnas de la tabla de revisiones (el cajetín recupera «n DE N» y «A3»), la fila de firmas no se toma como tabla y un nombre partido en dos renglones («ING. EMERSON» / «BARAHONA») se une. Prueba: `pruebas/probar_revisiones.py` (seis formatos). La 2.7.1 dibuja los recuadros de los hallazgos y de las zonas con líneas delgadas que no engordan al acercarse (1 a 2 px de pantalla, pluma cosmética en `rvp/ui/visor.py`) y un poco por fuera de lo marcado; en las hojas anotadas del reporte (`vision.anotar`), 1 a 2 px por fuera de la caja. Antes el grosor era de píxeles de la hoja (×3 en el hallazgo elegido) y al acercarse a una cota chica la tapaba entre el 60 y el 100 %; ahora no pisa ningún píxel de la cota en las ocho zonas más chicas de los análisis reales, a ×1, ×2 y ×4. Los números de los hallazgos también tienen tamaño fijo en la pantalla (12 px, `ItemIgnoresTransformations`): `marcas.disponer` los reparte con la hoja entera a la vista (la escala de «Ajustar», contando la franja) y cada fila de números queda anclada a su recuadro, así al acercarse no crecen ni se separan de él. En esas ocho zonas la tinta del plano tapada por las marcas bajó 99 % a ×2 y 100 % a ×4; con la hoja entera, ningún número pisa a otro en los 35 análisis. La 2.7.2 agrega a la pestaña Cotas (y a las cotas del PDF, el Excel y el Markdown) la comprobación «Fracción» del punto E-06: esa regla se evalúa sobre la hoja entera («8 de 18 cotas en fracciones») y la pestaña mostraba «Correcto» o «Sin comprobaciones» en cotas que el hallazgo señala en la hoja. `reporte.con_fracciones` la agrega al mostrar cada cota en fracciones de pulgada (las mismas que cuenta `reglas_dm.v_fracciones`: sin roscas ni notas de agujero), con el número del hallazgo y su validación vigente: pendiente, confirmado o «requiere datos» queda «Revisar»; descartado (con el motivo) o aceptado por la tolerancia de fracciones de los planos históricos, «Correcto». No cambia lo guardado, así que vale para los análisis anteriores sin reanalizar; en los 37 análisis del usuario las cotas con la comprobación son exactamente las que cuenta E-06 en sus 48 hojas. Prueba: `pruebas/probar_fracciones.py`. La 2.7.3 toma en cuenta el plano de ejemplo «25119 - Yoke Panquiaco 2» (Inventor 2025, formato «Canal de Panamá», 2 hojas), con su verdad a mano en `pruebas/verdad/25119 Yoke Panquiaco hoja 1.json` y `… hoja 2.json` (`probar_reales.py` mide ahora cada hoja de un PDF de varias hojas con la clave `hoja`). Lectura: títulos de vista con la pieza antes de los dos puntos («Yoke Plate B: Vista Lateral»: en la hoja 2 se reconocían 3 de 9 vistas y la escala «1/8» de una vista pasaba por la del cajetín); ajuste con desviaciones apiladas entre paréntesis altos, cada pieza en su tramo (`acotado._ajuste_entre_parentesis`: «⌀8.68 H11 (+.01/-.00)» es una cota con tolerancia y no dos); soldaduras con los símbolos apilados en una raya vertical (`simbolos._pila_vertical`: sus «1/2», «1/4» y «45°» ya no son cotas en fracciones ni ángulos); la lista de abreviaturas bajo «6. Abreviaturas:» al ras del número es parte de la nota. Resultado: las dos hojas al 100 % en todas las partes medidas (9 y 42 cotas, 0 de más). Reglas: A-02 ya no toma «EQUIPO DE» del cargo «Equipo de Diseño de Máquinas» del cajetín (pasaba también en 5 hojas de la serie 5184), I-06 no revisa el recuadro del sello («TREJOS.»), la casilla de tamaño con una sola letra («B») es el formato ANSI, D-04 señala la casilla de escala en blanco cuando las vistas usan varias escalas y C-04 las vistas con el mismo título sin un identificador que las distinga («Filler Ring B: Vista Frontal» a 1 : 12 y a 1/8). Contraste OCR: la tabla de revisiones se compara por los encabezados de sus columnas, y un dato que el OCR de la hoja entera lee distinto se relee en el recorte de su zona (`contraste.releer_recortes`; los nombres subrayados del cajetín dejaban de leerse por la raya). Prueba: `pruebas/probar_yoke.py` (18 comprobaciones). La 2.7.4, a pedido del usuario, toma el «25119 - Yoke Panquiaco 2» como plano modelo de todos los análisis (`rvp/referencia.py`): el punto B-09, que antes quedaba «No verificable» por falta de la plantilla vigente, compara cada hoja con los 17 elementos del cajetín y de la hoja del modelo (título de tres renglones, encabezado de la ACP, casillas Dibujado, Diseñado, Verificado, Escala, Tolerancia, Fecha, Hoja «n de N» y Tamaño, Revisado, Presentado y Aprobado, tabla de revisiones con sus columnas, símbolo de proyección, notas generales y lista de partes con ITEM, CANTIDAD, PARTE, MATERIAL y DESCRIPCIÓN): en la Guía ACP 2025 lo que falta es un hallazgo y en los planos históricos queda como referencia (No aplica). El modelo aporta la forma, no los valores, y no tiene casilla de número de plano: A-03 lo sigue exigiendo. Los datos del cajetín se muestran en español y en inglés («Dibujado por / Drawn by», «Aprobado por / Approved by») en la pestaña «Cajetín y fechas» y en los reportes; los rótulos se leen en los dos idiomas (se agregaron «DISEÑÓ:», «ELABORÓ» y «PREPARED BY»). La pestaña nueva «Información general» (y su sección en el PDF, el Excel y el Markdown) resume el plano: archivo, número, título por hoja, equipo, hojas, tipo, formato, unidades, escalas, tolerancia, fecha y revisión; quién dibujó, diseñó, verificó, revisó, presentó y aprobó (con su cargo), el sello de idoneidad y si está firmado; lista de partes, materiales, peso, vistas, cotas, soldaduras, notas y normas citadas; el resultado y la comparación con el plano modelo. Cada análisis guarda además `sello`, `cargos` y `pesos`; en los análisis anteriores esos datos aparecen al reanalizar. Además, a pedido del usuario («que se enfoque en los errores… básate como prioridad en el panquiaco»): la lista de hallazgos muestra de entrada solo los errores y la hoja marca solo esos (el reporte señala solo los «Hallazgo»; validar los errores deja el plano validado); `referencia.PRACTICAS_MODELO` pasa a «No aplica» lo que el plano modelo hace (pulgadas E-02, escalas D-03, fuentes I-07, sin zonas B-02, lista numerada de arriba abajo H-08, vista 3D con escala C-07, sin edición de ASME Y14.5 F-03, sin notas de pintura J-01, tamaño de hoja B-01) y en planos en inglés I-06 acepta las abreviaturas de ASME Y14.38 (TYP, REF, THRU…); en los 29 archivos del usuario los hallazgos bajan de 866 a 718 (los que dejan de salir son esas prácticas; los errores siguen); N-05 ya no opina del material de las notas (el 5029-202 sigue con su bloque de notas duplicado); puntos nuevos de ingeniería mecánica: F-08 (desviaciones de los ajustes H/h/JS según ISO 286-1 Tabla 1, `rvp/ingenieria.py`) y E-17 (espesor de plancha de la lista de partes en las cotas de la pieza, o la pared de un anillo); N-01 suma tildes y eñes en hojas en español (`ortografia.tildes`, solo palabras que sin tilde no son otra), la nota sin espacio tras su número, la palabra repetida en notas y el nombre de pieza con otras mayúsculas. En el plano modelo quedan 12 hallazgos, todos errores: sin número de plano (A-03), casillas en blanco (B-03, D-04), sello sin firmar (B-08), vistas con el mismo título (C-04) y ortografía («Tip.», «1.Verificar», «Bearing plate»). Pruebas: `pruebas/probar_yoke.py` (31) y `pruebas/probar_ingenieria.py` (22). La 2.7.5 agrega D-07 (indicación del usuario): todas las escalas escritas, en cada vista y en el cajetín, con el formato «1:N» con dos puntos, como el plano modelo («Escala 1 : 18»); la que está escrita de otra forma («1/8», «1/4"=1'», «FULL SIZE») es un hallazgo con su equivalente («es 1:8»). En el plano modelo sale la «Escala 1/8» de la vista «Filler Ring B: Vista Frontal»; en la base del usuario, las «SCALE: 1/4» de los planos 5029 y las escalas en pulgadas y pies de los 5184. Pruebas: `probar_yoke.py` (33) y `probar_ingenieria.py` (24).

## Qué hace

| Paso | Detalle |
|---|---|
| Leer el `.idw` sin Inventor | `rvp/idw`: InventorLoader vendorizado con módulos sustitutos de FreeCAD. 31/31 planos 5029 idénticos a la lectura con FreeCAD (`pruebas/probar_idw.py`). |
| Reconstruir la hoja | `rvp/inventor.py`: marco, cajetín, vistas con su escala real, rayados, cotas, notas, globos, marcos GD&T, símbolos de dato, líneas de corte, soldaduras y tablas. Genera un PDF vectorial y el modelo del plano. |
| Leer PDF vectoriales | `rvp/documento.py` (2.4): AutoCAD escribe parte de las cifras, «±» y «°» como caracteres sin Unicode (U+FFFD); se recuperan por el número de glifo con el orden estándar de Macintosh (`fuentes.ORDEN_MAC`), solo si los demás caracteres de esa fuente cumplen ese orden. (2.3.1) Cada texto sale tal como está escrito en el PDF (tramos de `get_texttrace`), y solo se unen los tramos pegados sin espacio. La lectura por líneas de PyMuPDF juntaba textos vecinos de un mismo renglón («ESCALA: AS SHOWN FECHA: 24-JUN-2009», «DIS./VER.APROB.») y el cajetín perdía número, fecha, nombres y hoja. Los símbolos de la fuente AIGDT se pasan a Unicode («n» → ⌀, «`» → ±) y el texto fuera del papel se marca (N-03). Las cotas de un PDF se arman como en el `.idw`: valor, tolerancias apiladas, cantidad, prefijo, «TYP.», «REF.», «SEE NOTE 8» y textos sobrescritos «6X 5.000 (= 30.000)». |
| Enderezar y leer hojas sin texto | `rvp/orientacion.py` (2.4): en un PDF sin capa de texto, un escaneo o una imagen, se leen muestras de la hoja en los cuatro giros y se endereza la hoja entera si otro giro lee claramente más (los planos A-I-M y G-I-M con el dibujo girado dentro de una hoja vertical). `rvp/ocr.py`: OCR de Windows en dos resoluciones, en mosaicos de hasta 9 800 px y con hasta 3 procesos que quedan abiertos entre pedidos. |
| Extraer la estructura | (2.4) `rvp/zonas.py` reúne `tablas.py`, `notas.py`, `vistas.py`, `acotado.py` y `globos.py`; `estructura.py` saca las celdas de las líneas de un PDF vectorial, `marco.py` las zonas del marco y `unidades.py` las unidades con su origen. `rvp/zonas.py`: tablas (lista de partes, lista de planos, revisiones), notas numeradas, bloque de tolerancias, vistas (tipo, letra, escala declarada, subrayado), cotas con tolerancias y globos. `rvp/cajetin.py`: campos del cajetín. `rvp/revisiones.py` (2.7.0): espacio de las revisiones de cada hoja (tabla con sus filas vacías y casilla REV.) y revisión vigente. `rvp/simbolos.py`: símbolo de proyección (texto, vectores o detector) y objetos de Inventor. Tercer ángulo = círculos junto al extremo angosto del cono, como en los cajetines de los Anexos 32 y 33 de la Guía. |
| Leer mejor los escaneos | `rvp/relectura.py`: extrae de la imagen las líneas, el marco y las celdas de tablas y cajetín. Relee cada grupo de celdas sin las líneas, a tamaño real y al doble, y se queda en cada celda con la lectura de más palabras reconocibles. Así recupera las letras que tocan las líneas («Soporte», «Componente»), separa celdas que el OCR juntaba y conserva los rótulos tapados por firmas. Lee los textos cortos que el OCR de Windows no lee aislados (números de ítem y de globo, letras y números del margen) en filas de recortes con varios tamaños y votación. Lee además la hoja girada 90° a cada lado (cotas verticales, «600» leído de cabeza como «009») y, si el texto es pequeño, ampliada (tamaño «A3», cotas); de esas lecturas solo agrega lo que la primera no tenía. Un PDF escaneado con capa de texto de otro OCR se compara con el OCR de Windows y se usa la lectura con más palabras reconocibles. |
| Leer las fechas | `rvp/fechas.py`: día-mes-año con el mes en español o inglés («27-Ago-2024», «25 de junio de 2012»), mes-día-año en inglés («AUG. 27, 2009»), numéricas y mes-año. Corrige las confusiones del OCR («27-480-2024», «2O24») solo si el resultado es una fecha real. Decide el orden día/mes de las numéricas por la propia fecha o por otras de la hoja y marca las ambiguas. |
| Leer las cotas | `rvp/cotas.py`: valor, prefijo (⌀, R, ⌴, ↧), cantidad («4X»), rosca, notas («MIN.», «TÍP.»), tolerancias apiladas con su signo («77.750 +.000/-.015»), simétricas y cotas límite. En un `.idw` compara cada cota lineal o de diámetro con la distancia entre sus flechas a la escala de la vista (dato del CAD; en escaneos no se mide nada). En escaneos, ⌀ y ° leídos «@» u «o» se corrigen y los números de los símbolos de soldadura no cuentan como cotas. |
| Contrastar cada dato con el OCR | `rvp/contraste.py` y `documento._ocr_contraste` (2.5): en cada hoja con texto vectorial el OCR de Windows lee también la hoja impresa: el texto derecho en la hoja, el vertical con la hoja girada 90° y cada texto inclinado o de cabeza (cotas de AutoCAD alineadas con su línea de cota) recortado, enderezado y leído en una tira de recortes. Cada dato (campo del cajetín, fecha, revisión, fila de tabla, nota, tolerancia general, vista, cota y globo) queda con lo que el OCR lee en su zona: «Coincide», «Parecido», «Difiere» (el dato pasa a «Con dudas»: confirme que el texto del PDF es el que se ve impreso) o «Sin lectura». Si casi nada de la capa de texto coincide con lo impreso (fuente sin tabla de caracteres), la hoja se lee con el OCR; si hay muchos renglones impresos sin capa de texto (fuentes SHX de AutoCAD dibujadas con trazos), se agregan como «Inferido (OCR)» y la hoja pasa además por la segunda lectura de los escaneos, sin tocar el texto de la capa. El contraste no crea hallazgos ni cambia lo leído del PDF. Se puede desactivar en Configuración. |
| Verificar cada dato | `rvp/verificacion.py`: cada campo del cajetín, cada fecha, la tolerancia general y cada cota quedan «Correcto», «Revisar», «Con dudas» (lectura del OCR por confirmar) o «Sin dato», con sus comprobaciones. |
| Detectar símbolos en escaneos y PDF | `rvp/detector.py`: red neuronal propia (detección por centros, 0,86 M parámetros) exportada a ONNX y ejecutada con OpenCV DNN en mosaicos de 1536 px a 6 px/mm. Clases: globo, marco GD&T, símbolo de dato, soldadura y proyección en tercer o primer ángulo. Se aplica a hojas sin objetos de Inventor. Sus detecciones tienen certeza «Inferencia» y alimentan B-05 (proyección), F-02 (norma de GD&T), G-01 a G-04 (soldadura) y H-07 (globos con número leído). Entrenamiento y métricas en `entrenamiento/LEEME.md`. |
| Inventariar las partes | `rvp/partes.py`: por hoja, el estado de lectura de cada parte («Leída», «Leída con dudas», «No encontrada», «No aplica»), el método, lo que se leyó y el resumen de los puntos de la lista que la verifican. El estado describe la lectura, no el cumplimiento. |
| Verificar | `rvp/lista_dm.py`: los puntos de `LISTA_VERIFICACION_DM.md`, más los criterios del piloto B-10 (fechas), B-11 (coherencia del cajetín), N (calidad del texto) y M (juego). E-14 compara las cotas con lo dibujado. Perfiles «Guía ACP 2025» y «Planos históricos». Niveles «Automático», «Asistido» y «Guarda». `rvp/reglas_dm.py` contiene las reglas. |
| Cruzar el juego | `rvp/juego.py`, puntos M-01 a M-08: lista de planos contra planos incluidos, materiales (con la tabla de equivalencias `rvp/recursos/equivalencias_materiales.json`), referencias, revisiones, cajetín, autoincrementos al copiar filas, ensambles contra partes y ortografía repetida. |
| Comparar revisiones | `rvp/comparar.py` (L-03): si existe otra revisión del mismo número de plano, alinea las hojas, marca lo agregado y lo eliminado y comprueba que el cambio esté en la tabla de revisiones. |
| Revisar la ortografía | `rvp/ortografia.py`: diccionarios de inglés y español (Hunspell expandido, `assets/generar_diccionarios.py`) y lista técnica. Solo marca palabras con una corrección a una edición de distancia. |
| Marcar los hallazgos en la hoja | `rvp/marcas.py` (2.5): el visor y las hojas anotadas del reporte usan la misma disposición. Cada número de la lista de hallazgos aparece en la hoja: los de la misma zona comparten el recuadro y ponen sus números uno al lado del otro (antes se dibujaban encima y solo se veía el último); un hallazgo de varios elementos marca cada uno (cada cota en fracciones, cada abreviatura); ninguna etiqueta tapa a otra ni al recuadro de otro hallazgo, y los que no tienen zona (el marco entero, las fuentes, un texto fuera del papel, los del documento completo) van en una franja sobre la hoja. Un hallazgo que señala una ausencia (falta la nota de unidades, la de aristas o la norma) se marca en el bloque de notas, donde habría que agregarla. |
| Reportar | `rvp/reporte.py`: PDF, Excel y Markdown con la estructura de `06_resultados/_plantilla/REVISION_PLANTILLA.md`, más las tablas «Partes del plano», «Cajetín y fechas» y «Cotas» (en el PDF y el Markdown, solo las cotas para revisar o con dudas; en el Excel, todas). Desde la 2.5, columna «OCR (contraste)», tabla de los datos que el OCR lee distinto y hoja «Contraste OCR» del Excel con cada dato comparado. |

## Pantallas

Desde la 2.6 la aplicación tiene dos pantallas de trabajo y la configuración (`rvp/ui/analizar.py`, `rvp/ui/hallazgos.py`). Se quitaron el panel de revisión con sus indicadores, las listas de verificación, los proyectos, el aprendizaje, el «Acerca de», la revisión con IA y las pestañas de partes del plano, vistas, tablas, notas, globos, capas, información, historial y otras versiones. Lo que se lee de esas partes sigue en los reportes PDF y Excel, y las reglas siguen usándolo.

| Pantalla | Función |
|---|---|
| Analizar planos | Se arrastran los planos o una carpeta completa, se elige la lista de verificación («Guía ACP 2025» o «Planos históricos») y se analizan todos de una vez; con varios planos se revisa además el juego completo. Al terminar se abren los hallazgos. |
| Hallazgos | A la izquierda, los planos analizados con sus hallazgos de prioridad alta, media y baja y los que faltan validar. A la derecha, el plano elegido: arriba la hoja con el número de cada hallazgo (marcas.py), abajo la lista de hallazgos con su detalle y los botones para confirmar, descartar, pedir datos o dejar pendiente. Como apoyo, las pestañas «Cajetín y fechas» y «Cotas», con el origen de cada dato y su lectura OCR de contraste. Reportes PDF y Excel, reanalizar y eliminar. |
| Configuración | Usuario revisor, carpeta de datos, OCR (y lectura OCR de contraste), idioma del OCR y detector de símbolos. |

## Medición con planos reales (versión 2.4)

Cada valor de cada parte se transcribió a mano de los PDF (una lectura y una revisión independiente, reglas en `pruebas/verdad/LEEME.md`, sin revisión del senior) y se compara con lo que lee la aplicación (`pruebas/probar_reales.py`). Hay dos grupos:

- **Desarrollo (18 PDF, `pruebas/reales`):** 6 hojas 5806 de AutoCAD (inglés, mm), 3 PDF sin capa de texto con el dibujo girado (A-I-M-1000-3810, G-I-M-1000-3840 y el diagrama de Cocolí), los 3 escaneos de los Anexos 32-34 de la Guía y 6 hojas del juego 5184-0002-M (Inventor 2023, formato ACP 2025, español, pulgadas). Con estos se ajustó la lectura.
- **Control (4 hojas del juego 5184, `entrenamiento/control`):** no se usaron para ajustar; miden si la lectura sirve para hojas que el desarrollo no vio. Son del mismo juego: no prueban otros dibujantes ni otros formatos.

| Parte | Desarrollo, 2.3.1 | Desarrollo, 2.4.0 | Control, 2.3.1 | Control, 2.4.0 |
|---|---|---|---|---|
| Cajetín (campos) | 80 de 201 (40 %) | 193 de 201 (96 %) | 12.8 de 40 | 40 de 40 |
| Revisiones y sus responsables | 0 de 10 | 10 de 10 | — | — |
| Lista de partes (ítems) | 66 de 73 | 73 de 73 | 51 de 55 | 54 de 55 |
| Notas | 65 de 162 | 162 de 162 | 23 de 23 | 23 de 23 |
| Tolerancia general | 1.2 de 7 | 6.8 de 7 | 0 de 3 | 3 de 3 |
| Vistas / escalas | 42 / 19 de 120 / 118 | 120 / 118 | 6 / 4 de 34 | 34 / 34 |
| Cotas | 381 de 815 (47 %) | 812 de 816 (99.5 %) | 53 de 138 | 138 de 138 |
| Cotas leídas de más | 619 de 1 000 leídas | 0 de 815 | 174 de 227 | 0 de 139 |
| Globos | 136 de 175 | 175 de 175 | 55 de 60 | 60 de 60 |
| Zonas del marco | 90 de 188 | 188 de 188 | 36 de 36 | 36 de 36 |
| Símbolos (proyección, GD&T, soldaduras, datos) | 44 de 72 | 72 de 72 | 11 de 16 | 14 de 16 |
| Unidades | 8 de 17 | 17 de 17 | 4 de 4 | 4 de 4 |

Lo que falta en desarrollo: 7 campos del cajetín del Anexo 33 (escaneo a 150 ppp con firmas encima de los nombres) y 2 del Anexo 34, la clase «-mK» de la tolerancia del Anexo 33 y 4 cotas (escaneo y OCR). En control: el ítem 23D de una lista y una soldadura suelta en dos hojas. La columna de desarrollo 2.3.1 suma dos mediciones del código original con el mismo evaluador: los 12 PDF anteriores (hecha antes de unificar tres criterios de la verdad: renglón del proyecto, cotas de nivel y una cota por valor, por lo que puede diferir en unos pocos campos y cotas) y las 6 hojas 5184. Las mediciones del control están en `entrenamiento/control/mediciones`.

Cómo se trabajó: la primera ronda subió mucho los 12 PDF de entonces, pero el control mostró que no mejoraba las hojas 5184 (estaba ajustada a esos PDF). La segunda ronda se centró en el formato ACP 2025 y el control pasó a los valores de la tabla. Los hallazgos de la lista DM sobre estos PDF se vuelcan con `pruebas/hallazgos_reales.py`: bajaron los que nacían de malas lecturas (por ejemplo, de 18 a 11 en 5184-0002-M-0001), y todos siguen Pendientes de validar.

## Lectura OCR de contraste y marcas de los hallazgos (versión 2.5)

**Marcas.** En la 2.4.0 los hallazgos con la misma zona (cuatro puntos sobre el cajetín del 5029-207) dibujaban su número en el mismo lugar y solo se veía el último, y los que no tenían zona no aparecían en la hoja: de 14 hallazgos se veían 8, 10 y 11. Desde la 2.5 cada número de la lista aparece en la hoja, en el visor y en el reporte (`pruebas/probar_marcas.py`).

**Contraste.** Cada dato leído del texto de un PDF vectorial se compara con lo que el OCR lee impreso en su zona (`pruebas/probar_contraste.py`). En estos PDF la capa de texto es la que se imprime, así que la medición dice qué tanto se puede confiar en el contraste: un «Difiere» falso sería ruido para el revisor.

| PDF vectoriales | Datos comparados | Coinciden | Parecidos | Difieren | Sin lectura |
|---|---|---|---|---|---|
| Desarrollo (12 hojas 5184 y 5806) | 1 337 | 1 298 (97 %) | 7 | 0 | 32 (cotas cortas y números dentro de globos) |
| Control (4 hojas 5184) | 353 | 337 (95 %) | 5 | 1 (un globo) | 10 |

La primera versión del contraste leía solo el texto derecho y el vertical: en las hojas 5806 de AutoCAD 33 datos «diferían» porque sus cotas están escritas a 30°, 36° o 315°. Desde que cada texto inclinado se recorta, se endereza y se lee aparte, esas hojas coinciden en el 99,9 %. El contraste suma de 4 a 8 s por hoja.

**PDF que la aplicación no leía.** Para probar los dos casos en que la capa de texto no alcanza, `pruebas/pdf_sinteticos.py` convierte los 12 PDF vectoriales en:

- **mixto:** todo el texto dibujado con trazos (como las fuentes SHX de AutoCAD), salvo el del cajetín;
- **capa ilegible:** la hoja impresa igual, pero la capa de texto con las letras cambiadas, como un PDF con una fuente sin tabla de caracteres.

Sin la lectura de contraste, en el mixto se leía solo el cajetín y en la capa ilegible se leía texto sin sentido. Con ella (verdad de `pruebas/verdad`):

| Parte | Original | Mixto | Capa ilegible |
|---|---|---|---|
| Cajetín | 136 de 136 | 130,8 de 136 | 108 de 136 |
| Lista de partes | 62 de 62 | 32 de 62 | 28 de 62 |
| Cotas | 773 de 774 | 466 de 774 | 482 de 774 |
| Globos | 139 de 139 | 116 de 139 | 120 de 139 |
| Zonas del marco | 114 de 114 | 72 de 114 | 104 de 114 |
| Vistas | 95 de 95 | 69 de 95 | 69 de 95 |
| Notas | 119 de 119 | 34 de 119 | 40 de 119 |

Con estos cambios, los 18 PDF de desarrollo y las 4 hojas de control leen exactamente lo mismo que en la 2.4.0 (tabla de arriba): ninguna hoja real se tomó como mixta ni con capa ilegible.

En estos casos todo lo leído con OCR es «Inferido (OCR)» y los hallazgos son «Inferencia». La mayoría de las cotas «de más» son cotas mal leídas: el OCR de Windows lee las fracciones apiladas sin su espacio («1 3/8» como «13/8»). En las hojas reales, el texto impreso fuera de la capa (el sello de impresión de AutoCAD con la ruta del `.dwg` y la fecha, unos 13 renglones) no alcanza para tomar la hoja como mixta: se necesitan al menos 8 renglones y el 10 % de los textos de la capa.

## Resultado del piloto con el juego 5029 (CV2010, 30 planos `.idw`)

Son candidatos pendientes de validar por el senior. `pruebas/probar_dm.py` los usa como regresión.

| Plano | Punto | Hallazgo candidato |
|---|---|---|
| 5029-200 y 5029-218 | M-02, M-06 | La lista de planos dice «ASTM D2001 … G22» para el CYLINDER SEAL y el plano dice «ASTM D2000 … G21». La fila anterior tiene D2000/G21: posible arrastre de celdas. |
| 5029-200 | M-06 | «GRADE 90-60 → 90-61» y «UNS N°4400 → N°4401» en filas consecutivas. |
| 5029-200 | M-01 | El 5029-229 (ANODE BOLT) no aparece en la lista de planos. |
| 5029-200 | N-02 | «CYLINDER CLIP REVISAR PLANO» en la tabla de fijaciones. |
| 5029-208 | N-02 | Nota «3.WELD ?????» sin completar. |
| 5029-202 | N-03, N-05 | Un segundo bloque «GENERAL NOTES», fuera de la hoja, con acero JIS SCM435 de otro proyecto, frente a la nota de hierro gris ASTM A126. |
| 14 planos | N-01, M-08 | «DIMESIONAL TOLERANCES» en el bloque de tolerancias (error de plantilla). |
| 5029-229 | M-05 | El cajetín dice «CYLINDRICAL VALVES 2010» sin «CV». |
| 5029-201 | N-04 | Dibujado y verificado por la misma persona. |
| 5029-217 y 5029-218 | F-01, B-04 | Sin tolerancia general y 17 a 20 cotas sin tolerancia. |
| 17 planos | L-01, M-04 | Revisión en el nombre del archivo («- 09») y tabla de revisiones vacía. |
| 5029-206, 5029-207 y 5029-210 | E-14 | El valor escrito no coincide con lo dibujado a la escala de la vista: «1 5/8» dibujada 1 1/4 (1:4), «1 3/4» dibujada 1 3/8 (1:4) y «2 3/8» dibujada 2 1/2 (1:2). Cota sobrescrita o geometría desactualizada (versión 2.3; las otras 318 cotas comparadas coinciden). |

## Contenido del repositorio

| Ruta | Descripción |
|---|---|
| `RevisionPlanos.py` | Punto de entrada del ejecutable. |
| `rvp/` | Código de la aplicación (ver «Qué hace»). La versión 1 se conserva en `criterios.py`, `extraccion.py`, `vision.py`, `dxf.py` y `ocr.py`. |
| `rvp/idw/` | Lector `.idw` sin FreeCAD. `inventorloader/` es GPL-2.0 (ver `ORIGEN.txt` y `LICENSE`). |
| `rvp/recursos/` | Ícono, OCR de Windows, diccionarios, equivalencias de materiales, abreviaturas de la Tabla 5 de la Guía y modelo del detector (`detector/simbolos.onnx` con `clases.json`: umbrales, métricas y procedencia). |
| `entrenamiento/` | `control/`: hojas de control del juego 5184 con su verdad, que no se usaron para ajustar (`probar_reales.py --verdad entrenamiento\control\verdad`). `copia_trabajo.py`: copias aisladas del código para trabajar en paralelo (`crear`, `traer`, `borrar`; tienen enlaces a carpetas reales, no se borran a mano). Desarrollo del detector, sin incluirse en el instalador. Contiene las etiquetas sacadas de los `.idw`, los símbolos sintéticos, la red, el entrenamiento y la evaluación con OpenCV. Su entorno `.venv` (PyTorch con CUDA) está en D:. |
| `conversor_idw/` | Conversor `.idw` → PDF por lotes (versión anterior, con FreeCAD portable). |
| `pruebas/` | (2.4) `regresion.py` (todas las pruebas con un resumen), `probar_reales.py` (lectura por partes de PDF reales frente a su verdad transcrita a mano en `pruebas/verdad`; PDF en `pruebas/reales`), `hallazgos_reales.py` (hallazgos del análisis completo de esos PDF), `herramientas/ver_pdf.py` (texto y recortes ampliados para transcribir la verdad). Antes: `probar_motor.py` (muestras sintéticas), `probar_idw.py` (lector `.idw`), `probar_dm.py` (regresión del juego 5029), `probar_comparacion.py` (revisión B con una cota cambiada), `probar_detector.py` (escaneos simulados, símbolo de proyección vectorial y escaneado, y escaneos reales de los Anexos 32 y 33), `probar_partes.py` (lectura por partes de los Anexos 32, 33 y 34: 45 comprobaciones), `probar_fechas.py` (39 fechas y no fechas), `probar_cotas.py` (lectura de cotas y comparación con lo dibujado en los 30 planos), `probar_pdf.py` y `probar_escaneo.py` (PDF vectorial y escaneo simulado de cada plano 5029 frente a su `.idw`) y `probar_interfaz.py` (capturas). |
| `docs/` | Manual de usuario y su generador. |
| `Planos/` | `Planos.zip` (31 `.idw` recibidos) y `PDF/` (30 PDF reconstruidos). |
| `Nuevo visor artificial/` | Base de conocimiento del piloto: lista DM, criterios, decisiones, cobertura, normas y casos. |
| `respaldo_v1.0.0_2026-10-29.zip` | Código de la versión 1 antes de los cambios. |

## Compilación y pruebas

Requisitos: Python 3.12 con PySide6, PyMuPDF, OpenCV, NumPy, openpyxl, Pillow, olefile, fontTools y PyInstaller; e Inno Setup 6. Todos están instalados en este equipo.

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1            # pruebas, manual, ejecutable e instalador
powershell -ExecutionPolicy Bypass -File build.ps1 -SinRegresion
py -3.12 pruebas\regresion.py [--rapido]                     # todas las pruebas (~15 min; --rapido sin las largas)
py -3.12 pruebas\probar_reales.py [filtro] [--detalle]        # PDF reales frente a su verdad, parte por parte
py -3.12 pruebas\probar_reales.py --verdad entrenamiento\control\verdad   # hojas de control
py -3.12 pruebas\hallazgos_reales.py [filtro] [--todos]       # hallazgos del análisis completo de los PDF reales
py -3.12 pruebas\probar_contraste.py [filtro] [--reales carpeta] [--minimo 95]   # lectura OCR de contraste dato por dato
py -3.12 pruebas\pdf_sinteticos.py <salida> [filtro]          # PDF mixtos y con capa ilegible a partir de los reales
py -3.12 pruebas\probar_marcas.py                              # cada número de la lista en la hoja, sin etiquetas encimadas
py -3.12 pruebas\probar_revisiones.py                          # número y espacio de las revisiones en seis formatos (2.7.0)
py -3.12 pruebas\probar_dm.py                                  # regresión con los 30 planos 5029 (~100 s)
py -3.12 pruebas\probar_detector.py                            # detector de símbolos dentro de la aplicación
py -3.12 pruebas\probar_partes.py                              # lectura por partes de los escaneos reales (Anexos 32-34)
py -3.12 pruebas\probar_fechas.py                              # lectura y validación de fechas
py -3.12 pruebas\probar_cotas.py                               # cotas y comparación con lo dibujado (30 planos, ~60 s)
py -3.12 pruebas\probar_pdf.py [--todos]                       # PDF vectorial frente al .idw (10 planos; 30 con --todos)
py -3.12 pruebas\probar_escaneo.py [--todos]                   # escaneo simulado a 200 ppp frente al .idw (8 planos)
py -3.12 -I pruebas\probar_idw.py                              # lector .idw contra la lectura con FreeCAD
```

## Línea de comandos

```text
RevisionPlanos.exe --analizar <archivo|carpeta> --salida <carpeta> [--lista "históricos"] [--juego] [--numero 5029-211] [--revision B]
```

## Limitaciones conocidas

- **Qué tan general es la lectura:** está medida con 18 PDF de desarrollo de cinco orígenes y 4 hojas de control de uno de ellos (juego 5184). Un formato de cajetín, un dibujante o un CAD distintos pueden leerse peor. Conviene transcribir la verdad de algunas hojas de cada formato nuevo (`pruebas/verdad/LEEME.md`) y medirlas antes de confiar en la lectura. Abre cualquier PDF, pero la lista de verificación es de Diseño de Máquinas: en planos de otras disciplinas sus hallazgos no aplican.
- **Lectura OCR de contraste (2.5):** solo en PDF con texto vectorial; en un `.idw` el texto es el del CAD y en un escaneo lo leído ya es el OCR. Un «Difiere» pide mirar el plano, no prueba un error: el OCR de Windows puede leer mal una fracción apilada o un número dentro de un globo. Los PDF mixtos y con capa ilegible se probaron con PDF sintéticos hechos de los reales, no con planos que vinieran así; en ellos las notas y las cotas en fracciones se leen bastante peor que en un PDF normal.
- **Lector `.idw`:** se hizo por ingeniería inversa y se validó con 30 planos de un mismo origen (Inventor, 2009). Conviene recibir también el PDF oficial.
- **Puntos asistidos:** la suficiencia de vistas, el tercer ángulo, la sobreacotación y la soldadura requieren juicio del senior.
- **Conflictos pendientes:** C-01 a C-07 (`CONFIGURACION.md` §5) siguen sin decisión. Los puntos afectados se reportan como «Inferencia».
- **Escaneos:** el texto se lee con OCR de Windows, con la segunda lectura por celdas y recortes, y los símbolos con el detector. Para entrenar el detector no se marcó nada a mano: se usaron los 30 planos 5029 (Inventor, 2009) y símbolos sintéticos.
  - (2.4) En los Anexos 32-34 la lectura por partes está medida contra su verdad (ver «Medición con planos reales»). Lo que sigue sin leerse es del OCR: nombres bajo firmas y letra de 9 px en el Anexo 33. La tabla siguiente describe el estado de la 2.3.
  - Lectura por partes en los únicos escaneos reales de Diseño de Máquinas disponibles (Anexos 32, 33 y 34 de la Guía; valores esperados según la lectura visual del desarrollo, sin revisión del senior):

    | Parte | Anexo 32 (A3, 300 ppp) | Anexo 33 (A3 impreso en A4, 150 ppp) | Anexo 34 (ARCH E1, capa de otro OCR) |
    |---|---|---|---|
    | Cajetín | Número, título, escala, fecha, hoja, tamaño y nombres; firmas detectadas | Número, título, escala, fecha y tamaño (2.3); hoja sin leer; nombres con dudas | Número, título, fecha, hoja y nombres; «Aprobado» tapado por la firma |
    | Lista de partes | 8 filas; el ítem 4 sin número legible; encabezado «Parte» sin leer | 3 ítems completos | No lleva |
    | Revisiones, notas y tolerancia | Tabla vacía, 9 notas, ISO 2768-mK | Tabla vacía, 6 notas, ISO 2768 (clase sin leer) | Tabla vacía, 8 notas |
    | Vistas, globos y zonas | 2 vistas, 9 de 9 globos con número, zonas A-F y 1-8 | 9 vistas, 3 de 3 globos; zonas sin leer | 2 vistas, zonas A-E y 1-5 |
    | Cotas y fechas | «100»; fecha real | 585, 235 ×3, 200 y las verticales 585 y 600 (2.3); falta 12.7 y 98°; fecha corregida del OCR | Fecha «25 junio 2012» real |

  - Antes de la versión 2.2, en el Anexo 32 no se leían el número «SK-55-17», la lista de partes, la hoja, el tamaño, la tolerancia general, la tabla de revisiones ni las zonas, y la aplicación los reportaba como ausentes.
  - En hojas 5029 no vistas el detector encontró 101 de 102 globos, 12 de 13 marcos GD&T y 9 de 9 símbolos de dato. En los Anexos 32 y 33 encontró los 12 globos y los dos símbolos de tercer ángulo, pero ninguna de las soldaduras del Anexo 33. Detecta soldaduras con poca sensibilidad y confunde cotas giradas en recuadro con símbolos de dato (desde la 2.3 se descarta el símbolo de dato que tiene un número dentro).
  - Lo que el OCR no pudo leer queda «No verificable» y no como ausencia: letras de líneas de corte y de detalles, escalas ilegibles, encabezados de columna, globos y filas sin número, y la ortografía de textos leídos con OCR.
  - En hojas escaneadas ningún hallazgo es «Observable»: lo leído con OCR o visión queda como «Inferencia». Una copia a escala (un A3 impreso en A4, detectado por el tamaño que declara el cajetín) corrige las alturas de texto por su factor.
  - Detalle del detector en `entrenamiento/LEEME.md`. Sus detecciones son «Inferencia»; revise los símbolos en el reporte PDF («Globos y símbolos») antes de confiar en un conteo.
- **PDF y escaneos frente al `.idw` (juego 5029; el `.idw` es la referencia exacta):**

    | Dato | PDF vectorial (10 planos de muestra) | Escaneo simulado a 200 ppp (8 planos) |
    |---|---|---|
    | Campos del cajetín (número, título, escala, fecha, dibujó, diseñó, verificó, aprobó, hoja) | 90 de 90 (100 %) | 48 de 48 (100 %; 98 % en la 2.3.1) |
    | Puntos de la lista con el mismo resultado | 762 de 777 (98 %) | — |
    | Cotas del `.idw` leídas igual | 261 de 262 (2.4.0; 89 % en la 2.3.1) | 132 de 184 (72 %; 42 % en la 2.3.1): el OCR de Windows sigue confundiendo «⌀», «°» y barras de fracción en parte de las cotas |

  En PDF, lo que sigue distinto son sobre todo vistas sin título (el `.idw` las conoce por sus objetos; el PDF no) y la escala de esas vistas (C-04, D-01).
- **Cotas frente a lo dibujado:** solo con `.idw` y solo cotas lineales y de diámetro con dos flechas (318 + 3 de 546 cotas en el juego 5029); radios, ángulos, notas y cotas con una flecha no se comparan. El archivo no indica si una cota está subrayada.
- **Fechas:** una fecha numérica con día y mes intercambiables (03/04/2024) se lee como día/mes salvo que otra fecha de la hoja diga lo contrario, y queda marcada como ambigua.
- **Licencia:** InventorLoader es GPL-2.0; distribuir la aplicación fuera de la ACP implica cumplir esa licencia.
