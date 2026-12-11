# -*- coding: utf-8 -*-
"""Contenido del informe de avance (subproyectos 1 y 3), conforme al Plan de Contenido del anteproyecto."""

FIG = "D:/ClaudeTemp/Anteproyecto/figuras/"

PORTADA = [
    ("titulo_portada", "INFORME DE AVANCE DEL TRABAJO DE GRADUACIÓN"),
    ("sub_portada", "Desarrollo del contenido conforme al Plan de Contenido del anteproyecto"),
    ("vacio",),
    ("sub_portada", "Subproyecto 1: Aplicación para la Revisión y Edición de Marcaciones de los Colaboradores"),
    ("sub_portada", "Subproyecto 3: Aplicación para la Indicación de Dispositivos de Seguridad en Proyectos (OPP-S)"),
    ("vacio",),
    ("vacio",),
    ("sub_portada", "Julián Fumarola"),
    ("sub_portada", "Octubre de 2026"),
]

C = []  # contenido principal
a = C.append

# ------------------------------------------------------------------ DEDICATORIA / AGRADECIMIENTO
a(("h1_sin_indice", "DEDICATORIA"))
a(("dedicatoria", "A mi familia, por su apoyo constante y por acompañarme en cada etapa de mi formación profesional."))
a(("dedicatoria", "A quienes, con su ejemplo y su confianza, me motivaron a culminar esta meta."))

a(("h1_sin_indice", "AGRADECIMIENTO"))
a(("p", "Expreso mi agradecimiento a la Autoridad del Canal de Panamá por la oportunidad de desarrollar la práctica profesional en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la División de Ingeniería, y al personal del equipo y de la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) por su disposición para compartir su conocimiento de los procesos y por su participación en las pruebas de las soluciones."))
a(("p", "Agradezco también a mi supervisor en la institución por su acompañamiento y sus revisiones periódicas; a mi asesora, la Mgtr. Maylin Chérigo, por su orientación académica, y a la Facultad de Ingeniería de Sistemas Computacionales de la Universidad Tecnológica de Panamá por la formación recibida."))

# ------------------------------------------------------------------ ÍNDICES
a(("titulo_indice", "ÍNDICE GENERAL"))
a(("toc", 'TOC \\o "1-3" \\h \\z \\u \\b InformeAvance'))
a(("titulo_indice", "ÍNDICE DE TABLAS Y FIGURAS"))
a(("subtitulo_indice", "Índice de tablas"))
a(("toc", 'TOC \\h \\z \\c "Tabla"'))
a(("subtitulo_indice", "Índice de figuras"))
a(("toc", 'TOC \\h \\z \\c "Figura"'))

# ------------------------------------------------------------------ RESUMEN
a(("inicio_marcador",))
a(("h1", "RESUMEN"))
a(("p", "El presente informe documenta el avance del trabajo de graduación en la modalidad de práctica profesional, desarrollado en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la División de Ingeniería de la Autoridad del Canal de Panamá (ACP). De los cuatro subproyectos definidos en el anteproyecto, se presentan los resultados del primer bloque del cronograma: la solución para la revisión y edición de marcaciones de los colaboradores y la solución para la indicación de dispositivos de seguridad en proyectos, desarrollada en colaboración con la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S)."))
a(("p", "Ambas soluciones se construyeron sobre Microsoft Power Platform, con una metodología iterativa e incremental. La solución de marcaciones integra una aplicación de lienzo en Power Apps con dieciséis flujos de Power Automate que, cada día, obtienen los turnos y las marcaciones registradas en Microsoft Teams mediante Microsoft Graph, generan el reporte del período en Excel, aplican reglas de validación automática y solicitan confirmaciones a colaboradores y supervisores por medio de tarjetas adaptables. La solución OPP-S integra una aplicación con editores de imágenes y de documentos PDF, trece flujos de automatización y un conjunto de listas y bibliotecas de SharePoint que soportan el ciclo de revisión y aprobación de planos, la trazabilidad de cada cambio de estado y la generación automática de un reporte consolidado en PDF."))
a(("p", "Entre junio y octubre de 2026 se generaron 291 archivos de reporte en la biblioteca de la solución de marcaciones. En el período observado, trece de los quince flujos de sección y el flujo de supervisores registraron 5 ejecuciones fallidas de 508 (1.0 %), y la solución OPP-S redujo su tasa semanal de ejecuciones fallidas de 19.4 % a 6.3 % durante la etapa de pruebas. Se concluye que ambas soluciones centralizan la información, aportan trazabilidad y reducen tareas manuales repetitivas; se formulan recomendaciones para su consolidación operativa."))
a(("p", "**Palabras clave:** automatización de procesos, Power Platform, Power Automate, Power Apps, marcaciones, trazabilidad, dispositivos de seguridad."))

# ------------------------------------------------------------------ INTRODUCCIÓN
a(("h1", "INTRODUCCIÓN"))
a(("p", "La Autoridad del Canal de Panamá cuenta, dentro de su División de Ingeniería, con equipos técnicos especializados en el diseño, la revisión y la supervisión de proyectos de infraestructura. En el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) se identificaron oportunidades de mejora en cuatro procesos: el control y la verificación de las marcaciones del personal, la gestión de los entregables técnicos, la indicación de dispositivos de seguridad sobre planos en coordinación con la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) y la revisión técnica de planos."))
a(("p", "Para atenderlas, la práctica profesional se organizó en cuatro subproyectos agrupados en dos bloques de tres meses. Este informe corresponde al primer bloque y desarrolla, conforme al Plan de Contenido del anteproyecto, los subproyectos 1 (revisión y edición de marcaciones) y 3 (indicación de dispositivos de seguridad en proyectos). Los subproyectos 2 (gestión de entregables) y 4 (revisión de planos por medio de visión artificial) se documentarán al concluir el segundo bloque del cronograma."))
a(("p", "El trabajo se desarrolló con una metodología iterativa e incremental [8], que inicia con el levantamiento de requerimientos con los usuarios [7] y avanza mediante prototipos funcionales que se validan y ajustan en cada ciclo. Las soluciones se construyeron con las herramientas de Microsoft Power Platform aprobadas por la institución: Power Apps para las aplicaciones [11], Power Automate para la automatización de flujos de trabajo [10] y SharePoint como repositorio central de información."))
a(("p", "El documento se organiza en cinco capítulos. El Capítulo I presenta los antecedentes de la empresa; el Capítulo II, la descripción del proyecto; el Capítulo III, el análisis y la selección de los procesos a automatizar; el Capítulo IV, el proceso de implementación de las soluciones, y el Capítulo V, los resultados obtenidos. Finalmente, se exponen las conclusiones, las recomendaciones, las referencias bibliográficas y los anexos."))

# ------------------------------------------------------------------ CAPÍTULO I
a(("h1", "CAPÍTULO I - ANTECEDENTES DE LA EMPRESA"))
a(("h2", "1.1 Historia de la empresa"))
a(("p", "La Autoridad del Canal de Panamá es la entidad autónoma del Estado panameño responsable de administrar, operar, conservar y modernizar el Canal de Panamá, y fue creada por el Título XIV de la Constitución Política de la República de Panamá [1], [2]. La vía interoceánica se abrió a la navegación en 1914 [3] y Panamá asumió el control total de su operación y administración al mediodía del 31 de diciembre de 1999, en cumplimiento de los Tratados Torrijos-Carter, suscritos en 1977 [4]."))
a(("p", "Para asegurar una transferencia ordenada, en 1994 se modificó la Constitución Nacional para incluir un título dedicado al Canal de Panamá y, el 14 de mayo de 1997, la Asamblea Legislativa aprobó la ley orgánica de la ACP. Esta ley, de 11 de junio de 1997, establece las normas para la organización y el funcionamiento de la entidad, que goza de autonomía financiera, patrimonio propio y derecho de administrarlo [2]."))
a(("p", "Bajo administración panameña se emprendió la ampliación del Canal: el 22 de octubre de 2006 los panameños aprobaron mediante referéndum la ampliación, la construcción inició oficialmente el 3 de septiembre de 2007 y el Canal ampliado se inauguró el 26 de junio de 2016 [4]."))
a(("h2", "1.2 Misión y visión"))
a(("p", "La misión y la visión institucionales, publicadas por la ACP [1], son las siguientes:"))
a(("bullets", [
    "**Misión:** “Contribuir de forma sostenible a la prosperidad de Panamá, a través de nuestro valioso equipo humano, conectando la producción con los mercados globales para aportar valor a nuestros clientes.”",
    "**Visión:** “Líder en conectividad global e impulsor del progreso de Panamá.”",
]))
a(("h2", "1.3 Valores estratégicos"))
a(("p", "La ACP declara seis valores corporativos que orientan la conducta de su equipo humano [1]. La Tabla 1 resume su contenido."))
a(("table", "Valores corporativos de la Autoridad del Canal de Panamá", [2200, 7520], ["Valor", "Descripción"], [
    ["Honestidad", "Veracidad en lo que se comparte, rechazo de las acciones que infrinjan la ley y las normas, cuidado de los bienes de la empresa y comunicación clara y sincera."],
    ["Lealtad", "Compromiso con los esfuerzos estratégicos de la organización, promoción del cambio para el bienestar de la empresa y dedicación al servicio del país."],
    ["Transparencia", "Adhesión al código de ética y conducta, e integridad y rendición de cuentas en las decisiones y acciones."],
    ["Responsabilidad", "Administración y custodia del patrimonio de los panameños, contribución al logro de los objetivos y compromiso con la excelencia."],
    ["Competitividad", "Búsqueda del más alto nivel de eficiencia y productividad, agregación de valor al cliente y medición del desempeño con estándares internacionales."],
    ["Confiabilidad", "Cumplimiento de lo prometido y satisfacción de las necesidades de los clientes con respuestas rápidas y de calidad."],
], "Elaboración propia con base en [1]."))
a(("h2", "1.4 Objetivos estratégicos"))
a(("p", "Los objetivos estratégicos de la ACP son los siguientes [1]:"))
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
a(("p", "Los subproyectos documentados en este informe se alinean, en particular, con el tercer objetivo, por su aporte a la eficacia y la productividad, y con el séptimo, por el desarrollo de capacidades digitales en los equipos de trabajo."))
a(("h2", "1.5 Organigrama"))
a(("p", "La estructura organizativa de la ACP está encabezada por la Oficina de la Administradora, de la cual dependen la Oficina de Asesoría Jurídica, la Oficina de Asuntos Corporativos, la Oficina de Proyectos Hídricos y la Oficina de Comunicación e Imagen Corporativa, así como seis vicepresidencias: Administración del Recurso Hídrico, Capital Humano, Finanzas, Infraestructura e Ingeniería, Operaciones y Transformación Digital [5]. La práctica profesional se desarrolla en el Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE), perteneciente a la Sección de Ingeniería Electromecánica (INIE) de la División de Ingeniería (INI), adscrita a la Vicepresidencia de Infraestructura e Ingeniería. La Figura 1 presenta esta estructura de forma simplificada."))
a(("fig", "Estructura organizativa simplificada de la ACP y ubicación del equipo INIE-EE", FIG + "fig01_organigrama.png", 5.9, "Elaboración propia con base en [5]."))
a(("h2", "1.6 Productos y servicios"))
a(("p", "De acuerdo con su misión, la ACP conecta la producción con los mercados globales mediante el servicio de tránsito de buques por la vía interoceánica [1]. Sus objetivos estratégicos describen, además, líneas de negocio y de servicio complementarias: el crecimiento del negocio por volumen de toneladas, la diversificación de los ingresos mediante negocios estratégicos y la garantía de la disponibilidad de agua, en volumen y calidad, para la operación del Canal y para el consumo humano [1]. La estructura organizativa refleja estas líneas con vicepresidencias dedicadas a las operaciones y a la administración del recurso hídrico [5]."))
a(("p", "En este contexto, la División de Ingeniería presta servicios técnicos internos de diseño, revisión y supervisión de proyectos de infraestructura. El equipo INIE-EE es responsable del diseño, la revisión y la supervisión de los proyectos de infraestructura eléctrica y electrónica del Canal, y genera entregables como planos, memorias técnicas, especificaciones, cálculos y presupuestos."))
a(("h2", "1.7 Análisis de los procesos actuales"))
a(("p", "El diagnóstico realizado en el anteproyecto identificó cuatro procesos del equipo INIE-EE con oportunidades de mejora. La Tabla 2 resume la situación observada en cada uno y su efecto sobre la operación del equipo."))
a(("table", "Situación de los procesos analizados en el equipo INIE-EE", [2300, 4100, 3320], ["Proceso", "Situación observada", "Efecto"], [
    ["Control de marcaciones, asistencias e inasistencias", "La verificación de los registros del reloj de asistencia se realiza de forma manual, registro por registro, con consultas individuales para aclarar inconsistencias.", "Mayor tiempo en la toma de decisiones administrativas y dificultad para el manejo oportuno del personal."],
    ["Gestión de entregables técnicos", "Los entregables (planos, minutas, memorias, especificaciones, cálculos y presupuestos) no cuentan con un medio centralizado de gestión.", "Menor eficiencia del equipo y dificultad para localizar y controlar la información."],
    ["Indicación de dispositivos de seguridad con OPP-S", "La indicación de dispositivos sobre los planos se coordina de manera informal entre INIE-EE y OPP-S.", "Múltiples iteraciones y aclaraciones que retrasan las etapas de diseño y aumentan los tiempos de respuesta."],
    ["Revisión técnica de planos", "Parte de las verificaciones técnicas es repetitiva y consume tiempo y recursos humanos.", "Demoras en los procesos de revisión técnica."],
], "Elaboración propia con base en el diagnóstico del anteproyecto."))
a(("h2", "1.8 Identificación de áreas con potencial de automatización y mejora"))
a(("p", "A partir del análisis anterior se identificaron cuatro áreas con potencial de automatización, cada una atendida por un subproyecto. Todas comparten características que favorecen la automatización [6]: tareas repetitivas, reglas de decisión que pueden expresarse de forma explícita, información disponible en formato digital y participación de varios actores que requieren coordinación y seguimiento."))
a(("bullets", [
    "**Revisión y edición de marcaciones (subproyecto 1):** los registros se encuentran en Turnos (Shifts) de Microsoft Teams y su validación responde a reglas definibles sobre horarios, descansos, horas extra y ausencias.",
    "**Gestión de entregables (subproyecto 2):** la clasificación, el control de versiones y los estados de revisión de los entregables pueden centralizarse en una aplicación con un repositorio único.",
    "**Indicación de dispositivos de seguridad (subproyecto 3):** el intercambio entre INIE-EE y OPP-S puede estructurarse en un flujo de solicitud, edición, aprobación y trazabilidad sobre los planos.",
    "**Revisión de planos con visión artificial (subproyecto 4):** las verificaciones repetitivas de formato y contenido de los planos pueden apoyarse en técnicas de análisis automatizado de documentos.",
]))
a(("p", "Conforme al cronograma, este informe desarrolla las áreas correspondientes a los subproyectos 1 y 3."))

# ------------------------------------------------------------------ CAPÍTULO II
a(("h1", "CAPÍTULO II - DESCRIPCIÓN DEL PROYECTO"))
a(("h2", "2.1 Definición de la problemática"))
a(("p", "El equipo INIE-EE gestiona procesos administrativos y técnicos con una alta dependencia de tareas manuales, información dispersa en correos electrónicos y hojas de cálculo, y coordinación informal con otras unidades. Esta situación incrementa los tiempos de respuesta y los reprocesos, y dificulta conocer quién tomó cada decisión, cuándo y por qué."))
a(("h2", "2.2 Descripción de la problemática"))
a(("p", "En el proceso de **control de marcaciones**, los colaboradores registran su entrada, su descanso y su salida en el reloj de Turnos de Microsoft Teams. Para cada período, el supervisor debe obtener los registros, revisar cada marcación, identificar horas extra, descansos fuera de lo establecido, jornadas incompletas y ausencias, consultar individualmente a los colaboradores, corregir los datos y consolidar el reporte. Estas tareas se repiten por cada colaborador y por cada período, y las correcciones no quedan registradas de forma estructurada con su motivo."))
a(("p", "En el proceso de **indicación de dispositivos de seguridad**, OPP-S debe señalar sobre los planos arquitectónicos, conceptuales o finales, la cantidad y la ubicación de dispositivos como cámaras de videovigilancia, controles de acceso y alarmas de intrusión. La coordinación se realiza por correo electrónico o en reuniones, sin un repositorio único de versiones ni un registro de las aprobaciones y los rechazos, lo que genera aclaraciones repetidas y retrasos en las etapas de diseño de los proyectos de diseño-construcción."))
a(("p", "Los procesos de gestión de entregables y de revisión técnica de planos presentan problemáticas descritas en el anteproyecto, que se abordarán en el segundo bloque de la práctica."))
a(("h2", "2.3 Propuestas de solución"))
a(("p", "Para atender la problemática se propusieron cuatro subproyectos complementarios. Este informe detalla los dos correspondientes al primer bloque:"))
a(("bullets", [
    "**Subproyecto 1. Aplicación para la revisión y edición de marcaciones de los colaboradores:** una solución que obtiene automáticamente los turnos y las marcaciones del período, genera el reporte de cada sección, valida cada registro con reglas predefinidas, solicita confirmaciones a colaboradores y supervisores por Microsoft Teams y deja constancia de cada ajuste, complementada con una aplicación para consultar, generar y programar reportes.",
    "**Subproyecto 3. Aplicación para la indicación de dispositivos de seguridad en proyectos (OPP-S):** una aplicación colaborativa en la que el equipo de diseño registra la solicitud con sus planos, OPP-S asigna un especialista que indica los dispositivos con una simbología estándar, el equipo de diseño aprueba o rechaza cada indicación con su motivo y el sistema conserva la trazabilidad completa y genera un reporte consolidado en PDF.",
]))
a(("p", "Los subproyectos 2 (aplicación para la gestión de entregables del equipo) y 4 (aplicación para la revisión de planos por medio de visión artificial) corresponden al segundo bloque del cronograma."))
a(("h2", "2.4 Objetivos"))
a(("h3", "2.4.1 Objetivo general"))
a(("p", "Desarrollar e implementar soluciones tecnológicas orientadas a la optimización de los procesos administrativos y técnicos del Equipo de Ingeniería Eléctrica y Electrónica (INIE-EE) de la Autoridad del Canal de Panamá, mediante el análisis de los procesos actuales, el levantamiento de requerimientos y la construcción de aplicaciones y prototipos funcionales que permitan mejorar la eficiencia operativa, la trazabilidad de la información y la calidad en la revisión técnica."))
a(("h3", "2.4.2 Objetivos específicos"))
a(("numerada", [
    "Analizar los procesos administrativos y técnicos actuales del equipo INIE-EE, identificando ineficiencias, cuellos de botella y oportunidades de mejora en la gestión de marcaciones, revisión técnica y manejo de información.",
    "Levantar y documentar los requerimientos funcionales y no funcionales de cada uno de los subproyectos, mediante la interacción directa con los usuarios y la elaboración de modelos de procesos as-is y to-be.",
    "Diseñar soluciones tecnológicas que permitan automatizar y optimizar los procesos identificados, garantizando la trazabilidad, consistencia y centralización de la información.",
    "Desarrollar aplicaciones y prototipos funcionales utilizando herramientas como Power Platform y Python, alineados con las necesidades del equipo y las políticas tecnológicas de la institución.",
    "Implementar mecanismos de validación automática y control de calidad en los procesos, con el fin de reducir errores, reprocesos y tiempos de ejecución.",
    "Evaluar el desempeño de las soluciones desarrolladas mediante pruebas con usuarios reales, recopilando retroalimentación para la mejora continua de los sistemas.",
    "Documentar los resultados obtenidos, así como las funcionalidades desarrolladas, con el propósito de facilitar su futura implementación, mantenimiento y escalabilidad dentro de la organización.",
]))
a(("h2", "2.5 Justificación del proyecto"))
a(("p", "La revisión de marcaciones involucra a todos los colaboradores y supervisores de las secciones y se repite en cada período, por lo que cualquier reducción del trabajo manual tiene un efecto acumulado considerable. La indicación de dispositivos de seguridad, por su parte, condiciona el avance del diseño de los proyectos y requiere un registro confiable de las decisiones tomadas entre dos unidades."))
a(("p", "La automatización permite ejecutar tareas repetitivas con menor intervención humana y con resultados consistentes [6]. La trazabilidad, entendida como la capacidad de reconstruir el historial de un registro y de sus cambios [9], aporta transparencia y respaldo a las decisiones. El uso de plataformas ya aprobadas por la institución evita inversiones en infraestructura adicional y favorece la escalabilidad de las soluciones hacia otras áreas [23], mientras que su documentación facilita el mantenimiento y la transferencia de conocimiento [22]."))
a(("h2", "2.6 Delimitación del proyecto"))
a(("bullets", [
    "**Temporal:** la práctica profesional se desarrolla en seis meses, divididos en dos bloques de tres meses. Este informe cubre el primer bloque, que comprende los subproyectos 1 y 3.",
    "**Organizacional:** el proyecto se desarrolla en el equipo INIE-EE de la División de Ingeniería. El subproyecto 3 involucra a la Unidad de Sistemas de Protección y Evaluación de Riesgo (OPP-S) como contraparte, y la solución del subproyecto 1 se extendió a las secciones de la División de Ingeniería que utilizan Turnos de Microsoft Teams.",
    "**Tecnológica:** las soluciones utilizan exclusivamente servicios del entorno Microsoft 365 de la institución: Power Apps, Power Automate, SharePoint Online, Microsoft Teams, Excel Online y Power BI. El uso de Python se reserva para los subproyectos que lo requieran.",
    "**Funcional:** la solución de marcaciones consulta los registros de asistencia y genera reportes revisados; no modifica los registros de origen ni sustituye los sistemas institucionales de administración de personal. La solución OPP-S gestiona la indicación de dispositivos sobre los planos y no reemplaza las herramientas de diseño.",
]))
a(("h2", "2.7 Alcance del proyecto"))
a(("p", "Para cada subproyecto del primer bloque, el alcance comprende el levantamiento de necesidades con los usuarios, la elaboración de los flujos de trabajo actual y propuesto, la documentación de requerimientos funcionales, el desarrollo de un prototipo funcional y la puesta en marcha de una versión funcional con pruebas en condiciones reales. Los entregables incluyen las aplicaciones de Power Apps, los flujos de Power Automate, las estructuras de datos en SharePoint y la documentación presentada en este informe."))
a(("p", "Quedan fuera del alcance la integración con los sistemas institucionales de nómina o de administración de personal, la modificación de los registros de origen en Turnos de Microsoft Teams y el despliegue formal de las soluciones en otras vicepresidencias."))
a(("h2", "2.8 Fases de implementación del proyecto"))
a(("p", "Cada subproyecto del primer bloque se planificó en doce semanas, distribuidas en cinco fases que se ejecutan de forma secuencial con solapamientos parciales. La Tabla 3 presenta la planificación, idéntica para los subproyectos 1 y 3."))
a(("table", "Fases planificadas para los subproyectos del primer bloque", [700, 6220, 2800], ["N.º", "Fase", "Semanas planificadas"], [
    ["1", "Reuniones con usuarios para identificar necesidades y requerimientos", "Semanas 1 y 2"],
    ["2", "Elaboración de flujos de trabajo (as-is/to-be)", "Semanas 2 a 4"],
    ["3", "Documentación de requerimientos funcionales", "Semanas 4 a 6"],
    ["4", "Desarrollo de prototipo funcional", "Semanas 6 a 9"],
    ["5", "Versión funcional y pruebas con usuarios", "Semanas 9 a 12"],
], "Elaboración propia con base en el cronograma del anteproyecto."))
a(("p", "Los subproyectos 2 y 4 siguen la misma secuencia de fases durante las semanas 13 a 24."))

# ------------------------------------------------------------------ CAPÍTULO III
a(("h1", "CAPÍTULO III - ANÁLISIS Y SELECCIÓN DE PROCESOS A AUTOMATIZAR"))
a(("h2", "3.1 Identificación de procesos manuales e ineficientes"))
a(("p", "La Tabla 4 detalla las actividades manuales identificadas en los dos procesos seleccionados para el primer bloque, su frecuencia y los actores que participan."))
a(("table", "Actividades manuales identificadas en los procesos seleccionados", [2000, 4300, 1700, 1720], ["Proceso", "Actividades manuales", "Frecuencia", "Actores"], [
    ["Revisión de marcaciones", "Obtener los registros del período; revisar entradas, salidas y descansos; calcular horas trabajadas y horas extra; identificar ausencias; consultar a cada colaborador; corregir y consolidar el reporte.", "En cada período de revisión de cada sección", "Colaboradores y supervisores"],
    ["Indicación de dispositivos de seguridad", "Enviar los planos; señalar dispositivos sobre el plano; aclarar ubicaciones y cantidades; incorporar las indicaciones al diseño; dar seguimiento a la aprobación.", "En cada proyecto que requiere indicación de dispositivos", "Equipo de diseño, supervisor y especialistas de OPP-S"],
], "Elaboración propia."))
a(("h2", "3.2 Criterios de selección de procesos para automatización"))
a(("p", "Para seleccionar y priorizar los procesos se aplicaron los criterios de la Tabla 5."))
a(("table", "Criterios de selección de procesos para automatización", [2600, 7120], ["Criterio", "Descripción"], [
    ["Frecuencia y volumen", "Número de veces que se ejecuta el proceso y cantidad de registros o documentos que maneja."],
    ["Reglas definibles", "Posibilidad de expresar las decisiones del proceso mediante reglas explícitas y verificables."],
    ["Disponibilidad de datos digitales", "Existencia de la información en sistemas o archivos digitales accesibles mediante conectores o servicios."],
    ["Impacto en tiempos y errores", "Reducción esperada de reprocesos, demoras y errores administrativos."],
    ["Actores involucrados", "Cantidad de personas y unidades que intervienen y necesidad de coordinación entre ellas."],
    ["Viabilidad tecnológica", "Factibilidad de construir la solución con las plataformas aprobadas por la institución."],
    ["Sensibilidad de la información", "Necesidad de controlar el acceso a los datos según el rol de cada usuario."],
], "Elaboración propia."))
a(("h2", "3.3 Mapeo de los procesos actuales"))
a(("p", "La Figura 2 representa el proceso actual de revisión de marcaciones. El supervisor concentra la obtención, la revisión, la consulta y la corrección de los registros, y estas tareas se repiten por cada colaborador y por cada período."))
a(("fig", "Proceso actual (as-is) de revisión de marcaciones", FIG + "fig02_asis_marcaciones.png", 6.2, "Elaboración propia."))
a(("p", "La Figura 3 representa el proceso actual de indicación de dispositivos de seguridad. El intercambio informal entre el equipo de diseño y OPP-S genera un ciclo de aclaraciones que se repite hasta acordar la ubicación y la cantidad de dispositivos, sin un registro centralizado de versiones ni de decisiones."))
a(("fig", "Proceso actual (as-is) de indicación de dispositivos de seguridad", FIG + "fig05_asis_opps.png", 6.2, "Elaboración propia."))
a(("h2", "3.4 Priorización de los procesos seleccionados"))
a(("p", "La Tabla 6 resume la valoración cualitativa de los criterios para cada subproyecto. Los subproyectos 1 y 3 se priorizaron para el primer bloque por la frecuencia del proceso de marcaciones, que involucra a todo el personal, y por el efecto de la coordinación con OPP-S sobre los plazos de diseño."))
a(("table", "Priorización de los subproyectos", [2600, 1780, 1780, 1780, 1780], ["Subproyecto", "Frecuencia y volumen", "Reglas definibles", "Datos digitales disponibles", "Bloque asignado"], [
    ["1. Revisión de marcaciones", "Alta", "Alta", "Alta", "Primero"],
    ["3. Indicación de dispositivos (OPP-S)", "Media", "Media", "Alta", "Primero"],
    ["2. Gestión de entregables", "Media", "Media", "Media", "Segundo"],
    ["4. Revisión de planos con visión artificial", "Media", "Media", "Media", "Segundo"],
], "Elaboración propia."))
a(("h2", "3.5 Plan de integración de Power Platform y Python"))
a(("p", "Las soluciones del primer bloque se integraron con los componentes de la Tabla 7. Power Apps proporciona la interfaz de usuario, Power Automate orquesta los procesos y SharePoint actúa como repositorio central de datos y documentos [12], [18]. Para el subproyecto 1, los turnos y las marcaciones se obtienen de Turnos de Microsoft Teams mediante la API de Microsoft Graph [13]-[15]; los reportes se procesan con scripts de Office en Excel [16] y la interacción con los usuarios se realiza con tarjetas adaptables en Teams [17]. Para el subproyecto 3, las conversiones de documentos se realizan con el conector de Adobe PDF Services [19]."))
a(("table", "Componentes integrados en las soluciones del primer bloque", [2800, 5320, 1600], ["Componente", "Rol en la solución", "Subproyecto"], [
    ["Power Apps (aplicaciones de lienzo)", "Interfaz para consultar, registrar, editar y aprobar información según el rol del usuario.", "1 y 3"],
    ["Power Automate (flujos de nube)", "Orquestación de procesos programados, de eventos de SharePoint y de acciones iniciadas desde las aplicaciones.", "1 y 3"],
    ["SharePoint Online", "Listas de configuración, usuarios, proyectos, comentarios y trazabilidad; bibliotecas de reportes y documentos.", "1 y 3"],
    ["Microsoft Graph", "Consulta de turnos publicados y marcaciones registradas en Turnos de Microsoft Teams.", "1"],
    ["Excel Online y scripts de Office", "Cálculo y formato de los reportes de marcaciones; empaquetado del consolidado de OPP-S.", "1 y 3"],
    ["Microsoft Teams", "Tarjetas adaptables y mensajes para confirmar inconsistencias y notificar resultados.", "1"],
    ["Power BI", "Consulta del modelo de horas registradas por proyecto para el reporte de horas.", "1"],
    ["Adobe PDF Services", "Conversión de planos PDF a imagen y del consolidado HTML a PDF.", "3"],
    ["Office 365 Outlook y Office 365 Users", "Notificaciones por correo y búsqueda de personas en el directorio institucional.", "1 y 3"],
], "Elaboración propia."))
a(("p", "Python se reserva para los subproyectos que requieren procesamiento de datos o análisis de documentos, como el de revisión de planos por medio de visión artificial, mediante librerías como pandas, PyMuPDF, pdfplumber, openpyxl y ezdxf [24]. En el primer bloque, las necesidades se cubrieron con Power Platform y scripts de Office, sin requerir infraestructura adicional."))
a(("h2", "3.6 Resultados esperados"))
a(("bullets", [
    "Reducir la revisión manual de marcaciones a la atención de excepciones, mediante validaciones automáticas por reglas.",
    "Obtener confirmaciones de colaboradores y supervisores dentro de su herramienta de trabajo habitual, con registro del motivo de cada ajuste.",
    "Disponer de reportes de marcaciones y de horas por sección, generados de forma automática o bajo demanda y almacenados en un repositorio central.",
    "Estructurar la solicitud, la indicación y la aprobación de dispositivos de seguridad en un solo flujo de trabajo con roles definidos.",
    "Estandarizar la representación de los dispositivos mediante una simbología común sobre los planos.",
    "Conservar la trazabilidad de cada cambio de estado, con sus documentos y comentarios, y emitir un reporte consolidado al finalizar.",
]))

# ------------------------------------------------------------------ CAPÍTULO IV
a(("h1", "CAPÍTULO IV - PROCESO DE IMPLEMENTACIÓN DE LAS SOLUCIONES"))
a(("h2", "4.1 Descripción detallada del proceso de implementación"))
a(("p", "La implementación siguió un enfoque iterativo e incremental [8]. Cada ciclo partió de las necesidades levantadas con los usuarios, produjo una versión utilizable de la solución, la validó con datos reales y ajustó la lógica a partir de los resultados. Las soluciones se construyeron en el entorno de Power Platform de la institución y sus versiones sucesivas quedaron registradas en la plataforma, lo que permitió reconstruir la evolución de cada componente."))
a(("p", "Durante la operación se revisó el historial de ejecuciones de los flujos para identificar fallas, analizar su causa y aplicar correcciones. Como mecanismo de tolerancia a fallas temporales se incorporaron políticas de reintento y reintentos diferidos en las acciones críticas, conforme a las prácticas de gestión de errores de la plataforma [21]."))
a(("h2", "4.2 Fases de cada proyecto"))
a(("h3", "4.2.1 Subproyecto 1: revisión y edición de marcaciones"))
a(("h4", "Reuniones con usuarios para identificar necesidades y requerimientos"))
a(("p", "El levantamiento de necesidades se realizó con supervisores y administradores de las secciones, quienes describieron el proceso de revisión y los casos que requieren atención. Se identificaron las siguientes necesidades principales: revisar los registros con una periodicidad propia de cada supervisor; restringir el acceso de cada usuario a la información de sus secciones; detectar automáticamente horas extra, descansos fuera de lo establecido, jornadas incompletas y ausencias; confirmar los casos con el propio colaborador; conservar los reportes en un repositorio consultable, y disponer de reportes de las horas registradas por proyecto."))
a(("h4", "Elaboración de flujos de trabajo (as-is/to-be)"))
a(("p", "El proceso actual se presentó en la Figura 2. La Figura 4 muestra el proceso propuesto: la ejecución diaria de un flujo por sección determina si corresponde procesar un período, obtiene los turnos y las marcaciones, genera el reporte, evalúa cada registro con reglas y solo solicita la intervención de las personas cuando una regla detecta un caso que requiere confirmación."))
a(("fig", "Proceso propuesto (to-be) de revisión de marcaciones", FIG + "fig03_tobe_marcaciones.png", 6.2, "Elaboración propia."))
a(("h4", "Documentación de requerimientos funcionales"))
a(("p", "La Tabla 8 presenta los requerimientos funcionales de la solución y la Tabla 9, los requerimientos no funcionales."))
a(("table", "Requerimientos funcionales del subproyecto 1", [1100, 8620], ["Código", "Requerimiento"], [
    ["RF-M01", "Generar automáticamente el reporte de marcaciones de cada sección según la recurrencia configurada: diaria, semanal, bisemanal o quincenal."],
    ["RF-M02", "Obtener los turnos publicados y las marcaciones del período desde Turnos de Microsoft Teams."],
    ["RF-M03", "Calcular en el reporte las horas trabajadas, los descansos y las horas posteriores al turno programado."],
    ["RF-M04", "Identificar días libres, cambios de turno y marcaciones duplicadas."],
    ["RF-M05", "Evaluar cada registro con las reglas de validación definidas (Tabla 11)."],
    ["RF-M06", "Solicitar la confirmación del colaborador y, cuando corresponda o no haya respuesta, la del supervisor, mediante tarjetas adaptables, con escalamiento al supervisor cuando no hay respuesta."],
    ["RF-M07", "Registrar en el reporte la corrección aplicada y una nota explicativa, y marcar cada registro como revisado."],
    ["RF-M08", "Notificar al supervisor la finalización del procesamiento de su reporte."],
    ["RF-M09", "Consultar, filtrar por sección y fecha, abrir y eliminar reportes desde la aplicación, según el rol del usuario."],
    ["RF-M10", "Generar reportes bajo demanda indicando la sección y el período."],
    ["RF-M11", "Programar reportes automáticos por supervisor, sección y recurrencia."],
    ["RF-M12", "Generar reportes de horas registradas por proyecto para una o varias secciones y un período, bajo demanda o de forma programada."],
    ["RF-M13", "Administrar los usuarios, sus secciones y sus roles de acceso."],
], "Elaboración propia."))
a(("table", "Requerimientos no funcionales del subproyecto 1", [1100, 8620], ["Código", "Requerimiento"], [
    ["RNF-M01", "Seguridad: cada usuario accede únicamente a los reportes de las secciones que tiene asignadas; el rol de administrador accede a todas."],
    ["RNF-M02", "Disponibilidad: la revisión automática se ejecuta todos los días a las 7:00 a. m., hora de Panamá, sin intervención manual."],
    ["RNF-M03", "Confiabilidad: las actualizaciones del reporte toleran bloqueos temporales del libro de Excel mediante reintentos."],
    ["RNF-M04", "Centralización: los reportes se almacenan en una biblioteca de SharePoint organizada por año, semana y sección."],
    ["RNF-M05", "Usabilidad: la interacción con los colaboradores se realiza en Microsoft Teams, su herramienta de trabajo habitual."],
    ["RNF-M06", "Plataforma: la solución utiliza exclusivamente servicios aprobados del entorno Microsoft 365 de la institución."],
], "Elaboración propia."))
a(("h4", "Desarrollo de prototipo funcional"))
a(("p", "La solución evolucionó en versiones sucesivas, registradas en la plataforma con su fecha de creación. Cada versión resolvió una limitación de la anterior, como se resume en la Tabla 10."))
a(("table", "Evolución de las versiones de la solución de marcaciones", [2300, 1800, 5620], ["Versión", "Fecha de creación", "Aporte principal"], [
    ["Revisión por archivo (v3)", "Mayo de 2026", "Procesa un archivo de marcaciones cargado en una carpeta, aplica cálculos en Excel e inicia la interacción con los colaboradores por Teams."],
    ["Consulta directa a Turnos (v4)", "Junio de 2026", "Obtiene los turnos y las marcaciones mediante Microsoft Graph, sin depender de archivos exportados manualmente; se inicia desde la aplicación indicando sección y período."],
    ["Aplicación Documentos de Marcaciones", "Junio de 2026", "Primera versión de la aplicación para consultar los reportes y solicitar su generación."],
    ["Revisión automática semanal", "Junio de 2026", "Ejecuta la revisión de forma programada cada lunes, sin solicitud del usuario."],
    ["Revisión automática por sección (v6)", "Julio de 2026", "Un flujo por sección y uno para supervisores, ejecutados a diario, con período calculado según la recurrencia configurada por cada supervisor."],
    ["Reporte de horas por proyecto", "Julio de 2026", "Consulta el modelo de horas en Power BI y genera el reporte en Excel, bajo demanda o programado."],
], "Elaboración propia con base en el registro de versiones de Power Platform."))
a(("h4", "Versión funcional y pruebas con usuarios"))
a(("p", "La versión funcional se encuentra en operación desde finales de julio de 2026 con dieciséis flujos de revisión automática: quince correspondientes a secciones de la División de Ingeniería y uno para un grupo de supervisores. La Figura 5 presenta la arquitectura de la solución."))
a(("fig", "Arquitectura de la solución de marcaciones", FIG + "fig04_arquitectura_marcaciones.png", 6.0, "Elaboración propia."))
a(("p", "Cada flujo consulta la configuración de su sección y, cuando corresponde procesar un período, obtiene los turnos y las marcaciones del equipo, crea el reporte en Excel a partir de una plantilla en la biblioteca de SharePoint y ejecuta una secuencia de scripts de Office que calculan las horas, identifican días libres y cambios de turno, detectan marcaciones duplicadas y aplican el formato y las excepciones del reporte. Luego evalúa cada registro con las reglas de la Tabla 11."))
a(("table", "Reglas de validación automática de marcaciones", [2600, 3600, 3520], ["Regla", "Condición evaluada", "Acción"], [
    ["Descanso no registrado", "Falta la hora de inicio o de fin del descanso.", "Se registra el descanso estándar de 12:30 a 13:00."],
    ["Descanso extendido", "El tiempo de descanso registrado excede el límite establecido.", "Se consulta al supervisor; si indica que no es correcto, se registra el descanso estándar."],
    ["Posibles horas extra", "Las horas trabajadas, descontado el descanso, son iguales o mayores a 9.", "Se consulta al colaborador si trabajó horas extra y cuántas; se valida la coherencia del dato y, si no responde, se escala al supervisor."],
    ["Ausencia de marcación", "No hay marcación de entrada ni de salida.", "Si es día libre se anota como tal; en caso contrario, el supervisor indica el motivo (vacaciones, capacitación, día libre u otro) y se registran el horario del turno y el motivo."],
    ["Jornada incompleta", "Las horas trabajadas, descontado el descanso, son menores a 7.5 sin cambio de turno.", "Se consulta al colaborador por horas registradas como LCS o de capacitación; si no aplica, el supervisor decide usar la hora de salida predeterminada o corregir manualmente."],
    ["Marcación duplicada o atípica", "Existen marcaciones duplicadas o una cantidad atípica de horas posteriores al turno.", "Se registra el cálculo de horas en la nota del registro y se ajusta su clasificación en el reporte."],
], "Elaboración propia."))
a(("p", "Las consultas se envían mediante tarjetas adaptables del bot de flujos de Microsoft Teams [17]. Cuando el colaborador no responde dentro del tiempo establecido, el flujo notifica al supervisor y le solicita confirmar el caso. Cada respuesta se refleja en el reporte con la corrección aplicada y una nota explicativa, y el registro se marca como revisado. Al finalizar, el supervisor recibe una notificación para consultar el reporte desde la aplicación o desde SharePoint."))
a(("p", "La aplicación Documentos de Marcaciones ofrece las siguientes funciones, disponibles según el rol del usuario:"))
a(("bullets", [
    "**Reportes:** consulta de los reportes de las secciones asignadas, con filtros por sección y fecha, apertura del archivo, eliminación de registros y generación de reportes bajo demanda indicando sección y período.",
    "**Reportes automáticos:** programación de reportes por supervisor y sección, con recurrencia diaria, semanal, bisemanal o quincenal.",
    "**Reportes de horas:** generación y programación de reportes de horas registradas por proyecto para una o varias secciones.",
    "**Administración:** registro de usuarios, asignación de secciones y definición de roles de acceso.",
]))
a(("p", "Las pruebas se realizaron en condiciones reales de operación, con los turnos y las marcaciones de las secciones y con la participación de colaboradores y supervisores en la confirmación de los casos. Los ajustes derivados de estas pruebas se presentan en la sección 5.5."))

a(("h3", "4.2.2 Subproyecto 3: indicación de dispositivos de seguridad en proyectos (OPP-S)"))
a(("h4", "Reuniones con usuarios para identificar necesidades y requerimientos"))
a(("p", "El levantamiento de necesidades se realizó con el equipo de diseño y con OPP-S. Se identificaron las siguientes necesidades: registrar cada solicitud con sus planos y su fecha de vencimiento; asignar un especialista de OPP-S; indicar los dispositivos sobre los planos con una simbología común; revisar y aprobar o rechazar cada indicación con su motivo; notificar a los responsables en cada etapa; conservar el historial completo del proceso, y obtener al final un documento consolidado."))
a(("h4", "Elaboración de flujos de trabajo (as-is/to-be)"))
a(("p", "El proceso actual se presentó en la Figura 3. En el proceso propuesto, cada planta arquitectónica recorre los estados de la Figura 6. El supervisor de OPP-S asigna un especialista, el especialista indica los dispositivos y finaliza su revisión, y el equipo de diseño aprueba o rechaza cada imagen. Los rechazos regresan a OPP-S para su corrección y reenvío."))
a(("fig", "Ciclo de estados de una planta arquitectónica en la solución OPP-S", FIG + "fig06_estados_opps.png", 6.2, "Elaboración propia."))
a(("h4", "Documentación de requerimientos funcionales"))
a(("p", "La Tabla 12 presenta los requerimientos funcionales de la solución y la Tabla 13, los requerimientos no funcionales."))
a(("table", "Requerimientos funcionales del subproyecto 3", [1100, 8620], ["Código", "Requerimiento"], [
    ["RF-O01", "Registrar una solicitud de revisión con nombre, descripción, tipo de planta (conceptual o final), fecha de vencimiento, supervisor de OPP-S, encargado de diseño y archivos (imágenes o PDF)."],
    ["RF-O02", "Crear automáticamente la carpeta del proyecto en el repositorio y asociar los archivos cargados al proyecto."],
    ["RF-O03", "Convertir los planos en PDF a imágenes para su edición."],
    ["RF-O04", "Asignar un especialista de OPP-S y notificar a los involucrados."],
    ["RF-O05", "Editar las imágenes con herramientas de dibujo, una cuadrícula de precisión y la simbología de dispositivos de seguridad con su leyenda."],
    ["RF-O06", "Visualizar los planos en PDF por página y seleccionar una página para editarla."],
    ["RF-O07", "Registrar comentarios por imagen y finalizar la revisión para su aprobación."],
    ["RF-O08", "Aprobar o rechazar cada imagen con el motivo del rechazo, y reemplazar o volver a editar las imágenes rechazadas."],
    ["RF-O09", "Generar el documento consolidado (aprobación) o el documento de rechazo, convertirlo a PDF y adjuntarlo al proyecto."],
    ["RF-O10", "Registrar la trazabilidad de cada cambio de estado con sus adjuntos y comentarios, y consultarla por estado y fecha."],
    ["RF-O11", "Notificar por correo electrónico cada etapa del proceso."],
    ["RF-O12", "Mostrar a cada usuario sus proyectos y las acciones que le corresponden según su rol y el estado, con indicadores de plantas asignadas, próximas a vencer y vencidas."],
    ["RF-O13", "Registrar a las personas como integrantes de OPP-S o del equipo de diseño."],
], "Elaboración propia."))
a(("table", "Requerimientos no funcionales del subproyecto 3", [1100, 8620], ["Código", "Requerimiento"], [
    ["RNF-O01", "Seguridad: las acciones disponibles dependen del rol del usuario (OPP-S o equipo de diseño) y del estado del proyecto."],
    ["RNF-O02", "Centralización: los planos, las ediciones, los comentarios y los documentos finales se almacenan en un sitio de SharePoint dedicado."],
    ["RNF-O03", "Trazabilidad: cada cambio de estado queda registrado con fecha, responsable, adjuntos y comentarios."],
    ["RNF-O04", "Estandarización: los documentos finales se emiten en formato PDF y los dispositivos se representan con una simbología común."],
    ["RNF-O05", "Continuidad: si la conversión a PDF no está disponible, se conserva el documento consolidado en HTML y el proceso continúa."],
], "Elaboración propia."))
a(("h4", "Desarrollo de prototipo funcional"))
a(("p", "La Tabla 14 resume los hitos del desarrollo según el registro de versiones de la plataforma."))
a(("table", "Hitos del desarrollo de la solución OPP-S", [2200, 7520], ["Fecha", "Hito"], [
    ["Agosto de 2026", "Primera versión de la aplicación y de los flujos de obtención de imágenes y documentos PDF y de guardado de las imágenes editadas."],
    ["Septiembre de 2026", "Flujos de registro de integrantes, creación del proyecto con su carpeta, carga múltiple de archivos con conversión de PDF a imagen, cálculo de días faltantes, asignación de especialista, finalización de la revisión y guardado final."],
    ["29 de septiembre de 2026", "Nueva versión de la aplicación, organizada en cinco pantallas: inicio, creación, editor de imágenes, editor de PDF y trazabilidad."],
    ["7 a 9 de octubre de 2026", "Flujo de trazabilidad por cambio de estado y flujo de generación del consolidado en PDF con su notificación."],
    ["20 de octubre de 2026", "Última actualización de la aplicación incluida en este informe."],
], "Elaboración propia con base en el registro de versiones de Power Platform."))
a(("h4", "Versión funcional y pruebas con usuarios"))
a(("p", "La Figura 7 presenta la arquitectura de la versión funcional."))
a(("fig", "Arquitectura de la solución OPP-S", FIG + "fig07_arquitectura_opps.png", 6.0, "Elaboración propia."))
a(("p", "La aplicación OPP-S se compone de cinco pantallas:"))
a(("bullets", [
    "**Inicio:** muestra los proyectos del usuario según su rol, con filtros por estado y año de creación, indicadores de plantas asignadas, próximas a vencer y vencidas, y las acciones que corresponden a cada proyecto: asignar especialista, reenviar a aprobación, aprobar o rechazar, ver comentarios, ver el consolidado y ver la trazabilidad.",
    "**Creación de proyecto:** registra la solicitud con sus datos, el supervisor de OPP-S, el encargado de diseño y los planos, y permite registrar nuevos integrantes.",
    "**Editor de imágenes:** lienzo con cuadrícula de precisión configurable de 20, 30 o 40 píxeles; herramientas de rectángulo, elipse, línea, flecha, texto, número, recorte y lápiz; paleta de colores, y simbología de dispositivos de seguridad con leyenda configurable en posición y tamaño.",
    "**Editor de PDF:** visualización del plano por página, con navegación, búsqueda y ampliación, y selección de la página que se desea editar.",
    "**Trazabilidad:** historial de los cambios de estado del proyecto, con filtros por estado y fecha, y consulta de los adjuntos y los comentarios de cada registro.",
]))
a(("p", "La simbología del editor incluye siete tipos de dispositivos: lector de acceso por proximidad, contacto magnético, cámara fija exterior, cámara fija interior, teclado de alarma, sirena de puerta de emergencia y sensor de presencia. La Tabla 15 relaciona cada estado del proceso con el responsable de la siguiente acción y con la notificación que se emite."))
a(("table", "Estados del proceso OPP-S, responsables y notificaciones", [2900, 3420, 3400], ["Estado", "Responsable de la siguiente acción", "Notificación por correo"], [
    ["Pendiente por asignar especialista", "Supervisor de OPP-S: asignar especialista.", "Nueva planta arquitectónica asignada para revisión."],
    ["En revisión", "Especialista de OPP-S: indicar dispositivos y finalizar.", "Encargado asignado."],
    ["Pendiente aprobación", "Equipo de diseño: aprobar o rechazar cada imagen.", "Espera de aprobación."],
    ["Comentarios rechazados", "OPP-S: corregir las imágenes rechazadas y reenviar.", "Planta arquitectónica rechazada, con los motivos."],
    ["Pendiente de aprobación posterior a rechazo", "Equipo de diseño: revisar las correcciones.", "Espera de aprobación."],
    ["Completado", "Proceso concluido; consolidado disponible.", "Planta arquitectónica completada, con el consolidado en PDF."],
], "Elaboración propia."))
a(("p", "La solución se automatiza con trece flujos de Power Automate, descritos en el Anexo B, que gestionan la creación de los proyectos y de sus carpetas, la carga y la conversión de archivos, la asignación de especialistas, la obtención y el guardado de imágenes y documentos, la finalización de la revisión, el guardado final, la generación del consolidado en PDF, el registro de integrantes, el cálculo de días faltantes y la trazabilidad. Las pruebas se realizaron con proyectos piloto en los que participaron integrantes de OPP-S y del equipo de diseño, recorriendo el ciclo completo de estados, incluidos los casos de rechazo."))

a(("h2", "4.3 Herramientas tecnológicas necesarias"))
a(("p", "La Tabla 16 presenta las herramientas utilizadas en el primer bloque y su uso en los subproyectos."))
a(("table", "Herramientas tecnológicas utilizadas", [2800, 5320, 1600], ["Herramienta", "Uso en el proyecto", "Subproyecto"], [
    ["Power Apps", "Aplicaciones de lienzo Documentos de Marcaciones y OPP-S [11].", "1 y 3"],
    ["Power Automate", "Dieciséis flujos de revisión automática y flujos de apoyo para marcaciones; trece flujos para OPP-S [10].", "1 y 3"],
    ["SharePoint Online", "Listas y bibliotecas de datos, reportes y documentos; consultas mediante su servicio REST [18].", "1 y 3"],
    ["Microsoft Teams y Turnos (Shifts)", "Origen de los turnos y las marcaciones; tarjetas adaptables y mensajes de seguimiento [17].", "1"],
    ["Microsoft Graph", "API para consultar turnos y marcaciones [13]-[15].", "1"],
    ["Excel Online y scripts de Office", "Plantilla y procesamiento de los reportes; empaquetado del consolidado [16].", "1 y 3"],
    ["Power BI", "Modelo de datos de horas registradas por proyecto [20].", "1"],
    ["Adobe PDF Services", "Conversión de PDF a imagen y de HTML a PDF [19].", "3"],
    ["Office 365 Outlook y Office 365 Users", "Notificaciones por correo y búsqueda de personas.", "1 y 3"],
], "Elaboración propia."))

# ------------------------------------------------------------------ CAPÍTULO V
a(("h1", "CAPÍTULO V - RESULTADOS OBTENIDOS"))
a(("h2", "5.1 Indicadores de mejora (cualitativos y cuantitativos)"))
a(("p", "Los indicadores cuantitativos de la Tabla 17 se obtuvieron del historial de ejecuciones de Power Automate y de los registros almacenados en SharePoint. El historial de ejecuciones disponible en la plataforma abarca los últimos días de operación, por lo que los indicadores de ejecución corresponden al período del 16 de septiembre al 23 de octubre de 2026 para el subproyecto 1 y del 15 de septiembre al 20 de octubre de 2026 para el subproyecto 3."))
a(("table", "Indicadores cuantitativos de las soluciones", [1500, 4100, 2500, 1620], ["Subproyecto", "Indicador", "Valor", "Fuente"], [
    ["1", "Flujos de revisión automática en operación", "16 (15 secciones y supervisores)", "Power Automate"],
    ["1", "Archivos de reporte generados (junio a octubre de 2026)", "291: 105 de marcaciones, 182 de horas y 4 de otro tipo", "SharePoint"],
    ["1", "Configuraciones de reporte automático", "7 (5 con recurrencia semanal)", "SharePoint"],
    ["1", "Usuarios registrados con rol en la aplicación", "22 registros; aplicación compartida con 18 usuarios", "SharePoint y Power Apps"],
    ["1", "Ejecuciones de la revisión automática", "561 (525 de secciones y 36 de supervisores)", "Power Automate"],
    ["1", "Ejecuciones fallidas en 13 flujos de sección y el de supervisores", "5 de 508 (1.0 %)", "Power Automate"],
    ["1", "Mediana de duración de la verificación diaria", "0.7 minutos", "Power Automate"],
    ["1", "Ejecuciones del reporte de horas", "34, de las cuales 29 exitosas (85.3 %); mediana de 1.0 minuto", "Power Automate"],
    ["3", "Flujos de automatización", "13", "Power Automate"],
    ["3", "Ejecuciones durante la etapa de pruebas", "793, de las cuales 698 exitosas (88.0 %)", "Power Automate"],
    ["3", "Tasa semanal de ejecuciones fallidas", "De 19.4 % a 6.3 %", "Power Automate"],
    ["3", "Proyectos piloto registrados", "3 (2 conceptuales y 1 final), 1 completado", "SharePoint"],
    ["3", "Archivos, comentarios y registros de trazabilidad", "25 elementos en el repositorio, 4 comentarios (3 aprobados) y 7 registros de trazabilidad", "SharePoint"],
    ["3", "Usuarios de la aplicación", "Compartida con 4 usuarios; 4 integrantes registrados (3 de OPP-S y 1 de diseño)", "SharePoint y Power Apps"],
], "Elaboración propia con base en los registros de Power Automate, Power Apps y SharePoint."))
a(("p", "Como indicadores cualitativos se destacan la centralización de la información en repositorios únicos, la trazabilidad de los ajustes y de las decisiones, la estandarización de la simbología de dispositivos, la notificación automática de cada etapa y el control de acceso por rol en ambas aplicaciones."))
a(("h2", "5.2 Resultados preliminares"))
a(("p", "La solución de marcaciones opera de forma continua desde finales de julio de 2026. La Figura 8 muestra la cantidad de archivos de reporte generados por mes en la biblioteca de la solución: el volumen pasó de 7 archivos en junio a 110 en agosto, mes en que la revisión automática por sección operó por primera vez durante el mes completo."))
a(("fig", "Archivos de reporte generados por mes en la solución de marcaciones", FIG + "fig08_reportes_mes.png", 5.6, "Elaboración propia con base en los registros de SharePoint."))
a(("p", "La solución OPP-S se encuentra en etapa de pruebas con proyectos piloto que recorrieron el ciclo completo de solicitud, edición, aprobación, rechazo y consolidación, y que generaron los primeros documentos finales y registros de trazabilidad."))
a(("h2", "5.3 Mejora en los procesos fundamentales"))
a(("p", "En la revisión de marcaciones, la obtención de los registros, la generación del reporte, los cálculos y la evaluación de cada registro se realizan sin intervención manual. El supervisor deja de revisar todos los registros y participa solo en los casos que las reglas identifican, mientras que el colaborador confirma directamente la información que le concierne. Cada ajuste queda documentado en el reporte con su nota explicativa y su marca de revisado."))
a(("p", "En la indicación de dispositivos de seguridad, la solicitud, la asignación, la edición, la aprobación y el cierre se realizan en una sola aplicación con roles definidos. Las indicaciones se representan con una simbología común, los rechazos se documentan con su motivo y cada cambio de estado conserva sus documentos y comentarios, lo que reemplaza el intercambio informal por un flujo de trabajo estructurado."))
a(("h2", "5.4 Evaluación del impacto en la eficiencia de los procesos"))
a(("p", "En el subproyecto 1, la verificación diaria que determina si corresponde procesar un período requiere una mediana de 0.7 minutos por sección, y el procesamiento completo de un período se ejecuta sin que el supervisor deba obtener, revisar ni consolidar los registros. Los seis pasos manuales del proceso actual (Figura 2) se sustituyen por un proceso en el que la intervención humana se limita a responder las consultas de los casos excepcionales (Figura 4)."))
a(("p", "En el subproyecto 3, la generación del documento consolidado, su conversión a PDF, su anexión al proyecto y a la trazabilidad, y la notificación a los involucrados se realizan de forma automática al concluir la aprobación, tareas que en el proceso actual no se realizaban de manera sistemática."))
a(("p", "La cuantificación del ahorro de tiempo por período requiere medir el tiempo que los supervisores dedicaban a la revisión manual antes de la implementación; esta medición se incluye entre las recomendaciones del informe."))
a(("h2", "5.5 Pruebas de validación y ajustes realizados durante la implementación"))
a(("p", "La Tabla 18 resume los principales hallazgos de las pruebas y los ajustes realizados."))
a(("table", "Hallazgos de las pruebas y ajustes realizados", [1700, 1600, 3210, 3210], ["Fecha", "Subproyecto", "Hallazgo", "Ajuste realizado"], [
    ["Junio de 2026", "1", "La revisión dependía de archivos de marcaciones obtenidos manualmente.", "Consulta directa de turnos y marcaciones mediante Microsoft Graph."],
    ["Julio de 2026", "1", "Los supervisores requerían periodicidades distintas de revisión.", "Revisión diaria por sección con período calculado según la recurrencia configurada por cada supervisor."],
    ["12 y 14 de octubre de 2026", "1", "Una actualización del reporte falló porque el libro de Excel no pudo abrirse temporalmente.", "Política de reintentos y reintento diferido de 15 minutos en las acciones de actualización del reporte, aplicados a los dieciséis flujos."],
    ["Octubre de 2026", "1", "Dos flujos de sección registran falla en cada ejecución desde una modificación del 5 de octubre de 2026.", "Falla identificada en el análisis de resultados; su corrección se encuentra en curso."],
    ["15 de septiembre a 6 de octubre de 2026", "3", "Fallas recurrentes en la creación de carpetas, la carga múltiple de archivos y el guardado final durante las primeras pruebas.", "Ajustes iterativos de los flujos; la tasa semanal de fallas descendió de 19.4 % a 6.3 % (Figura 9)."],
    ["8 de octubre de 2026", "3", "El historial del proyecto requería conservar los documentos y los comentarios de cada etapa.", "Reconstrucción del flujo de trazabilidad: un registro por cada cambio de estado, con adjuntos y comentarios."],
    ["9 de octubre de 2026", "3", "Al registrar a un integrante del equipo de diseño, una persona que ya pertenecía a OPP-S podía cambiar de rol.", "Corrección de la lógica de registro para conservar el rol de quien ya pertenece a OPP-S."],
    ["9 de octubre de 2026", "3", "El cierre del proceso requería un documento final estándar.", "Generación del consolidado o del documento de rechazo en HTML y conversión automática a PDF, con respaldo en HTML si la conversión no está disponible."],
], "Elaboración propia con base en el historial de ejecuciones y de versiones de Power Platform."))
a(("fig", "Tasa semanal de ejecuciones fallidas de los flujos de la solución OPP-S", FIG + "fig09_fallas_opps.png", 5.6, "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "El aumento observado en la semana del 6 de octubre coincide con la incorporación del flujo de trazabilidad y del guardado final rediseñado; en la semana siguiente con ejecuciones, la tasa volvió a 6.3 %. En el subproyecto 1, excluidos los dos flujos de sección con falla identificada, la proporción de ejecuciones fallidas fue de 1.0 %."))
a(("h2", "5.6 Análisis comparativo: procesos antes y después de la automatización"))
a(("p", "La Tabla 19 compara los aspectos principales de ambos procesos antes y después de la automatización."))
a(("table", "Comparación de los procesos antes y después de la automatización", [2300, 3710, 3710], ["Aspecto", "Antes", "Después"], [
    ["Obtención de registros de marcaciones", "Manual, por el supervisor, en cada período.", "Automática, mediante Microsoft Graph, según la recurrencia configurada."],
    ["Revisión de marcaciones", "Registro por registro, por el supervisor.", "Evaluación automática con seis reglas; intervención humana solo en excepciones."],
    ["Aclaración de inconsistencias", "Consultas individuales por correo o chat.", "Tarjetas adaptables en Teams, con escalamiento al supervisor cuando no hay respuesta."],
    ["Registro de ajustes", "Sin registro estructurado del motivo.", "Corrección, nota explicativa y marca de revisado en cada registro."],
    ["Disponibilidad de reportes", "Archivos dispersos.", "Biblioteca central por año, semana y sección, consultable desde la aplicación."],
    ["Solicitud de indicación de dispositivos", "Correo electrónico informal.", "Solicitud estructurada con planos, fecha de vencimiento y responsables."],
    ["Indicación de dispositivos", "Anotaciones sin simbología común.", "Editor con cuadrícula, herramientas de dibujo y simbología estándar de siete dispositivos."],
    ["Aprobación", "Aclaraciones repetidas sin registro.", "Aprobación o rechazo por imagen, con motivo documentado."],
    ["Historial y cierre", "Sin trazabilidad centralizada ni documento final estándar.", "Trazabilidad por cambio de estado y consolidado en PDF generado automáticamente."],
], "Elaboración propia."))
a(("h2", "5.7 Análisis de la experiencia del usuario y aceptación del cambio"))
a(("p", "La adopción de la solución de marcaciones se refleja en el crecimiento de los reportes generados (Figura 8), en las siete configuraciones de reporte automático registradas por los supervisores y en los veintidós registros de usuarios con rol en la aplicación. La interacción mediante Microsoft Teams aprovecha una herramienta que los colaboradores ya utilizan para registrar sus marcaciones, lo que reduce la necesidad de capacitación para responder las consultas."))
a(("p", "En la solución OPP-S, la participación de los usuarios en los proyectos piloto permitió incorporar mejoras durante la etapa de pruebas, como la presentación de las acciones según el rol y el estado del proyecto y la conservación del historial de cada etapa. La medición formal de la percepción de los usuarios, mediante un instrumento de satisfacción y aceptación, se incluye entre las recomendaciones para la siguiente etapa."))

# ------------------------------------------------------------------ CONCLUSIONES / RECOMENDACIONES
a(("h1", "CONCLUSIONES"))
a(("numerada", [
    "Se desarrollaron e implementaron las soluciones de los subproyectos 1 y 3, correspondientes al primer bloque de la práctica: la solución de marcaciones opera de forma continua desde julio de 2026 en quince secciones de la División de Ingeniería y en el grupo de supervisores, y la solución OPP-S se encuentra en etapa de pruebas con proyectos piloto.",
    "Las plataformas institucionales de Microsoft 365 permitieron automatizar ambos procesos sin infraestructura adicional, integrando Power Apps, Power Automate, SharePoint, Microsoft Teams, Microsoft Graph, Excel Online, Power BI y Adobe PDF Services.",
    "La validación automática por reglas y la interacción mediante tarjetas adaptables trasladan la revisión de marcaciones de un esquema manual, registro por registro, a un esquema en el que el supervisor interviene solo en los casos excepcionales y cada ajuste queda documentado.",
    "La solución OPP-S sustituye la coordinación informal por un flujo de trabajo estructurado, con roles, estados, simbología estándar, trazabilidad por cambio de estado y un documento consolidado en PDF al cierre de cada proyecto.",
    "El análisis del historial de ejecuciones permitió medir la confiabilidad de las soluciones e identificar fallas concretas; la metodología iterativa e incremental facilitó corregirlas y hacer evolucionar las soluciones en versiones sucesivas.",
]))
a(("h1", "RECOMENDACIONES"))
a(("numerada", [
    "Corregir los dos flujos de sección que registran falla desde el 5 de octubre de 2026 y configurar alertas que notifiquen de inmediato cualquier ejecución fallida.",
    "Medir el tiempo que los supervisores dedicaban a la revisión manual de marcaciones y compararlo con el tiempo de intervención actual, para cuantificar el ahorro obtenido.",
    "Aplicar un instrumento de satisfacción y aceptación a los usuarios de ambas soluciones e incorporar sus resultados en la siguiente iteración.",
    "Gestionar con el área de Tecnología y Ciberseguridad de la institución el uso de cuentas de servicio para las conexiones de los flujos, de modo que su funcionamiento no dependa de las credenciales de una persona.",
    "Organizar las soluciones en entornos separados de desarrollo, pruebas y producción, y retirar las versiones anteriores de los flujos una vez confirmada la estabilidad de las vigentes.",
    "Ampliar el piloto de la solución OPP-S a un mayor número de proyectos y elaborar manuales de usuario y de operación para ambas soluciones.",
]))

# ------------------------------------------------------------------ REFERENCIAS
a(("h1", "REFERENCIAS BIBLIOGRÁFICAS"))
REFS = [
    'Autoridad del Canal de Panamá, “Sobre la Organización,” Panamá, 2026. [En línea]. Disponible: https://pancanal.com/sobre-la-organizacion/. [Accedido: 23-oct-2026].',
    'Autoridad del Canal de Panamá, “Conoce la historia del Canal de Panamá,” Panamá, 2026. [En línea]. Disponible: https://pancanal.com/conoce-la-historia-del-canal-de-panama/. [Accedido: 23-oct-2026].',
    'Autoridad del Canal de Panamá, “El Canal cumple 15 años en manos panameñas,” Panamá, 31-dic-2014. [En línea]. Disponible: https://pancanal.com/el-canal-cumple-15-anos-en-manos-panamenas/. [Accedido: 23-oct-2026].',
    'Autoridad del Canal de Panamá, “Panamá celebra 20 años de la transferencia del Canal con izada de la bandera,” Panamá, 31-dic-2019. [En línea]. Disponible: https://pancanal.com/panama-celebra-20-anos-de-la-transferencia-del-canal-con-izada-de-la-bandera/. [Accedido: 23-oct-2026].',
    'Autoridad del Canal de Panamá, “Organigrama,” Panamá, 2026. [En línea]. Disponible: https://pancanal.com/organigrama/. [Accedido: 23-oct-2026].',
    'Red Hat, “La automatización: qué es, tipos y ventajas,” 2023. [En línea]. Disponible: https://www.redhat.com/es/topics/automation.',
    'J. Angulo, “Explorar antes de construir: la importancia del levantamiento de requerimientos,” 2025. [En línea]. Disponible: https://nexcol.co/explorar-antes-de-construir-la-importancia-del-levantamiento-de-requerimientos/.',
    'A. Gurnov, “What is Iterative and Incremental Development?,” 2025. [En línea]. Disponible: https://www.wrike.com/project-management-guide/faq/what-is-iterative-incremental-development/.',
    'Keyence, “Principios de Trazabilidad,” 2026. [En línea]. Disponible: https://www.keyence.com.mx/ss/products/marking/traceability/basic_about.jsp.',
    'Microsoft, “Explorar la página principal de Power Automate,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/power-automate/getting-started. [Accedido: 23-oct-2026].',
    'Microsoft, “Guía completa para desarrollar aplicaciones de lienzo,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/power-apps/maker/canvas-apps/getting-started. [Accedido: 23-oct-2026].',
    'Microsoft, “Comprender los orígenes de datos para las aplicaciones de lienzo,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/power-apps/maker/canvas-apps/working-with-data-sources. [Accedido: 23-oct-2026].',
    'Microsoft, “Información general de Microsoft Graph,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/graph/overview. [Accedido: 23-oct-2026].',
    'Microsoft, “Tipo de recurso shift,” Microsoft Graph v1.0, Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/graph/api/resources/shift?view=graph-rest-1.0. [Accedido: 23-oct-2026].',
    'Microsoft, “Tipo de recurso timeCard,” Microsoft Graph v1.0, Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/graph/api/resources/timecard?view=graph-rest-1.0. [Accedido: 23-oct-2026].',
    'Microsoft, “Scripts de Office en Excel,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/office/dev/scripts/overview/excel. [Accedido: 23-oct-2026].',
    'Microsoft, “Descripción general de las Tarjetas adaptables para Teams,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/power-automate/overview-adaptive-cards. [Accedido: 23-oct-2026].',
    'Microsoft, “Introducción al servicio REST de SharePoint,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/sharepoint/dev/sp-add-ins/get-to-know-the-sharepoint-rest-service. [Accedido: 23-oct-2026].',
    'Microsoft, “Servicios de Adobe PDF,” Connectors, Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/connectors/adobepdftools/. [Accedido: 23-oct-2026].',
    'Microsoft, “¿Qué es Power BI?,” Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/power-bi/fundamentals/power-bi-overview. [Accedido: 23-oct-2026].',
    'Microsoft, “Gestionar errores y excepciones en el flujo de trabajo,” Azure Logic Apps, Microsoft Learn. [En línea]. Disponible: https://learn.microsoft.com/es-es/azure/logic-apps/error-exception-handling. [Accedido: 23-oct-2026].',
    'Atlassian, “La importancia de la documentación (porque es mucho más que un mero formalismo),” 2026. [En línea]. Disponible: https://www.atlassian.com/es/work-management/knowledge-sharing/documentation/importance-of-documentation.',
    'O. Puigdollers, “La importancia de la escalabilidad en la transformación digital,” 2022. [En línea]. Disponible: https://tflowlab.com/importancia-escalabilidad-transformacion-digital/.',
    'Amazon Web Services, “¿Qué es Python?,” 2026. [En línea]. Disponible: https://aws.amazon.com/es/what-is/python/.',
]
a(("referencias", REFS))

# ------------------------------------------------------------------ ANEXOS
a(("h1", "ANEXOS"))
a(("h2", "Anexo A. Componentes de la solución de marcaciones"))
a(("table", "Componentes de la solución de marcaciones", [2700, 2100, 4920], ["Componente", "Tipo y disparador", "Función"], [
    ["Revisión automática por sección (15 flujos)", "Flujo programado, diario a las 7:00 a. m.", "Determina el período según la configuración, obtiene turnos y marcaciones, genera el reporte, aplica las reglas de validación e interactúa con colaboradores y supervisores."],
    ["Revisión automática de supervisores", "Flujo programado, diario a las 7:00 a. m.", "Aplica la misma revisión a los registros del grupo de supervisores."],
    ["Reporte de marcaciones bajo demanda", "Flujo iniciado desde la aplicación", "Genera y revisa el reporte de la sección y el período indicados por el usuario."],
    ["Reporte de horas bajo demanda", "Flujo iniciado desde la aplicación", "Consulta el modelo de horas por proyecto y genera el reporte en Excel para las secciones y el período indicados."],
    ["Reporte de horas programado", "Flujo programado, diario", "Genera los reportes de horas según las programaciones registradas."],
    ["Obtención del identificador del colaborador", "Flujo iniciado desde la aplicación", "Obtiene el identificador del usuario a partir de su perfil en el directorio institucional."],
    ["Aplicación Documentos de Marcaciones", "Aplicación de lienzo", "Consulta, generación y programación de reportes, y administración de usuarios, secciones y roles."],
    ["Biblioteca de reportes", "Biblioteca de SharePoint", "Almacena los reportes por año, semana y sección."],
    ["Listas de configuración y de usuarios", "Listas de SharePoint", "Registran las programaciones de reportes por supervisor y sección, y los usuarios con sus secciones y roles."],
    ["Scripts de Office", "Scripts de Excel", "Calculan horas, identifican días libres, cambios de turno y duplicados, y aplican formato y excepciones al reporte."],
], "Elaboración propia."))
a(("h2", "Anexo B. Flujos de la solución OPP-S"))
a(("table", "Flujos de la solución OPP-S", [3000, 2300, 4420], ["Flujo (función)", "Disparador", "Descripción"], [
    ["Creación del proyecto", "Desde la aplicación", "Registra el proyecto, crea su carpeta en el repositorio, asocia los archivos y notifica al supervisor de OPP-S."],
    ["Carga de archivos", "Desde la aplicación", "Guarda los archivos adicionales del proyecto y actualiza sus propiedades."],
    ["Procesamiento de archivos cargados", "Al crear o modificar un archivo en el repositorio", "Asocia los archivos al proyecto y convierte los planos PDF en imágenes."],
    ["Registro de integrantes", "Desde la aplicación", "Registra a las personas como integrantes de OPP-S o del equipo de diseño, sin modificar el rol de quien ya pertenece a OPP-S."],
    ["Asignación de especialista", "Desde la aplicación", "Asigna el especialista de OPP-S, cambia el estado a En revisión y notifica."],
    ["Obtención de imagen", "Desde la aplicación", "Entrega a la aplicación el contenido de la imagen o del archivo SVG que se editará."],
    ["Obtención de PDF", "Desde la aplicación", "Entrega a la aplicación el documento PDF y su número de páginas."],
    ["Guardado de edición", "Desde la aplicación", "Guarda la imagen editada en el repositorio y registra el comentario asociado."],
    ["Finalización de la revisión", "Desde la aplicación", "Cambia el estado a pendiente de aprobación y notifica al equipo de diseño."],
    ["Guardado final", "Desde la aplicación", "Registra la aprobación o el rechazo y genera el documento consolidado o de rechazo en HTML."],
    ["Consolidado en PDF", "Al crear un documento en la biblioteca de documentos finales", "Convierte el consolidado a PDF, lo adjunta al proyecto y a la trazabilidad y envía la notificación final."],
    ["Trazabilidad", "Al crear o modificar un proyecto", "Registra cada cambio de estado con sus adjuntos y comentarios."],
    ["Cálculo de días faltantes", "Manual", "Actualiza el seguimiento de los proyectos próximos a vencer o vencidos."],
], "Elaboración propia."))
a(("h2", "Anexo C. Estructura de datos de la solución OPP-S"))
a(("table", "Listas y bibliotecas de la solución OPP-S", [2600, 7120], ["Lista o biblioteca", "Contenido principal"], [
    ["Proyectos", "Datos de la planta arquitectónica: nombre, descripción, tipo (conceptual o final), estado, seguimiento, fechas de recepción, devolución y vencimiento, días faltantes, responsables y resultado de los comentarios."],
    ["Encargados", "Personas registradas, con su sección (OPP-S o equipo de diseño) y su correo electrónico."],
    ["Comentarios", "Comentario por imagen, autor, unidad, decisión (aprobar o rechazar), motivo del rechazo y estado anterior."],
    ["Trazabilidad", "Un registro por cada cambio de estado, con los datos del proyecto en ese momento, la fecha y el autor del cambio, los adjuntos y los comentarios aprobados y rechazados."],
    ["Repositorio", "Planos originales, imágenes editadas y su relación con el proyecto y con los comentarios."],
    ["Documentos finales", "Documentos consolidados y de rechazo en HTML y PDF de cada proyecto."],
], "Elaboración propia."))
a(("h2", "Anexo D. Consultas de la revisión automática de marcaciones"))
a(("table", "Consultas enviadas mediante tarjetas adaptables", [3000, 1900, 4820], ["Situación", "Destinatario", "Consulta y opciones de respuesta"], [
    ["Descanso extendido", "Supervisor", "Confirmar si el descanso registrado es correcto: “Esto es correcto” o “Esto no es correcto”."],
    ["Jornada de 9 horas o más", "Colaborador", "Confirmar si trabajó horas extra (Sí o No) e indicar cuántas."],
    ["Sin respuesta sobre horas extra", "Supervisor", "Confirmar si el colaborador trabajó horas extra e indicar cuántas."],
    ["Horas extra incoherentes", "Colaborador y supervisor", "Corregir la cantidad de horas extra o decidir si se conservan las horas indicadas."],
    ["Ausencia de marcación", "Supervisor", "Indicar el motivo: vacaciones, capacitación, día libre u otro, con su descripción."],
    ["Jornada incompleta", "Colaborador", "Confirmar si tenía horas registradas como LCS o de capacitación e indicar cuántas."],
    ["Jornada incompleta sin justificación", "Supervisor", "Usar la hora de salida predeterminada o corregir manualmente."],
    ["Fin del procesamiento", "Supervisor", "Aviso de que el reporte está disponible en la aplicación y en SharePoint."],
], "Elaboración propia."))
a(("fin_marcador",))
