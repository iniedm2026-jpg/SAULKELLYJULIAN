# -*- coding: utf-8 -*-
"""Informe final - 4.2.4 Revisión de planos (versión 2.7.4) y 4.3 Herramientas."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
CAP = "D:/Proyectos práctica JFUMAROLA/Planos visión artificial/docs/capturas/"
C = []
a = C.append

a(("h3", "4.2.4 Subproyecto 4: revisión de planos por medio de visión artificial"))
a(("p", "El subproyecto 4 desarrolló RevisionPlanos, una aplicación de escritorio para Windows que apoya la revisión técnica de planos de Diseño de Máquinas de la ACP. La aplicación lee el plano en su formato de origen (dibujo nativo de Autodesk Inventor sin necesidad de Inventor, PDF vectorial, PDF escaneado, imagen o DXF), extrae su contenido (cajetín, revisiones, vistas con su escala, cotas con tolerancias, tablas, notas, globos, símbolos y zonas del marco), aplica una lista de verificación de 103 puntos y entrega hallazgos trazables que el revisor valida. Su versión final, la 2.7.4, se compiló el 3 de diciembre de 2026."))
a(("h4", "Reuniones con usuarios para identificar necesidades y requerimientos"))
a(("p", "El levantamiento se realizó con revisores de planos de la disciplina de Diseño de Máquinas, a partir de la «Guía para el desarrollo de planos» de 2025 de la ACP {cite:ACP_Guia} y de la norma ASME Y14.5-2018 de dimensionamiento y tolerancias {cite:ASME_Y145}. Se concluyó que revisar a mano un plano contra esas fuentes obliga a comprobar decenas de puntos, varios de ellos tediosos y propensos a omisiones: la consistencia del cajetín, las fechas, la correspondencia entre los globos y los ítems de la lista de partes, el formato de cada cota, la ortografía y la coherencia entre los planos de un juego. A ello se suma que los planos llegan en formatos heterogéneos: dibujos de Inventor de 2009, PDF de AutoCAD con caracteres sin codificación Unicode, PDF sin capa de texto con el dibujo girado y escaneos."))
a(("p", "Para el piloto se eligió la disciplina de Diseño de Máquinas, que dispone en la Guía de anexos específicos para planos de ensamble, de partes y de sistemas hidráulicos, y de un juego de treinta planos en formato nativo que permite medir la lectura con exactitud. Los usuarios fijaron además cinco principios: ningún dato sale del equipo; no se modifican los archivos CAD; las cotas de fabricación no se miden en píxeles; cada dato distingue lo escrito, lo extraído del CAD y lo inferido, y la aplicación no emite dictámenes de conformidad, porque lo que no encuentra no demuestra que el plano cumpla."))
a(("h4", "Elaboración de flujos de trabajo (as-is/to-be)"))
a(("p", "El proceso actual se presentó en la Figura 4. En el proceso propuesto, que muestra la Figura {fig+1}, la aplicación realiza la lectura, la extracción y la verificación, y el revisor concentra su tiempo en validar los hallazgos señalados sobre la hoja y en las decisiones que requieren juicio de ingeniería."))
a(("fig", "Proceso propuesto (to-be) de revisión de planos", FIG + "fig_tobe_planos.png", 6.0, "Elaboración propia."))
a(("h4", "Documentación de requerimientos funcionales"))
a(("p", "La Tabla {tab+1} presenta los requerimientos funcionales de la aplicación y la Tabla {tab+2}, los no funcionales."))
a(("tabla", "Requerimientos funcionales del subproyecto 4", [1100, 7540], ["Código", "Requerimiento"], [
    ["RF-P01", "Abrir planos de Inventor (.idw) sin Inventor, PDF vectoriales, PDF escaneados, imágenes (PNG, JPG, TIF, BMP) y DXF, uno a uno, en lote o por carpeta."],
    ["RF-P02", "Extraer el cajetín, la tabla de revisiones, las vistas con su escala, las cotas con sus tolerancias, las tablas, las notas, la tolerancia general, los globos, los símbolos y las zonas del marco."],
    ["RF-P03", "Leer los escaneos y las imágenes con reconocimiento óptico de caracteres, corrigiendo su orientación."],
    ["RF-P04", "Detectar globos, marcos de tolerancia geométrica, símbolos de dato, símbolos de soldadura y símbolos de proyección en escaneos y PDF sin objetos de CAD."],
    ["RF-P05", "Aplicar la lista de verificación de Diseño de Máquinas con dos perfiles: Guía ACP 2025 (planos nuevos) y planos históricos."],
    ["RF-P06", "Comparar cada hoja con el plano modelo y verificar reglas de ingeniería, como las tolerancias de ajuste según ISO 286-1 y los espesores de plancha."],
    ["RF-P07", "Cruzar los planos de un juego (lista de planos, materiales, referencias, revisiones, proyecto) y comparar un plano con su revisión anterior."],
    ["RF-P08", "Presentar cada hallazgo con evidencia, ubicación, consecuencia, fundamento, corrección propuesta, prioridad y certeza, y marcarlo con su número sobre la hoja."],
    ["RF-P09", "Permitir que el revisor confirme, descarte con motivo, pida datos o deje pendiente cada hallazgo, con registro del usuario y la fecha."],
    ["RF-P10", "Generar reportes en PDF y Excel (y Markdown desde la línea de comandos) con el resumen, los hallazgos, los datos leídos y las hojas señaladas."],
    ["RF-P11", "Ofrecer una línea de comandos para analizar archivos o carpetas sin interfaz gráfica."],
], "Elaboración propia."))
a(("tabla", "Requerimientos no funcionales del subproyecto 4", [1100, 7540], ["Código", "Requerimiento"], [
    ["RNF-P01", "Privacidad: todo el procesamiento, incluidos el OCR y el detector, se ejecuta en el equipo del revisor; no se envía nada fuera de él."],
    ["RNF-P02", "Integridad: la aplicación trabaja sobre una copia del archivo y nunca modifica el original."],
    ["RNF-P03", "Trazabilidad: cada hallazgo indica de dónde proviene el dato (escrito, extraído del CAD o inferido) y su grado de certeza."],
    ["RNF-P04", "Instalación: instalador para Windows 10 u 11 de 64 bits, sin permisos de administrador ni instalación de Python."],
    ["RNF-P05", "Medición: cada mejora de lectura se mide contra una verdad transcrita a mano y contra un conjunto de control que no se usa para ajustar."],
    ["RNF-P06", "Rendimiento: análisis de un plano en segundos y de un juego de treinta planos en minutos."],
], "Elaboración propia."))
a(("h4", "Desarrollo de prototipo funcional"))
a(("p", "La aplicación se desarrolló en quince versiones entre el 12 de octubre y el 3 de diciembre de 2026, cada una con su instalador. La Tabla {tab+1} resume su evolución."))
a(("tabla", "Evolución de las versiones de la aplicación de revisión de planos", [1100, 1500, 6040], ["Versión", "Fecha", "Aporte principal"], [
    ["1.0.0", "12/10/2026", "Primera versión: lista general de verificación de planos, visión artificial con OpenCV, OCR de Windows, lectura de DXF e interfaz con paneles."],
    ["2.0.0", "29/10/2026", "Lector de dibujos de Inventor sin Inventor; lista de Diseño de Máquinas como datos, con dos perfiles; análisis del juego y comparación de revisiones."],
    ["2.1.0", "30/10/2026", "Detector de símbolos con una red neuronal propia, exportada a ONNX y ejecutada con OpenCV."],
    ["2.2.0", "30/10/2026", "Inventario de las partes de cada plano y segunda lectura de los escaneos por celdas y recortes."],
    ["2.3.0 y 2.3.1", "02/11/2026", "Verificación de cada dato del cajetín, de cada fecha y de cada cota; comparación de la cota escrita con la geometría del CAD; lectura fiel del texto de los PDF vectoriales."],
    ["2.4.0", "11/11/2026", "Lectura por partes medida contra una verdad transcrita a mano; orientación automática; caracteres de AutoCAD sin Unicode; cotas en pies y pulgadas; soldaduras de Inventor."],
    ["2.5.0", "11/11/2026", "Marcas de los hallazgos sobre la hoja, en el visor y en el reporte; contraste de cada dato del PDF con la lectura OCR de lo impreso."],
    ["2.6.0 y 2.6.1", "11–12/11/2026", "Interfaz simplificada en tres pantallas; retiro de la lista general de la primera versión."],
    ["2.7.0 a 2.7.3", "23–25/11/2026", "Espacio de revisiones de cada hoja, formato ACP 2025, marcas más finas, comprobación de fracciones y soporte del formato de Inventor 2025."],
    ["2.7.4", "03/12/2026", "Plano modelo con 17 elementos, pestaña «Información general» bilingüe, vista centrada en los errores, reglas de ajustes ISO 286-1 y de espesor de plancha, y revisión de tildes."],
], "Elaboración propia con base en el registro de versiones y los instaladores."))
a(("p", "Tres decisiones técnicas marcaron el desarrollo. La primera fue leer el dibujo de Inventor directamente de su estructura interna, mediante un lector de código abierto integrado en la aplicación, lo que permite obtener datos exactos y comparar cada cota escrita con la longitud dibujada. La segunda fue combinar técnicas deterministas (texto vectorial, geometría de líneas y reglas) con técnicas de visión artificial, como el reconocimiento óptico de caracteres {cite:WinOCR}, el procesamiento de imágenes con OpenCV {cite:Bradski00,OpenCV_Docs} y una red neuronal convolucional propia {cite:Goodfellow16,LeCun98}, y asignar a cada dato una certeza según su origen. La tercera fue medir cada mejora contra una verdad transcrita a mano y contra un conjunto de control ciego, en lugar de evaluar la aplicación solo con ejemplos favorables."))
a(("p", "El detector de símbolos es una red convolucional de detección por centros {cite:Zhou19} con pirámide de rasgos {cite:Lin17FPN}, de 860 250 parámetros, que reconoce seis clases: globo, marco de tolerancia geométrica, símbolo de dato, soldadura y símbolo de proyección de tercer y de primer ángulo. Se entrenó con PyTorch {cite:Paszke19} a partir de 24 hojas reales cuyas etiquetas se obtuvieron automáticamente de los objetos del CAD y de símbolos sintéticos generados por programa, y se exportó al formato ONNX {cite:ONNX} para ejecutarse con OpenCV dentro de la aplicación, sin depender de PyTorch en los equipos de los revisores."))
a(("h4", "Versión funcional y pruebas con usuarios"))
a(("p", "La Figura {fig+1} presenta la arquitectura de la versión final, organizada en capas: presentación con Qt {cite:Qt_PySide6}, orquestación, lectura y extracción, análisis y verificación, persistencia en SQLite {cite:SQLite} y salida de reportes."))
a(("fig", "Arquitectura de la aplicación de revisión de planos", FIG + "fig_arq_planos.png", 6.0, "Elaboración propia."))
a(("p", "La lista de verificación de Diseño de Máquinas tiene 103 puntos agrupados en quince secciones (Tabla {tab+1}): identificación, hoja y cajetín, vistas y cortes, escalas, cotas y unidades, tolerancias, soldadura, lista de partes, notas, pintura, hidráulica, revisiones, calidad del texto, juego de planos y un punto reservado para la revisión asistida por inteligencia artificial, inactivo. De esos puntos, 71 se verifican de forma automática, 27 son asistidos (la aplicación aporta la evidencia y el revisor decide) y 5 son de guarda (señalan lo que no se puede verificar)."))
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
], "Elaboración propia con base en la definición de la lista de verificación."))
a(("p", "La lista tiene dos perfiles: el de la Guía ACP 2025, para planos nuevos, con 101 puntos activos, y el de planos históricos, con 95, que no exige prácticas que no regían cuando se dibujaron los planos antiguos. Desde la versión 2.7.4, cada hoja se compara además con diecisiete elementos de un plano real tomado como modelo, y las prácticas que ese modelo sigue dejan de reportarse como hallazgos."))
a(("p", "La aplicación se organiza en tres pantallas. En «Analizar planos», el revisor agrega los archivos o carpetas, elige la lista de verificación y, si analiza varios planos, indica si desea revisar también el juego completo. En «Hallazgos», que muestra la Figura {fig+1}, ve la hoja con los hallazgos numerados en el color de su prioridad, la lista de hallazgos (por omisión, solo los errores) con su detalle y los botones de validación, y las pestañas «Información general», «Cajetín y fechas» y «Cotas», que muestran lo leído y su estado. En «Configuración» define su nombre, la carpeta de datos, el uso del OCR, el contraste y el detector, y el idioma del OCR."))
a(("fig", "Pantalla de hallazgos de la aplicación de revisión de planos", CAP + "hallazgos.png", 6.0, "Captura de la versión 2.7.4 con un plano del juego de prueba."))
a(("p", "El análisis de un juego cruza la información entre planos: verifica que la lista de planos corresponda con los planos del juego, que los materiales, las referencias y las revisiones sean coherentes y que no se repitan errores de ortografía. La Figura {fig+1} muestra los hallazgos de un juego de cuatro planos."))
a(("fig", "Análisis de un juego de planos", CAP + "juego.png", 6.0, "Captura de la versión 2.7.4 con el juego de prueba."))
a(("p", "La Tabla {tab+1} resume el desempeño del detector de símbolos en las seis hojas reales de validación, que no se usaron para entrenarlo, y en recortes con símbolos sintéticos."))
a(("tabla", "Desempeño del detector de símbolos", [3400, 1300, 1300, 1300, 1340], ["Conjunto y clase", "Verdad", "Aciertos", "Falsas", "Sensibilidad"], [
    ["Hojas reales · globo", "102", "101", "1", "0.99"],
    ["Hojas reales · marco GD&T", "13", "12", "1", "0.92"],
    ["Hojas reales · símbolo de dato", "9", "9", "1", "1.00"],
    ["Sintéticos · globo, marco y dato", "670", "602", "33", "0.90"],
    ["Sintéticos · soldadura", "162", "73", "3", "0.45"],
    ["Sintéticos · proyección", "241", "235", "1", "0.98"],
], "Elaboración propia con base en el informe de validación del modelo."))
a(("p", "Las pruebas se organizaron en una batería de regresión de dieciocho pruebas automatizadas que se ejecuta antes de compilar cada versión y que se detiene si alguna falla. La lectura se midió contra la verdad transcrita a mano de 18 planos en PDF de cinco orígenes y contra 4 hojas de control que nunca se usaron para ajustar el código; el lector de Inventor se comparó con la lectura de referencia de otra herramienta en 31 planos, y los PDF y los escaneos simulados se compararon con el dibujo nativo del que provienen. El piloto con el juego de treinta planos mostró errores reales que la aplicación encuentra, como celdas arrastradas al copiar filas en la lista de partes, notas sin completar, un bloque de notas duplicado fuera de la hoja, un error de plantilla repetido en catorce planos y tres cotas cuyo valor escrito no coincide con lo dibujado. Los resultados cuantitativos se presentan en el Capítulo V."))

# ------------------------------------------------------------------ 4.3 HERRAMIENTAS
a(("h2", "4.3 Herramientas tecnológicas necesarias"))
a(("p", "La Tabla {tab+1} presenta las herramientas utilizadas en los subproyectos documentados y su uso."))
a(("tabla", "Herramientas tecnológicas utilizadas", [2600, 4640, 1400], ["Herramienta", "Uso en el proyecto", "Subproyecto"], [
    ["Power Apps", "Aplicaciones de lienzo Documentos de Marcaciones y OPP-S {cite:MS_Canvas}.", "1 y 3"],
    ["Power Automate", "Dieciséis flujos de revisión automática y flujos de apoyo para marcaciones; diecisiete flujos para OPP-S {cite:MS_PA}.", "1 y 3"],
    ["SharePoint Online", "Listas y bibliotecas de datos, reportes y documentos; consultas mediante su servicio REST {cite:MS_SPREST}.", "1 y 3"],
    ["Microsoft Teams y Turnos (Shifts)", "Origen de los turnos y las marcaciones; tarjetas adaptables y mensajes de seguimiento {cite:MS_Adaptive}.", "1"],
    ["Microsoft Graph", "API para consultar turnos y marcaciones {cite:MS_Shift,MS_TimeCard}.", "1"],
    ["Excel Online y scripts de Office", "Plantilla y procesamiento de los reportes; empaquetado del consolidado y conversión de DXF a SVG {cite:MS_OfficeScripts}.", "1 y 3"],
    ["Power BI", "Modelo de datos de horas registradas por proyecto {cite:MS_PowerBI}.", "1"],
    ["Adobe PDF Services y conector Mail", "Conversión de PDF a imagen y de HTML a PDF; notificaciones por correo {cite:MS_Adobe,MS_MailConn}.", "3"],
    ["Python 3.12", "Lenguaje de la aplicación de revisión de planos, de sus pruebas y del entrenamiento del detector {cite:Python}.", "4"],
    ["PySide6 (Qt 6)", "Interfaz gráfica de escritorio {cite:Qt_PySide6}.", "4"],
    ["PyMuPDF", "Lectura de PDF, extracción de texto vectorial y generación de reportes PDF {cite:PyMuPDF}.", "4"],
    ["OpenCV y NumPy", "Procesamiento de imágenes y ejecución del detector en formato ONNX {cite:OpenCV_Docs,Harris20}.", "4"],
    ["PyTorch y ONNX", "Entrenamiento y exportación de la red del detector de símbolos {cite:Paszke19,ONNX}.", "4"],
    ["OCR de Windows", "Reconocimiento óptico de caracteres en escaneos e imágenes {cite:WinOCR}.", "4"],
    ["openpyxl y SQLite", "Reportes en Excel y base de datos local de análisis y hallazgos {cite:openpyxl,SQLite}.", "4"],
    ["PyInstaller e Inno Setup", "Empaquetado del ejecutable y del instalador {cite:PyInstaller,InnoSetup}.", "4"],
    ["AutoCAD e Inventor (formatos)", "Lectura de dibujos DXF e IDW e importación de símbolos desde AutoCAD {cite:Pinnacle25,Autodesk_DXF}.", "3 y 4"],
], "Elaboración propia."))
