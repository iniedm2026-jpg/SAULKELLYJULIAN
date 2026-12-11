# E. Flujo diario de días faltantes y recordatorios: análisis y diseño

Fecha del análisis: 2026-10-26 (lunes). Entorno IN_Prod `9abd7fc3-6832-e290-b7fb-b9274ab38415`. Sitio `https://pancanal.sharepoint.com/sites/OPPS`.

Alcance: solo lectura. No se modificó nada en Power Platform, SharePoint ni en `D:\FLUJOS OPPS\backup final`. Las únicas consultas en línea fueron lecturas del historial de ejecuciones (sección 1).

Etiquetas usadas: **[Verificado]** = comprobado en archivo o por consulta; **[Inferido]** = deducción razonada, no comprobada; **[No verificado]** = no se pudo comprobar.

---

## 0. Resumen

1. **El flujo actual `OPPSdiasfaltantes` no sirve como base.**
   - Es manual (botón).
   - No tiene ejecuciones en el historial retenido.
   - Su lógica solo descuenta días cuando `Dias_Faltantes <= 5`, compara texto con números y compara una fecha nula con `""`.
   - Además, sobrescribe `Estado` con "Próximo a vencer" o "Vencido". Esos valores no existen en la columna Choice y romperían la lógica de botones de la app.
2. **`Dias_Faltantes` nunca se actualiza** [Verificado]. Los 5 proyectos guardan exactamente el plazo calculado al crearlos (`Fecha_vencimiento − Recibido_OPPS`). Por ejemplo, el proyecto 144 muestra "9" y en realidad le quedan 3 días.
3. **4 de 5 proyectos tienen vencimiento a más de 21 días** (22, 52, 53 y 67 días). Dos de ellos se crearon hoy. La app solo valida un mínimo de 5 días y no tiene máximo.
4. **Solo un flujo reacciona al modificar un elemento de OPPSproyectos: `OPPStrazabilidad`.** Su condición exige que haya cambiado `Estado` o que el elemento sea nuevo. Una actualización diaria que solo toque `Dias_Faltantes` dispara una ejecución corta (~1 s) que no crea registro. Esto se verificó con una ejecución real (sección 3.4). El flujo nuevo **nunca debe escribir `Estado`**.
5. **En la app, los contadores de "próximas a vencer" y "vencidas" (`lblEstadoInicio_1`) buscan `Estado = "Próximo a vencer"` y `Estado = "Vencido"`.** Hoy valen 0 siempre. Hay que cambiarlos para que usen `Fecha_vencimiento` o `Dias_Faltantes`. Además, la galería ordena por `Dias_Faltantes`, que es una columna de texto, así que el proyecto más urgente (el "9") sale al final.
6. **Diseño propuesto: un flujo programado "OPPSdiasfaltantesDiario"** (sección 6):
   - Corre a diario a las 06:00 en la zona `SA Pacific Standard Time`, con concurrencia 1.
   - Recorre los proyectos con Estado distinto de "Completado".
   - Calcula los días faltantes y los transcurridos a partir de las fechas (no resta 1 al valor anterior).
   - Escribe `Dias_Faltantes` solo si cambia. No toca `Estado`, `Seguimiento` ni las fechas.
   - Envía un correo `[ESI]` con el mismo estilo HTML de los correos actuales y el enlace a la app. Hay tres tipos de aviso, con un solo correo por proyecto y día:
     - recordatorio semanal (contado desde `Recibido_OPPS`);
     - atraso semanal, cuando ya está vencido;
     - "falta una semana", con importancia **High**.
   - Destinatarios: en "Para", el responsable de la siguiente acción según el Estado; en "CC", los demás asignados.
   - Para evitar duplicados se usa una lista de registro nueva, `OPPSavisos`, con claves por proyecto y semana o por proyecto y fecha de vencimiento. Así el flujo puede correr varias veces el mismo día sin reenviar. Hay una alternativa sin cambios de esquema (6.11.3).

---

## 1. Fuentes revisadas y método

Archivos (todos en `D:\FLUJOS OPPS\backup final\`):
- `flujos\OPPSdiasfaltantes__1eae07e6-76e4-426c-9f20-7386a00df327.json`
- `flujos\OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json`
- `flujos\OPPScreateEncargado__681ed372-775d-4c8c-ad2e-dec6a32d3890.json`
- `flujos\OPPSfinalizarRevisión__1723d498-bdcf-4ad0-a94c-20ee0e73fa8e.json`
- `flujos\OPPSguardadofinal__5ed619dc-754d-4005-bab9-b8b9e181383e.json`
- `flujos\OPPSconsolidadoPDF__620d373f-4f78-4880-94f1-d8001e3dda4f.json`
- `flujos\OPPStrazabilidad__ad146232-0cd5-4fb9-8c2d-fac61206cea9.json`
- Se revisaron también los disparadores y las escrituras de los otros 6 flujos (`OPPScreateMultiples`, `OPPScreateSupEncargados`, `OPPSpreCreateMultiples`, `OPPSpdf`, `OPPSgetImg`, `OPPSgetPdf`), con un recorrido recursivo de `definition.actions`.
- `sharepoint\listas\OPPSproyectos\elementos.json`, `elementos_texto.json`, `esquema_campos.json`, `vistas.json`
- `sharepoint\listas\OPPSencargados\elementos.json`, `OPPSencargados_con_esquema.csv`
- `sharepoint\listas\OPP-S trazabilidad\elementos.json` (historial de Estado y DiasFaltantes)
- `sharepoint\inventario_sitio.json`
- `app\pantallas_version_20261026T175905Z\scrInicio.pa.yaml`, `srcCrear.pa.yaml`, `App.pa.yaml`, `scrTrazabilidad.pa.yaml`

Consultas en línea (solo lectura, herramienta `power-automate`):
- `pa_list_runs` de `OPPSdiasfaltantes` (`1eae07e6-…`) devolvió `[]`, es decir, ninguna ejecución en el historial retenido.
- `pa_list_runs` de `OPPStrazabilidad` (`ad146232-…`) devolvió 10 ejecuciones del 2026-10-26, todas `Succeeded`.
- `pa_get_run` de la ejecución `08584085673870895609894274981CU04` de `OPPStrazabilidad` (sección 3.4).
- `pa_list_runs` de `OPPScreateEncargado` (`681ed372-…`), para fechar las asignaciones.

Las fechas se calcularon con PowerShell, tomando "hoy" = 2026-10-26 (zona de Panamá).

---

## 2. Flujo actual `OPPSdiasfaltantes`: lógica exacta

Archivo: `flujos\OPPSdiasfaltantes__1eae07e6-76e4-426c-9f20-7386a00df327.json`. Datos del archivo: `"state": "Started"`, `"lastModifiedTime": "2026-09-14T19:44:40.1795615Z"`.

### 2.1 Disparador y lectura

El disparador es **manual, de tipo botón**:
```json
"manual": {
  "type": "Request",
  "kind": "Button",
  "inputs": { "schema": { "type": "object", "properties": {}, "required": [] } }
}
```

La acción `Get_items` lee OPPSproyectos (tabla `be121953-9e1f-452d-b92a-fb760c3d72aa`) sin filtro:
```json
"parameters": {
  "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
  "table": "be121953-9e1f-452d-b92a-fb760c3d72aa",
  "$top": 6000
}
```
No tiene `paginationPolicy`. La conexión SharePoint es `"source": "Invoker"`, es decir, la del usuario que pulsa el botón.

El bucle `For_each` recorre `"foreach": "@outputs('Get_items')?['body/value']"` sin configurar la concurrencia (por defecto, iteraciones en paralelo).

### 2.2 Árbol de condiciones (expresiones literales)

```
For_each
└─ Condition_2   equals( @items('For_each')?['Estado/Value'] , "Completado" )
   ├─ Sí → (nada)                          "actions": {}
   └─ No → Condition_4   equals( @items('For_each')?['Devuelto_OPPS'] , "" )
           ├─ Sí → Condition   lessOrEquals( @items('For_each')?['Dias_Faltantes'] , 5 )
           │       ├─ Sí → Condition_3   equals( @items('For_each')?['Dias_Faltantes'] , 1 )
           │       │       ├─ Sí → Update_item_1
           │       │       └─ No → Update_item
           │       └─ No → (nada)
           └─ No → (nada)
```

Fragmentos literales de cada condición:
```json
"Condition_2": { "expression": { "and": [ { "equals": [ "@items('For_each')?['Estado/Value']", "Completado" ] } ] } }
"Condition_4": { "expression": { "and": [ { "equals": [ "@items('For_each')?['Devuelto_OPPS']", "" ] } ] } }
"Condition":   { "expression": { "and": [ { "lessOrEquals": [ "@items('For_each')?['Dias_Faltantes']", 5 ] } ] } }
"Condition_3": { "expression": { "and": [ { "equals": [ "@items('For_each')?['Dias_Faltantes']", 1 ] } ] } }
```

### 2.3 Qué escribe

Ambas acciones usan `PatchItem` sobre la tabla `be121953-…`, con `"id": "@items('For_each')?['ID']"`.

| Acción | Cuándo | `item/Estado/Value` | `item/Dias_Faltantes` |
|---|---|---|---|
| `Update_item_1` | Estado ≠ Completado, `Devuelto_OPPS` = "", Dias ≤ 5 y Dias = 1 | `"Vencido"` | `"0"` |
| `Update_item` | Estado ≠ Completado, `Devuelto_OPPS` = "", Dias ≤ 5 y Dias ≠ 1 | `"Próximo a vencer"` | `"@sub(items('For_each')?['Dias_Faltantes'],1)"` |

Este flujo no envía correos (no tiene conexión Office 365).

### 2.4 Defectos

1. **Solo descuenta cuando faltan 5 días o menos** [Verificado en la estructura]. Si `Dias_Faltantes` > 5, la rama `else` de `Condition` está vacía y no hace nada. La app obliga a elegir al menos 5 días (`DatePicker1.OnChange`, sección 3.1), así que casi todos los proyectos empiezan por encima de 5. Esos nunca se descontarían, aunque se pulsara el botón cada día.
2. **`Condition_4` compara una fecha nula con `""`** [Inferido]. Si el proyecto no se ha devuelto, `Devuelto_OPPS` es `null`: en el JSON de respaldo aparece `"Devuelto_OPPS": null` en 144, 147 y 148. En el lenguaje de expresiones, `equals(null, '')` da `false`. Por tanto, con alta probabilidad la condición nunca se cumple y el flujo nunca actualiza nada. No hay historial que lo confirme.
3. **Tipos incorrectos** [Inferido]. `Dias_Faltantes` es una columna de **texto** (`Type="Text"` en `esquema_campos.json`), pero el flujo hace lo siguiente:
   - compara con números (`lessOrEquals(..., 5)`, `equals(..., 1)`). Es probable que dé error o que `equals('1', 1)` devuelva `false`;
   - resta sobre texto (`sub('9', 1)`), lo que probablemente da error de tipo. Haría falta `int()`.
4. **Desfase de un día**: cuando falta 1 día marca "Vencido" con 0 días, es decir, lo da por vencido un día antes.
5. **No es idempotente**: cada pulsación del botón resta otro día. Dos ejecuciones el mismo día descuentan 2.
6. **Sobrescribe `Estado`** con valores que no son opciones de la columna. En `esquema_campos.json`, `Estado` tiene `FillInChoice="FALSE"` y las opciones `Pendiente por asignar especialista | En revisión | Pendiente aprobación | Comentarios rechazados | Pendiente de aprobación posterior a rechazo | Completado`.
   - El conector **sí acepta** valores fuera de la lista [Verificado indirectamente]. En la lista "OPP-S trazabilidad", los registros 53 y 59 guardan `Estado` = "Pendiente de nueva aprobación posterior a rechazo", un valor que no es opción y que escribe `OPPSfinalizarRevisión`. Por tanto, "Vencido" y "Próximo a vencer" también se guardarían.
   - **Consecuencia**: el Estado de proceso se perdería. En `scrInicio.pa.yaml`, `lblAccionesInicio` decide los botones según el Estado. Con "Próximo a vencer", el especialista perdería "Finalizar revisión" y el INI perdería "Aprobar / rechazar". Además, `OPPStrazabilidad` crearía un registro (con copia de adjuntos) por cada cambio de Estado.
7. **No hay historial de ejecuciones** [Verificado]. `pa_list_runs` devolvió `[]` para este flujo, mientras que para `OPPStrazabilidad` devuelve ejecuciones de hoy. No se puede saber si alguna vez se ejecutó antes del periodo de retención.

**Recomendación**: no reutilizar este flujo. Cuando el nuevo esté en producción, **apagarlo** (`OPPSdiasfaltantes` en estado `Stopped`) para que nadie lo pulse por error. Ese cambio queda para que el usuario lo apruebe; no se ha hecho.

---

## 3. Cómo fijan las columnas los demás flujos

### 3.1 Quién escribe cada columna (sobre OPPSproyectos, tabla `be121953-9e1f-452d-b92a-fb760c3d72aa`)

Se comprobó con un recorrido recursivo de los 13 flujos y con una búsqueda en los YAML de la app. **La app no hace `Patch` sobre OPPSproyectos.** Sus `Patch(` apuntan a `colFormas`, `colImagenesAExportar` y `OPPScomentarios`. Todo se escribe mediante flujos.

| Columna | Flujo / acción | Expresión literal |
|---|---|---|
| `Recibido_OPPS` | `OPPScreateFolderProy` / `Create_item` | `"item/Recibido_OPPS": "@formatDateTime(\r\n    utcNow(),\r\n    'yyyy-MM-dd'\r\n)"` (fecha **UTC**, sin restar 5 h) |
| `Fecha_vencimiento` | `OPPScreateFolderProy` / `Create_item` | `"item/Fecha_vencimiento": "@triggerBody()?['text_5']"`. La app envía `Text(DatePicker1.SelectedDate)`, sin formato explícito. |
| `Dias_Faltantes` | `OPPScreateFolderProy` / `Create_item` | `"item/Dias_Faltantes": "@triggerBody()?['text_6']"`. La app envía `Text(varDiasFaltantes)`. |
| `Dias_Faltantes` | `OPPSdiasfaltantes` / `Update_item`, `Update_item_1` | ver 2.3 (en la práctica no se ejecuta) |
| `Estado` | `OPPScreateFolderProy` / `Create_item` | `"item/Estado/Value": "Pendiente por asignar especialista"` |
| `Estado` | `OPPScreateEncargado` / `Update_item_1` | `"item/Estado/Value": "En revisión"` |
| `Estado` | `OPPSfinalizarRevisión` / `Update_item` (si el Estado era "Comentarios rechazados") | `"item/Estado/Value": "Pendiente de nueva aprobación posterior a rechazo"` (no es opción de la columna) |
| `Estado` | `OPPSfinalizarRevisión` / `Update_item_1` (en otro caso) | `"item/Estado/Value": "Pendiente aprobación"` |
| `Estado` | `OPPSguardadofinal` / `Update_item_Completado` (si `text_1` = "") | `"item/Estado/Value": "Completado"` |
| `Estado` | `OPPSguardadofinal` / `Update_item_Rechazado` (en otro caso) | `"item/Estado/Value": "Comentarios rechazados"` |
| `Devuelto_OPPS` | `OPPSfinalizarRevisión` / `Update_item` y `Update_item_1` | `"item/Devuelto_OPPS": "@formatDateTime(addHours(utcNow(), -5), 'yyyy-MM-dd')"` |
| `Seguimiento` | `OPPScreateFolderProy` / `Update_item` | `"item/Seguimiento": "Entregado al Supervisor en OPPS."` (ningún otro flujo lo vuelve a escribir) |
| `Encargado_OPPS` | `OPPScreateEncargado` / `Update_item` | `"item/Encargado_OPPS/Id": "@triggerBody()?['text']"` |
| `Supervisor_OPPS`, `Encargado_INI` | `OPPScreateFolderProy` / `Create_item` | `"item/Supervisor_OPPS/Id": "@triggerBody()?['text_3']"`, `"item/Encargado_INI/Id": "@triggerBody()?['text_4']"` (ID de OPPSencargados; en la app vienen de `ComboBox1.Selected.ID` y `ComboBox1_1.Selected.ID`) |
| `Comentarios` | `OPPSpdf` / `Update_item`, `Update_item_1` | `"item/Comentarios": "@outputs('Compose_1')"` / `"@outputs('Compose')"` |

Detalles de la creación (`srcCrear.pa.yaml`):
- `DatePicker1.OnChange` calcula el plazo y solo valida el mínimo:
  ```
  =Set(
      varDiasFaltantes,
      DateDiff(
          Today(),
          DatePicker1.SelectedDate,
          TimeUnit.Days
      )
  );

  If(
      varDiasFaltantes < 5,
      Set(
          varErrorFecha,
          "La fecha de vencimiento debe ser mayor a 5 días a partir de hoy."
      );
  ```
  **No hay máximo de 21 días.**
- `btnGuardarCrear.OnSelect` llama a `OPPScreateFolderProy.Run("new", TextInput1.Text, TextInput1_1.Text, ComboBox1.Selected.ID, ComboBox1_1.Selected.ID, Text(DatePicker1.SelectedDate), Text(varDiasFaltantes), ComboBox1_2.Selected.Value)`.

### 3.2 Estados reales y responsable de la siguiente acción (según la app)

La lógica de botones está en `scrInicio.pa.yaml`, control `lblAccionesInicio`, propiedad `Text` (literal):
```
Switch(
    true,
    varUserUnidad = "OPPS" && est = "Pendiente por asignar especialista" && !conEsp,
    "ASIGNAR|",
    varUserUnidad = "OPPS" && est = "En revisión",
    "FINALIZAR|" & If(hayCom, "COMENTARIOS", ""),
    varUserUnidad = "OPPS" && est = "Comentarios rechazados",
    "COMENTARIOS|FINALIZAR",
    varUserUnidad = "INI" && enAprob && hayCom,
    "COMENTARIOS|",
    est = "Completado",
    "CONSOLIDADO|" & If(hayCom, "COMENTARIOS", ""),
    hayCom,
    "COMENTARIOS|",
    "|"
)
```
En ese mismo control, `enAprob` vale `ThisItem.Estado.Value in ["Pendiente aprobación", "Pendiente de aprobación posterior a rechazo", "Pendiente a aprobación posterior a rechazo", "Pendiente de nueva aprobación posterior a rechazo"]`.

| Estado | Cómo se llega | Siguiente acción (texto del botón en la app) | Responsable |
|---|---|---|---|
| Pendiente por asignar especialista | Creación (`OPPScreateFolderProy`) | "Asignar especialista" | **Supervisor_OPPS**. La galería solo muestra el proyecto a sus asignados; sin especialista, el único usuario OPPS que lo ve es el Supervisor. |
| En revisión | Asignación (`OPPScreateEncargado`) | "Finalizar revisión" | **Encargado_OPPS** (especialista) |
| Pendiente aprobación | `OPPSfinalizarRevisión` (rama No) | "Aprobar / rechazar" | **Encargado_INI** |
| Comentarios rechazados | `OPPSguardadofinal` (rechazo) | "Corregir rechazados" y "Reenviar a aprobación" | **Encargado_OPPS** |
| Pendiente de nueva aprobación posterior a rechazo (también "Pendiente de aprobación posterior a rechazo" y "Pendiente a aprobación posterior a rechazo") | `OPPSfinalizarRevisión` (rama Sí) | "Aprobar / rechazar" | **Encargado_INI** |
| Completado | `OPPSguardadofinal` (aprobación) | "Ver consolidado" | (fin del proceso) |

Esto coincide con el texto de los correos. `OPPSfinalizarRevisión` dice "*Se le recomienda al colaborador … Encargado_INI … que se dirija al apartado de Comentarios realizados*". `OPPSconsolidadoPDF` (rechazo) dice "*… Encargado_OPPS … deberá realizar las correcciones pertinentes e indicar nuevamente que ha finalizado la revisión*".

### 3.3 Correos que envían los flujos actuales

Datos comunes [Verificado]:
- **Ningún** flujo define `emailMessage/Cc`: todos ponen a todos en "Para".
- Todos usan `"emailMessage/Importance": "Normal"` y la acción `SendEmailV2`, con la conexión `shared-office365-0d4a2010-a089-4867-bc2d-61ce4e1a67bd`.
- El análisis paralelo `A_flujos_correo.md` indica que esa conexión pertenece a caejaen@pancanal.com. Ese dato no lo verifiqué yo.

| Flujo / acción | "Para" (literal) | Asunto (literal) | Cómo obtiene los correos | Enlace a la app |
|---|---|---|---|---|
| `OPPScreateFolderProy` / `Send_an_email_(V2)` | `"@{outputs('Get_item_EncargadoINI')?['body/Encargado/Email']};@{outputs('Get_item_Supervisor')?['body/Encargado/Email']}"` | `[OPPS] Nueva Planta Arquitectónica Asignada para Revisión - @{triggerBody()?['text_1']}` | `GetItem` a OPPSencargados (`61031f68-c626-41e3-8141-6981e945fa30`) con `"id": "@triggerBody()?['text_3']"` (`Get_item_Supervisor`) y `"id": "@triggerBody()?['text_4']"` (`Get_item_EncargadoINI`); usa la persona `Encargado/Email` | app `de1315a7…` (`sourcetime=1790943392747`) |
| `OPPScreateEncargado` / `Send_an_email_(V2)` | `join(union(createArray(Sup, EncOPPS, INI), createArray(Sup, EncOPPS, INI)), ';')` con `outputs('Get_item_Supervisor')?['body/Encargado/Email']`, `outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email']` y `outputs('Get_item_EncargadoINI')?['body/Encargado/Email']` | `[OPPS] Planta Arquitectónica - Encargado Asignado - @{first(split(outputs('Get_item')?['body/No'],'_'))}` | `GetItem` a `61031f68-…` con `"id": "@outputs('Update_item')?['body/Supervisor_OPPS_x003a__x0020_Ema/Id']"`, `…['body/Encargado_OPPS_x003a__x0020_Emai/Id']` y `…['body/Encargado_INI_x003a__x0020_Email/Id']` | **app antigua `8d040485-3075-4618-801c-4051101cc207`** |
| `OPPSfinalizarRevisión` / `Send_an_email_(V2)` (rama "Comentarios rechazados") | igual: union de Supervisor, EncargadoOPPS e INI | `[OPPS] Planta Arquitectónica - Espera de aprobación - @{first(split(outputs('Get_item')?['body/No'],'_'))}` | `GetItem` con ids `outputs('Update_item')?['body/…_x003a__x0020_…/Id']` | app `de1315a7…` (`sourcetime=1791553955777`) |
| `OPPSfinalizarRevisión` / `Send_an_email_(V2)_1` (otra rama) | igual, con las acciones `_1` | el mismo asunto | `GetItem` con ids de `Update_item_1` | **app antigua `8d040485…`**; además, la tabla de responsables tiene el HTML roto (`#d9d9d@{outputs('Get_item_Supervisor_1')…}` y `&lt;/tr&gt;`) |
| `OPPSconsolidadoPDF` / `Enviar_correo_rechazo` y `Enviar_correo_consolidado` | union de EncargadoOPPS, INI y SupervisorOPPS | `[OPPS] Planta Arquitectónica Rechazada - @{outputs('Obtener_proyecto')?['body/No']}` y `[OPPS] Planta Arquitectónica Completada - @{outputs('Obtener_proyecto')?['body/No']}` | `GetItem` con `"id": "@outputs('Obtener_proyecto')?['body/Encargado_OPPS/Id']"`, `…['body/Encargado_INI/Id']` y `…['body/Supervisor_OPPS/Id']` | app `de1315a7…` (`sourcetime=1790857818404`) |
| `OPPSguardadofinal` | no envía correo (el correo lo envía `OPPSconsolidadoPDF` al crearse el HTML) | — | Hace `GetItem` a OPPSencargados con ids leídos del JSON de la app (`"EmailEncargado"`, `"EmailINI"`, `"EmailSUPOPPS"`, que en realidad son IDs de búsqueda: en la app, `Set(varEmailINI, ThisItem.Encargado_INI.Value)`). | — |
| `OPPStrazabilidad` | no envía correo | — | `HttpRequest` con `$expand=Supervisor_OPPS,Encargado_OPPS,Encargado_INI` y `$select=…Supervisor_OPPS/Email,Encargado_OPPS/Email,Encargado_INI/Email…` | — |

Expresión "Para" literal de `OPPScreateEncargado` / `Send_an_email_(V2)`. `OPPSfinalizarRevisión` usa la misma; su rama `else` usa las acciones con sufijo `_1`:
```json
"emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_Supervisor')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
```
Expresión "Para" literal de `OPPSconsolidadoPDF` / `Enviar_correo_rechazo`; `Enviar_correo_consolidado` usa la misma:
```json
"emailMessage/To": "@join(\r\n    union(\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        ),\r\n        createArray(\r\n            outputs('Get_item_EncargadoOPPS')?['body/Encargado/Email'],\r\n            outputs('Get_item_EncargadoINI')?['body/Encargado/Email'],\r\n            outputs('Get_item_SupervisorOPPS')?['body/Encargado/Email']\r\n        )\r\n    ),\r\n    ';'\r\n)"
```
Si un `GetItem` devuelve un correo vacío, estas expresiones no lo filtran.

Hay dos formas de obtener el correo y hoy dan el mismo resultado:
- la columna persona `Encargado/Email` (con `Encargado/DisplayName`), que es la que usan los correos;
- la columna de texto `Email` de OPPSencargados, que es la que proyectan las búsquedas `…_x003a__x0020_Ema(il)`.

En los 4 registros de OPPSencargados ambas coinciden: ID 1 INI caejaen, ID 2 OPPS est-jfumarola, ID 6 OPPS est-kreyes, ID 7 OPPS cpitti. **No hay ningún registro con `Seccion = Admin`** [Verificado].

### 3.4 Flujos que se disparan al modificar un elemento de OPPSproyectos

Los disparadores de los 13 flujos se revisaron uno por uno. **Solo `OPPStrazabilidad` se dispara por una modificación de OPPSproyectos** [Verificado]:
```json
"When_an_item_is_created_or_modified": {
  "recurrence": { "frequency": "Minute", "interval": 1 },
  "splitOn": "@triggerOutputs()?['body/value']",
  "type": "OpenApiConnection",
  "inputs": { "parameters": { "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
                              "table": "be121953-9e1f-452d-b92a-fb760c3d72aa" },
              "host": { "operationId": "GetOnUpdatedItems", … } }
}
```
No tiene `conditions` de disparador. Se crea una ejecución por cada elemento modificado en cada sondeo de 1 minuto. La primera acción, `Obtener_cambios_del_proyecto` (`GetItemChanges` con `since`/`until`), alimenta esta condición (`Condicion_cambio_de_Estado`):
```json
"expression": {
  "and": [
    { "or": [
        { "equals": [ "@outputs('Obtener_cambios_del_proyecto')?['body/ColumnHasChanged/Estado']", true ] },
        { "equals": [ "@outputs('Obtener_cambios_del_proyecto')?['body/SinceVersionExisted']", false ] }
    ] },
    { "not": { "equals": [ "@coalesce(triggerBody()?['Estado']?['Value'], '')", "" ] } }
  ]
}
```

**Efecto de una actualización diaria de `Dias_Faltantes` (o de cualquier columna que no sea `Estado`):** se dispara una ejecución, la condición da falso y no se crea registro. [Verificado] con la ejecución real `08584085673870895609894274981CU04` (2026-10-26T18:31:38Z → 18:31:39Z, 0,8 s):
- solo corrieron `Inicializar_varAdjuntos` y `Obtener_cambios_del_proyecto` (`Succeeded`), y `Condicion_cambio_de_Estado` (`Succeeded`, rama falsa);
- todas las acciones internas quedaron `Skipped`.

No identifiqué qué modificación originó esa ejecución [No verificado]. No fue `OPPScreateEncargado`: su ejecución más cercana es de 18:32:14–18:32:16.

Efectos secundarios que hay que tener en cuenta:
- Habrá 1 ejecución corta de `OPPStrazabilidad` por cada proyecto activo y día, y otra por cada escritura adicional que haga el flujo nuevo. Con el diseño propuesto, el flujo nuevo solo escribe `Dias_Faltantes` en OPPSproyectos; el registro de avisos va a otra lista.
- `Modified` y `Editor` del proyecto pasarán a ser los de la cuenta de la conexión del flujo, y se creará una versión nueva cada día (la lista tiene versiones: `"EnableVersioning": true` en `inventario_sitio.json`; `OData__UIVersionString` va de "4.0" a "15.0").
- Hay un riesgo pequeño. Si en el mismo minuto de sondeo un usuario cambia el Estado y después el flujo actualiza `Dias_Faltantes`, el registro de trazabilidad tendrá `"ModificadoPor": "@triggerBody()?['Editor']?['Email']"` = la cuenta del flujo. Se mitiga ejecutando a las 06:00, cuando nadie usa la app.
- **No escribir nunca `Estado`.** Un cambio de Estado crea un registro de trazabilidad, con copia de adjuntos (`Para_cada_archivo`), y cambia los botones de la app.

### 3.5 Otros disparadores (no se ven afectados)
- `OPPSconsolidadoPDF`: `GetOnNewFileItems` sobre la biblioteca `3c81d773-…` (OPPSadjuntosFinales), con la condición `@and(endsWith(toLower(triggerBody()?['{FilenameWithExtension}']), '.html'), or(contains(…, '_Consolidado_'), contains(…, '_Rechazo_')))`.
- `OPPScreateMultiples`: `GetOnUpdatedFileItems` sobre `d0f1b4ee-…` (OPPSrepositorio), con tres condiciones (`{IsFolder}` = false, `AdjuntosPreliminar/Value` = 'Pendiente', `.pdf`).
- Los 10 restantes son manuales (`PowerAppV2` o `Button`).

---

## 4. Datos reales de OPPSproyectos (`elementos.json`, 5 elementos)

Los valores en crudo son de la forma `"Recibido_OPPS": "2026-10-20T05:00:00Z"`: medianoche de Panamá (UTC−5) guardada en UTC, porque las columnas son `Format="DateOnly"`. Los días están calculados con hoy = 2026-10-26.

| ID | No | Recibido_OPPS | Devuelto_OPPS | Fecha_vencimiento | Plazo (venc − recibido) | `Dias_Faltantes` guardado | Días reales hoy | Estado | Seguimiento |
|---|---|---|---|---|---|---|---|---|---|
| 144 | Proyecto 1_Conceptual_20_10_2026_09_19 | 2026-10-20 | — | 2026-10-29 (jue) | 9 | "9" | **3** | En revisión | Entregado al Supervisor en OPPS. |
| 145 | Proyecto 2_Conceptual_20_10_2026_09_20 | 2026-10-20 | 2026-10-26 | 2026-12-11 | **52** | "52" | 46 | Completado | Entregado al Supervisor en OPPS. |
| 146 | Proyecto 3_Final_20_10_2026_09_21 | 2026-10-20 | 2026-10-20 | 2026-11-11 | **22** | "22" | 16 | Completado | Entregado al Supervisor en OPPS. |
| 147 | Plano_Conceptual_26_10_2026_13_42 | 2026-10-26 | — | 2026-12-18 | **53** | "53" | 53 | En revisión | Entregado al Supervisor en OPPS. |
| 148 | Plano Prueba_Conceptual_26_10_2026_13_48 | 2026-10-26 | — | 2027-01-01 (feriado) | **67** | "67" | 67 | En revisión | Entregado al Supervisor en OPPS. |

Inconsistencias:
1. **`Dias_Faltantes` está desactualizado y nunca se recalcula** [Verificado].
   - En los 5 proyectos es igual al plazo del día de creación.
   - El 144 muestra 9 días cuando le quedan 3; vence el jueves 29 y la fecha de "falta una semana" (22/10) ya pasó sin aviso.
   - La trazabilidad lo confirma: el proyecto 145 guarda `DiasFaltantes` = 52 tanto en su registro del 20/10 (ID 49) como en los del 26/10 (IDs 55, 57–60), 6 días después.
2. **Vencimientos a más de 21 días**: 4 de 5 (145: 52, 146: 22, 147: 53, 148: 67). El 147 y el 148 se crearon hoy (13:42 y 13:48), así que la app permite crearlos hoy mismo (solo valida un mínimo de 5 días).
3. **Proyectos completados con días obsoletos** (145: "52", 146: "22"). En la app están ocultos (`Visible: =ThisItem.Estado.Value <> "Completado"`), pero aparecen en la vista "All Items" de SharePoint, que incluye `Dias_Faltantes` (`vistas.json`).
4. **Estado fuera de las opciones en el historial.** Hoy los 5 valores son válidos ("En revisión" ×3, "Completado" ×2). Pero la trazabilidad (IDs 53 y 59) muestra que los proyectos 146 y 145 pasaron por "Pendiente de nueva aprobación posterior a rechazo", que no es opción. El filtro por estado de la app (`Combobox2`, `Items: =Choices(OPPSproyectos.Estado)`) no puede seleccionar ese valor.
5. **Ningún proyecto tiene `Estado` = "Próximo a vencer" ni "Vencido".** Por eso los contadores de la app (sección 5) valen siempre 0.
6. **`Seguimiento` no se mantiene**: vale "Entregado al Supervisor en OPPS." en los 5, incluidos los completados.
7. **Supervisor_OPPS = Encargado_OPPS** (ID 6, est-kreyes) en los 5 proyectos; parecen datos de prueba. El flujo debe eliminar duplicados entre "Para" y "CC".
8. **Calendario**: el 148 vence el 01/01/2027 (feriado) y su aviso de "falta una semana" caería el 25/12/2026. El diseño trabaja con días naturales, como la app (`DateDiff(..., TimeUnit.Days)`).
9. `Recibido_OPPS` coincide con la fecha de `Created` en Panamá en los 5 casos (todos se crearon de día). El problema de la fecha UTC de la sección 6.13 todavía no se ha dado.

---

## 5. scrInicio: cómo calcula "próximas a vencer" y "vencidas"

Archivo `app\pantallas_version_20261026T175905Z\scrInicio.pa.yaml`.

### 5.1 Contadores del pie: `lblEstadoInicio_1.Text` (literal)
```
" | Plantas próximas a vencer: " &
CountRows(
    Filter(
        OPPSproyectos,
        (
            User().Email = 'Supervisor_OPPS: Email'.Value ||
            User().Email in 'Encargado_OPPS: Email'.Value ||
            User().Email = 'Encargado_INI: Email'.Value
        ) &&
        Estado.Value = "Próximo a vencer"
    )
) &" "&" "&" "&" "&" "&
" | Plantas vencidas: " &
CountRows(
    Filter(
        OPPSproyectos,
        (
            User().Email = 'Supervisor_OPPS: Email'.Value ||
            User().Email in 'Encargado_OPPS: Email'.Value ||
            User().Email = 'Encargado_INI: Email'.Value
        ) &&
        Estado.Value = "Vencido"
    )
)
```
Columnas que usa: `Estado`, más las búsquedas proyectadas `'Supervisor_OPPS: Email'`, `'Encargado_OPPS: Email'` y `'Encargado_INI: Email'`. **Depende de que algún flujo escriba "Próximo a vencer" o "Vencido" en `Estado`.** Eso solo lo intentaba `OPPSdiasfaltantes`, y el flujo nuevo no debe hacerlo (sección 3.4).

### 5.2 Tarjeta de cada proyecto (`Gallery2`)

Orden (`Gallery2.Items`, literal):
```
=Sort(
    Filter(
        OPPSproyectos,
        (
            Lower('Encargado_INI: Email'.Value) = Lower(User().Email) ||
            Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) ||
            Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)
        ) &&
        (
            IsBlank(Combobox2.Selected.Value) ||
            Estado.Value = Combobox2.Selected.Value
        ) &&
        Year(Created) =
            If(
                IsBlank(Combobox2_1.Selected.Value),
                Year(Today()),
                Value(Combobox2_1.Selected.Value)
            )
    ),
    Dias_Faltantes,
    SortOrder.Ascending
)
```
`Dias_Faltantes` es texto, así que el orden es alfabético. Con los datos actuales queda "22" < "52" < "53" < "67" < "9": **el proyecto más urgente (144, "9") aparece el último.** Con valores negativos (atrasos), "-10" iría antes que "-3".

Texto y color de días (`Subtitle3_10`, literal):
```
Color: =If(
    Value(Coalesce(ThisItem.Dias_Faltantes, "0")) > 3,
    RGBA(56, 118, 29, 1),
    Value(Coalesce(ThisItem.Dias_Faltantes, "0")) = 3,
    RGBA(191, 144, 0, 1),
    RGBA(184, 0, 0, 1)
)
Text: ="Días faltantes: " & Coalesce(ThisItem.Dias_Faltantes, "—")
Visible: =ThisItem.Estado.Value <> "Completado"
```

Barra (`Progress1_1`, literal): `Max: =10` y `Value: =Min(10, Max(0, Value(Coalesce(ThisItem.Dias_Faltantes, "0"))))`, con los mismos umbrales (>3 verde, =3 amarillo, resto rojo).

Fechas (`Subtitle3_11/12/13`): `Text(ThisItem.Recibido_OPPS, "dd/mm/yyyy")`, `Text(ThisItem.Devuelto_OPPS, "dd/mm/yyyy")` y `Text(ThisItem.Fecha_vencimiento, "dd/mm/yyyy")`.

### 5.3 Qué necesita el flujo nuevo para ser coherente
- La app interpreta `Dias_Faltantes` con `Value(...)`. El flujo debe escribir **un entero como texto** (`"7"`, `"0"`, `"-5"`), sin sufijos.
- El color rojo cubre ≤ 2 días y los negativos (con `Max(0, …)` la barra queda vacía). Escribir valores negativos para los atrasos es compatible con lo que ya hay.
- **Recomendaciones para la app** (no aplicadas; requieren aprobación). Encajan con los cambios de `scrInicio` que ya están previstos (puntos 5 y 6 del BRIEF):
  1. Contadores coherentes con el flujo (próxima a vencer = 0–7 días; vencida = menos de 0). Se basan en `Fecha_vencimiento`, así siguen siendo correctos aunque el flujo no corra un día:
     ```
     " | Plantas próximas a vencer: " &
     CountRows(
         Filter(
             OPPSproyectos,
             (
                 User().Email = 'Supervisor_OPPS: Email'.Value ||
                 User().Email in 'Encargado_OPPS: Email'.Value ||
                 User().Email = 'Encargado_INI: Email'.Value
             ) &&
             Estado.Value <> "Completado" &&
             !IsBlank(Fecha_vencimiento) &&
             Fecha_vencimiento >= Today() &&
             Fecha_vencimiento <= DateAdd(Today(), 7, TimeUnit.Days)
         )
     ) &" "&" "&" "&" "&" "&
     " | Plantas vencidas: " &
     CountRows(
         Filter(
             OPPSproyectos,
             (
                 User().Email = 'Supervisor_OPPS: Email'.Value ||
                 User().Email in 'Encargado_OPPS: Email'.Value ||
                 User().Email = 'Encargado_INI: Email'.Value
             ) &&
             Estado.Value <> "Completado" &&
             !IsBlank(Fecha_vencimiento) &&
             Fecha_vencimiento < Today()
         )
     )
     ```
     Una variante equivalente, si se prefiere la columna del flujo: `Value(Dias_Faltantes) >= 0 && Value(Dias_Faltantes) <= 7` y `Value(Dias_Faltantes) < 0`. En cuanto a delegación, el filtro ya no se delega hoy por el operador `in`, así que no cambia nada.
  2. Ordenar `Gallery2` por `Fecha_vencimiento, SortOrder.Ascending` en lugar de `Dias_Faltantes`. Da el mismo orden que los días faltantes, pero numérico y correcto.
  3. Alinear los umbrales con los avisos: más de 7 verde, de 1 a 7 amarillo, 0 o menos rojo. Barra con `Max: =21` (3 semanas). Texto `If(Value(Dias_Faltantes) < 0, "Vencido hace " & Abs(Value(Dias_Faltantes)) & " días", Value(Dias_Faltantes) = 0, "Vence hoy", "Días faltantes: " & Dias_Faltantes)`.

---

## 6. Diseño del flujo nuevo "OPPSdiasfaltantesDiario"

### 6.1 Decisiones de diseño
| Tema | Decisión | Motivo |
|---|---|---|
| Cálculo | Se recalcula cada día a partir de fechas; nunca se resta 1 al valor guardado | Se corrige solo, es idempotente y tolera días sin ejecución o cambios de `Fecha_vencimiento` |
| Días faltantes | `Fecha_vencimiento − hoy (Panamá)` en días naturales; negativo si está vencido | Es lo mismo que calcula la app al crear (`DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)`) |
| Días transcurridos | `hoy (Panamá) − Recibido_OPPS`; si `Recibido_OPPS` está vacío, se usa `Created` convertido a Panamá | El plazo empieza al recibirse; `Recibido_OPPS` + `Dias_Faltantes` iniciales = `Fecha_vencimiento` en los 5 datos |
| Columnas que escribe | **Solo `Dias_Faltantes`, y solo si cambia** | No dispara registros de trazabilidad ni altera la máquina de estados |
| Proyectos | Todos salvo `Estado = "Completado"` (incluidas las etapas de INI) | Así lo pide el encargo. El flujo antiguo además exigía `Devuelto_OPPS` vacío (ver la pregunta abierta 9.3). |
| Avisos | Semanal (desde `Recibido_OPPS`), "falta una semana" (High) y atraso semanal; **como máximo un correo por proyecto y día** | Lo pidió el usuario |
| Anti-duplicados | Concurrencia 1, más una lista `OPPSavisos` con claves de aviso | Se puede ejecutar varias veces sin reenviar; queda la auditoría de envíos |
| Correo | `[ESI] …`, HTML con el estilo de los correos actuales y el enlace del BRIEF | Lo pidió el usuario |

### 6.2 Disparador
```json
"triggers": {
  "Recurrencia_diaria": {
    "type": "Recurrence",
    "recurrence": {
      "frequency": "Day",
      "interval": 1,
      "timeZone": "SA Pacific Standard Time",
      "startTime": "2026-10-28T06:00:00",
      "schedule": { "hours": [ "6" ], "minutes": [ 0 ] }
    },
    "runtimeConfiguration": { "concurrency": { "runs": 1 } }
  }
}
```
- "SA Pacific Standard Time" es UTC−5 sin horario de verano, igual que Panamá.
- La hora de las 06:00 es una propuesta: deja `Dias_Faltantes` al día antes de la jornada y reduce el choque con cambios de Estado hechos por usuarios (3.4).
- Si se activa el control de simultaneidad en un disparador de Power Automate, luego no se puede desactivar; solo se puede cambiar el número.

### 6.3 Variables y parámetros (inicializar al principio)
| Variable | Tipo | Valor inicial | Uso |
|---|---|---|---|
| `varCorreoAdmin` | string | **pendiente de definir** (buzón o lista del administrador) | Respaldo de destinatarios, resumen de incidencias y modo prueba |
| `varModoPrueba` | boolean | `true` durante las pruebas; `false` en producción | En prueba, todo va solo a `varCorreoAdmin` |
| `varEnviarFinDeSemana` | boolean | `true` (decisión pendiente, 9.5) | Si es `false`, sábado y domingo no se envía; el lunes se envía lo pendiente gracias a las claves |
| `varAvisoVenceHoy` | boolean | `false` (no pedido; opcional) | Aviso adicional el día del vencimiento |
| `varImportanciaAtraso` | string | `"Normal"` (decisión pendiente, 9.4) | Importancia de los atrasos |
| `varIncidencias` | array | `[]` | Proyectos sin fecha, sin destinatarios o con fallos de envío |

Composes globales:
- `Hoy_Panama`: `@convertTimeZone(utcNow(), 'UTC', 'SA Pacific Standard Time', 'yyyy-MM-dd')`
- `Enlace_app`: `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&sourcetime=1793037381608`

### 6.4 Lecturas iniciales (una vez por ejecución)
1. `Obtener_encargados`: `GetItems` sobre OPPSencargados, `"table": "61031f68-c626-41e3-8141-6981e945fa30"`, `"$top": 5000`. Así no hacen falta 3 `GetItem` por proyecto, y se evita que un `GetItem` falle con id vacío, por ejemplo cuando no hay especialista.
2. `Obtener_avisos_enviados`: `GetItems` sobre la lista nueva `OPPSavisos` (6.11) con `$filter` = `FechaAviso ge '@{addDays(outputs('Hoy_Panama'), -30, 'yyyy-MM-dd')}'` y `"$top": 5000`.
   - `Select_claves`: `from` = `@outputs('Obtener_avisos_enviados')?['body/value']`, `select` = `@item()?['Title']`.
   - `Texto_claves` (Compose): `@concat(';', join(body('Select_claves'), ';'), ';')`.
   - Basta con 30 días porque solo se consulta la clave de la semana actual y la de "falta una semana", que solo vale mientras faltan entre 1 y 7 días.
3. `Obtener_proyectos`: `GetItems` sobre `"table": "be121953-9e1f-452d-b92a-fb760c3d72aa"` con `"$top": 5000` y `"runtimeConfiguration": { "paginationPolicy": { "minimumItemCount": 100000 } }`.
4. `Filtrar_no_completados` (Filter array):
   - `"from": "@outputs('Obtener_proyectos')?['body/value']"`
   - `"where": "@not(equals(coalesce(item()?['Estado']?['Value'], ''), 'Completado'))"`
   - No se usa `$filter=Estado ne 'Completado'` porque no está verificado cómo trata SharePoint los Estado vacíos con `ne` [No verificado]. Con este volumen, filtrar en el flujo no cuesta nada.

### 6.5 Bucle por proyecto y cálculos
Bucle `Para_cada_proyecto`: `"foreach": "@body('Filtrar_no_completados')"`, `"runtimeConfiguration": { "concurrency": { "repetitions": 1 } }` (secuencial, igual que `Para_cada_archivo` en `OPPStrazabilidad`). En lo que sigue, `P` = `items('Para_cada_proyecto')`.

| Compose | Expresión |
|---|---|
| `Estado` | `@coalesce(items('Para_cada_proyecto')?['Estado']?['Value'], '')` |
| `Nombre` | `@first(split(coalesce(items('Para_cada_proyecto')?['No'], ''), '_'))` (el mismo criterio que los correos actuales) |
| `Vencimiento` | `@take(coalesce(items('Para_cada_proyecto')?['Fecha_vencimiento'], ''), 10)` |
| `Recibido` | `@take(coalesce(items('Para_cada_proyecto')?['Recibido_OPPS'], convertTimeZone(items('Para_cada_proyecto')?['Created'], 'UTC', 'SA Pacific Standard Time', 'yyyy-MM-dd')), 10)` |

Por qué se usa `take(…, 10)` y no `convertTimeZone`:
- No está verificado si el conector devuelve las columnas de solo fecha como `"2026-10-29"` o como `"2026-10-29T05:00:00Z"` (este segundo formato es el del respaldo REST) [No verificado].
- Con UTC−5, la medianoche local cae el mismo día en UTC, así que los 10 primeros caracteres dan la fecha correcta en los dos formatos.
- `convertTimeZone` restaría un día si el valor llega como fecha sin hora.
- En la primera ejecución de prueba conviene comprobar en el historial qué formato llega.

Condición `Tiene_vencimiento`: `@not(empty(outputs('Vencimiento')))`.
- **No** → `Anexar_incidencia_sin_vencimiento` (Append a `varIncidencias`: `{"ID": P.ID, "No": P.No, "Motivo": "Sin Fecha_vencimiento: no se actualizó Dias_Faltantes ni se enviaron avisos"}`). No se escribe nada.
- **Sí** → continúa con los cálculos:

| Compose | Expresión |
|---|---|
| `Dias` (entero) | `@div(sub(ticks(concat(outputs('Vencimiento'), 'T00:00:00Z')), ticks(concat(outputs('Hoy_Panama'), 'T00:00:00Z'))), 864000000000)` |
| `Transcurridos` (entero) | `@div(sub(ticks(concat(outputs('Hoy_Panama'), 'T00:00:00Z')), ticks(concat(outputs('Recibido'), 'T00:00:00Z'))), 864000000000)` |
| `Semana` (entero) | `@if(greater(outputs('Transcurridos'), 0), div(outputs('Transcurridos'), 7), 0)` |

### 6.6 Actualización de columnas (solo si cambian)
- Condición `Dias_cambio`: `@not(equals(coalesce(items('Para_cada_proyecto')?['Dias_Faltantes'], ''), string(outputs('Dias'))))`.
- Si se cumple, `Actualizar_Dias_Faltantes`:
  ```json
  "type": "OpenApiConnection",
  "inputs": {
    "parameters": {
      "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
      "table": "be121953-9e1f-452d-b92a-fb760c3d72aa",
      "id": "@items('Para_cada_proyecto')?['ID']",
      "item/Dias_Faltantes": "@{outputs('Dias')}"
    },
    "host": { "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
              "connectionName": "shared_sharepointonline", "operationId": "PatchItem" },
    "authentication": "@parameters('$authentication')"
  }
  ```
- Si la actualización falla, se anexa una incidencia (con `runAfter` en `Failed` y `TimedOut`) y el bucle sigue.
- **No se escriben** `Estado`, `Seguimiento`, `Fecha_vencimiento`, `Recibido_OPPS` ni `Devuelto_OPPS`.
- La actualización va **antes** del correo, para que el correo y la app muestren el mismo valor.
- No se aplica tope de 21 días: se escribe el valor real (ver 6.13 y la pregunta 9.2).

### 6.7 Reglas de aviso

Cada regla tiene su clave única: `S{n}` por semana transcurrida (ancla `Recibido_OPPS`) y `F7@{vencimiento}` para "falta una semana" (va ligada a la fecha de vencimiento, así una prórroga genera un aviso nuevo).

Compose `Reglas` (objeto):
```json
{
  "esSemana": "@and(greaterOrEquals(outputs('Semana'), 1), not(contains(outputs('Texto_claves'), concat(';', string(items('Para_cada_proyecto')?['ID']), '|S', string(outputs('Semana')), ';'))))",
  "esFaltaSemana": "@and(greaterOrEquals(outputs('Dias'), 1), lessOrEquals(outputs('Dias'), 7), not(contains(outputs('Texto_claves'), concat(';', string(items('Para_cada_proyecto')?['ID']), '|F7@', outputs('Vencimiento'), ';'))))",
  "esVenceHoy": "@and(variables('varAvisoVenceHoy'), equals(outputs('Dias'), 0), not(contains(outputs('Texto_claves'), concat(';', string(items('Para_cada_proyecto')?['ID']), '|V0@', outputs('Vencimiento'), ';'))))"
}
```

Compose `Tipo_aviso`. El orden de prioridad es: falta una semana, luego atraso o semana, luego vence hoy, y si no aplica ninguno, NINGUNO.
```
@if(outputs('Reglas')?['esFaltaSemana'], 'FALTA_SEMANA',
  if(outputs('Reglas')?['esSemana'], if(less(outputs('Dias'), 0), 'ATRASO', 'SEMANA'),
    if(outputs('Reglas')?['esVenceHoy'], 'VENCE_HOY', 'NINGUNO')))
```

Compose `Claves_a_registrar` (array): se registran **todas** las reglas cumplidas, aunque solo se envíe un correo. Por ejemplo, si coinciden "falta una semana" y la semana 2, se registran `F7@…` y `S2`, y al día siguiente no se reenvía S2.
```
@union(
  if(outputs('Reglas')?['esSemana'], createArray(concat(string(items('Para_cada_proyecto')?['ID']), '|S', string(outputs('Semana')))), json('[]')),
  if(outputs('Reglas')?['esFaltaSemana'], createArray(concat(string(items('Para_cada_proyecto')?['ID']), '|F7@', outputs('Vencimiento'))), json('[]')),
  if(equals(outputs('Tipo_aviso'), 'VENCE_HOY'), createArray(concat(string(items('Para_cada_proyecto')?['ID']), '|V0@', outputs('Vencimiento'))), json('[]'))
)
```

Condición `Hay_aviso`:
```
@and(not(equals(outputs('Tipo_aviso'), 'NINGUNO')), or(variables('varEnviarFinDeSemana'), not(contains(createArray(0, 6), dayOfWeek(outputs('Hoy_Panama'))))))
```

Resumen de las reglas:
| Tipo | Cuándo | Importancia | Contenido |
|---|---|---|---|
| SEMANA | Se completa la semana N desde `Recibido_OPPS` (N ≥ 1) y aún no se avisó S{N}; días ≥ 0 | Normal | "Ha transcurrido 1 semana" o "Han transcurrido N semanas"; "restan X días" o "vence hoy" |
| FALTA_SEMANA | Faltan entre 1 y 7 días y aún no se avisó para esta fecha de vencimiento | **High** | "Falta una semana" (si faltan 7) o "Faltan X días" (si se envía con retraso o el plazo empezó con menos de 7) |
| ATRASO | Se completa la semana N y el proyecto está vencido (días < 0) | `varImportanciaAtraso` (Normal por defecto) | "Vencida hace X días"; se repite cada semana hasta que pase a Completado |
| VENCE_HOY (opcional) | Días = 0 | High | "El plazo vence hoy" |

Con la regla de 21 días como máximo, un proyecto de 21 días recibido el lunes 26/10 seguiría este calendario (simulado):
- 02/11: S1, faltan 14 días.
- 09/11: FALTA_SEMANA (High), que incluye S2.
- 16/11: S3, vence hoy.
- 23/11: atraso de 7 días.
- 30/11: atraso de 14 días.
- Y así cada semana.

### 6.8 Destinatarios por estado
Personas, mediante tres Filter array sobre `@outputs('Obtener_encargados')?['body/value']`:
- `Filtrar_supervisor`: `"where": "@equals(item()?['ID'], items('Para_cada_proyecto')?['Supervisor_OPPS']?['Id'])"`
- `Filtrar_especialista`: `"where": "@equals(item()?['ID'], items('Para_cada_proyecto')?['Encargado_OPPS']?['Id'])"`
- `Filtrar_ini`: `"where": "@equals(item()?['ID'], items('Para_cada_proyecto')?['Encargado_INI']?['Id'])"`

La ruta `?['Supervisor_OPPS']?['Id']` es la misma que usa `OPPSconsolidadoPDF` (`body/Supervisor_OPPS/Id`).

Compose `Personas` (los correos en minúsculas, igual que `App.OnStart` con `Lower(User().Email)`):
```json
{
  "supEmail":  "@toLower(coalesce(first(body('Filtrar_supervisor'))?['Encargado']?['Email'], first(body('Filtrar_supervisor'))?['Email'], items('Para_cada_proyecto')?['Supervisor_OPPS_x003a__x0020_Ema']?['Value'], ''))",
  "supNombre": "@coalesce(first(body('Filtrar_supervisor'))?['Encargado']?['DisplayName'], first(body('Filtrar_supervisor'))?['Email'], 'No asignado')",
  "espEmail":  "@toLower(coalesce(first(body('Filtrar_especialista'))?['Encargado']?['Email'], first(body('Filtrar_especialista'))?['Email'], items('Para_cada_proyecto')?['Encargado_OPPS_x003a__x0020_Emai']?['Value'], ''))",
  "espNombre": "@coalesce(first(body('Filtrar_especialista'))?['Encargado']?['DisplayName'], first(body('Filtrar_especialista'))?['Email'], 'No asignado')",
  "iniEmail":  "@toLower(coalesce(first(body('Filtrar_ini'))?['Encargado']?['Email'], first(body('Filtrar_ini'))?['Email'], items('Para_cada_proyecto')?['Encargado_INI_x003a__x0020_Email']?['Value'], ''))",
  "iniNombre": "@coalesce(first(body('Filtrar_ini'))?['Encargado']?['DisplayName'], first(body('Filtrar_ini'))?['Email'], 'No asignado')"
}
```
Los nombres internos de las búsquedas proyectadas (`Supervisor_OPPS_x003a__x0020_Ema`, `Encargado_OPPS_x003a__x0020_Emai` y `Encargado_INI_x003a__x0020_Email`) se verificaron en `esquema_campos.json`. Que el conector devuelva su `?['Value']` así está [No verificado]: es solo el tercer respaldo.

Compose `Rol`:
```
@if(equals(outputs('Estado'), 'Pendiente por asignar especialista'), 'SUP',
  if(or(equals(outputs('Estado'), 'En revisión'), equals(outputs('Estado'), 'Comentarios rechazados')), 'ESP',
    if(or(equals(outputs('Estado'), 'Pendiente aprobación'), contains(outputs('Estado'), 'aprobación posterior a rechazo')), 'INI', 'TODOS')))
```
El `contains` cubre las tres variantes del estado posterior a un rechazo que reconoce la app.

| Estado | Para (responsable de la siguiente acción) | CC |
|---|---|---|
| Pendiente por asignar especialista | Supervisor_OPPS | Encargado_INI (y Encargado_OPPS si existiera) |
| En revisión | Encargado_OPPS; si falta, Supervisor_OPPS | Supervisor_OPPS y Encargado_INI |
| Comentarios rechazados | Encargado_OPPS; si falta, Supervisor_OPPS | Supervisor_OPPS y Encargado_INI |
| Pendiente aprobación y las 3 variantes "…aprobación posterior a rechazo" | Encargado_INI; si falta, Supervisor_OPPS | Supervisor_OPPS y Encargado_OPPS |
| Cualquier otro valor (vacío, "Vencido", "Próximo a vencer"…) | Los tres asignados | — |
| Nadie con correo | `varCorreoAdmin`, más una incidencia | — |

Expresiones de los destinatarios:
- `Para_candidatos` (Compose):
  ```
  @if(equals(outputs('Rol'), 'SUP'), createArray(outputs('Personas')?['supEmail']),
    if(equals(outputs('Rol'), 'ESP'), createArray(if(empty(outputs('Personas')?['espEmail']), outputs('Personas')?['supEmail'], outputs('Personas')?['espEmail'])),
      if(equals(outputs('Rol'), 'INI'), createArray(if(empty(outputs('Personas')?['iniEmail']), outputs('Personas')?['supEmail'], outputs('Personas')?['iniEmail'])),
        createArray(outputs('Personas')?['supEmail'], outputs('Personas')?['espEmail'], outputs('Personas')?['iniEmail']))))
  ```
- `Filtrar_para` (Filter array): `from` = `@outputs('Para_candidatos')`, `where` = `@not(empty(item()))`.
- `Filtrar_cc` (Filter array): `from` = `@createArray(outputs('Personas')?['supEmail'], outputs('Personas')?['espEmail'], outputs('Personas')?['iniEmail'])`, `where` = `@and(not(empty(item())), not(contains(body('Filtrar_para'), item())))`.
- `Destinatarios` (Compose):
  ```json
  {
    "para": "@if(variables('varModoPrueba'), variables('varCorreoAdmin'), if(empty(body('Filtrar_para')), variables('varCorreoAdmin'), join(union(body('Filtrar_para'), body('Filtrar_para')), ';')))",
    "cc":   "@if(variables('varModoPrueba'), '', join(union(body('Filtrar_cc'), body('Filtrar_cc')), ';'))"
  }
  ```

`union(x, x)` elimina duplicados, igual que en los flujos actuales. Hace falta, por ejemplo, porque hoy Supervisor y Especialista son la misma persona (ID 6).

Compose `Accion_requerida` (usa los textos de los botones de la app):
```
@if(equals(outputs('Rol'), 'SUP'), concat('El Supervisor OPP-S (', outputs('Personas')?['supNombre'], ') debe asignar el especialista encargado de la revisión mediante la opción «Asignar especialista».'),
  if(equals(outputs('Rol'), 'ESP'),
    if(empty(outputs('Personas')?['espEmail']), concat('El proyecto no tiene Especialista OPP-S asignado; el Supervisor OPP-S (', outputs('Personas')?['supNombre'], ') debe asignarlo.'),
      if(equals(outputs('Estado'), 'Comentarios rechazados'), concat('El Especialista OPP-S (', outputs('Personas')?['espNombre'], ') debe corregir los comentarios rechazados («Corregir rechazados») y seleccionar «Reenviar a aprobación».'),
        concat('El Especialista OPP-S (', outputs('Personas')?['espNombre'], ') debe completar la revisión y seleccionar «Finalizar revisión».'))),
    if(equals(outputs('Rol'), 'INI'), concat('El Ingeniero Encargado (INI) (', outputs('Personas')?['iniNombre'], ') debe evaluar los comentarios realizados mediante la opción «Aprobar / rechazar».'),
      concat('Revise el estado del proyecto en la aplicación (estado registrado: «', outputs('Estado'), '»).'))))
```

### 6.9 Asunto, mensaje e importancia
Compose `Textos_aviso`. Contiene un objeto por tipo; se elige con `outputs('Textos_aviso')?[outputs('Tipo_aviso')]`. Todos los asuntos empiezan por **`[ESI]`**.
```json
{
  "SEMANA": {
    "asunto": "[ESI] Recordatorio semanal - Planta Arquitectónica - @{outputs('Nombre')} - @{if(equals(outputs('Semana'), 1), '1 semana transcurrida', concat(string(outputs('Semana')), ' semanas transcurridas'))}",
    "mensaje": "Se le recuerda que @{if(equals(outputs('Semana'), 1), 'ha transcurrido <strong>1 semana</strong>', concat('han transcurrido <strong>', string(outputs('Semana')), ' semanas</strong>'))} desde la recepción por parte de OPP-S de la planta arquitectónica <strong>@{outputs('Nombre')}</strong>. @{if(equals(outputs('Dias'), 0), 'El plazo de revisión <strong>vence hoy</strong>.', concat('Restan <strong>', string(outputs('Dias')), ' día(s)</strong> para su fecha de vencimiento (', formatDateTime(outputs('Vencimiento'), 'dd/MM/yyyy'), ').'))}",
    "importancia": "Normal"
  },
  "FALTA_SEMANA": {
    "asunto": "[ESI] Aviso: @{if(equals(outputs('Dias'), 7), 'falta una semana', concat('faltan ', string(outputs('Dias')), ' días'))} para el vencimiento - Planta Arquitectónica - @{outputs('Nombre')}",
    "mensaje": "Se informa que <strong>@{if(equals(outputs('Dias'), 7), 'falta una semana', concat('faltan ', string(outputs('Dias')), ' días'))}</strong> para la fecha de vencimiento (<strong>@{formatDateTime(outputs('Vencimiento'), 'dd/MM/yyyy')}</strong>) de la planta arquitectónica <strong>@{outputs('Nombre')}</strong>. Se solicita priorizar la acción pendiente para cumplir con el plazo establecido.",
    "importancia": "High"
  },
  "ATRASO": {
    "asunto": "[ESI] Atraso: Planta Arquitectónica vencida hace @{sub(0, outputs('Dias'))} día(s) - @{outputs('Nombre')}",
    "mensaje": "Se informa que la planta arquitectónica <strong>@{outputs('Nombre')}</strong> se encuentra <strong>vencida desde hace @{sub(0, outputs('Dias'))} día(s)</strong> (fecha de vencimiento: @{formatDateTime(outputs('Vencimiento'), 'dd/MM/yyyy')}). Han transcurrido @{outputs('Semana')} semanas desde su recepción por parte de OPP-S. Se solicita atender con prioridad la acción pendiente.",
    "importancia": "@{variables('varImportanciaAtraso')}"
  },
  "VENCE_HOY": {
    "asunto": "[ESI] Aviso: el plazo vence hoy - Planta Arquitectónica - @{outputs('Nombre')}",
    "mensaje": "Se informa que el plazo de revisión de la planta arquitectónica <strong>@{outputs('Nombre')}</strong> <strong>vence hoy</strong> (@{formatDateTime(outputs('Vencimiento'), 'dd/MM/yyyy')}).",
    "importancia": "High"
  },
  "NINGUNO": { "asunto": "", "mensaje": "", "importancia": "Normal" }
}
```
En modo prueba se puede anteponer "[PRUEBA] " después de "[ESI] ".

### 6.10 Cuerpo HTML (Compose `Cuerpo_HTML`)
Mismo estilo que los correos actuales: saludo "Estimados,"; dos tablas con encabezado `#003e6b`; celda de estado `color:#005a9e`; enlace "Acceder a la aplicación OPPS"; firma "Sistema de Gestión OPPS / Canal de Panamá". Se corrige el error `#d9cd9d9` que tienen los correos actuales. El enlace es el del BRIEF, con `&amp;` porque va dentro de HTML.
```html
<p>Estimados,</p>

<p>
@{outputs('Textos_aviso')?[outputs('Tipo_aviso')]?['mensaje']}
</p>

<table style="width:100%;border-collapse:collapse;margin-top:15px;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">Información General</th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">Detalle</th>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Nombre de la Planta Arquitectónica</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Nombre')}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Identificador del registro</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{items('Para_cada_proyecto')?['No']}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Descripción</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{items('Para_cada_proyecto')?['Descripcion']}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Tipo de Revisión</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{items('Para_cada_proyecto')?['ConceptualFinal']?['Value']}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Estado Actual</td>
        <td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:#005a9e;">@{outputs('Estado')}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Fecha de Recepción (OPP-S)</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{formatDateTime(outputs('Recibido'), 'dd/MM/yyyy')}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Fecha de Vencimiento</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{formatDateTime(outputs('Vencimiento'), 'dd/MM/yyyy')}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Días Transcurridos</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Transcurridos')}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Días Restantes</td>
        <td style="padding:10px;border:1px solid #d9d9d9; font-weight:bold; color:@{if(less(outputs('Dias'), 0), '#c00000', if(lessOrEquals(outputs('Dias'), 7), '#bf9000', '#005a9e'))};">@{if(less(outputs('Dias'), 0), concat('Vencido hace ', string(sub(0, outputs('Dias'))), ' día(s)'), if(equals(outputs('Dias'), 0), 'Vence hoy', string(outputs('Dias'))))}</td>
    </tr>
</tbody></table>

<br>

<table style="width:100%;border-collapse:collapse;">
    <tbody><tr>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">Responsable</th>
        <th style="background-color:#003e6b;color:#ffffff;padding:10px;border:1px solid #d9d9d9;text-align:left;">Asignación</th>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Supervisor OPP-S</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Personas')?['supNombre']}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Especialista OPP-S</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Personas')?['espNombre']}</td>
    </tr>
    <tr>
        <td style="padding:10px;border:1px solid #d9d9d9;">Ingeniero Encargado (INI)</td>
        <td style="padding:10px;border:1px solid #d9d9d9;">@{outputs('Personas')?['iniNombre']}</td>
    </tr>
</tbody></table>

<br>

<p>
<strong>Acción requerida:</strong> @{outputs('Accion_requerida')}
</p>

<p>
Se solicita a los responsables asignados dar seguimiento oportuno a las actividades requeridas conforme a los procedimientos establecidos mediante el siguiente link directo a la aplicación OPPS: <a href="https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1793037381608" style="color:#003e6b; font-weight:bold;">Acceder a la aplicación OPPS</a>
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
Si el análisis A cambia el formato del enlace (por ejemplo, a un botón HTML compatible con Outlook), conviene usar aquí la misma pieza para que todos los correos sean iguales.

Acción `Enviar_aviso` (`SendEmailV2`, la misma conexión Office 365 que los flujos actuales):
```json
"parameters": {
  "emailMessage/To": "@outputs('Destinatarios')?['para']",
  "emailMessage/Cc": "@outputs('Destinatarios')?['cc']",
  "emailMessage/Subject": "@outputs('Textos_aviso')?[outputs('Tipo_aviso')]?['asunto']",
  "emailMessage/Body": "@outputs('Cuerpo_HTML')",
  "emailMessage/Importance": "@outputs('Textos_aviso')?[outputs('Tipo_aviso')]?['importancia']"
},
"host": { "apiId": "/providers/Microsoft.PowerApps/apis/shared_office365", "connectionName": "shared_office365", "operationId": "SendEmailV2" }
```
Que el conector acepte un CC vacío (`''`) es [No verificado]; hay que comprobarlo en la prueba. Si da error, solo se enviaría el parámetro cuando haya CC (con dos ramas).

### 6.11 Cómo evitar duplicados

#### 6.11.1 Mecanismos (opción recomendada)
1. **Concurrencia 1 en el disparador** (6.2): no puede haber dos ejecuciones a la vez, tampoco una manual junto a la programada.
2. **Bucle secuencial** (`repetitions: 1`).
3. **Registro de avisos con clave única** en la lista nueva `OPPSavisos`:
   - Antes de enviar se comprueba la clave en `Texto_claves` (6.4).
   - Después de enviar con éxito se registra: `Registrar_avisos` = Apply to each sobre `@outputs('Claves_a_registrar')` con `runAfter` en `Enviar_aviso: Succeeded`, que crea un elemento en `OPPSavisos`.
   - Una segunda ejecución el mismo día (o un reenvío desde el historial) encuentra la clave y no envía.
   - Si el envío falla, la clave no se registra y el aviso se reintenta en la siguiente ejecución.
4. **`Dias_Faltantes` solo se escribe si cambia** (6.6): una segunda ejecución el mismo día no modifica OPPSproyectos.

#### 6.11.2 Lista nueva `OPPSavisos` (propuesta; requiere aprobación y crearla por CSV, como las demás)
| Columna | Tipo | Ejemplo |
|---|---|---|
| Title (clave) | Texto, valores únicos e indexada (opcional pero recomendable) | `144|S1`, `144|F7@2026-10-29` |
| ProyectoID | Número | 144 |
| No | Texto | Proyecto 1_Conceptual_20_10_2026_09_19 |
| Tipo | Texto | FALTA_SEMANA |
| Semana | Número | 1 |
| DiasFaltantes | Número | 2 |
| FechaAviso | Fecha (solo fecha) | 2026-10-27 |
| Para / CC | Texto | est-kreyes@pancanal.com / caejaen@pancanal.com |
| Asunto | Texto | [ESI] Aviso: faltan 2 días para el vencimiento - … |
| Importancia | Texto | High |

En `Create item` se puede usar el nombre `"table": "OPPSavisos"` (los flujos actuales ya lo hacen con `"table": "OPP-S trazabilidad"`), pero es mejor poner el GUID una vez creada la lista. Ventajas frente a una columna nueva en OPPSproyectos:
- no se toca el esquema que usa la app;
- no hay escrituras extra en OPPSproyectos, así que no hay más ejecuciones de `OPPStrazabilidad` ni versiones nuevas;
- queda un historial consultable de qué aviso se envió, a quién y cuándo.

#### 6.11.3 Alternativa sin cambios de esquema (si no se quiere crear la lista)
- Reglas exactas por día:
  - `esSemana` = `@and(greater(outputs('Transcurridos'), 0), equals(mod(outputs('Transcurridos'), 7), 0))`
  - `esFaltaSemana` = `@equals(outputs('Dias'), 7)`
- Solo se envía si `Dias_Faltantes` cambió en esta ejecución: `@not(equals(coalesce(items('Para_cada_proyecto')?['Dias_Faltantes'], ''), string(outputs('Dias'))))`. Y se actualiza **antes** de enviar.
- Una segunda ejecución el mismo día ve el valor ya escrito y no envía.
- Limitaciones:
  - si el flujo no corre el día exacto, ese aviso se pierde;
  - si el correo falla, no se reintenta;
  - los proyectos de menos de 7 días o ya pasados de esa fecha no reciben nunca "falta una semana" (hoy, el 144);
  - la opción de no enviar en fin de semana pierde los avisos de esos días.

### 6.12 Errores, incidencias y modo prueba
- `Actualizar_Dias_Faltantes` y `Enviar_aviso` tienen una rama con `runAfter` en `Failed` y `TimedOut` que anexa a `varIncidencias` el objeto `{"ID": …, "No": …, "Motivo": "…", "Error": "@{actions('Enviar_aviso')?['error']?['message']}"}` y deja seguir el bucle.
- Después del bucle (`runAfter` en `Para_cada_proyecto: ["Succeeded","Failed"]`), si `@greater(length(variables('varIncidencias')), 0)`:
  - se envía a `varCorreoAdmin` un resumen `[ESI] Incidencias del recordatorio diario OPP-S - @{outputs('Hoy_Panama')}` con una tabla (acción "Crear tabla HTML");
  - si alguna incidencia fue un fallo de envío, `Terminate` con estado `Failed` para que se vea en el historial.
- **Modo prueba** (`varModoPrueba = true`): todo va solo a `varCorreoAdmin`. Hay que tener en cuenta que en prueba **sí se registran claves** en `OPPSavisos`; antes de pasar a producción hay que vaciar la lista (o usar una lista de prueba).
- Antes de activar en producción: ejecutar una vez y revisar en el historial el formato de `Fecha_vencimiento` y `Recibido_OPPS` (6.5) y los destinatarios calculados.

### 6.13 Casos borde
| Caso | Comportamiento propuesto |
|---|---|
| Sin `Fecha_vencimiento` | No se escribe `Dias_Faltantes` ni se envía aviso; se anota una incidencia para el administrador. Hoy hay 0 casos y la app obliga a elegir fecha (`IsBlank(DatePicker1.SelectedDate)` → error). |
| Sin `Recibido_OPPS` | Se usa la fecha de `Created` convertida a Panamá. |
| `Recibido_OPPS` un día adelantado | `OPPScreateFolderProy` usa `utcNow()` sin restar 5 h: si se crea entre las 19:00 y las 23:59 de Panamá, queda con fecha del día siguiente. Transcurridos = −1, así que semana 0 y no pasa nada; el ancla semanal se desplaza 1 día. Corrección recomendada en el flujo: `formatDateTime(addHours(utcNow(), -5), 'yyyy-MM-dd')`. |
| Sin Encargado_OPPS, en "Pendiente por asignar especialista" | Es lo normal: avisa al Supervisor, y la tabla muestra "No asignado". |
| Sin Encargado_OPPS, en "En revisión" o "Comentarios rechazados" | Para = Supervisor; la acción requerida dice que hay que asignar especialista. |
| Sin Encargado_INI, en estado de aprobación | Para = Supervisor; CC = Especialista. |
| Sin Supervisor ni nadie con correo | Para = `varCorreoAdmin`, más una incidencia. Hoy no hay filas con `Seccion = Admin` en OPPSencargados que sirvan de respaldo. |
| Vencido hace semanas | `Dias_Faltantes` negativo (por ejemplo "-19"). Un correo ATRASO por semana completada desde `Recibido_OPPS` hasta que pase a Completado. **Al desplegar no hay avalancha**: solo se mira la clave de la semana actual, así que se envía un correo como máximo. |
| Plazo de menos de 7 días al crear (5 o 6, el mínimo de la app) | En la primera ejecución envía "Faltan X días" (High). Es la regla de 1 a 7 días con recuperación. |
| Plazo de más de 21 días (proyectos de antes) | Se procesa con su fecha real: hay recordatorios semanales antes de "falta una semana". **No se recorta a 21** para no falsear la fecha formal (pregunta 9.2). Hay que evitar nuevos casos en la app; el análisis D en curso (`D_srcCrear_propuesto.pa.yaml`) ya propone validar entre 5 y 21 días. |
| `Fecha_vencimiento` cambiada (prórroga) | Los días se recalculan solos. La clave `F7@{fecha}` es nueva, así que habrá otro "falta una semana" para la nueva fecha. |
| Estado fuera de las opciones o vacío | Para = los tres asignados, más una incidencia. El valor real "Pendiente de nueva aprobación posterior a rechazo" se trata como estado de INI. |
| Proyecto completado | Se excluye. `Dias_Faltantes` queda con el último valor (la app lo oculta). |
| Cambio de Estado el mismo día que un recordatorio | Llegan los dos correos (el del cambio de estado y el recordatorio). Mejora opcional: no enviar SEMANA si hubo un registro en "OPP-S trazabilidad" en las últimas 24 h. |
| Fin de semana o feriado | Se cuentan días naturales, como la app. Con `varEnviarFinDeSemana = false`, el lunes se envían las claves pendientes. Los feriados no se contemplan (pregunta 9.5). |
| Dos ejecuciones el mismo día, o reenvío | Sin duplicados (6.11). |
| `Dias_Faltantes` editado a mano con texto | Se sobrescribe con el valor calculado. |

### 6.14 Simulación con los datos reales (primera ejecución el 27/10/2026 a las 06:00)
| ID | Días | Transcurridos | Semana | `Dias_Faltantes` | Aviso | Para / CC |
|---|---|---|---|---|---|---|
| 144 (En revisión) | 2 | 7 | 1 | "9" → "2" | **FALTA_SEMANA** ("faltan 2 días", High); registra `144|S1` y `144|F7@2026-10-29` | Para: est-kreyes (especialista). CC: caejaen (INI). El Supervisor (también est-kreyes) se elimina por duplicado. |
| 147 (En revisión) | 52 | 1 | 0 | "53" → "52" | ninguno | — |
| 148 (En revisión) | 66 | 1 | 0 | "67" → "66" | ninguno | — |
| 145 y 146 | — | — | — | sin cambios | excluidos (Completado) | — |

Siguientes avisos simulados:
- **144**: ATRASO el 03/11 (vencido hace 5 días), el 10/11 (12 días), el 17/11 (19 días)…
- **147**: SEMANA cada lunes desde el 02/11 (46 días restantes); FALTA_SEMANA el viernes 11/12; SEMANA el 14/12 (faltan 4); ATRASO desde el 21/12.
- **148**: SEMANA cada lunes desde el 02/11; FALTA_SEMANA el **25/12** (feriado); ATRASO desde el 04/01/2027.

---

## 7. Efectos secundarios y cómo se mitigan
| Efecto | Mitigación |
|---|---|
| 1 ejecución corta de `OPPStrazabilidad` por cada proyecto activo y día (verificado que no crea registro) | Se acepta. No se recomienda añadirle una condición de disparador por `Editor`: si coinciden en el mismo minuto un cambio de Estado de un usuario y la actualización del flujo, se perdería el registro de trazabilidad. |
| Versiones nuevas y `Modified`/`Editor` diarios en OPPSproyectos | Solo se escribe si el valor cambia, y a las 06:00. No pude ver el límite de versiones de la lista en el respaldo [No verificado]. |
| `ModificadoPor` incorrecto en la trazabilidad si coincide con un cambio de Estado en el mismo sondeo | Ejecutar a las 06:00. |
| Correos de `OPPScreateEncargado` y `OPPSfinalizarRevisión` que muestran `Dias_Faltantes` ("Días Restantes") | Ahora mostrarán el valor real, que puede ser negativo. Conviene ajustar ese texto al cambiar esos correos (punto 2 del BRIEF). |
| Los contadores de la app seguirán en 0 | Aplicar 5.3.1. |
| El flujo antiguo podría ejecutarse a mano | Apagar `OPPSdiasfaltantes` (requiere aprobación). |

---

## 8. Cambios complementarios recomendados (ninguno aplicado)
1. **App, `srcCrear`**:
   - limitar el plazo a entre 5 y 21 días (lo propone ya el análisis D);
   - enviar la fecha con formato fijo, `Text(DatePicker1.SelectedDate, "yyyy-mm-dd")`. Hoy `Text(DatePicker1.SelectedDate)` depende del idioma del usuario. Con los datos actuales funcionó; que funcione con otros idiomas está [No verificado].
2. **`OPPScreateFolderProy`**: `Recibido_OPPS` con hora de Panamá (6.13).
3. **`OPPSfinalizarRevisión`**: escribir la opción exacta "Pendiente de aprobación posterior a rechazo" (o añadir la variante como opción). Así se puede filtrar en `Combobox2` y la columna queda limpia. El flujo nuevo funciona con cualquiera de las dos.
4. **App, `scrInicio`**: contadores, orden y umbrales (5.3).
5. **Datos existentes**: decidir si se corrigen a mano los vencimientos de más de 21 días (147 y 148 siguen activos).
6. **Enlaces a la app antigua `8d040485…`** en `OPPScreateEncargado` y `OPPSfinalizarRevisión` (rama No), y el HTML roto de esta última: se tratan en el análisis A.

---

## 9. No verificado y preguntas abiertas
1. **`varCorreoAdmin`**: ¿quién recibe las incidencias y hace de respaldo? En OPPSencargados no hay ninguna fila con `Seccion = Admin`.
2. **Máximo de 3 semanas**: ¿solo se valida al crear (lo recomendado), o el flujo debe recortar `Dias_Faltantes` o `Fecha_vencimiento` de los proyectos de antes? Recomiendo no recortar en el flujo.
3. **¿El plazo cubre también la etapa de INI?** El encargo dice que se excluya solo "Completado". El flujo antiguo además exigía `Devuelto_OPPS` vacío, es decir, solo la etapa de OPPS. Si se quiere esto último, hay que añadir `empty(items(…)?['Devuelto_OPPS'])` al filtro de avisos (no al de `Dias_Faltantes`).
4. **Importancia de los atrasos**: el usuario solo pidió High para "falta una semana". Propongo Normal (con una variable) y dejo abierta la opción de usar High.
5. **Fines de semana y feriados**: ¿se envía todos los días (lo literal) o solo en días hábiles? ¿Se cuentan días naturales, como la app, o hábiles?
6. **Aviso "vence hoy"**: no lo pidió el usuario; está desactivado por defecto.
7. **Remitente**: ¿la misma conexión Office 365 que los otros flujos (según el análisis A, caejaen@pancanal.com) o un buzón compartido? ¿La firma sigue siendo "Sistema de Gestión OPPS" o pasa a ser ESI?
8. **Formato de las fechas de solo fecha en el conector** (`"yyyy-MM-dd"` o `"…T05:00:00Z"`): el diseño funciona con los dos, pero hay que confirmarlo en la primera ejecución.
9. **CC vacío en `SendEmailV2`**: confirmar en la prueba.
10. **Historial de `OPPSdiasfaltantes`**: está vacío dentro del periodo de retención. No se puede saber si alguna vez se ejecutó ni con qué resultado; los defectos de tipo de la sección 2.4 están deducidos, no observados.
