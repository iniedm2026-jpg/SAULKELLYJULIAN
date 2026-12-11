# Inventario técnico de la solución OPP-S — versión final

Inventario elaborado el 03/12/2026 a partir de las fuentes de solo lectura indicadas en la sección 12. Solo contiene hechos verificados en esas fuentes. Cuando un dato no aparece en ellas se indica «no consta». Las horas se dan en UTC (sufijo Z o «UTC»); la hora de Panamá es UTC−5.

**Códigos de fuente usados en el texto** (rutas completas en la sección 12):

| Código | Fuente |
|---|---|
| [APP] | Código fuente de la versión final de la app: `app_actual\20261201T160949Z\Src\*.pa.yaml` |
| [MSAPP] | Paquete `.msapp` de esa versión: `Properties.json`, `Header.json`, `References\DataSources.json`, `AppCheckerResult.sarif` |
| [FLU] | Definiciones de los 17 flujos descargadas el 03/12/2026 con `pa_get_flow` (solo lectura) |
| [LST] | `pa_list_flows` del entorno de producción, 03/12/2026 (estado y última modificación) |
| [RUN] | `metricas_ejecuciones_opps.json`: historial de ejecuciones leído el 03/12/2026 (solo lectura) |
| [VER08] / [VER09] / [META09] | Listas de versiones y metadatos de la app en los respaldos del 30/11 y del 01/12 |
| [BKP] | Respaldo de SharePoint del 26/10/2026 («backup final»): esquemas de campos y resumen de listas |
| [ANA] | `03_Analisis\01_Analisis_SharePoint_OPPS.md` (análisis del 26/10/2026) |
| [LEEME] / [BRIEF] | `LEEME_ENTREGA.md` y `BRIEF.md` de la entrega final de octubre |
| [DIF] | Comparación propia, control por control, de las versiones publicadas descargadas en `app_actual` (script `difapp.py`) |
| [MEM-…] | Memorias del proyecto (`opps-*.md`, `correos-mail-power-automate.md`) |
| [MAN] | Manual de usuario final `Manual_usuario_OPP-S.pdf` (41 págs.) |
| [DXF] / [ZIP] | Fuentes de los Office Scripts `DxfASvg.ts` y `OfficeScript_CrearZipHtml.ts` |
| [CORREOS] | `envios_30d.json` (correos enviados en 30 días, medido el 23/11/2026) |
| [ANTE] | Inventario del informe de avance de octubre (`metricas_ejecuciones.json`, `metricas_listas.json`, `contenido.py`) |

---

## 1. Propósito, roles y ciclo de vida

### 1.1 Propósito

OPP-S gestiona la revisión colaborativa de plantas arquitectónicas entre el equipo de diseño eléctrico/electrónico (sección «INI» en la app) y la Unidad de Sistemas de Protección y Evaluación de Riesgo (sección «OPPS»). El equipo de diseño registra la planta con sus planos (imágenes o PDF) y una fecha de vencimiento. OPP-S asigna un especialista, que marca sobre los planos los dispositivos de seguridad (control de acceso, alarma, video) con una simbología estándar y deja un comentario por imagen. El equipo de diseño aprueba o rechaza cada imagen con su motivo. Al cerrar, el sistema genera un documento consolidado (o de rechazo) en HTML, lo convierte a PDF, lo adjunta al proyecto y a la trazabilidad y lo envía por correo. Cada cambio de estado queda registrado en la lista de trazabilidad con copias de los archivos y de los comentarios. [MAN págs. 3–4], [APP], [FLU]

### 1.2 Roles de usuario

El rol se obtiene de la lista **OPPSencargados**, columna `Seccion` (opciones OPPS, INI, Admin [BKP]). Una persona puede tener varias filas, por ejemplo OPPS y Admin. `App.OnStart` consulta cada rol por separado [APP App.pa.yaml]:

- `varEsAdmin`: existe una fila con su correo y `Seccion = "Admin"`.
- `varEsOPPS`: existe una fila con `Seccion = "OPPS"`.
- `varEsINI`: existe una fila con `Seccion = "INI"`.
- `varUserUnidad`, la «unidad de trabajo»:
  - Para un Admin: «OPPS» si también es OPPS; si no, «INI» si tiene fila INI; si no, «Admin».
  - Para los demás: el `Seccion` de la primera fila con su correo.

| Rol | Cómo se identifica | Qué hace en la app | Fuente |
|---|---|---|---|
| **Encargado INI** (diseñador del equipo INIE-EE) | Fila `Seccion = INI`; en cada proyecto, columna `Encargado_INI` | Crea el proyecto, con supervisor y, opcionalmente, especialista. Aprueba o rechaza cada edición con su motivo. Consolida la documentación. Puede eliminar un proyecto suyo mientras sea «nuevo». Consulta la trazabilidad. | [APP scrInicio, srcCrear], [MAN 1.2] |
| **Supervisor OPP-S** | Fila `Seccion = OPPS`; en el proyecto, `Supervisor_OPPS` (se elige al crear) | Recibe la planta y asigna al especialista («Asignar especialista»). Cualquier usuario con unidad OPPS ve esa acción en los proyectos que tiene visibles. | [APP lblAccionesInicio], [MEM-pp10] |
| **Especialista OPP-S** | Fila `Seccion = OPPS`; en el proyecto, `Encargado_OPPS` | Edita las imágenes y las páginas de PDF con el editor de marcas. Agrega adjuntos durante la revisión. Finaliza la revisión, corrige lo rechazado y lo reenvía. | [APP], [MAN B3–B7, B10] |
| **Administrador** | Fila `Seccion = Admin` | Ve un combo para mirar los proyectos de cualquier encargado: «(Mis proyectos)», «(Todas las personas)» o una persona. Puede eliminar proyectos nuevos. Sus acciones de trabajo dependen de su unidad OPPS o INI. | [APP cmbPersonaAdminInicio, btnEliminarInicio], [LEEME §1] |
| **Usuario no registrado** | Sin filas en OPPSencargados | Ve el botón «Crear nuevo proyecto», cuyo `Visible` es `varEsINI` o no tener ninguna fila. No ve proyectos, porque la galería filtra por sus columnas de persona. | [APP btnActualizarInicio_2.Visible, Gallery2.Items] |
| **Sistema** (flujos automáticos) | Conexiones del propietario de los flujos | Trazabilidad, conversión de PDF, consolidado en PDF, días faltantes y avisos. | [FLU] |

La pantalla «Símbolos del editor» (`btnSimbolosInicio`) no tiene propiedad `Visible`, así que la ven todos los usuarios. Pueden crear símbolos OPPS e INI. [APP], [MEM-pp17]

**Proyectos visibles en Inicio** (`Gallery2.Items`): el usuario ve un proyecto si su correo coincide con:

- `Encargado_INI: Email`;
- `Supervisor_OPPS: Email`;
- o está contenido (operador `in`) en `Encargado_OPPS: Email`.

Un Admin con una persona elegida ve los proyectos en que esa persona aparece en cualquiera de esas columnas o en «Creado por». Con «(Todas las personas)» ve todos. [APP]

### 1.3 Estados del proyecto

`OPPSproyectos.Estado` es de tipo Elección (Choice) con 6 valores [BKP esquema_campos.json; DataSources.json de la versión final]:

| # | Estado | Significado y siguiente responsable |
|---|---|---|
| 1 | Pendiente por asignar especialista | Proyecto recién creado sin especialista. El Supervisor OPP-S debe asignarlo. |
| 2 | En revisión | El Especialista OPP-S marca los dispositivos y finaliza. |
| 3 | Pendiente aprobación | El Encargado INI evalúa cada edición. |
| 4 | Comentarios rechazados | El Especialista OPP-S corrige las imágenes rechazadas y las reenvía. |
| 5 | Pendiente de aprobación posterior a rechazo | El Encargado INI evalúa solo lo no aprobado antes. |
| 6 | Completado | Ciclo cerrado; consolidado disponible. |

La app también reconoce los textos «Pendiente a aprobación posterior a rechazo» y «Pendiente de nueva aprobación posterior a rechazo». Aparecen en listas fijas de `lblAccionesInicio`, `Combobox3`, `Button3` y `Label14`, pero no son opciones de la columna. [APP], [BKP]

La lista de trazabilidad registra además el estado textual «Adjunto agregado por OPPS». No es un estado del proyecto: es el registro que crea la app al agregar adjuntos (PP-16). [APP frmAgregarAdjOPPS.OnSuccess]

### 1.4 Transiciones

| Desde → Hacia | Quién (rol) | Control de la app | Flujo que escribe el estado | Otros cambios | Correo |
|---|---|---|---|---|---|
| (alta) → Pendiente por asignar especialista | Encargado INI (o no registrado) | `srcCrear.btnGuardarCrear` y luego `Timer1` | **OPPScreateFolderProy** (`Create_item`) | Crea `No`, `Descripcion`, `Recibido_OPPS` (hoy), `Fecha_vencimiento`, `Dias_Faltantes`, `Supervisor_OPPS`, `Encargado_INI`, `ConceptualFinal` y `Seguimiento` = «Entregado al Supervisor en OPPS.». Crea la carpeta del proyecto. `Timer1` sube los archivos con **OPPSpreCreateMultiples**. | Sí: «Nueva Planta Arquitectónica Asignada para Revisión» (INI y supervisor) |
| Pendiente por asignar especialista → En revisión | Supervisor OPP-S (unidad OPPS, acción «ASIGNAR») | `btnAccion1Inicio` y `btnCrearEncargado_1` | **OPPScreateEncargado** | Registra o actualiza al especialista en OPPSencargados (**OPPScreateSupEncargados**) y escribe `Encargado_OPPS`. | Sí: «Encargado Asignado» (supervisor, especialista, INI) |
| (alta) → En revisión, en un solo paso | Encargado INI que elige especialista al crear (PP-10) | `srcCrear.Timer1`, después de subir los adjuntos | **OPPScreateEncargado** | Igual que la fila anterior. | Ambos correos |
| En revisión → Pendiente aprobación | Especialista OPP-S (acción «FINALIZAR»; requiere al menos un `.svg` del proyecto en el repositorio) | `btnAccion1Inicio` («Finalizar revisión») | **OPPSfinalizarRevisión** | `Devuelto_OPPS` = hoy. Adjunta a la trazabilidad los informes de edición. | Sí: «Espera de aprobación» |
| Pendiente aprobación → Completado | Encargado INI: todo «Aprobar» | `Button3` («Consolidar documentaciones») y `Button3_1` («Enviar y guardar») | **OPPSguardadofinal** | La app escribe en OPPScomentarios `AprobadoRechazado`, `ComentarioRechazado` y `EstadoAnterior`. Opcionalmente **OPPSinformeAdjunto** («revision»). Se genera el HTML del consolidado y, después, **OPPSconsolidadoPDF**. | Sí: «Planta Arquitectónica Completada» (lo envía OPPSconsolidadoPDF) |
| Pendiente aprobación → Comentarios rechazados | Encargado INI: al menos un «Rechazar», con motivo obligatorio | `Button3` («Notificar observaciones») y `Button3_1` | **OPPSguardadofinal** | Se genera el HTML de rechazo y, después, OPPSconsolidadoPDF. | Sí: «Planta Arquitectónica Rechazada», con los motivos |
| Comentarios rechazados → Pendiente de aprobación posterior a rechazo | Especialista OPP-S («Corregir rechazados» > «Modificar» > «Editar»: guarda encima del mismo archivo) y luego «Reenviar a aprobación» | `Button2_6`, `Button5_1`, editor, `btnAccion1Inicio`/`btnAccion2Inicio` | **OPPSfinalizarRevisión** (rama de rechazo) | `Devuelto_OPPS` = hoy. Adjunta los informes de corrección. | Sí: «Espera de aprobación» (texto de reenvío) |
| Pendiente de aprobación posterior a rechazo → Completado / Comentarios rechazados | Encargado INI; solo evalúa lo no aprobado antes | Igual que arriba | **OPPSguardadofinal** | Igual que arriba. | Igual que arriba |
| Pendiente por asignar especialista → (eliminado) | Encargado INI del proyecto o Admin; solo sin especialista ni comentarios | `btnEliminarInicio` y `ctnConfirmarEliminar` | **OPPSeliminarProyecto** | Envía a la papelera de reciclaje el proyecto y sus carpetas y archivos. | No |
| Cualquier cambio de `Estado` | Sistema | — | **OPPStrazabilidad** (sondeo cada 1 min) | Crea un registro en «OPP-S trazabilidad» con copias de los archivos. | No |

Fuentes: [APP], [FLU].

### 1.5 Acciones que ve cada rol según el estado

`lblAccionesInicio` (oculto) arma un código «acción1|acción2» que determina los botones de cada tarjeta [APP]:

| Condición | Código | Botones |
|---|---|---|
| Unidad OPPS, estado 1 y sin especialista | `ASIGNAR\|` | «Asignar especialista» |
| Unidad OPPS, «En revisión» | `FINALIZAR\|COMENTARIOS` (COMENTARIOS solo si hay comentarios) | «Finalizar revisión» y «Ver comentarios» |
| Unidad OPPS, «Comentarios rechazados» | `COMENTARIOS\|FINALIZAR` | «Corregir rechazados» y «Reenviar a aprobación» |
| Unidad INI, en aprobación (4 variantes) y con comentarios | `COMENTARIOS\|` | «Aprobar / rechazar» |
| «Completado» | `CONSOLIDADO\|COMENTARIOS` | «Ver consolidado» (abre el adjunto `{No}_Consolidado.*`) y «Ver comentarios» |
| Otro caso con comentarios | `COMENTARIOS\|` | «Ver comentarios» |

Cada tarjeta tiene además estos botones fijos:

- «Ver adjuntos» o «Editar adjuntos»: «Editar» si la unidad es OPPS y el estado es «En revisión» o «Comentarios rechazados».
- «Ver trazabilidad».
- «Ver en Sharepoint».
- «Eliminar proyecto»: solo en proyectos nuevos, para su Encargado INI o un Admin.

### 1.6 Responsable de la siguiente acción en los avisos diarios

Los flujos OPPSdiasFaltantesDiario y OPPSdiasfaltantes eligen al destinatario principal según el estado [FLU]:

| Estado | Destinatario principal | En copia |
|---|---|---|
| Pendiente por asignar especialista | Supervisor | Especialista e INI |
| En revisión o Comentarios rechazados | Especialista (supervisor si no hay especialista) | Los otros dos |
| Estados que empiezan por «Pendiente» (aprobación) | INI (supervisor si no hay INI) | Los otros dos |
| Otros | Supervisor, especialista e INI | — |

---

## 2. Versión final e historial

### 2.1 Identificación de la versión final

| Elemento | Valor | Fuente |
|---|---|---|
| App de lienzo | «OPP-S», entorno de producción (IN_Prod) | [META09] |
| Versión final publicada | **20261201T160949Z**: `appVersion` 2026-12-01T16:09:49Z (11:09 en Panamá). `LastSavedDateTimeUTC` 01/12/2026 16:09:47. | [APP] version.json, [MSAPP] Header.json, [MEM-pp18] |
| Descripción de la app | «Aplicación OPP-S versión 222. Con edición de símbolos y agregar adjuntos.» | [MSAPP] Properties.json |
| Creación de la app actual | 2026-09-29T16:19:51Z | [META09] |
| Versiones registradas | Al menos 234; al menos 163 publicadas. El respaldo del 30/11 lista 229 versiones (159 publicadas) hasta 2026-11-30T19:16Z. Después hubo 4 publicaciones (30/11 21:25Z y 22:17Z; 01/12 12:25Z y 16:09Z) y 1 autoguardado (01/12 12:28Z). Entre respaldos pudo haber autoguardados no listados. | [VER08], [VER09], [MEM-pp18] |
| Flujos | 17 flujos OPPS en producción, todos en estado *Started* al 03/12/2026 | [LST] |
| Último flujo modificado | OPPSdxfASvg, 2026-12-01T15:51:16Z | [LST] |
| Manual de usuario | 41 páginas (01/12/2026) | [MAN] |
| Paquete de la app | No está en una solución (`almMode: Environment`). Las pantallas se entregan como YAML para pegar en Studio. | [META09], [MEM-forma-de-trabajo] |

### 2.2 Versiones por mes

Fuente: [VER08], hasta el 30/11 19:16Z.

| Mes | Versiones | Publicadas |
|---|---|---|
| Septiembre 2026 | 22 | 8 |
| Octubre 2026 | 155 | 108 |
| Noviembre 2026 (hasta 30/11 19:16Z) | 52 | 43 |
| 30/11 (resto) y 01/12 | ≥5 | 4 |

### 2.3 Línea de tiempo

La numeración «PP-n» empieza en PP-5. Para **PP-1 a PP-4 no consta** ninguna referencia en las fuentes. La tabla de abajo es el historial verificable.

| Fecha | Iteración | Cambios | Publicación / versión | Fuente |
|---|---|---|---|---|
| 03/08/2026 | Antecedente | Se crea la app anterior «OPPS», sin uso compartido (0 usuarios) y sustituida por OPP-S. | — | [ANTE] app_OPPS.json |
| 04–10/08/2026 | Primeros flujos | OPPSpdf (04/08), OPPSgetImg (07/08), OPPSgetPdf (10/08). | — | [ANTE] flujos_opps |
| 21/08/2026 | SharePoint | Sitio OPPS; listas OPPSproyectos y OPPSencargados; biblioteca OPPSrepositorio. | — | [BKP] inventario_sitio.json, [ANTE] metricas_listas.json |
| 02–28/09/2026 | Flujos del ciclo | OPPScreateSupEncargados (02/09), OPPScreateFolderProy y OPPScreateMultiples (07/09), OPPSdiasfaltantes (14/09; manual), OPPSguardadofinal (15/09), OPPScreateEncargado (22/09), OPPSfinalizarRevisión (25/09), OPPSpreCreateMultiples (28/09). Listas OPPScomentarios (14/09) y OPPSadjuntosFinales (15/09). | — | [ANTE] |
| 29/09/2026 | App OPP-S | Primera versión de la app actual, con 5 pantallas: inicio, creación, editor de imágenes, editor de PDF y trazabilidad. | v1 20260929T161951Z | [VER08], [ANTE] contenido.py |
| 07–09/10/2026 | Trazabilidad y consolidado | OPPStrazabilidad, reconstruido el 08/10, con la lista «OPP-S trazabilidad». OPPSconsolidadoPDF (09/10): HTML → ZIP (Office Script) → PDF (Adobe). OPPSguardadofinal pasa a guardar solo el HTML. Se corrige OPPScreateSupEncargados, que cambiaba el rol de quien ya era OPPS. | — | [MEM-proyecto-ids], [ANTE] |
| 20/10/2026 | Corte del informe de avance | Última versión incluida en el informe de avance. | 20261020T155744Z | [ANTE] |
| 26–28/10/2026 | **Entrega final** | Ver la tabla de 2.3.1. | 26/10 175905Z; 27/10 132840Z y 175859Z; 28/10 v3 133431Z … v7 191132Z | [LEEME], [MEM-entrega-final], [VER08] |
| 28/10–12/11/2026 | Ajustes aplicados por el usuario | Hay 7 publicaciones el 12/11 (versiones 179–185). Cambian:<br>• los `OnSelect` de guardado del editor (v8: corrección de rechazados con el mismo nombre);<br>• `btnEditarPagina_3`;<br>• el cuadro de reemplazo de `scrInicio`: `Button5` oculto y textos;<br>• `btnActualizarInicio_2.Visible`. | 20261112T160133Z (185) | [DIF], [VER08] |
| 18–19/11/2026 | **PP-5** | • Tipo de diseño con 3 opciones (Diseño conceptual, Diseño final ACP, Diseño final contratista); la columna `ConceptualFinal` cambia a esas 3 opciones el 19/11.<br>• Eliminar proyecto nuevo (flujo nuevo OPPSeliminarProyecto).<br>• Filtro por defecto de Inicio: no completados de cualquier año; primero los nuevos y los rechazados.<br>• Informe adjunto opcional (flujo nuevo OPPSinformeAdjunto). | 20261119T190015Z (192) | [MEM-pp5], [DIF] |
| 19/11/2026 | **PP-6** | • Cuadro de confirmación para eliminar.<br>• Informes en los correos, como adjuntos del proyecto y en la trazabilidad.<br>• Flujos actualizados: OPPSinformeAdjunto, OPPSfinalizarRevisión y OPPSconsolidadoPDF.<br>• `scrTrazabilidad` muestra los informes de cada paso (`htmlInfTraza`). | 194–196 (19/11) | [MEM-pp6], [DIF] |
| 19/11/2026 | **PP-7** | Tamaño mínimo de símbolo de 8 a 2 px; piso de dibujo de 4 a 2 px (11 líneas del editor). | No consta el número exacto (publicaciones 197–201 del 19/11) | [MEM-pp6] |
| 19/11/2026 | **PP-8** | Corrige 2 fallas halladas en una prueba real (proyecto 163, ciclo en 4 min):<br>• OPPSfinalizarRevisión toma los comentarios de la vuelta al finalizar y busca el registro con un margen de −1 min;<br>• OPPSconsolidadoPDF solo toma los informes posteriores a la revisión anterior. | Solo flujos | [MEM-pp6] |
| 20/11/2026 | **PP-9** | • OPPSdiasfaltantes se reescribe: diario a las 6:50, no cambia `Estado` y envía un aviso URGENTE con ≤5 días o vencido.<br>• OPPSdiasFaltantesDiario pasa de 7:30 a 6:40.<br>• Manual de usuario de 27 págs.<br>• Botones Tutorial y botón «Ver en Sharepoint» en Inicio. | 20261120T145914Z | [MEM-pp6], [MEM-manual], [DIF] |
| 23/11/2026 | Correos por conector Mail | Todos los correos OPPS (6 flujos) pasan de Outlook (SendEmailV2) al conector Mail (SendEmailV3). Ese día se corrige `cc: null` (17:17Z). Portada nueva del manual. | Solo flujos | [MEM-correos], [LST] |
| 24/11/2026 | **PP-10** | Especialista OPP-S opcional al crear (`srcCrear`); respaldo completo. | 20261124T184641Z | [MEM-pp10], [MEM-pp11] |
| 24/11/2026 | **PP-11** | Símbolos administrables: lista OPPSsimbolos, pantalla `scrSimbolos` y códigos `s\|forma\|letra\|color\|marca`. | 20261124T221611Z (222) | [MEM-pp11] |
| 26/11/2026 | **PP-12** | 22 símbolos estándar en blanco y negro con halo, en carpetas: Control de acceso 10, Alarma 10, Video 2. | 20261126T171441Z (223) | [MEM-pp12] |
| 26/11/2026 | **PP-13** | Los 8 símbolos «de siempre» pasan a «Otros símbolos»; el nombre ya no se encima; zoom hasta 1200 %; papelera en «Editadas». | 20261126T194400Z (224) | [MEM-pp13] |
| 26/11/2026 | **PP-14** | «Otros símbolos» siempre incluye los 8 de siempre (`colSimOtros`). | 20261126T201812Z (225) | [MEM-pp14] |
| 26/11/2026 | **PP-15** | Ancho de los íconos de galería, porque Studio dejaba `Width = 1`. | Incluida en 20261126T223344Z (226), verificado en el código | [MEM-pp15], [APP] |
| 26–30/11/2026 | **PP-16** | OPPS agrega adjuntos PDF/JPG/PNG durante la revisión (`_Adjuntado_OPPS`, registro en la trazabilidad). | 20261130T191559Z (228) | [MEM-pp16], [DIF] |
| 30/11–01/12/2026 | **PP-17** | Grupos y símbolos oficiales SVG desde `scrSimbolos` (69 controles nuevos); columnas `Clase`, `Grupo`, `Dibujo` y `Gira`; último pegado del editor. | 20261130T212559Z, 221735Z y 20261201T122528Z | [MEM-pp17], [DIF] |
| 01/12/2026 | **PP-18** | Símbolos oficiales desde AutoCAD (.dxf): flujo OPPSdxfASvg y Office Script DxfASvg. Manual de 41 págs. | **20261201T160949Z (final)** | [MEM-pp18], [DIF] |

#### 2.3.1 Entrega final de octubre (26–28/10/2026)

Requisitos del usuario según [BRIEF] y lo hecho según [LEEME §1] y [MEM-entrega-final]:

**Flujos**

1. **Flujo diario nuevo OPPSdiasFaltantesDiario**:
   - actualiza `Dias_Faltantes` sin tocar `Estado`;
   - envía un recordatorio semanal, uno «con atraso» y uno «falta una semana» con importancia alta.
2. **Correos de cambio de estado**: asunto con «[ESI]» y enlace a la app.
3. **Correcciones en producción** [LEEME §5]:
   - OPPScreateFolderProy fallaba en el 100 % de las ejecuciones;
   - OPPSguardadofinal falló con un comentario `null` (proyecto 145);
   - había un estado inexistente en OPPSfinalizarRevisión;
   - OPPScreateSupEncargados podía quitar el rol Admin;
   - los contadores de Inicio salían en 0 y el orden por texto ponía «9» después de «52».
4. **Publicación**: 6 flujos publicados el 27/10 a las 7:14 (Panamá).
5. **«Rechazado» en rojo oscuro #A4262C** en el correo y en el informe (28/10, 12:12 en Panamá).

**App**

1. **Plazo al crear**: de 5 a 21 días (3 semanas).
2. **Zoom de solo vista** en el editor.
3. **Símbolos**: nuevo «Lector biométrico»; las cámaras pasan a llamarse «Cámara fija» y «Cámara PTZ».
4. **«Crear nuevo proyecto»**: el 26/10 se entregó solo para OPPS; el 27/10 se cambió a solo INI.
5. **Combo Admin**: lista a todos los encargados.
6. **Editor en una sola pantalla**:
   - reglas cian y temporizador de 500 ms para mover;
   - herramienta «Mover»;
   - «Deshacer» con historial;
   - leyenda como objeto;
   - tamaño de símbolo con flechas.
7. **Versiones del editor del 28/10**:
   - v4: nunca guardar con un nombre existente;
   - v5–v7: los objetos se recuperan al reabrir un SVG; el montaje se hace al llegar la descarga;
   - v8: al corregir un rechazado se guarda encima, con el mismo nombre.

---

## 3. Arquitectura

### 3.1 Capas y componentes

| Capa | Componentes | Detalle |
|---|---|---|
| Presentación | Power Apps (app de lienzo «OPP-S») | 6 pantallas y 537 controles en YAML (ver 5.0). Diseño 1366 × 768, horizontal. Límite de filas no delegables: 500. `powerfxv1 = false`. `usenonblockingonstartrule = true`. `supportcolumnnamesasidentifiers = true`. `errorhandling = true`. `delayloadscreens = true`. [MSAPP Properties.json] |
| Conectores de la app | SharePoint, Power Automate (Logic flows) y Office 365 Users | Office 365 Users se usa en `SearchUser` para buscar personas al registrar supervisor o especialista. Evaluación DLP «Compliant». Conectores estándar (`usesPremiumApi = false`). [META09], [APP] |
| Orquestación | Power Automate: 17 flujos | 12 se invocan desde la app (PowerApps V2) y 5 son automáticos: 3 por SharePoint y 2 por recurrencia (ver 6.0). [FLU] |
| Datos y documentos | SharePoint, sitio «OPPS» | 6 listas y 2 bibliotecas propias, más la biblioteca «Documents» (plantillas, logo y manual). [BKP], [MSAPP] |
| Procesamiento | Office Scripts en Excel Online (Business), acción «Ejecutar script» (RunScriptProd) sobre el libro `/Plantillas/OPPSzip.xlsx` del sitio | **CrearZipHtml**: HTML → ZIP con `index.html`. **DxfASvg**: DXF → SVG. El script DxfASvg está guardado en el OneDrive del propietario. [FLU], [MEM-pp18] |
| Conversión de documentos | Adobe PDF Services | `ExportPDFToImage` (PDF → PNG por página, en ZIP) y `CreatePDFFromStaticHtml` (ZIP con HTML → PDF A4). [FLU] |
| Notificación | Conector «Mail» (correo de notificación de Power Automate), acción SendEmailV3 | Desde el 23/11/2026 sustituye a Office 365 Outlook en todos los correos OPPS. [FLU], [MEM-correos] |
| Almacenamiento auxiliar | OneDrive for Business del propietario | Guarda el archivo `.osts` del script DxfASvg. [MEM-pp18] |

### 3.2 Conexiones de los flujos

Fuente: [FLU] `connectionReferences`.

- Todos los flujos usan conexiones **Embedded**, es decir, las del propietario del flujo: SharePoint, Excel Online (Business), Adobe PDF Tools y Mail.
- **Excepción**: OPPScreateFolderProy usa una conexión de SharePoint **Invoker** para `Create_item`. Así, el proyecto queda creado por el usuario que usa la app, y su «Created By» es esa persona. Inicio usa ese dato en la vista Admin.
- Por usar conexiones Embedded, en los archivos que suben los flujos «Created By» es el propietario del flujo. Por eso la app registra en la trazabilidad quién agregó cada adjunto (PP-16). [MEM-pp16]

### 3.3 Diagrama de interacción

```
                         ┌───────────────────────── Power Apps «OPP-S» ─────────────────────────┐
                         │ scrInicio  srcCrear  scrEditorImagenFinal_2  scrEditorPdf             │
                         │ scrTrazabilidad  scrSimbolos                                           │
                         └──┬───────────┬─────────────┬───────────────┬──────────────┬───────────┘
   Lectura/escritura directa│           │ .Run()      │ .Run()        │ .Run()       │ SearchUser
   (Patch, SubmitForm,      │           │             │               │              ▼
    RemoveIf, LookUp)       │           ▼             ▼               ▼        Office 365 Users
                            │   OPPScreateFolderProy  OPPSpdf        OPPSdxfASvg ──► Excel (DxfASvg)
                            │   OPPSpreCreateMultiples OPPSgetImg    OPPSeliminarProyecto
                            │   OPPScreateSupEncargados OPPSgetPdf   OPPSinformeAdjunto
                            │   OPPScreateEncargado   OPPSfinalizarRevisión  OPPSguardadofinal
                            ▼           │             │               │
   ┌──────────────────────── SharePoint, sitio OPPS ──────────────────────────────────────────────┐
   │ OPPSproyectos ◄─ID─ OPPSrepositorio (archivos)   OPPScomentarios   OPPSencargados             │
   │ OPP-S trazabilidad   OPPSadjuntosFinales (HTML/PDF finales)   OPPSsimbolos   Documents        │
   └───────┬──────────────────────────────┬───────────────────────────────┬───────────────────────┘
           │ cambio en un elemento        │ archivo nuevo .pdf Pendiente  │ archivo nuevo .html
           ▼ (sondeo 1 min)               ▼ (sondeo 1 min)                ▼ (sondeo 1 min)
     OPPStrazabilidad              OPPScreateMultiples ──► Adobe       OPPSconsolidadoPDF
     (registro + copias)           (PDF → PNG por página)               ├─► Excel (CrearZipHtml)
                                                                        ├─► Adobe (HTML → PDF)
                                                                        └─► Mail (correo final)
     Recurrencia diaria 6:40 ─► OPPSdiasFaltantesDiario ─► Mail (avisos semanales / semana / atraso)
     Recurrencia diaria 6:50 ─► OPPSdiasfaltantes       ─► Mail (aviso URGENTE ≤ 5 días)
     OPPScreateFolderProy, OPPScreateEncargado, OPPSfinalizarRevisión ─► Mail
```

La app escribe directamente, sin flujos, en estas listas [APP]:

- **OPPScomentarios**: decisión de INI (`Patch`) y borrado en el cuadro de reemplazo (`RemoveIf`; el botón está oculto, `Visible = false`).
- **OPPSrepositorio**: el mismo `RemoveIf` oculto.
- **OPPSsimbolos**: altas y cambios de símbolos y grupos (`Patch`).
- **OPP-S trazabilidad**: registro «Adjunto agregado por OPPS» (`SubmitForm` + `Patch`).

---

## 4. Modelo de datos

### 4.1 Listas y bibliotecas

Fuentes: [BKP] resumen_listas.json e inventario_sitio.json (26/10), [MSAPP] DataSources.json y [ANA].

| Lista o biblioteca | Tipo | Uso | Conectada a la app | Elementos el 26/10/2026 |
|---|---|---|---|---|
| OPPSproyectos | Lista | Proyecto o planta (lista central) | Sí | 5 |
| OPPSencargados | Lista | Directorio de participantes y su sección o rol | Sí | 4 |
| OPPScomentarios | Lista | Comentario de cada imagen editada y decisión de INI. Sus adjuntos son los informes. | Sí, dos veces: `OPPScomentarios` y `OPPScomentarios_1` | 5 |
| OPPSrepositorio | Biblioteca | Archivos de trabajo por proyecto: originales, páginas PNG y SVG editados | Sí | 33 |
| OPPSadjuntosFinales | Biblioteca | Imágenes finales y documentos consolidado o de rechazo (HTML/PDF) | Conectada, sin uso en fórmulas | 11 |
| OPP-S trazabilidad | Lista | Un registro por cambio de estado, con copias como adjuntos | Sí | 17 |
| OPPSsimbolos | Lista, creada el 24/11 desde CSV (PP-11) | Catálogo de símbolos genéricos, grupos y símbolos oficiales | Sí | No consta (no existía el 26/10) |
| OPPSdocumentosfinales | Lista | Sin uso (vacía) | Conectada, sin uso | 0 |
| OPPStrazabilidad | Lista | Sin uso (vacía; la que se usa es «OPP-S trazabilidad») | No | 0 |
| Documents (Shared Documents) | Biblioteca | `/Plantillas/OPPSzip.xlsx` (libro de los scripts), `/Imágenes/canaldepanama.png` (logo del informe) y el manual PDF | Conectada, sin uso en fórmulas | 7 |

El sitio tiene además las bibliotecas de sistema Site Assets, Site Pages, Form Templates y Style Library. [BKP]

### 4.2 Columnas por lista

Sin columnas de sistema (ID, Created, Modified, Author, Editor). Tipos según SharePoint [BKP esquema_campos.json, 26/10] y el conector [MSAPP DataSources.json, versión final]. Ninguna columna propia está indexada. [ANA §4]

#### OPPSproyectos

Obligatoria: ninguna.

| Nombre interno | Tipo | Propósito (descripción de la columna y uso) |
|---|---|---|
| Title | Texto | Vacío; no se usa. [MEM-proyecto-ids] |
| No | Texto | «Numeración única para cada planta». Formato `<Nombre>_<Tipo de diseño>_<dd_MM_yyyy_HH_mm>`, con la hora de Panamá. La escribe OPPScreateFolderProy. No exige unicidad. |
| Descripcion | Texto | Descripción breve. |
| Recibido_OPPS | Fecha | Fecha de recepción: el día de la creación, en Panamá. |
| Devuelto_OPPS | Fecha | Fecha de devolución de OPPS a INI. La escribe OPPSfinalizarRevisión. |
| Supervisor_OPPS | Búsqueda → OPPSencargados.ID | Supervisor OPP-S. Proyecta `Supervisor_OPPS: Email`. |
| Encargado_OPPS | Búsqueda → OPPSencargados.ID (valor único) | Especialista asignado. Proyecta `Encargado_OPPS: Email`. |
| Encargado_INI | Búsqueda → OPPSencargados.ID | Encargado de diseño. Proyecta `Encargado_INI: Email`. |
| Seguimiento | Texto | «Entregado al Supervisor en OPPS.» al crear. |
| Estado | Elección | 6 valores (ver 1.3). |
| Fecha_vencimiento | Fecha | Entre 5 y 21 días desde la creación. |
| Dias_Faltantes | **Texto** | Días hasta el vencimiento. Lo actualizan los flujos diarios. Al ser texto, ordenarlo da orden alfabético. [ANA §6] |
| ConceptualFinal | Elección | Desde el 19/11: Diseño conceptual, Diseño final ACP, Diseño final contratista. Antes: Conceptual, Final. [MEM-pp5] |
| Comentarios | Búsqueda múltiple → OPPScomentarios.ID | Comentarios del proyecto. Solo crece: la amplía OPPSpdf. |
| ComentariosAprobadosRechazados | Elección (Aprobados, Rechazados) | Inicio la lee para el aviso «con rechazos». **Ningún flujo ni fórmula de la versión final la escribe.** [FLU], [APP] |
| Adjuntos del elemento | Adjuntos | Documento final (`{No}_Consolidado.pdf` o `.html`, `{No}_Rechazo.*`) e informes (`Informe {edición\|corrección\|revisión} yyyyMMdd-HHmmss - nombre`). |

#### OPPSencargados

Obligatoria: ninguna. URL antigua `/Lists/OPPSproyectos`, por un renombrado [ANA].

| Columna | Tipo | Propósito |
|---|---|---|
| Title | Texto | Sin uso. |
| Encargado | Persona | La persona (OPPS o INI). Se crea con la notación de *claims* desde el flujo. |
| Seccion | Elección: OPPS, INI, Admin | Rol. |
| Email | Texto | Correo en minúsculas. Es la clave de búsqueda del rol en `App.OnStart` y en los flujos. |

#### OPPScomentarios

Obligatoria: ninguna.

| Columna | Tipo | Propósito |
|---|---|---|
| Title | Texto | Sin uso. |
| Comentario | Varias líneas, HTML (no filtrable) | Comentario de la edición, envuelto en `<p class="editor-paragraph">` por OPPSpdf. |
| CreadorComentario | Persona | Autor; se asigna por *claims* con el correo enviado por la app. |
| UnidadComentario | Elección: OPPS, INI | Unidad del autor (`varUserUnidad`). |
| AprobadoRechazado | Elección: Aprobar, Rechazar | Decisión de INI. |
| ComentarioRechazado | Varias líneas (no filtrable) | Motivo del rechazo, en HTML desde el editor de texto enriquecido. |
| EstadoAnterior | Texto | Decisión de la ronda anterior: la app copia la decisión al guardar. |
| Adjuntos del elemento | Adjuntos | `Informe edición - nombre`, `Informe corrección - nombre`, `Informe revisión yyyyMMdd_HHmm - nombre`. |

#### OPPSrepositorio (biblioteca)

Obligatoria: ninguna.

| Columna | Tipo | Propósito |
|---|---|---|
| Title | Texto | Sin uso. |
| ProyID | Búsqueda → OPPSproyectos.ID | Proyecto del archivo. Proyecta `ProyID: No` y `ProyID: Descripcion`. Es la clave de filtrado delegable que usa la app: `ProyID.Id`. |
| editcreate | Texto | `create` (original o subido) o `editado` (SVG del editor). |
| ImgPDF | Texto | `IMG` o `PDF`. |
| NameFilter | Texto | Ruta normalizada de cada página PNG de un PDF; el editor la usa para localizarla. |
| ComentariosImagen | Búsqueda → OPPScomentarios.ID | Comentario asociado a la edición. |
| ComentarioAprobado | Elección: Aprobado, Rechazado | Sin uso en la versión final. [APP], [FLU] |
| ComentarioDevueltoINI | Búsqueda → OPPScomentarios.ID | Sin uso: siempre vacía según [ANA]. |
| AdjuntosPreliminar | Elección: Creado, Pendiente | `Pendiente` al subir; dispara OPPScreateMultiples, que la pone en `Creado`. |
| _ExtendedDescription, MediaServiceImageTags | Sistema | Sin uso. |

Las columnas `File name with extension`, `Full Path`, `Folder path` y `Name` **no son filtrables en servidor**. La app filtra por `ProyID.Id` y compara la ruta en el dispositivo. [MEM-entrega-final], [APP]

#### OPPSadjuntosFinales (biblioteca)

Obligatoria: ninguna.

| Columna | Tipo | Propósito |
|---|---|---|
| ProyectoId | Búsqueda → OPPSproyectos.ID | Proyecto del documento. Proyecta `ProyectoId: Descripcion`. |
| EncargadoINI, SupervisorOPPS, EncargadoOPPS | Búsqueda → OPPSencargados.ID | Responsables. Proyectan el Email. |
| Title, _ExtendedDescription | Sistema | Sin uso. |

#### OPP-S trazabilidad

Obligatoria: **Title**. Columnas creadas por el flujo del 08/10; todas de texto o número, sin búsquedas.

| Columna | Tipo | Contenido |
|---|---|---|
| Title | Texto (obligatoria) | `No` del proyecto. |
| ProyectoID | Número | ID en OPPSproyectos. Es una relación lógica, sin búsqueda. |
| Descripcion, Seguimiento | Texto | Copia al momento del cambio. |
| Estado | Texto | Estado nuevo, o «Adjunto agregado por OPPS». |
| ConceptualFinal | Texto | Tipo de diseño. |
| SupervisorOPPS, EncargadoOPPS, EncargadoINI | Texto | Correos de los responsables; puede haber varios especialistas separados por «; ». |
| RecibidoOPPS, DevueltoOPPS, FechaVencimiento | Fecha | Copia. |
| DiasFaltantes, ComentariosAprobadosRechazados | Texto | Copia. |
| FechaCambio | Fecha y hora | `Modified` del proyecto. |
| FechaCambioTexto | Texto | `yyyy-MM-dd` (Panamá). Permite el filtro delegable por fecha. |
| FechaHoraCambioTexto | Texto | `yyyy-MM-dd HH:mm`. |
| ModificadoPor | Texto | Correo de quien hizo el cambio. |
| TipoAdjuntos | Texto | «Originales», «SVG editados» o «Adjuntados por OPPS». |
| CantidadAdjuntos, CantidadComentarios, CantidadRechazados | Número | Conteos. |
| AdjuntosJSON | Varias líneas (no filtrable) | Detalle de los adjuntos (ver 4.3). |
| Comentarios, ComentariosRechazados | Varias líneas, HTML (no filtrable) | Comentarios del proyecto al momento del cambio. Borde por decisión: rechazado #C00000, aprobado #38761D, sin revisión #003E6C. |
| Adjuntos del elemento | Adjuntos | Copias `<IdRepositorio>_<nombre>`, documento final e informes `<IdComentario>_<nombre>`. |

#### OPPSsimbolos

Obligatoria: **Title**. Creada desde CSV el 24/11; 4 columnas añadidas el 30/11 (PP-17). [MEM-pp11], [MEM-pp17], [MSAPP]

| Columna | Tipo | Propósito |
|---|---|---|
| Title | Texto (obligatoria) | Nombre, que es el texto de la leyenda, o nombre del grupo. |
| Codigo | Texto | Tipo que guarda el editor: `s\|forma\|letra\|colorLetra\|marca` en los genéricos, o uno de los 8 códigos antiguos. «No cambiar: lo arma la pantalla Símbolos». |
| Forma | Texto | cuadrado, circulo, triangulo, rombo, pentagono, hexagono, estrella o anillo. |
| Color, ColorLetra | Texto | `#RRGGBB`. |
| Letra | Texto | 1 o 2 caracteres. |
| Orden | Número | Orden en el editor. |
| Estado | Texto | Activo, Inactivo o Reemplazado (versión anterior de un símbolo oficial). |
| Clase | Texto | «Grupo», «Oficial» o vacío (genérico). |
| Grupo | Texto | Nombre del grupo estándar o `g<ID>` de un grupo de la lista. |
| Dibujo | Varias líneas (no filtrable) | Plantilla SVG de 100 × 100 del símbolo oficial. |
| Gira | Texto | «Sí» o «No»: si el símbolo se puede girar en el editor. |

#### OPPSdocumentosfinales y OPPStrazabilidad

Solo tienen `Title` y están vacías; no se usan. [BKP], [ANA §2.5–2.6]

### 4.3 Estructura de `AdjuntosJSON`

Cada elemento lleva estos campos [FLU OPPStrazabilidad, OPPSconsolidadoPDF, OPPSfinalizarRevisión], [APP frmAgregarAdjOPPS]:

- **Nombre** y **Adjunto**: el nombre del adjunto en el registro.
- **Ruta** y **Extension**.
- **Tipo**, con uno de estos valores:
  - `IMG`, `PDF` o `SVG`;
  - `Consolidado` o `Rechazo`;
  - `Informe edición`, `Informe corrección` o `Informe revisión`;
  - `Adjuntado por OPPS`.
- **IdRepositorio** y **ModificadoRepositorio**.
- **IdComentario**, **Comentario**, **CreadorComentario** y **UnidadComentario**.
- **AprobadoRechazado** y **ComentarioRechazado**.

El registro que crea la app (PP-16) solo lleva {Adjunto, Nombre, Tipo}.

### 4.4 Relaciones y claves

```
OPPSencargados.ID ◄── OPPSproyectos.Supervisor_OPPS / Encargado_OPPS / Encargado_INI
                  ◄── OPPSadjuntosFinales.SupervisorOPPS / EncargadoOPPS / EncargadoINI
OPPSproyectos.ID  ◄── OPPSrepositorio.ProyID
                  ◄── OPPSadjuntosFinales.ProyectoId
                  ◄·· OPP-S trazabilidad.ProyectoID (número, relación lógica)
OPPScomentarios.ID◄── OPPSproyectos.Comentarios (múltiple)
                  ◄── OPPSrepositorio.ComentariosImagen
                  ◄·· OPP-S trazabilidad.AdjuntosJSON[].IdComentario
OPPSrepositorio.ID◄·· OPP-S trazabilidad.AdjuntosJSON[].IdRepositorio; adjuntos «<ID>_<nombre>»
OPPSsimbolos.ID   ◄·· códigos «g<ID>» (grupo) y «s|e:o<ID>||#000000|e» (oficial) guardados en los SVG
```

Ninguna búsqueda exige integridad referencial. [ANA §3]

Algunas referencias son por título o por ruta:

- `getbytitle('OPP-S trazabilidad')` y `table: "OPP-S trazabilidad"` en tres flujos;
- `/Shared Documents/Imágenes/canaldepanama.png`;
- `/Plantillas/OPPSzip.xlsx`.

[FLU]

### 4.5 Estructura de carpetas y nombres de archivo

Fuentes: [FLU], [APP].

**OPPSrepositorio, por proyecto**

- **Carpeta raíz del proyecto**: `<Nombre>_<Tipo de diseño>_<dd_MM_yyyy_HH_mm>`.
  - La hora de la carpeta es UTC, mientras que la de `No` es la de Panamá: los dos nombres difieren en 5 h. Lo crea OPPScreateFolderProy.
  - La app recibe la ruta `OPPSrepositorio/<carpeta>`.
- **Archivos originales**: con su nombre (`editcreate = create`, `ImgPDF = IMG/PDF`). Los subidos por OPPS durante la revisión llevan `<nombre>_Adjuntado_OPPS.<ext>` (PP-16).
- **Por cada PDF**:
  - el ZIP de páginas que devuelve Adobe, en la carpeta del proyecto;
  - una subcarpeta `<base del PDF>/` con las páginas PNG extraídas (`<base>_<n>.png`), con `NameFilter`.
- **SVG editados**: en la carpeta del archivo de origen. El nombre lo elige el usuario y nunca puede repetirse.
  - Sufijo `.svg` o `_img.svg` según el modo; una segunda imagen sería `-2.svg`.
  - Al corregir un rechazado se guarda **encima** del mismo archivo; SharePoint lo reemplaza y conserva el ID.

**OPPSadjuntosFinales**

- Carpeta con el nombre de la carpeta del proyecto. Se obtiene de la `RutaAbsoluta` de la primera imagen, cortando en «/PDF».
- Al aprobar todo:
  - subcarpeta `Adjuntos finales` con copias de las imágenes;
  - `{No}_Consolidado_{yyyyMMdd_HHmmss}.html`.
- Al rechazar: `{No}_Rechazo_{yyyyMMdd_HHmmss}.html` en la misma carpeta.
- OPPSconsolidadoPDF guarda junto al HTML `{No}_Consolidado.pdf` o `{No}_Rechazo.pdf`.

### 4.6 Códigos de objeto en el editor (`colFormas.Tipo`)

Fuente: [APP].

- **Formas de dibujo**: `rect`, `ellipse`, `line`, `arrow`, `text`, `number` y `trazo` (la tinta del lápiz fijada como objeto). También `leyenda`.
- **8 símbolos antiguos** («de siempre»): `lector`, `contacto`, `camara`, `camaraI`, `teclado`, `sirena`, `presencia`, `biometrico`. Siguen dibujándose para los archivos ya editados; se ofrecen en «Otros símbolos».
- **Genéricos de OPPSsimbolos**: `s|<forma>|<letra>|<colorLetra>|<marca>`, donde la marca es una fecha y hora más un número aleatorio.
- **22 símbolos estándar**: `s|e:<clave>||#000000|e`. [APP OnVisible]

| Categoría | Símbolos estándar | Claves |
|---|---|---|
| Control de acceso (10) | Lector de tarjeta, Lector biométrico, Cerradura electrónica, Pulsador, Luz estroboscópica, Torniquete, Cámara con intercomunicador, Barrera vehicular, Detector de lazo vehicular, Dispositivo de salida | `lectorTarjeta`, `lectorBio`, `cerradura`, `pulsador`, `estrobo`, `torniquete`, `camIntercom`, `barrera`, `lazoVehicular`, `dispSalida` |
| Alarma (10) | Sensor de contacto de ventana, Sensor de vibración / impacto, Detector de rotura de vidrio, Sensor de contacto de puerta, Sirena / bocina, Dispositivo de tecnología dual, Contacto de superficie, Teclado de alarma, Botón de pánico, Detector infrarrojo | `contactoVentana`, `vibracion`, `roturaVidrio`, `contactoPuerta`, `sirena`, `dualTec`, `contactoSuperficie`, `teclado`, `panico`, `infrarrojo` |
| Video (2) | Cámara CCTV, Cámara PTZ | `cctv`, `ptz` |

- **Oficiales de la lista**: `s|e:o<ID>||#000000|e` (PP-17).
- **Grupos**: los 3 estándar más `g<ID>`.

### 4.7 Colecciones importantes de la app

Fuente: [APP] (11 colecciones en el editor, 8 en Símbolos y 6 en Inicio).

| Colección | Pantalla | Estructura o uso |
|---|---|---|
| colFormas | Editor | {Id, Tipo, X, Y, W, H, Color, Grosor, Opacidad, Texto, Num, Tam, Ang}: todos los objetos dibujados. |
| colTrazos | Editor | {Id, Uri}: capturas del lápiz. |
| colDeshacer | Editor | {Orden, Accion (alta/cambio/baja/recorte), Origen, IdForma, Trazos, Antes}: historial de «Deshacer». |
| colEditadas | Editor | {Nombre, Uri, Svg, Formas, Cuando}: edición guardada en la sesión (máximo 1 por envío). |
| colRecup | Editor | Objetos recuperados al reabrir un SVG. |
| colSimEst, colSimGrupos, colSimOtros, colSimLista, colSimFilas, colSimbolos | Editor | Catálogo de símbolos: estándar, grupos, otros, lista, filas de carpetas y lista final del panel {Cod, Nom, Col, Icono, Cat, EsCat, Ord}. |
| colRevision | Inicio | Imágenes con comentario del proyecto y su decisión anterior. |
| colImagenesAExportar | Inicio | {Nombre, Estado, Comentario, RutaAbsoluta, ComentarioRechazado, IDRep, IDComentario, Miniatura}: base del JSON para OPPSguardadofinal. |
| colPersonasAdmin, colEncargadosAdmin | Inicio | {Correo, Nombre, Secciones, Etiqueta}: lista del combo Admin. |
| colAdjOPPS, colAdjOPPSExist | Inicio | {Original, Contenido, Ext, Nuevo}: adjuntos que agrega OPPS, y archivos existentes del proyecto. |
| colSimLista, colSimArbol, colSimEstS, colSimGruposS | Símbolos | Lista, árbol de grupos y símbolos, estándar y grupos. |
| colOfiTk, colOfiTk2, colOfiTk3, colOfiBy | Símbolos | Pasos del convertidor SVG y decodificación base64. |

### 4.8 Variables globales importantes

Fuente: [APP] `app_indices.txt`. Variables por pantalla: Inicio 48, Editor 78, Símbolos 45, Crear 20, PDF 25, Trazabilidad 1, App 9.

| Variable | Uso |
|---|---|
| varEsAdmin, varEsOPPS, varEsINI, varUserUnidad | Rol (OnStart). |
| varPersonaAdmin | Persona elegida en el combo Admin: «» para mis proyectos, «*» para todas. |
| varIDproySeleccionado, varProyEstado, varEditarRechazado, varDisplayMode | Contexto del proyecto en Inicio. |
| varHayRechazo, varFinalizarOPPS, varErrorGuardado | Confirmación de la decisión INI. |
| varEliminarProy, verCtnEliminar, varEliminando | Eliminación de proyecto. |
| varAdjOPPSProy, varAdjOPPSRuta, varSubiendoAdjOPPS, varTmrAdjOPPS | Adjuntos de OPPS (PP-16). |
| varRespFolder, varIDProy, varRutaFolder, varTimerStart, varIDEspCrear | Creación de proyecto. |
| gblLienzoW/H, gblAncho/Alto, gblRec* (recorte), gblVis* y gblZoom (vista), gblCelda (rejilla) | Geometría del editor. |
| gblHerramienta, gblColor, gblGrosor, gblOpacidad, gblTam, gblSel, gblContador, gblNumero | Herramienta y objeto actual. |
| gblVerLeyenda, gblLeyEsquina, gblLeyTam | Leyenda. |
| gblMovArrastre, gblMovId, gblMovArmado, gblRegTam, gblMovPrevX/Y | Mover y cambiar tamaño con las reglas. |
| gblGuardando, gblConfirmar, varAviso, varEdición | Guardado: evita el doble clic y bloquea el nombre. |
| gblBase64, gblFondoEsSvg | Fondo del lienzo. |
| imgFullPath, imgFullPath2, varDisplayName, varProyIDeditado, varIdentifier, PDForIMG | Archivo abierto. |
| gblSimModo, gblSimTab, gblOfiDib, gblOfiRes, gblOfiDxfConv, gblOfiDxfNota | Pantalla Símbolos. |

### 4.9 Configuración relevante de la app

Fuentes: [MSAPP], [META09].

- **Delegación**: `DefaultConnectedDataSourceMaxGetRowsCount = 500`.
- **Comprobador de la app**: `ParserErrorCount = 0`, `BindingErrorCount = 0`. El App Checker guardado tiene 609 resultados (602 medios y 7 bajos):
  - 480 de accesibilidad: TabIndex 231, borde de foco 127, etiqueta accesible 122;
  - 3 `app-ErrIncompatibleTypesForEquality` (comparación de texto con número sobre `ProyID.Value`);
  - 23 sugerencias de ejecución remota (delegación).
- **Formato de la app**: tableta, 1366 × 768, horizontal. Fondo del ícono `rgba(0,69,120,1)`. Configuración regional de publicación `en-US`.
- **Uso compartido**: 6 usuarios y 0 grupos al 01/12/2026. [META09]

---

## 5. Pantallas de la app

### 5.0 Resumen

Orden de pantallas en Studio [APP `_EditorState.pa.yaml`]: scrInicio, scrEditorImagenFinal_2, srcCrear, scrEditorPdf, scrTrazabilidad, scrSimbolos.

| Pantalla | Controles en YAML (con la pantalla) | Tipos principales | Tamaño del YAML | Flujos que llama |
|---|---|---|---|---|
| scrInicio | 146 | 47 etiquetas, 27 contenedores, 23 botones, 4 galerías, 5 combos modernos, 3 visores HTML, 2 temporizadores, 1 formulario | 219.908 B | OPPSfinalizarRevisión (×2), OPPScreateSupEncargados, OPPScreateEncargado, OPPSinformeAdjunto, OPPSguardadofinal, OPPSeliminarProyecto, OPPSpreCreateMultiples |
| srcCrear | 63 | 26 etiquetas, 7 combos clásicos, 1 formulario de adjuntos, 1 selector de fecha, 1 temporizador | 82.563 B | OPPScreateFolderProy, OPPScreateSupEncargados (×2), OPPSpreCreateMultiples, OPPScreateEncargado |
| scrEditorImagenFinal_2 | 141 | 45 etiquetas, 29 botones, 19 contenedores, 11 galerías, 10 deslizadores, 3 temporizadores, 1 lápiz, 1 editor de texto enriquecido, 1 adjuntos | 737.809 B (432.631 caracteres de fórmulas) | OPPSpdf (×3), OPPSinformeAdjunto (×2), OPPSgetImg |
| scrEditorPdf | 31 | 1 visor PDF, 2 temporizadores, 4 botones | 33.696 B | OPPSgetPdf |
| scrTrazabilidad | 36 | 2 galerías, 4 visores HTML, 1 combo moderno, 1 selector de fecha | 33.416 B | — |
| scrSimbolos | 120 | 41 etiquetas, 24 botones, 24 contenedores, 9 cuadros de texto, 5 galerías, 1 formulario de adjuntos, 1 temporizador | 223.793 B | OPPSdxfASvg |
| **Total** | **537** | — | — | — |

`ControlCount` interno de `Properties.json` suma 685, con otra forma de contar: incluye 28 plantillas de galería, entre otras diferencias. [MSAPP]

### 5.1 App (OnStart)

- `verContainerAttchments` y `verContainerComentarios` en `false`; `gblCelda = 20`; `verRotation = 270`; reinicia `timerSCRInicio`.
- Calcula los roles (ver 1.2) con un `LookUp` por rol sobre OPPSencargados.
- `Clear(colRevision)`.

La app usa `usenonblockingonstartrule`: Inicio no depende de que OnStart termine y arma su propia lista Admin en `OnVisible`. [APP], [MEM-entrega-final]

### 5.2 scrInicio — Pantalla de inicio

**Propósito.** Muestra los proyectos visibles para el usuario y las acciones de su rol. Desde aquí se abren los paneles de adjuntos, comentarios o decisión, asignación, confirmaciones y adjuntos de OPPS.

**OnVisible.** Reinicia el temporizador de refresco. Arma `colEncargadosAdmin` y `colPersonasAdmin`:

- «(Mis proyectos)», «(Todas las personas)» y una fila por correo distinto, con sus secciones;
- si la persona elegida ya no está, vuelve a «(Mis proyectos)».

**Controles principales**

- **Encabezado y barra**:
  - `lblEstadoInicio_1`: saludo o «Vista Admin», con 3 contadores: «Plantas asignadas», «próximas a vencer» (0–7 días) y «vencidas». Cuenta los proyectos no completados.
  - `btnSimbolosInicio` → scrSimbolos.
  - `btnActualizarInicio_1`: refresca las 5 fuentes y reinicia las galerías.
  - `btnActualizarInicio_2`: «Crear nuevo proyecto» → srcCrear.
  - `Combobox2`: filtro por estado (`Choices(OPPSproyectos.Estado)`).
  - `Combobox2_1`: año de creación, de 2026 a 2050.
  - `Tutorial`: abre el manual en la pág. 17 (OPPS) o 6 (resto).
  - `cmbPersonaAdminInicio`: solo Admin.
- **`Gallery2`**: tarjeta por proyecto.
  - **Filtro**:
    - persona según el rol (ver 1.2);
    - sin estado elegido muestra los no completados de cualquier año; con estado elegido, ese estado;
    - año de creación: el elegido o el actual. Sin año elegido muestra los no completados.
  - **Orden ascendente**: primero «Pendiente por asignar especialista» y «Comentarios rechazados» (peso 0), luego los demás activos (1.000.000) y al final los completados (2.000.000). Dentro de cada grupo, por fecha de vencimiento: se suma `DateDiff(2000-01-01, Fecha_vencimiento)`.
  - **Contenido de la tarjeta**:
    - miniatura: primer adjunto de imagen que no sea informe;
    - nombre, tipo y descripción;
    - aviso: sin especialista, sin comentarios o con rechazos;
    - responsables y fechas;
    - días faltantes con barra de progreso (máximo 10);
    - estado y botones de acción (1.5).
- **Panel «Archivos Adjuntos»** (`Container6`):
  - `Gallery5`: archivos del proyecto, por tipo Imagen o PDF.
  - Botón **Editar**: abre el editor de imágenes (png, jpg, jpeg, svg) o el editor de PDF. Para OPPS está deshabilitado mientras el proyecto está pendiente de aprobación.
  - **Ver**.
  - **Agregar adjunto**: solo OPPS, con el proyecto «En revisión» o «Comentarios rechazados».
- **Panel «Comentarios Adjuntos»** (`ctnComentarios`):
  - `Gallery5_1`: ediciones con comentario.
  - `Combobox3`: Aprobar o Rechazar. INI solo evalúa lo no aprobado antes.
  - `Label14` y `HtmlText1`: comentario y motivo.
  - `Button2_6`: «Ver», o «Modificar» para OPPS en rechazados, que abre el cuadro de reemplazo.
  - `Button3`: exige evaluar todas. Arma `colImagenesAExportar` y abre la confirmación. Su texto es «Consolidar documentaciones» si todo está aprobado, o «Notificar observaciones».
- **`ctnConfirmarFinalizar`**:
  - `HtmlText3`: texto explicativo.
  - `Gallery3`: muestra una a una las rechazadas sin motivo.
  - `RichTextEditor2` y `Button4` («Guardar motivo» o «Guardar y siguiente»).
  - `attInformeRevision`: informe opcional, 1 archivo.
  - **`Button3_1` «Enviar y guardar»**: solo se habilita si todas las rechazadas tienen motivo. Hace lo siguiente:
    1. `ForAll` + `Patch` en OPPScomentarios (`AprobadoRechazado`, `ComentarioRechazado`, `EstadoAnterior`) dentro de `IfError`. Si falla, no notifica nada.
    2. Si hay informe, `OPPSinformeAdjunto.Run("revision", <IDs de comentarios evaluados>, <ID proyecto>, {archivo})`.
    3. `OPPSguardadofinal.Run(JSON({IDProyecto, EmailINI, EmailSUPOPPS, EmailEncargado, Imagenes: ShowColumns(... Nombre, Estado, Comentario, ComentarioRechazado, RutaAbsoluta)}), <lista HTML de rechazos o "">)`. Los campos `Email*` contienen el **ID** de OPPSencargados, que el flujo usa como `id`.
- **`ctnEncargadoCrear_1`** (asignar especialista):
  - `cmbPersonaNueva_1`: directorio de Office 365.
  - `btnCrearEncargado_1`: `OPPScreateSupEncargados.Run(correo elegido, correo del usuario).idopps` y luego `OPPScreateEncargado.Run(id, proyecto)`.
- **`ctnConfirmarReemplazo`**: corrección de un rechazado. `Button5_1` «Editar» abre el editor sobre el mismo archivo con `varEdición = true`. `Button5` «Reemplazar» está oculto.
- **`ctnConfirmarEliminar`** (PP-6): `btnConfirmarEliminar` → `OPPSeliminarProyecto.Run(ID)` y muestra el mensaje que devuelve el flujo.
- **`ctnAgregarAdjOPPS`** (PP-16): formulario `frmAgregarAdjOPPS` sobre 'OPP-S trazabilidad' (hasta 15 archivos).
  - **`btnSubirAdjOPPS`** valida, en orden:
    1. que haya archivos;
    2. unidad OPPS y estado;
    3. extensión pdf, jpg, jpeg o png;
    4. carpeta del proyecto;
    5. nombres repetidos entre los elegidos y contra el proyecto.
  - Después hace `SubmitForm`.
  - **`OnSuccess`**: `Patch` del registro («Adjunto agregado por OPPS») y `ForAll(OPPSpreCreateMultiples.Run(...))`.
  - **`tmrAdjOPPS`**: refresca cada 10 s, hasta 6 veces.
- **Temporizadores**: `Timer4` refresca proyectos, encargados y comentarios cada 15 s mientras la pantalla está activa.

### 5.3 srcCrear — Creación de un nuevo proyecto

**Paso 1** (`ctnEncargadoCrear`): supervisor OPP-S y especialista opcional, del directorio de Office 365.

- `btnCrearEncargado` llama a `OPPScreateSupEncargados` para el supervisor y, si se eligió, para el especialista (guarda `varIDEspCrear`).

**Paso 2** (`Container1`): datos y documentos.

| Dato | Control | Detalle |
|---|---|---|
| Nombre | `TextInput1` | Obligatorio. |
| Descripción | `TextInput1_1` | Obligatoria. |
| Supervisor | `ComboBox1` | Filas OPPS. Obligatorio. |
| Especialista | `cmbEspecialistaCrear` | Opcional. |
| Encargado INI | `ComboBox1_1` | Filas INI. Obligatorio. |
| Fecha de vencimiento | `DatePicker1` | `StartDate` hoy + 5, `EndDate` hoy + 21, valor por defecto hoy + 21. |
| Tipo de diseño | `ComboBox1_2` | 3 valores. Obligatorio. |
| Adjuntos | `DataCardValue912` | De 1 a 15. Vista previa en `Gallery4`. |

**`btnGuardarCrear`**

1. Valida los campos obligatorios y el plazo de 5 a 21 días.
2. `OPPScreateFolderProy.Run("new", nombre, descripción, ID supervisor, ID INI, fecha "yyyy-mm-dd", días, tipo)`. Recibe `{rutafolder, idproy}`.
3. Arranca `Timer1` (4 s).

El `OnChange` del selector de fecha avisa con el texto «entre 5 y 28 días»: es un mensaje distinto de la validación (5–21) del botón. Se registra como hecho del código.

**`Timer1.OnTimerEnd`**

1. `ForAll(adjuntos, OPPSpreCreateMultiples.Run(idproy, rutafolder, {name, contentBytes}))`.
2. Si hay especialista, `OPPScreateEncargado.Run(ID especialista, idproy)`.
3. Notifica y ofrece «Crear nuevo» o «Volver a la vista general».

`Tutorial_1` abre el manual en la pág. 9.

### 5.4 scrEditorImagenFinal_2 — Editor de marcas sobre planos

**Entrada.** Llega desde Inicio (imagen) o desde el editor de PDF (página PNG) con `Navigate(..., {varDisplayName, varProyIDeditado, varIdentifier, PDForIMG})`.

**Lienzo.**

- Tamaño fijo: 1600 × 1200 para imágenes; 1224 × 1584 para páginas de PDF, que son verticales.
- La imagen se encaja dentro sin deformarse (`preserveAspectRatio meet`).
- Las coordenadas de los objetos (`X`, `Y`, `W`, `H`) están en píxeles del lienzo. El recorte (`gblRec*`) define el `viewBox` del archivo final.
- El zoom (`gblVis*`, `gblZoom`, de 1 a 12, es decir hasta 1200 %) **solo cambia la vista**; el archivo usa siempre el recorte.

**Carga (`Timer3`, 4 s; montaje en `OnTimerStart`).**

1. Busca la ruta en OPPSrepositorio: por `Full Path` o, para páginas PDF, por `NameFilter`.
2. Llama a `OPPSgetImg.Run(ruta)`: el flujo devuelve el marcado SVG o el contenido en base64.
3. Monta el lienzo apenas llega la respuesta. Antes se montaba a los 4 s fijos y fallaba cuando el flujo tardaba 6 s (28/10).
4. **Recuperación de objetos** al reabrir un SVG editado:
   - a) desde la copia JSON en `<metadata id='opps-formas'>` (archivos guardados desde el 28/10);
   - b) reconociendo con `MatchAll` el dibujo posterior al fondo (archivos anteriores);
   - c) en SVG editados sobre otro editado, del nivel anterior (fondo codificado), con su escala;
   - d) deja una sola leyenda, que crece con los tipos de símbolos anteriores;
   - e) sin recorte, usa el fondo tal cual.

   Lo que no se reconoce queda como imagen. `Timer5` refresca la biblioteca cada 15 s mientras no hay imagen.

**Herramientas** (`galHerramientas_3`): Rectángulo, Elipse, Línea, Flecha, Texto, Número, Recortar, Lápiz, Zoom (ver) y Mover.

- **Paleta**: 8 colores (#D13438, #FFB900, #107C10, #0078D4, #003E6C, #8764B8, #000000, #FFFFFF).
- **Grosor**: de 1 a máx(alto/25, 10). Valor inicial 8.
- **Opacidad**: de 10 % a 100 %.
- **Tamaño de texto y número**: de 8 a máx(alto/4, 40). Valor inicial 56.

**Cómo se colocan los objetos.**

- Sobre el lienzo hay una **rejilla de botones** (`galFilas_3` × `galCeldas_3` × `btnCelda_3`) de 20, 30 o 40 px en pantalla (`galPrecision_3`).
- Cada toque traduce la celda a coordenadas del lienzo según el recorte y la vista.
- Las formas de área (rectángulo, elipse, línea, flecha) y el recorte o zoom usan **dos toques**: primer punto y segundo punto.
- Texto, número y símbolos usan un toque.
- **Lápiz**: dibuja con `PenInput`. «Fijar trazos» convierte la tinta en un objeto `trazo` (imagen PNG) que se puede mover, estirar, recolorear y borrar.
- Con una herramienta de dibujo, tocar un símbolo ya colocado lo elige y activa Mover.

**Ajuste fino** (`galFormas_3`): lista numerada de objetos, con eliminar (`icoBorrarForma_3`, `icoBorrarSel_3`).

- Deslizadores: X, Y, ancho o desplazamiento X, alto o desplazamiento Y.
- **Tamaño del símbolo**: ▼ ▲ de 5 en 5 px, o un número; mínimo 2 px (PP-7).
- **Rotación** de 0 a 355°, solo para:
  - `camara` y `sirena` antiguos;
  - genéricos con forma de triángulo, rombo, pentágono, hexágono o estrella;
  - estándar barrera, lazo vehicular, sirena, infrarrojo y CCTV;
  - oficiales con `Gira = Sí`.

**Mover y cambiar tamaño.**

- Al elegir un objeto aparecen dos reglas (`sldRegX_3`, `sldRegY_3`): círculos cian, una por eje.
- `imgFantasma_3` muestra la vista previa; `lblCoord_3` muestra las coordenadas.
- `tmrMover_3` (500 ms) confirma la posición cuando la regla queda quieta.
- `btnRegModo_3` (⤡) cambia las reglas a modo «Tamaño» en cajas, líneas, flechas, leyenda y trazos.
- Power Apps no da la posición del mouse sin componentes PCF; por eso se usan reglas. [LEEME §6]

**Símbolos** (`galSimbolos_3`): panel por carpetas que se abren y cierran (`gblSimAbiertas`).

1. Control de acceso, Alarma y Video: los 22 estándar.
2. Grupos de la lista OPPSsimbolos, con sus oficiales.
3. «Otros símbolos»: genéricos activos de la lista más los 8 de siempre (`colSimOtros`).

Detalles de dibujo:

- Los estándar y los oficiales se dibujan en dos pasadas: halo blanco y luego tinta negra con relleno blanco. Contorno proporcional; visibles a partir de 2 px.
- Los genéricos son polígonos por vértices con su color y letra.

**Leyenda** (objeto `leyenda`):

- Se muestra u oculta.
- Esquinas: superior izquierda, superior derecha, inferior izquierda, inferior derecha.
- Tamaños: 75, 100 o 135 px.
- Acciones «Mover» y «Tamaño»; tamaño mínimo 40 × 24.
- Una fila por tipo de símbolo colocado. Los símbolos con letras se dibujan al 70 %.

**Deshacer** (`btnDeshacer_3`), en este orden:

1. cancela un movimiento pendiente;
2. cancela un primer punto;
3. descarta tinta sin fijar;
4. deshace lo último de `colDeshacer` (alta, cambio, baja, recorte) o el último trazo.

«Borrar todo» limpia objetos, trazos, historial, recorte y zoom.

**Guardado.**

1. `btnGuardarEdicion_3` («Guardar edición (n/1)») compone el SVG final desde `lblSvg_3.Text`:
   - `<svg width/height = recorte, viewBox = recorte>`;
   - fondo;
   - trazos y formas por Id;
   - leyenda;
   - entre `<!--opps-formas-->` y `<!--/opps-formas-->`, la copia `<metadata id='opps-formas'>` con JSON {v: 2, rx, ry, rw, rh, ley, esq, tam, f: [formas]}.

   Lo agrega a `colEditadas`, con un máximo de 1. La cuadrícula y las guías no se guardan.
2. «Enviar a OPPSpdf» abre la confirmación (`ctnConfirmar_2`):
   - nombre del archivo, sin «/»;
   - «Comentario de edición» (texto enriquecido);
   - **Informe opcional** (1 archivo).
3. **`btnConfEnviar_2` «Enviar»** y **`Button1` «Editar otra pág y enviar»** (este solo para páginas de PDF) hacen lo siguiente:
   1. Evitan el doble clic (`gblGuardando`).
   2. **Nombre único**: refrescan OPPSrepositorio, filtran por `ProyID.Id` y bloquean si ya existe `ruta + nombre + sufijo`.
   3. **Corrección de rechazado**: si `varEditarRechazado` y `varEdición` están activos y la ruta coincide con la del rechazado, guardan con el mismo nombre y no revisan repetidos.
   4. Llaman a `OPPSpdf.Run(nombre, svg, nombre2, svg2, carpeta, ID proyecto, identificador, correo, comentario HTML, unidad, "pdf"/"")`.
   5. Si hay informe, llaman a `OPPSinformeAdjunto.Run("edicion", ruta del SVG, ID proyecto, archivo)`.

`btnConfEnviar_3` («Confirmar y enviar», para una edición repetida) es inalcanzable con el máximo de 1 edición por envío. [MEM-entrega-final]

`Icon6` abre el manual en la pág. 20.

### 5.5 scrEditorPdf — Visor y editor de PDF

- **Carga**: `Timer6` (2,5 s) localiza el PDF por `Full Path` y llama a `OPPSgetPdf.Run(ruta, "id")`. Recibe un `data:` URI y el número de páginas.
- **Navegación**:
  - `PdfViewer_3` muestra el documento;
  - página anterior y siguiente;
  - ir a la página n;
  - buscar texto anterior y siguiente;
  - zoom ±10 (inicio 80).
- **`btnEditarPagina_3`** «Editar esta página (n)»:
  1. Calcula `/<carpeta>/<base>/<base>_<n>.png`.
  2. Refresca la biblioteca y localiza el PNG por `NameFilter`.
  3. Abre el editor con `PDForIMG = "pdf"`.

### 5.6 scrTrazabilidad — Historial del proyecto

- **Encabezado**: proyecto, estado actual y número de registros.
- **Filtros**: estado (`Choices(OPPSproyectos.Estado)`) y fecha (`FechaCambioTexto`, que es delegable).
- **`galRegistrosTraza`**: registros del proyecto (`ProyectoID = ID`), ordenados por `FechaCambio` descendente.
- **Detalle del registro elegido**:
  - tabla de datos (`htmlDatosTraza`);
  - «Informe(s) enviado(s) en este paso» (`htmlInfTraza`): adjuntos cuyo `Tipo` en `AdjuntosJSON` empieza por «Informe»;
  - adjuntos guardados (`galAdjTraza`, sin los informes): nombre original, decisión y comentario. Un clic abre el adjunto;
  - comentarios y comentarios rechazados (HTML).

### 5.7 scrSimbolos — Símbolos del editor

**OnVisible**: `ClearCollect(colSimLista, OPPSsimbolos)` y el catálogo estándar (`colSimEstS`). Empieza en modo «genérico» en la pestaña «Otros».

**Barra**: Volver; resumen («Grupos: n | Oficiales: n | …»); «Cargar los 8 símbolos de siempre» (solo si no hay genéricos); «Nuevo símbolo»; «Nuevo grupo»; «Nuevo símbolo oficial (SVG)».

**Pestañas**:

- «Grupos y símbolos oficiales»: árbol `galSimArbol`.
- «Otros símbolos (genéricos)»: `galSimLista`.

**Formulario de símbolo genérico** (`ctnFormSim`):

- Nombre (leyenda) y forma (8).
- Color: paleta de 16 o `#RRGGBB` validado con `IsMatch`.
- Letra de 1 a 2 caracteres (sin «|»), negra o blanca.
- Orden; Activo o Inactivo.
- Vista previa grande, a tamaño real (hasta 2 px), con zoom y fila de leyenda.

**`btnSimGuardar`** valida y hace `Patch` en OPPSsimbolos:

- nombre obligatorio;
- color válido;
- sin otro activo con el mismo nombre;
- genera un **código nuevo** si cambia el nombre o el dibujo, para que lo ya colocado no cambie.

**Grupos** (`ctnFormGrupoSim`):

- Nombre único: no puede coincidir con «Control de acceso», «Alarma», «Video» ni «Otros símbolos».
- Orden y estado.
- Los 3 grupos estándar no se renombran, pero reciben símbolos.
- `Clase = "Grupo"`; clave `g<ID>`.

**Símbolo oficial** (`ctnFormOfiSim`):

- Nombre, grupo, archivo `.dxf` o `.svg` (`frmOfiArchivo`, sobre OPPSproyectos sin enviarse; 1 archivo) o código pegado en `txtOfiSvg`.
- ¿Gira?, orden y estado.
- **`tmrOfiLeer`** (700 ms):
  - `.dxf`: llama a `OPPSdxfASvg.Run({name, contentBytes})`; con `ok = "si"` pasa el SVG al convertidor y anota los elementos omitidos;
  - `.svg`: decodifica base64 y UTF-8 con colecciones y `ParseJSON`.
- **`btnOfiConvertir`** convierte el SVG a la plantilla del editor (ver 7.3).
- **`btnOfiGuardar`**:
  - con dibujo nuevo crea una fila nueva y deja la anterior como «Reemplazado»;
  - si solo cambian datos, actualiza la misma fila;
  - queda bloqueado durante la conversión del DXF (`gblOfiDxfConv`).

En la versión publicada esta pantalla no tiene botón de manual. [APP]

---

## 6. Flujos de Power Automate

### 6.0 Inventario

Fuentes: [LST], [FLU], [ANTE] para las fechas de creación de los 13 originales y [MEM] para las de los 4 nuevos.

| # | Flujo | Disparador | Invocado por | Creado | Última modificación (UTC) |
|---|---|---|---|---|---|
| 1 | OPPScreateFolderProy | PowerApps V2 | srcCrear | 07/09/2026 | 23/11/2026 16:36 |
| 2 | OPPSpreCreateMultiples | PowerApps V2 | srcCrear, scrInicio (PP-16) | 28/09/2026 | 29/09/2026 13:01 |
| 3 | OPPScreateMultiples | SharePoint: archivo creado o modificado en OPPSrepositorio (sondeo 1 min) | Automático | 07/09/2026 | 01/10/2026 18:20 |
| 4 | OPPScreateSupEncargados | PowerApps V2 | srcCrear, scrInicio | 02/09/2026 | 27/10/2026 12:13 |
| 5 | OPPScreateEncargado | PowerApps V2 | scrInicio, srcCrear | 22/09/2026 | 23/11/2026 16:36 |
| 6 | OPPSgetImg | PowerApps V2 | Editor | 07/08/2026 | 25/09/2026 20:28 |
| 7 | OPPSgetPdf | PowerApps V2 | Editor de PDF | 10/08/2026 | 25/09/2026 20:24 |
| 8 | OPPSpdf | PowerApps V2 | Editor | 04/08/2026 | 25/09/2026 20:26 |
| 9 | OPPSinformeAdjunto | PowerApps V2 | Editor, scrInicio | 19/11/2026 | 19/11/2026 19:42 |
| 10 | OPPSfinalizarRevisión | PowerApps V2 | scrInicio | 25/09/2026 | 23/11/2026 16:37 |
| 11 | OPPSguardadofinal | PowerApps V2 | scrInicio | 15/09/2026 | 28/10/2026 17:12 |
| 12 | OPPSconsolidadoPDF | SharePoint: archivo creado en OPPSadjuntosFinales (sondeo 1 min) | Automático | 09/10/2026 | 23/11/2026 16:36 |
| 13 | OPPStrazabilidad | SharePoint: elemento creado o modificado en OPPSproyectos (sondeo 1 min) | Automático | 07/10/2026 | 08/10/2026 16:48 |
| 14 | OPPSeliminarProyecto | PowerApps V2 | scrInicio | 19/11/2026 | 19/11/2026 17:32 |
| 15 | OPPSdiasFaltantesDiario | Recurrencia diaria 6:40 (SA Pacific) | Automático | 27/10/2026 | 23/11/2026 17:17 |
| 16 | OPPSdiasfaltantes | Recurrencia diaria 6:50 (SA Pacific) | Automático | 14/09/2026 | 23/11/2026 17:17 |
| 17 | OPPSdxfASvg | PowerApps V2 | scrSimbolos | 01/12/2026 (el usuario lo creó vacío) | 01/12/2026 15:51 |

En todos los correos:

- acción SendEmailV3 del conector Mail;
- política de reintento fija de 10 intentos cada 1 min (PT1M);
- asunto que empieza con «[ESI]»;
- botón o enlace «Abrir la aplicación OPP-S».

[FLU]

### 6.1 OPPScreateFolderProy

- **Entradas** (texto): EditCreate, Nombre, Descripcion, SupervisorOPPS (ID), EncargadoINI (ID), FechaVencimiento, DiasFaltantes, ConceptualFinal.
- **Acciones**:
  1. `Create_item` en OPPSproyectos, con conexión **Invoker**:
     - `No = Nombre_Tipo_dd_MM_yyyy_HH_mm` (UTC−5);
     - `Recibido_OPPS` = hoy (Panamá), `Estado` = «Pendiente por asignar especialista», fecha de vencimiento, días, supervisor, INI y tipo.
  2. `Create_new_folder` en OPPSrepositorio, `Nombre_Tipo_dd_MM_yyyy_HH_mm` en UTC.
  3. `Update_file_properties` de la carpeta: `ProyID`.
  4. **Responde** a la app {rutafolder, idproy}.
  5. Lee supervisor e INI en OPPSencargados.
  6. `Update_item`: `Seguimiento` = «Entregado al Supervisor en OPPS.».
  7. **Correo** «[ESI] Nueva Planta Arquitectónica Asignada para Revisión - {Nombre}» a INI y supervisor.
- **Conectores**: SharePoint (Embedded e Invoker) y Mail.
- **Errores**: reintento del correo. El 27/10 se quitaron 3 acciones finales redundantes que hacían fallar el 100 % de las ejecuciones. [LEEME §5]

### 6.2 OPPSpreCreateMultiples

- **Entradas**: IDproy, RutaFolder (`OPPSrepositorio/<carpeta>`), Archivos (un archivo: {name, contentBytes}). La app lo llama una vez por archivo.
- **Acciones**:
  1. Si es `.pdf`: `CreateFile` en la carpeta y propiedades `editcreate = create`, `ImgPDF = PDF`, `AdjuntosPreliminar = Pendiente`.
  2. Si no: lo mismo con `ImgPDF = IMG`.
  3. Después lista los archivos de la carpeta y les pone `ProyID` y `editcreate = create`.
- **Salida**: ninguna; no tiene acción Response.
- **Conectores**: SharePoint (Embedded).

### 6.3 OPPScreateMultiples (automático)

- **Disparador**: archivo creado o modificado en OPPSrepositorio, con condiciones: no es carpeta, `AdjuntosPreliminar = Pendiente` y extensión `.pdf`. `splitOn` por elemento.
- **Acciones**:
  1. Lee el contenido.
  2. **Adobe `ExportPDFToImage`** (PNG). Guarda el resultado (ZIP) en la carpeta con transferencia en fragmentos.
  3. Crea la subcarpeta `<base del PDF>` y **extrae** el ZIP allí (`ExtractFolderV2`).
  4. Pone `NameFilter` a cada PNG.
  5. Espera 1 min.
  6. Para **todos** los archivos de la biblioteca: `ProyID = ProyID/Value`, `editcreate = create`, `AdjuntosPreliminar = Creado`. [ANA] lo señala como recorrido de toda la biblioteca.
- **Conectores**: SharePoint y Adobe PDF Services (Embedded).

### 6.4 OPPScreateSupEncargados

- **Entradas**: EmailOPPS y EmailINI.
- **Acciones**:
  1. Busca el correo OPPS en OPPSencargados con `Seccion` OPPS o INI (top 1). Nunca toca las filas Admin.
     - Si existe, lo deja con `Seccion = OPPS`. Si era INI, pasa a OPPS.
     - Si no existe, lo crea con la persona por *claims*, `Seccion = OPPS` y `Email`.
  2. Hace lo mismo con el correo INI. Si ya es OPPS, conserva OPPS; si no, INI. Si no existe, lo crea como INI.
  3. **Responde** {idoppsini: «IDOPPS,IDINI», idopps}.
- **Contexto**: la app pasa como EmailINI el correo del usuario actual.
- **Corrección del 09/10**: quien ya era OPPS no se rebaja a INI. [MEM-proyecto-ids]

### 6.5 OPPScreateEncargado

- **Entradas**: Encargado (ID de OPPSencargados) e ID del proyecto.
- **Acciones**:
  1. Lee el proyecto.
  2. `Encargado_OPPS` = ID.
  3. Lee supervisor, especialista e INI.
  4. `Estado` = «En revisión».
  5. **Correo** «[ESI] Planta Arquitectónica - Encargado Asignado - {nombre}» a la unión de supervisor, especialista e INI. Incluye nombre, descripción, vencimiento, días restantes y tipo.
- **Conectores**: SharePoint y Mail.

### 6.6 OPPSgetImg

- **Entrada**: FileRuta.
- **Acciones**: `GetFileContentByPath`. Si la extensión es `svg` responde el cuerpo (texto SVG); si no, el `$content` en base64.
- **Salida**: `imgsvg`.

### 6.7 OPPSgetPdf

- **Entradas**: PdfRuta e Identifier. Identifier no se usa en las acciones.
- **Acciones**:
  1. Lee el PDF.
  2. **Cuenta las páginas**: decodifica a texto, quita `/Type /Pages` y cuenta las apariciones de `/Type /Page`.
  3. Arma un `datauri`.
- **Salida**: {pdf, cantidadpages}.

### 6.8 OPPSpdf (guardado de la edición)

- **Entradas** (11 de texto): nombre, img (SVG), nombre2, img2, ruta, idproyec, attachid, useremail, Comentario, unidad, pdf. Según la definición, `attachid` y `pdf` no se usan en las acciones.
- **Acciones**:
  - Si el nombre termina en `.pdf`, no hace nada: la rama está vacía.
  - Si no:
    1. `CreateFile` del SVG en `/<ruta>`, en fragmentos. Si ya existe con ese nombre, lo **reemplaza** y conserva el ID.
    2. Crea un elemento en OPPScomentarios: `Comentario` en `<p class="editor-paragraph">`, `CreadorComentario` por correo y `UnidadComentario`.
    3. Propiedades del SVG: `ProyID`, `editcreate = editado`, `ImgPDF = IMG`, `ComentariosImagen`.
    4. Agrega el comentario a `OPPSproyectos.Comentarios` (unión con los existentes).
  - Hay otra rama para una segunda imagen (`img2` no vacía) que **solo guarda `nombre2`**. Es inalcanzable desde la app final, que admite una edición por envío.
- **Salida**: ninguna.

### 6.9 OPPSinformeAdjunto

- **Entradas**: Tipo (`edicion` o `revision`), Destino (ruta del SVG editado, o IDs de comentarios separados por comas), Proyecto (ID) y Informe (archivo).
- **Acciones**:
  1. Calcula la etiqueta: «revisión»; «corrección» si el proyecto está en «Comentarios rechazados»; o «edición».
  2. Adjunta al **proyecto** «Informe {etiqueta} yyyyMMdd-HHmmss - {archivo}».
  3. **Responde** {resultado: «recibido»}, haya salido bien o no.
  4. **Revisión**: adjunta «Informe revisión yyyyMMdd_HHmm - {archivo}» a cada comentario de la lista.
  5. **Edición**: espera a que OPPSpdf cree el comentario.
     - Hasta 60 vueltas o 20 min, cada 10 s: lista por REST los archivos de la carpeta y busca el SVG con `ComentariosImagenId` cuyo comentario se creó desde 15 min antes del inicio.
     - Adjunta «Informe {edición|corrección} - {archivo}» al comentario.
     - Si no lo encuentra, `Terminate` con estado Failed y código `SinComentario`.

### 6.10 OPPSfinalizarRevisión

- **Entrada**: ID del proyecto.
- **Acciones**:
  1. Lee el proyecto.
  2. **Comentarios al finalizar** (PP-8): por REST toma los IDs de los comentarios del proyecto sin decisión y los guarda en `varIdsRonda`.
  3. Elige la rama según el estado:
     - si es «Comentarios rechazados» → `Estado` = «Pendiente de aprobación posterior a rechazo»;
     - si no → «Pendiente aprobación».

     En ambos casos `Devuelto_OPPS` = hoy (UTC−5).
  4. Lee supervisor, especialista e INI.
  5. **Espera 1 min** y recopila los informes: adjuntos de los comentarios de la ronda o sin decisión que empiezan por «Informe edición - » o «Informe corrección - ».
  6. **Correo** «[ESI] Planta Arquitectónica - Espera de aprobación - {nombre}» con los enlaces a los informes. Si el envío falla o vence, hay un **correo de respaldo** «sin informes».
  7. Si hay informes, **busca el registro de trazabilidad** del nuevo estado (creado desde 1 min antes del inicio y con `AdjuntosJSON`): hasta 20 vueltas de 1 min, máximo 30 min.
  8. Adjunta cada informe como `<IdComentario>_<nombre>` y agrega a `AdjuntosJSON` objetos con `Tipo` «Informe corrección» (rama de rechazo) o «Informe edición».
- **Errores**: `runAfter` que continúa ante fallos de la recopilación o del correo; bucles `Until` con límite.

### 6.11 OPPSguardadofinal

- **Entradas**:
  - DatosJSON: {IDProyecto, EmailINI, EmailSUPOPPS, EmailEncargado, Imagenes[{Nombre, Estado, Comentario, ComentarioRechazado, RutaAbsoluta}]}. Los campos Email* llevan el ID de OPPSencargados.
  - comentario: HTML de rechazos, o «» si todo está aprobado.
- **Preparación**: lee el logo `/Shared Documents/Imágenes/canaldepanama.png` e inicia 2 plantillas HTML con estilos.
- **Aprobado** (comentario vacío):
  1. `Estado` = «Completado».
  2. Crea la carpeta del proyecto y su subcarpeta «Adjuntos finales» en OPPSadjuntosFinales.
  3. Por cada imagen:
     - copia el archivo a «Adjuntos finales» y le pone las búsquedas de proyecto y personas;
     - agrega al HTML una tarjeta: título, imagen (SVG en línea o `<img>` base64), «Estado: Aprobado/Rechazado» y «Comentario».
  4. Guarda `{No}_Consolidado_{yyyyMMdd_HHmmss}.html` y le pone `ProyectoId`.
- **Rechazado**:
  1. `Estado` = «Comentarios rechazados».
  2. Arma el HTML con todas las imágenes y un recuadro «Comentario de Rechazo».
  3. Guarda `{No}_Rechazo_{…}.html` en la carpeta del proyecto y le pone `ProyectoId`.
- **Correo**: ninguno; lo envía OPPSconsolidadoPDF.
- **Estilo**: el rechazado va en rojo oscuro #A4262C desde el 28/10. [MEM-entrega-final]
- **Conectores**: SharePoint (Embedded).

### 6.12 OPPSconsolidadoPDF (automático)

- **Disparador**: archivo nuevo en OPPSadjuntosFinales cuyo nombre termina en `.html` y contiene `_Consolidado_` o `_Rechazo_`. Sondeo de 1 min; `splitOn`.
- **Acciones**:
  1. Espera 30 s y lee las propiedades. Deduce Tipo (Consolidado o Rechazo), Estado y AprobadoRechazado.
  2. Lee el proyecto y el contenido HTML.
  3. **Office Script CrearZipHtml** (`htmlBase64`) sobre `/Plantillas/OPPSzip.xlsx`.
  4. **Adobe `CreatePDFFromStaticHtml`**: ZIP de entrada, A4, sin encabezado ni pie, región `-ue1`.
  5. Si el PDF se generó, guarda `{No}_{Tipo}.pdf` en la misma carpeta. Si no, el documento final es el HTML.
  6. En los adjuntos del proyecto, borra uno con el mismo nombre y adjunta el documento final.
  7. Lee las personas y los comentarios (REST por rango de IDs) y arma la lista de motivos de rechazo.
  8. **Informes de revisión**: adjuntos del proyecto «Informe revisión …» posteriores a la revisión anterior (HTML previo del proyecto o, como mínimo, 30 min antes) y hasta 1 min después del HTML actual (PP-8).
  9. **Correo**:
     - Rechazo: «[ESI] Planta Arquitectónica Rechazada - {No}», con los motivos.
     - Aprobación: «[ESI] Planta Arquitectónica Completada - {No}».

     Va a la unión de especialista, INI y supervisor, con el **documento final adjunto** (el único adjunto que admite Mail) y los informes como enlaces. Si falla, sale una versión sin adjunto que nombra el documento.
  10. **Trazabilidad**: busca el registro del estado (creado desde 30 min antes del HTML y con `AdjuntosJSON`; hasta 20 × 1 min, máximo 30 min). Adjunta el documento final y los informes y actualiza `AdjuntosJSON` y `CantidadAdjuntos`.
- **Conectores**: SharePoint, Excel Online (Business), Adobe PDF Services y Mail (Embedded).
- **Respaldo**: si falla el ZIP o Adobe, se usa el HTML. [MEM-proyecto-ids]

### 6.13 OPPStrazabilidad (automático)

- **Disparador**: elemento creado o modificado en OPPSproyectos (sondeo de 1 min; `splitOn`).
- **Acciones**:
  1. `GetItemChanges` de la ventana del disparador.
  2. **Solo si cambió `Estado`** o el elemento es nuevo, y el estado no está vacío:
     1. Si el estado es «Pendiente por asignar especialista», espera 5 min para que terminen de subirse los archivos.
     2. Lee el proyecto por REST con sus personas y comentarios.
     3. Arma el HTML de los comentarios y de los rechazados.
     4. Lee los archivos del proyecto (`ProyIDId`) y elige qué guardar:
        - etapa inicial (asignar o en revisión): los **originales** de la carpeta del proyecto (`create`, IMG/PDF);
        - otras etapas: todos los **.svg** del proyecto.
     5. Crea el registro por REST con los campos de 4.2.
     6. Por cada archivo, lo copia como adjunto `<ID>_<nombre>` y agrega su objeto a `AdjuntosJSON`, con el comentario asociado.
     7. Actualiza `AdjuntosJSON` y `CantidadAdjuntos`.
- **Conectores**: SharePoint (Embedded).

### 6.14 OPPSeliminarProyecto

- **Entrada**: IDProyecto.
- **Acciones**:
  1. Comprueba que siga siendo «nuevo»: estado «Pendiente por asignar especialista», sin `Encargado_OPPS` y sin comentarios.
  2. Por REST, envía a la **papelera de reciclaje** las carpetas y los archivos sueltos de OPPSrepositorio con ese `ProyID`, y el elemento del proyecto.
- **Respuestas**:
  - {resultado: «eliminado», …};
  - {resultado: «no», mensaje: «El proyecto ya no es nuevo…»};
  - si falla: {resultado: «error», …}.

### 6.15 OPPSdiasFaltantesDiario

- **Disparador**: todos los días a las 6:40 (SA Pacific Standard Time). Creado el 27/10 con hora 6:00; el 20/11 pasó de 7:30 a 6:40. [MEM-pp6] No consta cuándo pasó de 6:00 a 7:30.
- **Acciones**:
  1. Lee los encargados (top 5000) y los proyectos con `Estado ne 'Completado'`.
  2. Recorre los proyectos de uno en uno (concurrencia 1):
     - `Dias_faltantes = vencimiento − hoy (Panamá)`;
     - `Dias_transcurridos` desde la creación;
     - **solo si cambió** respecto de lo guardado, escribe `Dias_Faltantes`. Así es idempotente y nunca toca `Estado`.
  3. Calcula el **tipo de aviso**:
     - **semana**: faltan de 0 a 7 días y se cumple uno de estos casos: justo 7; antes había más de 7; proyecto de 1 día o menos; o recuperación de una ejecución perdida;
     - **atraso** o **semanal**: cada 7 días desde la creación, según esté vencido o no.
  4. Destinatarios según el estado (ver 1.6).
- **Correos**:
  - «[ESI] Falta una semana… / Faltan N días… / La fecha de vencimiento es hoy / Falta 1 día…». Es de importancia alta, así que el asunto lleva «[ESI] IMPORTANTE - ».
  - «[ESI] Recordatorio: Planta Arquitectónica con atraso - {nombre}».
  - «[ESI] Recordatorio semanal de Planta Arquitectónica - {nombre}».

  El cuerpo lleva una tabla de datos y responsables y la «Acción requerida».

### 6.16 OPPSdiasfaltantes

- **Disparador**: todos los días a las 6:50.
- **Acciones**:
  - Actualiza `Dias_Faltantes` si cambió.
  - Si faltan **5 días o menos** (incluidos los vencidos), envía cada día «[ESI] URGENTE - {Planta vencida hace N día(s) | La fecha de vencimiento es hoy | Falta 1 día… | Faltan N días…} - {nombre}» con la acción pendiente.
  - No cambia `Estado`. La versión anterior al 20/11 escribía «Vencido» y «Próximo a vencer», que no existen como opciones.

### 6.17 OPPSdxfASvg

- **Entrada**: Archivo (`file`: {name, contentBytes}).
- **Acciones**:
  1. Si `length(contentBytes) ≤ 6.000.000` caracteres, ejecuta el **Office Script DxfASvg** (`dxfBase64`) sobre `/Plantillas/OPPSzip.xlsx`. Reintento exponencial: 2 intentos, de 5 a 30 s.
  2. Analiza el JSON resultante.
- **Respuestas**:
  - Normal: {ok: «si»/«no», svg, mensaje, omitidas}.
  - Si el script falla: «No se pudo convertir el archivo en este momento…».
  - Si es muy grande: «El DXF es muy grande (más de 4 MB)…».
- **Hallazgo del 01/12**: el conector entrega al script `contentBytes` **ya decodificado** (texto DXF). El script acepta las dos formas. [MEM-pp18]

---

## 7. Office Scripts y otros scripts

### 7.1 CrearZipHtml (Office Script, TypeScript)

**Propósito**: Adobe «Convert Static HTML to PDF» exige un ZIP con `index.html`. Office Scripts no tiene librerías de compresión. [ZIP]

**Algoritmo**:

1. Decodifica el base64 del HTML a bytes (alfabeto propio).
2. Calcula el **CRC-32** con una tabla y el polinomio `0xEDB88320`.
3. Escribe un ZIP de una entrada, método «almacenado» (sin compresión), con fecha 01/01/1980:
   - encabezado local `0x04034b50`;
   - datos;
   - directorio central `0x02014b50`;
   - fin de directorio `0x06054b50`.
4. Devuelve el ZIP en base64.

Lo llama OPPSconsolidadoPDF.

### 7.2 DxfASvg (Office Script, TypeScript, 680 líneas)

**Propósito**: convertir un símbolo exportado de AutoCAD como «AutoCAD 2018 DXF», con «Seleccionar objetos», en un SVG negro sobre blanco de 100 unidades. [DXF]

**Algoritmo**:

1. **Entrada**:
   - detecta si recibió texto DXF (`0 / SECTION`) o base64;
   - decodifica el base64 como UTF-8 y, si no es válido, como Windows-1252;
   - rechaza el DXF binario.
2. **Lectura** por pares código/valor. Secciones:
   - `TABLES`: capas apagadas o inmovilizadas, que se ocultan;
   - `BLOCKS`;
   - `ENTITIES`.

   Agrupa VERTEX y ATTRIB hasta SEQEND.
3. **Entidades** convertidas a figuras con matrices 2D: LINE, LWPOLYLINE y POLYLINE (con *bulge* para los arcos), CIRCLE, ARC, ELLIPSE, SPLINE (De Boor con nodos y pesos), SOLID y TRACE, HATCH sólido (contornos de polilínea y aristas), TEXT, MTEXT, ATTRIB, WIPEOUT e INSERT (bloques anidados, escalados, girados y en espejo; sistema de coordenadas del objeto con extrusión).
   - Ignora cotas y puntos y anota lo omitido.
4. **Une tramos**: líneas abiertas que se tocan, con tolerancia de 1e-4 del lado mayor. Si se cierran, pasan a figura cerrada.
5. **SVG**:
   - escala el dibujo a 92 de 100, con margen 4, e invierte el eje Y;
   - capa 1: relleno blanco de las figuras cerradas;
   - capa 2: trazos negros de 3,2 (o el grosor de la polilínea), rellenos sólidos y textos Arial en negrita;
   - números con hasta 2 decimales.
6. **Límites**:
   - si el SVG pasa de 18.000 caracteres, lo rechaza;
   - en un DXF R12 (versión anterior a `AC1015`) pide guardarlo como 2018, porque los sombreados llegan partidos.
7. **Salida**: JSON {ok, mensaje, svg, figuras, omitidas, diag}.

**Pruebas**: TypeScript estricto (`tsc --strict`), Node (`probar_local.mjs`), validación con el convertidor real de la app (`validar_app.py`) y DXF generados con AutoCAD. [MEM-pp18]

### 7.3 Convertidor SVG → plantilla del editor (Power Fx, en `btnOfiConvertir`)

[APP], [MEM-pp17]

1. Quita los comentarios.
2. Separa en piezas (etiquetas y texto) con `MatchAll` y calcula la profundidad y los atributos (el estilo tiene prioridad).
3. Lleva el `viewBox` a un cuadro de 100 × 100 centrado y compone las transformaciones (M·T·M⁻¹).
4. Cambia colores: relleno oscuro → `{k}` (tinta), claro → blanco; las letras con `{t}` (halo).
5. Rechaza `image`, `use`, `style`, degradados, `defs` no vacíos y `url(`.
6. Escribe los números con formato fijo «0.00». Con «0.##», Power Apps escribe «25.» y Edge lo lee mal.
7. Resultado en `gblOfiRes`: «OK|plantilla» o «ERROR|motivo».

El trabajo va por pasos con colecciones para no superar el límite de anidamiento.

### 7.4 Scripts de desarrollo y verificación («cómo se hizo»)

Fuentes: [MEM-entrega-final] y [MEM-pp*].

- **Generadores de pantallas por reemplazo exacto**, sobre la versión publicada descargada:
  - `D:\ClaudeTemp\OPPS-final\scripts\editor_unico.py`;
  - `ppN\generar.py` de cada iteración (`pp5` a `pp18`);
  - `simbolo_pfx.py`, `pantalla_simbolos.py`, `csv_simbolos.py` (PP-11);
  - `estandar.py`, `estandar_pfx.py` (PP-12);
  - `generar_editor.py`, `generar_simbolos.py` (PP-17).
- **Generadores y publicadores de flujos**: `flujos_correo.mjs`, `supencargados.mjs`, `guardadofinal.mjs`, `flujo_diario.mjs`, `ppN\generar_flujos.mjs`, `correos_pa\transformar.py`.
- **Descarga y respaldo**: `descargar_app_publicada.mjs`, `respaldar_app.mjs`, `respaldar_flujos.mjs`.
- **Verificación de Power Fx**:
  - `verificar_pfx.py` (sintaxis con Microsoft.PowerFx.Core);
  - `verificar_tipos.py` / `pfx_bind` (tipos con el intérprete);
  - `pfx_run`, `pfx_eval`, `pfx_mut` (ejecutan fórmulas reales);
  - `pfx_botones` (los `OnSelect` de guardado).
- **Validación de YAML**: `yaml_utils.py` y el lector oficial PaYaml de pac (`payaml48`, `payaml`).
- **Corpus de pruebas**: 67 SVG reales del historial de OPPSpdf (`diag_svg/corpus`).
- **Manual**:
  - `manual\manual.py` → HTML → Edge sin ventana `--print-to-pdf`;
  - capturas con Firefox (WebDriver BiDi, `bidi.mjs`) y Edge (CDP, `cdp.mjs`);
  - parches `cambios_pp11.py`, `cambios_pp17.py`, `cambios_pp18.py`;
  - portada con `portadas\aplicar_portada.py`.

---

## 8. Notificaciones e informes

### 8.1 Catálogo de correos

Todos usan el conector Mail SendEmailV3 y llevan el asunto con «[ESI]». [FLU]

| Flujo | Asunto | Cuándo | Para | CC | Adjunto | Respaldo |
|---|---|---|---|---|---|---|
| OPPScreateFolderProy | Nueva Planta Arquitectónica Asignada para Revisión - {Nombre} | Al crear | INI y supervisor | — | — | — |
| OPPScreateEncargado | Planta Arquitectónica - Encargado Asignado - {nombre} | Al asignar especialista | Supervisor, especialista, INI | — | — | — |
| OPPSfinalizarRevisión | Planta Arquitectónica - Espera de aprobación - {nombre}, con 2 textos: revisión y reenvío tras rechazo | Al finalizar o reenviar | Supervisor, especialista, INI | — | Informes como enlaces | «Correo_sin_informes» |
| OPPSconsolidadoPDF | Planta Arquitectónica Completada - {No} / Planta Arquitectónica Rechazada - {No} (con los motivos) | HTML nuevo en OPPSadjuntosFinales | Especialista, INI, supervisor | — | Documento final (PDF o HTML); informes de revisión como enlaces | Sin adjunto, con el nombre del documento |
| OPPSdiasFaltantesDiario | «IMPORTANTE - Falta una semana…» u otras variantes / Recordatorio … con atraso / Recordatorio semanal … | Diario 6:40, si corresponde | Responsable de la siguiente acción | Los demás | — | — |
| OPPSdiasfaltantes | URGENTE - {situación} - {nombre} | Diario 6:50 con ≤5 días o vencido | Responsable | Los demás | — | — |

Cada correo lleva un botón «Abrir la aplicación OPP-S» con el enlace de la app (ver Datos internos). Desde el 28/10 el estado «Rechazado» va en #A4262C. [LEEME], [MEM-entrega-final]

### 8.2 Conector Mail: límites y adaptaciones

Desde el 23/11/2026 [MEM-correos]:

- **Límites por conexión**: 100 llamadas cada 24 h y 5 cada 5 min.
- **Volumen medido** (26/10–23/11/2026): **102 correos**, de ellos 94 de OPP-S y 8 de Entregables. Máximo 34 en un día (28/10). [CORREOS], [MEM-correos]
- **Sin importancia**: donde era «Alta», el asunto lleva «IMPORTANTE - ».
- **Un solo adjunto por correo**: los informes van como enlaces.
- **`cc` no admite `null`**: se usa «». Corregido el 23/11 en OPPSdiasFaltantesDiario y OPPSdiasfaltantes.
- **Enlace de baja**: cada correo trae un enlace para darse de baja que no se puede quitar. Quien lo use deja de recibir correos de Power Automate.

### 8.3 Documento consolidado (PDF)

Se genera en dos pasos:

1. OPPSguardadofinal arma el HTML.
2. OPPSconsolidadoPDF hace HTML → ZIP (CrearZipHtml) → PDF (Adobe, A4).

[FLU]

**Contenido**:

- encabezado con el logo del Canal y el título «Consolidación de documentos y sus comentarios asociados - {carpeta del proyecto}»;
- por cada imagen: nombre, imagen (SVG en línea, ancho 350 px, o PNG/JPG en base64) y recuadro con «Estado: Aprobado/Rechazado» y «Comentario»;
- un salto de página entre imágenes (`page-break-after`);
- en el documento de rechazo, un recuadro final «Comentario de Rechazo».

**Estilo**: Segoe UI. Borde de comentario #003e6b; rechazado #A4262C.

**Destino**: el documento final se guarda en OPPSadjuntosFinales, se adjunta al proyecto (reemplaza el anterior del mismo nombre) y a la trazabilidad, y se envía por correo. Si Adobe o el script fallan, el documento final es el HTML.

### 8.4 Informes adjuntos (PP-5, PP-6)

| Momento | Quién | Dónde se guarda | Nombre |
|---|---|---|---|
| Edición o corrección (editor) | Especialista OPPS | Comentario de la edición | `Informe edición - {archivo}` / `Informe corrección - {archivo}` |
| ídem | ídem | Proyecto | `Informe {edición\|corrección} yyyyMMdd-HHmmss - {archivo}` |
| ídem | ídem | Trazabilidad del paso «Pendiente…», vía OPPSfinalizarRevisión | `<IdComentario>_<nombre>`; Tipo «Informe edición» o «Informe corrección» |
| Revisión (decisión INI) | Encargado INI | Cada comentario evaluado | `Informe revisión yyyyMMdd_HHmm - {archivo}` |
| ídem | ídem | Proyecto | `Informe revisión yyyyMMdd-HHmmss - {archivo}` |
| ídem | ídem | Trazabilidad «Completado» / «Comentarios rechazados», vía OPPSconsolidadoPDF | Tipo «Informe revisión» |

En la app [APP]:

- la miniatura de Inicio excluye los informes;
- `scrTrazabilidad` los muestra aparte;
- los correos los enlazan.

---

## 9. Seguridad, permisos, validaciones y manejo de errores

### 9.1 Acceso y permisos

- **Acceso a la app**: compartida con 6 usuarios y ningún grupo (01/12/2026). [META09]
- **Roles**: se aplican **en la interfaz** (visibilidad y `DisplayMode`) a partir de OPPSencargados (ver 1.2 y 1.5). La app no define permisos de datos propios.
- **Permisos de SharePoint del sitio y de las listas**: no consta. [ANA §10] los indica como no verificables.
- **Identidad de los flujos**: usan conexiones **Embedded** del propietario, así que escriben con su identidad. La excepción es el alta del proyecto (conexión **Invoker**).
- **Escritura directa del usuario**: la app escribe directamente en OPPScomentarios, OPPSsimbolos y «OPP-S trazabilidad». Los usuarios necesitan permiso de edición en esas listas.
  - En la PP-16 quedó «pendiente de comprobar en real» que los usuarios OPPS puedan crear elementos en «OPP-S trazabilidad». [MEM-pp16]
- **DLP**: «Compliant». Conectores estándar; la app usa la acción HTTP de SharePoint (`appUsesSharepointHttpAction = true`). [META09]
- **Rutas frágiles**: carpetas `Plantillas` e `Imágenes` de Documents. [ANA] recomienda restringir su edición.
- **Riesgo conocido de filtrado** [ANA §5]: `Gallery2` usa `in` (contiene) sobre el correo del especialista. Un correo contenido en otro, por ejemplo con prefijo «est-», puede hacer ver proyectos ajenos. Las fuentes no registran que se haya corregido.
- **Límite de 500 filas**: varias consultas no se delegan (`in`, `Lower`, `EndsWith`, `Full Path`). Pasadas 500 filas, los elementos nuevos pueden quedar fuera. Inicio ya usa `ProyID.Id` en las validaciones nuevas. [ANA §5], [MSAPP]

### 9.2 Validaciones principales

Fuente: [APP].

- **Creación**:
  - campos obligatorios y al menos 1 adjunto (máximo 15);
  - vencimiento entre 5 y 21 días;
  - «Crear encargado» deshabilitado sin persona elegida.
- **Finalizar revisión**: requiere al menos un `.svg` del proyecto (`btnAccion1Inicio.DisplayMode`).
- **Decisión INI**:
  - todas las ediciones evaluadas;
  - cada rechazo con motivo, porque «Enviar y guardar» está deshabilitado mientras falte alguno;
  - INI solo evalúa lo no aprobado antes.
- **Editor**:
  - nombre obligatorio, sin «/», y nunca repetido en la carpeta (salvo la corrección de un rechazado);
  - una edición por envío;
  - bloqueo del doble clic (`gblGuardando`);
  - «Guardar edición» deshabilitado mientras hay un movimiento sin confirmar;
  - tamaño de símbolo entre 2 px y el lado mayor.
- **OPPS no puede editar** mientras el proyecto está pendiente de aprobación (`Button2.DisplayMode`).
- **Eliminar**: solo proyectos nuevos, y el flujo lo vuelve a comprobar.
- **Adjuntos de OPPS**:
  - extensiones pdf, jpg, jpeg o png;
  - unidad OPPS y estado permitido;
  - sin nombres repetidos;
  - el registro en la trazabilidad va primero: si falla, no se sube nada (`OnFailure`).
- **Símbolos**:
  - nombre obligatorio y único entre los activos (por grupo, en los oficiales);
  - color `#RRGGBB`;
  - letra sin «|»;
  - grupos con nombre único;
  - DXF de hasta unos 4 MB y SVG de hasta 18.000 caracteres;
  - el SVG debe convertirse sin errores antes de guardarse.

### 9.3 Manejo de errores

**App** [APP]:

- `IfError` en el guardado de decisiones (Inicio, ×2), en el editor (×8) y en Símbolos (×9).
- Notificaciones con `Notify`: 17 en Inicio, 11 en el editor, 5 en Crear.
- `OnFailure` en el formulario de adjuntos.
- Mensaje de error del flujo de eliminación.
- Mensaje alternativo si `OPPSdxfASvg.Run` falla.

**Flujos** [FLU]:

- Reintentos fijos de 10 × 1 min en todos los correos.
- Correos de respaldo «sin informes» o «sin adjunto» (`runAfter` Failed/TimedOut).
- Respaldo a HTML si falla la conversión a PDF.
- Bucles `Until` con límite: 20 × 1 min / 30 min; 60 × 10 s / 20 min.
- Ramas que continúan con `runAfter` Failed, Skipped y TimedOut.
- `Terminate` controlado en OPPSinformeAdjunto.
- Respuestas de error explícitas en OPPSeliminarProyecto y OPPSdxfASvg.
- Reintento exponencial del script DXF.
- Escrituras idempotentes en los flujos diarios: solo escriben si el valor cambió.

---

## 10. Pruebas, problemas resueltos y manual de usuario

### 10.1 Pruebas y problemas resueltos

| Fecha | Hallazgo o prueba | Resolución o resultado | Fuente |
|---|---|---|---|
| 15/09–06/10/2026 | Fallas recurrentes en la creación de carpetas, la carga múltiple y el guardado final | Ajustes iterativos; la tasa semanal de fallas bajó de 19,4 % a 6,3 % | [ANTE] contenido.py |
| 08/10/2026 | El historial debía conservar los documentos y comentarios de cada etapa | Se reconstruyó OPPStrazabilidad: un registro por cambio de estado | [ANTE], [MEM-proyecto-ids] |
| 09/10/2026 | Un INI que registraba a un OPPS lo rebajaba a INI | OPPScreateSupEncargados conserva OPPS | [MEM-proyecto-ids] |
| 26–27/10/2026 | OPPScreateFolderProy fallaba en el 100 % de las ejecuciones; OPPSguardadofinal falló con un comentario `null` (proyecto 145); estado inexistente en finalizar; riesgo de quitar Admin; contadores en 0; orden por texto; combo INI vacío; 2 correos a la app antigua | Corregidos y publicados el 27/10 | [LEEME §5] |
| 28/10/2026 | Al reabrir un SVG «se abrió sin los símbolos»; luego «imagen en blanco» porque OPPSgetImg tardó 6,0 s | Editor v5–v7: copia en `<metadata>`, recuperación por niveles y montaje al llegar la descarga. **Corpus de 67 SVG: 67/67 recuperados, 51 idénticos al píxel**, ida y vuelta idéntica | [MEM-entrega-final] |
| 28/10/2026 | Corregir un rechazado creaba un archivo nuevo | v8: guarda encima, con el mismo nombre; 10 casos probados con los `OnSelect` reales | [MEM-entrega-final] |
| 19/11/2026 | Prueba de solo lectura de PP-5 | Correcta; flujos creados | [MEM-pp5] |
| 19/11/2026 | Prueba real, proyecto 163 (ciclo en 4 min): un informe se perdía si se revisaba dentro del minuto de espera, y el consolidado tomaba informes de 30 min atrás | PP-8: corregido y probado con un flujo temporal | [MEM-pp6] |
| 20/11/2026 | Ciclo completo con el proyecto de prueba «Planta ejemplo manual» para las capturas del manual | Queda «Completado» | [MEM-manual] |
| 23/11/2026 | Mail V3 rechaza `cc: null` (400) | `''` en 5 flujos, entre ellos los 2 diarios de OPPS; reenvío correcto | [MEM-correos] |
| 24/11/2026 | Al pegar en Studio: PA1011 «Variant is required» y PA1001 con el editor de 762 mil caracteres | Variant en contenedores; editor compacto de 739 mil caracteres | [MEM-pp11] |
| 26/11/2026 | PP-12: 176 casos Power Fx = Python; corpus 67/67; sintético de 140 formas idéntico | Correcto | [MEM-pp12] |
| 26/11/2026 | Studio cambia X y Width de los controles de plantilla de galería (`Width = 1`) | PP-13 a PP-15: anchos por fórmula, `PaddingLeft` y `Min` | [MEM-pp13], [MEM-pp15] |
| 26/11/2026 | PP-16: 9 casos de «Subir» más el registro, temporizador y 18 fórmulas con 0 errores de tipos | Correcto | [MEM-pp16] |
| 30/11/2026 | PP-17 en la app real: con «0.##» la «F» del SVG quedaba corrida; el formulario de archivo mostraba «No item to display» | Formato «0.00»; `DefaultMode = FormMode.New` | [MEM-pp17] |
| 01/12/2026 | PP-18: PA1001 por saltos de línea CRLF; el script recibía el DXF ya decodificado | YAML con LF; el script acepta texto y base64. Prueba real con «Luz estroboscópica» dibujada en AutoCAD 2027: convertida, creada en «Alarma» y después dejada inactiva. 6 ejecuciones correctas de OPPSdxfASvg el 01/12 | [MEM-pp18], [RUN] |

### 10.2 Manual de usuario

- **Formato**: PDF de **41 páginas** con 62 figuras, todas capturas reales. 8.392.546 bytes. Generado el 01/12/2026 17:12Z con Edge sin ventana. Se publica en la biblioteca Documents del sitio. [MAN], [MEM-manual]
- **Evolución del número de páginas**: 27 (20/11) → 30 (24/11) → 37 (30/11) → 40 → 41 (01/12). Portada nueva el 23/11. [MEM-manual]
- **Estructura** (marcadores del PDF):
  - 1 Introducción (pág. 3): propósito, roles, flujo y estados, acceso y notificaciones.
  - **Usuario INI** (pág. 5):
    - A1 Inicio (6);
    - A2 Crear proyecto (9);
    - A3 Aprobar o rechazar (11): rechazar con motivo, evaluar lo corregido, consolidar;
    - A4 Trazabilidad (14).
  - **Usuario OPPS** (pág. 16):
    - B1 Inicio (17);
    - B2 Asignar especialista (18);
    - B3 Editar adjuntos (19);
    - B4 Editor de imágenes (20): herramientas, símbolos y leyenda, guardar y enviar;
    - B5 Visor y editor de PDF (24);
    - B6 Finalizar la revisión (26);
    - B7 Corregir rechazados (27);
    - B8 Trazabilidad (28);
    - B9 Símbolos del editor (29): grupos, símbolo oficial, desde AutoCAD (32), editar, genéricos (37), efecto sobre lo ya colocado (38);
    - B10 Agregar un adjunto durante la revisión (40).
- **Enlaces desde la app** [APP]:
  - Inicio: `#page=17` (OPPS) o `#page=6` (resto);
  - Crear: `#page=9`;
  - Editor: `#page=20`.
  - La pantalla Símbolos no tiene enlace en la versión publicada. La memoria indica la pág. 29 como destino previsto. [MEM-manual]

---

## 11. Métricas cuantitativas

### 11.1 Ejecuciones de flujos

Historial disponible al 03/12/2026: del 27/10 al 03/12/2026. Fuente: [RUN] `metricas_ejecuciones_opps.json`.

| Flujo | Ejecuciones | Correctas | Desde | Hasta | Duración mediana (s) | P25–P75 (s) | Máx. (s) |
|---|---|---|---|---|---|---|---|
| OPPStrazabilidad | 193 | 193 | 28/10 | 01/12 | 2,2 | 1,0–6,1 | 313,8 |
| OPPSgetImg | 49 | 49 | 12/11 | 01/12 | 1,1 | 0,8–1,6 | 5,8 |
| OPPScreateSupEncargados | 44 | 44 | 12/11 | 30/11 | 4,7 | 3,6–9,3 | 29,4 |
| OPPSgetPdf | 35 | 35 | 12/11 | 30/11 | 1,4 | 0,6–3,3 | 12,6 |
| OPPSguardadofinal | 35 | 35 | 27/10 | 26/11 | 12,5 | 8,9–19,1 | 94,7 |
| OPPSpdf | 33 | 33 | 12/11 | 30/11 | 2,4 | 2,0–3,0 | 7,6 |
| OPPSdiasFaltantesDiario | 32 | 32 | 02/11 | 03/12 | 3,3 | 1,4–6,8 | 25,1 |
| OPPSpreCreateMultiples | 31 | 31 | 27/10 | 30/11 | 4,5 | 3,2–6,6 | 22,6 |
| OPPScreateFolderProy | 28 | 28 | 28/10 | 30/11 | 3,8 | 2,8–4,6 | 8,2 |
| OPPScreateEncargado | 27 | 27 | 27/10 | 30/11 | 1,9 | 1,8–2,7 | 7,3 |
| OPPSfinalizarRevisión | 25 | 25 | 12/11 | 30/11 | 69,8 | 65,3–134,4 | 147,2 |
| OPPSinformeAdjunto | 25 | 25 | 19/11 | 26/11 | 14,6 | 7,4–20,2 | 24,9 |
| OPPSconsolidadoPDF | 24 | 24 | 12/11 | 26/11 | 124,5 | 115,7–139,2 | 256,6 |
| OPPScreateMultiples | 24 | 24 | 28/10 | 30/11 | 120,2 | 97,2–174,5 | 396,6 |
| OPPSdiasfaltantes | 13 | 13 | 21/11 | 03/12 | 1,2 | 0,6–1,4 | 1,6 |
| OPPSdxfASvg | 6 | 6 | 01/12 | 01/12 | 8,0 | 6,5–8,7 | 11,9 |
| OPPSeliminarProyecto | 1 | 1 | 19/11 | 19/11 | 3,8 | — | 3,8 |
| **Total** | **625** | **625 (100 %)** | | | | | |

**Por mes**: octubre 67, noviembre 542, diciembre (hasta el 03/12) 16. Sin fallas.

**Por semana** (lunes): 27/10: 74 · 03/11: 28 · 10/11: 80 · 17/11: 185 · 24/11: 242 · 01/12: 16. Sin fallas.

En el historial aparecen 28 ejecuciones de OPPScreateFolderProy (28/10–30/11), es decir 28 proyectos creados desde la app, incluidas las pruebas. También aparece 1 eliminación de proyecto (19/11). [RUN]

**Periodo anterior (informe de avance)**, del 15/09 al 20/10/2026, con 13 flujos: 793 ejecuciones (698 correctas, 88,0 %; 90 fallidas; 5 canceladas). Tasa semanal de fallas de 19,4 % a 6,3 %. [ANTE] metricas_ejecuciones.json y contenido.py

### 11.2 Correos

- **102 correos** del 26/10 al 23/11/2026 por flujo:
  - OPPSfinalizarRevisión 27;
  - OPPSconsolidadoPDF 25;
  - OPPScreateEncargado 20;
  - OPPScreateFolderProy 20;
  - OPPSdiasFaltantesDiario 2;
  - flujos de Entregables, que no son de OPP-S: 8.
- Máximo 34 en un día (28/10/2026). [CORREOS]

### 11.3 Datos en SharePoint

| Fecha | Proyectos | Comentarios | Encargados | Trazabilidad | Repositorio | Adjuntos finales | Fuente |
|---|---|---|---|---|---|---|---|
| 23/10/2026 | 3 (2 conceptuales, 1 final; 1 completado según el informe) | 4 (3 aprobados) | 4 (3 OPPS, 1 INI) | 7 | 25 | 8 | [ANTE] metricas_listas.json, contenido.py |
| 26/10/2026 | 5 | 5 | 4 | 17 | 33 | 11 | [BKP] resumen_listas.json |
| 19/11/2026 | No consta | No consta | 5 (4 OPPS, 1 INI) | No consta | No consta | No consta | `pp8\encargados.json` |
| 03/12/2026 (versión final) | No consta: no hubo acceso de lectura a SharePoint desde esta sesión | | | | | | — |

Otros datos:

- **IDs de proyecto**: los observados en las pruebas llegan a 163 (19/11). Incluyen elementos de prueba y eliminados; no son un conteo. [MEM-pp6]
- **Datos de prueba que quedan** [MEM-manual], [MEM-pp17], [MEM-pp18]:
  - proyecto «Planta de prueba manual_Diseño conceptual_30_11_2026_17_33», en revisión;
  - grupo «Sistema de alarma contra incendio» con 3 oficiales inactivos;
  - oficial «Luz estroboscópica», inactivo.
- **OPPSsimbolos**: el 01/12 la pestaña de genéricos mostraba 7 filas, porque faltaba «Lector de acceso (Prox.)». [MEM-pp17]

### 11.4 App y desarrollo

- **Pantallas y controles**: 6 pantallas y 537 controles en YAML. `ControlCount` interno: 685. [APP], [MSAPP]
- **Tamaño de los YAML**: 1.334.562 bytes en total; el editor ocupa 737.809. [APP]
- **Versiones**: al menos 234; al menos 163 publicadas (29/09–01/12/2026). [VER08], [VER09]
- **App Checker**: 609 resultados, 0 errores de análisis o enlace. [MSAPP]
- **Flujos**: 13 en octubre y **17** en la versión final. [ANTE], [LST]
- **Símbolos del editor**: 22 estándar + 8 de siempre + los genéricos, grupos y oficiales de la lista. [APP]
- **Manual**: 41 páginas y 62 figuras. [MAN]
- **Pruebas**: corpus de 67 SVG; 176 casos de dibujo (PP-12); sintético de 140 formas. [MEM-entrega-final], [MEM-pp12]

---

## 12. Archivos fuente relevantes

**Versión final de la app**

- `D:\ClaudeTemp\OPPS-final\app_actual\20261201T160949Z\Src\` con `App.pa.yaml`, `_EditorState.pa.yaml`, `scrInicio.pa.yaml`, `srcCrear.pa.yaml`, `scrEditorImagenFinal_2.pa.yaml`, `scrEditorPdf.pa.yaml`, `scrTrazabilidad.pa.yaml`, `scrSimbolos.pa.yaml` y `version.json`.
- `D:\ClaudeTemp\OPPS-final\app_actual\20261201T160949Z\OPP-S__20261201T160949Z.msapp`, que contiene `Properties.json`, `Header.json`, `References\DataSources.json` y `AppCheckerResult.sarif`.
- Versiones publicadas anteriores, para comparar: `D:\ClaudeTemp\OPPS-final\app_actual\<versión>\Src\`.

**Flujos**

- Definiciones vigentes descargadas el 03/12/2026: `D:\ClaudeTemp\InformeFinal\inventario\_trabajo_opps\flujos\<Flujo>__<id>.json` (17 archivos).
- Resumen legible: `D:\ClaudeTemp\InformeFinal\inventario\_trabajo_opps\flujos_detalle.txt`.
- Entrega y respaldos:
  - `D:\FLUJOS OPPS\OPP-S entrega final\02_Flujos\`;
  - `...\09_Respaldo_01-12-2026\flujos\` (17 flujos, previo a PP-18);
  - `...\06_…`, `07_…`, `08_Respaldo_…\flujos\`.
- Octubre: `D:\FLUJOS OPPS\flujos\` y `D:\FLUJOS OPPS\backup final\flujos\` (13 flujos, 26/10).

**Office Scripts**

- `D:\ClaudeTemp\OPPS-final\pp18\DxfASvg.ts` (y `DxfASvg.osts`).
- `D:\FLUJOS OPPS\OfficeScript_CrearZipHtml.ts`, con copia en `D:\Proyectos práctica JFUMAROLA\OPP-S\OfficeScript_CrearZipHtml.ts` y `pp18\CrearZipHtml.osts`.
- DXF y SVG de prueba: `D:\ClaudeTemp\OPPS-final\pp18\dxf\`, `pp18\svg\` y `01_App_pantallas\PP-18_01-12\DXF de prueba\`.

**SharePoint**

- `D:\FLUJOS OPPS\backup final\sharepoint\` (26/10): `inventario_sitio.json`, `resumen_listas.json` y `listas\<Lista>\esquema_campos.json`, `vistas.json`, `elementos.json`, `<Lista>_con_esquema.csv`.
- `D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-11_24-11\OPPSsimbolos.csv` (esquema inicial de OPPSsimbolos).
- CSV de listas: `D:\Proyectos práctica JFUMAROLA\OPP-S\OPPSproyectos.csv`, `OPPSencargados.csv`, `OPPScomentarios.csv`, `OPPStrazabilidad.csv`.

**Entregas, análisis y respaldos**

- `D:\FLUJOS OPPS\OPP-S entrega final\LEEME_ENTREGA.md` y `03_Analisis\01_Analisis_SharePoint_OPPS.md`, `02_Revision_flujos_y_app.md`, `03_Editor_unico.md`.
- `D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-5_18-11` … `PP-18_01-12` (pantallas entregadas por iteración).
- `D:\FLUJOS OPPS\OPP-S entrega final\06_Respaldo_24-11-2026` … `09_Respaldo_01-12-2026`, con `app\OPP-S\app_versiones.json` y `app_metadatos.json`.
- `D:\FLUJOS OPPS\backup final\` (respaldo del 26/10; intocable).
- `D:\ClaudeTemp\OPPS-final\BRIEF.md` (requisitos de la entrega final).

**Generadores y pruebas**

- `D:\ClaudeTemp\OPPS-final\scripts\`: `editor_unico.py`, `verificar_pfx.py`, `verificar_tipos.py`, `yaml_utils.py`, `descargar_app_publicada.mjs`.
- `D:\ClaudeTemp\OPPS-final\pp5\` … `pp18\` (generadores y pruebas por iteración).
- `pfx_bind\`, `pfx_run\`, `pfx_eval\`, `pfx_botones\`, `payaml\`, `payaml48\`, `diag_svg\`, `diag_v7\`, `diag_v8\`.

**Manual**

- `D:\FLUJOS OPPS\OPP-S entrega final\05_Manual_usuario\Manual_usuario_OPP-S.pdf`, junto a las versiones anteriores `…_antes_*.pdf`.
- Fuente: `D:\ClaudeTemp\OPPS-final\manual\` (`manual.py`, `cambios_pp11.py`, `cambios_pp17.py`, `cambios_pp18.py`, `capturas\`, `img\`, `bidi.mjs`, `cdp.mjs`). Portada: `D:\ClaudeTemp\portadas\aplicar_portada.py`.

**Correos**

- `D:\ClaudeTemp\correos_pa\`: `envios_30d.json`, `transformar.py`, `original\`, `modificado\`, `modificado_cc\`.

**Métricas**

- `D:\ClaudeTemp\InformeFinal\inventario\_trabajo_opps\metricas_ejecuciones_opps.json` (script `metricas_runs.mjs`).
- `D:\ClaudeTemp\Anteproyecto\inventario\metricas_ejecuciones.json`, `metricas_listas.json`, `resumen_OPP-S.txt`.
- `D:\ClaudeTemp\OPPS-final\pp8\encargados.json`.

**Análisis de esta sesión**

- En `D:\ClaudeTemp\InformeFinal\inventario\_trabajo_opps\`:
  - `app_*.txt` (detalle por pantalla), `app_indices.txt`, `esquema_listas.txt`;
  - scripts `analizar_app.py`, `analizar_flujos.py`, `esquema_listas.py`, `difapp.py`, `prop.py`.

**Documentación previa (octubre)**

- `D:\ClaudeTemp\Anteproyecto\scripts\contenido.py` (Subproyecto 3, secciones 4.2.2 y 5, Anexos B y C).

**Memorias**

- `C:\Users\FABLAB\.claude\projects\D--FLUJOS-OPPS\memory\`: `opps-*.md`, `correos-mail-power-automate.md`.

**Fuera del alcance de OPP-S**: Gestión de Entregables v2.

- Es otra app («GestionEntregables»), con su propio sitio y los flujos ENT*.
- Comparte con OPP-S la conexión Mail y el método de trabajo. Ver `entregables-v2.md`.
- Sus 8 correos aparecen en el conteo de 11.2.

---

## Datos internos (no publicar)

| Dato | Valor |
|---|---|
| Entorno Power Platform | IN_Prod — 9abd7fc3-6832-e290-b7fb-b9274ab38415 |
| App OPP-S | de1315a7-d3c1-4c5d-9a23-28e31de2af5c. Enlace: https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c |
| App anterior «OPPS» | No consta el ID en este inventario (ver `app_OPPS.json`) |
| Propietario de la app, los flujos y las conexiones | caejaen (Carlos Jaen), caejaen@pancanal.com |
| Sitio SharePoint | https://pancanal.sharepoint.com/sites/OPPS |
| OPPSproyectos | be121953-9e1f-452d-b92a-fb760c3d72aa (URL /Lists/OPPSproyectos1) |
| OPPSencargados | 61031f68-c626-41e3-8141-6981e945fa30 (URL /Lists/OPPSproyectos) |
| OPPScomentarios | c67a28d6-724b-4def-bbcb-8f2803887b0c |
| OPPSrepositorio | d0f1b4ee-a9ec-4044-83d3-edec01daae65 |
| OPPSadjuntosFinales | 3c81d773-0665-4319-a183-aeea95ed40b2 |
| OPP-S trazabilidad | 1f7b6195-a666-40fe-8dcf-144f2df55883 |
| OPPSsimbolos | 721c1f4b-a249-461b-9107-81da6d8d92e9 |
| OPPSdocumentosfinales | 7fe66c5f-50bb-469a-bd75-01596354611c |
| Documents | 16dac70c-46ee-45a0-9df1-495d60c50516 |
| Manual en SharePoint | /sites/OPPS/Shared Documents/Manual_usuario_OPP-S.pdf |
| Libro de los scripts | /Plantillas/OPPSzip.xlsx (archivo 016BTY2DEGWSKR7LEIHZBZVWJ3RR2UEYML, en la unidad de Documents del sitio OPPS) |
| Office Script CrearZipHtml | 01ZI33NMDBFJLRQZPONJBZV6ZFDWUYTWIJ |
| Office Script DxfASvg | 01ZI33NMG76QGY2CK4U5GIRCOQHPHYDAGJ (OneDrive del propietario, /Documents/Documents/Office Scripts/) |
| Conexión Mail | shared-sendmail-160a2b09-d910-4472-b5d9-472b88617019 |
| OPPSconsolidadoPDF | 620d373f-4f78-4880-94f1-d8001e3dda4f |
| OPPScreateEncargado | 681ed372-775d-4c8c-ad2e-dec6a32d3890 |
| OPPScreateFolderProy | 2d9882a8-baf7-4f4b-b873-23247cb1ed29 |
| OPPScreateMultiples | 0e65537a-94c4-408a-a0f2-a03ff27add71 |
| OPPScreateSupEncargados | 0bc40847-9883-422f-9dc3-b3cfaf710088 |
| OPPSdiasfaltantes | 1eae07e6-76e4-426c-9f20-7386a00df327 |
| OPPSdiasFaltantesDiario | df55d5f9-6802-471c-b7b1-1bf383b78b62 |
| OPPSdxfASvg | f1e191a5-e399-4ac8-8bef-df92140f7b69 |
| OPPSeliminarProyecto | 3ef086fd-fef8-4e21-9bf3-d744bae77d7c |
| OPPSfinalizarRevisión | 1723d498-bdcf-4ad0-a94c-20ee0e73fa8e |
| OPPSgetImg | 976dab32-2e2c-48b1-85d8-441f41b5159f |
| OPPSgetPdf | 59fb2387-b239-4c2a-9a33-dafffbf355c9 |
| OPPSguardadofinal | 5ed619dc-754d-4005-bab9-b8b9e181383e |
| OPPSinformeAdjunto | fdc1695e-8c22-4661-9328-c76859ba50e1 |
| OPPSpdf | d63c89fb-7e81-4ba7-94f7-aaae5c622e8a |
| OPPSpreCreateMultiples | 74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd |
| OPPStrazabilidad | ad146232-0cd5-4fb9-8c2d-fac61206cea9 |
| Cuenta de prueba OPPS usada en las capturas del manual | est-kreyes (según la memoria del manual) |
