# -*- coding: utf-8 -*-
"""Informe final - preliminares y capítulos I a III."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
LOGO_FISC = "D:/ClaudeTemp/Anteproyecto/unpacked/word/media/image2.png"

TITULO = ("IMPLEMENTACIÓN DE SOLUCIONES TECNOLÓGICAS PARA LA AUTOMATIZACIÓN, GESTIÓN Y OPTIMIZACIÓN DE PROCESOS "
          "DEL EQUIPO DE INGENIERÍA ELÉCTRICA Y ELECTRÓNICA (INIE-EE) EN LA AUTORIDAD DEL CANAL DE PANAMÁ")

C = []
a = C.append

# ================================================================== PORTADA (Anexo 5, formato 1)
a(("seccion", "lowerRoman", 1, True))
a(("logo", LOGO_FISC, 1.0, 0, 120))
a(("linea", "UNIVERSIDAD TECNOLÓGICA DE PANAMÁ", 14, True, 0, 60))
a(("linea", "FACULTAD DE INGENIERÍA DE SISTEMAS COMPUTACIONALES", 14, True, 0, 60))
a(("linea", "DEPARTAMENTO DE SISTEMAS DE INFORMACIÓN, CONTROL Y EVALUACIÓN DE RECURSOS INFORMÁTICOS", 12, True, 0, 600))
a(("linea", TITULO, 14, True, 0, 600))
a(("linea", "PRÁCTICA PROFESIONAL", 12, True, 0, 600))
a(("linea", "INTEGRANTE", 12, True, 0, 60))
a(("linea", "Julián Cosme Fumarola Samaniego", 12, False, 0, 60))
a(("linea", "8-1001-449", 12, False, 0, 480))
a(("linea", "ASESOR", 12, True, 0, 60))
a(("linea", "Mgtr. Maylin Itzel Chérigo", 12, False, 0, 600))
a(("linea", "2026", 12, True, 0, 0))

# ================================================================== PRIMERA HOJA (Anexo 5, formato 2)
a(("salto",))
a(("linea", "UNIVERSIDAD TECNOLÓGICA DE PANAMÁ", 14, True, 600, 60))
a(("linea", "FACULTAD DE INGENIERÍA DE SISTEMAS COMPUTACIONALES", 14, True, 0, 900))
a(("linea", TITULO, 14, True, 0, 900))
a(("linea", "ASESOR", 12, True, 0, 60))
a(("linea", "Mgtr. Maylin Itzel Chérigo", 12, False, 0, 600))
a(("linea", "INTEGRANTE", 12, True, 0, 60))
a(("linea", "Julián Cosme Fumarola Samaniego", 12, False, 0, 900))
a(("linea", "TRABAJO DE GRADUACIÓN PARA OPTAR POR EL TÍTULO DE LICENCIADO EN INGENIERÍA DE SISTEMAS DE INFORMACIÓN", 12, True, 0, 900))
a(("linea", "2026", 12, True, 0, 0))

# ================================================================== DEDICATORIA / AGRADECIMIENTO
a(("h1_sin_indice", "DEDICATORIA"))
a(("vacio", 6))
a(("p_der", "A mi familia, por su apoyo constante y por acompañarme en cada etapa de mi formación profesional."))
a(("p_der", "A quienes, con su ejemplo y su confianza, me motivaron a culminar esta meta."))

a(("h1_sin_indice", "AGRADECIMIENTO"))
a(("p", "Expreso mi agradecimiento a la Autoridad del Canal de Panamá por la oportunidad de desarrollar la práctica profesional en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la División de Ingeniería, y al personal del equipo, de las secciones de la División de Ingeniería y de la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) por su disposición para compartir su conocimiento de los procesos y por su participación en las pruebas de las soluciones."))
a(("p", "Agradezco también a mi supervisor en la institución por su acompañamiento, su confianza y sus revisiones periódicas; a mi asesora, la Mgtr. Maylin Chérigo, por su orientación académica durante el anteproyecto, el desarrollo de la práctica y la redacción de este informe, y a la Facultad de Ingeniería de Sistemas Computacionales de la Universidad Tecnológica de Panamá por la formación recibida a lo largo de la carrera."))

# ================================================================== ÍNDICES
a(("h1_sin_indice", "ÍNDICE GENERAL"))
a(("toc", 'TOC \\o "1-3" \\h \\z \\u'))
a(("h1_sin_indice", "ÍNDICE DE TABLAS"))
a(("toc", 'TOC \\h \\z \\c "Tabla"'))
a(("h1_sin_indice", "ÍNDICE DE FIGURAS"))
a(("toc", 'TOC \\h \\z \\c "Figura"'))

# ================================================================== RESUMEN / ABSTRACT
a(("h1", "RESUMEN"))
a(("p", "Este informe presenta el trabajo de graduación en la modalidad de práctica profesional, desarrollado del 11 de mayo al 30 de octubre de 2026 en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la División de Ingeniería de la Autoridad del Canal de Panamá, y la consolidación de sus soluciones hasta diciembre de 2026. La práctica se organizó en cuatro subproyectos orientados a automatizar procesos administrativos y técnicos del equipo; este documento desarrolla tres de ellos y reserva el espacio del subproyecto de gestión de entregables, cuya documentación se incorporará por separado."))
a(("p", "El primer subproyecto automatizó la revisión y la edición de las marcaciones de asistencia de los colaboradores. Dieciséis flujos de Power Automate obtienen cada día, mediante Microsoft Graph, los turnos y las marcaciones registrados en Microsoft Teams, generan el reporte de cada sección en Excel, lo procesan con scripts de Office y aplican reglas de validación automática; las excepciones se confirman con colaboradores y supervisores mediante tarjetas adaptables, y una aplicación de Power Apps permite consultar, generar y programar los reportes. El tercer subproyecto (OPP-S) estructuró la indicación de dispositivos de seguridad sobre planos entre el equipo de diseño y la Unidad de Sistemas de Protección y Evaluación de Riesgo, con una aplicación de lienzo, editores de imágenes y de PDF, una biblioteca de símbolos estándar y oficiales que admite la importación desde AutoCAD, flujos de aprobación, trazabilidad por cambio de estado y un informe consolidado en PDF. El cuarto subproyecto desarrolló una aplicación de escritorio en Python que revisa planos en PDF con técnicas de visión artificial y reconocimiento de texto, detecta hallazgos de formato y contenido y genera reportes para la revisión preliminar de ingeniería."))
a(("p", "El trabajo siguió una metodología iterativa e incremental, con levantamiento de requerimientos con los usuarios, modelado de procesos actuales y propuestos, prototipos funcionales y pruebas con datos reales. Entre los aportes destacan la eliminación de la revisión manual de cada registro de asistencia, la conservación de las marcaciones incompletas mediante el cálculo de la salida esperada, la sustitución de la coordinación informal con OPP-S por un flujo de trabajo trazable y la disponibilidad de una herramienta de control de calidad preliminar de planos. El informe expone, además, los indicadores obtenidos, las pruebas de validación, los ajustes realizados, las lecciones aprendidas y las recomendaciones para la continuidad de las soluciones."))
a(("p", "**Palabras clave:** automatización de procesos, Power Platform, Power Automate, Power Apps, Microsoft Graph, visión artificial, marcaciones, trazabilidad, revisión de planos."))

a(("h1", "ABSTRACT"))
a(("p", "This report presents a professional-practice graduation project carried out from May 11 to October 30, 2026, at the Electrical and Electronic Engineering Team (INIE-EE) of the Engineering Division of the Panama Canal Authority, together with the consolidation of its solutions through December 2026. The practice comprised four subprojects aimed at automating administrative and technical processes; this document covers three of them and reserves space for the deliverables-management subproject, which will be documented separately."))
a(("p", "The first subproject automated the review and correction of employee time-clock records: sixteen Power Automate flows retrieve shifts and time cards from Microsoft Teams through Microsoft Graph, build each section's Excel report, process it with Office Scripts and apply automatic validation rules, while exceptions are confirmed by employees and supervisors through adaptive cards. The third subproject (OPP-S) structured the indication of security devices on architectural drawings between the design team and the Protection Systems and Risk Assessment Unit, using a canvas app with image and PDF editors, a standard and official symbol library with AutoCAD import, approval flows, state-change traceability and a consolidated PDF report. The fourth subproject delivered a Python desktop application that reviews PDF drawings using computer vision and optical character recognition, detects format and content findings and produces reports for a preliminary engineering review. The work followed an iterative and incremental methodology with user requirements elicitation, as-is and to-be process modeling, functional prototypes and tests with real data."))
a(("p", "**Keywords:** process automation, Power Platform, Microsoft Graph, computer vision, time and attendance, traceability, drawing review."))

# ================================================================== INTRODUCCIÓN
a(("h1", "INTRODUCCIÓN"))
a(("p", "La Autoridad del Canal de Panamá (ACP) cuenta, dentro de su División de Ingeniería, con equipos técnicos especializados en el diseño, la revisión y la supervisión de proyectos de infraestructura {cite:ACP_Org}. En el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) se identificaron oportunidades de mejora en cuatro procesos: el control y la verificación de las marcaciones del personal, la gestión de los entregables técnicos, la indicación de dispositivos de seguridad sobre planos en coordinación con la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) y la revisión técnica de planos."))
a(("p", "Para atenderlas, la práctica profesional se organizó en cuatro subproyectos agrupados en dos bloques de tres meses, conforme al anteproyecto aprobado. Este informe final documenta tres de ellos en su versión final: el subproyecto 1, aplicación para la revisión y edición de marcaciones de los colaboradores; el subproyecto 3, aplicación para la indicación de dispositivos de seguridad en proyectos (OPP-S), y el subproyecto 4, aplicación para la revisión de planos por medio de visión artificial. El subproyecto 2, aplicación para la gestión de entregables del equipo, conserva su lugar en la estructura del documento, con un espacio reservado para incorporar su documentación."))
a(("p", "El trabajo se desarrolló con una metodología iterativa e incremental {cite:Gurnov25,LarmanBasili03}, que inicia con el levantamiento de requerimientos con los usuarios {cite:Angulo25} y avanza mediante prototipos funcionales que se validan y ajustan en cada ciclo. Las soluciones de los subproyectos 1 y 3 se construyeron con las herramientas de Microsoft Power Platform aprobadas por la institución {cite:GrupoActive26}: Power Apps para las aplicaciones, Power Automate para la automatización de los flujos de trabajo {cite:MS_PA}, SharePoint como repositorio central de información y Excel con scripts de Office para el procesamiento de reportes {cite:MS_OfficeScripts}. El subproyecto 4 se construyó en Python {cite:Python}, con librerías de procesamiento de documentos y de visión artificial {cite:Szeliski22}."))
a(("p", "El documento se organiza en cinco capítulos, conforme al plan de contenido del anteproyecto. El Capítulo I presenta los antecedentes de la empresa y el área en que se desarrolló la práctica; el Capítulo II, la descripción del proyecto, sus objetivos, su justificación, su delimitación y su alcance; el Capítulo III, el análisis y la selección de los procesos a automatizar; el Capítulo IV, el proceso de implementación de las soluciones, con las cinco fases de cada subproyecto y las herramientas utilizadas, y el Capítulo V, los resultados obtenidos, con sus indicadores, las pruebas de validación y el análisis comparativo de los procesos antes y después de la automatización. Finalmente, se exponen las conclusiones, que incluyen los cursos de la carrera aplicados y las lecciones aprendidas; las recomendaciones, que incluyen recomendaciones para la carrera; las referencias bibliográficas y los anexos. El detalle técnico de construcción de cada solución se entrega en un documento técnico complementario."))

# ================================================================== CAPÍTULO I
a(("seccion", "decimal", 1, True))
a(("marcador_inicio", "InicioCuerpo"))
a(("marcador_fin", "InicioCuerpo"))
a(("portadilla", "CAPÍTULO I", "ANTECEDENTES DE LA EMPRESA"))
a(("salto",))
a(("h2", "1.1 Historia de la empresa"))
a(("p", "La Autoridad del Canal de Panamá es la entidad autónoma del Estado panameño responsable de administrar, operar, conservar, mantener y modernizar el Canal de Panamá y sus actividades conexas, y fue creada por el Título XIV de la Constitución Política de la República de Panamá {cite:ACP_Org,ACP_Hist}. Su existencia como institución panameña es el resultado de un largo proceso histórico ligado a la construcción de la vía interoceánica y a la recuperación de la soberanía nacional sobre ella."))
a(("p", "La idea de unir los océanos Atlántico y Pacífico a través del istmo de Panamá antecede en siglos a la obra. El primer intento formal de construcción fue emprendido por una compañía francesa en la década de 1880, que debió abandonar la obra por dificultades técnicas, sanitarias y financieras. A comienzos del siglo XX, los Estados Unidos asumieron el proyecto, que culminó con la apertura del Canal a la navegación en 1914 {cite:ACP_Hist}. Durante gran parte del siglo XX, la vía fue administrada por el gobierno de los Estados Unidos, situación que cambió con la firma de los Tratados Torrijos-Carter en 1977, que establecieron la transferencia gradual del Canal a la República de Panamá {cite:ACP_15}."))
a(("p", "Para asegurar una transferencia ordenada, en 1994 se modificó la Constitución Nacional para incluir un título dedicado al Canal de Panamá y, en 1997, se aprobó la ley orgánica de la ACP, que establece las normas para la organización y el funcionamiento de la entidad, la cual goza de autonomía financiera, patrimonio propio y derecho de administrarlo {cite:ACP_15}. Panamá asumió el control total de la operación y la administración del Canal al mediodía del 31 de diciembre de 1999 {cite:ACP_20}."))
a(("p", "Bajo administración panameña, la ACP emprendió la ampliación del Canal. El 22 de octubre de 2006, la población aprobó mediante referéndum el proyecto de ampliación, cuya construcción inició oficialmente el 3 de septiembre de 2007; el Canal ampliado, con un tercer juego de esclusas para buques de mayor tamaño, se inauguró el 26 de junio de 2016 {cite:ACP_20}. Desde entonces, la institución ha continuado su proceso de modernización, que incluye la transformación digital de sus procesos internos, línea en la que se inscribe el presente trabajo."))
a(("h2", "1.2 Misión y visión"))
a(("p", "La misión y la visión institucionales, publicadas por la ACP {cite:ACP_Org}, son las siguientes:"))
a(("bullets", [
    "**Misión:** “Contribuir de forma sostenible a la prosperidad de Panamá, a través de nuestro valioso equipo humano, conectando la producción con los mercados globales para aportar valor a nuestros clientes.”",
    "**Visión:** “Líder en conectividad global e impulsor del progreso de Panamá.”",
]))
a(("p", "Ambas declaraciones destacan el papel del equipo humano y la aportación de valor a los clientes. Las soluciones desarrolladas en esta práctica se orientan a liberar al personal técnico de tareas administrativas repetitivas, de modo que pueda dedicar más tiempo a las labores de ingeniería que generan valor para la operación del Canal."))
a(("h2", "1.3 Valores estratégicos"))
a(("p", "La ACP declara seis valores corporativos que orientan la conducta de su equipo humano {cite:ACP_Org}. La Tabla {tab+1} resume su contenido y su relación con los subproyectos de la práctica."))
a(("tabla", "Valores corporativos de la Autoridad del Canal de Panamá y su relación con la práctica", [1700, 4200, 2740], ["Valor", "Descripción", "Relación con los subproyectos"], [
    ["Honestidad", "Veracidad en lo que se comparte, rechazo de las acciones que infrinjan la ley y las normas, cuidado de los bienes de la empresa y comunicación clara y sincera.", "Los registros de asistencia se conservan sin alterar su origen y cada ajuste queda documentado con su motivo."],
    ["Lealtad", "Compromiso con los esfuerzos estratégicos de la organización, promoción del cambio para el bienestar de la empresa y dedicación al servicio del país.", "Las soluciones apoyan la transformación digital de la institución."],
    ["Transparencia", "Adhesión al código de ética y conducta, e integridad y rendición de cuentas en las decisiones y acciones.", "La trazabilidad de OPP-S registra quién decidió, cuándo y por qué."],
    ["Responsabilidad", "Administración y custodia del patrimonio de los panameños, contribución al logro de los objetivos y compromiso con la excelencia.", "Se utilizan plataformas ya licenciadas, sin inversión adicional en infraestructura."],
    ["Competitividad", "Búsqueda del más alto nivel de eficiencia y productividad, agregación de valor al cliente y medición del desempeño con estándares internacionales.", "La automatización reduce tiempos y reprocesos y permite medir el desempeño con indicadores."],
    ["Confiabilidad", "Cumplimiento de lo prometido y satisfacción de las necesidades de los clientes con respuestas rápidas y de calidad.", "Los flujos incorporan reintentos y validaciones para operar de forma continua."],
], "Elaboración propia con base en {cite:ACP_Org}."))
a(("h2", "1.4 Objetivos estratégicos"))
a(("p", "Los objetivos estratégicos de la ACP son los siguientes {cite:ACP_Org}:"))
a(("numerada", [
    "Crecer el negocio aumentando el volumen de toneladas para generar mayores ingresos.",
    "Diversificar los ingresos a través de negocios estratégicos.",
    "Maximizar la rentabilidad del negocio mediante la eficacia, la productividad y la gestión efectiva de riesgos.",
    "Estrechar las relaciones con los clientes y fortalecer la inteligencia de negocios.",
    "Asegurar la disponibilidad en volumen y calidad de agua para la operación del canal y para el consumo humano.",
    "Garantizar la aplicación de mejores prácticas de negocio y de buen gobierno corporativo.",
    "Transformar la organización mediante el desarrollo de sus capacidades y competencias.",
    "Fortalecer la imagen, el respeto y la credibilidad del Canal de forma proactiva.",
]))
a(("p", "Los subproyectos documentados en este informe se alinean, en particular, con el tercer objetivo, por su aporte a la eficacia y la productividad de los equipos de ingeniería; con el sexto, porque la trazabilidad y el registro estructurado de las decisiones son prácticas de buen gobierno, y con el séptimo, por el desarrollo de capacidades digitales en los equipos de trabajo."))
a(("h2", "1.5 Organigrama"))
a(("p", "La estructura organizativa de la ACP está encabezada por la Oficina de la Administradora, de la cual dependen la Oficina de Asesoría Jurídica, la Oficina de Asuntos Corporativos, la Oficina de Proyectos Hídricos y la Oficina de Comunicación e Imagen Corporativa, así como seis vicepresidencias: Administración del Recurso Hídrico, Capital Humano, Finanzas, Infraestructura e Ingeniería, Operaciones y Transformación Digital {cite:ACP_Organigrama}. La práctica profesional se desarrolló en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE), perteneciente a la Sección de Ingeniería Electromecánica (INIE) de la División de Ingeniería (INI), adscrita a la Vicepresidencia de Infraestructura e Ingeniería. La Figura {fig+1} presenta esta estructura de forma simplificada."))
a(("fig", "Estructura organizativa simplificada de la ACP y ubicación del equipo INIE-EE", FIG + "fig01_organigrama.png", 5.6, "Elaboración propia con base en {cite:ACP_Organigrama}."))
a(("p", "Dentro de la División de Ingeniería coexisten varias secciones técnicas, cada una con sus equipos de diseño, revisión y supervisión. Esta organización por secciones resultó relevante para el subproyecto 1, porque la solución de marcaciones se diseñó para operar con un flujo por sección y se extendió a las secciones de la división que registran sus turnos en Microsoft Teams. La Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S), contraparte del subproyecto 3, pertenece a un área distinta de la organización, responsable de los sistemas de protección de las instalaciones, lo que exigió diseñar un proceso de colaboración entre unidades."))
a(("h2", "1.6 Productos y servicios"))
a(("p", "De acuerdo con su misión, la ACP conecta la producción con los mercados globales mediante el servicio de tránsito de buques por la vía interoceánica {cite:ACP_Org}. Sus objetivos estratégicos describen, además, líneas de negocio y de servicio complementarias: el crecimiento del negocio por volumen de toneladas, la diversificación de los ingresos mediante negocios estratégicos y la garantía de la disponibilidad de agua, en volumen y calidad, para la operación del Canal y para el consumo humano {cite:ACP_Org}. La estructura organizativa refleja estas líneas con vicepresidencias dedicadas a las operaciones y a la administración del recurso hídrico {cite:ACP_Organigrama}."))
a(("p", "En este contexto, la División de Ingeniería presta servicios técnicos internos de diseño, revisión y supervisión de proyectos de infraestructura. El equipo INIE-EE es responsable del diseño, la revisión y la supervisión de los proyectos de infraestructura eléctrica y electrónica del Canal, y genera entregables como planos, memorias técnicas, especificaciones, cálculos y presupuestos. Muchos de estos proyectos se ejecutan bajo la modalidad de diseño-construcción por parte de contratistas, por lo que la calidad y la completitud de la información técnica que el equipo entrega o revisa influyen directamente en el costo y el plazo de las obras."))
a(("p", "Entre los servicios técnicos del equipo se encuentran el diseño de sistemas eléctricos de potencia y de iluminación, de sistemas electrónicos y de comunicaciones y de sistemas de seguridad electrónica, como videovigilancia, control de acceso y detección de intrusión, en coordinación con la unidad responsable de la protección de las instalaciones. Estos servicios dependen de herramientas de diseño asistido por computadora, como AutoCAD {cite:Pinnacle25}, y de procesos de revisión de planos que son el objeto de los subproyectos 3 y 4."))
a(("h2", "1.7 Análisis de los procesos actuales"))
a(("p", "El diagnóstico realizado en el anteproyecto, complementado con reuniones y observación directa durante las primeras semanas de la práctica, identificó cuatro procesos del equipo INIE-EE con oportunidades de mejora. La Tabla {tab+1} resume la situación observada en cada uno y su efecto sobre la operación del equipo."))
a(("tabla", "Situación de los procesos analizados en el equipo INIE-EE", [2100, 3700, 2840], ["Proceso", "Situación observada", "Efecto"], [
    ["Control de marcaciones, asistencias e inasistencias", "Los colaboradores registran entrada, descanso y salida en Turnos (Shifts) de Microsoft Teams. La verificación de los registros se realiza de forma manual, registro por registro, con consultas individuales por correo o chat para aclarar inconsistencias.", "Mayor tiempo en la toma de decisiones administrativas, dificultad para el manejo oportuno del personal y ajustes sin registro de su motivo."],
    ["Gestión de entregables técnicos", "Los entregables (planos, minutas, memorias, especificaciones, cálculos y presupuestos) no cuentan con un medio centralizado de gestión, clasificación ni control de versiones.", "Menor eficiencia del equipo y dificultad para localizar y controlar la información."],
    ["Indicación de dispositivos de seguridad con OPP-S", "La indicación de dispositivos sobre los planos se coordina de manera informal entre INIE-EE y OPP-S, mediante correos, reuniones y anotaciones sin simbología común.", "Múltiples iteraciones y aclaraciones que retrasan las etapas de diseño y aumentan los tiempos de respuesta; no queda registro de las decisiones."],
    ["Revisión técnica de planos", "Parte de las verificaciones técnicas, como la revisión del cajetín, las revisiones, las fechas, las cotas y la consistencia del formato, es repetitiva y se realiza visualmente, plano por plano.", "Demoras en los procesos de revisión técnica y riesgo de omitir errores de forma en juegos de planos extensos."],
], "Elaboración propia con base en el diagnóstico del anteproyecto y en las reuniones con usuarios."))
a(("p", "En los cuatro procesos se repiten tres patrones. El primero es la dependencia de tareas manuales repetitivas, que consumen tiempo de personal calificado. El segundo es la dispersión de la información en correos electrónicos, hojas de cálculo y archivos personales, que dificulta su consulta y su control. El tercero es la ausencia de un registro estructurado de las decisiones, de modo que no es posible reconstruir quién decidió qué, cuándo y por qué, propiedad que la literatura denomina trazabilidad {cite:Keyence26}."))
a(("h2", "1.8 Identificación de áreas con potencial de automatización y mejora"))
a(("p", "A partir del análisis anterior se identificaron cuatro áreas con potencial de automatización, cada una atendida por un subproyecto. Todas comparten características que favorecen la automatización {cite:RedHat23}: tareas repetitivas, reglas de decisión que pueden expresarse de forma explícita, información disponible en formato digital y participación de varios actores que requieren coordinación y seguimiento."))
a(("bullets", [
    "**Revisión y edición de marcaciones (subproyecto 1):** los registros se encuentran en Turnos de Microsoft Teams, accesibles mediante la API de Microsoft Graph {cite:MS_Graph}, y su validación responde a reglas definibles sobre horarios, descansos, horas extra, días libres y ausencias.",
    "**Gestión de entregables (subproyecto 2):** la clasificación, el control de versiones y los estados de revisión de los entregables pueden centralizarse en una aplicación con un repositorio único.",
    "**Indicación de dispositivos de seguridad (subproyecto 3):** el intercambio entre INIE-EE y OPP-S puede estructurarse en un flujo de solicitud, edición, aprobación y trazabilidad sobre los planos, con una simbología común.",
    "**Revisión de planos con visión artificial (subproyecto 4):** las verificaciones repetitivas de formato y contenido de los planos pueden apoyarse en técnicas de análisis automatizado de documentos, reconocimiento óptico de caracteres y visión artificial {cite:Szeliski22}.",
]))
a(("p", "Estas cuatro áreas coinciden con las consecuencias identificadas en la situación actual del anteproyecto: demoras en el control de marcaciones, demoras en la revisión técnica, falta de un medio centralizado para los entregables y falta de un formato estructurado entre INIE-EE y OPP-S."))
a(("h2", "1.9 Área de la práctica profesional y descripción del puesto"))
a(("p", "Conforme al acuerdo de práctica profesional suscrito entre la ACP, la Universidad Tecnológica de Panamá y el estudiante, la práctica se desarrolló en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la Sección de Ingeniería Electromecánica de la División de Ingeniería, del 11 de mayo al 30 de octubre de 2026, a tiempo completo, de lunes a viernes de 7:00 a. m. a 3:30 p. m., en las instalaciones de la institución en Corozal Oeste. La ACP designó como supervisor inmediato a un ingeniero electricista, supervisor del equipo, responsable de la instrucción, la guía y la evaluación del estudiante, y la universidad designó a la profesora asesora."))
a(("p", "El puesto desempeñado correspondió al de estudiante de práctica profesional en el área de desarrollo de soluciones tecnológicas para el equipo de ingeniería. La Tabla {tab+1} describe sus funciones principales."))
a(("tabla", "Descripción del puesto de práctica profesional", [2600, 6040], ["Aspecto", "Descripción"], [
    ["Ubicación", "Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE), Sección de Ingeniería Electromecánica (INIE), División de Ingeniería, Vicepresidencia de Infraestructura e Ingeniería."],
    ["Dependencia jerárquica", "Supervisor del equipo INIE-EE (ingeniero electricista), con revisiones periódicas del avance."],
    ["Propósito del puesto", "Analizar procesos administrativos y técnicos del equipo y desarrollar soluciones tecnológicas que los automaticen y optimicen, con las plataformas aprobadas por la institución."],
    ["Funciones principales", "• Levantar requerimientos con supervisores, colaboradores y unidades contraparte.\n• Modelar los procesos actuales y propuestos.\n• Diseñar y desarrollar aplicaciones, flujos de automatización, estructuras de datos y scripts.\n• Probar las soluciones con datos reales y corregir las fallas detectadas.\n• Documentar las soluciones y elaborar manuales de usuario.\n• Dar soporte a los usuarios durante la puesta en marcha."],
    ["Usuarios atendidos", "Supervisores y colaboradores de las secciones de la División de Ingeniería, equipo de diseño INIE-EE y especialistas de OPP-S."],
    ["Herramientas", "Power Apps, Power Automate, SharePoint Online, Microsoft Teams, Excel Online con scripts de Office, Microsoft Graph, Power BI, Python y AutoCAD."],
    ["Horario y modalidad", "Tiempo completo, lunes a viernes, de 7:00 a. m. a 3:30 p. m., presencial."],
], "Elaboración propia con base en el acuerdo de práctica profesional."))
a(("p", "El grado de participación del estudiante fue completo en las cinco fases de los subproyectos documentados: el levantamiento de requerimientos, el modelado de procesos, el diseño, el desarrollo, las pruebas, la puesta en marcha y la documentación fueron realizados por el estudiante, con la validación del supervisor y de los usuarios de cada solución. La sección 4.4 detalla las actividades realizadas en la empresa."))

# ================================================================== CAPÍTULO II
a(("seccion", "decimal", None, True))
a(("portadilla", "CAPÍTULO II", "DESCRIPCIÓN DEL PROYECTO"))
a(("salto",))
a(("h2", "2.1 Definición de la problemática"))
a(("p", "El equipo INIE-EE gestiona procesos administrativos y técnicos con una alta dependencia de tareas manuales, información dispersa en correos electrónicos y hojas de cálculo, y coordinación informal con otras unidades. Esta situación incrementa los tiempos de respuesta y los reprocesos, expone los procesos a errores humanos y dificulta conocer quién tomó cada decisión, cuándo y por qué. La problemática puede enunciarse así: los procesos de control de marcaciones, gestión de entregables, indicación de dispositivos de seguridad y revisión técnica de planos del equipo INIE-EE carecen de herramientas que automaticen sus tareas repetitivas, centralicen su información y registren sus decisiones."))
a(("h2", "2.2 Descripción de la problemática"))
a(("p", "En el proceso de **control de marcaciones**, los colaboradores registran su entrada, sus descansos y su salida en el reloj de Turnos de Microsoft Teams. Para cada período, el supervisor debe obtener los registros, revisar cada marcación, identificar horas extra, descansos fuera de lo establecido, jornadas incompletas, marcaciones sin salida y ausencias, consultar individualmente a los colaboradores, corregir los datos y consolidar el reporte. Estas tareas se repiten por cada colaborador y por cada período, y las correcciones no quedan registradas de forma estructurada con su motivo. Además, cada sección de la división organiza sus turnos en su propio equipo de Teams, lo que multiplica el trabajo de consolidación."))
a(("p", "En el proceso de **gestión de entregables**, los planos, memorias, especificaciones, cálculos, presupuestos y minutas se almacenan sin una clasificación común por proyecto y disciplina, sin control de versiones ni estados de revisión, lo que dificulta su localización y su seguimiento. Este subproyecto se documenta por separado, por lo que este informe reserva su espacio."))
a(("p", "En el proceso de **indicación de dispositivos de seguridad**, OPP-S debe señalar sobre los planos arquitectónicos, conceptuales o finales, la cantidad y la ubicación de dispositivos como cámaras de videovigilancia, controles de acceso y alarmas de intrusión. La coordinación se realiza por correo electrónico o en reuniones, sin un repositorio único de versiones, sin una simbología común y sin un registro de las aprobaciones y los rechazos, lo que genera aclaraciones repetidas y retrasos en las etapas de diseño de los proyectos de diseño-construcción."))
a(("p", "En el proceso de **revisión técnica de planos**, los revisores verifican de forma visual, plano por plano, aspectos de forma que se repiten en cada juego de planos: los datos del cajetín, la tabla de revisiones y sus fechas, la numeración y los títulos de las hojas, la presencia y la legibilidad de las cotas y la consistencia entre hojas. En juegos extensos, esta revisión consume horas de personal especializado y está expuesta a omisiones, porque la atención del revisor disminuye con la repetición."))
a(("h2", "2.3 Propuestas de solución"))
a(("p", "Para atender la problemática se propusieron cuatro subproyectos complementarios, definidos en el anteproyecto:"))
a(("bullets", [
    "**Subproyecto 1. Aplicación para la revisión y edición de marcaciones de los colaboradores:** una solución que obtiene automáticamente los turnos y las marcaciones del período, genera el reporte de cada sección, valida cada registro con reglas predefinidas, completa las marcaciones sin salida con la hora esperada para no perder registros, solicita confirmaciones a colaboradores y supervisores por Microsoft Teams y deja constancia de cada ajuste, complementada con una aplicación para consultar, generar y programar reportes.",
    "**Subproyecto 2. Aplicación para la gestión de entregables del equipo:** una aplicación para clasificar, versionar, almacenar y dar seguimiento a los entregables técnicos por proyecto y disciplina. Su documentación se incorporará por separado.",
    "**Subproyecto 3. Aplicación para la indicación de dispositivos de seguridad en proyectos (OPP-S):** una aplicación colaborativa en la que el equipo de diseño registra la solicitud con sus planos, OPP-S asigna un especialista que indica los dispositivos con una simbología estándar u oficial, el equipo de diseño aprueba o rechaza cada indicación con su motivo y el sistema conserva la trazabilidad completa y genera un informe consolidado en PDF.",
    "**Subproyecto 4. Aplicación para la revisión de planos por medio de visión artificial:** una aplicación de escritorio que analiza planos en PDF con técnicas de visión artificial y reconocimiento de texto, verifica reglas de formato y contenido, presenta los hallazgos sobre el plano y genera reportes que sirven como control de calidad preliminar antes de la revisión de ingeniería.",
]))
a(("h2", "2.4 Objetivos"))
a(("h3", "2.4.1 Objetivo general"))
a(("p", "Desarrollar e implementar soluciones tecnológicas orientadas a la optimización de los procesos administrativos y técnicos del Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la Autoridad del Canal de Panamá, mediante el análisis de los procesos actuales, el levantamiento de requerimientos y la construcción de aplicaciones y prototipos funcionales que permitan mejorar la eficiencia operativa, la trazabilidad de la información {cite:Keyence26} y la calidad en la revisión técnica."))
a(("h3", "2.4.2 Objetivos específicos"))
a(("numerada", [
    "Analizar los procesos administrativos y técnicos actuales del equipo INIE-EE, identificando ineficiencias, cuellos de botella y oportunidades de mejora en la gestión de marcaciones, revisión técnica y manejo de información.",
    "Levantar y documentar los requerimientos funcionales y no funcionales de cada uno de los subproyectos, mediante la interacción directa con los usuarios y la elaboración de modelos de procesos as-is y to-be.",
    "Diseñar soluciones tecnológicas que permitan automatizar y optimizar los procesos identificados, garantizando la trazabilidad, consistencia y centralización de la información.",
    "Desarrollar aplicaciones y prototipos funcionales utilizando herramientas como Power Platform y Python {cite:AWS26}, alineados con las necesidades del equipo y las políticas tecnológicas de la institución.",
    "Implementar mecanismos de validación automática y control de calidad en los procesos, con el fin de reducir errores, reprocesos y tiempos de ejecución.",
    "Evaluar el desempeño de las soluciones desarrolladas mediante pruebas con usuarios reales, recopilando retroalimentación para la mejora continua de los sistemas.",
    "Documentar los resultados obtenidos {cite:Atlassian26}, así como las funcionalidades desarrolladas, con el propósito de facilitar su futura implementación, mantenimiento y escalabilidad {cite:Puigdollers22} dentro de la organización.",
]))
a(("p", "La Tabla {tab+1} relaciona cada objetivo específico con las secciones de este informe que documentan su cumplimiento."))
a(("tabla", "Relación entre los objetivos específicos y su desarrollo en el informe", [700, 4300, 3640], ["N.º", "Objetivo específico (resumen)", "Secciones donde se desarrolla"], [
    ["1", "Analizar los procesos actuales e identificar oportunidades de mejora.", "1.7, 1.8, 3.1 y 3.3"],
    ["2", "Levantar y documentar requerimientos y modelar procesos as-is y to-be.", "3.3 y fases 1 a 3 de cada subproyecto en 4.2"],
    ["3", "Diseñar soluciones que garanticen trazabilidad, consistencia y centralización.", "3.5 y fase 4 de cada subproyecto en 4.2"],
    ["4", "Desarrollar aplicaciones y prototipos con Power Platform y Python.", "4.2 y 4.3; documento técnico complementario"],
    ["5", "Implementar validación automática y control de calidad.", "Reglas de validación (4.2.1), aprobación y trazabilidad (4.2.3) y criterios de revisión (4.2.4)"],
    ["6", "Evaluar el desempeño con usuarios reales.", "5.1 a 5.7"],
    ["7", "Documentar resultados y funcionalidades.", "Este informe, sus anexos, los manuales de usuario y el documento técnico complementario"],
], "Elaboración propia."))
a(("h2", "2.5 Justificación del proyecto"))
a(("p", "La revisión de marcaciones involucra a todos los colaboradores y supervisores de las secciones y se repite en cada período, por lo que cualquier reducción del trabajo manual tiene un efecto acumulado considerable. Además, la pérdida de un registro de asistencia, por ejemplo cuando un colaborador olvida marcar su salida, afecta el cálculo de las horas trabajadas y obliga a reconstruir la información de forma manual. La indicación de dispositivos de seguridad, por su parte, condiciona el avance del diseño de los proyectos y requiere un registro confiable de las decisiones tomadas entre dos unidades. La revisión de planos, finalmente, consume horas de personal especializado en verificaciones de forma que pueden asistirse con herramientas automatizadas."))
a(("p", "La automatización permite ejecutar tareas repetitivas con menor intervención humana y con resultados consistentes {cite:RedHat23}. La trazabilidad, entendida como la capacidad de reconstruir el historial de un registro y de sus cambios {cite:Keyence26}, aporta transparencia y respaldo a las decisiones. El uso de plataformas ya aprobadas y licenciadas por la institución evita inversiones en infraestructura adicional y favorece la escalabilidad de las soluciones hacia otras áreas {cite:Puigdollers22}, mientras que su documentación facilita el mantenimiento y la transferencia de conocimiento {cite:Atlassian26}."))
a(("p", "Desde la perspectiva académica, el proyecto permitió aplicar en un ambiente real los conocimientos de la carrera de Licenciatura en Ingeniería de Sistemas de Información, en particular los de ingeniería de software {cite:Sommerville16,Pressman20}, modelado de procesos de negocio {cite:Dumas18}, bases de datos, diseño de interfaces, administración de proyectos y seguridad informática, conforme a los objetivos que el reglamento de la facultad establece para la práctica profesional."))
a(("h2", "2.6 Delimitación del proyecto"))
a(("bullets", [
    "**Temporal:** la práctica profesional se desarrolló del 11 de mayo al 30 de octubre de 2026, en dos bloques de tres meses. Las soluciones se documentan en la versión final consolidada hasta el 2 de diciembre de 2026, que incluye los ajustes de estabilización realizados después de la práctica.",
    "**Organizacional:** el proyecto se desarrolló en el equipo INIE-EE de la División de Ingeniería. El subproyecto 3 involucra a la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) como contraparte, y la solución del subproyecto 1 se extendió a las secciones de la División de Ingeniería que utilizan Turnos de Microsoft Teams.",
    "**Tecnológica:** los subproyectos 1 y 3 utilizan exclusivamente servicios del entorno Microsoft 365 de la institución: Power Apps, Power Automate, SharePoint Online, Microsoft Teams, Excel Online y Power BI. El subproyecto 4 se ejecuta como aplicación de escritorio en Python en los equipos de los revisores, sin servicios externos.",
    "**Funcional:** la solución de marcaciones consulta los registros de asistencia y genera reportes revisados; no modifica los registros de origen ni sustituye los sistemas institucionales de administración de personal. La solución OPP-S gestiona la indicación de dispositivos sobre los planos y no reemplaza las herramientas de diseño. La aplicación de revisión de planos realiza un control de calidad preliminar y no sustituye la revisión de ingeniería ni la firma del profesional responsable.",
]))
a(("h2", "2.7 Alcance del proyecto"))
a(("p", "Para cada subproyecto, el alcance comprende el levantamiento de necesidades con los usuarios, la elaboración de los flujos de trabajo actual y propuesto, la documentación de requerimientos funcionales y no funcionales, el desarrollo de un prototipo funcional y la puesta en marcha de una versión funcional con pruebas en condiciones reales. La Tabla {tab+1} resume los entregables de cada subproyecto documentado."))
a(("tabla", "Entregables de los subproyectos documentados", [2400, 6240], ["Subproyecto", "Entregables"], [
    ["1. Revisión y edición de marcaciones", "• Dieciséis flujos de revisión automática (quince secciones y un grupo de supervisores) y flujos de apoyo.\n• Plantilla de reporte en Excel y siete scripts de Office.\n• Aplicación Documentos de Marcaciones.\n• Listas y biblioteca de SharePoint.\n• Documentación y pruebas de validación."],
    ["2. Gestión de entregables", "Espacio reservado; su documentación se incorporará por separado."],
    ["3. Indicación de dispositivos de seguridad (OPP-S)", "• Aplicación OPP-S con editores de imágenes y de PDF y biblioteca de símbolos.\n• Flujos de automatización y Office Script de conversión de AutoCAD (DXF) a SVG.\n• Sitio, listas y bibliotecas de SharePoint.\n• Manual de usuario y pruebas con proyectos piloto."],
    ["4. Revisión de planos por medio de visión artificial", "• Aplicación de escritorio RevisionPlanos con instalador.\n• Motor de análisis de planos, modelo de clasificación entrenado y diccionarios.\n• Conjunto de pruebas automatizadas.\n• Manual de usuario y documento de siguientes pasos."],
], "Elaboración propia."))
a(("p", "Quedan fuera del alcance la integración con los sistemas institucionales de nómina o de administración de personal, la modificación de los registros de origen en Turnos de Microsoft Teams, el despliegue formal de las soluciones en otras vicepresidencias y la certificación de los planos, que corresponde a los profesionales responsables."))
a(("h2", "2.8 Fases de implementación del proyecto"))
a(("p", "Cada subproyecto se planificó en doce semanas, distribuidas en cinco fases que se ejecutan de forma secuencial con solapamientos parciales, conforme al cronograma del anteproyecto. Los subproyectos 1 y 3 se asignaron al primer bloque (semanas 1 a 12) y los subproyectos 2 y 4, al segundo (semanas 13 a 24). La Tabla {tab+1} presenta la planificación de las fases."))
a(("tabla", "Fases planificadas para cada subproyecto", [700, 5140, 2800], ["N.º", "Fase", "Semanas del bloque"], [
    ["1", "Reuniones con usuarios para identificar necesidades y requerimientos", "Semanas 1 y 2"],
    ["2", "Elaboración de flujos de trabajo (as-is/to-be)", "Semanas 2 a 4"],
    ["3", "Documentación de requerimientos funcionales", "Semanas 4 a 6"],
    ["4", "Desarrollo de prototipo funcional", "Semanas 6 a 9"],
    ["5", "Versión funcional y pruebas con usuarios", "Semanas 9 a 12"],
], "Elaboración propia con base en el cronograma del anteproyecto."))
a(("p", "La Tabla {tab+1} compara el período planificado con el período en que efectivamente se ejecutó cada subproyecto. Las diferencias responden a la metodología iterativa: las soluciones entraron en operación con una primera versión y continuaron mejorándose en ciclos sucesivos a partir de la retroalimentación de los usuarios y del análisis de su funcionamiento."))
a(("tabla", "Período planificado y período ejecutado de cada subproyecto", [2300, 2300, 4040], ["Subproyecto", "Planificado", "Ejecutado"], [
    ["1. Marcaciones", "Mayo a agosto de 2026 (semanas 1 a 12)", "Mayo a julio de 2026 (versiones 3 a 6, en operación desde finales de julio); mejoras de confiabilidad en octubre y noviembre; conservación de las marcaciones sin salida el 2 de diciembre de 2026."],
    ["2. Gestión de entregables", "Agosto a octubre de 2026 (semanas 13 a 24)", "Espacio reservado."],
    ["3. OPP-S", "Mayo a agosto de 2026 (semanas 1 a 12)", "Agosto a octubre de 2026 (primeras versiones y pruebas piloto); entrega final a finales de octubre; ampliaciones de símbolos, informes, adjuntos e importación desde AutoCAD en noviembre y principios de diciembre de 2026."],
    ["4. Revisión de planos", "Agosto a octubre de 2026 (semanas 13 a 24)", "Octubre y noviembre de 2026: versión 1.0.0 a finales de octubre y versión final 2.7.0 en noviembre de 2026."],
], "Elaboración propia con base en el cronograma del anteproyecto y en el registro de versiones."))

a(("h2", "2.9 Metodología y técnicas de investigación aplicadas"))
a(("p", "Conforme al anteproyecto, el trabajo se desarrolló como una investigación de carácter aplicado con enfoque mixto: cualitativo, para comprender los procesos y las necesidades de los usuarios, y cuantitativo, para medir el comportamiento de las soluciones y su efecto sobre los procesos. La Tabla {tab+1} presenta las técnicas utilizadas y su aplicación en cada subproyecto."))
a(("tabla", "Técnicas de investigación aplicadas en los subproyectos", [2300, 3300, 3040], ["Técnica", "Aplicación", "Instrumento o fuente"], [
    ["Entrevistas y reuniones con usuarios", "Levantamiento de necesidades con supervisores, colaboradores, equipo de diseño, especialistas de OPP-S y revisores de planos.", "Notas de reunión, ejemplos de reportes, planos y correos del proceso actual."],
    ["Observación directa", "Ejecución del proceso de revisión de marcaciones, de la coordinación con OPP-S y de la revisión visual de planos.", "Registro de pasos, tiempos y problemas observados."],
    ["Revisión documental", "Normas y guías aplicables, documentación de las plataformas y registros existentes.", "Guía para el desarrollo de planos de la ACP, ASME Y14.5-2018, documentación de Microsoft y de las librerías."],
    ["Análisis de registros de operación", "Medición de ejecuciones, fallas, duraciones y volúmenes de las soluciones en producción.", "Historial de ejecuciones de Power Automate, versiones de Power Apps, listas y bibliotecas de SharePoint."],
    ["Experimentación controlada", "Pruebas de las soluciones con datos reales en entornos aislados y comparación con una referencia independiente.", "Flujos y archivos de prueba, verdad transcrita a mano, conjuntos de control y fuentes cruzadas."],
    ["Pruebas con usuarios", "Uso de las soluciones en condiciones reales y recolección de observaciones.", "Proyectos piloto, períodos reales de marcaciones y planos reales."],
], "Elaboración propia con base en la técnica de investigación del anteproyecto."))
a(("p", "Para asegurar la validez de las mediciones se aplicaron tres criterios. Primero, cada resultado cuantitativo se obtuvo de una fuente verificable (historial de la plataforma, registros de pruebas o archivos generados) y se acompaña del período al que corresponde. Segundo, la exactitud de las soluciones se midió contra referencias independientes: el reporte diario de marcaciones consultado directamente en Teams, en el subproyecto 1, y la verdad transcrita a mano y un conjunto de control que no se usó para ajustar, en el subproyecto 4. Tercero, los cambios se evaluaron comparando la versión nueva con la anterior sobre el mismo conjunto de casos, de modo que las mejoras no dependieran de ejemplos elegidos a favor."))
a(("p", "La metodología de desarrollo fue iterativa e incremental {cite:LarmanBasili03}. Cada iteración produjo una versión utilizable que se probó con datos reales; las observaciones de los usuarios y los hallazgos de la operación alimentaron la iteración siguiente. Esta forma de trabajo se refleja en el número de versiones de cada solución: nueve hitos en la solución de marcaciones, al menos 163 publicaciones de la aplicación OPP-S y quince versiones de la aplicación de revisión de planos."))

# ================================================================== CAPÍTULO III
a(("seccion", "decimal", None, True))
a(("portadilla", "CAPÍTULO III", "ANÁLISIS Y SELECCIÓN DE PROCESOS A AUTOMATIZAR"))
a(("salto",))
a(("h2", "3.1 Identificación de procesos manuales e ineficientes"))
a(("p", "La identificación de los procesos se realizó con tres técnicas de la investigación aplicada con enfoque mixto planteada en el anteproyecto: entrevistas y reuniones con los usuarios, observación directa de la ejecución de los procesos y revisión de los registros y documentos que estos producen. Para cada proceso se documentaron sus actividades, su frecuencia, sus actores y los problemas observados {cite:Wiegers13}. La Tabla {tab+1} detalla las actividades manuales identificadas en los procesos de los subproyectos documentados."))
a(("tabla", "Actividades manuales identificadas en los procesos seleccionados", [1900, 3540, 1500, 1700], ["Proceso", "Actividades manuales", "Frecuencia", "Actores"], [
    ["Revisión de marcaciones", "Obtener los registros del período; revisar entradas, salidas y descansos; calcular horas trabajadas y horas extra; identificar ausencias, días libres y marcaciones sin salida; consultar a cada colaborador; corregir y consolidar el reporte.", "En cada período de revisión de cada sección (diario, semanal, bisemanal o quincenal)", "Colaboradores y supervisores"],
    ["Indicación de dispositivos de seguridad", "Enviar los planos; señalar dispositivos sobre el plano; aclarar ubicaciones y cantidades; incorporar las indicaciones al diseño; dar seguimiento a la aprobación; conservar las versiones.", "En cada proyecto que requiere indicación de dispositivos", "Equipo de diseño, supervisor y especialistas de OPP-S"],
    ["Revisión técnica de planos", "Revisar el cajetín de cada hoja; verificar la tabla de revisiones, las fechas y los títulos; comprobar la presencia y la legibilidad de cotas y textos; comparar hojas y versiones; anotar y comunicar los hallazgos.", "En cada entrega de planos de diseño o de contratistas", "Ingenieros revisores"],
    ["Gestión de entregables", "Espacio reservado.", "—", "—"],
], "Elaboración propia."))
a(("h2", "3.2 Criterios de selección de procesos para automatización"))
a(("p", "Para seleccionar y priorizar los procesos se aplicaron los criterios de la Tabla {tab+1}, basados en las características que favorecen la automatización {cite:RedHat23} y en la viabilidad tecnológica dentro de la institución."))
a(("tabla", "Criterios de selección de procesos para automatización", [2500, 6140], ["Criterio", "Descripción"], [
    ["Frecuencia y volumen", "Número de veces que se ejecuta el proceso y cantidad de registros o documentos que maneja."],
    ["Reglas definibles", "Posibilidad de expresar las decisiones del proceso mediante reglas explícitas y verificables."],
    ["Disponibilidad de datos digitales", "Existencia de la información en sistemas o archivos digitales accesibles mediante conectores, servicios o lectura de archivos."],
    ["Impacto en tiempos y errores", "Reducción esperada de reprocesos, demoras y errores administrativos o técnicos."],
    ["Actores involucrados", "Cantidad de personas y unidades que intervienen y necesidad de coordinación entre ellas."],
    ["Viabilidad tecnológica", "Factibilidad de construir la solución con las plataformas aprobadas por la institución y con los recursos disponibles."],
    ["Sensibilidad de la información", "Necesidad de controlar el acceso a los datos según el rol de cada usuario."],
], "Elaboración propia."))
a(("h2", "3.3 Mapeo de los procesos actuales"))
a(("p", "Los procesos actuales se modelaron con diagramas de flujo de trabajo inspirados en la notación BPMN {cite:OMG_BPMN}, que distinguen los actores en carriles y muestran la secuencia de actividades y decisiones. El modelado del estado actual (as-is) permitió identificar las actividades que podían automatizarse y las que debían conservarse como decisiones humanas, para luego proponer el estado futuro (to-be) {cite:Angeli18,Dumas18}."))
a(("h3", "3.3.1 Proceso actual de revisión de marcaciones"))
a(("p", "La Figura {fig+1} representa el proceso actual de revisión de marcaciones. El supervisor concentra la obtención, la revisión, la consulta y la corrección de los registros, y estas tareas se repiten por cada colaborador y por cada período. Las marcaciones incompletas, como una entrada sin salida, obligan a reconstruir la información con el colaborador."))
a(("fig", "Proceso actual (as-is) de revisión de marcaciones", FIG + "fig02_asis_marcaciones.png", 6.0, "Elaboración propia."))
a(("h3", "3.3.2 Proceso actual de gestión de entregables"))
a(("p", "Espacio reservado para el mapeo del proceso actual de gestión de entregables, que se incorporará con la documentación del subproyecto 2."))
a(("h3", "3.3.3 Proceso actual de indicación de dispositivos de seguridad"))
a(("p", "La Figura {fig+1} representa el proceso actual de indicación de dispositivos de seguridad. El intercambio informal entre el equipo de diseño y OPP-S genera un ciclo de aclaraciones que se repite hasta acordar la ubicación y la cantidad de dispositivos, sin un registro centralizado de versiones ni de decisiones."))
a(("fig", "Proceso actual (as-is) de indicación de dispositivos de seguridad", FIG + "fig05_asis_opps.png", 6.0, "Elaboración propia."))
a(("h3", "3.3.4 Proceso actual de revisión técnica de planos"))
a(("p", "La Figura {fig+1} representa el proceso actual de revisión técnica de planos. El revisor recibe el juego de planos en PDF, revisa visualmente cada hoja, anota los hallazgos en un documento o sobre el propio plano y los comunica al autor, que corrige y vuelve a enviar el juego. Las verificaciones de forma se repiten en cada hoja y en cada versión, sin apoyo de herramientas que las automaticen."))
a(("fig", "Proceso actual (as-is) de revisión técnica de planos", FIG + "fig_asis_planos.png", 6.0, "Elaboración propia."))
a(("h2", "3.4 Priorización de los procesos seleccionados"))
a(("p", "La Tabla {tab+1} resume la valoración cualitativa de los criterios para cada subproyecto. Los subproyectos 1 y 3 se priorizaron para el primer bloque por la frecuencia del proceso de marcaciones, que involucra a todo el personal, y por el efecto de la coordinación con OPP-S sobre los plazos de diseño. Los subproyectos 2 y 4 se asignaron al segundo bloque."))
a(("tabla", "Priorización de los subproyectos", [2440, 1240, 1240, 1240, 1240, 1240], ["Subproyecto", "Frecuencia y volumen", "Reglas definibles", "Datos digitales", "Impacto", "Bloque"], [
    ["1. Revisión de marcaciones", "Alta", "Alta", "Alta", "Alto", "Primero"],
    ["3. Indicación de dispositivos (OPP-S)", "Media", "Media", "Alta", "Alto", "Primero"],
    ["2. Gestión de entregables", "Media", "Media", "Media", "Medio", "Segundo"],
    ["4. Revisión de planos con visión artificial", "Media", "Media", "Alta", "Medio", "Segundo"],
], "Elaboración propia."))
a(("h2", "3.5 Plan de integración de Power Platform y Python"))
a(("p", "El plan de integración asignó a cada tecnología el papel en que aporta más valor. Power Platform se utilizó para los procesos que involucran a varias personas, requieren notificaciones y aprobaciones y trabajan con información almacenada en Microsoft 365; Python se utilizó para el análisis intensivo de documentos e imágenes, que requiere librerías especializadas y procesamiento local. La Tabla {tab+1} presenta los componentes integrados en las soluciones."))
a(("tabla", "Componentes integrados en las soluciones", [2600, 4640, 1400], ["Componente", "Rol en la solución", "Subproyecto"], [
    ["Power Apps (aplicaciones de lienzo)", "Interfaz para consultar, registrar, editar y aprobar información según el rol del usuario {cite:MS_Canvas}.", "1 y 3"],
    ["Power Automate (flujos de nube)", "Orquestación de procesos programados, de eventos de SharePoint y de acciones iniciadas desde las aplicaciones {cite:MS_PA}.", "1 y 3"],
    ["SharePoint Online", "Listas de configuración, usuarios, proyectos, símbolos, comentarios y trazabilidad; bibliotecas de reportes y documentos {cite:MS_SPConn}.", "1 y 3"],
    ["Microsoft Graph", "Consulta de turnos publicados y marcaciones registradas en Turnos de Microsoft Teams {cite:MS_Shift,MS_TimeCard}.", "1"],
    ["Excel Online y scripts de Office", "Cálculo, depuración y formato de los reportes de marcaciones; conversión de dibujos DXF de AutoCAD a SVG {cite:MS_OfficeScripts,MS_OSPA}.", "1 y 3"],
    ["Microsoft Teams", "Tarjetas adaptables y mensajes para confirmar inconsistencias y notificar resultados {cite:MS_Adaptive}.", "1"],
    ["Power BI", "Modelo de horas registradas por proyecto para el reporte de horas {cite:MS_PowerBI}.", "1"],
    ["Adobe PDF Services y conector Mail", "Conversión de planos PDF a imagen y de informes HTML a PDF; notificaciones por correo {cite:MS_Adobe,MS_MailConn}.", "3"],
    ["Python y librerías de análisis", "Lectura de PDF, procesamiento de imagen, reconocimiento de texto, clasificación con un modelo entrenado, interfaz de escritorio y generación de reportes {cite:Python,PyMuPDF}.", "4"],
], "Elaboración propia."))
a(("p", "La integración entre ambos mundos se resolvió por medio de archivos y repositorios comunes: los planos que circulan por la solución OPP-S y por el proceso de revisión se almacenan como archivos PDF en bibliotecas de SharePoint, que el revisor puede abrir en la aplicación de escritorio; los reportes de hallazgos se exportan en formatos que pueden adjuntarse a los expedientes del proyecto. De este modo, la aplicación de Python no requiere credenciales ni conexiones a los servicios en la nube, lo que simplifica su aprobación y su despliegue, y Power Platform conserva el papel de orquestador de los procesos colaborativos."))
a(("h2", "3.6 Resultados esperados"))
a(("p", "Al término de la implementación se esperaban los resultados siguientes, que se evalúan en el Capítulo V:"))
a(("bullets", [
    "Reducir la revisión manual de marcaciones a la atención de excepciones, mediante validaciones automáticas por reglas.",
    "Conservar todas las marcaciones del período, incluso las que no tienen salida registrada, con una salida calculada y una nota para su revisión.",
    "Obtener confirmaciones de colaboradores y supervisores dentro de su herramienta de trabajo habitual, con registro del motivo de cada ajuste.",
    "Disponer de reportes de marcaciones y de horas por sección, generados de forma automática o bajo demanda y almacenados en un repositorio central.",
    "Estructurar la solicitud, la indicación y la aprobación de dispositivos de seguridad en un solo flujo de trabajo con roles definidos.",
    "Estandarizar la representación de los dispositivos mediante una simbología común, ampliable con símbolos oficiales y con dibujos importados desde AutoCAD.",
    "Conservar la trazabilidad de cada cambio de estado, con sus documentos y comentarios, y emitir un informe consolidado al finalizar.",
    "Automatizar las verificaciones repetitivas de forma de los planos y presentar los hallazgos de manera visual y en reportes, para reducir el tiempo de la revisión preliminar.",
]))
