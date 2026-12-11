# -*- coding: utf-8 -*-
"""Informe final - Cap. IV: portadilla, 4.1, 4.2 y 4.2.1 Marcaciones."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
C = []
a = C.append

a(("seccion", "decimal", None, True))
a(("portadilla", "CAPÍTULO IV", "PROCESO DE IMPLEMENTACIÓN DE LAS SOLUCIONES"))
a(("salto",))
a(("h2", "4.1 Descripción detallada del proceso de implementación"))
a(("p", "La implementación siguió un enfoque iterativo e incremental {cite:LarmanBasili03,Gurnov25}. Cada ciclo partió de las necesidades levantadas con los usuarios, produjo una versión utilizable de la solución, la validó con datos reales y ajustó la lógica a partir de los resultados. Esta forma de trabajo permitió poner en operación una primera versión de cada solución en pocas semanas y mejorarla después con la retroalimentación de su uso, en lugar de esperar a una entrega única al final del período."))
a(("p", "El proceso de cada ciclo comprendió cinco actividades. Primero, la comprensión del problema mediante reuniones, observación y revisión de los registros existentes. Segundo, el diseño de la solución, documentado en diagramas de proceso, en el modelo de datos y en la definición de las reglas de negocio. Tercero, la construcción en la plataforma correspondiente. Cuarto, la verificación, tanto estática (revisión de fórmulas, tipos y estructuras antes de publicar) como dinámica (pruebas con datos reales en archivos, carpetas o flujos aislados). Quinto, la publicación controlada, siempre precedida de un respaldo completo de la versión vigente y seguida de la revisión de la primera ejecución real."))
a(("p", "Las soluciones de los subproyectos 1 y 3 se construyeron en el entorno de producción de Power Platform de la institución {cite:MS_Environments} y sus versiones sucesivas quedaron registradas en la plataforma, lo que permitió reconstruir la evolución de cada componente. Durante la operación se revisó el historial de ejecuciones de los flujos, incluidas las entradas y salidas de cada acción y de cada iteración de los bucles {cite:MS_FlowREST}, para identificar fallas, analizar su causa y aplicar correcciones. Como mecanismo de tolerancia a fallas temporales se incorporaron políticas de reintento y reintentos diferidos en las acciones críticas, conforme a las prácticas de gestión de errores de la plataforma {cite:MS_ErrHandling}. La solución del subproyecto 4 se construyó en Python {cite:Python} en un entorno virtual aislado, se probó con una batería de pruebas automatizadas y se distribuyó como ejecutable autónomo generado con PyInstaller {cite:PyInstaller}."))
a(("p", "Para los cambios que debían aplicarse de forma idéntica en muchos componentes, como un mismo ajuste en los dieciséis flujos de marcaciones o una modificación en una pantalla de varios cientos de miles de caracteres, se programaron transformaciones automáticas sobre la definición original, con comprobaciones que detienen el proceso si el fragmento esperado no existe. De esta manera, cada cambio pudo repetirse, revisarse y revertirse, y se redujo el riesgo de errores manuales. El detalle técnico de estas herramientas se presenta en el documento técnico complementario."))
a(("p", "La Figura {fig+1} muestra el cronograma ejecutado. Los subproyectos 1 y 3 se desarrollaron durante el primer bloque y el inicio del segundo, y el subproyecto 4, durante el segundo bloque. Después del cierre formal de la práctica, el 30 de octubre de 2026, las tres soluciones continuaron en operación y recibieron mejoras de consolidación hasta principios de diciembre."))
a(("fig", "Cronograma ejecutado de los subproyectos documentados", FIG + "fig_cronograma_ejecutado.png", 6.0, "Elaboración propia con base en el registro de versiones de las soluciones."))
a(("h2", "4.2 Fases de cada proyecto"))
a(("p", "Esta sección describe, para cada subproyecto, las cinco fases definidas en el anteproyecto: reuniones con usuarios para identificar necesidades y requerimientos, elaboración de flujos de trabajo (as-is/to-be), documentación de requerimientos funcionales, desarrollo de prototipo funcional y versión funcional con pruebas con usuarios."))

# ------------------------------------------------------------------ 4.2.1 MARCACIONES
a(("h3", "4.2.1 Subproyecto 1: revisión y edición de marcaciones"))
a(("p", "El subproyecto 1 automatizó la revisión periódica de las marcaciones de entrada, descanso y salida que los colaboradores registran en el reloj de Turnos (Shifts) de Microsoft Teams. La versión final integra dieciséis flujos de revisión automática, uno por cada sección de la División de Ingeniería que utiliza Turnos y uno para un grupo de supervisores; una plantilla de reporte en Excel procesada por once scripts de Office; una aplicación de lienzo para consultar, generar y programar reportes; flujos de apoyo para reportes bajo demanda, reportes de horas por proyecto y un reporte diario por correo, y las listas y la biblioteca de SharePoint que guardan la configuración, los usuarios y los reportes."))
a(("h4", "Reuniones con usuarios para identificar necesidades y requerimientos"))
a(("p", "El levantamiento de necesidades se realizó con supervisores y administradores de las secciones, quienes describieron el proceso de revisión y los casos que requieren atención. Se identificaron las siguientes necesidades principales: revisar los registros con una periodicidad propia de cada supervisor; restringir el acceso de cada usuario a la información de sus secciones; detectar automáticamente horas extra, descansos fuera de lo establecido, jornadas incompletas, días feriados y ausencias; confirmar los casos con el propio colaborador; conservar los reportes en un repositorio consultable, y disponer de reportes de las horas registradas por proyecto."))
a(("p", "En la etapa de consolidación, a partir de la comparación de los reportes con los registros de Teams, se agregó una necesidad adicional: que ninguna marcación se pierda aunque el colaborador no haya marcado su salida. La regla anterior eliminaba del reporte la jornada que tenía descanso registrado pero no tenía salida, por lo que se pidió conservarla y completar la salida con la hora en que la persona debía salir."))
a(("h4", "Elaboración de flujos de trabajo (as-is/to-be)"))
a(("p", "El proceso actual se presentó en la Figura 2. La Figura {fig+1} muestra el proceso propuesto: la ejecución diaria de un flujo por sección determina si corresponde procesar un período según la recurrencia configurada por el supervisor, obtiene los turnos y las marcaciones, genera el reporte, completa y depura los registros, evalúa cada registro con reglas y solo solicita la intervención de las personas cuando una regla detecta un caso que requiere confirmación."))
a(("fig", "Proceso propuesto (to-be) de revisión de marcaciones", FIG + "fig03_tobe_marcaciones.png", 6.0, "Elaboración propia."))
a(("h4", "Documentación de requerimientos funcionales"))
a(("p", "La Tabla {tab+1} presenta los requerimientos funcionales de la solución y la Tabla {tab+2}, los requerimientos no funcionales."))
a(("tabla", "Requerimientos funcionales del subproyecto 1", [1100, 7540], ["Código", "Requerimiento"], [
    ["RF-M01", "Generar automáticamente el reporte de marcaciones de cada sección según la recurrencia configurada: diaria, semanal, bisemanal o quincenal."],
    ["RF-M02", "Obtener los turnos publicados y las marcaciones del período desde Turnos de Microsoft Teams."],
    ["RF-M03", "Calcular en el reporte las horas programadas, trabajadas, pagadas, de descanso y posteriores al turno programado."],
    ["RF-M04", "Identificar días feriados, marcaciones múltiples en un mismo día y marcaciones duplicadas."],
    ["RF-M05", "Conservar las marcaciones sin salida registrada, completando la salida con la hora esperada y dejando una nota para su revisión."],
    ["RF-M06", "Evaluar cada registro con las reglas de validación definidas."],
    ["RF-M07", "Solicitar la confirmación del colaborador y, cuando corresponda o no haya respuesta, la del supervisor, mediante tarjetas adaptables de Microsoft Teams, con recordatorio y escalamiento."],
    ["RF-M08", "Registrar en el reporte la corrección aplicada y una nota explicativa, y marcar cada registro como revisado."],
    ["RF-M09", "Notificar al supervisor el inicio y la finalización del procesamiento de su reporte, con enlace al archivo."],
    ["RF-M10", "Consultar, filtrar por sección y fecha, abrir y eliminar reportes desde la aplicación, según el rol del usuario."],
    ["RF-M11", "Generar reportes bajo demanda indicando la sección y el período."],
    ["RF-M12", "Programar reportes automáticos por supervisor, sección y recurrencia."],
    ["RF-M13", "Generar reportes de horas registradas por proyecto para una o varias secciones y un período, bajo demanda o de forma programada."],
    ["RF-M14", "Administrar los usuarios, sus secciones y sus roles de acceso."],
], "Elaboración propia."))
a(("tabla", "Requerimientos no funcionales del subproyecto 1", [1100, 7540], ["Código", "Requerimiento"], [
    ["RNF-M01", "Seguridad: cada usuario accede únicamente a los reportes de las secciones que tiene asignadas; el rol de administrador accede a todas."],
    ["RNF-M02", "Disponibilidad: la revisión automática se ejecuta todos los días entre las 7:00 y las 7:10 a. m., hora de Panamá, sin intervención manual."],
    ["RNF-M03", "Confiabilidad: las actualizaciones del reporte toleran bloqueos temporales del libro de Excel mediante reintentos; la revisión continúa aunque una regla previa falle en un registro."],
    ["RNF-M04", "Integridad: ninguna marcación registrada en Teams se pierde en el reporte; los registros de origen no se modifican."],
    ["RNF-M05", "Centralización: los reportes se almacenan en una biblioteca de SharePoint organizada por año, semana y sección."],
    ["RNF-M06", "Usabilidad: la interacción con los colaboradores se realiza en Microsoft Teams, su herramienta de trabajo habitual."],
    ["RNF-M07", "Plataforma: la solución utiliza servicios aprobados del entorno Microsoft 365 de la institución."],
], "Elaboración propia."))
a(("h4", "Desarrollo de prototipo funcional"))
a(("p", "La solución evolucionó en versiones sucesivas, registradas en la plataforma con su fecha de creación. Cada versión resolvió una limitación de la anterior, como se resume en la Tabla {tab+1}."))
a(("tabla", "Evolución de las versiones de la solución de marcaciones", [2500, 1700, 4440], ["Versión", "Fecha", "Aporte principal"], [
    ["Revisión por archivo (v3)", "Mayo de 2026", "Procesa un archivo de marcaciones cargado en una carpeta, aplica cálculos en Excel e inicia la interacción con los colaboradores por Teams."],
    ["Consulta directa a Turnos (v4)", "Junio de 2026", "Obtiene los turnos y las marcaciones mediante Microsoft Graph {cite:MS_Graph}, sin depender de archivos exportados manualmente; se inicia desde la aplicación indicando sección y período."],
    ["Aplicación Documentos de Marcaciones", "Junio de 2026", "Primera versión de la aplicación para consultar los reportes y solicitar su generación."],
    ["Revisión automática semanal (v1 automática)", "Junio de 2026", "Ejecuta la revisión de forma programada cada lunes, sin solicitud del usuario."],
    ["Reporte de horas por proyecto", "Julio de 2026", "Consulta el modelo de horas en Power BI y genera el reporte en Excel, bajo demanda o programado."],
    ["Revisión automática por sección (v6)", "Julio de 2026", "Un flujo por sección y uno para supervisores, ejecutados a diario, con período calculado según la recurrencia configurada por cada supervisor."],
    ["Reintentos diferidos", "14 de octubre de 2026", "Política de reintentos y reintento diferido de 15 minutos en las acciones de actualización del reporte, en los dieciséis flujos."],
    ["Corrección de robustez", "23 de noviembre de 2026", "Condición de inicio más estricta, tratamiento de valores vacíos, continuidad ante fallas de la prerrevisión y revisión solo de filas con fecha; reactivación de dos secciones."],
    ["Conservación de marcaciones sin salida", "2 de diciembre de 2026", "El script de depuración ya no elimina la jornada sin salida: completa la salida esperada y deja una nota para revisión."],
], "Elaboración propia con base en el registro de versiones de Power Platform."))
a(("p", "El diseño de la solución se apoyó en las estructuras de datos de la Tabla {tab+1}. La configuración de cada sección determina el período que procesa su flujo: con recurrencia semanal, por ejemplo, el flujo procesa cada lunes los siete días anteriores y programa la siguiente fecha una semana después."))
a(("tabla", "Estructuras de datos de la solución de marcaciones", [2500, 3700, 2440], ["Estructura", "Contenido", "Uso"], [
    ["Configuración por sección (lista)", "Supervisor, sección, recurrencia (diaria, semanal, bisemanal o quincenal) y próxima fecha; campos equivalentes para los reportes de horas.", "Los flujos la leen para decidir si procesan un período y la actualizan."],
    ["Usuarios y roles (lista)", "Persona, secciones asignadas (incluido el rol de administrador) y correo.", "La aplicación filtra los reportes por las secciones del usuario."],
    ["Biblioteca de reportes", "Un libro por sección y período en carpetas por año, semana y sección, con estado, fechas, sección, tipo y enlace.", "Repositorio central de los reportes de marcaciones y de horas."],
    ["Tabla del reporte (Excel)", "29 columnas: fecha, colaborador, entrada, salida, turno, descansos, horas calculadas con fórmulas, notas, día libre, identificador y marcas de control.", "Una fila por marcación; el identificador es la clave de todas las correcciones."],
    ["Respuestas de Microsoft Graph", "Marcaciones con entrada, salida, descansos y notas; turnos con inicio y fin.", "Origen de los datos de cada período."],
], "Elaboración propia."))
a(("h4", "Versión funcional y pruebas con usuarios"))
a(("p", "La versión funcional se encuentra en operación desde finales de julio de 2026 con dieciséis flujos de revisión automática: quince correspondientes a secciones de la División de Ingeniería y uno para un grupo de supervisores. La Figura {fig+1} presenta la arquitectura de la versión final."))
a(("fig", "Arquitectura de la solución de marcaciones", FIG + "fig_arq_marc.png", 6.0, "Elaboración propia."))
a(("p", "Cada flujo se ejecuta a diario y consulta la configuración de su sección en una lista de SharePoint. Cuando corresponde procesar un período, obtiene por Microsoft Graph las marcaciones (*timeCards*) y los turnos publicados (*shifts*) del equipo de Teams de la sección {cite:MS_TimeCard,MS_Shift}, crea el reporte en Excel a partir de una plantilla en una carpeta de la biblioteca organizada por año, semana y sección, y ejecuta una secuencia de scripts de Office {cite:MS_OfficeScripts,MS_OSPA}. Los cinco primeros preparan la tabla del reporte; después de cargar una fila por marcación, el script de fórmulas calcula las horas y separa las marcaciones múltiples, y el script de depuración completa las salidas no marcadas, elimina las filas auxiliares, identifica los feriados y asigna un identificador a cada fila. Luego, el flujo evalúa cada registro con las reglas de la Tabla {tab+1}."))
a(("tabla", "Reglas de validación automática de marcaciones", [2300, 3100, 3240], ["Regla", "Condición evaluada", "Acción"], [
    ["Salida no marcada", "La marcación tiene entrada y no tiene salida.", "Se completa la salida con el fin de su turno; si entró después de su turno, con la hora de entrada; si no tenía turno, con la duración habitual de su turno. Se deja una nota y, en los dos últimos casos, la indicación «Revisar»."],
    ["Feriado", "La fecha corresponde a un día feriado nacional fijo.", "Se marca el día como libre; si se trabajó, se anotan las horas como extra."],
    ["Horas sin turno o duplicadas", "No hay turno publicado para el día o existen marcaciones duplicadas.", "Se clasifican las horas y se registra el cálculo en la nota del registro."],
    ["Descanso no registrado", "Falta la hora de inicio o de fin del descanso.", "Se registra el descanso estándar de 12:30 a 1:00 p. m."],
    ["Descanso extendido", "El descanso registrado excede el límite establecido.", "Se consulta al supervisor; si indica que no es correcto, se registra el descanso estándar."],
    ["Posibles horas extra", "Las horas trabajadas, descontado el descanso, son 9 o más.", "Se consulta al colaborador si trabajó horas extra y cuántas; se valida la coherencia del dato y, si no responde, se escala al supervisor."],
    ["Ausencia de marcación", "No hay marcación de entrada ni de salida en un día con turno.", "El supervisor indica el motivo (vacaciones, capacitación, día libre u otro) y se registran el horario del turno y el motivo."],
    ["Jornada incompleta", "Las horas trabajadas, descontado el descanso, son menos de 7.5.", "Se consulta al colaborador por horas de licencia o de capacitación; si no aplica, el supervisor decide usar la hora de salida predeterminada o corregir manualmente."],
], "Elaboración propia con base en las definiciones de los flujos y los scripts de Office."))
a(("p", "Las consultas se envían mediante tarjetas adaptables del bot de flujos de Microsoft Teams {cite:MS_Adaptive}. Las tarjetas al colaborador tienen un plazo de una hora: si a los quince minutos no ha respondido, el supervisor recibe un aviso, y si vence el plazo, la consulta pasa al supervisor. Cada respuesta se refleja en el reporte con la corrección aplicada y una nota explicativa, y el registro se marca como revisado. Al finalizar, el supervisor recibe una tarjeta con el enlace directo al reporte, que también puede consultar desde la aplicación."))
a(("p", "La aplicación Documentos de Marcaciones ofrece las siguientes funciones, disponibles según el rol del usuario:"))
a(("bullets", [
    "**Reportes:** consulta de los reportes de las secciones asignadas, con filtros por sección y fecha, apertura del archivo, eliminación de registros y generación de reportes bajo demanda indicando sección y período.",
    "**Reportes automáticos:** programación de reportes por supervisor y sección, con recurrencia diaria, semanal, bisemanal o quincenal, y vista previa del período que se procesará.",
    "**Reportes de horas:** generación y programación de reportes de horas registradas por proyecto para una o varias secciones.",
    "**Administración:** registro de usuarios, asignación de secciones y definición de roles de acceso; solo la ve el rol de administrador.",
]))
a(("p", "Como complemento, un flujo diario envía a la supervisión de una sección un correo con la tabla de las marcaciones del día anterior, consultadas directamente en Teams. Este reporte se utilizó en diciembre de 2026 como referencia independiente para validar, fecha por fecha y registro por registro, los reportes que genera la revisión automática."))
a(("p", "Las pruebas se realizaron en condiciones reales de operación, con los turnos y las marcaciones de las secciones y con la participación de colaboradores y supervisores en la confirmación de los casos. Los cambios de octubre, noviembre y diciembre se verificaron además con pruebas aisladas antes de publicarse: la corrección del 2 de diciembre, por ejemplo, se simuló con casos límite, se probó en Excel Online con las 84 marcaciones reales de una semana y se comparó columna por columna con el reporte de producción. Los resultados de estas pruebas se presentan en la sección 5.5."))
