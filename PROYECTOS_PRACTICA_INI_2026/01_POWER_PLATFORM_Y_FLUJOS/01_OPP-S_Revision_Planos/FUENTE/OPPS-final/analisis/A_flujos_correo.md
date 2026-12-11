# A. Correos y notificaciones de los 13 flujos OPPS

Análisis de solo lectura de `D:\FLUJOS OPPS\backup final\flujos\*.json` (respaldo del 26-oct-2026). Fecha del análisis: 2026-10-26.
No se modificó nada en Power Platform ni en SharePoint. Las únicas consultas en línea fueron dos GET de solo lectura (sección 1.3).

## 0. Resumen

- De los 13 flujos, **4 envían correo** y suman **6 acciones**, todas `SendEmailV2` (Office 365 Outlook). No hay Teams (`PostMessage`/`PostCard`), ni `SendEmail`/`SendEmailV3`/`SharedMailboxSendEmailV2`/`SendMailWithOptions`, ni acciones `Http`, ni `HttpRequest` a `/sendMail`. Las 8 acciones `HttpRequest` que existen son llamadas REST a listas de SharePoint (sección 1.2).
- Las 6 acciones usan la misma conexión `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (origen `Embedded`). Ninguna define `From`, `Cc` ni `Bcc`. Todas tienen `"emailMessage/Importance": "Normal"`. El buzón remitente es el de la cuenta de esa conexión: **caejaen@pancanal.com** (verificado por GET de solo lectura, estado `Connected`).
- Los 6 asuntos empiezan con `[OPPS] `. Son las **únicas 6 apariciones** de `OPPS]` en los 13 JSON. Ningún Compose, variable o Select arma prefijos de asunto. En la app y en SharePoint tampoco aparece `[OPPS]`. En todo el respaldo no aparece `[ESI]`.
- **Los 6 correos ya tienen un enlace** "Acceder a la aplicación OPPS", pero:
  - 2 correos (03 `OPPScreateEncargado` y 06 `OPPSfinalizarRevisión` rama No) apuntan a **otra app**, `8d040485-3075-4618-801c-4051101cc207`. Es la app **antigua "OPPS"** (verificado: existe en IN_Prod, creada 2026-08-03 y modificada por última vez 2026-09-29). No es la app vigente "OPP-S" `de1315a7-…`.
  - Los otros 4 correos apuntan a OPP-S, pero con un `sourcetime` antiguo, distinto del enlace del BRIEF.
- **Los 6 correos se envían por un cambio de estado.** La tabla está en la sección 8. Los flujos que cambian el Estado sin enviar correo son `OPPSguardadofinal` (su correo lo envía `OPPSconsolidadoPDF`) y `OPPSdiasfaltantes` (no envía ninguno).
- Defectos en el HTML actual (sección 5.2):
  - El correo 06 tiene la tabla de responsables **corrupta**: una expresión quedó dentro de un atributo `style`, varias etiquetas quedaron escapadas y falta la fila "Especialista OPP-S".
  - 4 correos tienen el color inválido `#d9cd9d9`.
  - Los textos de 05 y 06 parecen invertidos respecto a su rama.
- Propuesta (sección 7): un botón HTML compatible con Outlook, "Abrir la aplicación OPP-S", y para cada correo un ancla **verificada como única** (1 ocurrencia en cada cuerpo).
  - Se recomienda además cambiar el `href` del enlace existente al enlace del BRIEF. En 03 y 06 este cambio es necesario, porque hoy llevan a la app antigua.
  - También se dan los 6 asuntos con `[ESI]`.

## 1. Alcance y método

### 1.1 Recorrido

Un script recorrió de forma recursiva `definition.actions` de los 13 flujos. Incluyó `actions`, `else.actions`, `cases.*.actions` y `default.actions`, además de los `actions` de `Foreach` y `Until`. Se listaron todas las acciones con su `type` y `host.operationId`. Los 13 flujos no tienen acciones `Switch`, `Scope`, `Http`, `HttpWebhook` ni `Workflow` (flujo hijo).

Tipos de acción presentes en los 13 flujos: `OpenApiConnection`, `If`, `Foreach`, `Until`, `Compose`, `Select`, `Query`, `ParseJson`, `InitializeVariable`, `SetVariable`, `AppendToStringVariable`, `AppendToArrayVariable`, `Wait`, `Response`.

Valores de `operationId` presentes, con su número de apariciones:
- Correo: `SendEmailV2` ×6. Es el único conector de notificación.
- SharePoint: `HttpRequest` ×8, `GetItem` ×26, `PatchItem` ×13, `PatchFileItem` ×12, `CreateFile` ×9, `GetFileContentByPath` ×7, `CreateNewFolder` ×5, `PostItem` ×5, `GetFileItems` ×4, `GetItems` ×3, `CreateAttachment` ×3, `GetFileContent` ×2, y 1 de cada uno de `DeleteAttachment`, `ExtractFolderV2`, `GetFileItem`, `GetFileMetadataByPath`, `GetItemAttachments` y `GetItemChanges`.
- Disparadores: `GetOnNewFileItems`, `GetOnUpdatedFileItems` y `GetOnUpdatedItems`.
- Otros conectores: `RunScriptProd` (Excel), `CreatePDFFromStaticHtml` y `ExportPDFToImage` (Adobe).

### 1.2 Inventario de los 13 flujos

| Flujo | Archivo | Disparador | Acciones (recursivo) | Acciones de correo | Escribe Estado (acción: valor) |
|---|---|---|---|---|---|
| OPPSconsolidadoPDF | `OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json` | `When_a_file_is_created_(properties_only)` (GetOnNewFileItems sobre OPPSadjuntosFinales, cada 1 min) | 38 | 2 (`Enviar_correo_rechazo`, `Enviar_correo_consolidado`) | No |
| OPPScreateEncargado | `OPPScreateEncargado__681ed372-775d-4c8c-ad2e-dec6a32d3890.json` | `manual` (Request, PowerAppV2) | 7 | 1 (`Send_an_email_(V2)`) | `Update_item_1`: "En revisión" |
| OPPScreateFolderProy | `OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json` | `manual` (Request, PowerAppV2) | 12 | 1 (`Send_an_email_(V2)`) | `Create_item`: "Pendiente por asignar especialista" |
| OPPScreateMultiples | `OPPScreateMultiples__0e65537a-94c4-408a-a0f2-a03ff27add71.json` | `When_a_file_is_created_or_modified_(properties_only)` (GetOnUpdatedFileItems sobre OPPSrepositorio, cada 1 min) | 18 | No | No |
| OPPScreateSupEncargados | `OPPScreateSupEncargados__0bc40847-9883-422f-9dc3-b3cfaf710088.json` | `manual` (Request, PowerAppV2) | 26 | No | No |
| OPPSdiasfaltantes | `OPPSdiasfaltantes__1eae07e6-76e4-426c-9f20-7386a00df327.json` | `manual` (Request, Button) | 8 | No | `Update_item_1`: "Vencido"; `Update_item`: "Próximo a vencer" |
| OPPSfinalizarRevisión | `OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json` | `manual` (Request, PowerAppV2) | 12 | 2 (`Send_an_email_(V2)`, `Send_an_email_(V2)_1`) | `Update_item`: "Pendiente de nueva aprobación posterior a rechazo"; `Update_item_1`: "Pendiente aprobación" |
| OPPSgetImg | `OPPSgetImg__976dab32-2e2c-48b1-85d8-441f41b5159f.json` | `manual` (Request, PowerAppV2) | 4 | No | No |
| OPPSgetPdf | `OPPSgetPdf__59fb2387-b239-4c2a-9a33-dafffbf355c9.json` | `manual` (Request, PowerAppV2) | 4 | No | No |
| OPPSguardadofinal | `OPPSguardadofinal__5ed619dc-754d-4005-bab9-b8b9e181383e.json` | `manual` (Request, PowerAppV2) | 34 | No | `Update_item_Completado`: "Completado"; `Update_item_Rechazado`: "Comentarios rechazados" |
| OPPSpdf | `OPPSpdf__d63c89fb-7e81-4ba7-94f7-aaae5c622e8a.json` | `manual` (Request, PowerAppV2) | 16 | No | No |
| OPPSpreCreateMultiples | `OPPSpreCreateMultiples__74f3aac7-d8eb-49aa-9a6d-d12fba3c34fd.json` | `manual` (Request, PowerAppV2) | 8 | No | No |
| OPPStrazabilidad | `OPPStrazabilidad__ad146232-0cd5-4fb9-8c2d-fac61206cea9.json` | `When_an_item_is_created_or_modified` (GetOnUpdatedItems sobre OPPSproyectos, cada 1 min) | 31 | No | No |

Las 8 acciones `HttpRequest` (conector SharePoint "Enviar una solicitud HTTP a SharePoint") son todas lecturas o escrituras de listas. **Ninguna envía correo:**

| Flujo | Ruta (diseñador) | Método | `parameters/uri` (exacto) |
|---|---|---|---|
| OPPSconsolidadoPDF | Obtener_comentarios | GET | `_api/web/lists(guid'c67a28d6-724b-4def-bbcb-8f2803887b0c')/items?$select=ID,Comentario,AprobadoRechazado,ComentarioRechazado&$top=5000&$filter=ID ge @{min(union(createArray(2147483647), body('Select_ids_comentarios')))} and ID le @{max(union(createArray(-1), body('Select_ids_comentarios')))}` |
| OPPSconsolidadoPDF | Hasta_registro_trazabilidad › Buscar_registro_trazabilidad | GET | `_api/web/lists/getbytitle('OPP-S trazabilidad')/items?$select=ID,AdjuntosJSON,CantidadAdjuntos&$filter=ProyectoID eq @{outputs('Obtener_propiedades_html')?['body/ProyectoId/Id']} and Estado eq '@{outputs('Datos_documento')?['Estado']}' and Created ge datetime'@{formatDateTime(addMinutes(triggerBody()?['Created'], -30), 'yyyy-MM-ddTHH:mm:ssZ')}'&$orderby=ID desc&$top=1` |
| OPPSconsolidadoPDF | Condicion_registro_encontrado (Sí) › Actualizar_registro_trazabilidad | POST | `_api/web/lists/getbytitle('OPP-S trazabilidad')/items(@{variables('varRegTraza')})` |
| OPPStrazabilidad | Condicion_cambio_de_Estado (Sí) › Obtener_proyecto | GET | `_api/web/lists(guid'be121953-9e1f-452d-b92a-fb760c3d72aa')/items(@{triggerBody()?['ID']})?$select=ID,No,Descripcion,Seguimiento,Dias_Faltantes,Recibido_OPPS,Devuelto_OPPS,Fecha_vencimiento,ConceptualFinal,ComentariosAprobadosRechazados,Supervisor_OPPS/Email,Encargado_OPPS/Email,Encargado_INI/Email,Comentarios/Id&$expand=Supervisor_OPPS,Encargado_OPPS,Encargado_INI,Comentarios` |
| OPPStrazabilidad | Condicion_cambio_de_Estado (Sí) › Obtener_comentarios | GET | `_api/web/lists(guid'c67a28d6-724b-4def-bbcb-8f2803887b0c')/items?$select=ID,Comentario,AprobadoRechazado,ComentarioRechazado,EstadoAnterior,UnidadComentario,Created,CreadorComentario/EMail,CreadorComentario/Title&$expand=CreadorComentario&$top=5000&$orderby=ID asc&$filter=ID ge @{min(union(createArray(2147483647), body('Select_IdsComentarios')))} and ID le @{max(union(createArray(-1), body('Select_IdsComentarios')))}` |
| OPPStrazabilidad | Condicion_cambio_de_Estado (Sí) › Obtener_archivos_repositorio | GET | `_api/web/lists(guid'd0f1b4ee-a9ec-4044-83d3-edec01daae65')/items?$select=ID,FileLeafRef,FileRef,FileDirRef,FSObjType,editcreate,ImgPDF,ComentariosImagenId,Modified&$filter=ProyIDId eq @{triggerBody()?['ID']}&$top=5000` |
| OPPStrazabilidad | Condicion_cambio_de_Estado (Sí) › Crear_registro_trazabilidad | POST | `_api/web/lists/getbytitle('OPP-S trazabilidad')/items` |
| OPPStrazabilidad | Condicion_cambio_de_Estado (Sí) › Actualizar_adjuntos_registro | POST | `_api/web/lists/getbytitle('OPP-S trazabilidad')/items(@{outputs('Crear_registro_trazabilidad')?['body/Id']})` |

### 1.3 Verificaciones en línea (solo lectura, GET)

Los scripts están en `D:\ClaudeTemp\OPPS-final\analisis\_A_trabajo\`. No guardan tokens ni escriben fuera de esa carpeta.

- `verificar_app_ids.mjs`:
  - `8d040485-3075-4618-801c-4051101cc207` responde HTTP 200, displayName **"OPPS"**, entorno IN_Prod, creada 2026-08-03T14:46:36Z, modificada 2026-09-29T13:53:07Z.
  - `de1315a7-d3c1-4c5d-9a23-28e31de2af5c` responde HTTP 200, displayName **"OPP-S"**, creada 2026-09-29T16:19:51Z, modificada 2026-10-26T17:59:30Z.
- `verificar_conexion_o365.mjs`: la conexión `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` responde HTTP 200, con `accountName` = `caejaen@pancanal.com` y estado `Connected`.

## 2. Las 6 acciones de correo: detalle

Convenciones de esta sección:
- La "ruta" se da de dos formas: como se ve en el diseñador (rama **Sí** = `actions` del If; rama **No** = `else.actions`) y como ruta JSON.
- Las expresiones se copian **tal como están en el archivo**, como cadena JSON. Por eso `\r\n` son saltos de línea dentro de la expresión.

Datos comunes a las 6 acciones:
- `type`: `OpenApiConnection`.
- `host.apiId`: `/providers/Microsoft.PowerApps/apis/shared_office365`.
- `host.operationId`: `SendEmailV2`.
- Cc y Bcc no están definidos (no existen los parámetros `emailMessage/Cc` ni `emailMessage/Bcc`).
- From no está definido (no existe `emailMessage/From`). El correo sale del buzón dueño de la conexión, `caejaen@pancanal.com`.

### Correo 01: OPPSconsolidadoPDF › Enviar_correo_rechazo

- **Archivo:** `OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json`. Asunto en la línea 517 y cuerpo en la línea 518.
- **Disparador del flujo:** `When_a_file_is_created_(properties_only)` (`GetOnNewFileItems`, cada 1 min) sobre la biblioteca **OPPSadjuntosFinales** (`table` `3c81d773-0665-4319-a183-aeea95ed40b2`). Tiene esta condición:
  ```
  @and(endsWith(toLower(triggerBody()?['{FilenameWithExtension}']), '.html'), or(contains(triggerBody()?['{FilenameWithExtension}'], '_Consolidado_'), contains(triggerBody()?['{FilenameWithExtension}'], '_Rechazo_')))
  ```
- **Ruta:** `Condicion_tipo_correo` (rama **Sí**) › `Enviar_correo_rechazo`. JSON: `definition.actions.Condicion_tipo_correo.actions.Enviar_correo_rechazo`.
- **Ejecución:** `runAfter` vale `{}` (es la primera acción de la rama). El If `Condicion_tipo_correo` corre después de `Motivos_rechazo` [`Succeeded`] y tiene esta expresión:
  `{"and":[{"equals":["@equals(outputs('Datos_documento')?['Tipo'], 'Rechazo')",true]}]}`
  En `Datos_documento` (Compose), `"Tipo": "@if(contains(triggerBody()?['{FilenameWithExtension}'], '_Rechazo_'), 'Rechazo', 'Consolidado')"`.
- **Conexión:** `connectionName` `shared_office365`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded).
- **Asunto (exacto):**
  ```json
  "emailMessage/Subject": "[OPPS] Planta Arquitectónica Rechazada - @{outputs('Obtener_proyecto')?['body/No']}"
  ```
- **To (exacto):**
  ```json
  "emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`.
- **Adjuntos:**
  ```json
  "emailMessage/Attachments": [
    {
      "Name": "@outputs('Documento_final')?['Nombre']",
      "ContentBytes": "@outputs('Documento_final')?['Contenido']"
    }
  ]
  ```
  `Documento_final.Nombre` vale `"@{outputs('Obtener_proyecto')?['body/No']}_@{outputs('Datos_documento')?['Tipo']}@{if(variables('varPdfOk'), '.pdf', '.html')}"`. Se adjunta el PDF, o el HTML si falló la conversión.
- **Cambio de estado:** de "Pendiente aprobación" o "Pendiente de nueva aprobación posterior a rechazo" a **"Comentarios rechazados"**.
  - El Estado no lo escribe este flujo. Lo escribe `OPPSguardadofinal` › `Condition_AprobadoRechazado` (rama **No**) › `Update_item_Rechazado` con `"item/Estado/Value": "Comentarios rechazados"`.
  - Después, `Guardar_html_rechazo` crea `"@{outputs('Obtener_proyecto_final')?['body/No']}_Rechazo_@{formatDateTime(addHours(utcNow(), -5), 'yyyyMMdd_HHmmss')}.html"` en OPPSadjuntosFinales, y ese archivo dispara este flujo.
  - Origen en la app: `scrInicio.pa.yaml` › `Button3_1` ("Enviar y guardar"), que llama a `OPPSguardadofinal.Run(JSON(...), If(varHayRechazo, "<ul>" & ... & "</ul>", ""))`.
  - A ese botón se llega desde `Button3`, cuyo `DisplayMode` exige `varUserUnidad = "INI" && …`; ese botón hace `Set(varFinalizarOPPS, true)`. Por lo tanto, la acción la hace INI.
  - El correo llega con retraso: sondeo del disparador de 1 min, más `Esperar_propiedades` de 30 s, más el script y la conversión de Adobe.

### Correo 02: OPPSconsolidadoPDF › Enviar_correo_consolidado

- **Archivo:** el mismo que el correo 01. Asunto en la línea 549 y cuerpo en la línea 550.
- **Disparador:** el mismo que el correo 01.
- **Ruta:** `Condicion_tipo_correo` (rama **No**) › `Enviar_correo_consolidado`. JSON: `definition.actions.Condicion_tipo_correo.else.actions.Enviar_correo_consolidado`.
- **Ejecución:** `runAfter` vale `{}` (es la primera acción de la rama `else`).
- **Conexión:** `shared_office365`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded).
- **Asunto (exacto):**
  ```json
  "emailMessage/Subject": "[OPPS] Planta Arquitectónica Completada - @{outputs('Obtener_proyecto')?['body/No']}"
  ```
- **To (exacto):**
  ```json
  "emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`.
- **Adjuntos:**
  ```json
  "emailMessage/Attachments": [
    {
      "Name": "@outputs('Documento_final')?['Nombre']",
      "ContentBytes": "@outputs('Documento_final')?['Contenido']"
    }
  ]
  ```
- **Cambio de estado:** de "Pendiente aprobación" o "Pendiente de nueva aprobación posterior a rechazo" a **"Completado"**.
  - Lo escribe `OPPSguardadofinal` › `Condition_AprobadoRechazado` (rama **Sí**, porque `text_1` está vacío) › `Update_item_Completado` con `"item/Estado/Value": "Completado"`.
  - Después, `Create_file_1` crea `"@{outputs('Obtener_proyecto_final')?['body/No']}_Consolidado_@{formatDateTime(addHours(utcNow(), -5), 'yyyyMMdd_HHmmss')}.html"`, y ese archivo dispara este flujo.
  - Origen en la app: `scrInicio.pa.yaml` › `Button3_1`.

### Correo 03: OPPScreateEncargado › Send_an_email_(V2)

- **Archivo:** `OPPScreateEncargado__681ed372-775d-4c8c-ad2e-dec6a32d3890.json`. Asunto en la línea 164 y cuerpo en la línea 165.
- **Disparador:** `manual` (`Request`, `PowerAppV2`) con `text` (Encargado) y `text_1` (ID del proyecto).
- **Ruta:** nivel raíz, `Send_an_email_(V2)`. JSON: `definition.actions["Send_an_email_(V2)"]`.
- **Ejecución:** `runAfter` vale `{"Update_item_1":["Succeeded"]}`.
- **Conexión:** `connectionName` `shared_office365-1`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded).
- **Asunto (exacto):**
  ```json
  "emailMessage/Subject": "[OPPS] Planta Arquitectónica - Encargado Asignado - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"
  ```
- **To (exacto):**
  ```json
  "emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`. No tiene adjuntos.
- **Cambio de estado:** de "Pendiente por asignar especialista" a **"En revisión"**.
  - Lo escribe `Update_item_1` con `"item/Estado/Value": "En revisión"`.
  - Antes, `Update_item` asigna `"item/Encargado_OPPS/Id": "@triggerBody()?['text']"`.
  - Origen en la app: `scrInicio.pa.yaml` › `btnCrearEncargado_1` (`OPPScreateEncargado.Run(varIDOPPSINIencargado,varIDproySeleccionado);`). Se llega con la acción "ASIGNAR" de `btnAccion1Inicio`, que según `lblAccionesInicio` solo aparece si `varUserUnidad = "OPPS" && est = "Pendiente por asignar especialista" && !conEsp`.
- **Enlace actual:** apunta a la **app antigua "OPPS"** (`/a/8d040485-3075-4618-801c-4051101cc207`).

### Correo 04: OPPScreateFolderProy › Send_an_email_(V2)

- **Archivo:** `OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json`. Asunto en la línea 257 y cuerpo en la línea 258.
- **Disparador:** `manual` (`Request`, `PowerAppV2`) con estas entradas: `text` (EditCreate), `text_1` (Nombre), `text_2` (Descripcion), `text_3` (SupervisorOPPS), `text_4` (EncargadoINI), `text_5` (FechaVencimiento), `text_6` (DiasFaltantes) y `text_7` (ConceptualFinal).
- **Ruta:** nivel raíz, `Send_an_email_(V2)`. JSON: `definition.actions["Send_an_email_(V2)"]`.
- **Ejecución:** `runAfter` vale `{"Update_item":["Succeeded"]}`.
  - Este correo sale **después** de `Respond_to_a_Power_App_or_flow`: la app ya recibió la respuesta.
  - Antes del correo, `Update_item` escribe `"item/Seguimiento": "Entregado al Supervisor en OPPS."`.
- **Conexión:** `shared_office365-1`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded). En cambio, la conexión SharePoint `shared_sharepointonline-2` de este flujo es de tipo `Invoker`.
- **Asunto (exacto):**
  ```json
  "emailMessage/Subject": "[OPPS] Nueva Planta Arquitectónica Asignada para Revisión - @{triggerBody()?['text_1']}"
  ```
- **To (exacto):** solo INI y Supervisor, porque todavía no hay especialista OPPS.
  ```json
  "emailMessage/To": "@{outputs('Get_item_EncargadoINI')?['body/Encargado/Email']};@{outputs('Get_item_Supervisor')?['body/Encargado/Email']}"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`. No tiene adjuntos.
- **Cambio de estado:** de (proyecto nuevo) a **"Pendiente por asignar especialista"**.
  - Lo escribe `Create_item` (`PostItem`) con `"item/Estado/Value": "Pendiente por asignar especialista"`.
  - `OPPStrazabilidad` también trata la creación como cambio de Estado: su condición incluye `SinceVersionExisted` = `false`.
  - Origen en la app: `srcCrear.pa.yaml` › `btnGuardarCrear` (`OPPScreateFolderProy.Run("new", TextInput1.Text, ...)`).

### Correo 05: OPPSfinalizarRevisión › Condition (Sí) › Send_an_email_(V2)

- **Archivo:** `OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json`. Asunto en la línea 154 y cuerpo en la línea 155.
- **Disparador:** `manual` (`Request`, `PowerAppV2`) con `text` (ID del proyecto).
- **Ruta:** `Condition` (rama **Sí**) › `Send_an_email_(V2)`. JSON: `definition.actions.Condition.actions["Send_an_email_(V2)"]`.
  - Expresión del If `Condition`: `{"and":[{"equals":["@outputs('Get_item')?['body/Estado/Value']","Comentarios rechazados"]}]}`.
- **Ejecución:** `runAfter` vale `{"Get_item_EncargadoINI":["Succeeded"]}`.
- **Conexión:** `shared_office365`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded).
- **Asunto (exacto):** es idéntico al del correo 06.
  ```json
  "emailMessage/Subject": "[OPPS] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"
  ```
- **To (exacto):**
  ```json
  "emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`. No tiene adjuntos.
- **Cambio de estado:** de "Comentarios rechazados" a **"Pendiente de nueva aprobación posterior a rechazo"**.
  - Lo escribe `Update_item` con `"item/Estado/Value": "Pendiente de nueva aprobación posterior a rechazo"` y `"item/Devuelto_OPPS": "@formatDateTime(addHours(utcNow(), -5), 'yyyy-MM-dd')"`.
  - Origen en la app: `scrInicio.pa.yaml` › `btnAccion2Inicio`, con el código "FINALIZAR" (`Last` de `"COMENTARIOS|FINALIZAR"`, que se muestra a OPPS cuando `est = "Comentarios rechazados"`).
  - Ese valor **no** está entre las opciones del Choice Estado, que tiene `FillInChoice="FALSE"` y la opción válida "Pendiente de aprobación posterior a rechazo".
  - Aun así, SharePoint lo guardó: la lista "OPP-S trazabilidad" del respaldo tiene los registros ID 53 (proyecto 146, 2026-10-20 11:00) e ID 59 (proyecto 145, 2026-10-26 13:38) con ese Estado, tomado de `triggerBody()?['Estado']?['Value']`.
  - La app ya contempla las tres variantes del texto (`scrInicio.pa.yaml`, p. ej. `lblAccionesInicio`).

### Correo 06: OPPSfinalizarRevisión › Condition (No) › Send_an_email_(V2)_1

- **Archivo:** el mismo que el correo 05. Asunto en la línea 265 y cuerpo en la línea 266.
- **Ruta:** `Condition` (rama **No**) › `Send_an_email_(V2)_1`. JSON: `definition.actions.Condition.else.actions["Send_an_email_(V2)_1"]`.
- **Ejecución:** `runAfter` vale `{"Get_item_EncargadoINI_1":["Succeeded"]}`.
- **Conexión:** `shared_office365`, que corresponde a `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd` (Embedded).
- **Asunto (exacto):**
  ```json
  "emailMessage/Subject": "[OPPS] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"
  ```
- **To (exacto):**
  ```json
  "emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_Supervisor_1')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS_1')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI_1')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_Supervisor_1')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS_1')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI_1')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
  ```
- **Importance:** `"emailMessage/Importance": "Normal"`. No tiene adjuntos.
- **Cambio de estado:** de "En revisión" (o cualquier estado distinto de "Comentarios rechazados") a **"Pendiente aprobación"**.
  - Lo escribe `Update_item_1` con `"item/Estado/Value": "Pendiente aprobación"` y `"item/Devuelto_OPPS"`.
  - Origen en la app: `scrInicio.pa.yaml` › `btnAccion1Inicio`, con el código "FINALIZAR" (`First` de `"FINALIZAR|..."`, que se muestra a OPPS cuando `est = "En revisión"`).
- **Enlace actual:** apunta a la **app antigua "OPPS"** (`/a/8d040485-…`).

### Secuencia real observada

Los registros de la lista "OPP-S trazabilidad" del respaldo (`sharepoint\listas\OPP-S trazabilidad\elementos.json`) confirman la secuencia de estados. Para el proyecto 145:
1. "Pendiente por asignar especialista" (registro 49, 2026-10-20 09:20).
2. "En revisión" (registro 55, 2026-10-26 13:27).
3. "Pendiente aprobación" (registro 57).
4. "Comentarios rechazados" (registro 58).
5. "Pendiente de nueva aprobación posterior a rechazo" (registro 59).
6. "Completado" (registro 60).

Esto corresponde, en orden, a los correos 04, 03, 06, 01, 05 y 02. No se pudo verificar desde el respaldo que cada correo se haya entregado: no se revisó el historial de ejecuciones.

## 3. HTML completo de cada cuerpo (`emailMessage/Body`)

Se copian los 6 cuerpos completos, porque todos difieren en algo y para los cambios hace falta el texto exacto. Se extrajeron por script desde el JSON.

En el archivo, dentro de las expresiones `@{first(split(...))}`, los saltos de línea son `\r\n`. Aquí se muestran como saltos normales. El resto del cuerpo usa `\n`.

### 3.1 Correo 01: Enviar_correo_rechazo (OPPSconsolidadoPDF)

```html
<p>Estimados,</p>

<p>
Se informa que @{outputs('Get_item_EncargadoINI')?['body/Encargado/DisplayName']} ha rechazo alguno de los comentarios realizados para el proyecto <strong>@{outputs('Obtener_proyecto')?['body/No']}</strong> .
</p>

<p>
A continuación, se detalla la información general del comentario de rechazo:
</p>
<strong>@{outputs('Motivos_rechazo')}</strong>
<br>
<p> y las asignaciones de los responsables involucrados en este proceso:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre del Proyecto
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Obtener_proyecto')?['body/No']}
        </td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Estado Actual
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:#005a9e;">
            Rechazado
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Rol
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable Asignado
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Encargado OPPS
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
@{outputs('Get_item_EncargadoOPPS')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
@{outputs('Get_item_EncargadoINI')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPPS
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
@{outputs('Get_item_SupervisorOPPS')?['body/Encargado/DisplayName']}
        </td>
    </tr>
</tbody></table>

<br>

<p>
Se le notifica formalmente que el estado de esta revisión ha sido actualizado a <strong>Comentarios Rechazados</strong>. Para que el estado cambie a <strong>Completado</strong>, 
@{outputs('Get_item_EncargadoOPPS')?['body/Encargado/DisplayName']} deberá realizar las correcciones pertinentes e indicar nuevamente que ha finalizado la revisión mediante el siguiente enlace: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790857818404" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

### 3.2 Correo 02: Enviar_correo_consolidado (OPPSconsolidadoPDF)

```html
<p>Estimados,</p>

<p>
Se informa que la consolidación de documentos y comentarios para el proyecto <strong>@{outputs('Obtener_proyecto')?['body/No']}</strong> ha finalizado satisfactoriamente.
</p>

<p>
A continuación, se detalla la información general y las asignaciones de los responsables involucrados en este proceso:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre del Proyecto
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Obtener_proyecto')?['body/No']}
        </td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Estado Actual
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:#005a9e;">
            Completado
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Rol
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable Asignado
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Encargado OPPS
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_EncargadoOPPS')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_EncargadoINI')?['body/Encargado/DisplayName']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPPS
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_SupervisorOPPS')?['body/Encargado/DisplayName']}
        </td>
    </tr>
</tbody></table>

<br>

<p>
Se le notifica formalmente que el estado de esta revisión ha sido actualizado a <strong>Completado</strong> tras la exitosa consolidación de todos los archivos y comentarios.
</p>

<p>
Puede verificar los detalles finales y descargar la documentación correspondiente ingresando mediante el siguiente enlace: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790857818404" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

Diferencias con 01:
- No tiene el bloque de motivos (`<strong>@{outputs('Motivos_rechazo')}</strong>`).
- Cambia el texto de introducción y de cierre.
- En "Estado Actual" dice `Completado` en lugar de `Rechazado`.
- Las celdas de nombres llevan sangría.

### 3.3 Correo 03: Send_an_email_(V2) (OPPScreateEncargado)

```html
<p>Estimados,</p>

<p>
Se informa que la planta arquitectónica <strong>@{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}</strong> ha sido creada y usted fue asignado como el especialista encargado de su revisión y seguimiento.
</p>

<p>
Como parte del proceso documental, se han realizado las siguientes asignaciones de responsables:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre de la Planta Arquitectónica
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Descripción
        </td>
        <td style="padding:10px;border:1px solid #d9cd9d9;">
            @{outputs('Get_item')?['body/Descripcion']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Fecha de Vencimiento
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Fecha_vencimiento']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Días Restantes
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Dias_Faltantes']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Tipo de Revisión
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/ConceptualFinal/Value']}
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Asignación
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_Supervisor')?['body/Encargado/Email']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_EncargadoINI')?['body/Encargado/Email']}
        </td>
    </tr>
</tbody></table>

<br>

<p>
La presente notificación tiene como objetivo informar la asignación del colaborador @{outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email']} como el responsable del proceso de revisión y seguimiento correspondiente. 
</p>

<p>
Se le solicita a los responsables asignados dar seguimiento oportuno a las actividades requeridas conforme a los procedimientos establecidos mediante el siguiente link directo a la aplicación OPPS: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/8d040485-3075-4618-801c-4051101cc207?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=36d6841e-7e1d-4f76-8d6a-56ea429afe75&amp;sourcetime=1790091360095" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

### 3.4 Correo 04: Send_an_email_(V2) (OPPScreateFolderProy)

```html
<p>Estimados,</p>

<p>
Se informa que la planta arquitectónica <strong>@{triggerBody()?['text_1']}</strong> ha sido creada y registrada exitosamente en el sistema para su correspondiente revisión y seguimiento.
</p>

<p>
Como parte del proceso documental, se han realizado las siguientes asignaciones de responsables:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre de la Planta Arquitectónica
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{triggerBody()?['text_1']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Descripción
        </td>
        <td style="padding:10px;border:1px solid #d9cd9d9;">
            @{triggerBody()?['text_2']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Fecha de Vencimiento
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{triggerBody()?['text_5']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Días Restantes
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{triggerBody()?['text_6']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Tipo de Revisión
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{triggerBody()?['text_7']}
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Asignación
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPPS
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_Supervisor')?['body/Encargado/Email']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item_EncargadoINI')?['body/Encargado/Email']}
        </td>
    </tr>
</tbody></table>

<br>

<p>
La presente notificación tiene como objetivo informar formalmente la creación del registro y confirmar la asignación de los responsables involucrados en el proceso de revisión y seguimiento correspondiente.
</p>

<p>
Se solicita a los responsables asignados dar seguimiento oportuno a las actividades requeridas conforme a los procedimientos establecidos mediante el siguiente link directo a la aplicación OPPS: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790943392747" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

Diferencias con 03:
- Los datos vienen de `triggerBody()?['text_1'|'text_2'|'text_5'|'text_6'|'text_7']` en lugar de `outputs('Get_item')`. El nombre no se recorta con `first(split(...,'_'))`.
- La etiqueta es "Supervisor OPPS" en lugar de "Supervisor OPP-S".
- El texto final es distinto. 03 nombra al especialista por correo con `outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email']`.
- 04 enlaza a OPP-S, y 03 a la app antigua.

### 3.5 Correo 05: Send_an_email_(V2) (OPPSfinalizarRevisión, rama Sí)

```html
<p>Estimados,</p>

<p>
Se informa que la planta arquitectónica <strong>@{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}</strong> ha sido revisada y se encuentran todos las ediciones con cada uno de sus comentarios incluídos.
</p>

<p>
Como parte del proceso documental, se detallan las siguientes asignaciones de responsables previas e información general:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre de la Planta Arquitectónica
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Descripción
        </td>
        <td style="padding:10px;border:1px solid #d9cd9d9;">
            @{outputs('Get_item')?['body/Descripcion']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Fecha de Vencimiento
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Fecha_vencimiento']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Días Restantes
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Dias_Faltantes']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Tipo de Revisión
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/ConceptualFinal/Value']}
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Asignación
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_Supervisor')?['body/Encargado/DisplayName']}
        </td>
    </tr>


<tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Especialista OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_EncargadoOPPS')?['body/Encargado/DisplayName']}
        </td>
    </tr>


    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_EncargadoINI')?['body/Encargado/DisplayName']}
        </td>
    </tr>
</tbody></table>

<br>

<p>
La presente notificación tiene como objetivo informar formalmente la culminación del proceso de revisión y notificar a todas las partes envolucradas el avance de este proceso. Se le recomienda al colaborador <strong>@{outputs('Get_item_EncargadoINI')?['body/Encargado/DisplayName']} </strong>que se dirija al apartado de <strong>Comentarios realizados</strong> para realizar la debida evalución por parte del especialista y continuar el proceso.
</p>

<p>
Se le solicita a los responsables asignados dar seguimiento oportuno a las actividades requeridas conforme a los procedimientos establecidos mediante el siguiente link directo a la aplicación OPPS: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1791553955777" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

### 3.6 Correo 06: Send_an_email_(V2)_1 (OPPSfinalizarRevisión, rama No)

```html
<p>Estimados,</p>

<p>
Se informa que la planta arquitectónica <strong>@{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}</strong> ha sido revisada y se encuentran todos las ediciones con cada uno de sus comentarios incluídos luego de la recomendación por parte de <strong>@{outputs('Get_item_EncargadoINI_1')?['body/Encargado/DisplayName']}</strong>.
</p>

<p>
Como parte del proceso documental, se detallan las siguientes asignaciones de responsables previas e información general:
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Información General
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Detalle
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Nombre de la Planta Arquitectónica
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{first(
    split(
        outputs('Get_item')?['body/No'],
        '_'
    )
)}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Descripción
        </td>
        <td style="padding:10px;border:1px solid #d9cd9d9;">
            @{outputs('Get_item')?['body/Descripcion']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Fecha de Vencimiento
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Fecha_vencimiento']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Días Restantes
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/Dias_Faltantes']}
        </td>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Tipo de Revisión
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            @{outputs('Get_item')?['body/ConceptualFinal/Value']}
        </td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Responsable
        </th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">
            Asignación
        </th>
    </tr>

    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Supervisor OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d@{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
    &lt;/tr&gt;


&lt;tr&gt;
        &lt;td style=">
            @{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">


    </td></tr><tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Ingeniero Encargado (INI)
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_EncargadoINI_1')?['body/Encargado/DisplayName']}
    </td></tr>
</tbody></table>

<br>

<p>
La presente notificación tiene como objetivo informar formalmente la culminación del proceso de revisión y notificar a todas las partes envolucradas el avance de este proceso. Se le recomienda al colaborador <strong>@{outputs('Get_item_EncargadoINI_1')?['body/Encargado/DisplayName']}</strong>que se dirija al apartado de <strong>Comentarios realizados</strong> para realizar la debida evalución por parte del especialista y continuar el proceso.
</p>

<p>
Se le solicita a los responsables asignados dar seguimiento oportuno a las actividades requeridas conforme a los procedimientos establecidos mediante el siguiente link directo a la aplicación OPPS: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/8d040485-3075-4618-801c-4051101cc207?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=36d6841e-7e1d-4f76-8d6a-56ea429afe75&amp;sourcetime=1790091360095" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

Diferencias con 05 (según `diff`):
1. La introducción añade `luego de la recomendación por parte de <strong>@{outputs('Get_item_EncargadoINI_1')?['body/Encargado/DisplayName']}</strong>`.
2. La tabla de responsables está **corrupta**. Le falta la fila "Especialista OPP-S", y la fila del Supervisor queda con 3 celdas (ver 5.2).
3. Usa las acciones con sufijo `_1` (`Get_item_Supervisor_1`, `Get_item_EncargadoINI_1`).
4. El enlace va a la app antigua `8d040485-…`.

## 4. Patrón visual común

- **Estructura:** saludo `<p>Estimados,</p>`, luego un párrafo de introducción con el nombre de la planta o proyecto en `<strong>` y un párrafo de transición.
  - **Tabla 1:** "Información General | Detalle".
  - **Tabla 2:** "Responsable | Asignación" en 03 a 06, y "Rol | Responsable Asignado" en 01 y 02.
  - Después, un párrafo "La presente notificación…" o "Se le notifica formalmente…", y un párrafo con el enlace `<a ... style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>`.
  - Las tablas y bloques se separan con `<br>`.
- **Tablas:**
  - `<table style="width:100%;border-collapse:collapse;margin-top:15px;">`. La segunda tabla no lleva `margin-top`.
  - Las cabeceras usan `<th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">`.
  - Las celdas usan `<td style="padding:10px;border:1px solid #d9d9d9;">`.
  - En 01 y 02, el valor de "Estado Actual" va resaltado con `font-weight:bold; color:#005a9e;`.
  - Todo el estilo va en línea. No hay `<style>`, clases ni CSS externo.
- **Colores:** azul oscuro `#003e6b` (cabeceras y enlace), blanco `#ffffff` (texto de las cabeceras), gris `#d9d9d9` (bordes) y azul `#005a9e` (estado en 01 y 02). No se define `font-family` ni `font-size`, así que se usa la fuente del cliente de correo.
- **Encabezado:** no hay logo, banner ni título. El correo empieza directamente con "Estimados,".
- **Pie:** idéntico en los 6:
  ```html
  <p>
  Atentamente,
  </p>

  <p>
  <strong>Sistema de Gestión OPPS</strong><br>
  Canal de Panamá
  </p>
  ```
- **Logo:** ningún correo lleva imagen. El logo `/Shared Documents/Imágenes/canaldepanama.png` solo se usa en el documento consolidado HTML/PDF (adjunto de 01 y 02).
  - Lo obtienen `OPPSguardadofinal` › `Get_file_content_using_path_LogoACP` y `Get_file_content_using_path_LogoACP_1`, y lo incrustan como `data:image/png;base64` en `varHTML` y `varHTMLRechazo`.
  - Ese documento usa CSS en `<style>` (`font-family: Segoe UI, Arial, sans-serif`, `h4.titulo-principal{color:#003e6b}`, `.comentario{border-left:4px solid #003e6b;background:#f9f9f9}`). No es el cuerpo del correo.

### 4.1 Otras observaciones de formato (no se pidieron, solo informativas)

- 03, 05 y 06 imprimen `Fecha_vencimiento` sin formato. Es un campo DateTime y los datos del respaldo tienen valores como `2026-10-29T05:00:00Z`.
- 04 imprime `text_5` tal como lo envía `Text(DatePicker1.SelectedDate)`.
- Erratas de texto:
  - 01: "ha rechazo".
  - 05 y 06: "todos las ediciones", "incluídos", "envolucradas", "evalución".
  - 06: falta un espacio en `</strong>que`.

## 5. Búsqueda de "[OPPS]", "OPPS]" y prefijos de asunto; defectos del HTML

### 5.1 Resultado de la búsqueda

Se buscó en los 13 JSON de flujos y también en la app (`*.pa.yaml`, `app_metadatos.json`) y en SharePoint (`*.json`, `*.csv`):

| Archivo | Línea | Texto exacto (inicio del valor) |
|---|---|---|
| `OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json` | 517 | `"emailMessage/Subject": "[OPPS] Planta Arquitectónica Rechazada - @{outputs('Obtener_proyecto')…` |
| `OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json` | 549 | `"emailMessage/Subject": "[OPPS] Planta Arquitectónica Completada - @{outputs('Obtener_proyecto'…` |
| `OPPScreateEncargado__681ed372-775d-4c8c-ad2e-dec6a32d3890.json` | 164 | `"emailMessage/Subject": "[OPPS] Planta Arquitectónica - Encargado Asignado - @{first(\r\n    sp…` |
| `OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json` | 257 | `"emailMessage/Subject": "[OPPS] Nueva Planta Arquitectónica Asignada para Revisión - @{triggerB…` |
| `OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json` | 154 | `"emailMessage/Subject": "[OPPS] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    …` |
| `OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json` | 265 | `"emailMessage/Subject": "[OPPS] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    …` |

Total: **6** apariciones de `OPPS]` (todas `"[OPPS] …"` al inicio de `emailMessage/Subject`).

- `OPPS]` no aparece en ningún otro sitio de los 13 JSON, ni en la app, ni en SharePoint. En la app se revisaron los `.pa.yaml` extraídos y `app_metadatos.json`, no el contenido binario de los `.msapp`.
- Se revisaron 67 acciones Compose, InitializeVariable, SetVariable, AppendTo*, Select, Query, ParseJson y Response. Ninguna arma un asunto ni un prefijo `[X]`. Sus apariciones de "OPPS" son solo nombres de variable o campo (`existenteOPPS`, `IDOPPS`, `EmailSUPOPPS`, `Encargado_OPPS`, `/sites/OPPS/…`).
- No hay otros prefijos entre corchetes en ningún parámetro.
- Los asuntos se escriben **literalmente** en cada `emailMessage/Subject`.
- `[ESI]` no aparece en todo el respaldo.

### 5.2 Defectos detectados en el HTML actual

**Defecto 1. Correo 06, tabla de responsables corrupta.** Fragmento exacto del cuerpo (aparece 1 vez):

```html
        <td style="padding:10px;border:1px solid #d9d9d@{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
    &lt;/tr&gt;


&lt;tr&gt;
        &lt;td style=">
            @{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">


    </td></tr><tr>
```

- Con un parser HTML estándar (`_A_trabajo\filas_tabla.py`), la fila "Supervisor OPP-S" queda con **3 celdas**:
  - la etiqueta;
  - el nombre del supervisor, con un `style` inválido que contiene el nombre y el texto `</tr><tr><td style=`, así que esa celda pierde el borde;
  - una celda vacía.
- La fila "Especialista OPP-S" **no existe** en este correo.
- Parece producto del editor de texto enriquecido del diseñador, que escapó etiquetas. Es una hipótesis: no se pudo verificar.

**Defecto 2. Color inválido `#d9cd9d9`** (7 dígitos) en la celda del valor de "Descripción". Aparece 1 vez en cada uno de los correos 03, 04, 05 y 06, y esa celda queda sin borde.

**Defecto 3. Correo 01:** `<strong>@{outputs('Motivos_rechazo')}</strong>` envuelve un `<ul>` dentro de `<strong>` (anidamiento inválido; se ve en negrita).

**Defecto 4. Textos de 05 y 06 posiblemente invertidos.** La frase "luego de la recomendación por parte de [INI]" describe un reenvío después de un rechazo. Sin embargo, está en la rama **No** (primera revisión, va a "Pendiente aprobación"). La rama **Sí** (después de "Comentarios rechazados") tiene el texto genérico. Es una interpretación: hay que confirmarla con el usuario.

## 6. (Referencia) Enlaces actuales dentro de los cuerpos

| Correo | `href` actual (exacto) | Destino |
|---|---|---|
| 01 (OPPSconsolidadoPDF › Enviar_correo_rechazo) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790857818404` | App vigente "OPP-S" (de1315a7-…), `sourcetime` antiguo |
| 02 (OPPSconsolidadoPDF › Enviar_correo_consolidado) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790857818404` | App vigente "OPP-S" (de1315a7-…), `sourcetime` antiguo |
| 03 (OPPScreateEncargado › Send_an_email_(V2)) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/8d040485-3075-4618-801c-4051101cc207?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=36d6841e-7e1d-4f76-8d6a-56ea429afe75&amp;sourcetime=1790091360095` | **App antigua "OPPS"** (8d040485-…) |
| 04 (OPPScreateFolderProy › Send_an_email_(V2)) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790943392747` | App vigente "OPP-S" (de1315a7-…), `sourcetime` antiguo |
| 05 (OPPSfinalizarRevisión › Send_an_email_(V2)) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1791553955777` | App vigente "OPP-S" (de1315a7-…), `sourcetime` antiguo |
| 06 (OPPSfinalizarRevisión › Send_an_email_(V2)_1) | `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/8d040485-3075-4618-801c-4051101cc207?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=36d6841e-7e1d-4f76-8d6a-56ea429afe75&amp;sourcetime=1790091360095` | **App antigua "OPPS"** (8d040485-…) |

Los 4 enlaces a OPP-S (01, 02, 04 y 05) solo difieren del BRIEF en `sourcetime`. Los de 03 y 06 difieren en la app (`/a/8d040485-…`) y en `hint` (`36d6841e-…`). `sourcetime` parece un parámetro informativo que no cambia la app de destino, pero no se verificó.

El enlace del BRIEF, escrito como `href` HTML (con `&amp;`), es:
```
https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1793037381608
```

## 7. Propuesta: botón "Abrir la aplicación OPP-S" y puntos de inserción

### 7.1 Fragmento HTML exacto (compatible con Outlook)

```html
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <td align="center" bgcolor="#003e6b" style="background-color:#003e6b;padding:10px 24px;border:1px solid #d9d9d9;">
            <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1793037381608" target="_blank" style="color:#ffffff;font-weight:bold;text-decoration:none;">Abrir la aplicación OPP-S</a>
        </td>
    </tr>
</tbody></table>
```

Por qué es compatible con Outlook y encaja con el estilo:
- Es una tabla de una celda con `role="presentation"` y `cellpadding`, `cellspacing` y `border` en 0.
- El fondo se define dos veces, con el atributo `bgcolor` y con `background-color` en línea, porque Outlook de escritorio (motor de Word) respeta `bgcolor`.
- El `padding` va en el `<td>`, porque Outlook ignora el padding de `<a>`.
- Usa los mismos colores que las cabeceras: `#003e6b`, `#ffffff` y borde `#d9d9d9`. Igual que la Tabla 1, lleva `margin-top:15px`.
- No usa CSS externo, clases, imágenes ni VML. Por eso las esquinas son rectas, igual que las tablas actuales.
- Los `&` del enlace van como `&amp;`, igual que en los `href` actuales.
- El fragmento no contiene `@`, así que no interfiere con las expresiones de Power Automate.

Si el cambio se hace editando a mano el **texto crudo** del JSON, hay que pegar el bloque ya escapado: comillas como `\"` y saltos como `\n`. Esta es la cadena que va justo después de `Acceder a la aplicación OPPS</a>\n</p>` e incluye los dos saltos iniciales:

```
\n\n<table role=\"presentation\" cellpadding=\"0\" cellspacing=\"0\" border=\"0\" style=\"border-collapse:collapse;margin-top:15px;\">\n    <tbody><tr>\n        <td align=\"center\" bgcolor=\"#003e6b\" style=\"background-color:#003e6b;padding:10px 24px;border:1px solid #d9d9d9;\">\n            <a href=\"https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1793037381608\" target=\"_blank\" style=\"color:#ffffff;font-weight:bold;text-decoration:none;\">Abrir la aplicación OPP-S</a>\n        </td>\n    </tr>\n</tbody></table>
```

Si el cambio se hace con un script que lee el JSON (con `JSON.parse`) o desde la vista de código del diseñador, se usa el HTML de arriba sin escapar.

### 7.2 Punto de inserción en cada correo

Ancla recomendada: el final del párrafo del enlace existente. En el cuerpo es `Acceder a la aplicación OPPS</a>`, un salto de línea y `</p>`. En el texto crudo del JSON es la cadena `Acceder a la aplicación OPPS</a>\n</p>`.

El botón se inserta **inmediatamente después** de ese `</p>`, separado por una línea en blanco. Queda antes del `<br>` que precede a `<p>Atentamente,</p>`. Se verificó por script que el ancla aparece **exactamente 1 vez en cada cuerpo**.

En el JSON aparece 2 veces en `OPPSconsolidadoPDF` y 2 en `OPPSfinalizarRevisión`, una por correo. Por eso un reemplazo global en esos archivos inserta el botón en ambos correos, que es lo deseado.

| Correo | Flujo › acción | Ancla (1 ocurrencia en el cuerpo) | Insertar | Línea del ancla en el cuerpo (3.x) |
|---|---|---|---|---|
| 01 | OPPSconsolidadoPDF › Enviar_correo_rechazo | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 87 y `</p>` en la línea 88 |
| 02 | OPPSconsolidadoPDF › Enviar_correo_consolidado | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 86 y `</p>` en la línea 87 |
| 03 | OPPScreateEncargado › Send_an_email_(V2) | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 115 y `</p>` en la línea 116 |
| 04 | OPPScreateFolderProy › Send_an_email_(V2) | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 105 y `</p>` en la línea 106 |
| 05 | OPPSfinalizarRevisión › Send_an_email_(V2) | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 123 y `</p>` en la línea 124 |
| 06 | OPPSfinalizarRevisión › Send_an_email_(V2)_1 | `Acceder a la aplicación OPPS</a>` + salto + `</p>` | **Después** de ese `</p>` (antes del `<br>` que precede a `<p>Atentamente,</p>`) | `</a>` en la línea 119 y `</p>` en la línea 120 |

Alternativa si "(arriba)" significa **al inicio del correo**: insertar el mismo bloque inmediatamente **después** de `<p>Estimados,</p>`. Es la primera línea de los 6 cuerpos y también aparece 1 sola vez en cada uno.

Resultado de ejemplo para el correo 01 (las líneas finales quedan así):
```html
<p>
Se le notifica formalmente que el estado de esta revisión ha sido actualizado a <strong>Comentarios Rechazados</strong>. Para que el estado cambie a <strong>Completado</strong>, 
@{outputs('Get_item_EncargadoOPPS')?['body/Encargado/DisplayName']} deberá realizar las correcciones pertinentes e indicar nuevamente que ha finalizado la revisión mediante el siguiente enlace: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790857818404" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
</p>

<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <td align="center" bgcolor="#003e6b" style="background-color:#003e6b;padding:10px 24px;border:1px solid #d9d9d9;">
            <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1793037381608" target="_blank" style="color:#ffffff;font-weight:bold;text-decoration:none;">Abrir la aplicación OPP-S</a>
        </td>
    </tr>
</tbody></table>

<br>

<p>
Atentamente,
</p>

<p>
<strong>Sistema de Gestión OPPS</strong><br>
Canal de Panamá
</p>
```

Los 6 cuerpos de prueba con el botón ya insertado están en `D:\ClaudeTemp\OPPS-final\analisis\_A_trabajo\prueba\*.prueba.html` (solo como referencia).

### 7.3 Cambio de `href` del enlace existente (recomendado)

Para que todos los enlaces lleven a la misma app, conviene reemplazar en cada cuerpo el `href` actual (tabla de la sección 6) por el del BRIEF. En los correos **03 y 06 es necesario**, porque hoy llevan a la app antigua "OPPS". Cada `href` aparece 1 sola vez en su cuerpo.

Si se mantiene el enlace de texto, sirve además como alternativa al botón.

### 7.4 Asuntos con "[ESI]" (exactos)

Las 6 apariciones de `"[OPPS] ` son el inicio de los 6 asuntos. Reemplazar `"[OPPS] ` por `"[ESI] ` no afecta nada más.

| Correo | Asunto propuesto (cadena JSON exacta) |
|---|---|
| 01 | `"[ESI] Planta Arquitectónica Rechazada - @{outputs('Obtener_proyecto')?['body/No']}"` |
| 02 | `"[ESI] Planta Arquitectónica Completada - @{outputs('Obtener_proyecto')?['body/No']}"` |
| 03 | `"[ESI] Planta Arquitectónica - Encargado Asignado - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"` |
| 04 | `"[ESI] Nueva Planta Arquitectónica Asignada para Revisión - @{triggerBody()?['text_1']}"` |
| 05 | `"[ESI] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"` |
| 06 | `"[ESI] Planta Arquitectónica - Espera de aprobación - @{first(\r\n    split(\r\n        outputs('Get_item')?['body/No'],\r\n        '_'\r\n    )\r\n)}"` |

### 7.5 Correcciones recomendadas (fuera del alcance pedido, opcionales)

**Corrección 1. Correo 06:** reemplazar el fragmento corrupto de la sección 5.2 por este, que sigue la estructura de 05 con las acciones `_1`:

```html
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_Supervisor_1')?['body/Encargado/DisplayName']}
        </td>
    </tr>


<tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">
            Especialista OPP-S
        </td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Get_item_EncargadoOPPS_1')?['body/Encargado/DisplayName']}
        </td>
    </tr>


    <tr>
```

Con este cambio, el parser da 4 filas de 2 celdas cada una (encabezado, Supervisor OPP-S, Especialista OPP-S e Ingeniero Encargado (INI)), igual que en 05 (verificado en `_A_trabajo\prueba\06_corregido.html`).

**Corrección 2. Correos 03 a 06:** reemplazar `border:1px solid #d9cd9d9;` por `border:1px solid #d9d9d9;` (1 vez en cada cuerpo).

**Cómo editar:** usar la vista de código (`</>`) del campo Cuerpo o editar el JSON de la definición. Si se pega HTML en la vista de texto enriquecido, el diseñador puede escaparlo. El correo 06 muestra ese síntoma.

## 8. Correos por cambio de estado y correos que no lo son

| Correo | Flujo › acción | Estado anterior → nuevo | ¿Por cambio de estado? |
|---|---|---|---|
| 04 | OPPScreateFolderProy › Send_an_email_(V2) | (nuevo) → Pendiente por asignar especialista | **Sí** (estado inicial, en la misma ejecución que `Create_item`) |
| 03 | OPPScreateEncargado › Send_an_email_(V2) | Pendiente por asignar especialista → En revisión | **Sí** (después de `Update_item_1`) |
| 06 | OPPSfinalizarRevisión › Send_an_email_(V2)_1 | En revisión → Pendiente aprobación | **Sí** (después de `Update_item_1`) |
| 05 | OPPSfinalizarRevisión › Send_an_email_(V2) | Comentarios rechazados → Pendiente de nueva aprobación posterior a rechazo | **Sí** (después de `Update_item`) |
| 01 | OPPSconsolidadoPDF › Enviar_correo_rechazo | Pendiente aprobación / Pendiente de nueva aprobación… → Comentarios rechazados | **Sí, indirecto.** El Estado lo escribe `OPPSguardadofinal` › `Update_item_Rechazado`; el correo sale cuando se crea `_Rechazo_*.html` |
| 02 | OPPSconsolidadoPDF › Enviar_correo_consolidado | Pendiente aprobación / Pendiente de nueva aprobación… → Completado | **Sí, indirecto.** El Estado lo escribe `OPPSguardadofinal` › `Update_item_Completado`; el correo sale cuando se crea `_Consolidado_*.html` |

- **Ningún correo existente se envía sin un cambio de estado.** Por lo tanto, el cambio a `[ESI]` y el botón aplican a los 6.
- **Cambios de estado sin correo:**
  - `OPPSdiasfaltantes`, con disparador `manual` de tipo `Button` (no es programado). En `For_each` › `Condition_2` (No) › `Condition_4` (Sí) › `Condition` (Sí) › `Condition_3`:
    - en la rama Sí, `Update_item_1` escribe `"item/Estado/Value": "Vencido"` con `"item/Dias_Faltantes": "0"`;
    - en la rama No, `Update_item` escribe `"item/Estado/Value": "Próximo a vencer"`. Ninguno de los dos valores es opción del Choice. El flujo no envía correo.
  - `OPPSguardadofinal` escribe "Completado" o "Comentarios rechazados" pero delega el correo en `OPPSconsolidadoPDF`.
  - `OPPStrazabilidad` registra cada cambio, pero no notifica.
- Los avisos diarios del flujo nuevo (cambio 1 del BRIEF) serán los primeros correos **que no son por cambio de estado**. Para que se parezcan a los actuales, conviene:
  - reutilizar la estructura de 03 y 05 (las dos tablas, el pie "Sistema de Gestión OPPS / Canal de Panamá") y este mismo botón;
  - enviarlos con la misma conexión Office 365 (remitente caejaen@pancanal.com);
  - usar `"emailMessage/Importance": "High"` solo en el aviso de "falta una semana".

## 9. Riesgos y preguntas abiertas

**Riesgos:**
- Las 6 notificaciones dependen de una sola conexión Office 365 (`caejaen@pancanal.com`, Embedded). Si esa cuenta pierde la licencia o la sesión, o se elimina la conexión, dejan de salir todos los correos.
- Si al editar se usa la vista de texto enriquecido del cuerpo, el HTML se puede escapar o dañar, como en 06. Hay que editar en vista de código o en el JSON.
- Mientras no se cambie el `href`, los correos 03 y 06 seguirán llevando a la app antigua "OPPS" (`8d040485-…`). No se verificó si esa app sigue compartida con los usuarios ni si sigue escribiendo en las mismas listas.
- `To` usa `join(union(createArray(a,b,c), createArray(a,b,c)), ';')`. Esto quita duplicados exactos, pero si alguna dirección es nula la cadena queda con un `;` vacío. Es poco probable en 01, 02, 05 y 06. No se verificó cómo responde `SendEmailV2` en ese caso.
- Para el correo de rechazo o consolidado no hay forma de forzar un reenvío: depende de que se cree el `.html` en OPPSadjuntosFinales.

**Preguntas abiertas:**
1. "(arriba)" en el BRIEF: ¿se refiere al enlace citado arriba en el BRIEF (interpretación usada) o a poner el enlace **al inicio** del correo? Para el segundo caso se dio el ancla `<p>Estimados,</p>`.
2. ¿Se mantiene el enlace de texto "Acceder a la aplicación OPPS" con el `href` corregido (recomendado), o se elimina y queda solo el botón?
3. ¿El cambio OPPS → ESI aplica solo al prefijo del asunto, o también a textos del cuerpo como "Sistema de Gestión OPPS", "aplicación OPPS", "Encargado OPPS" o "Supervisor OPPS"? Solo se pidió el asunto.
4. ¿Los textos de 05 y 06 están invertidos a propósito?
5. ¿Se normaliza el valor "Pendiente de nueva aprobación posterior a rechazo", que no es opción del Choice? La app lo tolera, pero el formato de color de la columna en SharePoint no lo reconoce.
6. ¿Los avisos nuevos (no son por cambio de estado) también deben llevar el prefijo `[ESI]`?

## Anexo: archivos de trabajo (`D:\ClaudeTemp\OPPS-final\analisis\_A_trabajo\`)

- `inventario.js`, `inventario.txt`: inventario recursivo de todas las acciones de los 13 flujos.
- `correos.js`, `correos\*.accion.json`, `correos\*.body.html`, `correos\resumen_correos_y_http.json`: cada acción de correo en JSON, su cuerpo HTML crudo y las HttpRequest.
- `anclas.js`, `boton_opps.html`, `prueba\*.prueba.html`, `prueba\06_corregido.html`: verificación de anclas y cuerpos de prueba.
- `filas_tabla.py`: análisis de las tablas con `html.parser`.
- `verificar_app_ids.mjs`, `verificar_conexion_o365.mjs`: GET de solo lectura.
- `generar_informe.js`, `plantilla_informe.md`: generan este informe e insertan los fragmentos exactos desde los JSON.
- `verificar_informe.js`: comprueba que los 6 bloques HTML de la sección 3 son idénticos a los cuerpos del JSON (salvo `\r\n` → `\n`), que las citas completas de Asunto y To existen literalmente, que el botón escapado es JSON válido y que el fragmento corrupto citado de 06 existe en el cuerpo.
