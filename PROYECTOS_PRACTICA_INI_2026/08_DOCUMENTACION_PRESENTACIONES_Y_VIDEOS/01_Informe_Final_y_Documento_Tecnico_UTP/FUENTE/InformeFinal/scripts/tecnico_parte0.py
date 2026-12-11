# -*- coding: utf-8 -*-
"""Documento técnico - preliminares y secciones comunes."""
LOGO_FISC = "D:/ClaudeTemp/Anteproyecto/unpacked/word/media/image2.png"
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"

C = []
a = C.append

a(("seccion", "lowerRoman", 1, True))
a(("logo", LOGO_FISC, 0.9, 0, 120))
a(("linea", "UNIVERSIDAD TECNOLÓGICA DE PANAMÁ", 14, True, 0, 60))
a(("linea", "FACULTAD DE INGENIERÍA DE SISTEMAS COMPUTACIONALES", 14, True, 0, 700))
a(("linea", "DOCUMENTO TÉCNICO COMPLEMENTARIO", 16, True, 0, 200))
a(("linea", "Diseño, construcción e implementación de las soluciones desarrolladas en la práctica profesional en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la Autoridad del Canal de Panamá", 13, True, 0, 500))
a(("linea", "Subproyecto 1: Revisión y edición de marcaciones de los colaboradores", 12, False, 0, 60))
a(("linea", "Subproyecto 2: Gestión de entregables del equipo (espacio reservado)", 12, False, 0, 60))
a(("linea", "Subproyecto 3: Indicación de dispositivos de seguridad en proyectos (OPP-S)", 12, False, 0, 60))
a(("linea", "Subproyecto 4: Revisión de planos por medio de visión artificial", 12, False, 0, 700))
a(("linea", "Julián Cosme Fumarola Samaniego", 12, False, 0, 60))
a(("linea", "Asesora: Mgtr. Maylin Itzel Chérigo", 12, False, 0, 600))
a(("linea", "Panamá, diciembre de 2026", 12, True, 0, 0))

a(("h1_sin_indice", "CONTROL DEL DOCUMENTO"))
a(("tabla", "Control de versiones del documento", [1300, 1900, 5440], ["Versión", "Fecha", "Descripción"], [
    ["1.0", "3 de diciembre de 2026", "Primera versión completa: entorno común, subproyectos 1, 3 y 4 en su versión final y espacio reservado para el subproyecto 2."],
], "Elaboración propia."))
a(("p", "Este documento complementa el informe final del trabajo de graduación. Mientras el informe describe el proceso de la práctica profesional y sus resultados conforme al reglamento de la facultad, este documento explica con detalle técnico cómo se construyó cada solución: su arquitectura, sus componentes, sus modelos de datos, sus flujos, sus algoritmos, las tecnologías y los marcos de trabajo empleados, las pruebas realizadas y las tareas de mantenimiento. Está dirigido a quien deba operar, mantener, ampliar o auditar las soluciones."))
a(("p", "Por tratarse de un documento destinado a la universidad, se omiten los identificadores internos de la institución (direcciones de sitios, identificadores de entornos, de flujos y de conexiones, correos electrónicos y nombres del personal operativo). Los componentes se nombran por su nombre funcional o por el nombre visible que tienen en la plataforma."))

a(("h1_sin_indice", "ÍNDICE GENERAL"))
a(("toc", 'TOC \\o "1-3" \\h \\z \\u'))
a(("h1_sin_indice", "ÍNDICE DE TABLAS"))
a(("toc", 'TOC \\h \\z \\c "Tabla"'))
a(("h1_sin_indice", "ÍNDICE DE FIGURAS"))
a(("toc", 'TOC \\h \\z \\c "Figura"'))

# ================================================================== 1. INTRODUCCIÓN
a(("seccion", "decimal", 1, False))
a(("marcador_inicio", "InicioCuerpo"))
a(("marcador_fin", "InicioCuerpo"))
a(("h1_nosalto", "1. INTRODUCCIÓN"))
a(("h2", "1.1 Propósito"))
a(("p", "El propósito de este documento es dejar constancia exacta de la forma en que se diseñaron, construyeron, probaron y pusieron en operación las soluciones tecnológicas de la práctica profesional, de modo que puedan mantenerse y evolucionar sin depender de su autor. Para cada solución se documentan sus requerimientos, su arquitectura, sus componentes, su modelo de datos, la lógica de sus procesos y de sus interfaces, las decisiones de diseño y su justificación, las pruebas y los problemas resueltos."))
a(("h2", "1.2 Alcance"))
a(("p", "El documento cubre tres de los cuatro subproyectos de la práctica en su versión final, consolidada hasta el 2 de diciembre de 2026: el subproyecto 1 (revisión y edición de marcaciones), el subproyecto 3 (indicación de dispositivos de seguridad, OPP-S) y el subproyecto 4 (revisión de planos por medio de visión artificial). El capítulo correspondiente al subproyecto 2 (gestión de entregables) se reserva para incorporar su documentación."))
a(("h2", "1.3 Organización del documento"))
a(("bullets", [
    "**Capítulo 2:** entorno tecnológico, herramientas y prácticas de desarrollo comunes a todas las soluciones: plataformas, lenguajes, marcos de trabajo, control de versiones, respaldos, despliegue, pruebas y convenciones.",
    "**Capítulo 3:** solución de marcaciones (Power Automate, Microsoft Graph, Excel y scripts de Office, Power Apps y SharePoint).",
    "**Capítulo 4:** espacio reservado para la solución de gestión de entregables.",
    "**Capítulo 5:** solución OPP-S (Power Apps, Power Automate, SharePoint, scripts de Office y conectores de conversión y correo).",
    "**Capítulo 6:** aplicación de revisión de planos (Python, procesamiento de documentos, visión artificial y aprendizaje automático).",
    "**Capítulo 7:** seguridad, privacidad y continuidad operativa.",
    "**Capítulo 8:** guía de operación y mantenimiento.",
    "**Anexos:** fragmentos de código fuente representativos.",
]))
a(("h2", "1.4 Convenciones"))
a(("p", "Los nombres de pantallas, controles, variables, colecciones, flujos, acciones, columnas, módulos y funciones se escriben en `fuente monoespaciada`, tal como aparecen en el código. Las fórmulas de Power Fx {cite:MS_PowerFx}, las expresiones del lenguaje de definición de flujos de trabajo y los fragmentos de TypeScript y Python se presentan en recuadros de código. Las cifras provienen del historial de ejecuciones de Power Automate, de los registros de SharePoint, de los archivos de resultados de las pruebas o del código fuente, y se indica su origen."))

# ================================================================== 2. ENTORNO COMÚN
a(("h1", "2. ENTORNO TECNOLÓGICO Y PRÁCTICAS DE DESARROLLO"))
a(("h2", "2.1 Plataformas de ejecución"))
a(("p", "Las soluciones de los subproyectos 1 y 3 se ejecutan en el entorno de producción de Microsoft Power Platform de la institución, asociado a su inquilino de Microsoft 365 {cite:MS_Environments}. La Tabla {tab+1} resume los servicios utilizados y su función."))
a(("tabla", "Servicios de Microsoft 365 y Power Platform utilizados", [2500, 4740, 1400], ["Servicio", "Uso", "Subproyecto"], [
    ["Power Apps (aplicaciones de lienzo)", "Interfaces de usuario construidas con controles y fórmulas Power Fx {cite:MS_Canvas,MS_PowerFx}.", "1 y 3"],
    ["Power Automate (flujos de nube)", "Orquestación de procesos: flujos programados, automatizados por eventos de SharePoint e instantáneos invocados desde Power Apps {cite:MS_PA}.", "1 y 3"],
    ["SharePoint Online", "Listas (tablas de datos) y bibliotecas de documentos; consultas por su servicio REST {cite:MS_SPLists,MS_SPREST}.", "1 y 3"],
    ["Excel Online y scripts de Office", "Libros de reporte y programas en TypeScript que se ejecutan sobre ellos desde Power Automate {cite:MS_OfficeScripts,MS_OSPA}.", "1 y 3"],
    ["Microsoft Graph", "API REST para consultar turnos y marcaciones de Turnos (Shifts) de Microsoft Teams {cite:MS_Graph,MS_Shift,MS_TimeCard}.", "1"],
    ["Microsoft Teams", "Tarjetas adaptables para consultas a colaboradores y supervisores {cite:MS_Adaptive,MS_Teams}.", "1"],
    ["Power BI", "Modelo semántico de horas registradas por proyecto {cite:MS_PowerBI}.", "1"],
    ["Adobe PDF Services (conector)", "Conversión de PDF a imagen y de HTML a PDF {cite:MS_Adobe}.", "3"],
    ["Mail y Office 365 Users (conectores)", "Envío de notificaciones por correo y búsqueda de personas en el directorio {cite:MS_MailConn,MS_Users}.", "1 y 3"],
], "Elaboración propia."))
a(("p", "La aplicación del subproyecto 4 se ejecuta en las computadoras de los revisores con sistema operativo Windows, como un ejecutable autónomo generado con PyInstaller {cite:PyInstaller}, que incluye el intérprete de Python {cite:Python} y todas sus dependencias; no requiere instalar Python ni conectarse a servicios externos."))
a(("h2", "2.2 Lenguajes y marcos de trabajo"))
a(("tabla", "Lenguajes y marcos de trabajo empleados", [2300, 4940, 1400], ["Lenguaje o marco", "Uso", "Subproyecto"], [
    ["Power Fx", "Lenguaje de fórmulas de bajo código de Power Apps, declarativo y funcional, basado en Excel {cite:MS_PowerFx}. Define el comportamiento de cada control y las consultas a los orígenes de datos.", "1 y 3"],
    ["YAML de Power Apps (.pa.yaml)", "Representación textual de las pantallas y sus controles, utilizada para generar, revisar y versionar las pantallas fuera de Power Apps Studio.", "3"],
    ["Lenguaje de definición de flujos de trabajo", "Definición JSON de los flujos de Power Automate (desencadenadores, acciones, condiciones, bucles, expresiones), compartida con Azure Logic Apps {cite:MS_ErrHandling}.", "1 y 3"],
    ["TypeScript (scripts de Office)", "Programas que manipulan libros de Excel mediante la API ExcelScript {cite:MS_OfficeScripts}.", "1 y 3"],
    ["SVG", "Formato vectorial de las imágenes editadas y de los símbolos de OPP-S {cite:W3C_SVG}.", "3"],
    ["HTML y CSS", "Plantillas de los correos y de los informes consolidados, convertidos a PDF.", "1 y 3"],
    ["Python 3", "Lenguaje de la aplicación de revisión de planos y de sus herramientas de entrenamiento y prueba {cite:Python}.", "4"],
    ["JavaScript (Node.js)", "Scripts de apoyo para respaldar, transformar y publicar definiciones de flujos mediante la API de Power Automate {cite:MS_FlowREST}.", "1 y 3"],
], "Elaboración propia."))
a(("h2", "2.3 Herramientas de desarrollo"))
a(("bullets", [
    "**Power Apps Studio:** diseño de pantallas, controles y fórmulas; comprobador de aplicaciones (App Checker) para detectar errores de fórmula y de accesibilidad; historial de versiones publicadas.",
    "**Diseñador de Power Automate y API de administración de flujos:** construcción de flujos, revisión del historial de ejecuciones y de las entradas y salidas de cada acción, incluidas las de cada iteración de los bucles {cite:MS_FlowREST}.",
    "**Microsoft Power Platform CLI:** consulta de entornos, aplicaciones y flujos desde la línea de comandos {cite:MS_PAC}.",
    "**Editor de código de scripts de Office en Excel:** creación y ejecución de los scripts, que se guardan como archivos .osts en OneDrive.",
    "**Compilador de TypeScript en modo estricto:** verificación de tipos de los scripts de Office antes de publicarlos, con definiciones de tipos de la API ExcelScript.",
    "**Node.js:** simulación local de los scripts de Office con un libro de Excel simulado y ejecución de los scripts de respaldo y publicación de flujos.",
    "**Python 3.12, entorno virtual y PyInstaller:** desarrollo, pruebas y empaquetado de la aplicación de revisión de planos.",
    "**Navegadores Edge y Firefox en modo automatizado:** captura de pantallas para los manuales de usuario y prueba de la representación de archivos SVG.",
]))
a(("h2", "2.4 Control de versiones y respaldos"))
a(("p", "Como las soluciones de Power Platform no estaban empaquetadas en soluciones administradas {cite:MS_ALM}, el control de versiones se apoyó en tres mecanismos complementarios:"))
a(("numerada", [
    "**Historial de la plataforma:** Power Apps conserva cada versión publicada de las aplicaciones y permite restaurarla; Power Automate conserva el historial de ejecuciones de cada flujo.",
    "**Respaldo previo a cada cambio:** antes de modificar un flujo se descargó su definición completa en JSON y se guardó con la fecha y la hora en su nombre; antes de modificar una pantalla se guardó la versión vigente de su código; antes de reemplazar un script de Office se guardó una copia del archivo .osts original. Ningún cambio se publicó sin su respaldo.",
    "**Generadores reproducibles:** los cambios repetitivos en varios flujos (por ejemplo, el mismo ajuste en los dieciséis flujos de marcaciones) y en pantallas extensas se programaron como transformaciones automáticas sobre la definición original, con verificación de las diferencias, en lugar de editarlos a mano. Así, cada cambio puede repetirse, revisarse y revertirse.",
]))
a(("p", "La aplicación de revisión de planos se versionó con numeración semántica (por ejemplo, 1.0.0, 2.3.1 y 2.7.0), con un archivo comprimido de respaldo por versión relevante y el registro de cambios en su documentación."))
a(("h2", "2.5 Proceso de despliegue"))
a(("p", "El despliegue de un cambio siguió siempre la secuencia de la Figura 1: respaldo, cambio en una copia, verificación estática, prueba con datos reales en un entorno aislado, publicación y verificación posterior."))
a(("fig", "Secuencia de despliegue aplicada a cada cambio", FIG + "tec_despliegue.png", 6.0, "Elaboración propia."))
a(("bullets", [
    "**Flujos:** la definición modificada se publica mediante la API de Power Automate; después se descarga de nuevo para comprobar que el cambio quedó aplicado y se revisa la primera ejecución real.",
    "**Pantallas de Power Apps:** el código YAML generado se pega en Power Apps Studio, se revisa con el comprobador de aplicaciones, se prueba en modo de vista previa y se publica; la versión publicada queda en el historial.",
    "**Scripts de Office:** el archivo .osts se reemplaza conservando su identificador, de modo que todos los flujos que lo invocan usan la versión nueva sin modificarse.",
    "**Aplicación de escritorio:** se genera el ejecutable con PyInstaller, se ejecuta la batería de pruebas de regresión y se distribuye el instalador.",
]))
a(("h2", "2.6 Estrategia de pruebas"))
a(("p", "Las pruebas combinaron niveles complementarios, desde la verificación estática hasta la validación con usuarios {cite:Sommerville16,Pressman20}. La Tabla {tab+1} los resume."))
a(("tabla", "Niveles de prueba aplicados", [2300, 4740, 1600], ["Nivel", "Técnica", "Subproyecto"], [
    ["Verificación estática", "Compilación estricta de TypeScript; análisis sintáctico y de tipos de fórmulas Power Fx con las bibliotecas oficiales del lenguaje; validación del esquema YAML de las pantallas; comprobador de aplicaciones.", "1, 3"],
    ["Pruebas unitarias y de simulación", "Ejecución local de los scripts de Office sobre un libro simulado; ejecución de fórmulas reales de la aplicación con un intérprete de Power Fx; pruebas automatizadas de cada módulo de análisis de planos.", "1, 3, 4"],
    ["Pruebas con datos reales en aislamiento", "Flujos temporales y archivos de prueba en carpetas separadas, con los datos reales de una semana o de un proyecto, sin afectar la producción.", "1, 3"],
    ["Pruebas de regresión", "Comparación de los resultados de la versión nueva con los de la versión anterior sobre el mismo conjunto de casos (por ejemplo, 67 imágenes históricas en OPP-S o el conjunto de planos de prueba en el subproyecto 4).", "3, 4"],
    ["Pruebas de aceptación", "Uso de las soluciones por colaboradores, supervisores, equipo de diseño y especialistas de OPP-S, con proyectos y períodos reales.", "1, 3, 4"],
    ["Monitoreo en operación", "Revisión del historial de ejecuciones, de las salidas de cada acción y de los archivos generados; comparación cruzada entre flujos.", "1, 3"],
], "Elaboración propia."))
a(("h2", "2.7 Convenciones de nombres"))
a(("bullets", [
    "**Pantallas:** prefijo `scr` (por ejemplo, `scrInicio`, `scrSimbolos`).",
    "**Controles:** prefijo por tipo (`btn` botón, `lbl` etiqueta, `txt` cuadro de texto, `gal` galería, `img` imagen, `cmb` cuadro combinado, `tmr` temporizador, `ico` ícono).",
    "**Variables y colecciones:** `var` y `gbl` para variables globales, `loc` para variables de contexto y `col` para colecciones.",
    "**Flujos:** prefijo de la solución (`OPPS…`, `ENT…`) o nombre descriptivo con la sección a la que sirven (`… AUTO <sección>`).",
    "**Listas de SharePoint:** prefijo de la solución (`OPPSproyectos`, `OPPSencargados`, `OPPStrazabilidad`).",
    "**Módulos de Python:** nombres en español en minúsculas, con una responsabilidad por módulo (`cajetin.py`, `cotas.py`, `detector.py`).",
]))
