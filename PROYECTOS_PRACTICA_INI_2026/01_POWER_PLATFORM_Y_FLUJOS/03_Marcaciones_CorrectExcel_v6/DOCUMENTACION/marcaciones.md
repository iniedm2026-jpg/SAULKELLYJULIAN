# Inventario técnico — Solución «Revisión y edición de marcaciones de los colaboradores»

**Versión documentada:** estado final al **03/12/2026** (fecha de corte de este inventario).
**Plataforma:** Power Apps (lienzo) + Power Automate (entorno de producción IN_Prod) + Excel Online con Office Scripts + SharePoint Online + Microsoft Graph (Shifts/TimeCards) + Microsoft Teams (Flow bot) + conector Mail.
**Método:** lectura de definiciones locales (JSON de flujos, YAML de la app, código TypeScript de los Office Scripts), análisis locales ya realizados y consultas de **solo lectura** a Power Automate el 03/12/2026 (`pa_list_flows`, `pa_list_runs`, `pa_get_run`, `pa_get_flow`). No se modificó ningún flujo, lista, biblioteca ni libro.

**Reglas de redacción aplicadas**
- Solo hechos verificados en las fuentes citadas entre corchetes (códigos en §12). Donde no hay fuente: «no consta».
- Lo que se deduce de leer una definición (y no se observó en una ejecución) se marca como **(deducción de la definición)**.
- En §1–§11 no hay nombres de personas, correos, GUID ni URLs internas; se usan roles. Lo interno está en la sección final «Datos internos (no publicar)».
- Horas: «hora local» = Panamá (zona `SA Pacific Standard Time`, UTC−5). Las marcas `…Z` son UTC.

---

## 1. Propósito, usuarios/roles y secciones cubiertas

### 1.1 Propósito

La solución automatiza la revisión periódica de las marcaciones (entrada, descanso y salida) que los colaboradores registran en el reloj de **Turnos (Shifts) de Microsoft Teams**. Para cada sección:

1. Un flujo diario determina, según la configuración del supervisor (recurrencia y próxima fecha), si corresponde procesar un período [MOD].
2. Si corresponde, obtiene por **Microsoft Graph** las *timeCards* (marcaciones) y los *shifts* (turnos publicados) del equipo de Teams de la sección [MOD].
3. Crea el reporte Excel del período a partir de una plantilla, en una biblioteca de SharePoint organizada por año, semana y sección [MOD].
4. Ejecuta una cadena de **Office Scripts** que crean la tabla, calculan horas, separan marcaciones múltiples, completan salidas no marcadas, marcan feriados y asignan identificadores [MOD][SAL].
5. Evalúa cada fila con reglas (horas extra, jornada corta, descansos, ausencias, feriados) y, cuando una regla lo requiere, consulta al **colaborador** y/o al **supervisor** con tarjetas adaptables de Teams, escribe la corrección y una nota en el Excel y marca la fila como «Revisado» [MOD].
6. Avisa al supervisor el inicio y el fin del procesamiento (con enlace al archivo) [MOD].

Complementos: la aplicación **«Documentos de Marcaciones»** (consulta, generación bajo demanda y programación de reportes; reportes de horas «SIA»; administración de usuarios y secciones) [MSAPP], y el flujo diario **«Get_Teams_TimeCards_INI-PY»**, que envía por correo una tabla HTML con las marcaciones del día anterior de una sección [TC].

Alcance funcional declarado en el informe de avance: la solución consulta registros y genera reportes revisados; **no modifica los registros de origen** en Teams ni sustituye sistemas institucionales de personal [CONT].

### 1.2 Usuarios y roles

| Rol | Cómo se identifica en la solución | Qué hace / recibe | Fuente |
|---|---|---|---|
| **Colaborador** | Persona con *timeCards* en el equipo de Teams de la sección. Su dirección se arma a partir del nombre visible del perfil: `concat(split(Employee Name,' -')[0], '@<dominio institucional>')` (el nombre visible tiene el formato «usuario - Nombre Apellido»). | Marca en el reloj de Teams. Recibe tarjetas adaptables del *Flow bot* (horas extra, horas LCS, capacitación, corrección de horas). No consta que use la app. | [MOD] (Compose_1, Compose6, Compose_1_1), [SAL] (resultado_prueba_excel.json, formato del nombre) |
| **Supervisor de sección** | Persona registrada en la columna *Supervisor* de la lista **SupervisoresMarcaciones** para la sección (el flujo toma 1 registro: `$top=1`). En la app, además, registrado en **Supervisores-marcaciones** con sus secciones. | Recibe: aviso de inicio, avisos de «no ha respondido», tarjetas de escalamiento y decisión, tarjeta final con enlace, y aviso de error. En la app: ve los reportes de sus secciones, programa reportes automáticos y de horas. | [MOD] (varEmailSup), [MSAPP] |
| **Administrador** | Usuario cuya columna *Sección* (multivalor) en **Supervisores-marcaciones** incluye el valor `Admin` → variable `varAuth`. | Ve los reportes de todas las secciones; único rol que ve el ícono de la pantalla **Admin** (alta, edición y baja de usuarios, secciones y roles). | [MSAPP] (Reportes.OnVisible, Icon7.Visible = varAuth, filtros con `varSecN = "Admin"`) |
| **«Administrador de sección»** | No consta en la app un rol distinto del supervisor y del administrador global. La programación por sección (ReportesAuto/SIA) la hace cualquier usuario con esa sección asignada. | — | [MSAPP] |
| **Destinatario del correo diario INI-PY** | Dirección fija en el flujo Get_Teams_TimeCards_INI-PY (rol: supervisión de INI-PY). | Recibe el correo «Marcaciones INI-PY - <fecha>». | [TC] |

### 1.3 Secciones cubiertas (16 flujos «CorrectExcel+Message v6 HTTP AUTO <sección>»)

Todas las ejecuciones listadas: 23/11/2026–03/12/2026 (consulta `pa_list_runs`, top 11, 03/12/2026) [PAR]. «Config. al 23/10» = registro de la sección en SupervisoresMarcaciones según la foto de la lista del 23/10/2026 [MLI]; la lista pudo cambiar después (no consta).

| Sección | Hora diaria (local) | Estado 03/12 | Última modificación (UTC) | Config. al 23/10 (Recurrencia) | Ejecuciones 23/11–03/12 | Observaciones |
|---|---|---|---|---|---|---|
| INI-CA | 7:01 | Started | 23/11/2026 13:15:46 | sin registro | 11: 11 correctas | — |
| INI-PY | 7:00 | Started | 23/11/2026 13:15:57 | Semanal | 11: 9 correctas, 2 en curso (lunes 23/11 y 30/11) | Sección del análisis de diciembre (§9) |
| INIC-AR | 7:01 | Started | 23/11/2026 13:18:36 | registro con Recurrencia vacía | 10 (24/11–03/12): 10 correctas | Suspendida ~31/10 por fallo diario; reactivada el 23/11 [MEM1] |
| INIC-IC | 7:05 | Started | 23/11/2026 13:16:18 | sin registro | 11: 11 correctas | — |
| INIC-IE | 7:01 | Started | 23/11/2026 13:16:27 | sin registro | 11: 11 correctas | — |
| INIC-IH | 7:05 | Started | 23/11/2026 13:16:38 | Semanal | 11: 9 correctas, 1 fallida (30/11), 1 en curso (23/11) | Fallo del 30/11 en la regla Wrkd-Break (§8) |
| INIE-DM | 7:00 | Started | 23/11/2026 13:16:49 | Semanal | 11: 9 correctas, 2 en curso (23/11, 30/11) | Definición viva verificada igual a la preparada el 23/11 [VIVO] |
| INIE-EE | 7:00 | Started | 23/11/2026 13:16:58 | Semanal | 11: 9 correctas, 2 en curso (23/11, 30/11) | — |
| INIE-SM | 7:00 | Started | 23/11/2026 13:18:30 | sin registro | 10 (24/11–03/12): 10 correctas | Suspendida ~31/10 (última fallida 31/10); reactivada el 23/11 [MEM1][PAR] |
| INIE-SUPERVISORES | 7:00 | Started | 23/11/2026 13:15:04 | Semanal | 11: 9 correctas, 2 en curso (23/11, 30/11) | Grupo de supervisores; regla adicional de fin de semana (§5.2) |
| INIG-GE | 7:01 | Started | 23/11/2026 13:17:19 | sin registro | 11: 11 correctas | — |
| INIG-IG | 7:01 | Started | 23/11/2026 13:17:28 | sin registro | 11: 11 correctas | — |
| INIG-LS | 7:10 | Started | 23/11/2026 13:17:38 | sin registro | 11: 11 correctas | — |
| INIO-CE | 7:05 | Started | 23/11/2026 13:17:49 | registro con Recurrencia vacía | 11: 11 correctas | **Nunca procesa** por su condición de inicio (§8, §11) |
| INIO-ES | 7:01 | Started | 23/11/2026 13:17:59 | sin registro | 11: 11 correctas | — |
| INIT-HI | 7:10 | Started | 23/11/2026 13:18:10 | sin registro | 11: 11 correctas | — |

Fuentes: hora [MOD] (disparador `Recurrence`), estado y modificación [PAL], ejecuciones [PAR].

Notas:
- «Sin registro» implica que `Get_items` devuelve 0 elementos y el flujo termina sin procesar (Condition_5) **(deducción de la definición)**.
- Las ejecuciones «en curso» (Running) el 03/12 son, en todos los casos, las del **lunes** de secciones con recurrencia semanal; las tarjetas de escalamiento al supervisor no tienen tiempo límite configurado (§5.1.10), lo que es consistente con que esas ejecuciones permanezcan abiertas **(deducción)**.
- El informe de avance usa el término «quince secciones de la División de Ingeniería y el grupo de supervisores» [CONT].

---

## 2. Versión final: fechas y cronología

### 2.1 Componentes y fechas de la versión final

| Componente | Tipo | Creación | Última modificación / publicación | Estado | Fuente |
|---|---|---|---|---|---|
| 16 × «CorrectExcel+Message v6 HTTP AUTO <sección>» | Flujos programados | Disparador con `startTime` 29/07/2026; versiones originales modificadas 29–30/07/2026 (12 flujos), 19/08/2026 (INIO-CE, INIO-ES), 05/10/2026 (INIC-AR, INIE-SM), 12/10/2026 (INIE-SUPERVISORES) | **23/11/2026 13:15–13:18 UTC** (corrección C1–C5) | Started (16) | [ORIG10], [PAL] |
| Office Script «DayOff+ID+Change+ErrorMarcaciones» | Script compartido por los 16 flujos | no consta | **02/12/2026** (completa salidas no marcadas; mismo archivo e id) | En uso | [MEM1], [SAL] |
| Office Script «Fórmulas» | Script compartido | no consta | no consta (copia leída el 02/12/2026, sin cambios) | En uso | [SAL] |
| Office Scripts Script7, Idioma, Idcolumn, DíasLibres, Duplicados, DuplicadosSupervisores, Separador, Excepciones, Excepciones2 | Scripts compartidos | no consta | no consta | En uso (referenciados por los 16 flujos) | [MOD] |
| Plantilla `marcacionesTemplate.xlsx` | Libro Excel en la biblioteca de documentos del sitio (carpeta *Templates*) | no consta | no consta | En uso | [MOD] |
| «Get_Teams_TimeCards_INI-PY» | Flujo programado (mar–sáb 7:00) | 10/06/2026 | 10/06/2026 19:22:49 UTC | Started | [FM], [PAL] |
| App «Documentos de Marcaciones» | Aplicación de lienzo | 16/06/2026 | 12/10/2026 12:19 UTC (versión de app 2026-09-28T14:18:22Z) | Compartida con 18 usuarios (al 23/10) | [APPJ]. **No se pudo verificar si cambió después del 23/10** (la consulta de la app el 03/12 no fue autorizada). |
| «CorrectExcel+Message INIE-DM v4 HTTP» | Flujo instantáneo desde la app (reporte bajo demanda) | 10/06/2026 | 24/08/2026 | Started | [FM], [PAL] |
| «GetEmployeeID - <autor>» (nombre completo en Datos internos) | Flujo instantáneo desde la app | 17/11/2025 | 30/07/2026 | Started | [FM], [PAL] |
| «FlujoReporteSIA» / «FlujoReporteSIA-AUTO» | Reporte de horas (bajo demanda / diario 6:50) | 21/07/2026 / 22/07/2026 | 14/09/2026 / 14/09/2026 | Started | [FM], [PAL] |
| Lista SupervisoresMarcaciones | Lista SharePoint | 20/07/2026 | último elemento modificado 23/10/2026 (foto) | 7 elementos (23/10) | [MLI] |
| Lista Supervisores-marcaciones | Lista SharePoint | 23/06/2026 | 23/10/2026 (foto) | 22 elementos (23/10) | [MLI] |
| Biblioteca «Prueba Marcaciones» | Biblioteca de documentos | 16/06/2026 | 23/10/2026 (foto) | 3 132 elementos: 2 841 carpetas y 291 archivos (23/10) | [MLI] |
| Lista Shifts Colaboradores | Lista SharePoint | 26/06/2026 | 20/10/2026 (foto) | 115 elementos (23/10) | [MLI] |

### 2.2 Historial de cambios (desde el inicio documentado hasta el 02/12/2026)

| Fecha | Cambio | Fuente |
|---|---|---|
| 25/09/2025 | Última modificación del flujo inicial «CorrectExcel+Message» (hoy detenido). | [PAL] |
| 11/05/2026 | Versión v3 «Revisión por archivo»: «CorrectExcel+Message INIE-DM v3» (creado y modificado el 11/05/2026) se dispara al crear un archivo en una carpeta de OneDrive, aplica cálculos en Excel e interactúa por Teams. Variantes v3 de INIE-EE (10/06/2026) e INIE-SM (09/06/2026). | [CONT], [PAL] |
| 09–15/06/2026 | Prototipos de consulta HTTP a Graph: «Prueba obtener información mediante HTTP request» y «Flujo prueba a modificar para los HTTP request» (09/06), «CorrectExcel+Message Prueba Outputs HTTP» (15/06). | [PAL] |
| 10/06/2026 | Se crean «CorrectExcel+Message INIE-DM v4 HTTP» (consulta directa a Shifts/TimeCards por Graph, iniciada desde la app), «HTTP request» y «Get_Teams_TimeCards_INI-PY». | [FM] |
| 16/06/2026 | Se crean la app «Documentos de Marcaciones» y la biblioteca «Prueba Marcaciones»; «CorrectExcel+Message INIE-SUPERVISORES v4» (última modificación). | [APPJ], [MLI], [PAL] |
| 23–26/06/2026 | Se crean las listas Supervisores-marcaciones (23/06) y Shifts Colaboradores (26/06). | [MLI] |
| 22/06/2026 | Revisión automática semanal: se crea «CorrectExcel+Message v1 HTTP AUTOMÁTICO» (lunes 7:00, inicio 29/06/2026; hoy detenido, última modificación 03/08/2026). | [CONT], [FM], [PAL] |
| 20/07/2026 | Se crea la lista SupervisoresMarcaciones (recurrencia y próxima fecha por sección). | [MLI] |
| 21–22/07/2026 | Reporte de horas por proyecto (SIA): FlujoReporteSIA y FlujoReporteSIA-AUTO. | [FM] |
| 29–30/07/2026 | **Versión v6**: un flujo por sección + uno para supervisores, diario, con período según la recurrencia configurada (fechas de los originales). | [ORIG10], [CONT] |
| 19/08/2026 | Modificación de INIO-CE e INIO-ES (originales). | [ORIG10] |
| 05/10/2026 | Modificación de INIC-AR e INIE-SM; desde entonces ambos fallan en cada ejecución. | [ORIG10], [CONT] |
| 12/10/2026 | Modificación de INIE-SUPERVISORES (original). Falla INIE-DM: `Update_a_row_1_2` (iteración 19) responde 400 «Graph API is unable to open the workbook.». App: última modificación. | [ORIG10], [MEM1], [APPJ] |
| **14/10/2026** | **Reintentos**: en las 17 acciones `Update_a_row*` (18 en INIE-SUPERVISORES) de los 16 flujos v6 se agrega `retryPolicy` exponencial (6 reintentos, 30 s–5 min) y, además, una rama `Delay_15min_<acción>` (si la acción termina *Failed/TimedOut*) + `<acción>_Reintento` (copia). Se ajustan los dependientes (`Delay_8`, `Append_to_array_variable_1`). Publicado primero en INIE-DM (14:09 y 14:13 UTC) y replicado ese día en los otros 15. | [MEM1], [REI], [ORIG10] |
| ~31/10/2026 | INIE-SM e INIC-AR quedan suspendidos por fallo diario. | [MEM1], [PAR] |
| 09/11/2026 | Fallos puntuales: INIE-SUPERVISORES en `Condition_DayOfWeek0or6` (`int()` de una fecha vacía) e INIC-IH en `MuchasHoras` (`float()` de texto vacío). | [MEM1] |
| 10/11/2026 | Falla Get_Teams_TimeCards_INI-PY en `Select_End` (descanso sin fin). | [MEM1] |
| **23/11/2026** | **Corrección C1–C5** en los 16 flujos v6 (detalle en §8): C1 condición de inicio exige correo de supervisor y ProximaMarcacion; C2 vacíos = 0 antes de `float()`; C3 (SUPERVISORES) día de la semana sin fecha = no fin de semana; C4 `Delay_7` corre aunque el bucle previo falle; C5 nueva consulta `Filtrar_filas_con_fecha` y la revisión recorre solo filas con fecha. Reactivación de INIE-SM e INIC-AR. Respaldos previos a la publicación de los 16 flujos. INIO-CE se deja igual (pendiente de decisión). | [COR], [MEM1], [PAL] |
| 30/11/2026 | Falla INIC-IH en `Wrkd-Break` (revisión interactiva); se ejecuta la rama de error. | [PAR], [PGR] |
| 01–02/12/2026 | Análisis de INI-PY: 3 semanas (09–29/11), comparación flujo diario vs AUTO y correo vs Excel. | [DIC] |
| **02/12/2026** | **Office Script DayOff+ID+Change+ErrorMarcaciones**: deja de eliminar la fila con descanso y sin salida; completa *Clock Out Time* (fin de turno / hora de entrada / duración habitual) y deja nota en *Notes*. Probado en Excel Online con 84 filas reales y publicado sobre el mismo archivo (mismo id). Respaldo del original y de Fórmulas. | [SAL], [MEM1] |
| 03/12/2026 | Falla Get_Teams_TimeCards_INI-PY en `Select_End` (misma causa del 10/11); no se corrige por decisión del usuario («Get_Teams_TimeCards_INI-PY no se toca nunca»). | [PGR], [MEM1] |

---

## 3. Arquitectura y flujo de datos

### 3.1 Diagrama textual

```
                    ┌──────────────────────────────────────────────────────────┐
  Colaborador ──►   │ Microsoft Teams · Turnos (Shifts)                         │
  marca en reloj    │  shifts (turnos publicados) · timeCards (marcaciones)     │
                    └───────────────▲──────────────────────────────────────────┘
                                    │ GET Graph v1.0 (OAuth cliente-credencial)
┌──────────────────────────┐        │ /teams/{equipo}/schedule/timeCards?$filter=clockInEvent/dateTime ...
│ SharePoint               │        │ /teams/{equipo}/schedule/shifts?$filter=sharedShift/startDateTime ...
│  SupervisoresMarcaciones ├─(1)──► ┌┴───────────────────────────────────────────────────────────┐
│  (supervisor, recurrencia│◄─(2)── │ Power Automate · 16 flujos «CorrectExcel+Message v6 HTTP    │
│   ProximaMarcacion)      │        │ AUTO <sección>» (diario 7:00–7:10)                          │
│                          │        │  A. ¿corresponde? → período [inicio, final]                │
│  Biblioteca              │◄─(3)── │  B. copia plantilla → /<año>/Semana_…/<sección>/Reporte…    │
│  «Prueba Marcaciones»    │        │  C. Scripts de preparación (crean AutoTable)               │
│  (Estado, fechas,        │        │  D. HTTP TimeCards + HTTP Shifts → Parse JSON              │
│   sección, enlace)       │        │  E. 1 fila por timeCard (Add a row)                        │
│  Plantilla .xlsx         │        │  F. Scripts Fórmulas → DayOff+ID+Change+ErrorMarcaciones   │
└──────────▲───────────────┘        │  G. pre-revisión (horas sin turno, duplicados, fin semana) │
           │                        │  H. revisión fila por fila (reglas + tarjetas)             │
           │ (6) consulta           │  I. Scripts Separador → Excepciones → Excepciones2         │
           │                        │  J. Estado «Finalizado» + tarjeta final con enlace         │
┌──────────┴───────────────┐        └───┬──────────────────────┬───────────────────▲─────────────┘
│ Power Apps               │            │ Excel Online (Graph)  │ Teams Flow bot    │ respuestas
│ «Documentos de           │            ▼ Run script / Patch    ▼ tarjetas/mensajes │
│  Marcaciones»            │     ┌──────────────────┐   ┌──────────────────────────┴──┐
│  Reportes · ReportesAuto │     │ Libro del período │   │ Colaborador / Supervisor     │
│  · SIA · Admin           │     │ tabla AutoTable   │   │ (chat con Flow bot)          │
│  (5) programa ──────────►│(2)  │ 29 columnas       │   └──────────────────────────────┘
│  (4) bajo demanda (v4)   │     └──────────────────┘
└──────────────────────────┘

Flujo aparte: Get_Teams_TimeCards_INI-PY (mar–sáb 7:00) → Graph timeCards del día anterior
             → tabla HTML → correo (conector Mail) a supervisión de INI-PY.
```

Fuentes: [MOD], [TC], [MSAPP].

### 3.2 Secuencia de datos (una ejecución que procesa)

1. **Disparo** diario (7:00–7:10 local) [MOD].
2. **Configuración**: `Get_items` lee de SupervisoresMarcaciones el registro con `Seccion eq '<sección>'` (`$top=1`). Si no hay registro, no hay correo de supervisor o `ProximaMarcacion` está vacía → no arranca (C1, 23/11) [MOD].
3. **Período**: según `Recurrencia` y `ProximaMarcacion` se fijan `varFechaInicio`/`varFechaFinal` y se actualiza `ProximaMarcacion` (§5.1.3) [MOD].
4. **Archivo**: `Get_file_content` de la plantilla → `Create_file` en `/Prueba Marcaciones/<año>/Semana_<lun MM-dd>_al_<dom MM-dd>/<sección>/Reporte_del_<inicio>_To_<final>_AUTO_<sección>.xlsx` → propiedades (sección, fechas, Estado «En proceso», enlace, `tipoArchivo`=xlsx) [MOD].
5. **Preparación** (espera 20 s): Script7 → Idioma → Idcolumn → DíasLibres → Duplicados (o DuplicadosSupervisores). Resultado observado: tabla `AutoTable` con 29 columnas y 1 fila vacía [DIC: Get_tables_2 / List_rows_present_in_a_table_2].
6. **Graph** (espera 20 s): `HTTP_TimeCards` y `HTTP_Shifts` → `Parse_JSON_TimeCards`, `Parse_JSON_Shifts`. Si no hay turnos en el período, se buscan turnos en ventanas anteriores (Do until) [MOD].
7. **Carga**: por cada timeCard, perfil de usuario (nombre visible) + turno del mismo usuario y día → `Add a row into a table` (AutoTable) [MOD].
8. **Cálculo**: Office Scripts Fórmulas (separa marcaciones múltiples, fórmulas) y DayOff+ID+Change+ErrorMarcaciones (completa salidas, elimina filas inválidas, feriados, Id, Change) [MOD][SAL].
9. **Aviso** al supervisor tras 10 min (`Delay_para_pruebas`) [MOD].
10. **Pre-revisión** concurrente (50): horas sin turno (`MuchasHoras`), duplicados (`DobleMarcación`), fin de semana (solo SUPERVISORES) [MOD].
11. **Revisión** secuencial de las filas con fecha (`Filtrar_filas_con_fecha`): reglas, tarjetas, escritura en Excel (`Update a row` por columna `Id`), `Legend = Revisado` [MOD].
12. **Cierre**: scripts Separador → Excepciones → Excepciones2; Estado «Finalizado» (con reintentos); tarjeta final al supervisor con «Enlace directo». Si la revisión falla: mismos scripts y mensaje de error al supervisor [MOD].
13. **Consulta**: la app lista los archivos de la biblioteca filtrados por las secciones del usuario y abre el enlace [MSAPP].

---

## 4. Aplicaciones Power Apps

### 4.1 «Documentos de Marcaciones» (aplicación de lienzo)

**Metadatos** [APPJ]: creada 16/06/2026; última modificación 12/10/2026; versión de app 2026-09-28T14:18:22Z; formato tableta 1911×939; compartida con 18 usuarios y 0 grupos; conectores: Logic flows, SharePoint, Office 365 Users, Excel Online (Business), Power BI; evaluación DLP «Compliant» (28/09/2026). Fuentes YAML extraídas del .msapp del 23/10/2026 [MSAPP]. **No consta** si hubo cambios después del 23/10 (no se pudo leer la app el 03/12).

**Orígenes de datos** [MSAPP: References/DataSources.json, RES]

| Origen | Tipo | Uso en la app |
|---|---|---|
| Prueba Marcaciones (y alias Prueba Marcaciones_1) | Biblioteca SharePoint | Galería/tabla de reportes (`tipoArchivo` = "xlsx" para marcaciones y "SIA" para horas), filtros y eliminación |
| Supervisores-marcaciones | Lista SharePoint | Usuarios, secciones y rol Admin (control de acceso) |
| SupervisoresMarcaciones | Lista SharePoint | Programación de reportes automáticos (marcaciones y SIA) |
| Shifts Colaboradores | Lista SharePoint | Conectada; sin referencias en las fórmulas de las pantallas documentadas |
| Office365Users | Conector | Búsqueda de personas (`SearchUser`, top 50) |
| CorrectExcel+MessageINIE-DMv4HTTP | Flujo | Generar reporte de marcaciones bajo demanda |
| FlujoReporteSIA | Flujo | Generar reporte de horas (SIA) bajo demanda |
| GetEmployeeID-<autor> | Flujo | Obtener el identificador del usuario al iniciar (`varIP`) |
| HTTPrequest, descargaarchivo | Flujos | Conectados; la llamada a HTTPrequest está comentada |

**App.OnStart** [MSAPP: App.pa.yaml]: `Refresh('Supervisores-marcaciones')`; expande cada registro por cada valor de *Sección* en `colExpandida {Secc, Email}`; agrupa en `colSecciones` (correos por sección concatenados con «;»); llena `colSeccionesUsuario` con las secciones del usuario actual (`Lower(Email) = Lower(User().Email)`); `Set(varIP, 'GetEmployeeID-<autor>'.Run(User().Email).ip)`.

**Pantallas** (orden del editor: Reportes, Admin, Ayuda, ReportesAuto, SIA, Screen1) [MSAPP: _EditorState]. Por instrucción previa del usuario, **Ayuda** (se eliminará) y **Screen1** (no navegable) no se documentan [MEM2].

| Pantalla | Controles | Función | Lógica Power Fx clave |
|---|---|---|---|
| **Reportes** (inicio) | 94 | Lista de reportes de marcaciones del usuario; filtros por sección y fecha; abrir archivo; eliminar registro; formulario para generar reporte bajo demanda; menú a ReportesAuto, SIA y manual (PDF); ícono a Admin solo si `varAuth`. | **OnVisible**: arma `colMisSecciones` (secciones del usuario), `colExpandida`, `varAuth = !IsBlank(LookUp(colExpandida, Secc = "Admin" && Lower(Email) = Lower(User().Email)))`. Un **Timer** carga `varSec1…varSec17` desde `Text1.Text = Concat(colMisSecciones, Value, ",")`. **Table2.Items**: `Filter('Prueba Marcaciones', (varSecN = "Admin" && tipoArchivo = "xlsx" … || seccion2 = varSecN && tipoArchivo = "xlsx" …) && (IsBlank(Dropdown1.Selected.Value) || Dropdown1.Selected.Value = seccion2) && (IsBlank(DatePicker1.SelectedDate) || DatePicker1.SelectedDate >= 'Fecha de Inicio' && DatePicker1.SelectedDate <= 'Fecha Final'))`. **Eliminar**: `RemoveIf('Prueba Marcaciones', ID = Table2.Selected.ID)`. **Abrir**: `Launch(Substitute(Substitute(<enlace>,"&#58;",":"),"amp;",""))`. **Generar** (Button2): valida campos y llama `'CorrectExcel+MessageINIE-DMv4HTTP'.Run(varGrupo, "En proceso", varFechaInicio, varFechaFin, User().Email)`; Icon1 valida que la fecha inicial no sea posterior a la final. |
| **ReportesAuto** | 56 | Programación de reportes automáticos de marcaciones por supervisor, sección y recurrencia. | **Gallery2_1.Items**: `Filter(SupervisoresMarcaciones, varSecN = "Admin" … || Seccion = varSecN …)`. **Guardar (Icon19_1)**: `Patch(SupervisoresMarcaciones, If(IsBlank(SupervisorShift), Defaults(...), SupervisorShift), {Supervisor: {Claims: "i:0#.f|membership|" & Lower(Mail), DisplayName, Email, …}, Seccion: Combobox1_1.Selected.Value, Recurrencia: {Value: DataCardValue15_1.Selected.Value}, ProximaMarcacion: DataCardValue16_1.SelectedDate})`. **Vista previa del período (Icon22_1)**: `varFechaInicio = Switch(recurrencia, "Diaria", próxima−1, "Semanal", próxima−7, "Bisemanal", próxima−4, "Quincenal", próxima−14)`; `varFechaFinal = próxima−1`. Recurrencias: `["Diaria","Semanal","Bisemanal","Quincenal"]`. Lista de secciones: 44 códigos fijos (incluye las 16 de los flujos, con «INIC-CA» en lugar de «INI-CA»). **Eliminar**: `Remove(SupervisoresMarcaciones, SupervisorShift)`. |
| **SIA** | 111 | Reportes de horas por proyecto: lista de reportes SIA, generación bajo demanda y programación por supervisor/sección. | **Gallery1.Items**: igual que Table2 con `tipoArchivo = "SIA"`. **Generar (Icon21)**: `FlujoReporteSIA.Run(Concat(secciones,Value,"_"), fechaI, fechaF, Label4.Text)`. **Programar (Icon19)**: `Patch(SupervisoresMarcaciones, …, {Supervisor, SeccionSIA, RecurrenciaSIA, ProximoSIA})`. Lista de secciones SIA: 18 códigos fijos. |
| **Admin** | 60 | Alta, edición y baja de usuarios con sus secciones (incluido el valor «Admin»). | **Gallery3.Items**: `Filter('Supervisores-marcaciones', IsBlank(varBusqueda) || StartsWith(Nombre.DisplayName, varBusqueda) || StartsWith(Nombre.Email, varBusqueda))`. Persona con `Office365Users.SearchUser`; correo por defecto `Coalesce(DataCardValue35.Selected.Mail, varRegistro.Nombre.Email, …)`; secciones `Choices([@'Supervisores-marcaciones'].Sección)`; guarda con `SubmitForm(Form4)` tras validar campos; baja con `Remove('Supervisores-marcaciones', Gallery3.Selected)`. |

### 4.2 «939-INIE-DM» (fuera del alcance de marcaciones)

App creada el 15/10/2026 (última modificación 16/10/2026; compartida con 4 usuarios) para el **Formulario 939 «Autorización de pago de diferenciales por trabajos peligrosos»** (pantallas Screen1 y scrSupervisor; listas BIT_Persona, F939_Formulario, F939_Linea, F939_Firma; flujos F939_Enviar_PDF y F939_Notificar_Supervisor). No usa las listas, la biblioteca ni los flujos de marcaciones [APP939], por lo que **no forma parte** de esta solución.

---

## 5. Flujos de Power Automate

### 5.1 Familia «CorrectExcel+Message v6 HTTP AUTO <sección>» (16 flujos)

La descripción usa como referencia **INIE-DM**; las diferencias por sección están en §5.2. La definición publicada el 23/11/2026 está en [MOD]; la de INIE-DM descargada el 03/12/2026 es idéntica (sin metadatos) [VIVO].

**Tamaño de la definición (INIE-DM)** [MOD]: 309 acciones: 64 *Set variable*, 44 *PatchItem* (17 `Update_a_row` + 17 `_Reintento` en Excel y 10 `Update_item` en SharePoint), 40 condiciones, 31 esperas, 23 *Initialize variable*, 17 tarjetas «Post adaptive card and wait for a response», 16 *Run script*, 13 *Compose*, 8 *Do until*, 8 mensajes de Teams, 5 *Apply to each*, 4 *Get items*, 4 *Select*, 4 *Join*, 3 *Parse JSON*, 3 *HTTP*, 3 *Query* (filtros), 3 *Get tables*, 3 *Update file properties*, 2 *Get user profile (V2)*, 2 *Add a row into a table*, 2 *Switch*, 2 *Append to array variable*, 1 *Scope*, 1 *Decrement variable*, 1 *Create file*, 1 *Get file content*, 1 *Post card in a chat or channel*. INIE-SUPERVISORES: 314 acciones; INIE-SM: 310.

**Conexiones** [MOD: connectionReferences]: SharePoint (2), Office 365 Users, Excel Online (Business) (4 referencias), Microsoft Teams. Las llamadas a Graph usan la acción **HTTP** con autenticación *Active Directory OAuth* (inquilino, id de cliente y secreto de un registro de aplicación; audiencia `https://graph.microsoft.com`); las credenciales no se transcriben.

#### 5.1.1 Disparador
`Recurrence`, diario, intervalo 1, zona `SA Pacific Standard Time`, `startTime` 2026-07-29T07:00:00Z, hora 7 y minuto según la sección (0, 1, 5 o 10; tabla §1.3) [MOD].

#### 5.1.2 Variables

| Variable | Tipo | Valor inicial | Uso |
|---|---|---|---|
| varUpdate | bool | true | Control del bucle que pone Estado «Finalizado» |
| varInicioFlujo | bool | true | Si es false no se procesa |
| varEmailSup | string | — | Correo del supervisor (de SupervisoresMarcaciones) |
| varTiempo | integer | — | Sin uso observado |
| varFechaInicio / varFechaFinal | string | `formatDateTime(addDays(utcNow(),-35),'yyyy-MM-dd')` | Período (se recalcula, §5.1.3) |
| varIdTeam | string | — | Id del equipo de Teams (Switch_1 por sección) |
| sección | string | código de la sección (p. ej. «INIE-DM») | Nombre de archivo, carpeta y propiedades |
| semana | string | `Semana_<MM-dd lunes>_al_<MM-dd domingo>` de la semana de varFechaInicio (si es domingo, retrocede 6 días) | Carpeta |
| varAño | string | `yyyy` de varFechaInicio | Carpeta |
| folderPath | string | `/Prueba Marcaciones/<año>/<semana>/<sección>` (se recalcula dentro del flujo) | Carpeta del archivo |
| shiftuserid, varGrupo, varSeccionCorregida | string | — | Sin uso observado |
| ShiftStart / ShiftEnd | string | — | Turno de la fila en curso |
| shiftComplete | bool | true | false si no hubo turnos en el período |
| varContador | integer | 0 | Desplazamiento (días) para buscar turnos pasados |
| varVerificarShift | bool | false | Fin del Do until de turnos |
| variable0 | bool | false | Bandera «esperando respuesta» de cada tarjeta |
| Fechas | array | — | Fechas revisadas (M/d/yyyy) |
| Errores | array | — | Ids de filas procesadas (la última se usa en el aviso de error) |
| varFechaProgramada | string | — | ProximaMarcacion formateada / «yes» |

Fuente: [MOD].

#### 5.1.3 Fase A — ¿Corresponde procesar? Cálculo del período

1. `Get_items` (SharePoint, lista SupervisoresMarcaciones): `$filter = Seccion eq '<sección>'`, `$top = 1` [MOD].
2. `Condition_5` (versión 23/11): **no arranca** (`varInicioFlujo = false`) si: (a) no hay elementos; (b) el correo del supervisor está vacío (`coalesce(Supervisor/Email, Supervisor.Email, '')`); o (c) `ProximaMarcacion` está vacía [MOD][COR].
3. Si arranca, `For_each_1` sobre el registro: `varEmailSup = Supervisor/Email`; `varFechaProgramada = formatDateTime(ProximaMarcacion,'yyyy-MM-dd')`; si es igual a la fecha de hoy (`utcNow()`), `varFechaProgramada = "yes"` [MOD].

**Reglas de período** («hoy» = `utcNow()` al ejecutar; a las 7:00–7:10 locales la fecha UTC coincide con la local) [MOD]:

| Situación | Recurrencia | varFechaInicio | varFechaFinal | Actualiza ProximaMarcacion | ¿Procesa? |
|---|---|---|---|---|---|
| ProximaMarcacion = hoy | (cualquiera) valores base | hoy−1 | hoy−1 | — | sí |
|  | Semanal | hoy−7 | hoy−1 | inicio+14 (= hoy+7), formato yyyy-MM-dd | sí |
|  | Bisemanal | hoy−4 | hoy−1 | inicio+6 (= hoy+2) | sí |
|  | Quincenal | hoy−14 | hoy−1 | inicio+28 (= hoy+14) | sí |
|  | Diaria | hoy−1 | hoy−1 | no se actualiza en esta rama | sí |
| ProximaMarcacion ≠ hoy (Switch sobre Recurrencia) | Diaria | hoy−1 | hoy−1 | hoy+1 | sí |
|  | Semanal | lunes: hoy−7; otro día: «no» | hoy−1 | lunes: hoy+7 (formato MM-dd-yyyy) | solo lunes |
|  | Bisemanal | lunes: hoy−4; jueves: hoy−3; otro día: «no» | hoy−1 (lunes y jueves) | hoy+7 (MM-dd-yyyy) | lunes y jueves |
|  | Quincenal | lunes: hoy−14; otro día: «no» | hoy−1 (lunes) | hoy+7 (MM-dd-yyyy) | solo lunes |
|  | vacía u otro valor | sin caso: quedan los valores iniciales (hoy−35) | — | — | la variable de inicio no cambia **(deducción de la definición)** |

En todas las ramas que actualizan el registro también se escribe `Seccion` normalizada (tabla de equivalencias: INIE→INIE-SUPERVISORES, INIEDM→INIE-DM, INIEEE→INIE-EE, INIESM→INIE-SM, INICAR→INIC-AR, INICIC→INIC-IC, INICIE→INIC-IE, INICIH→INIC-IH, INIGGE→INIG-GE, INIGIG→INIG-IG, INIGLS→INIG-LS, INIOCE→INIO-CE, INIOES→INIO-ES, IPIH→INIT-HI; resto sin cambio) [MOD].

4. `Condition_InicioFlujo_12` (versión 23/11): continúa solo si `varInicioFlujo` ≠ false **y** `varEmailSup` no está vacío [MOD][COR].

#### 5.1.4 Fase B — Carpeta, archivo y propiedades

- `Set_variable_SEMANA`, `Set_variable_AÑO`, `Set_variable_FOLDERPATH` recalculan semana, año y `folderPath = /Prueba Marcaciones/<año>/<semana>/<sección>` a partir del período ya calculado (en INIE-EE las acciones se llaman Set_variable_5, Set_variable_4 y Set_variable_2) [MOD].
- `Switch_1` asigna `varIdTeam` según la sección (17 casos: las 16 secciones + «INI-CA1») [MOD].
- `Get_file_content`: plantilla `Templates/marcacionesTemplate.xlsx` de la biblioteca de documentos del sitio [MOD].
- `Create_file`: nombre `Reporte_del_<varFechaInicio>_To_<varFechaFinal>_AUTO_<sección>.xlsx` en `folderPath` (transferencia por fragmentos) [MOD].
- `Update_file_properties`: `Sección` = [sección], `FechadeInicio`, `FechaFinal`, `seccion2` = sección, `Estado` = «En proceso» [MOD].
- `Update_file_properties_1`: lo anterior + `Description` (`OData__ExtendedDescription`) = enlace del archivo (`{Link}`), `fechafiltro` = varFechaInicio, `tipoArchivo` = «xlsx» [MOD].

#### 5.1.5 Fase C — Preparación del libro (Office Scripts)
`Delay_10` (20 s) → `Script7` → `Idioma` → `Idcolumn` → `DíasLibres` → `Condition_SupDuplicados_vs_Duplicados`: si `varIdTeam` es uno de 4 equipos (de los cuales solo el de INIE-SUPERVISORES está entre los 16) ejecuta `DuplicadosSupervisores`; si no, `Duplicados` → `Get_tables_2` → `List_rows_present_in_a_table_2` → `Delay_6_1` (20 s) [MOD]. Detalle de los scripts en §5.3.

#### 5.1.6 Fase D — Consultas a Microsoft Graph (exactas, sin identificadores)

| Acción | Método y URI (expresión) |
|---|---|
| `HTTP_TimeCards` | `GET https://graph.microsoft.com/v1.0/teams/{varIdTeam}/schedule/timeCards?$filter=clockInEvent/dateTime ge {varFechaInicio}T00:00:00Z and clockInEvent/dateTime le {varFechaFinal}T23:59:59Z` |
| `HTTP_Shifts` | `GET https://graph.microsoft.com/v1.0/teams/{varIdTeam}/schedule/shifts?$filter=sharedShift/startDateTime ge {inicio yyyy-MM-dd}T00:00:00Z and sharedShift/endDateTime le {final yyyy-MM-dd}T23:59:59Z` |
| `HTTP_Shifts_1` (dentro de `Do_until_ObtenerShiftPasado`) | Igual que `HTTP_Shifts`, con ambas fechas desplazadas `varContador` días: `addDays(varFechaInicio, varContador)` y `addDays(varFechaFinal, varContador)` |

Fuente: [MOD]. Observaciones:
- Los filtros usan los extremos del día en **UTC** (`T00:00:00Z`–`T23:59:59Z`) para fechas locales (UTC−5) **(deducción de la definición)**; es consistente con diferencias de conteo en fines de semana entre la fecha UTC de la consulta y la fecha local del Excel (p. ej. 14/11: 2 marcaciones por fecha UTC y 3 filas en el Excel; 15/11: 3 y 2) [DIC: comparar_diario_auto.py].
- Las definiciones no siguen `@odata.nextLink` (no hay paginación). En las 3 semanas de INI-PY analizadas `nextLink` vino vacío (82, 106 y 84 timeCards) [DIC: analizar3.py].
- `Do_until_ObtenerShiftPasado` (solo si `Parse_JSON_Shifts` viene vacío): repite `HTTP_Shifts_1`; si no hay turnos, `varContador −= 1`; si hay, `varVerificarShift = true`. Límite: 365 iteraciones o 5 h. Luego `shiftComplete = false` [MOD].

#### 5.1.7 Fase E — Una fila por timeCard
`Condition_EvaluaLength`: si hay timeCards **y** `shiftComplete = true` → `Apply_to_each_TimeCard`; si no → `Apply_to_each_TimeCard_1` (rama «sin turnos en el período») [MOD]. Por cada timeCard:

1. `Get_user_profile_(V2)` con `userId` → nombre visible.
2. `Filter_array` sobre los turnos: mismo `userId` **y** misma fecha (`yyyy-MM-dd`) de `sharedShift/startDateTime` y de `clockInEvent/dateTime` (ambas en UTC). En la rama sin turnos (`Filter_array_1`) solo se compara `userId`.
3. `ShiftStart`/`ShiftEnd`: primer turno coincidente convertido a hora local, formato `M/d/yyyy h:mm tt`; vacío si no hay. En la rama sin turnos: fecha de la entrada + hora del turno pasado encontrado; si no hay turno del usuario, solo la fecha (`M/d/yyyy`).
4. `Select_Start` / `Select_End`: inicio y fin de cada descanso (hora local, `M/d/yyyy h:mm tt`), unidos con `<br>` (`Join_Start`, `Join_End`).
5. `Add_a_row_into_a_table` en `AutoTable` (mapeo de columnas en §6.1).

Tras el bucle: `Run_script_Fórmulas` → `Run_script_DayOff+ID+Change+ErrorMarcaciones` (y sus equivalentes `_1` en la otra rama) [MOD].

#### 5.1.8 Fase F — Aviso y pre-revisión
- `Compose_8`: cabecera HTML de una tabla (sin filas; no se usa en un envío) [MOD].
- `Delay_para_pruebas`: **10 minutos** [MOD].
- `Post_message_in_a_chat_or_channel_8` (Flow bot → chat con el supervisor): «Ya puede ver su proceso de marcaciones de Prueba de nueva funcionalidad del <nombre del archivo>. Se le notificará cuando finalize la revisión y edición completa de su reporte.» [MOD].
- `Delay_9` (15 s) → `Get_tables` → `List_rows_present_in_a_table` → `Apply_to_each_1` (concurrencia 50) con las reglas de pre-revisión R1–R3 (§7) [MOD].
- `Delay_7` (1 min; desde el 23/11 corre aunque `Apply_to_each_1` falle) → `Get_tables_1` → `List_rows_present_in_a_table_1` → `Filtrar_filas_con_fecha` (Query: `from = coalesce(filas, json('[]'))`, `where = not(empty(trim(string(coalesce(item()?['Date'],'')))))`) [MOD][COR]. Las acciones «List rows» no tienen paginación configurada; no consta el máximo de filas que devuelven sin ella.

#### 5.1.9 Fase G — Revisión fila por fila (`Apply_to_each`, secuencial)
Recorre `body('Filtrar_filas_con_fecha')`. Orden por fila [MOD]:
1. `Set_variable_InicioTrue` (`variable0 = true`).
2. `EmptyBreak` (R4) / `BreakGrtr30Min` (R5).
3. `Wrkd-Break` (R6 horas extra) o, en su rama «si no», `VacHrsLCS` (R7 ausencia) → `DayOffHrsExtr2` (R8 feriado) → `LessThat8Hrs` (R9 jornada corta).
4. `Update_a_row_Revisado`: `Legend = "Revisado"` (si `Wrkd-Break` terminó bien).
5. `Append_to_array_variable_1` (Id a *Errores*) y `Append_to_array_variable` (fecha a *Fechas*).

Todas las escrituras usan **Excel Online (Business) `Update a row`** con `table = AutoTable`, `idColumn = Id`, `id = Id de la fila` [MOD]. Las reglas, condiciones y valores escritos están en §7.

#### 5.1.10 Tarjetas adaptables y mensajes (Teams, Flow bot, chat 1:1)

Todas las tarjetas son AdaptiveCard 1.4 con mensaje de actualización «Thanks for your response!». Tiempo límite (`limit.timeout`) **1 h** en las tarjetas al colaborador; las tarjetas al supervisor **no tienen tiempo límite configurado** [MOD].

| Acción | Destinatario | Texto (resumen literal) | Respuestas | Límite |
|---|---|---|---|---|
| …_2_1 | Supervisor | «Esta persona tomó más de 45 minutos de almuerzo el día de <fecha>. Por favor, confirma con <colaborador> si esta información es correcta.» | «Esto es correcto» (approve) / «Esto no es correcto» (deny) | — |
| …response | Colaborador | «Hola, registraste más de 9 horas el <fecha>. ¿Puedes confirmar si trabajaste horas extra…?» | Sí / No | 1 h |
| …_6 | Supervisor (si el anterior vence) | «…todavía no ha respondido si trabajó más de 9 horas… ¿El colaborador trabajó horas extra…?» | Sí / No | — |
| …_1 | Colaborador | «Por favor, ingresa cuántas horas extra trabajaste el <fecha>» | número `actualHours` | 1 h |
| …_6_1 | Supervisor (si vence) | «Por favor, ingresa cuántas horas extra trabajó <colaborador> el <fecha>» | número | — |
| …_2_3 | Colaborador | «…confirmaste que trabajaste <X> horas extra, pero según la lógica (horas trabajadas - horas de descanso - 8 - horas extra), el resultado es negativo… corrige… cuántas horas extra…» | número | 1 h |
| …_2_3_1 | Supervisor (si vence) | Igual, en tercera persona | número | — |
| …_2 | Supervisor | «…confirmó que trabajó horas extra, pero según la lógica… el resultado es negativo… Por favor, confirma con el/la empleado/a…» | «Dejar las horas que indicó» (approve) / «No guardar las horas indicadas» (deny) | — |
| …_4 | Supervisor | «El colaborador <x> no realizó una marcación el <fecha>. Por favor, indique el motivo y especifique si… se encuentra de vacaciones.» | Vacaciones («8Hrs LCS/Vacaciones») / Capacitación / Día Libre / Otro | — |
| …_5 | Supervisor | «Por favor, escribe el motivo de la ausencia de marcación de <x> el <fecha>.» | texto `actualState` | — |
| …_3 | Colaborador | «Hola, registraste menos de 8 horas el <fecha>. ¿Puedes confirmar si tenías horas de LCS…?» | Sí / No | 1 h |
| …_3_2 | Supervisor (si vence) | «Hola, <x> registró menos de 8 horas… ¿<x> tenía horas de LCS…?» | Sí / No | — |
| …_1_1 | Colaborador | «Por favor, ingresa cuántas horas de LCS tenías el <fecha>» | número `actualHours1` | 1 h |
| …_1_1_1 | Supervisor (si vence) | «…cuántas horas de LCS tenía <x>…» | número | — |
| …_3_1 | Colaborador | «Hola, registraste menos de 8 horas… ¿…horas de capacitación…?» | Sí / No | 1 h |
| …_3_1_1 | Supervisor (si vence) | «Hola, <x> registró menos de 8 horas… ¿…horas de capacitación…?» | Sí / No | — |
| …_2_4 | Supervisor | «…confirmó que no tomó horas LCS o de capacitación…, pero su total de horas trabajadas es menor a 8. Por favor, comunícate con él/ella…» | «Usar hora de salida por defecto» / «Lo corregiré manualmente» | — |

**Recordatorio a los 15 minutos**: en paralelo a cada tarjeta al colaborador, un `Do until` espera `variable0 = false` con esperas de 1 min (límite 15 iteraciones / 2 h). Si al terminar no hubo respuesta, se envía un **mensaje** informativo al supervisor: «El colaborador <x> no ha respondido si trabajó horas extras…», «…no ha ingresado cuantas horas extras…», «…no ha corregido cuantas horas extras…», «…no ha confirmado si tenía horas de LCS…», «…no ha ingresado cuántas horas de LCS…», «…no ha confirmado si tenía horas de capacitación…». Al vencer la tarjeta (1 h) se envía la tarjeta equivalente al supervisor [MOD].

**Mensajes de inicio y cierre**: aviso de inicio (§5.1.8); tarjeta final `Post_card_in_a_chat_or_channel`: «El procesamiento de su <archivo> ha finalizado. Le invitamos a revisar su reporte desde el App de Marcaciones o directamente desde la lista de sharepoint.» con botón «Enlace directo» al archivo; aviso de error: «Ha habido un error en el proceso de revisión de marcación. El error ocurrió en la fila con el Id #» (el texto no incluye el Id calculado en `Compose_5_1_1`) [MOD].

#### 5.1.11 Fase H — Cierre
- **Si `Apply_to_each` termina bien**: `Compose_5` (fechas únicas unidas con «, ») → `Run_script_Separador1` → `Run_script_Excepciones1` → `Run_script_Exepciones2.1` → `Delay_6` (1 min) → `Do_until_6` (hasta `varUpdate = true`; límite 60 iteraciones / 24 h): `Update_file_properties_2` (Estado «Finalizado» + mismas propiedades; reintento fijo **90 veces cada 1 min**); si falla, `varUpdate = false` y espera 3 min → `Post_card_in_a_chat_or_channel` [MOD].
- **Si `Apply_to_each` falla**: `Run_script_Separador` → `Run_script_Excepciones` → `Run_script_Excepciones2` → `Compose_5_1_1` (último Id de *Errores*) → mensaje de error al supervisor. En esta rama no hay acción que cambie el Estado a «Finalizado» **(deducción de la definición)** [MOD]. Ejemplo observado: INIC-IH, 30/11/2026 (§8) [PGR].

### 5.2 Diferencias por sección

| Flujo | Diferencia | Fuente |
|---|---|---|
| INIE-DM | Filtro de `Get_items` escrito como `Seccion eq 'INIE-DM'` (el resto usa `@{variables('sección')}`); el *Scope* se llama `Scope_INIE-DM` (el resto `Scope_INIE`). | [MOD] |
| INIE-SUPERVISORES | 18 `Update_a_row`: añade `Scope_DayOfWeek0or6` / `Condition_DayOfWeek0or6` en `Apply_to_each_1` (regla R3 de fin de semana) con su `Delay_15min` y `_Reintento`. `MuchasHoras` corre después de ese *scope*. Es el único de los 16 cuyo equipo ejecuta `DuplicadosSupervisores`. | [MOD] |
| INIE-SM | `Condition_5` está dentro de un `For_each` sobre los elementos de `Get_items` (no a nivel superior); condición 23/11: `length(coalesce(ProximaMarcacion,''))=0` o `ProximaMarcacion = ""` o correo vacío. Si `Get_items` no devuelve elementos, el `For_each` no corre y la guarda de `Condition_InicioFlujo_12` (correo vacío) impide el inicio **(deducción de la definición)**. | [MOD], [COR] |
| INIO-CE | `Condition_5` incluye además `varFechaProgramada = ""`, variable que todavía no tiene valor en ese punto → la condición es siempre verdadera y el flujo **nunca procesa**. Se dejó igual el 23/11, pendiente de decisión. | [MOD], [MEM1] |
| INIE-EE | Las acciones de semana/año/carpeta se llaman `Set_variable_5`, `Set_variable_4`, `Set_variable_2`; la de `Condition_5`, `Set_variable_12`. Misma lógica. | [MOD] |
| Todos | Mismos 11 Office Scripts y misma plantilla. | [MOD] |

### 5.3 Office Scripts: secuencia y detalle

**Secuencia en cada ejecución que procesa** [MOD]:

| # | Script | Momento | Código fuente local |
|---|---|---|---|
| 1 | Script7 | Antes de cargar filas | no disponible |
| 2 | Idioma | Antes de cargar filas | no disponible |
| 3 | Idcolumn | Antes de cargar filas | no disponible |
| 4 | DíasLibres | Antes de cargar filas | no disponible |
| 5 | Duplicados (o DuplicadosSupervisores) | Antes de cargar filas | no disponible |
| 6 | Fórmulas | Después de cargar filas | `formulas.original.ts` [SAL] |
| 7 | DayOff+ID+Change+ErrorMarcaciones | Después de Fórmulas | `dayoff.original.ts` (hasta 02/12) y `dayoff.nuevo.ts` (desde 02/12) [SAL] |
| 8 | Separador | Cierre (éxito o error) | no disponible |
| 9 | Excepciones | Cierre | no disponible |
| 10 | Excepciones2 | Cierre | no disponible |

Todos se ejecutan con la acción Excel Online (Business) «Run script» (`RunScriptProd`) sobre el archivo creado; ninguno recibe parámetros [MOD]. Los archivos `.osts` están en el OneDrive del propietario de los flujos (ubicación en Datos internos) [SAL: leer_scripts.mjs, aplicar.mjs].

**Scripts 1–5 (preparación).** No hay copia local del código; las salidas registradas son `{"logs": []}` sin resultado [DIC: carpeta de la corrida 30/11]. Efecto observado tras ejecutarlos (INI-PY, corrida del 30/11): el libro contiene una sola tabla **`AutoTable`** (estilo `TableStyleMedium2`, encabezados y filtro visibles, filas con bandas) con las **29 columnas** de §6.1 y **1 fila vacía** (`Hours Worked` = 0, `DayOff` = «no», `Id` = 1, `Change` = «yes») [DIC: Get_tables_2.outputsLink.json, List_rows_present_in_a_table_2.outputsLink.json]. Según la memoria del proyecto, la plantilla no trae la tabla y estos cinco scripts la crean antes de agregar filas [MEM1]. Qué hace cada uno por separado: **no consta**.

**Script 6 — Fórmulas** [SAL: formulas.original.ts]
1. Busca `AutoTable` y las columnas por nombre (error si falta alguna).
2. Recorre las filas: **elimina** las que tienen `Employee Name` vacío (p. ej. la fila vacía de la plantilla).
3. **Separa marcaciones múltiples**: en *Clock In/Out*, *Break Start/End* y *Shift Start/End*, si el valor contiene dos o más partes separadas por `<br>` o salto de línea, la fila base conserva la 1.ª parte y se crea una **segunda fila** con los datos de identidad (*Employee Name*, *Schedule Group*, *Date*), todos los tiempos vacíos y solo la 2.ª parte de los grupos que tenían excepción. Si hay excepción, `Unpaid Hours` se vacía **en ambas filas**.
4. Borra todas las filas de la tabla y vuelve a insertar las procesadas.
5. Escribe fórmulas por fila (número de fila de Excel = índice de la celda + 1; letras fijas, la tabla debe empezar en la columna A con el orden de §6.1):
   - `Paid Hours` (K): `=ROUND(L{n}-J{n},2)`
   - `Hours Scheduled` (L): `=ROUND(IF(I{n}-H{n}>0,(I{n}-H{n})*24,0),2)`
   - `Hours Worked` (M): `=ROUND(IF(G{n}-F{n}>0,(G{n}-F{n})*24,0),2)`
   - `Hours Worked Minus Break Hours` (N): `=ROUND(M{n}-S{n},2)`
   - `Hours Worked Past Scheduled Shift` (O): `=ROUND(IF(G{n}-I{n}>0,(G{n}-I{n})*24,0),2)`
   - `Breaks Hours Taken` (S): `=ROUND(IF(Q{n}-P{n}>0,(Q{n}-P{n})*24,0),2)`
   - `Break Hours Taken Past Scheduled Break` (T): `=ROUND(IF(S{n}-J{n}>0,(S{n}-J{n}),0),2)`
6. Formato numérico `0.00` en esas 7 columnas; quita negrita del cuerpo.
7. Devuelve `{updatedRows, totalRowsAfterProcessing, message}` (p. ej. INI-PY 30/11: «Se procesaron 88 filas y se actualizaron 88 filas con fórmulas…») [DIC].

**Script 7 — DayOff+ID+Change+ErrorMarcaciones** [SAL]

Común a ambas versiones:
1. Exige la tabla y las columnas *Date, Break Start/End, Clock In/Out, Shift Start/End, Hours Worked*; crea `DayOff`, `Id` y `Change` si no existen.
2. **Filas inválidas (se eliminan, de abajo hacia arriba):** tienen *Break Start* o *Break End* **y** les falta alguno de *Clock In, Clock Out, Shift Start, Shift End* **y** `Hours Worked` < **0.50** (el comentario del código dice 0.30, el código usa 0.50). En la práctica son las segundas filas de descanso creadas por Fórmulas.
3. **DayOff** = «yes» si el mes/día de *Date* es 1/1, 9/1, 1/5, 3/11 o 25/12 (5 fechas fijas), si no «no». Admite número de serie de Excel, `YYYY-MM-DD` y `M/D/YYYY [h:mm tt]`.
4. **Id** = numeración descendente (primera fila = total de filas; última = 1). Es la clave de todas las actualizaciones del flujo.
5. **Change** = «yes» en todas las filas.

Versión hasta el 01/12/2026 (`dayoff.original.ts`): una fila con descanso y **sin salida** (Hours Worked = 0) cumplía la condición del punto 2 y **se eliminaba**; las filas sin salida y sin descanso quedaban con la salida vacía [SAL: prueba_bordes.mjs ejecutado el 03/12].

Versión desde el 02/12/2026 (`dayoff.nuevo.ts`, publicado sobre el mismo archivo; `dayoff.publicado.osts` = `dayoff.nuevo.osts`, comparación byte a byte) [SAL]: antes del punto 2, `completeMissingClockOut` toma las filas con *Clock In* válido y sin *Clock Out* y llena la salida:
   - **a)** con *Shift End Time* de la fila, si es posterior a la entrada y a no más de 16 h → nota «Salida no marcada en Teams: se completó con la hora de fin de su turno (h:mm AM/PM).»;
   - **b)** si el fin de turno es anterior o igual a la entrada (hasta 16 h antes), con la **hora de entrada** (0 h) → «…entró después del fin de su turno; se completó con la hora de entrada (…). Revisar.»;
   - **c)** si no hay turno utilizable, entrada + **duración habitual**: mediana de (*Shift End − Shift Start*) de esa persona en la tabla (duraciones entre 0 y 16 h), si no la mediana de toda la tabla, si no 8.5 h → «…no tenía turno ese día; se completó con la duración habitual de su turno (…). Revisar.»
   - Copia el formato de número de la celda de entrada; la nota se **agrega** a la existente en *Notes* (no la reemplaza); las filas completadas **nunca se eliminan**. El resultado añade `completedRows` (p. ej. «Se completaron 1 salidas no marcadas, se eliminaron 4 filas inválidas y se actualizaron 84 filas…» [SAL: resultado_prueba_excel.json]).

**Scripts 8–10 (Separador, Excepciones, Excepciones2).** Sin código local; se ejecutan en este orden en ambos caminos de cierre [MOD]. Función: **no consta**.

### 5.4 «Get_Teams_TimeCards_INI-PY» (correo diario)

| Aspecto | Detalle | Fuente |
|---|---|---|
| Disparador | `Recurrence` semanal: martes a sábado, 7:00, zona SA Pacific (`startTime` 2026-01-28T10:00:00Z). Cubre las marcaciones de lunes a viernes. | [TC] |
| Variables | `varIdTeam` (equipo de INI-PY, mismo que el flujo v6 de INI-PY), `htmlRows`, `varSupEspec` (= `usuario.Email` del elemento «Supervisor INI-PY» de una lista de otro sitio; no se usa en el envío), `varFechaAyer = addDays(utcNow(),-1,'yyyy-MM-dd')`, `varTablaHTML` (no se usa). | [TC] |
| Consulta Graph | `GET https://graph.microsoft.com/v1.0/teams/{varIdTeam}/schedule/timeCards?$filter=clockInEvent/dateTime ge {varFechaAyer}T00:00:00Z and clockInEvent/dateTime le {varFechaAyer}T23:59:59Z` (sin consulta de turnos). | [TC] |
| Procesamiento | Si hay registros: por cada timeCard, perfil (nombre visible), descansos con `Select`/`Join` (`HH:mm`, unidos con `<br>`) y una fila HTML: Colaborador, Entrada, Salida («--» si no hay), Inicio Break, Fin Break, Notas. | [TC] |
| Salida | `Send an email notification (V3)` (conector Mail) a una dirección fija; asunto «Marcaciones INI-PY - <fecha>»; cuerpo «Reporte de Marcaciones SHIFTS-INI-PY · Fecha de reporte: <fecha>» + tabla. Sin registros: no envía. | [TC] |
| Limitación conocida | `Select_End` falla si un descanso no tiene fin (fallos del 10/11 y 03/12); por decisión del usuario el flujo no se modifica. | [MEM1], [PGR] |
| Relación con v6 | No usa Excel ni Office Scripts; no lo afecta el cambio del 02/12. | [TC], [MEM1] |

### 5.5 Flujos de apoyo, versiones anteriores y relacionados

| Flujo | Disparador | Función | Estado / últ. modificación | Fuente |
|---|---|---|---|---|
| CorrectExcel+Message INIE-DM v4 HTTP | Power Apps (entradas: sección, estado, fechainicial, fechafinal, mail) | Reporte de marcaciones bajo demanda (misma lógica de revisión con Graph) | Started / 24/08/2026 | [FM], [PAL] |
| GetEmployeeID - <autor> | Power Apps (Input) | Perfil de Office 365 → responde `{"ip": …}` | Started / 30/07/2026 | [FM] |
| FlujoReporteSIA | Power Apps (varSeccion, varFechaI, varFechaF, ip) | Reporte de horas por proyecto: consulta a Power BI y lista SIA → Excel en la biblioteca (`tipoArchivo` SIA) | Started / 14/09/2026 | [FM] |
| FlujoReporteSIA-AUTO | Diario 6:50 | Reportes SIA programados según SupervisoresMarcaciones (campos SIA) | Started / 14/09/2026 | [FM] |
| HTTP request | Manual | Prototipo de consulta de TimeCards/Shifts por varios equipos | Started / 03/08/2026 | [FM], [PAL] |
| descargaarchivo | Manual | Prototipo: timeCards → filas de un Excel | Started / 18/06/2026 | [FM], [PAL] |
| CorrectExcel+Message v1 HTTP AUTOMÁTICO | Programado: lunes 7:00 (creado 22/06/2026) | Antecesor de v6 | Stopped / 03/08/2026 | [FM], [PAL] |
| CorrectExcel+Message INIE-DM v3 / INIE-EE v3 / INIE-SM v3 | INIE-DM v3: al crear un archivo en una carpeta de OneDrive; EE/SM: no consta | Versión «por archivo» | Started / 11/05, 10/06, 09/06/2026 | [PAL] |
| CorrectExcel+Message INIE-SUPERVISORES v4 | no consta | Versión v4 de supervisores | Started / 16/06/2026 | [PAL] |
| CorrectExcel+Message | no consta | Versión inicial | Stopped / 25/09/2025 | [PAL] |
| Listas Unificadas INIE-SUPERVISORES | Al crear o modificar un elemento de una lista del sitio (sondeo 1 min) | Busca en otra lista por `ID_Origen` y, en la rama «si no» de «no hay elementos», crea un elemento con Colaborador, Fecha y Estado. Está en el **entorno predeterminado** (no en IN_Prod). Relación con la versión final: no consta. | Started / 15/01/2026 | [LU] |

---

## 6. Modelo de datos

### 6.1 Tabla Excel `AutoTable` (29 columnas, en este orden)

Orden y nombres verificados en la tabla real leída tras la prueba del 02/12/2026 [SAL: resultado_prueba_excel.json] y tras la preparación del 30/11 [DIC: List_rows_present_in_a_table_2]. Excel devuelve fechas y horas como número de serie (p. ej. `Date` = 46352, `Clock In Time` = 46352.31875) [SAL].

| # | Col. | Columna | Origen | Valor o fórmula |
|---|---|---|---|---|
| 1 | A | Legend | Flujo (Add a row); revisión | «Pendiente»; al revisar la fila → «Revisado» |
| 2 | B | Date | Flujo | Fecha local de `clockInEvent.dateTime`, `MM/dd/yyyy` |
| 3 | C | Schedule Group | Flujo | "" |
| 4 | D | Employee Name | Flujo | `displayName` del perfil de Office 365 (formato «usuario - Nombre Apellido») |
| 5 | E | Shift Label | Flujo | "" |
| 6 | F | Clock In Time | Flujo; reglas R7/R9 | Entrada local `M/d/yyyy h:mm tt` |
| 7 | G | Clock Out Time | Flujo; DayOff (02/12); reglas R6/R7/R9 | Salida local `M/d/yyyy h:mm tt`; "" si `clockOutEvent` es nulo |
| 8 | H | Shift Start Time | Flujo | Inicio del turno coincidente (local) o "" |
| 9 | I | Shift End Time | Flujo | Fin del turno coincidente (local) o "" |
| 10 | J | Unpaid Hours | Flujo; Fórmulas | «0.50»; Fórmulas lo vacía en filas con marcaciones múltiples |
| 11 | K | Paid Hours | Fórmulas | `=ROUND(L-J,2)` |
| 12 | L | Hours Scheduled | Fórmulas | `=ROUND(IF(I-H>0,(I-H)*24,0),2)` |
| 13 | M | Hours Worked | Fórmulas | `=ROUND(IF(G-F>0,(G-F)*24,0),2)` |
| 14 | N | Hours Worked Minus Break Hours | Fórmulas | `=ROUND(M-S,2)` |
| 15 | O | Hours Worked Past Scheduled Shift | Fórmulas; R1/R3/R8 | `=ROUND(IF(G-I>0,(G-I)*24,0),2)`; se sobrescribe con el texto «Horas extras» |
| 16 | P | Break Start Time | Flujo; Fórmulas; R4/R5 | Inicios de descanso unidos con `<br>`; Fórmulas deja el 1.º |
| 17 | Q | Break End Time | Flujo; Fórmulas; R4/R5 | Fines de descanso unidos con `<br>`; Fórmulas deja el 1.º |
| 18 | R | Break Notes | Flujo | "" |
| 19 | S | Breaks Hours Taken | Fórmulas | `=ROUND(IF(Q-P>0,(Q-P)*24,0),2)` |
| 20 | T | Break Hours Taken Past Scheduled Break | Fórmulas | `=ROUND(IF(S-J>0,(S-J),0),2)` |
| 21 | U | Clocked In On Location | Flujo | "" |
| 22 | V | Clocked Out On Location | Flujo | "" |
| 23 | W | Break Started On Location | Flujo | Expresión `item()?['start']?['isatApprovedLocation']` fuera de un *Select*; en la prueba del 02/12 quedó vacía |
| 24 | X | Break Ended On Location | Flujo | Ídem con `end`; vacía en la prueba |
| 25 | Y | Notes | Flujo; DayOff (02/12); reglas | `notes.content` de la timeCard; DayOff agrega la nota de salida no marcada; varias reglas **reemplazan** el texto |
| 26 | Z | DayOff | DayOff | «yes» si la fecha es 1/1, 9/1, 1/5, 3/11 o 25/12; si no «no» |
| 27 | AA | Id | DayOff | Entero descendente (última fila = 1); clave `idColumn` de todas las actualizaciones |
| 28 | AB | HrsExtrDuplicadoMarcaciones | no consta qué la llena en v6 (los scripts de preparación corren antes de cargar filas) | La lee la regla R2 |
| 29 | AC | Change | DayOff; R1/R2/R3 | «yes» en todas; «a» marca filas ya clasificadas como horas extra |

El ítem de `Add a row into a table` incluye además 8 claves que **no** existen en la tabla final: *Confirmed, Shift Request Approval Notes, Time Off Request Approval Notes, Vacaciones, Libre, Enfermedad, No pagado, Permiso parental* (todas «»); las filas se agregaron sin error en las corridas analizadas [MOD][DIC].

### 6.2 Plantilla y libro del período
- Plantilla: `Templates/marcacionesTemplate.xlsx` en la biblioteca de documentos del sitio de la solución; los 16 flujos usan la misma [MOD].
- Según la memoria del proyecto, la plantilla no trae `AutoTable`; la crean los scripts de preparación [MEM1]. Tras ellos el libro tiene 1 tabla `AutoTable` (estilo `TableStyleMedium2`) con 1 fila vacía [DIC].
- Un archivo abierto por Excel Online queda «locked for shared use» varios minutos y no se puede enviar a la papelera [MEM1][SAL].

### 6.3 Biblioteca «Prueba Marcaciones» (reportes)

- **Estructura de carpetas** [MOD]: `/Prueba Marcaciones/<yyyy>/Semana_<MM-dd del lunes>_al_<MM-dd del domingo>/<sección>/`.
  Ejemplo real: `/Prueba Marcaciones/2026/Semana_11-23_al_11-29/INI-PY/Reporte_del_2026-11-23_To_2026-11-29_AUTO_INI-PY.xlsx` [DIC: Script7.inputsLink.json].
- **Nombre del archivo**: `Reporte_del_<inicio>_To_<final>_AUTO_<sección>.xlsx` (flujos v6); `Reporte_SIA_<fechaI>_To_…` (FlujoReporteSIA) [MOD][FM].
- **Columnas de metadatos** [MSAPP: DataSources.json]: Title; **Estado** (elección, obligatoria; valores escritos por los flujos: «En proceso», «Finalizado»); **Sección** (`Secci_x00f3_n`, elección múltiple, obligatoria); **Fecha de Inicio** (`FechadeInicio`, fecha, obligatoria); **Fecha Final** (fecha, obligatoria); **Description** (`OData__ExtendedDescription`, enlace al archivo); **fechafiltro** (texto); **tipoArchivo** (texto: «xlsx» = marcaciones, «SIA» = horas); **seccion2** (texto, obligatoria; la usa la app para filtrar).
- Volumen al 23/10/2026: 3 132 elementos (2 841 carpetas, 291 archivos .xlsx) [MLI].

### 6.4 Listas de SharePoint

| Lista | Columnas (tipo) | Propósito / quién la usa | Volumen (23/10) | Fuente |
|---|---|---|---|---|
| **SupervisoresMarcaciones** | Title (texto); **Supervisor** (persona); **Recurrencia** (elección: Diaria, Semanal, Bisemanal, Quincenal); **ProximaMarcacion** (fecha); **Seccion** (texto); RecurrenciaSIA (elección); ProximoSIA (fecha); SeccionSIA (texto); InicioSIA (fecha); FinalSIA (fecha); TiempoEspera (elección; sin uso en v6) | Configuración de la revisión automática por sección (flujos v6: lectura y actualización de ProximaMarcacion/Seccion) y de reportes SIA (FlujoReporteSIA-AUTO). App: ReportesAuto y SIA. | 7 elementos: INIE-DM, INIE-EE, INIE-SUPERVISORES, INI-PY, INIC-IH (Semanal); INIO-CE e INIC-AR (Recurrencia vacía) | [MSAPP], [MOD], [MLI] |
| **Supervisores-marcaciones** | Title; **Nombre** (persona, obligatoria); **Sección** (elección múltiple, obligatoria; incluye «Admin»); **Email** (texto, obligatoria) | Control de acceso de la app (secciones visibles por usuario y rol Admin). | 22 elementos | [MSAPP], [MLI] |
| **Shifts Colaboradores** | Title; Nombre (persona, obligatoria); InicioShift (fecha y hora, obligatoria); FinalShift (fecha y hora); SeccionColaborador (búsqueda/objeto); Seccion (texto, obligatoria); borrar (texto) | Conectada a la app; sin referencias en fórmulas de las pantallas documentadas ni en los flujos v6. Propósito actual: no consta. | 115 elementos | [MSAPP], [MLI] |
| Lista de supervisor de INI-PY (sitio de pruebas) | Title; usuario (persona) | Get_Teams_TimeCards_INI-PY lee el elemento «Supervisor INI-PY» (el correo leído no se usa en el envío). | no consta | [TC] |
| Lista de horas SIA | Fecha (filtro ge/le) y otras no relevadas | FlujoReporteSIA / -AUTO | no consta | [FM] |

### 6.5 Esquemas JSON (Parse JSON) de Microsoft Graph

**timeCards** (`Parse_JSON_TimeCards`) [MOD]:
```
value[]: {
  id: string, userId: string, state: string,
  clockInEvent:  object|null { dateTime: string|null, atApprovedLocation: bool|null,
                               notes: object|null { contentType, content } },
  clockOutEvent: object|null { (igual que clockInEvent) },
  breaks: array|null [ { breakId: string|null, notes: {contentType, content}|null,
                         start: {dateTime, atApprovedLocation, notes}|null,
                         end:   {dateTime, atApprovedLocation, notes}|null } ]
}
```
El flujo además lee `notes.content` de nivel superior de la timeCard (no declarado en el esquema) para la columna *Notes* [MOD]. Get_Teams_TimeCards_INI-PY usa un esquema equivalente con `breaks[].start/end` reducidos a `{dateTime}` [TC].

**shifts** (`Parse_JSON_Shifts`, `Parse_JSON_Shifts_1`) [MOD]:
```
value[] (array|null): {
  id, userId, schedulingGroupId, isStagedForDeletion (bool), createdDateTime, lastModifiedDateTime,
  sharedShift: object|null { displayName, startDateTime, endDateTime, theme, notes,
                             activities[]: { startDateTime, endDateTime, code, displayName } },
  lastModifiedBy: { user: { id, displayName } }
}
```
Campos usados: `userId`, `sharedShift.startDateTime`, `sharedShift.endDateTime` (timeCards: `userId`, `clockInEvent.dateTime`, `clockOutEvent.dateTime`, `breaks[].start.dateTime`, `breaks[].end.dateTime`, `notes.content`) [MOD].

---

## 7. Reglas de validación automática (lista completa)

Abreviaturas: HW = *Hours Worked*; BHT = *Breaks Hours Taken*; N = *Hours Worked Minus Break Hours*; O = *Hours Worked Past Scheduled Shift*. Fuentes: [SAL] para P1–P6 y [MOD] para R1–R10.

### 7.1 En los Office Scripts (antes de la revisión)

| Regla | Condición | Acción |
|---|---|---|
| P1 Fila sin colaborador | `Employee Name` vacío | Se elimina (Fórmulas). |
| P2 Marcaciones múltiples (p. ej. segundo descanso) | Valor con `<br>`/salto de línea en entrada/salida, descanso o turno | Fila base con la 1.ª parte + 2.ª fila con la 2.ª parte; `Unpaid Hours` vacío en ambas (Fórmulas). |
| P3 **Salida no marcada** (desde 02/12) | Entrada válida y sin salida | Completa la salida: a) fin de turno (≤16 h después); b) hora de entrada si entró después del fin de turno («Revisar»); c) entrada + duración habitual (mediana personal → mediana de la tabla → 8.5 h) («Revisar»). Nota en *Notes*; la fila no se elimina (DayOff). |
| P4 Fila inválida | Tiene descanso **y** falta entrada, salida, inicio o fin de turno **y** HW < 0.50 | Se elimina (DayOff). Hasta el 01/12 incluía la fila con descanso y sin salida; desde el 02/12 en la práctica solo las 2.ª filas de descanso. |
| P5 Feriado | Mes/día ∈ {1/1, 9/1, 1/5, 3/11, 25/12} | `DayOff = yes` (DayOff). |
| P6 Identificador y marca | Todas las filas | `Id` descendente; `Change = yes` (DayOff). |

### 7.2 Pre-revisión (`Apply_to_each_1`, concurrencia 50)

| Regla | Condición exacta | Acción (Update a row) |
|---|---|---|
| R1 «MuchasHoras» (horas sin turno) | `float(O) > 80` (vacío = 0 desde el 23/11) | O = «Horas extras»; Notes = «<HW con 2 decimales> Hrs Extras»; Change = «a». O supera 80 cuando *Shift End Time* está vacío, porque la fórmula resta 0 a un número de serie de fecha **(deducción de la definición)**; en INI-PY hubo 27 notas de este tipo en 3 semanas [DIC]. |
| R2 «DobleMarcación» | `HrsExtrDuplicadoMarcaciones` no vacío **y** 7.5 < HW < 10.5 | Notes = «<HW> Horas Laboradas, de las cuales <max(N−8,0)> son Hrs Extras»; Change = «a». |
| R3 Fin de semana (solo INIE-SUPERVISORES) | Día de la semana de *Date* = sábado o domingo (sin fecha = no, desde el 23/11) | Igual que R1. |

### 7.3 Revisión fila por fila (`Apply_to_each`, solo filas con fecha desde el 23/11)

| Regla | Condición exacta | Interacción | Escritura en el Excel |
|---|---|---|---|
| R4 Descanso no registrado («EmptyBreak») | `empty(Break Start)` o `empty(Break End)` | Ninguna | Break Start = fecha 12:30 PM; Break End = fecha 1:00 PM. |
| R5 Descanso extendido («BreakGrtr30Min») | BHT no vacío y `float(BHT) > 1` | Tarjeta al supervisor (texto: «más de 45 minutos»): correcto / no correcto | Si la condición `body(tarjeta) = "deny"` se cumple: descanso 12:30–1:00 PM. La condición compara el cuerpo completo de la respuesta con «deny» (el botón envía `approval`); no consta que se haya cumplido alguna vez **(observación de la definición)**. |
| R6 Posibles horas extra («Wrkd-Break») | `HW − BHT ≥ 9` y `Change ≠ "a"` | 1) Colaborador: ¿trabajó horas extra? (1 h; recordatorio al supervisor a los ~15 min; si vence, la pregunta pasa al supervisor). 2) Si «Sí»: cantidad X (colaborador 1 h / supervisor). 3) Coherencia: si `(HW − BHT − 8) − X < −0.5` → corrección (colaborador 1 h / supervisor) y nueva verificación; si sigue incoherente → supervisor decide «Dejar las horas que indicó» / «No guardar». | Coherente: Notes = «X horas extra». Corregida y coherente: Notes = «X horas extra» con el X **de la primera tarjeta**. Incoherente y aprobada: ídem; rechazada: sin escritura. Si la respuesta es «No»: Clock Out = fecha **3:30 PM**. La nota usa la respuesta del colaborador (`Compose`); la cantidad que ingresa el supervisor (`Compose_6`) no se escribe **(deducción de la definición)**. |
| R7 Ausencia de marcación («VacHrsLCS») | `HW − BHT < 9` y entrada **y** salida vacías | Si `DayOff = yes`: ninguna. Si no: supervisor elige Vacaciones / Capacitación / Día Libre / Otro (texto libre). | Feriado: Notes = «Día Libre». Opción: Clock In = Shift Start, Clock Out = Shift End, Notes = «8Hrs LCS/Vacaciones», «Capacitación» o «Día Libre». Otro: Notes = texto escrito. En v6 cada fila nace de una timeCard con entrada, por lo que esta rama solo se alcanza si una fila llega sin entrada ni salida **(deducción)**. |
| R8 Trabajo en feriado («DayOffHrsExtr2») | `HW − BHT < 9`, con marcación y `DayOff = yes` | Ninguna | O = «Horas extras»; Notes = «<HW> Hrs Extras». |
| R9 Jornada incompleta («LessThat8Hrs») | `HW − BHT < 7.5` y `Change ≠ "a"` (no feriado) | 1) Colaborador: ¿horas LCS? (1 h / supervisor). Sí → cantidad (1 h / supervisor). 2) No → ¿horas de capacitación? (1 h / supervisor). 3) No → supervisor: «Usar hora de salida por defecto» / «Lo corregiré manualmente». | LCS: Notes = «X horas LCS». Capacitación: Clock In = «7:00 AM» (solo hora, formato `h:mm tt`), Clock Out = fecha 3:30 PM, Notes = «Capacitación». Decisión del supervisor: Clock Out = fecha 3:30 PM **en ambas opciones** (la acción no evalúa la decisión). |
| R10 Revisado | Toda fila cuya regla R6/R7–R9 terminó sin error | — | Legend = «Revisado». |

Notas de interacción [MOD]:
- Las filas con `Change = "a"` (R1–R3) se saltan R6 y R9, pero pasan por R4/R5 y R7/R8.
- Las reglas leen los valores de la fila tal como estaban al listar la tabla; las escrituras de R4 en la misma iteración no se reflejan en el cálculo de R6/R9 **(deducción de la definición)**.
- Textos de las tarjetas dicen «más de 9 horas» y «menos de 8 horas»; los umbrales son ≥ 9 y < 7.5 [MOD].

---

## 8. Manejo de errores, reintentos y fallos conocidos

### 8.1 Mecanismos de tolerancia (versión final)

| Mecanismo | Dónde | Parámetros | Fuente |
|---|---|---|---|
| `retryPolicy` exponencial | 17 `Update_a_row*` (18 en SUPERVISORES), en los 16 flujos | 6 reintentos, intervalo 30 s, mínimo 30 s, máximo 5 min | [MOD], [REI] |
| Reintento diferido | Cada `Update_a_row*` | Si termina *Failed/TimedOut*: espera 15 min y ejecuta `<acción>_Reintento` (copia con la misma política). Motivo: `retryPolicy` no reintenta errores 4xx (p. ej. 400 «unable to open the workbook»). | [MEM1], [REI] |
| Reintento fijo del Estado final | `Update_file_properties_2` dentro de `Do_until_6` | 90 reintentos cada 1 min; si falla, espera 3 min y repite (hasta 60 vueltas / 24 h) | [MOD] |
| Recordatorio y escalamiento | Tarjetas al colaborador | Aviso al supervisor a los ~15 min sin respuesta; tarjeta al supervisor al vencer 1 h | [MOD] |
| Continuidad tras fallo de pre-revisión | `Delay_7` | Corre con `Apply_to_each_1` *Succeeded* o *Failed* (desde 23/11) | [COR] |
| Filas incompletas | `Filtrar_filas_con_fecha` | La revisión solo recorre filas con *Date* (desde 23/11) | [COR] |
| Vacíos numéricos | Expresiones `float()` con `coalesce(x,'0')`: 11 en INIE-DM, INIE-SM e INIO-CE (comprobado); 13 en SUPERVISORES | Vacío o espacios = «0» (desde 23/11) | [COR] |
| Ruta de error | Revisión fallida | Scripts de cierre + mensaje al supervisor | [MOD] |

### 8.2 Fallos conocidos y correcciones

| Fecha | Flujo(s) | Síntoma | Causa | Corrección (fecha) | Fuente |
|---|---|---|---|---|---|
| 12/10/2026 | INIE-DM | `Update_a_row_1_2`, iteración 19: HTTP 400 «Graph API is unable to open the workbook.» | Libro bloqueado/no disponible (transitorio) | 14/10: reintento exponencial + espera de 15 min + reintento, en los 16 flujos | [MEM1], [REI] |
| desde 05/10/2026 | INIC-AR, INIE-SM | Falla en cada ejecución; suspendidos ~31/10 | INIE-SM: `length(ProximaMarcacion)` sin control de nulos en `Condition_5`. INIC-AR: no consta la acción exacta (su registro tenía Recurrencia vacía al 23/10). | 23/11 (C1): sin ProximaMarcacion o sin correo no arranca; reactivados. Desde el 24/11: 10/10 ejecuciones correctas cada uno. | [CONT], [MEM1], [COR], [PAR] |
| 09/11/2026 | INIE-SUPERVISORES | Falla en `Condition_DayOfWeek0or6` | `int()` de *Date* vacía | 23/11 (C3 + C5) | [MEM1], [COR] |
| 09/11/2026 | INIC-IH | Falla en `MuchasHoras` | `float("")` | 23/11 (C2) | [MEM1], [COR] |
| 31/10, 10/11 y 03/12/2026 | Get_Teams_TimeCards_INI-PY | Ejecución fallida; sin correo | 10/11 y 03/12: `Select_End` (descanso sin hora de fin). 31/10: no consta. | Sin corrección por decisión del usuario | [PAR], [PGR], [MEM1] |
| 30/11/2026 | INIC-IH | Falla la revisión (`Wrkd-Break`), 12:05–12:24 UTC; corren Separador, Excepciones, Excepciones2 y el aviso de error | No consta (no se leyeron las iteraciones). La expresión de `Wrkd-Break` usa `float()` sin la guarda de vacíos de C2 **(observación de la definición)**. | Ninguna al 03/12 | [PAR], [PGR], [MOD] |
| 26/11/2026 (corrida del 30/11) | INI-PY (afecta a los 16) | Una fila con descanso y sin salida se eliminó del reporte | Regla P4 del script DayOff original | 02/12: el script completa la salida y nunca borra esa fila | [MEM1], [DIC], [SAL] |
| permanente | INIO-CE | Nunca procesa | `Condition_5` compara `varFechaProgramada = ""` antes de asignarla | Pendiente de decisión del usuario | [MEM1], [MOD] |

### 8.3 Cómo se diagnosticó
- `pa_get_run` muestra solo la última iteración de un bucle; para ver cada iteración se consulta `/runs/{id}/actions/{acción}/repetitions` de la API de Power Automate (los enlaces de entradas/salidas son SAS y se piden sin token) [MEM1].
- El análisis de diciembre descargó entradas/salidas y repeticiones de las corridas con scripts de solo lectura [DIC: semanas.mjs, diario.mjs, diario_correo.mjs].

---

## 9. Pruebas realizadas

### 9.1 Durante la implementación (hasta octubre)
Pruebas en condiciones reales con los turnos y marcaciones de las secciones y participación de colaboradores y supervisores; hallazgos y ajustes resumidos en la Tabla 18 del informe de avance (junio: consulta directa por Graph; julio: período por recurrencia; 12–14/10: reintentos; octubre: dos flujos con falla) [CONT].

### 9.2 Reintentos (14/10/2026)
`agregar_reintento.cjs` transforma la definición (falla si ya existe la rama); INIE-DM publicado y verificado (carpetas `verif`, `verif2`); réplica a los otros 15 con `replica/preparar.mjs` y `verificar.mjs` [REI]. Resultados de la verificación: no se guardaron en archivo; la memoria registra la publicación en los 16 [MEM1].

### 9.3 Corrección del 23/11/2026
- `transformar.py` aplica C1–C5 con aserciones sobre las expresiones originales de cada flujo (se detiene si no coinciden) [COR].
- `diff.py` compara original/modificado y comprueba paréntesis balanceados en las expresiones cambiadas; `verificar.mjs` compara lo publicado con lo preparado y comprueba la presencia del filtro y de la guarda de correo [COR]. Salidas no guardadas.
- Respaldo de los 16 flujos inmediatamente antes de publicar (13:15–13:18 UTC) [COR: modificado/respaldos].
- Verificación posterior: la definición viva de INIE-DM el 03/12 es idéntica a la preparada [VIVO]. Ejecuciones 23/11–03/12: §10.

### 9.4 Análisis de INI-PY (01–02/12/2026)

**a) Tres corridas semanales AUTO** [DIC: analizar3.py ejecutado el 03/12]

| Semana | HTTP TimeCards | HTTP Shifts | Filas en el Excel antes de la revisión* | Personas |
|---|---|---|---|---|
| 09–15/11 | 82 (HTTP 200, sin nextLink) | 76 | 82 | 21 |
| 16–22/11 | 106 | 95 | 106 | 22 |
| 23–29/11 | 84 | 110 | 83 | 21 |

\* `List_rows_present_in_a_table_1` (después de Fórmulas, DayOff y pre-revisión). La fila faltante del 23–29/11 es la eliminada por la regla P4 original.

**b) Flujo diario vs AUTO por fecha (09–27/11)** [DIC: comparar_diario_auto.py ejecutado el 03/12]

| Fecha | Diario | AUTO | Excel | | Fecha | Diario | AUTO | Excel |
|---|---|---|---|---|---|---|---|---|
| 09/11 | 19 | 19 | 19 | | 19/11 | 22 | 22 | 22 |
| 10/11 | 1 | 1 | 1 | | 20/11 | 20 | 20 | 20 |
| 11/11 | 18 | 18 | 18 | | 21/11 | — | 1 | 1 |
| 12/11 | 20 | 20 | 20 | | 23/11 | 21 | 21 | 21 |
| 13/11 | 19 | 19 | 19 | | 24/11 | 21 | 21 | 21 |
| 14/11 | — | 2 | 3 | | 25/11 | 21 | 21 | 21 |
| 15/11 | — | 3 | 2 | | 26/11 | 21 | 21 | **20** |
| 16/11 | 20 | 20 | 20 | | 27/11 | 0 | 0 | 0 |
| 17/11 | 23 | 23 | 23 | | | | | |
| 18/11 | 20 | 20 | 20 | | | | | |

Resultados: en todos los días con corrida diaria, ambos flujos recibieron **las mismas timeCards** (ninguna solo en uno de ellos). **16** marcaciones tenían la salida vacía en la consulta diaria y con salida en la semanal; **8** de esas salidas quedaron en un día posterior a la entrada (hasta 3 días después). Fines de semana sin corrida diaria (el flujo corre mar–sáb).

**c) Correo diario vs Excel final, fila por fila (09–29/11)** [DIC: comparar_correo_excel.py ejecutado el 03/12]
- **202** filas idénticas.
- **29** diferencias en *Notes*: 27 notas «X Hrs Extras» escritas por el flujo (el correo no tenía nota); 1 nota de Teams **reemplazada** por «8.82 Hrs Extras»; 1 nota de Teams presente en el Excel y no en el correo (agregada después).
- **14** diferencias de salida (la salida apareció después del correo); 2 de ellas con notas «24.43 Hrs Extras» y «24.00 Hrs Extras» por salidas marcadas a la mañana siguiente.
- **5** diferencias de inicio y **6** de fin de descanso: 4 filas con dos descansos en el correo y solo el primero en el Excel; el resto, ediciones posteriores.
- **25** filas solo en el Excel: 19 del 09/11 (la corrida diaria del 10/11 falló) y 6 de fines de semana.
- **1** fila solo en el correo: la del 26/11 eliminada por la regla P4 original.

**d) Corridas del flujo diario descargadas** (03/11–02/12): 22; 21 correctas y 1 fallida (10/11); 20 correos enviados con HTTP 200; 1 día sin marcaciones (27/11, sin correo) [DIC: diario/_resumen.json, *.envio.json].

### 9.5 Script de salida no marcada (02/12/2026)
- **Simulación local** de la tabla (`simular.mjs`) con 8 casos + fila vacía de plantilla (`prueba_bordes.mjs`, reejecutado el 03/12) [SAL]:
  - Original: elimina 2 filas (la de descanso sin salida y la 2.ª fila de descanso); quedan 7, tres de ellas sin salida.
  - Nuevo: completa 4 salidas (2 con fin de turno, 1 con duración habitual 8.5 h → 3:20 PM, 1 con hora de entrada por entrar después del fin de turno), elimina 1 (2.ª fila de descanso), quedan 8; la nota se agrega a una nota previa.
- **Simulación con la semana real** (`prueba_semana.mjs`): resultado no guardado.
- **Prueba en Excel Online** (`prueba_excel.mjs`, flujo temporal con copia de la plantilla, los 5 scripts de preparación, las 84 filas reales de INI-PY 23–29/11, Fórmulas de producción y una copia de prueba del script nuevo) [SAL: resultado_prueba_excel.json]: preparación 5/5 correcta; filas agregadas; Fórmulas 88 filas; script nuevo: **1 salida completada, 4 filas eliminadas, 84 filas** de 21 personas; la fila recuperada quedó con salida = fin de turno 4:30 PM, 8.85 h y nota. Producción de esa semana: 83 filas [DIC]. Limpieza: script de prueba eliminado (HTTP 204); el archivo de prueba no se pudo eliminar en esa corrida (bloqueo de Excel Online) [SAL][MEM1].
- **Publicación** (`aplicar.mjs`): reemplazo del contenido del mismo archivo (mismo id) y lectura de vuelta; el publicado es idéntico al probado [SAL]. `verificar_produccion.mjs`: salida no guardada.

---

## 10. Métricas cuantitativas

| Indicador | Valor | Período / fecha | Fuente |
|---|---|---|---|
| Flujos de revisión automática | 16 (15 secciones + supervisores), todos *Started* | 03/12/2026 | [PAL] |
| Acciones por flujo v6 | 309 (SUPERVISORES 314; INIE-SM 310) | 23/11/2026 | [MOD] |
| Office Scripts por ejecución | 11 distintos (10 ejecuciones por camino) | — | [MOD] |
| Tarjetas adaptables por flujo | 17 con espera de respuesta + 1 tarjeta final + 8 mensajes | — | [MOD] |
| Ejecuciones v6 (secciones) | 525: 456 correctas, 58 fallidas, 10 en curso, 1 cancelada; mediana 0.7 min (p25 0.4, p75 1.1) | 16/09–23/10/2026 | [MEJ] |
| Ejecuciones v6 (supervisores) | 36: 33 correctas, 2 en curso, 1 cancelada; mediana 1.3 min | 18/09–23/10/2026 | [MEJ] |
| Fallidas en 13 flujos de sección + supervisores (sin INIC-AR ni INIE-SM) | 5 de 508 (1.0 %) | 16/09–23/10/2026 | [CONT] |
| Ejecuciones v6 tras la corrección | 174: 164 correctas, 1 fallida (INIC-IH 30/11), 9 en curso (lunes 23/11 y 30/11 de secciones semanales) | 23/11–03/12/2026 | [PAR] |
| Duración de ejecuciones correctas tras la corrección | mínimo ≈ 17 s (INIC-IC 23/11); máximo ≈ 5 min 2 s (INIE-SM 03/12); la fallida del 30/11 duró ≈ 19 min 12 s | 23/11–03/12/2026 | [PAR] |
| Get_Teams_TimeCards_INI-PY | 26 ejecuciones devueltas: 23 correctas, 3 fallidas (31/10, 10/11, 03/12); duración 3 s–83 s | 29/10–03/12/2026 | [PAR] |
| Reporte bajo demanda (v4) | 3 ejecuciones | 28/09–12/10/2026 | [MEJ] |
| Reporte de horas (SIA) | 34 ejecuciones, 29 correctas (85.3 %); mediana 1.0 min | 21/09–23/10/2026 | [MEJ], [CONT] |
| Archivos en la biblioteca | 291 (105 de marcaciones «xlsx», 182 «SIA», 4 sin tipo); por mes: jun 7, jul 25, ago 110, sep 82, oct 67 (hasta el 23/10) | 16/06–23/10/2026 | [MLI] |
| Carpetas en la biblioteca | 2 841 | 23/10/2026 | [MLI] |
| Configuraciones de reporte automático | 7 (5 semanales, 2 sin recurrencia) | 23/10/2026 | [MLI] |
| Usuarios con rol en la app | 22 registros; app compartida con 18 usuarios | 23/10/2026 | [MLI], [APPJ] |
| INI-PY, 3 semanas | timeCards 82/106/84; turnos 76/95/110; filas 82/106/83 | 09–29/11/2026 | [DIC] |
| Comparación correo vs Excel | 202 iguales; 29 notas, 14 salidas, 5+6 descansos distintos; 25 solo Excel; 1 solo correo | 09–29/11/2026 | [DIC] |
| Prueba del script nuevo | 84 filas (vs 83 en producción), 1 salida completada, 4 eliminadas | 02/12/2026 | [SAL] |
| Ahorro de tiempo | **No consta** medición (recomendación pendiente: medir el tiempo de revisión manual previo) | — | [CONT] |

---

## 11. Limitaciones y mejoras pendientes conocidas

1. **Segundo descanso**: Fórmulas lo separa en otra fila y DayOff la elimina; el reporte conserva solo el primer descanso y la fila base queda con `Unpaid Hours` vacío (4 filas en INI-PY 25–26/11) [SAL][DIC].
2. **Salidas en otro día**: una salida marcada a la mañana siguiente produce jornadas de más de 24 h que el flujo anota como horas extra («24.43 Hrs Extras», «24.00 Hrs Extras»); 8 de 16 salidas tardías del análisis quedaron en un día posterior. El completado del 02/12 solo actúa cuando la salida está vacía y usa una ventana de 16 h [DIC][SAL].
3. **Notas «Hrs Extras» que reemplazan notas de Teams**: R1/R2/R3/R8 (y R6, R7, R9) escriben *Notes* completo; se observó 1 nota de Teams reemplazada. Las mismas escrituras pueden reemplazar la nota de «Salida no marcada» agregada por DayOff **(deducción de la definición)** [DIC][MOD].
4. **Filas sin turno publicado**: R1 marca todas sus horas como extra y la fila se salta R6 y R9 [MOD][DIC].
5. **INIO-CE** no procesa nunca (condición de inicio); pendiente de decisión [MEM1].
6. **Get_Teams_TimeCards_INI-PY** falla cuando un descanso no tiene fin (10/11, 03/12); no se modifica por decisión del usuario. La misma expresión de `Select_End` existe en los flujos v6; no consta un fallo de v6 por esa causa [MEM1][PGR][MOD].
7. **Ejecuciones abiertas**: las tarjetas al supervisor no tienen tiempo límite; las ejecuciones de los lunes de secciones semanales seguían «en curso» el 03/12 (las del 23/11, 10 días) [MOD][PAR].
8. **Aviso de error incompleto**: el mensaje no incluye el Id de la fila y, en esa ruta, el Estado del archivo no pasa a «Finalizado» [MOD].
9. **Expresiones sin guarda de vacíos** en `Wrkd-Break`, `LessThat8Hrs`, `HrsWrkd-8-Break-ExtraHrs`, `Condition`, `Compose_4` (C2 solo cubrió el patrón `coalesce(x,'0')`); posible relación con el fallo del 30/11, no verificada [MOD][COR].
10. **Posibles defectos de la definición (no verificados en ejecución)**: R5 compara el cuerpo completo con «deny» y R6 con «approve»; la cantidad corregida o ingresada por el supervisor no se escribe; la decisión del supervisor en R9 fija la salida a 3:30 PM en ambas opciones; R9-capacitación escribe la entrada solo como hora [MOD].
11. **Feriados**: solo 5 fechas fijas en el script DayOff [SAL].
12. **Fechas en UTC** en los filtros de Graph; diferencias en los bordes del día (p. ej. turnos nocturnos y fines de semana) [MOD][DIC].
13. **Sin paginación** en las consultas a Graph ni en «List rows» [MOD].
14. **Restos de prueba en producción**: espera de 10 min `Delay_para_pruebas` y texto «Prueba de nueva funcionalidad» en el aviso al supervisor [MOD].
15. **Recurrencias**: fórmulas de ProximaMarcacion de Bisemanal/Quincenal irregulares (p. ej. Bisemanal: inicio+6 = hoy+2; Quincenal fuera de la rama programada: hoy+7); con Recurrencia vacía el período por defecto es hoy−35 **(deducción de la definición)**; ninguna sección usaba esas recurrencias al 23/10 [MOD][MLI].
16. **Dirección del colaborador** derivada del nombre visible («usuario - …»); un nombre con otro formato rompe el envío **(deducción)** [MOD].
17. **Código fuente**: 9 de los 11 Office Scripts no tienen copia local; su función exacta no consta [MOD][SAL].
18. **App**: estado posterior al 23/10 no verificado; listas de secciones fijas (44 códigos en ReportesAuto, 18 en SIA; «INIC-CA» en lugar de «INI-CA») [MSAPP][APPJ].
19. **Credenciales** del registro de aplicación de Graph embebidas en la acción HTTP de cada flujo [MOD].
20. **Bloqueo de Excel Online** («locked for shared use») tras abrir un archivo [MEM1].
21. **Ahorro de tiempo** sin medir [CONT].

---

## 12. Archivos fuente

| Código | Ruta | Contenido |
|---|---|---|
| [MEM1] | `C:\Users\FABLAB\.claude\projects\D--FLUJOS-OPPS\memory\correctexcel-inie-dm.md` | Memoria: reintentos 14/10, revisión y corrección 23/11, cambio 02/12, plantilla sin AutoTable, bloqueo de Excel |
| [MEM2] | `C:\Users\FABLAB\.claude\projects\D--FLUJOS-OPPS\memory\documentacion-practica.md` | Memoria: alcance del informe, pantallas no documentadas |
| [CONT] | `D:\ClaudeTemp\Anteproyecto\scripts\contenido.py` | Texto del informe de avance (Subproyecto 1, indicadores, hallazgos) |
| [RES] | `D:\ClaudeTemp\Anteproyecto\inventario\resumen_marcaciones.txt` | Resumen de la app (orígenes y controles) |
| [APPJ] | `D:\ClaudeTemp\Anteproyecto\inventario\app_Documentos_de_Marcaciones.json` | Metadatos de la app (23/10) |
| [APP939] | `D:\ClaudeTemp\Anteproyecto\inventario\app_939-INIE-DM.json`, `939-INIE-DM.msapp` | App del formulario 939 (fuera de alcance) |
| [MSAPP] | `D:\ClaudeTemp\Anteproyecto\inventario\Documentos_de_Marcaciones.msapp`, `...\marc_src\Src\*.pa.yaml` | Código Power Fx y orígenes de datos |
| [FM] | `D:\ClaudeTemp\Anteproyecto\inventario\flujos_marc\*.txt / *.json` | Resúmenes y definiciones de flujos de apoyo y versiones anteriores |
| [MEJ] | `D:\ClaudeTemp\Anteproyecto\inventario\metricas_ejecuciones.json` | Ejecuciones 16/09–23/10 |
| [MLI] | `D:\ClaudeTemp\Anteproyecto\inventario\metricas_listas.json` | Conteos de listas y biblioteca (23/10) |
| — | `D:\ClaudeTemp\Anteproyecto\inventario\fallas_v6.mjs`, `metricas_v6.mjs` | Scripts de métricas de octubre |
| [ORIG10] | `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\original_INIE-DM.json`, `...\replica\*__original.json` | Definiciones v6 previas al 14/10 (fechas de modificación) |
| [REI] | `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\agregar_reintento.cjs`, `...\reintento\`, `...\replica\`, `...\respaldos\`, `...\verif\`, `...\verif2\` | Cambio y respaldos del 14/10 |
| [COR] | `D:\ClaudeTemp\marcaciones\correccion-2026-11-23\` (`transformar.py`, `diff.py`, `verificar.mjs`, `analizar_inicio.py`, `inventario_filas.py`, `original\`, `modificado\`, `modificado\respaldos\`) | Corrección del 23/11 |
| [MOD] | `D:\ClaudeTemp\marcaciones\correccion-2026-11-23\modificado\<sección>.json` | Definiciones publicadas el 23/11 (versión final de los 16 flujos) |
| [VIVO] | `D:\ClaudeTemp\InformeFinal\inventario\_aux\actual\CorrectExcel+Message v6 HTTP AUTO INIE-DM__*.json` | Definición viva de INIE-DM descargada el 03/12 (igual a [MOD]) |
| [SAL] | `D:\ClaudeTemp\marcaciones\script-salida\` (`formulas.original.ts`, `dayoff.original.ts`, `dayoff.nuevo.ts`, `*.osts`, `simular.mjs`, `prueba_bordes.mjs`, `prueba_semana.mjs`, `prueba_excel.mjs`, `resultado_prueba_excel.json`, `aplicar.mjs`, `verificar_produccion.mjs`, `respaldo_2026-12-02\`) | Office Scripts y pruebas del 02/12 |
| [TC] | `D:\ClaudeTemp\marcaciones\Get_Teams_TimeCards_INI-PY__*.json` | Definición del flujo diario |
| [LU] | `D:\ClaudeTemp\marcaciones\Listas Unificadas INIE-SUPERVISORES__*.json` | Flujo del entorno predeterminado |
| — | `D:\ClaudeTemp\marcaciones\CorrectExcel+Message v6 HTTP AUTO INIC-IH__*.json`, `...INIE-SUPERVISORES__*.json` | Descargas del 23/11 previas a la corrección |
| [DIC] | `D:\ClaudeTemp\marcaciones\inipy-2026-12-01\` (`analizar3.py`, `comparar_diario_auto.py`, `comparar_correo_excel.py`, `semanas.mjs`, `diario.mjs`, `diario_correo.mjs`, `diario\`, `sem_*\`, carpeta de la corrida del 30/11) | Análisis de diciembre |
| [PAL] | Consulta `pa_list_flows`, entorno IN_Prod, 03/12/2026 | Estado y última modificación |
| [PAR] | Consulta `pa_list_runs`, 03/12/2026 (top 11 por flujo v6; top 40 del flujo diario) | Ejecuciones recientes |
| [PGR] | Consulta `pa_get_run`, 03/12/2026 (Get_Teams_TimeCards_INI-PY 03/12; INIC-IH 30/11) | Acciones fallidas |
| — | `D:\ClaudeTemp\InformeFinal\inventario\_aux\` (`arbol.py`, `det.py`, `cards.py`, `yamlprops.py`) | Scripts de extracción usados para este inventario |

---

## Datos internos (no publicar)

**Entornos**: IN_Prod `9abd7fc3-6832-e290-b7fb-b9274ab38415`; predeterminado `Default-e9d094df-e4a7-405f-aeaf-13ec2fb28cef` (inquilino `e9d094df-e4a7-405f-aeaf-13ec2fb28cef`).

**Propietario** de la app, los flujos y los Office Scripts: cuenta `caejaen@pancanal.com` (id `57af3bf8-3f6b-4d1e-bd25-712cfb81d85e`). Office Scripts en `https://pancanal-my.sharepoint.com/personal/caejaen_pancanal_com`, carpeta `Documents/Office Scripts`.

**Flujos v6 (id)**: INI-CA `b1f7ffd0-3d8a-4eb0-8d67-23464852df8c`; INI-PY `500ed6e2-6048-4208-b2b1-bf495fb3dac6`; INIC-AR `e2c40a76-5c95-46c7-bc34-fd93dae6e513`; INIC-IC `84f7783c-db9d-4fc1-a422-8b83d0359a97`; INIC-IE `1d978bc5-9596-4885-a35c-8cdf11edfde8`; INIC-IH `483922a0-0cb6-4dd7-9902-13bd3ba2a68a`; INIE-DM `3167b5bf-8158-4b48-ac91-8546803166fc`; INIE-EE `50f27aea-e047-41c1-a2a3-28c7b7782a2f`; INIE-SM `7d946d7f-5af0-4925-ba69-dcda253586e8`; INIE-SUPERVISORES `006fbc8c-a804-4eb5-a0b3-5f47f4ef07cd`; INIG-GE `db2bd09a-572b-4a7a-bfaf-f6b21d9d8ff1`; INIG-IG `ac4c8cd9-6f5e-40fc-88b4-f5c70c193e8b`; INIG-LS `8b1e7fe2-22c5-4ab2-bb97-29a1ac1e0957`; INIO-CE `9180b348-1c2e-460d-8f10-fa5892c0b0d1`; INIO-ES `499aa5da-9ca7-4ef0-8c2e-c786db9f6f7f`; INIT-HI `1366e1a5-ae12-4a06-a328-f64f751212a9`.

**Otros flujos**: Get_Teams_TimeCards_INI-PY `905b9f25-d9b9-4d9c-9dc2-ca4a2e06a94b`; CorrectExcel+Message INIE-DM v4 HTTP `72945964-f3c3-4e02-9bed-e46c804bf954`; GetEmployeeID - Julian `28af1880-ab2b-48d9-9536-8c833ef3cdc4`; FlujoReporteSIA `3320baf2-c043-41df-983a-da2307a159f6`; FlujoReporteSIA-AUTO `8428c0ce-45d8-46a5-9faa-1277b25b37b3`; HTTP request `0bd2b9d2-e0ba-4ae0-a47f-c32d094cf30b`; descargaarchivo `f17a6ecf-8389-406a-bd85-89d9da7704bd`; v1 HTTP AUTOMÁTICO `4d1679ed-46a0-415e-8ff4-fd530d3ed5ee`; INIE-DM v3 `b661a83d-61cd-4b18-9a31-efb54006f839`; INIE-EE v3 `0efa99c9-2166-44f5-b8c3-52a16326bf6a`; INIE-SM v3 `22408295-11db-49a5-8575-38ce2eeb2054`; INIE-SUPERVISORES v4 `b2607cff-dfbb-40e1-9b6c-0d554386fd25`; CorrectExcel+Message `3c8cb421-64cd-4e09-98b1-d0637dacb61f`; Listas Unificadas INIE-SUPERVISORES `cc42de76-40d8-477b-9e35-832ee7d0c4b6` (entorno predeterminado).

**Apps**: Documentos de Marcaciones `be5869e3-ad0b-4242-b787-964e1f7e8a53`; 939-INIE-DM `7185c895-2909-49a7-b48f-22234316fe52`.

**Sitio y listas** (`https://pancanal.sharepoint.com/sites/InventariodeEquipo`): SupervisoresMarcaciones `0ab1c211-1d69-49b0-96d8-8d9b5315d457`; Prueba Marcaciones (biblioteca) `048d6a69-b029-4932-81d3-030e917ce524`; Supervisores-marcaciones `f21f7946-8f50-4d47-8140-40ca250260b2`; Shifts Colaboradores `e2ae49d9-8649-444f-8859-fa5caa0105dc`; lista SIA `8b058874-06cc-490e-acc1-05fa8658cfc6`; Listas Unificadas: origen `74c28b86-d3e3-4e96-83a7-f8ca0996e1a7`, destino `09caf505-4899-4842-b154-8e92c0345738`. Plantilla: `/Shared Documents/Templates/marcacionesTemplate.xlsx`. Excel (Graph): sitio `pancanal.sharepoint.com,d2fa0199-ea48-4ff3-a4bc-5cd0b19d3d58,44963e75-9a74-4de8-b9fc-89657d391cfc`, drive `b!mQH60kjq80-kvFzQsZ09WHU-lkR0muhNufyJZX05HPxpao0EKbAySYHTAw6RfOUk`. Carpeta de prueba del 02/12: `/Prueba Marcaciones/_PRUEBA_salida_no_marcada`.

**Sitio de pruebas** `https://pancanal.sharepoint.com/sites/TestTeam`, lista `96013196-820a-451b-aa11-a0335b891e65` (filtro `Title eq 'Supervisor INI-PY'`). Destinatario fijo del correo diario de INI-PY: `MMora@pancanal.com`.

**Equipos de Teams (varIdTeam)**: INIC-IC `c556826d-9214-4888-abbc-60dbb627d4dc`; INI-CA1 `0ae65816-1fc8-45cd-b7e9-6f78deb82196`; INIC-AR `3b341b92-d2c8-49c3-a85a-b86e6671510f`; INI-CA `7a1bf757-b63c-4ef2-935c-c6fc5f54d0fa`; INIC-IE `a002c48f-02db-4503-9c71-5d5560cdb4b4`; INIC-IH `528b6433-03a1-4bfb-a833-5bf98d9effab`; INIE-DM `44eb3086-bf55-4947-ac4a-a185fb3d010a`; INIE-EE `0b13afbb-d0d5-4acb-996c-687e3f1ba467`; INIE-SM `7be3eca2-2926-4223-b798-dde16f593532`; INIG-GE `64b9c816-8f37-4d64-943c-8804974d25ca`; INIG-IG `94e0ff74-69ea-40f2-b80c-777ad8fb9240`; INIG-LS `617582fb-9612-4661-8fea-a832b5e789d6`; INIO-CE `176ba384-b1b6-405f-afa2-93e414442cca`; INIO-ES `4277a66c-9de0-4f4d-b87c-d25e80d80743`; INIT-HI `53dee508-cf81-4709-b475-9b34f7d940ae`; INI-PY `95e77d9e-7ce8-4259-85b4-66edba54aa45`; INIE-SUPERVISORES `9d0634e2-3adf-4f32-a261-57badf8be63d`. Equipos que usan DuplicadosSupervisores: `16f29690-079e-4af3-b3cf-c0c8d60b7ede`, `9d0634e2-…` (INIE-SUPERVISORES), `9b0b0e38-ca3d-43aa-880d-3493fc6ba432`, `ae6020d1-b00e-4d44-9262-1aaf97968719`.

**Office Scripts (id de OneDrive)**: Script7 `01ZI33NMAO7WC5476CJRC3LGY2ZJ7XEYGV`; Idioma `01ZI33NMC6KHAXSNX7FBDKB5C6IW4E72ZG`; Idcolumn `01ZI33NMEO4YTXD5CCHBG3OMNIRDF5OL3R`; DíasLibres `01ZI33NMCZRCSIPIYTINFJKL3XZDZWZKP7`; Duplicados `01ZI33NMGEE7RM4VYKB5GLTT5LXMCDUD33`; DuplicadosSupervisores `01ZI33NMG6SC64WBQJ7FCIUMNKN7VSPPQW`; Fórmulas `01ZI33NMC4TVUGJNDHZFHKJGROYKAGAIHS`; DayOff+ID+Change+ErrorMarcaciones `01ZI33NMCSZ2THJJGDKBH2SKFFHLG7VEWG`; Separador `01ZI33NMFVBDSRQVYPGZFKXEY3OU2CEZVN`; Excepciones `01ZI33NMG5Z72HMQVLIJHLKMVI4T64HOC5`; Excepciones2 `01ZI33NMEQPN6XPKBOGBGLVJ63YWVC3JX2`.

**Ejecuciones citadas**: Get_Teams_TimeCards_INI-PY 03/12 `08584053076851098435820160484CU27`; INIC-IH 30/11 `08584055665855690924866269141CU03`; INI-PY semanales: 09–15/11 `08584067764856855240572665419CU04`, 16–22/11 `08584061716850379359809364921CU26`, 23–29/11 `08584055668846526182299389184CU04`.

**Graph**: autenticación de aplicación (cliente-credencial) definida dentro de cada acción HTTP; el id de cliente y el secreto no se transcriben aquí.
