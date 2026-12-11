# -*- coding: utf-8 -*-
"""Documento técnico - Capítulo 3: solución de marcaciones (estado final al 03/12/2026)."""
FIG = "D:/ClaudeTemp/InformeFinal/figuras/"
C = []
a = C.append

a(("h1", "3. SUBPROYECTO 1: SOLUCIÓN DE MARCACIONES"))
a(("h2", "3.1 Visión general"))
a(("p", "La solución automatiza la revisión periódica de las marcaciones de entrada, descanso y salida que los colaboradores registran en el reloj de Turnos (Shifts) de Microsoft Teams. Para cada sección, un flujo diario determina, según la configuración del supervisor, si corresponde procesar un período; obtiene por Microsoft Graph las marcaciones (*timeCards*) y los turnos publicados (*shifts*) del equipo de Teams de la sección {cite:MS_TimeCard,MS_Shift}; crea el reporte en Excel a partir de una plantilla en una biblioteca de SharePoint organizada por año, semana y sección; ejecuta una cadena de scripts de Office que crean la tabla, calculan las horas, separan las marcaciones múltiples, completan las salidas no marcadas, identifican los feriados y asignan identificadores; evalúa cada fila con reglas y, cuando una regla lo requiere, consulta al colaborador o al supervisor con tarjetas adaptables de Teams, y finalmente avisa al supervisor con un enlace al reporte. La solución no modifica los registros de origen en Teams ni sustituye los sistemas institucionales de administración de personal."))
a(("tabla", "Componentes de la versión final de la solución de marcaciones", [3100, 5540], ["Componente", "Detalle"], [
    ["16 flujos «CorrectExcel+Message v6 HTTP AUTO <sección>»", "Revisión automática diaria; 15 secciones de la División de Ingeniería y un grupo de supervisores; última modificación el 23 de noviembre de 2026; todos activos."],
    ["11 scripts de Office", "Script7, Idioma, Idcolumn, DíasLibres, Duplicados, DuplicadosSupervisores, Fórmulas, DayOff+ID+Change+ErrorMarcaciones, Separador, Excepciones y Excepciones2; compartidos por los 16 flujos."],
    ["Plantilla de reporte", "Libro `marcacionesTemplate.xlsx` en la biblioteca de documentos del sitio."],
    ["Aplicación «Documentos de Marcaciones»", "Aplicación de lienzo con pantallas de reportes, reportes automáticos, reportes de horas y administración; compartida con 18 usuarios."],
    ["Flujos de apoyo", "Reporte bajo demanda (v4), obtención del identificador del usuario, reporte de horas por proyecto bajo demanda y programado, y correo diario de marcaciones de una sección."],
    ["SharePoint", "Listas SupervisoresMarcaciones (configuración), Supervisores-marcaciones (usuarios y roles) y Shifts Colaboradores; biblioteca «Prueba Marcaciones» (reportes)."],
], "Elaboración propia con base en el inventario de flujos y aplicaciones."))
a(("p", "La Tabla {tab+1} presenta las secciones cubiertas, con la hora de su ejecución diaria y el resultado de sus ejecuciones entre el 23 de noviembre y el 3 de diciembre de 2026."))
a(("tabla", "Secciones cubiertas por la revisión automática", [2200, 1300, 2600, 2540], ["Sección", "Hora diaria", "Ejecuciones 23/11–03/12", "Observación"], [
    ["INI-CA", "7:01", "11 correctas", "—"],
    ["INI-PY", "7:00", "9 correctas, 2 en curso", "Recurrencia semanal"],
    ["INIC-AR", "7:01", "10 correctas", "Reactivada el 23/11"],
    ["INIC-IC", "7:05", "11 correctas", "—"],
    ["INIC-IE", "7:01", "11 correctas", "—"],
    ["INIC-IH", "7:05", "9 correctas, 1 fallida, 1 en curso", "Falla del 30/11 en la regla de horas extra"],
    ["INIE-DM", "7:00", "9 correctas, 2 en curso", "Recurrencia semanal"],
    ["INIE-EE", "7:00", "9 correctas, 2 en curso", "Recurrencia semanal"],
    ["INIE-SM", "7:00", "10 correctas", "Reactivada el 23/11"],
    ["INIE-SUPERVISORES", "7:00", "9 correctas, 2 en curso", "Regla adicional de fin de semana"],
    ["INIG-GE", "7:01", "11 correctas", "—"],
    ["INIG-IG", "7:01", "11 correctas", "—"],
    ["INIG-LS", "7:10", "11 correctas", "—"],
    ["INIO-CE", "7:05", "11 correctas", "Su condición de inicio impide procesar (ver 3.12)"],
    ["INIO-ES", "7:01", "11 correctas", "—"],
    ["INIT-HI", "7:10", "11 correctas", "—"],
], "Elaboración propia con base en el historial de ejecuciones de Power Automate."))
a(("p", "Las ejecuciones «en curso» corresponden a los lunes de las secciones con recurrencia semanal: permanecen abiertas mientras esperan la respuesta del supervisor a una tarjeta, porque esas tarjetas no tienen tiempo límite. Las secciones sin configuración en la lista de supervisores terminan cada día sin procesar, lo que aparece como ejecución correcta."))

# ------------------------------------------------------------------ 3.2 ARQUITECTURA
a(("h2", "3.2 Arquitectura y secuencia de procesamiento"))
a(("p", "La Figura {fig+1} presenta la arquitectura y la Figura {fig+2}, la secuencia de una ejecución que procesa un período."))
a(("fig", "Arquitectura de la solución de marcaciones", FIG + "fig_arq_marc.png", 6.0, "Elaboración propia."))
a(("fig", "Secuencia de una ejecución de la revisión automática", FIG + "tec_secuencia_marc.png", 6.2, "Elaboración propia con base en la definición de los flujos."))
a(("p", "Cada flujo tiene 309 acciones (314 el de supervisores): 64 asignaciones de variables, 44 actualizaciones (34 en Excel y 10 en SharePoint), 40 condiciones, 31 esperas, 23 inicializaciones de variables, 17 tarjetas adaptables con espera de respuesta, 16 ejecuciones de scripts, 8 bucles de espera, 8 mensajes de Teams, 5 bucles sobre colecciones, 3 llamadas HTTP y 3 análisis de JSON, entre otras. Usa conexiones de SharePoint, Office 365 Users, Excel Online (Business) y Microsoft Teams; las llamadas a Microsoft Graph se realizan con la acción HTTP {cite:MS_HTTP} y autenticación de aplicación de Azure Active Directory, cuyas credenciales no se transcriben en este documento."))
a(("h3", "3.2.1 Determinación del período"))
a(("p", "El flujo lee de la lista SupervisoresMarcaciones el registro de su sección. Desde el 23 de noviembre, no arranca si no hay registro, si falta el correo del supervisor o si la próxima fecha programada está vacía. Si arranca, calcula el período según la recurrencia y la próxima fecha, y actualiza esta última, conforme a la Tabla {tab+1}."))
a(("tabla", "Reglas de cálculo del período a procesar", [2300, 1500, 1500, 1500, 1840], ["Situación", "Recurrencia", "Inicio", "Fin", "Nueva próxima fecha"], [
    ["Próxima fecha = hoy", "Semanal", "hoy − 7", "hoy − 1", "hoy + 7"],
    ["Próxima fecha = hoy", "Bisemanal", "hoy − 4", "hoy − 1", "hoy + 2"],
    ["Próxima fecha = hoy", "Quincenal", "hoy − 14", "hoy − 1", "hoy + 14"],
    ["Próxima fecha = hoy", "Diaria", "hoy − 1", "hoy − 1", "Sin cambio"],
    ["Otro día", "Diaria", "hoy − 1", "hoy − 1", "hoy + 1"],
    ["Otro día", "Semanal", "Lunes: hoy − 7", "hoy − 1", "hoy + 7 (solo lunes)"],
    ["Otro día", "Bisemanal", "Lunes: hoy − 4; jueves: hoy − 3", "hoy − 1", "hoy + 7"],
    ["Otro día", "Quincenal", "Lunes: hoy − 14", "hoy − 1", "hoy + 7"],
], "Elaboración propia con base en la definición de los flujos."))
a(("h3", "3.2.2 Archivo del período"))
a(("p", "El reporte se crea copiando la plantilla en la ruta `/Prueba Marcaciones/<año>/Semana_<lunes>_al_<domingo>/<sección>/` con el nombre `Reporte_del_<inicio>_To_<fin>_AUTO_<sección>.xlsx`. Al archivo se le asignan como propiedades la sección, las fechas de inicio y fin, el estado «En proceso», el enlace del archivo, la fecha de filtro y el tipo «xlsx»; al terminar, el estado pasa a «Finalizado». La aplicación usa esas propiedades para filtrar los reportes por sección y fecha."))
a(("h3", "3.2.3 Consultas a Microsoft Graph"))
a(("p", "Las marcaciones y los turnos se obtienen con dos consultas de la versión 1.0 de la API {cite:MS_Graph}, filtradas por el período. Si no hay turnos publicados en el período, un bucle busca turnos en ventanas anteriores, desplazando las fechas un día por iteración, para disponer al menos de la duración habitual de los turnos de cada persona."))
a(("codigo", """GET https://graph.microsoft.com/v1.0/teams/{equipo}/schedule/timeCards
    ?$filter=clockInEvent/dateTime ge {inicio}T00:00:00Z and clockInEvent/dateTime le {fin}T23:59:59Z

GET https://graph.microsoft.com/v1.0/teams/{equipo}/schedule/shifts
    ?$filter=sharedShift/startDateTime ge {inicio}T00:00:00Z and sharedShift/endDateTime le {fin}T23:59:59Z"""))
a(("p", "Las respuestas se analizan con esquemas JSON que declaran solo los campos que usa el flujo. De cada marcación se toman el usuario, la hora de entrada, la hora de salida (que puede ser nula), los descansos con su inicio y su fin, y las notas; de cada turno, el usuario y las horas de inicio y fin del turno compartido."))
a(("codigo", """timeCards.value[]: { id, userId, state,
  clockInEvent:  { dateTime, atApprovedLocation, notes { contentType, content } } | null,
  clockOutEvent: { dateTime, atApprovedLocation, notes } | null,
  breaks[]: { breakId, notes, start { dateTime, ... } | null, end { dateTime, ... } | null } }

shifts.value[]: { id, userId, schedulingGroupId, isStagedForDeletion,
  sharedShift: { displayName, startDateTime, endDateTime, theme, notes, activities[] } | null }"""))
a(("h3", "3.2.4 Carga de filas"))
a(("p", "Por cada marcación, el flujo obtiene el nombre visible del colaborador desde su perfil, busca el turno del mismo usuario y del mismo día, convierte las horas a la zona horaria de Panamá con formato `M/d/yyyy h:mm tt`, une los inicios y los fines de los descansos con el separador `<br>` y agrega una fila a la tabla `AutoTable` del libro. Si no hubo turnos en el período, la fila toma la hora del turno encontrado en una ventana anterior."))

# ------------------------------------------------------------------ 3.3 MODELO DE DATOS
a(("h2", "3.3 Modelo de datos"))
a(("p", "La Figura {fig+1} presenta las estructuras de datos de la solución y su relación."))
a(("fig", "Estructuras de datos de la solución de marcaciones", FIG + "tec_er_marc.png", 6.2, "Elaboración propia."))
a(("h3", "3.3.1 Tabla del reporte (AutoTable)"))
a(("p", "La tabla `AutoTable` del libro de cada período tiene 29 columnas, cuyo orden es significativo porque las fórmulas usan letras de columna fijas. La Tabla {tab+1} indica el origen y el contenido de cada una."))
a(("tabla", "Columnas de la tabla AutoTable", [600, 2700, 1800, 3540], ["Col.", "Columna", "Origen", "Valor o fórmula"], [
    ["A", "Legend", "Flujo", "«Pendiente»; «Revisado» al terminar la revisión de la fila."],
    ["B", "Date", "Flujo", "Fecha local de la entrada."],
    ["C", "Schedule Group", "Flujo", "Vacío."],
    ["D", "Employee Name", "Flujo", "Nombre visible del perfil («usuario - Nombre Apellido»)."],
    ["E", "Shift Label", "Flujo", "Vacío."],
    ["F", "Clock In Time", "Flujo; reglas", "Entrada local."],
    ["G", "Clock Out Time", "Flujo; DayOff; reglas", "Salida local; vacía si no se marcó, hasta que DayOff la completa."],
    ["H / I", "Shift Start Time / Shift End Time", "Flujo", "Turno coincidente o vacío."],
    ["J", "Unpaid Hours", "Flujo; Fórmulas", "0.50; vacío en filas con marcaciones múltiples."],
    ["K", "Paid Hours", "Fórmulas", "`=ROUND(L-J,2)`"],
    ["L", "Hours Scheduled", "Fórmulas", "`=ROUND(IF(I-H>0,(I-H)*24,0),2)`"],
    ["M", "Hours Worked", "Fórmulas", "`=ROUND(IF(G-F>0,(G-F)*24,0),2)`"],
    ["N", "Hours Worked Minus Break Hours", "Fórmulas", "`=ROUND(M-S,2)`"],
    ["O", "Hours Worked Past Scheduled Shift", "Fórmulas; reglas", "`=ROUND(IF(G-I>0,(G-I)*24,0),2)`; «Horas extras» en algunas reglas."],
    ["P / Q", "Break Start Time / Break End Time", "Flujo; Fórmulas; reglas", "Primer descanso; descanso estándar si falta."],
    ["R", "Break Notes", "Flujo", "Vacío."],
    ["S", "Breaks Hours Taken", "Fórmulas", "`=ROUND(IF(Q-P>0,(Q-P)*24,0),2)`"],
    ["T", "Break Hours Taken Past Scheduled Break", "Fórmulas", "`=ROUND(IF(S-J>0,(S-J),0),2)`"],
    ["U a X", "Clocked In/Out On Location, Break Started/Ended On Location", "Flujo", "Ubicación aprobada (vacías en la práctica)."],
    ["Y", "Notes", "Flujo; DayOff; reglas", "Nota de Teams; notas de las reglas y de la salida completada."],
    ["Z", "DayOff", "DayOff", "«yes» en feriado; «no» en los demás días."],
    ["AA", "Id", "DayOff", "Entero descendente; clave de todas las actualizaciones."],
    ["AB", "HrsExtrDuplicadoMarcaciones", "Preparación", "Indicador de marcación duplicada que lee la prerrevisión."],
    ["AC", "Change", "DayOff; reglas", "«yes»; «a» cuando la fila ya se clasificó como horas extra."],
], "Elaboración propia con base en la tabla real y el código de los scripts."))
a(("h3", "3.3.2 Biblioteca y listas de SharePoint"))
a(("tabla", "Biblioteca y listas de la solución de marcaciones", [2400, 3800, 2440], ["Lista o biblioteca", "Columnas principales", "Uso"], [
    ["Prueba Marcaciones (biblioteca)", "Estado (En proceso, Finalizado), Sección, seccion2, Fecha de Inicio, Fecha Final, fechafiltro, tipoArchivo (xlsx o SIA), Description (enlace)", "Reportes de marcaciones y de horas; 3132 elementos al 23/10/2026 (291 archivos y 2841 carpetas)."],
    ["SupervisoresMarcaciones", "Supervisor (persona), Seccion, Recurrencia, ProximaMarcacion; campos equivalentes para los reportes de horas", "Configuración de la revisión automática; los flujos la leen y actualizan."],
    ["Supervisores-marcaciones", "Nombre (persona), Sección (múltiple, incluye Admin), Email", "Control de acceso de la aplicación; 22 registros al 23/10/2026."],
    ["Shifts Colaboradores", "Nombre, InicioShift, FinalShift, Seccion", "Conectada a la aplicación; sin uso en las fórmulas de la versión documentada."],
], "Elaboración propia con base en los esquemas de SharePoint."))

# ------------------------------------------------------------------ 3.4 SCRIPTS
a(("h2", "3.4 Scripts de Office"))
a(("p", "Los once scripts se ejecutan con la acción «Ejecutar script» del conector de Excel Online (Business) sobre el libro del período {cite:MS_OSPA,MS_ExcelConn}, sin parámetros, en el orden de la Tabla {tab+1}. Están guardados en el OneDrive del propietario de los flujos; al reemplazar el contenido de un script conservando su identificador, los dieciséis flujos utilizan la versión nueva sin modificarse."))
a(("tabla", "Secuencia de scripts de Office en cada ejecución", [700, 3400, 2300, 2240], ["N.º", "Script", "Momento", "Función"], [
    ["1–5", "Script7, Idioma, Idcolumn, DíasLibres, Duplicados (o DuplicadosSupervisores)", "Antes de cargar filas", "Crean la tabla `AutoTable` (estilo con bandas, encabezados y filtro) con sus 29 columnas y una fila vacía."],
    ["6", "Fórmulas", "Después de cargar filas", "Elimina filas sin colaborador, separa marcaciones múltiples y escribe las fórmulas de horas."],
    ["7", "DayOff+ID+Change+ErrorMarcaciones", "Después de Fórmulas", "Completa salidas no marcadas, elimina filas auxiliares inválidas, marca feriados y asigna Id y Change."],
    ["8–10", "Separador, Excepciones, Excepciones2", "Al cerrar (éxito o error)", "Ajustes finales del reporte."],
], "Elaboración propia con base en la definición de los flujos."))
a(("h3", "3.4.1 Fórmulas"))
a(("p", "El script de fórmulas localiza la tabla y sus columnas por nombre, elimina las filas cuyo nombre de colaborador está vacío (por ejemplo, la fila vacía de la plantilla) y separa las marcaciones múltiples: si una entrada, una salida, un descanso o un turno contiene dos partes separadas por `<br>` o por un salto de línea, la fila conserva la primera parte y se crea una segunda fila con los datos de identidad y solo la segunda parte. Después borra las filas de la tabla, inserta las procesadas, escribe en cada fila las fórmulas de horas de la Tabla anterior con formato numérico de dos decimales y devuelve el número de filas procesadas."))
a(("h3", "3.4.2 DayOff+ID+Change+ErrorMarcaciones"))
a(("p", "Este script fue el objeto de la última mejora de la solución. Hasta el 1 de diciembre de 2026, eliminaba como inválida toda fila con descanso a la que le faltara la entrada, la salida o el turno y cuya jornada fuera menor de media hora; una jornada con descanso y sin salida cumplía esa condición, por lo que se eliminaba del reporte. Desde el 2 de diciembre, antes de esa depuración, la función `completeMissingClockOut` completa la salida de toda fila que tiene entrada válida y no tiene salida, y la excluye de la eliminación. La salida se calcula así:"))
a(("numerada", [
    "Si el fin del turno de la fila es posterior a la entrada y está a no más de 16 horas, se usa el fin del turno, que es la hora a la que la persona debía salir.",
    "Si el fin del turno es anterior o igual a la entrada (la persona entró después de terminar su turno), se usa la misma hora de entrada, con cero horas, para no inventar horas extra, y se marca para revisión.",
    "Si no hay un turno utilizable, se suma a la entrada la duración habitual del turno: la mediana de las duraciones de turno de esa persona en la tabla, o la de toda la tabla, o 8.5 horas; también se marca para revisión.",
]))
a(("p", "La celda de salida toma el formato numérico de la celda de entrada y en *Notes* se agrega, sin borrar lo existente, una nota como «Salida no marcada en Teams: se completó con la hora de fin de su turno (4:30 PM).», con «Revisar.» en los dos últimos casos. Después, el script elimina las filas auxiliares inválidas (en la práctica, las segundas filas de descanso), marca como feriado los días 1 de enero, 9 de enero, 1 de mayo, 3 de noviembre y 25 de diciembre, asigna un `Id` descendente y marca `Change = yes`. El resultado informa cuántas salidas se completaron, cuántas filas se eliminaron y cuántas se actualizaron."))
a(("codigo", """// dayoff.nuevo.ts (fragmento simplificado): cálculo de la salida esperada de una fila sin salida
if (endSerial !== null && endSerial > inSerial && endSerial - inSerial <= 16 / 24) {
    outSerial = endSerial;                       // debía salir al terminar su turno
    source = "se completó con la hora de fin de su turno";
} else if (endSerial !== null && endSerial <= inSerial && inSerial - endSerial <= 16 / 24) {
    outSerial = inSerial;                        // entró después de su turno: 0 h, para revisión
    source = "entró después del fin de su turno; se completó con la hora de entrada";
    review = true;
} else {
    // sin turno ese día: entrada + duración habitual (mediana personal, general o 8.5 h)
    outSerial = inSerial + (median(byPerson.get(name)) ?? median(all) ?? 8.5 / 24);
    source = "no tenía turno ese día; se completó con la duración habitual de su turno";
    review = true;
}"""))
a(("p", "El cambio se verificó con compilación estricta de TypeScript, con una simulación en Node.js sobre un libro simulado con ocho casos límite (el script original eliminaba dos filas y dejaba tres sin salida; el nuevo completó cuatro salidas y eliminó solo la segunda fila de descanso), con la ejecución en Excel Online de la cadena completa de scripts sobre las 84 marcaciones reales de una semana, que produjo 84 filas frente a 83 en producción, y con la comparación columna por columna de las 83 filas comunes, que resultaron idénticas. El archivo publicado se comparó byte a byte con el probado."))

# ------------------------------------------------------------------ 3.5 REGLAS
a(("h2", "3.5 Reglas de validación"))
a(("p", "Las reglas se aplican en tres momentos: dentro de los scripts, en una prerrevisión que recorre todas las filas en paralelo (concurrencia de 50) y en la revisión fila por fila, que es secuencial porque puede requerir la intervención de las personas. La Tabla {tab+1} las resume con sus condiciones exactas. Se usan las abreviaturas HW (horas trabajadas), BHT (horas de descanso) y O (horas posteriores al turno)."))
a(("tabla", "Reglas de validación de la solución de marcaciones", [2300, 2900, 3440], ["Regla", "Condición", "Acción"], [
    ["Fila sin colaborador (script)", "Nombre vacío.", "Se elimina."],
    ["Marcaciones múltiples (script)", "Valor con `<br>` o salto de línea.", "Se separa en dos filas."],
    ["Salida no marcada (script)", "Entrada válida y salida vacía.", "Se completa la salida esperada con nota; la fila no se elimina."],
    ["Fila auxiliar inválida (script)", "Tiene descanso, le falta entrada, salida o turno y HW < 0.50.", "Se elimina."],
    ["Feriado (script)", "Fecha en la lista de feriados fijos.", "DayOff = «yes»."],
    ["Horas sin turno (prerrevisión)", "O > 80 (ocurre cuando falta el fin de turno).", "O = «Horas extras»; nota con las horas; Change = «a»."],
    ["Marcación duplicada (prerrevisión)", "Indicador de duplicado y 7.5 < HW < 10.5.", "Nota con horas laboradas y horas extra; Change = «a»."],
    ["Fin de semana (prerrevisión, solo supervisores)", "Sábado o domingo.", "Igual que horas sin turno."],
    ["Descanso no registrado", "Falta el inicio o el fin del descanso.", "Descanso de 12:30 a 1:00 p. m."],
    ["Descanso extendido", "BHT > 1.", "Tarjeta al supervisor: correcto o no correcto; si no lo es, descanso estándar."],
    ["Posibles horas extra", "HW − BHT ≥ 9 y Change ≠ «a».", "Tarjetas al colaborador (sí/no y cantidad) con verificación de coherencia; escalamiento al supervisor; nota con las horas extra."],
    ["Ausencia de marcación", "HW − BHT < 9 sin entrada ni salida.", "Feriado: «Día Libre»; si no, el supervisor indica vacaciones, capacitación, día libre u otro motivo."],
    ["Trabajo en feriado", "HW − BHT < 9, con marcación y feriado.", "O = «Horas extras»; nota con las horas."],
    ["Jornada incompleta", "HW − BHT < 7.5 y Change ≠ «a».", "Tarjetas por horas de licencia o capacitación; si no aplican, el supervisor decide la salida."],
    ["Revisado", "La fila terminó la revisión sin error.", "Legend = «Revisado»."],
], "Elaboración propia con base en la definición de los flujos y el código de los scripts."))
a(("p", "La regla de horas extra incluye una verificación de coherencia: si la cantidad de horas extra informada supera por más de media hora a las horas trabajadas descontados el descanso y la jornada de ocho horas, se pide una corrección y, si persiste la incoherencia, el supervisor decide si se conservan las horas indicadas. Las tarjetas al colaborador vencen a la hora; mientras tanto, un bucle paralelo de espera envía al supervisor un aviso a los quince minutos si no hay respuesta, y al vencer el plazo la misma consulta pasa al supervisor."))

# ------------------------------------------------------------------ 3.6 TARJETAS
a(("h2", "3.6 Interacción mediante Microsoft Teams"))
a(("p", "Las consultas se envían con la acción «Publicar una tarjeta adaptable y esperar una respuesta» del conector de Microsoft Teams {cite:MS_Teams,MS_Adaptive}, como chat del bot de flujos con cada persona. Cada flujo contiene diecisiete tarjetas con espera de respuesta, una tarjeta final con el enlace al reporte y ocho mensajes informativos. La Tabla {tab+1} presenta las principales."))
a(("tabla", "Tarjetas adaptables de la revisión de marcaciones", [2600, 1700, 4340], ["Situación", "Destinatario", "Consulta y respuestas"], [
    ["Descanso extendido", "Supervisor", "Confirmar si el descanso es correcto: «Esto es correcto» o «Esto no es correcto»."],
    ["Nueve horas o más", "Colaborador (1 h)", "¿Trabajó horas extra? Sí o No; si responde Sí, cuántas."],
    ["Sin respuesta sobre horas extra", "Supervisor", "La misma consulta en tercera persona."],
    ["Horas extra incoherentes", "Colaborador y supervisor", "Corregir la cantidad; el supervisor decide «Dejar las horas que indicó» o «No guardar las horas indicadas»."],
    ["Ausencia de marcación", "Supervisor", "Motivo: vacaciones, capacitación, día libre u otro, con descripción."],
    ["Jornada incompleta", "Colaborador (1 h)", "¿Tenía horas de licencia (LCS)? ¿Cuántas? ¿Tenía horas de capacitación?"],
    ["Jornada incompleta sin justificación", "Supervisor", "«Usar hora de salida por defecto» o «Lo corregiré manualmente»."],
    ["Inicio y fin del procesamiento", "Supervisor", "Aviso de inicio y tarjeta final con el botón «Enlace directo» al reporte."],
], "Elaboración propia con base en la definición de los flujos."))

# ------------------------------------------------------------------ 3.7 ERRORES
a(("h2", "3.7 Manejo de errores y reintentos"))
a(("tabla", "Mecanismos de tolerancia a fallas de la solución de marcaciones", [2600, 2600, 3440], ["Mecanismo", "Dónde", "Parámetros"], [
    ["Política de reintento exponencial", "17 acciones de actualización del reporte por flujo (18 en supervisores)", "6 reintentos, de 30 segundos a 5 minutos."],
    ["Reintento diferido", "Cada actualización del reporte", "Si falla o vence, espera 15 minutos y ejecuta una copia de la acción; cubre los errores 400 de libro no disponible, que la política de reintento no repite."],
    ["Reintento del estado final", "Cambio del estado del archivo a «Finalizado»", "90 reintentos cada minuto, dentro de un bucle de hasta 24 horas."],
    ["Recordatorio y escalamiento", "Tarjetas al colaborador", "Aviso al supervisor a los 15 minutos; consulta al supervisor al vencer la hora."],
    ["Continuidad", "Paso de la prerrevisión a la revisión", "La revisión continúa aunque la prerrevisión falle en alguna fila (desde el 23/11)."],
    ["Filtro de filas con fecha", "Revisión fila por fila", "Solo se revisan las filas con fecha (desde el 23/11)."],
    ["Valores vacíos", "Expresiones numéricas", "Un vacío se trata como cero antes de convertirlo a número (desde el 23/11)."],
    ["Ruta de error", "Falla de la revisión", "Se ejecutan los scripts de cierre y se avisa al supervisor."],
], "Elaboración propia con base en la definición de los flujos."))
a(("tabla", "Fallas detectadas y correcciones en la solución de marcaciones", [1500, 2200, 2600, 2340], ["Fecha", "Flujo", "Síntoma y causa", "Corrección"], [
    ["12/10/2026", "INIE-DM", "Error 400 «Graph API is unable to open the workbook» en una actualización; libro bloqueado temporalmente.", "14/10: reintentos exponenciales y diferidos en los 16 flujos."],
    ["Desde 05/10/2026", "INIC-AR, INIE-SM", "Falla en cada ejecución; valor nulo de la próxima fecha sin control.", "23/11: condición de inicio estricta; reactivados; 10 de 10 ejecuciones correctas cada uno desde el 24/11."],
    ["09/11/2026", "INIE-SUPERVISORES", "Conversión a entero de una fecha vacía.", "23/11: sin fecha no es fin de semana; revisión solo de filas con fecha."],
    ["09/11/2026", "INIC-IH", "Conversión a número de un texto vacío.", "23/11: vacío igual a cero."],
    ["26/11/2026", "INI-PY (afecta a todos)", "Se eliminó del reporte una jornada con descanso y sin salida.", "02/12: el script completa la salida y nunca elimina esa fila."],
    ["30/11/2026", "INIC-IH", "Falla en la regla de horas extra; se ejecutó la ruta de error.", "Pendiente; la expresión de la regla no tiene la protección de vacíos."],
], "Elaboración propia con base en el historial de ejecuciones y las definiciones."))
a(("p", "El diagnóstico se apoyó en la consulta de las entradas y salidas de cada acción, incluidas las de cada iteración de los bucles, mediante la API de administración de flujos {cite:MS_FlowREST}, porque el historial estándar muestra solo la última iteración de un bucle."))

# ------------------------------------------------------------------ 3.8 APLICACIÓN
a(("h2", "3.8 Aplicación Documentos de Marcaciones"))
a(("p", "La aplicación de lienzo, en formato de tableta de 1911 × 939 píxeles, usa como orígenes de datos la biblioteca de reportes, las listas de usuarios y de configuración, el conector Office 365 Users y los flujos de reporte bajo demanda, de reporte de horas y de obtención del identificador del usuario. Al iniciar, expande las secciones de cada usuario en una colección y determina las secciones del usuario actual y si tiene el rol de administrador. La Tabla {tab+1} describe sus pantallas."))
a(("tabla", "Pantallas de la aplicación Documentos de Marcaciones", [1600, 900, 6140], ["Pantalla", "Controles", "Función y lógica principal"], [
    ["Reportes", "94", "Lista los reportes de marcaciones de las secciones del usuario (todas para el administrador), con filtros por sección y fecha; abre el archivo, elimina registros y genera un reporte bajo demanda con el flujo v4, validando que la fecha inicial no sea posterior a la final."],
    ["ReportesAuto", "56", "Programa los reportes automáticos: registra en la lista de configuración el supervisor, la sección, la recurrencia y la próxima fecha, y muestra una vista previa del período que se procesará."],
    ["SIA", "111", "Lista, genera y programa los reportes de horas registradas por proyecto para una o varias secciones."],
    ["Admin", "60", "Alta, edición y baja de usuarios, con sus secciones y el rol de administrador; solo visible para administradores."],
], "Elaboración propia con base en el código de la aplicación."))
a(("codigo", """// Reportes.Table2.Items (fragmento): reportes visibles según las secciones del usuario y los filtros
Filter('Prueba Marcaciones',
    (varSecN = "Admin" && tipoArchivo = "xlsx" || seccion2 = varSecN && tipoArchivo = "xlsx" ...) &&
    (IsBlank(Dropdown1.Selected.Value) || Dropdown1.Selected.Value = seccion2) &&
    (IsBlank(DatePicker1.SelectedDate) ||
        DatePicker1.SelectedDate >= 'Fecha de Inicio' && DatePicker1.SelectedDate <= 'Fecha Final'))"""))

# ------------------------------------------------------------------ 3.9 APOYO
a(("h2", "3.9 Flujos de apoyo y reporte diario"))
a(("tabla", "Flujos de apoyo de la solución de marcaciones", [2900, 2200, 3540], ["Flujo", "Disparador", "Función"], [
    ["CorrectExcel+Message INIE-DM v4 HTTP", "Desde la aplicación", "Reporte de marcaciones bajo demanda para la sección y el período indicados, con la misma lógica de revisión."],
    ["GetEmployeeID", "Desde la aplicación", "Obtiene el identificador del usuario desde su perfil."],
    ["FlujoReporteSIA", "Desde la aplicación", "Reporte de horas por proyecto: consulta el modelo de Power BI {cite:MS_PowerBI} y genera el Excel en la biblioteca."],
    ["FlujoReporteSIA-AUTO", "Diario, 6:50", "Reportes de horas programados según la lista de configuración."],
    ["Get_Teams_TimeCards_INI-PY", "Martes a sábado, 7:00", "Correo con la tabla HTML de las marcaciones del día anterior de una sección: colaborador, entrada, salida, inicio y fin de los descansos y notas."],
], "Elaboración propia con base en el inventario de flujos."))
a(("p", "El correo diario consulta directamente las marcaciones del día anterior, sin Excel ni scripts, por lo que constituye una fuente independiente para validar los reportes de la revisión automática. Este flujo falla cuando un descanso queda sin hora de fin, porque la expresión que da formato a la hora de fin no admite el valor nulo; por decisión del responsable de la solución se mantuvo sin cambios."))

# ------------------------------------------------------------------ 3.10 PRUEBAS
a(("h2", "3.10 Pruebas de validación de diciembre de 2026"))
a(("p", "Para validar la integridad de los reportes se compararon tres semanas de la sección INI-PY en cuatro niveles: la respuesta de Microsoft Graph, el análisis JSON, las filas del Excel y el correo diario. La Tabla {tab+1} resume los resultados."))
a(("tabla", "Resultados de la validación de tres semanas de INI-PY", [2300, 1500, 1300, 1500, 2040], ["Semana", "Marcaciones (Graph)", "Turnos", "Filas en Excel", "Observación"], [
    ["9–15/11/2026", "82", "76", "82", "Coinciden."],
    ["16–22/11/2026", "106", "95", "106", "Coinciden; dos salidas vacías conservadas."],
    ["23–29/11/2026", "84", "110", "83", "Una jornada con descanso y sin salida eliminada por la regla anterior."],
], "Elaboración propia con base en el historial de ejecuciones."))
a(("bullets", [
    "**Flujo diario frente a revisión automática:** en todos los días con ejecución diaria, ambos recibieron exactamente las mismas marcaciones; dieciséis salidas aparecieron después de la consulta diaria y ocho de ellas quedaron en un día posterior a la entrada.",
    "**Correo diario frente a Excel, registro por registro:** 202 filas idénticas; las diferencias se explican por notas escritas por las reglas, salidas marcadas después del correo, segundos descansos que el reporte no conserva, días sin correo (fines de semana y un día con falla del flujo diario) y la jornada eliminada por la regla anterior.",
    "**Prueba del script corregido:** 84 filas frente a 83 en producción, con la jornada recuperada completada a las 4:30 p. m. (fin de su turno) y 8.85 horas trabajadas.",
]))

# ------------------------------------------------------------------ 3.11 MÉTRICAS
a(("h2", "3.11 Métricas de operación"))
a(("tabla", "Indicadores de operación de la solución de marcaciones", [4300, 2400, 1940], ["Indicador", "Valor", "Período"], [
    ["Ejecuciones de los flujos de sección", "525 (456 correctas)", "16/09–23/10/2026"],
    ["Ejecuciones del flujo de supervisores", "36 (33 correctas)", "18/09–23/10/2026"],
    ["Fallidas en 13 flujos de sección y el de supervisores", "5 de 508 (1.0 %)", "16/09–23/10/2026"],
    ["Mediana de duración de la verificación diaria", "0.7 minutos", "16/09–23/10/2026"],
    ["Ejecuciones tras la corrección del 23/11", "174: 164 correctas, 1 fallida, 9 en espera", "23/11–03/12/2026"],
    ["Reportes de horas por proyecto", "34 ejecuciones, 29 correctas (85.3 %)", "21/09–23/10/2026"],
    ["Archivos de reporte en la biblioteca", "291 (105 de marcaciones, 182 de horas, 4 sin tipo)", "16/06–23/10/2026"],
    ["Configuraciones de reporte automático", "7 (5 semanales)", "23/10/2026"],
    ["Usuarios con rol en la aplicación", "22 registros; aplicación compartida con 18 usuarios", "23/10/2026"],
], "Elaboración propia con base en Power Automate, Power Apps y SharePoint."))

# ------------------------------------------------------------------ 3.12 LIMITACIONES
a(("h2", "3.12 Limitaciones conocidas y mejoras sugeridas"))
a(("bullets", [
    "**Segundo descanso:** el script de fórmulas lo separa en otra fila y la depuración la elimina; el reporte conserva solo el primer descanso. Se sugiere sumar todos los descansos en la fila principal.",
    "**Salidas en otro día:** una salida marcada a la mañana siguiente produce jornadas de más de 24 horas que se anotan como horas extra; se sugiere tratar como no marcada una salida que ocurra más de 16 horas después de la entrada.",
    "**Notas reemplazadas:** algunas reglas escriben la columna de notas completa y pueden reemplazar una nota de Teams o la de la salida completada; se sugiere agregar en lugar de reemplazar.",
    "**Filas sin turno publicado:** sus horas se clasifican como horas extra; depende de que los supervisores publiquen los turnos.",
    "**Sección INIO-CE:** su condición de inicio compara una variable aún sin valor y nunca procesa; la corrección queda a decisión del responsable.",
    "**Ejecuciones abiertas:** las tarjetas al supervisor no tienen tiempo límite; se sugiere configurarlo.",
    "**Aviso de error:** no incluye el identificador de la fila y, en esa ruta, el estado del archivo no pasa a «Finalizado».",
    "**Expresiones sin protección de vacíos:** algunas reglas aún convierten a número sin tratar el vacío; es la causa probable de la falla del 30 de noviembre.",
    "**Feriados fijos:** el script considera cinco fechas fijas; se sugiere una lista configurable de feriados.",
    "**Fechas en UTC:** los filtros de Graph usan los límites del día en UTC; afecta los bordes del día en jornadas nocturnas y fines de semana.",
    "**Sin paginación:** las consultas a Graph y las lecturas de la tabla no siguen la paginación; no se ha presentado el caso, pero debe preverse si crecen los equipos.",
    "**Credenciales:** la autenticación de Graph está definida dentro de cada acción HTTP; se recomienda centralizarla en un almacén de secretos y usar cuentas de servicio.",
    "**Restos de prueba:** una espera de diez minutos y el texto «Prueba de nueva funcionalidad» en el aviso de inicio.",
]))
