# -*- coding: utf-8 -*-
"""Documento técnico - Capítulo 6: aplicación RevisionPlanos (versión 2.7.4, 03/12/2026)."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
CAP = "D:/Proyectos práctica JFUMAROLA/Planos visión artificial/docs/capturas/"
C = []
a = C.append

a(("h1", "6. SUBPROYECTO 4: APLICACIÓN DE REVISIÓN DE PLANOS"))
a(("h2", "6.1 Visión general y alcance"))
a(("p", "RevisionPlanos es una aplicación de escritorio para Windows que apoya la revisión de planos de Diseño de Máquinas de la ACP. Lee el plano (dibujo nativo de Inventor sin Inventor, PDF vectorial, PDF escaneado, imagen o DXF), extrae su contenido (cajetín, revisiones, vistas con su escala, cotas con tolerancias, tablas, notas, tolerancia general, globos, símbolos y zonas del marco), aplica la lista de verificación de Diseño de Máquinas y entrega hallazgos trazables que un revisor valida. La lista se basa en la «Guía para el desarrollo de planos» de 2025 de la ACP {cite:ACP_Guia} y en la norma ASME Y14.5-2018 {cite:ASME_Y145}."))
a(("p", "Cada hallazgo incluye su evidencia y ubicación, su consecuencia, su fundamento y la clasificación de este, una corrección propuesta, una prioridad (alta, media o baja) y una certeza (observable, inferencia o no verificable), y se marca con su número sobre la hoja. Los hallazgos nacen pendientes y el revisor los confirma, los descarta con motivo, pide datos o los deja pendientes. La aplicación no emite dictámenes de conformidad. Su alcance es la disciplina de Diseño de Máquinas, con tres tipos de plano: ensamble o mecanismo, partes, y sistemas hidráulicos o neumáticos; puede abrir planos de otras disciplinas, pero sus hallazgos no les aplican."))
a(("p", "La aplicación se rige por cinco principios: ningún dato sale del equipo; no se modifican los archivos CAD; las cotas de fabricación no se miden en píxeles; cada dato distingue lo escrito, lo extraído del CAD y lo inferido, y cada mejora se mide con una verdad transcrita a mano y con un control que nadie ajusta."))

# ------------------------------------------------------------------ 6.2 VERSIONES
a(("h2", "6.2 Versión final e historial"))
a(("p", "La versión final es la 2.7.4, compilada el 3 de diciembre de 2026: ejecutable de 9.9 MB e instalador de 92.9 MB, con un manual de usuario de 9 páginas. La Tabla {tab+1} presenta las quince versiones, cada una con su instalador."))
a(("tabla", "Historial de versiones de la aplicación de revisión de planos", [1000, 1300, 6340], ["Versión", "Fecha", "Cambios principales"], [
    ["1.0.0", "12/10/2026", "Lista general de verificación de planos; visión con OpenCV; OCR de Windows; DXF; revisión opcional con inteligencia artificial; interfaz con panel, listas y proyectos."],
    ["2.0.0", "29/10/2026", "Lector de Inventor sin Inventor; lista de Diseño de Máquinas como datos, con perfiles «Guía ACP 2025» y «Planos históricos»; juego; comparación de revisiones; esquema 2 de la base de datos."],
    ["2.1.0", "30/10/2026", "Detector de símbolos con red neuronal en ONNX ejecutada con OpenCV."],
    ["2.2.0", "30/10/2026", "Inventario de las partes de cada plano; segunda lectura de los escaneos por celdas y recortes."],
    ["2.3.0", "02/11/2026", "Verificación de cada dato del cajetín, fecha y cota; puntos de fechas y coherencia del cajetín; comparación automática de cotas con la geometría del CAD; hoja girada y ampliada en escaneos."],
    ["2.3.1", "02/11/2026", "Texto de los PDF tal como está escrito, por tramos; corrección de escaneos."],
    ["2.4.0", "11/11/2026", "Lectura por partes medida contra la verdad; orientación automática; caracteres de AutoCAD sin Unicode; cajetín ACP 2025 en español; escalas arquitectónicas; cotas en pies y pulgadas; globos alfanuméricos; soldaduras de Inventor."],
    ["2.5.0", "11/11/2026", "Marcas de los hallazgos sobre la hoja, el visor y el reporte; contraste OCR en PDF vectoriales."],
    ["2.6.0", "11/11/2026", "Interfaz reducida a «Analizar planos», «Hallazgos» y «Configuración»."],
    ["2.6.1", "12/11/2026", "Lista general de la versión 1 inactiva; título de la lista de partes reconocido."],
    ["2.7.0", "23/11/2026", "Espacio de revisiones de cada hoja; formato ACP 2025; documento de siguientes pasos."],
    ["2.7.1", "24/11/2026", "Recuadros finos y números de tamaño fijo."],
    ["2.7.2", "25/11/2026", "Comprobación de fracciones en las cotas y en los reportes."],
    ["2.7.3", "25/11/2026", "Plano de ejemplo de Inventor 2025; títulos de vista, ajustes con desviaciones, soldaduras apiladas y nuevas reglas."],
    ["2.7.4", "03/12/2026", "Plano modelo con 17 elementos; pestaña «Información general» bilingüe; vista de solo errores; nueve prácticas del modelo como «No aplica»; reglas F-08 (ajustes ISO 286-1) y E-17 (espesor de plancha); ortografía con tildes."],
], "Elaboración propia con base en los instaladores y el registro de cambios."))

# ------------------------------------------------------------------ 6.3 ARQUITECTURA
a(("h2", "6.3 Arquitectura"))
a(("p", "La aplicación es un programa de escritorio monolítico y local, escrito en Python y organizado en el paquete `rvp` de 48 módulos (1.47 MB de código). No usa servidor ni red. La Figura {fig+1} presenta sus capas y la Tabla {tab+1}, sus módulos principales."))
a(("fig", "Capas de la aplicación de revisión de planos", FIG + "fig_arq_planos.png", 6.0, "Elaboración propia."))
a(("tabla", "Módulos de la aplicación de revisión de planos", [2300, 6340], ["Módulo", "Responsabilidad"], [
    ["`app.py`, `motor.py`", "Arranque (interfaz o línea de comandos) y orquestación del análisis de un plano, de un juego y del reanálisis."],
    ["`documento.py`", "Carga cualquier formato y lo convierte en un documento de hojas: render, texto vectorial por tramos, trazos, OCR y contraste."],
    ["`idw/`, `inventor.py`", "Lector de dibujos de Inventor (biblioteca InventorLoader integrada) y reconstrucción de la hoja en PDF vectorial con sus objetos."],
    ["`dxf.py`, `imagenes.py`", "Lector de DXF de texto con render; lectura de imágenes."],
    ["`ocr.py`, `orientacion.py`, `relectura.py`, `contraste.py`", "OCR de Windows en mosaicos con procesos persistentes; detección del giro; segunda lectura de escaneos; comparación de cada dato del PDF con lo impreso."],
    ["`fuentes.py`", "Recuperación de caracteres de AutoCAD sin Unicode y conversión de la fuente de símbolos GD&T."],
    ["`estructura.py`, `zonas.py`, `tablas.py`, `notas.py`, `vistas.py`, `acotado.py`, `globos.py`, `marco.py`, `unidades.py`", "Celdas, tablas, notas y tolerancias, vistas con su escala, armado de cotas, globos, zonas del marco y unidades."],
    ["`cajetin.py`, `revisiones.py`, `cotas.py`, `fechas.py`", "Campos del cajetín bilingües, espacio de revisiones, interpretación de cotas y comparación con lo dibujado, y fechas."],
    ["`simbolos.py`, `detector.py`", "Símbolos vectoriales y de Inventor, y ejecución de la red del detector."],
    ["`lista_dm.py`, `reglas_dm.py`", "Lista de 103 puntos como datos y una función de verificación por punto."],
    ["`referencia.py`, `ingenieria.py`", "Plano modelo y reglas de ingeniería mecánica."],
    ["`verificacion.py`, `partes.py`, `juego.py`, `comparar.py`, `ortografia.py`", "Estado de cada dato, inventario de partes, cruces del juego, comparación de revisiones y ortografía."],
    ["`datos.py`, `modelos.py`, `modelo_plano.py`, `rutas.py`", "Base SQLite, clases de datos, modelo JSON del plano y configuración."],
    ["`reporte.py`, `marcas.py`", "Reportes PDF, Excel y Markdown y disposición de las marcas sin solapes."],
    ["`ui/`", "Ventana principal, pantallas, visor de la hoja, configuración, estilo y trabajo en segundo plano."],
], "Elaboración propia con base en el código fuente."))
a(("p", "El flujo de datos de un análisis es el siguiente: el revisor agrega los archivos; un hilo de trabajo crea el código del análisis y su carpeta, y copia allí el original; el documento se carga según su formato y cada hoja se renderiza a 150 ppp; se prepara cada hoja (cajetín, revisiones, tablas, notas, vistas, cotas, globos, zonas, unidades, símbolos y tipo de hoja); se busca la revisión anterior del mismo número; se evalúa cada punto activo de la lista y se aplican las prácticas del plano modelo; se calcula el estado de cada dato y el inventario de partes; se guardan el modelo del plano, los hallazgos ordenados y numerados, las hojas anotadas y el historial; si se pidió, se analiza el juego, y finalmente el revisor valida y genera los reportes."))

# ------------------------------------------------------------------ 6.4 TECNOLOGÍAS
a(("h2", "6.4 Lenguajes, marcos de trabajo y librerías"))
a(("tabla", "Tecnologías de la aplicación de revisión de planos", [2600, 1500, 4540], ["Tecnología", "Versión", "Uso"], [
    ["Python", "3.12", "Todo el código de la aplicación, las pruebas, el entrenamiento y los generadores de documentos {cite:Python}."],
    ["PySide6 (Qt 6, Qt Widgets)", "6.11.2", "Interfaz gráfica, visor de la hoja y trabajo en segundo plano; también capturas del manual sin pantalla {cite:Qt_PySide6}."],
    ["PyMuPDF", "1.27.2.3", "Lectura de PDF (texto por tramos, trazos, render), PDF reconstruido de Inventor, reportes PDF y manual {cite:PyMuPDF}."],
    ["OpenCV", "4.11 (instalada)", "Binarización, morfología, líneas, celdas, círculos y ejecución de la red ONNX {cite:OpenCV_Docs}."],
    ["NumPy", "1.26.4", "Matrices de imagen y cálculo numérico {cite:Harris20}."],
    ["openpyxl", "3.1.5", "Reporte en Excel {cite:openpyxl}."],
    ["Pillow", "12.3.0", "Dibujo de los números en las hojas anotadas e íconos."],
    ["olefile y fontTools", "0.47 y 4.47", "Contenedor OLE de los dibujos de Inventor; fuente de símbolos GD&T con tabla Unicode."],
    ["InventorLoader (integrado)", "—", "Lector de dibujos de Inventor por ingeniería inversa, con licencia GPL-2.0."],
    ["Diccionarios Hunspell", "—", "Listas de palabras en español e inglés para la ortografía."],
    ["SQLite", "Biblioteca estándar", "Base de datos local de análisis y hallazgos {cite:SQLite}."],
    ["OCR de Windows", "Windows 10/11", "Reconocimiento óptico de caracteres mediante PowerShell {cite:WinOCR}."],
    ["PyTorch y ONNX", "2.14.1 y 1.23.2", "Entrenamiento y exportación del detector, fuera del ejecutable {cite:Paszke19,ONNX}."],
    ["PyInstaller e Inno Setup", "6.22.3 y 6", "Ejecutable autónomo e instalador {cite:PyInstaller,InnoSetup}."],
], "Elaboración propia con base en el archivo de requisitos y el entorno de desarrollo."))

# ------------------------------------------------------------------ 6.5 LECTURA
a(("h2", "6.5 Lectura de los formatos y técnicas de análisis"))
a(("tabla", "Procesamiento de cada formato de entrada", [1900, 4400, 2340], ["Formato", "Procesamiento", "Certeza"], [
    ["Inventor (.idw)", "Se abre el contenedor OLE con el lector integrado; se reconstruye la hoja desde sus segmentos de geometría y de anotaciones, y se genera un PDF vectorial y el modelo del plano con vistas a escala real, cotas con flechas, globos, GD&T, soldaduras y tablas.", "Alta: datos exactos del CAD."],
    ["PDF vectorial", "Cada texto se toma tal como está escrito, por tramos; se recuperan los caracteres de AutoCAD sin Unicode y los símbolos GD&T; las celdas salen de las líneas; el OCR lee la hoja impresa y compara cada dato (contraste).", "Alta; lo leído por OCR es inferencia."],
    ["PDF escaneado o imagen", "Se busca la orientación en cuatro giros; el OCR de Windows lee en dos resoluciones y en mosaicos; una segunda lectura recorre celdas, recortes con votación y la hoja girada y ampliada; el detector busca los símbolos.", "Media: todo es inferencia."],
    ["DXF de texto", "Lector propio de capas, bloques, atributos, encabezado y 17 tipos de entidad, con render.", "Alta."],
], "Elaboración propia con base en el código y el manual."))
a(("tabla", "Técnicas de visión artificial y de análisis empleadas", [3000, 3640, 2000], ["Técnica", "Dónde se aplica", "Tipo"], [
    ["Lectura directa de la estructura del CAD", "Dibujos de Inventor", "Ingeniería inversa"],
    ["Extracción de texto vectorial y geometría de líneas", "PDF vectoriales", "Determinista"],
    ["OCR de Windows en mosaicos y en dos resoluciones", "Escaneos, imágenes y contraste", "OCR del sistema"],
    ["Binarización de Otsu {cite:Otsu79}, morfología, líneas, celdas y círculos de Hough", "Escaneos e imágenes", "Procesamiento de imágenes {cite:Szeliski22}"],
    ["Contraste: similitud entre el dato del PDF y lo impreso (coincide ≥ 0.88; parecido ≥ 0.68)", "PDF vectoriales", "OCR y comparación"],
    ["Red convolucional de detección por centros con pirámide de rasgos", "Escaneos y PDF sin objetos del CAD", "Aprendizaje profundo"],
    ["Gramáticas y expresiones regulares para cotas, tolerancias, ajustes, roscas, fechas y unidades", "Todos los formatos", "Análisis léxico"],
    ["Comparación de cada cota con la longitud dibujada (distancia entre flechas por la escala de la vista)", "Dibujos de Inventor", "Geométrica"],
    ["Sistema de reglas de la lista de verificación", "Todos los formatos", "Basado en reglas"],
    ["Diccionarios y corrección a una edición de distancia", "Notas, títulos y tablas", "Léxica"],
], "Elaboración propia."))
a(("p", "La certeza de cada hallazgo depende del origen del dato: lo leído del CAD o del texto vectorial es «observable»; lo leído con OCR o con el detector es «inferencia», y en hojas escaneadas o mixtas ningún hallazgo es observable y su confianza se limita a 60."))

# ------------------------------------------------------------------ 6.6 DETECTOR
a(("h2", "6.6 Detector de símbolos con red neuronal"))
a(("p", "El detector reconoce seis clases de símbolos: globo, marco de tolerancia geométrica, símbolo de dato, soldadura y símbolo de proyección de tercer y de primer ángulo. Es una red convolucional diseñada para este proyecto, con un codificador de cinco bloques, una pirámide de rasgos {cite:Lin17FPN} y tres cabezas que predicen, cada 4 píxeles, un mapa de calor por clase, el tamaño y el desplazamiento del centro, según el enfoque de detección por centros {cite:Zhou19}. La Figura {fig+1} la representa."))
a(("fig", "Arquitectura de la red del detector de símbolos", FIG + "tec_red_planos.png", 6.2, "Elaboración propia con base en el código de la red."))
a(("tabla", "Características del detector de símbolos", [3000, 5640], ["Aspecto", "Detalle"], [
    ["Parámetros", "860 250 entrenables; solo operaciones que ejecuta OpenCV DNN (convolución, normalización por lotes, ReLU, interpolación, suma, sigmoide y concatenación)."],
    ["Entrada en la aplicación", "Hoja a 6 px/mm (unos 150 ppp), tinta invertida y normalizada, mosaicos de 1536 px con 320 px de solape."],
    ["Pérdida", "Focal de detección por centros sobre el mapa de calor (α = 2, β = 4) {cite:Lin17Focal,Zhou19} y L1 sobre tamaño y desplazamiento."],
    ["Datos reales", "30 hojas de un juego de planos de Inventor, con etiquetas obtenidas automáticamente de los objetos del CAD: 24 para entrenar y 6 para validar."],
    ["Datos sintéticos", "Globos, marcos GD&T, símbolos de dato, soldaduras y símbolos de proyección dibujados por programa con 15 fuentes y variaciones de tamaño, grosor, orientación y composición."],
    ["Entrenamiento", "PyTorch con optimizador AdamW {cite:Loshchilov19}, tasa de aprendizaje de 2e-3 con programa de un ciclo, precisión mixta, 45 épocas de 4000 muestras en lotes de 16, en GPU; la mejor época fue la 15."],
    ["Exportación", "ONNX, opset 13, entrada fija de 1 × 1 × 1536 × 1536; diferencia máxima entre OpenCV y PyTorch de 3.05e-5."],
    ["Decodificación", "Máximos locales sobre el umbral de cada clase, hasta 200 por clase y mosaico, y supresión de no máximos con IoU 0.5."],
], "Elaboración propia con base en el código y los registros de entrenamiento."))
a(("tabla", "Resultados del detector en hojas de validación y en símbolos sintéticos", [3000, 1100, 1100, 1100, 1170, 1170], ["Conjunto y clase", "Verdad", "Aciertos", "Falsas", "Precisión", "Sensibilidad"], [
    ["Hojas · globo", "102", "101", "1", "0.990", "0.990"],
    ["Hojas · marco GD&T", "13", "12", "1", "0.923", "0.923"],
    ["Hojas · símbolo de dato", "9", "9", "1", "0.900", "1.000"],
    ["Sintético · globo", "281", "250", "19", "0.929", "0.890"],
    ["Sintético · marco GD&T", "194", "175", "11", "0.941", "0.902"],
    ["Sintético · símbolo de dato", "195", "177", "3", "0.983", "0.908"],
    ["Sintético · soldadura", "162", "73", "3", "0.961", "0.451"],
    ["Sintético · proyección de tercer ángulo", "124", "119", "0", "1.000", "0.960"],
    ["Sintético · proyección de primer ángulo", "117", "116", "1", "0.991", "0.991"],
], "Elaboración propia con base en el informe de validación del modelo."))
a(("p", "En las hojas de validación la precisión agregada fue de 0.976 y la sensibilidad, de 0.984; en los símbolos sintéticos, de 0.961 y 0.848. La debilidad principal está en las soldaduras, que el detector reconoce con sensibilidad baja, y en la confusión de cotas giradas dentro de un recuadro con símbolos de dato. Dos intentos anteriores sirvieron para corregir el etiquetado de los globos agrupados y para incorporar grupos de globos sintéticos."))

# ------------------------------------------------------------------ 6.7 LISTA Y REGLAS
a(("h2", "6.7 Lista de verificación y reglas"))
a(("p", "La lista de Diseño de Máquinas se define como datos: cada punto tiene su código, sección, descripción, tipos de plano a los que aplica, fuente, clasificación, nivel, tipo de verificación, prioridad y parámetros por perfil. La Tabla {tab+1} presenta su composición."))
a(("tabla", "Composición de la lista de verificación de Diseño de Máquinas", [3240, 1350, 1350, 1350, 1350], ["Sección", "Puntos", "Automático", "Asistido", "Guarda"], [
    ["A. Identificación", "5", "2", "3", "0"],
    ["B. Hoja y cajetín", "11", "10", "1", "0"],
    ["C. Vistas y cortes", "9", "4", "5", "0"],
    ["D. Escalas", "6", "3", "2", "1"],
    ["E. Cotas y unidades", "17", "11", "5", "1"],
    ["F. Tolerancias", "8", "7", "0", "1"],
    ["G. Soldadura", "5", "2", "2", "1"],
    ["H. Lista de partes", "8", "6", "2", "0"],
    ["I. Notas", "7", "6", "1", "0"],
    ["J. Pintura", "3", "2", "0", "1"],
    ["K. Hidráulica", "7", "2", "5", "0"],
    ["L. Revisiones", "3", "3", "0", "0"],
    ["N. Calidad del texto", "5", "5", "0", "0"],
    ["M. Juego de planos", "8", "8", "0", "0"],
    ["Revisión con inteligencia artificial (inactiva)", "1", "0", "1", "0"],
    ["**Total**", "**103**", "**71**", "**27**", "**5**"],
], "Elaboración propia con base en la definición de la lista."))
a(("p", "La lista tiene dos perfiles: «Guía ACP 2025 (planos nuevos)», con 101 puntos activos, y «Planos históricos», con 95, que no exige prácticas que no regían cuando se dibujaron los planos antiguos. Cada punto se evalúa con una función específica; en total hay 73 funciones de verificación por hoja y 8 de cruce del juego."))
a(("bullets", [
    "**Plano modelo:** desde la versión 2.7.4, cada hoja se compara con 17 elementos del cajetín y de la hoja de un plano real tomado como modelo (título, encabezado, casillas de responsables, escala, tolerancia, fecha, hoja, tamaño, tabla de revisiones, símbolo de proyección, notas y lista de partes); nueve prácticas que el modelo sigue se marcan como «No aplica».",
    "**Ingeniería mecánica:** el punto F-08 verifica las desviaciones de los ajustes H, h y JS según ISO 286-1 {cite:ISO286}, y el E-17 comprueba que el espesor de plancha de la lista de partes aparezca en las cotas de la pieza.",
    "**Cotas frente a lo dibujado:** en dibujos de Inventor, cada cota lineal o de diámetro con dos flechas se compara con la longitud dibujada multiplicada por la escala de la vista.",
    "**Ortografía:** diccionarios en español e inglés con términos técnicos, corrección a una edición de distancia, tildes y eñes, palabras repetidas y abreviaturas de la Guía y de ASME Y14.38.",
    "**Juego de planos:** cruces de la lista de planos, materiales, referencias, revisiones, proyecto, numeraciones, listas de partes de los ensambles y ortografía repetida.",
    "**Comparación de revisiones:** alineación de las hojas de dos revisiones del mismo número y detección de cambios no declarados.",
]))

# ------------------------------------------------------------------ 6.8 INTERFAZ
a(("h2", "6.8 Interfaz de usuario"))
a(("p", "La interfaz usa Qt Widgets con estilo propio (fuente Segoe UI y azul institucional). La ventana principal tiene una barra lateral con tres pantallas, descritas en la Tabla {tab+1}; el análisis se ejecuta en un hilo aparte con barra de progreso y cancelación."))
a(("tabla", "Pantallas de la aplicación de revisión de planos", [2200, 6440], ["Pantalla o pestaña", "Función"], [
    ["Analizar planos", "Agregar archivos o carpetas (también arrastrándolos), elegir la lista de verificación, indicar si se revisa el juego completo, analizar y ver el resultado de cada plano."],
    ["Hallazgos: lista de planos", "Planos analizados con su número de hallazgos por prioridad y pendientes; los juegos aparecen como filas propias."],
    ["Hallazgos: encabezado y visor", "Resultado del análisis, conteos por prioridad, botones para abrir el original, reanalizar y generar Excel o PDF; visor de la hoja con zoom y los números de los hallazgos en el color de su prioridad."],
    ["Pestaña Hallazgos", "Filtros por resultado (por omisión, solo errores), prioridad y hoja; tabla de hallazgos; detalle con evidencia, ubicación, consecuencia, corrección y fundamento; botones Confirmar, Descartar, Requiere datos y Pendiente, con motivo obligatorio para descartar o pedir datos."],
    ["Pestaña Información general", "Datos del plano en español e inglés: archivo, número, título, equipo, hojas, tipo, formato, unidades, escalas, responsables con su cargo y sello, partes, materiales, peso, vistas, cotas y comparación con el plano modelo."],
    ["Pestaña Cajetín y fechas", "Cada dato del cajetín con su valor, origen, lectura OCR, estado y comprobaciones, y la tabla de revisiones."],
    ["Pestaña Cotas", "Cada cota con su tipo, estado, lectura OCR y comprobaciones, incluida la de fracciones, y el resumen frente a lo dibujado."],
    ["Configuración", "Usuario revisor, carpeta de datos, uso del OCR, del contraste y del detector, e idioma del OCR."],
], "Elaboración propia con base en el código y el manual."))
a(("fig", "Pantalla de hallazgos con el visor de la hoja", CAP + "hallazgos.png", 6.0, "Captura de la versión 2.7.4."))
a(("p", "Las marcas de los hallazgos se disponen sin solaparse, con recuadros finos y números de tamaño fijo, y una franja superior reúne los hallazgos que no tienen una zona en la hoja. La aplicación también puede usarse desde la línea de comandos para analizar archivos o carpetas y generar todos los reportes, incluido el de formato Markdown."))

# ------------------------------------------------------------------ 6.9 DATOS
a(("h2", "6.9 Datos y persistencia"))
a(("p", "La configuración se guarda en un archivo JSON en la carpeta de datos local del usuario. Cada análisis tiene su carpeta con la copia del original, las hojas renderizadas, las hojas anotadas y el archivo `modelo.json` con todo lo leído de cada hoja. Los análisis, los hallazgos y su validación se guardan en una base SQLite de esquema versión 2, que se migra sola al actualizar la aplicación; la Tabla {tab+1} describe sus tablas."))
a(("tabla", "Tablas de la base de datos local", [1700, 6940], ["Tabla", "Contenido"], [
    ["meta", "Versión del esquema y lista predeterminada."],
    ["listas y criterios", "Listas de verificación y sus puntos: código, tipo, categoría, descripción, prioridad, parámetros JSON, fuente, clasificación, nivel y tipos de plano."],
    ["proyectos", "Proyectos opcionales para agrupar análisis."],
    ["analisis", "Un registro por plano o juego: código, archivo, hojas, número y revisión declarados, tipo de plano, usuario, fecha, duración, estado, resultado, conteos por prioridad, datos leídos por hoja (JSON) y enlace a la revisión anterior."],
    ["hallazgos", "Un registro por hallazgo: análisis, número, hoja, punto, prioridad, resultado, evidencia, ubicación, recuadro, corrección, confianza, certeza, fundamento, validación, motivo, usuario y fecha de validación."],
    ["historial", "Eventos de cada análisis y de cada validación."],
    ["base_verdad", "Reservada para la validación del revisor de mayor experiencia."],
], "Elaboración propia con base en el esquema de la base de datos."))
a(("p", "La validación del revisor no reentrena la aplicación: los motivos de los descartes se analizan para ajustar las reglas en versiones posteriores. Reanalizar un plano borra su validación, por lo que la aplicación lo advierte antes de hacerlo."))

# ------------------------------------------------------------------ 6.10 REPORTES
a(("h2", "6.10 Reportes"))
a(("bullets", [
    "**PDF:** documento apaisado con aviso, resumen sin dictamen, información general bilingüe, partes del plano, cajetín y fechas, cotas para revisar, hallazgos activos, lo que aprende el autor, lo no comprobado, aciertos, no aplica, descartados, lista aplicada, datos leídos por hoja, método y límites, historial y una imagen por hoja con los hallazgos numerados.",
    "**Excel:** hasta 14 hojas: resumen, información general, hallazgos (24 columnas), partes del plano, lectura de las hojas, cajetín y fechas, revisiones, cotas, tablas, notas, vistas, globos y símbolos, contraste OCR e historial.",
    "**Markdown y resumen JSON:** desde la línea de comandos, con la estructura de la plantilla de revisión de la base de conocimiento del piloto.",
    "**Hojas anotadas:** imágenes JPEG con los recuadros y los números de los hallazgos no descartados.",
]))

# ------------------------------------------------------------------ 6.11 EMPAQUETADO
a(("h2", "6.11 Empaquetado y despliegue"))
a(("p", "La compilación se automatizó en un script de PowerShell de siete pasos: genera el ícono y los planos de ejemplo; ejecuta las pruebas del motor y de fechas (si fallan, se detiene); compara el lector de Inventor con su referencia; ejecuta la regresión completa (si falla, se detiene); genera el manual con capturas reales tomadas sin pantalla; crea el ejecutable con PyInstaller {cite:PyInstaller} en modo de ventana, incluyendo el modelo ONNX, los diccionarios y el lector integrado con su licencia, y crea el instalador con Inno Setup {cite:InnoSetup}."))
a(("p", "El instalador, en español, instala la aplicación para el usuario actual sin permisos de administrador en Windows 10 u 11 de 64 bits, con accesos directos a la aplicación, al manual y a los planos de ejemplo. Los análisis se guardan en la carpeta de datos local del usuario y se conservan al actualizar. El lector de Inventor integrado tiene licencia GPL-2.0, lo que debe considerarse si la aplicación se distribuyera fuera de la institución."))

# ------------------------------------------------------------------ 6.12 PRUEBAS
a(("h2", "6.12 Pruebas"))
a(("p", "La regresión agrupa dieciocho pruebas que se ejecutan cada una en su propio proceso; cinco de ellas son largas y pueden omitirse en una ejecución rápida. La Tabla {tab+1} las presenta."))
a(("tabla", "Pruebas automatizadas de la aplicación de revisión de planos", [700, 4400, 3540], ["N.º", "Prueba", "Qué valida"], [
    ["1", "Fechas", "Lectura e interpretación de fechas en español e inglés."],
    ["2", "Marcas", "Disposición de los números y recuadros sin solapes."],
    ["3", "Títulos", "Títulos del cajetín y de la lista de partes."],
    ["4", "Revisiones", "Número y espacio de las revisiones en seis formatos."],
    ["5", "Cotas", "Comparación de cotas con lo dibujado en 30 dibujos de Inventor."],
    ["6", "Fracciones", "Comprobación de fracciones en las cotas."],
    ["7", "Juego de prueba", "Hallazgos esperados en el juego de 30 planos."],
    ["8", "Plano de Inventor 2025", "Lectura y hallazgos del plano modelo de dos hojas."],
    ["9", "Ingeniería y ortografía", "Reglas de ajustes, espesores y ortografía."],
    ["10", "Partes del plano", "Lectura de los planos de los anexos de la Guía."],
    ["11", "PDF reales", "Lectura de 18 PDF frente a su verdad transcrita."],
    ["12", "Motor", "Análisis de punta a punta con planos de ejemplo."],
    ["13", "Comparación", "Comparación de revisiones."],
    ["14", "Interfaz", "Pantallas y capturas sin pantalla."],
    ["15", "Contraste", "Lectura OCR de contraste en las hojas de control (mínimo 95 %)."],
    ["16", "Detector", "Detección de símbolos en hojas de prueba."],
    ["17", "PDF frente a Inventor", "Diez PDF frente al dibujo nativo."],
    ["18", "Escaneos frente a Inventor", "Ocho escaneos simulados frente al dibujo nativo."],
], "Elaboración propia con base en el script de regresión."))
a(("p", "Las verdades usadas son la transcripción a mano de 20 hojas de PDF reales, 4 hojas de control que no se usaron para ajustar, el dibujo nativo de Inventor como referencia exacta de los PDF y de los escaneos simulados, y la lectura de otra herramienta como referencia del lector de Inventor. La última corrida completa registrada (12 de noviembre, 14 pruebas) terminó con todas las pruebas aprobadas; el documento de siguientes pasos de la versión 2.7.0 informa 15 de 15 pruebas aprobadas."))

# ------------------------------------------------------------------ 6.13 MÉTRICAS
a(("h2", "6.13 Métricas"))
a(("tabla", "Lectura de planos reales frente a la verdad transcrita a mano", [2400, 2080, 2080, 2080], ["Parte", "Desarrollo 2.3.1", "Desarrollo 2.4.0 (18 PDF)", "Control 2.4.0 (4 hojas)"], [
    ["Cajetín (campos)", "80 de 201 (40 %)", "193 de 201 (96 %)", "40 de 40"],
    ["Revisiones y responsables", "0 de 10", "10 de 10", "—"],
    ["Lista de partes (ítems)", "66 de 73", "73 de 73", "54 de 55"],
    ["Notas", "65 de 162", "162 de 162", "23 de 23"],
    ["Vistas y escalas", "42 y 19 de 120 y 118", "120 y 118", "34 y 34"],
    ["Cotas", "381 de 815 (47 %)", "812 de 816 (99.5 %)", "138 de 138"],
    ["Cotas leídas de más", "619 de 1000", "0 de 815", "0 de 139"],
    ["Globos", "136 de 175", "175 de 175", "60 de 60"],
    ["Zonas del marco", "90 de 188", "188 de 188", "36 de 36"],
    ["Símbolos", "44 de 72", "72 de 72", "14 de 16"],
], "Elaboración propia con base en los registros de pruebas."))
a(("bullets", [
    "**Contraste OCR:** en 12 hojas de desarrollo, 1298 de 1337 datos coinciden (97 %); en las 4 hojas de control, 337 de 353 (95 %).",
    "**PDF y escaneos frente al dibujo nativo:** cajetín 90 de 90 en PDF y 48 de 48 en escaneos simulados; cotas 261 de 262 en PDF y 132 de 184 (72 %) en escaneos.",
    "**Cotas frente a lo dibujado:** 319 coinciden, 3 no coinciden y 224 no se pueden comparar, de 546 cotas en 30 dibujos.",
    "**Censo de 88 hojas (versión 2.7.0):** número de plano y espacio de revisiones ubicados en 88 de 88.",
    "**Rendimiento:** 10 s por plano en promedio, 26 s como máximo y unos 5 minutos por un juego de 30 planos.",
    "**Efecto de la versión 2.7.4:** en 29 archivos del usuario, los hallazgos bajaron de 866 a 718; en el plano modelo quedan 12 hallazgos, todos errores reales.",
]))

# ------------------------------------------------------------------ 6.14 LIMITACIONES
a(("h2", "6.14 Limitaciones conocidas y siguientes pasos"))
a(("bullets", [
    "**Generalidad de la lectura:** medida con 18 PDF de cinco orígenes y 4 hojas de control; otros formatos de cajetín u otros CAD pueden leerse peor y conviene transcribir la verdad de algunas hojas de cada formato nuevo.",
    "**Escaneos:** el OCR confunde el símbolo de diámetro, el de grados y las barras de fracción, y pierde caracteres en celdas pequeñas; en una hoja escaneada ningún hallazgo es observable.",
    "**Detector:** entrenado sin marcas manuales; baja sensibilidad en soldaduras y confusión de cotas giradas en recuadro con símbolos de dato.",
    "**Comparación con lo dibujado:** solo en dibujos de Inventor y en cotas lineales o de diámetro con dos flechas.",
    "**Validación:** ningún punto está aún validado por un revisor de mayor experiencia; los conflictos entre fuentes siguen pendientes de decisión.",
    "**Lector de Inventor:** desarrollado por ingeniería inversa y validado con 30 planos de un solo origen; conviene recibir también el PDF oficial.",
    "**Instalador:** no está firmado, por lo que Windows muestra un aviso al ejecutarlo.",
    "**Inconsistencias menores detectadas al documentar:** el recurso de versión del ejecutable conserva el número 2.7.2; el archivo de requisitos no lista dos dependencias y fija una versión de OpenCV distinta de la instalada; dos capturas del manual muestran una pestaña distinta de la que indica su leyenda, porque la pestaña nueva cambió el orden; no hay un registro guardado de la regresión completa de la versión final.",
]))
a(("p", "El plan de continuidad prioriza, en primer lugar, la validación de los hallazgos para medir la precisión de cada regla (al menos 150 hallazgos validados y ninguna regla activa por debajo del 70 % de precisión), la propuesta automática de la lista según la época del plano, el registro de la versión de la aplicación en cada análisis y la agrupación de los hallazgos repetidos por hoja; en segundo lugar, la mejora de la lectura de escaneos y la ampliación de la verdad transcrita, y en tercer lugar, el rendimiento en juegos grandes, el registro de errores, la firma del instalador y la ejecución de las pruebas sobre todo el corpus en cada versión."))
