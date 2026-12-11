# -*- coding: utf-8 -*-
"""Informe final - Cap. V, conclusiones, recomendaciones, referencias y anexos."""
import datos_planos as P

FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
C = []
a = C.append

a(("seccion", "decimal", None, True))
a(("portadilla", "CAPÍTULO V", "RESULTADOS OBTENIDOS"))
a(("salto",))
# ------------------------------------------------------------------ 5.1
a(("h2", "5.1 Indicadores de mejora (cualitativos y cuantitativos)"))
a(("p", "Los indicadores cuantitativos se obtuvieron del historial de ejecuciones de Power Automate, de los registros almacenados en SharePoint, del registro de versiones de las aplicaciones y de los resultados de las pruebas de la aplicación de revisión de planos. Como el historial de ejecuciones disponible en la plataforma abarca un período limitado, cada indicador se acompaña del período al que corresponde. La Tabla {tab+1} los resume."))
a(("tabla", "Indicadores cuantitativos de las soluciones", [1200, 3800, 2400, 1240], ["Subproyecto", "Indicador", "Valor", "Período o fecha"], [
    ["1", "Flujos de revisión automática en operación", "16 (15 secciones y supervisores), todos activos", "03/12/2026"],
    ["1", "Archivos de reporte generados", "291: 105 de marcaciones, 182 de horas y 4 de otro tipo", "Jun.–oct. 2026"],
    ["1", "Ejecuciones de la revisión automática", "561 (525 de secciones y 36 de supervisores)", "16/09–23/10/2026"],
    ["1", "Ejecuciones fallidas en 13 flujos de sección y el de supervisores", "5 de 508 (1.0 %)", "16/09–23/10/2026"],
    ["1", "Ejecuciones después de la corrección de robustez", "174: 164 correctas, 1 fallida y 9 en espera de respuesta", "23/11–03/12/2026"],
    ["1", "Secciones reactivadas tras la corrección", "2, con 10 de 10 ejecuciones correctas cada una", "24/11–03/12/2026"],
    ["1", "Marcaciones conservadas en el reporte (semana de validación)", "84 de 84 con el script corregido (83 de 84 con el anterior)", "23–29/11/2026"],
    ["1", "Coincidencia entre el correo diario y el reporte", "202 registros idénticos; diferencias explicadas", "09–29/11/2026"],
    ["1", "Usuarios con rol en la aplicación", "22 registros; aplicación compartida con 18 usuarios", "23/10/2026"],
    ["3", "Flujos de automatización", "17 (13 en octubre)", "03/12/2026"],
    ["3", "Ejecuciones durante las pruebas iniciales", "793, de las cuales 698 correctas (88.0 %)", "15/09–20/10/2026"],
    ["3", "Ejecuciones en la etapa final", "625, todas correctas (100 %)", "27/10–03/12/2026"],
    ["3", "Proyectos creados desde la aplicación", "28, incluidas pruebas y pilotos", "28/10–30/11/2026"],
    ["3", "Versiones de la aplicación", "Al menos 234, de ellas 163 publicadas", "29/09–01/12/2026"],
    ["3", "Símbolos disponibles en el editor", "22 estándar, 8 originales, más genéricos y oficiales administrables", "01/12/2026"],
    ["3", "Correos enviados por la solución", "94 (máximo 34 en un día)", "26/10–23/11/2026"],
] + P.IND_FILAS, "Elaboración propia con base en Power Automate, Power Apps, SharePoint y las pruebas de la aplicación de escritorio."))
a(("p", "Como indicadores cualitativos se destacan la centralización de la información en repositorios únicos, la trazabilidad de los ajustes y de las decisiones, la estandarización de la simbología de dispositivos de seguridad, la notificación automática de cada etapa, el control de acceso por rol en las aplicaciones, la conservación íntegra de los registros de asistencia y la disponibilidad de una herramienta de control de calidad preliminar de planos que presenta sus hallazgos de forma visual."))

# ------------------------------------------------------------------ 5.2
a(("h2", "5.2 Resultados preliminares"))
a(("p", "**Subproyecto 1.** La solución de marcaciones opera de forma continua desde finales de julio de 2026. La Figura {fig+1} muestra la cantidad de archivos de reporte generados por mes en la biblioteca de la solución hasta el 23 de octubre: el volumen pasó de 7 archivos en junio a 110 en agosto, mes en que la revisión automática por sección operó por primera vez durante el mes completo."))
a(("fig", "Archivos de reporte generados por mes en la solución de marcaciones", FIG + "fig08_reportes_mes.png", 5.4, "Elaboración propia con base en los registros de SharePoint."))
a(("p", "**Subproyecto 3.** La solución OPP-S pasó de la etapa de pruebas con proyectos piloto a una versión final con diecisiete flujos y seis pantallas. La Figura {fig+1} muestra las ejecuciones semanales de sus flujos en la etapa final: el volumen creció con el uso de la solución y con las pruebas de las nuevas funciones, y no se registraron ejecuciones fallidas."))
a(("fig", "Ejecuciones semanales de los flujos de OPP-S en la etapa final", FIG + "fig_ejec_opps.png", 5.4, "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "La Tabla {tab+1} presenta la duración de los flujos que concentran el trabajo de la solución. Los flujos con mayor duración esperan de forma deliberada a que terminen otras operaciones, como la conversión de documentos o la creación de los comentarios."))
a(("tabla", "Duración de los principales flujos de OPP-S (27/10–03/12/2026)", [3600, 1500, 1700, 1840], ["Flujo (función)", "Ejecuciones", "Mediana (s)", "Máximo (s)"], [
    ["Trazabilidad", "193", "2.2", "313.8"],
    ["Obtención de imagen", "49", "1.1", "5.8"],
    ["Guardado final", "35", "12.5", "94.7"],
    ["Guardado de edición", "33", "2.4", "7.6"],
    ["Creación del proyecto", "28", "3.8", "8.2"],
    ["Finalización de la revisión", "25", "69.8", "147.2"],
    ["Consolidado en PDF", "24", "124.5", "256.6"],
    ["Conversión de PDF a imágenes", "24", "120.2", "396.6"],
    ["Conversión de DXF a SVG", "6", "8.0", "11.9"],
], "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
for e in P.RES_PARRAFOS:
    a(e)

# ------------------------------------------------------------------ 5.3
a(("h2", "5.3 Mejora en los procesos fundamentales"))
a(("p", "En la revisión de marcaciones, la obtención de los registros, la generación del reporte, los cálculos, la depuración y la evaluación de cada registro se realizan sin intervención manual. El supervisor deja de revisar todos los registros y participa solo en los casos que las reglas identifican, mientras que el colaborador confirma directamente la información que le concierne. Cada ajuste queda documentado en el reporte con su nota explicativa y su marca de revisado, y desde diciembre de 2026 ninguna marcación se pierde por falta de salida: la jornada se conserva con la salida esperada y una nota que permite al supervisor verificarla."))
a(("p", "En la indicación de dispositivos de seguridad, la solicitud, la asignación, la edición, la aprobación y el cierre se realizan en una sola aplicación con roles definidos. Las indicaciones se representan con una simbología común, ampliable con símbolos oficiales y con dibujos importados desde AutoCAD; los rechazos se documentan con su motivo y cada cambio de estado conserva sus documentos, informes y comentarios, lo que reemplaza el intercambio informal por un flujo de trabajo estructurado y auditable."))
for e in P.MEJORA_PARRAFOS:
    a(e)

# ------------------------------------------------------------------ 5.4
a(("h2", "5.4 Evaluación del impacto en la eficiencia de los procesos"))
a(("p", "En el subproyecto 1, la verificación diaria que determina si corresponde procesar un período requiere una mediana de 0.7 minutos por sección, y el procesamiento completo de un período se ejecuta sin que el supervisor deba obtener, revisar ni consolidar los registros. Los seis pasos manuales del proceso actual (Figura 2) se sustituyen por un proceso en el que la intervención humana se limita a responder las consultas de los casos excepcionales (sección 4.2.1). Con dieciséis secciones y una revisión que se repite en cada período, el efecto acumulado es considerable, aunque su cuantificación en horas requiere medir el tiempo que los supervisores dedicaban a la revisión manual, medición que se incluye entre las recomendaciones."))
a(("p", "En el subproyecto 3, la generación del documento consolidado, su conversión a PDF, su anexión al proyecto y a la trazabilidad y la notificación a los involucrados se realizan de forma automática al concluir la aprobación, con una mediana de dos minutos desde que se guarda la decisión. Estas tareas no se realizaban de manera sistemática en el proceso anterior. Además, los avisos diarios de vencimiento eliminan el seguimiento manual de los plazos y el registro automático de cada cambio de estado elimina la necesidad de reconstruir el historial de un proyecto a partir de correos."))
for e in P.IMPACTO_PARRAFOS:
    a(e)

# ------------------------------------------------------------------ 5.5
a(("h2", "5.5 Pruebas de validación y ajustes realizados durante la implementación"))
a(("p", "La Tabla {tab+1} resume los principales hallazgos de las pruebas y los ajustes realizados en cada subproyecto."))
a(("tabla", "Hallazgos de las pruebas y ajustes realizados", [1500, 900, 3200, 3040], ["Fecha", "Subp.", "Hallazgo", "Ajuste realizado"], [
    ["Junio de 2026", "1", "La revisión dependía de archivos de marcaciones obtenidos manualmente.", "Consulta directa de turnos y marcaciones mediante Microsoft Graph."],
    ["Julio de 2026", "1", "Los supervisores requerían periodicidades distintas de revisión.", "Revisión diaria por sección con período según la recurrencia configurada."],
    ["12 y 14/10/2026", "1", "Una actualización falló porque el libro de Excel no pudo abrirse temporalmente.", "Reintentos exponenciales y reintento diferido de 15 minutos en los dieciséis flujos."],
    ["Oct.–nov. de 2026", "1", "Dos secciones fallaban en cada ejecución y otras dos fallaron por valores vacíos.", "Corrección de robustez del 23/11 en los dieciséis flujos; secciones reactivadas."],
    ["Diciembre de 2026", "1", "La validación de tres semanas mostró que se eliminaba la jornada con descanso y sin salida.", "Script corregido el 2/12: completa la salida esperada y conserva la fila."],
    ["15/09–06/10/2026", "3", "Fallas recurrentes en creación de carpetas, carga múltiple y guardado final.", "Ajustes iterativos; la tasa semanal de fallas bajó de 19.4 % a 6.3 % (Figura {fig+1})."],
    ["8 y 9/10/2026", "3", "Se requería conservar el historial de cada etapa y un documento final estándar.", "Trazabilidad por cambio de estado y consolidado en PDF con respaldo en HTML."],
    ["26–28/10/2026", "3", "Cinco fallas de producción; pérdida de símbolos al reabrir un archivo editado.", "Correcciones publicadas; recuperación de objetos validada con 67 archivos reales."],
    ["19/11/2026", "3", "En un ciclo completo de cuatro minutos se perdía un informe.", "Selección de comentarios e informes por ventana de tiempo."],
    ["23/11/2026", "3", "El conector de correo rechazaba la copia vacía.", "Ajuste en cinco flujos y reenvío exitoso."],
] + P.PRUEBAS_FILAS, "Elaboración propia con base en el historial de ejecuciones, de versiones y de pruebas."))
a(("fig", "Tasa semanal de ejecuciones fallidas de los flujos de OPP-S durante las pruebas iniciales", FIG + "fig09_fallas_opps.png", 5.4, "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "Después de la corrección de robustez del 23 de noviembre, los dieciséis flujos de marcaciones registraron las ejecuciones de la Tabla {tab+1}. En las secciones sin configuración, la ejecución diaria termina sin procesar y se registra como correcta. La única falla correspondió a una regla cuya expresión aún no tenía la protección de valores vacíos, y las ejecuciones en espera corresponden a revisiones semanales que aguardan la respuesta del supervisor a una tarjeta."))
a(("tabla", "Ejecuciones de la revisión automática después de la corrección (23/11–03/12/2026)", [2900, 1400, 1400, 1400, 1540], ["Grupo de secciones", "Ejecuciones", "Correctas", "Fallidas", "En espera"], [
    ["Secciones sin revisión semanal configurada (11)", "119", "119", "0", "0"],
    ["Secciones con revisión semanal (4)", "44", "36", "1", "7"],
    ["Secciones reactivadas (incluidas en las anteriores)", "20", "20", "0", "0"],
    ["Grupo de supervisores (semanal)", "11", "9", "0", "2"],
    ["**Total**", "**174**", "**164**", "**1**", "**9**"],
], "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "La validación más reciente del subproyecto 1 comparó, para tres semanas de una sección, las marcaciones registradas en Teams con las filas del reporte. La Figura {fig+1} muestra el resultado: en las dos primeras semanas coincidieron todas; en la tercera faltaba una jornada, eliminada por la regla anterior, y con el script corregido el reporte conservó las 84 marcaciones. Las 83 filas comunes resultaron idénticas, columna por columna, a las de producción."))
a(("fig", "Marcaciones registradas en Teams y filas del reporte en tres semanas de validación", FIG + "fig_inipy_validacion.png", 5.6, "Elaboración propia con base en el historial de ejecuciones y en la prueba del script corregido."))
for e in P.VALIDACION_PARRAFOS:
    a(e)

# ------------------------------------------------------------------ 5.6
a(("h2", "5.6 Análisis comparativo: procesos antes y después de la automatización"))
a(("p", "La Tabla {tab+1} compara los aspectos principales de los procesos antes y después de la automatización."))
a(("tabla", "Comparación de los procesos antes y después de la automatización", [2300, 3170, 3170], ["Aspecto", "Antes", "Después"], [
    ["Obtención de registros de marcaciones", "Manual, por el supervisor, en cada período.", "Automática, mediante Microsoft Graph, según la recurrencia configurada."],
    ["Revisión de marcaciones", "Registro por registro, por el supervisor.", "Evaluación automática con reglas; intervención humana solo en excepciones."],
    ["Marcaciones sin salida", "Reconstrucción manual con el colaborador.", "Salida esperada calculada, nota y conservación del registro."],
    ["Aclaración de inconsistencias", "Consultas individuales por correo o chat.", "Tarjetas adaptables en Teams, con recordatorio y escalamiento al supervisor."],
    ["Registro de ajustes", "Sin registro estructurado del motivo.", "Corrección, nota explicativa y marca de revisado en cada registro."],
    ["Disponibilidad de reportes", "Archivos dispersos.", "Biblioteca central por año, semana y sección, consultable desde la aplicación."],
    ["Solicitud de indicación de dispositivos", "Correo electrónico informal.", "Solicitud estructurada con planos, tipo de diseño, vencimiento y responsables."],
    ["Indicación de dispositivos", "Anotaciones sin simbología común.", "Editor con cuadrícula, herramientas de dibujo y 22 símbolos estándar más símbolos oficiales."],
    ["Aprobación", "Aclaraciones repetidas sin registro.", "Aprobación o rechazo por imagen, con motivo documentado e informes de soporte."],
    ["Historial y cierre", "Sin trazabilidad centralizada ni documento final estándar.", "Trazabilidad por cambio de estado y consolidado en PDF generado automáticamente."],
    ["Seguimiento de plazos", "Manual.", "Avisos diarios de vencimiento al responsable de la siguiente acción."],
] + P.COMPARACION_FILAS, "Elaboración propia."))

# ------------------------------------------------------------------ 5.7
a(("h2", "5.7 Análisis de la experiencia del usuario y aceptación del cambio"))
a(("p", "La adopción de la solución de marcaciones se refleja en el crecimiento de los reportes generados (sección 5.2), en las siete configuraciones de reporte automático registradas por los supervisores y en los veintidós registros de usuarios con rol en la aplicación. La interacción mediante Microsoft Teams aprovecha una herramienta que los colaboradores ya utilizan para registrar sus marcaciones, lo que reduce la necesidad de capacitación para responder las consultas. La aceptación del cambio se favoreció, además, con la decisión de conservar los registros de origen sin modificarlos y de dejar en cada ajuste una nota legible, de modo que el supervisor puede comprobar lo que hizo la automatización."))
a(("p", "En la solución OPP-S, la participación de los usuarios en los proyectos piloto y en la etapa final permitió incorporar mejoras que surgieron de su uso real: la presentación de las acciones según el rol y el estado, la conservación del historial de cada etapa, los informes de soporte, la eliminación de proyectos creados por error, la elección del especialista desde la creación, los avisos de vencimiento y, a solicitud de OPP-S, la administración de su propio catálogo de símbolos y la importación de símbolos oficiales desde AutoCAD. El manual de usuario, enlazado desde cada pantalla, facilita la incorporación de nuevos usuarios. La medición formal de la percepción de los usuarios mediante un instrumento estandarizado, como los basados en el modelo de aceptación tecnológica {cite:Davis89} o en principios de usabilidad {cite:Nielsen93}, se incluye entre las recomendaciones."))
for e in P.UX_PARRAFOS:
    a(e)

# ------------------------------------------------------------------ CONCLUSIONES
a(("h1", "CONCLUSIONES"))
a(("numerada", [
    "Se cumplió el objetivo general del trabajo: se desarrollaron e implementaron soluciones tecnológicas para tres de los cuatro procesos del equipo INIE-EE identificados en el anteproyecto (marcaciones, indicación de dispositivos de seguridad y revisión de planos), mediante el análisis de los procesos actuales, el levantamiento de requerimientos y la construcción de aplicaciones y prototipos funcionales; el cuarto, la gestión de entregables, se documenta por separado.",
    "La solución de marcaciones opera de forma continua desde julio de 2026 en quince secciones de la División de Ingeniería y en un grupo de supervisores, y traslada la revisión de un esquema manual, registro por registro, a uno en el que el supervisor interviene solo en los casos excepcionales y cada ajuste queda documentado.",
    "La validación cruzada con una fuente independiente demostró la importancia de verificar la integridad de los datos y no solo el funcionamiento de los flujos: permitió detectar que una regla eliminaba jornadas sin salida y corregirla para que ninguna marcación se pierda.",
    "La solución OPP-S sustituye la coordinación informal entre dos unidades por un flujo de trabajo estructurado, con roles, estados, simbología estándar administrable, trazabilidad por cambio de estado, avisos de vencimiento y un documento consolidado en PDF al cierre de cada proyecto; en su etapa final registró 625 ejecuciones sin fallas.",
    P.CONCLUSION,
    "Las plataformas institucionales de Microsoft 365 permitieron automatizar los procesos colaborativos sin infraestructura adicional, y Python permitió resolver el análisis de documentos que esas plataformas no cubren; asignar a cada tecnología el problema en que aporta más valor fue determinante para el resultado.",
    "La metodología iterativa e incremental, combinada con respaldos previos a cada cambio, generadores reproducibles y verificaciones automáticas antes de publicar, permitió evolucionar las soluciones en producción sin interrumpir su operación.",
]))
a(("h2", "Cumplimiento de los objetivos específicos"))
a(("p", "La Tabla {tab+1} resume la evidencia del cumplimiento de cada objetivo específico planteado en el anteproyecto."))
a(("tabla", "Cumplimiento de los objetivos específicos", [700, 3000, 4940], ["N.º", "Objetivo", "Evidencia de cumplimiento"], [
    ["1", "Analizar los procesos actuales.", "Diagnóstico de cuatro procesos (secciones 1.7 y 3.1), actividades manuales identificadas y mapeo del estado actual de tres de ellos (sección 3.3)."],
    ["2", "Levantar y documentar requerimientos y modelar procesos as-is y to-be.", "Requerimientos funcionales y no funcionales de los tres subproyectos documentados y diagramas de los procesos actual y propuesto (sección 4.2)."],
    ["3", "Diseñar soluciones con trazabilidad, consistencia y centralización.", "Arquitecturas y modelos de datos de las tres soluciones, repositorios centrales, trazabilidad por cambio de estado y registro de validaciones (sección 4.2 y documento técnico)."],
    ["4", "Desarrollar aplicaciones y prototipos con Power Platform y Python.", "Dos aplicaciones de lienzo, treinta y tres flujos principales, trece scripts de Office y una aplicación de escritorio en Python con su instalador."],
    ["5", "Implementar validación automática y control de calidad.", "Reglas de validación de marcaciones, aprobación por imagen y documento consolidado en OPP-S, y lista de 103 puntos con certeza por dato en la revisión de planos."],
    ["6", "Evaluar el desempeño con usuarios reales.", "Operación continua con datos reales, proyectos piloto, validación cruzada de tres semanas de marcaciones y medición de la lectura contra verdad transcrita (Capítulo V)."],
    ["7", "Documentar resultados y funcionalidades.", "Este informe, el documento técnico complementario y los manuales de usuario de OPP-S (41 páginas) y de la aplicación de revisión de planos (9 páginas)."],
], "Elaboración propia."))
a(("h2", "Aspectos y cursos de la carrera aplicados"))
a(("p", "La práctica permitió aplicar en un ambiente real los conocimientos de la Licenciatura en Ingeniería de Sistemas de Información. La Tabla {tab+1} relaciona los cursos de la carrera con su aplicación en el proyecto."))
a(("tabla", "Cursos de la carrera aplicados en la práctica profesional", [3100, 5540], ["Curso", "Aplicación en el proyecto"], [
    ["Desarrollo Lógico y Algoritmos; Fundamentos de Programación; Estructura de Datos", "Diseño de los algoritmos de cálculo de períodos, de completado de salidas, de recuperación de objetos del editor y del análisis de planos."],
    ["Desarrollo de Software Orientado a Objetos", "Organización de la aplicación de revisión de planos en módulos y clases con responsabilidades separadas."],
    ["Ingeniería de Software e Ingeniería de Software Aplicada", "Levantamiento y documentación de requerimientos, metodología iterativa e incremental, pruebas unitarias, de regresión y de aceptación, y control de versiones."],
    ["Fundamentos de Sistemas de Información; Sistemas Colaborativos", "Análisis de los procesos y diseño de soluciones colaborativas entre colaboradores, supervisores y unidades."],
    ["Sistemas de Base de Datos I y II", "Diseño de los modelos de datos en listas y bibliotecas de SharePoint, relaciones, claves y consultas delegables."],
    ["Diseño y Evaluación de Interfaces", "Diseño de las pantallas por rol, del editor de planos y de las tarjetas adaptables."],
    ["Arquitectura y Desarrollo de Aplicaciones Web", "Integración mediante API REST (Microsoft Graph y SharePoint), JSON, HTML, CSS y SVG."],
    ["Administración y Evaluación de Proyectos de Tecnologías de Información", "Planificación por bloques, seguimiento del cronograma y priorización de los subproyectos."],
    ["Seguridad Informática; Auditoría de Tecnologías de Información", "Control de acceso por rol, trazabilidad, manejo de credenciales, respaldos y análisis de riesgos."],
    ["Probabilidad y Estadística; Métodos Numéricos", "Cálculo de indicadores, medianas y tasas de falla; métodos numéricos de la conversión de curvas y de la evaluación del modelo."],
    ["Inteligencia de Negocios como Estrategia de la Organización; Sistemas Empresariales de TI", "Reporte de horas por proyecto con Power BI e integración con las plataformas empresariales."],
    ["Dibujo Asistido por Computadoras", "Comprensión de los planos, del formato DXF y de la importación de símbolos desde AutoCAD."],
    ["Metodología de Investigación en Ingeniería; Redacción de Informes y Expresión Oral", "Técnica de investigación aplicada con enfoque mixto y redacción del anteproyecto, de este informe y de los manuales."],
], "Elaboración propia con base en el plan de estudios cursado."))
a(("h2", "Lecciones aprendidas"))
a(("numerada", [
    "Validar los datos con una fuente independiente es tan importante como verificar que un proceso automático termine sin errores: un flujo puede ejecutarse correctamente y, aun así, omitir registros.",
    "En procesos con muchos componentes idénticos, los cambios deben programarse como transformaciones reproducibles con verificación, no aplicarse a mano en cada componente.",
    "Respaldar siempre antes de publicar y verificar después de publicar reduce a minutos el tiempo de recuperación ante un error.",
    "Las limitaciones de una plataforma de bajo código pueden superarse con diseño, como la cuadrícula de precisión que sustituyó el arrastre del ratón, pero conviene documentarlas para quienes mantendrán la solución.",
    "La participación temprana de los usuarios evita construir funciones que no se usan y revela necesidades, como la administración del catálogo de símbolos, que no aparecen en el levantamiento inicial.",
    "Los límites de los servicios (filas no delegables, envíos de correo, bloqueo de archivos) deben conocerse desde el diseño, porque condicionan la arquitectura.",
]))

# ------------------------------------------------------------------ RECOMENDACIONES
a(("h1", "RECOMENDACIONES"))
a(("numerada", [
    "Medir el tiempo que los supervisores dedicaban a la revisión manual de marcaciones y compararlo con el tiempo de intervención actual, para cuantificar el ahorro obtenido; hacer lo mismo con el tiempo de revisión preliminar de planos.",
    "Aplicar un instrumento de satisfacción y aceptación a los usuarios de las tres soluciones e incorporar sus resultados en la siguiente iteración.",
    "Gestionar con el área de tecnología el uso de cuentas de servicio para las conexiones de los flujos y un almacén de secretos para las credenciales de Microsoft Graph, de modo que el funcionamiento no dependa de las credenciales de una persona.",
    "Organizar las soluciones en entornos separados de desarrollo, pruebas y producción, empaquetarlas como soluciones administradas y retirar las versiones anteriores de los flujos.",
    "Atender las mejoras pendientes de la solución de marcaciones: conservar el segundo descanso, tratar las salidas marcadas al día siguiente, agregar las notas en lugar de reemplazarlas, configurar un tiempo límite en las tarjetas al supervisor y definir la configuración de la sección pendiente.",
    "En OPP-S, comparar por igualdad el correo del especialista en el filtro de la pantalla de inicio, revisar las consultas no delegables antes de que las listas superen las 500 filas y ampliar el uso a todos los proyectos que requieran indicación de dispositivos.",
] + P.RECOMENDACIONES + [
    "Configurar alertas que notifiquen de inmediato cualquier ejecución fallida y revisar periódicamente los límites del conector de correo.",
]))
a(("h2", "Recomendaciones para la carrera"))
a(("numerada", [
    "Incorporar en los cursos de ingeniería de software y de sistemas colaborativos el desarrollo con plataformas de bajo código empresariales, como Power Platform, que hoy son parte habitual del trabajo en las organizaciones.",
    "Reforzar la integración mediante API REST, la autenticación de aplicaciones y el manejo de JSON con proyectos aplicados a servicios reales en la nube.",
    "Incluir prácticas de pruebas automatizadas, control de versiones y despliegue controlado como parte de la evaluación de los proyectos de los cursos.",
    "Ofrecer contenidos de visión artificial y aprendizaje automático aplicados al análisis de documentos técnicos, en coordinación con las facultades de ingeniería.",
    "Promover la documentación técnica y de usuario como entregable obligatorio de los proyectos, con plantillas y criterios de evaluación.",
]))
a(("marcador_inicio", "FinCuerpo"))
a(("marcador_fin", "FinCuerpo"))

# ------------------------------------------------------------------ REFERENCIAS
a(("h1", "REFERENCIAS BIBLIOGRÁFICAS"))
a(("bibliografia",))

# ------------------------------------------------------------------ ANEXOS
a(("h1", "ANEXOS"))
a(("p", "El documento técnico complementario contiene el detalle de construcción de cada solución: arquitectura, modelos de datos, pantallas, flujos, scripts, algoritmos, pruebas, métricas, limitaciones y guía de mantenimiento. Los anexos siguientes resumen los componentes principales."))
a(("h2", "Anexo A. Componentes de la solución de marcaciones"))
a(("tabla", "Componentes de la solución de marcaciones", [2700, 2100, 3840], ["Componente", "Tipo y disparador", "Función"], [
    ["Revisión automática por sección (15 flujos)", "Flujo programado, diario entre las 7:00 y las 7:10 a. m.", "Determina el período, obtiene turnos y marcaciones, genera y depura el reporte, aplica las reglas e interactúa con colaboradores y supervisores."],
    ["Revisión automática de supervisores", "Flujo programado, diario a las 7:00 a. m.", "Aplica la misma revisión al grupo de supervisores, con la regla adicional de fin de semana."],
    ["Reporte de marcaciones bajo demanda", "Flujo iniciado desde la aplicación", "Genera y revisa el reporte de la sección y el período indicados."],
    ["Reportes de horas (bajo demanda y programado)", "Flujo desde la aplicación; flujo diario", "Consulta el modelo de horas por proyecto y genera el reporte en Excel."],
    ["Obtención del identificador del colaborador", "Flujo iniciado desde la aplicación", "Obtiene el identificador del usuario desde su perfil."],
    ["Correo diario de marcaciones", "Flujo programado, martes a sábado", "Envía la tabla de marcaciones del día anterior de una sección."],
    ["Scripts de Office (11)", "Ejecutados por los flujos", "Crean la tabla, calculan horas, separan marcaciones múltiples, completan salidas no marcadas, marcan feriados y asignan identificadores."],
    ["Aplicación Documentos de Marcaciones", "Aplicación de lienzo", "Consulta, generación y programación de reportes; administración de usuarios, secciones y roles."],
    ["Biblioteca de reportes y listas", "SharePoint", "Reportes por año, semana y sección; configuración por sección; usuarios y roles."],
], "Elaboración propia."))
a(("h2", "Anexo B. Flujos de la solución OPP-S"))
a(("tabla", "Flujos de la solución OPP-S", [2900, 2200, 3540], ["Flujo (función)", "Disparador", "Descripción"], [
    ["Creación del proyecto", "Desde la aplicación", "Registra el proyecto, crea su carpeta y notifica al supervisor y al equipo de diseño."],
    ["Carga de archivos", "Desde la aplicación", "Guarda cada archivo del proyecto con sus propiedades."],
    ["Conversión de PDF", "Archivo PDF nuevo en el repositorio", "Convierte cada página a imagen PNG para su edición."],
    ["Registro de integrantes", "Desde la aplicación", "Registra a las personas de OPP-S y del equipo de diseño, sin rebajar roles."],
    ["Asignación de especialista", "Desde la aplicación", "Asigna el especialista, cambia el estado y notifica."],
    ["Obtención de imagen y de PDF", "Desde la aplicación", "Entregan el contenido del archivo a los editores."],
    ["Guardado de edición", "Desde la aplicación", "Guarda el SVG editado y registra su comentario."],
    ["Informe adjunto", "Desde la aplicación", "Adjunta informes de edición, corrección o revisión."],
    ["Finalización de la revisión", "Desde la aplicación", "Cambia el estado a pendiente de aprobación, adjunta informes y notifica."],
    ["Guardado final", "Desde la aplicación", "Registra la aprobación o el rechazo y genera el documento consolidado o de rechazo en HTML."],
    ["Consolidado en PDF", "Documento nuevo en la biblioteca de finales", "Convierte a PDF, adjunta al proyecto y a la trazabilidad y envía el correo final."],
    ["Trazabilidad", "Proyecto creado o modificado", "Registra cada cambio de estado con copias de archivos y comentarios."],
    ["Eliminación de proyecto", "Desde la aplicación", "Envía a la papelera un proyecto nuevo con sus archivos."],
    ["Avisos de vencimiento (2)", "Diarios, 6:40 y 6:50", "Actualizan los días faltantes y envían avisos semanales, de última semana, de atraso y urgentes."],
    ["Conversión de DXF a SVG", "Desde la aplicación", "Convierte un dibujo de AutoCAD en un símbolo oficial."],
], "Elaboración propia."))
a(("h2", "Anexo C. Estructura de datos de la solución OPP-S"))
a(("tabla", "Listas y bibliotecas de la solución OPP-S", [2600, 6040], ["Lista o biblioteca", "Contenido principal"], [
    ["Proyectos", "Datos de la planta: identificador, descripción, tipo de diseño, estado, seguimiento, fechas, días faltantes, responsables, comentarios y adjuntos finales."],
    ["Encargados", "Personas registradas, con su sección (OPP-S, equipo de diseño o administración) y su correo."],
    ["Comentarios", "Comentario por imagen, autor, unidad, decisión, motivo del rechazo, decisión anterior e informes adjuntos."],
    ["Trazabilidad", "Un registro por cambio de estado, con los datos del proyecto en ese momento, la fecha y el autor, las copias de los archivos y los comentarios."],
    ["Símbolos", "Símbolos genéricos, grupos y símbolos oficiales con su dibujo SVG."],
    ["Repositorio", "Planos originales, páginas de los PDF, imágenes editadas y su relación con el proyecto y los comentarios."],
    ["Documentos finales", "Imágenes aprobadas y documentos consolidados y de rechazo en HTML y PDF."],
], "Elaboración propia."))
a(("h2", "Anexo D. Consultas de la revisión automática de marcaciones"))
a(("tabla", "Consultas enviadas mediante tarjetas adaptables", [2800, 1900, 3940], ["Situación", "Destinatario", "Consulta y opciones de respuesta"], [
    ["Descanso extendido", "Supervisor", "Confirmar si el descanso registrado es correcto: «Esto es correcto» o «Esto no es correcto»."],
    ["Jornada de 9 horas o más", "Colaborador", "Confirmar si trabajó horas extra (Sí o No) e indicar cuántas."],
    ["Sin respuesta sobre horas extra", "Supervisor", "Confirmar si el colaborador trabajó horas extra e indicar cuántas."],
    ["Horas extra incoherentes", "Colaborador y supervisor", "Corregir la cantidad o decidir si se conservan las horas indicadas."],
    ["Ausencia de marcación", "Supervisor", "Indicar el motivo: vacaciones, capacitación, día libre u otro."],
    ["Jornada incompleta", "Colaborador", "Confirmar si tenía horas de licencia o de capacitación e indicar cuántas."],
    ["Jornada incompleta sin justificación", "Supervisor", "Usar la hora de salida predeterminada o corregir manualmente."],
    ["Fin del procesamiento", "Supervisor", "Aviso con el enlace directo al reporte."],
], "Elaboración propia."))
for e in P.ANEXO:
    a(e)
a(("h2", "Anexo F. Subproyecto 2: gestión de entregables"))
a(("p", "*Espacio reservado* para los componentes y la estructura de datos de la aplicación de gestión de entregables."))
