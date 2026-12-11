> **Nota de la entrega final (26/10/2026).** Este análisis describe el sitio tal como estaba **antes** de los cambios. De sus recomendaciones, esta entrega atiende:
> - **Rol Admin (§2.1, §8.6, §9.4).** La app calcula `varEsAdmin` y `varEsOPPS` por separado. `OPPScreateSupEncargados` ya no reescribe filas Admin. `App.OnStart` prioriza OPPS e INI para un Admin que también trabaja en una de esas unidades.
> - **Estado con un valor fuera de las opciones (§0.1, §9.1).** `OPPSfinalizarRevisión` escribe la opción definida, "Pendiente de aprobación posterior a rechazo".
> - **Días faltantes (§0.2, §8.1).**
>   - El flujo nuevo `OPPSdiasFaltantesDiario` actualiza `Dias_Faltantes` todos los días a las 6:00 a. m. y no escribe `Estado`.
>   - La app ordena y cuenta por `Fecha_vencimiento`.
>   - `srcCrear` limita la fecha a un rango de 5 a 21 días.
> - **OPPScreateFolderProy (§9.9).** Se corrigió la búsqueda de la carpeta, que fallaba en todas las ejecuciones, y `Recibido_OPPS` se guarda en hora de Panamá.
> - **Proyecto 145 sin consolidado (§0.10).** La causa estaba en `OPPSguardadofinal`: un comentario vacío (`null`) hacía fallar `Parse_JSON`. Quedó corregida.
> - **`srcCrear.ComboBox1_1.SearchFields` (§9.16).** Busca por el nombre del encargado INI.
>
> Las demás recomendaciones quedan pendientes de decisión: índices, columnas sin uso, `OPPScreateMultiples`, trazabilidad, etc.

---

# F — Listas y bibliotecas del sitio OPPS (análisis del respaldo de SharePoint)

- **Fecha del análisis:** 2026-10-26.
- **Sitio:** https://pancanal.sharepoint.com/sites/OPPS ("Grupo de teams para la administración de OPPS").
- **Fuentes (solo lectura):**
  - SharePoint: `D:\FLUJOS OPPS\backup final\sharepoint\` (`inventario_sitio.json`, `resumen_listas.json`, `archivos_indice.json`, `listas\<Lista>\esquema_campos.json`, `vistas.json`, `elementos.json`, `elementos_texto.json`, `archivos\`, `adjuntos\`).
  - App: `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\*.pa.yaml`.
  - Paquete de la app `D:\FLUJOS OPPS\backup final\app\OPP-S__version_20261026T175905Z.msapp`, extraído (sin modificarlo) en `D:\ClaudeTemp\OPPS-final\analisis\F_aux\msapp_20261026\` para leer `References\DataSources.json`, `Properties.json` y `AppCheckerResult.sarif` (resultado del comprobador de la app, incluye las advertencias de delegación).
  - Flujos: `D:\FLUJOS OPPS\backup final\flujos\*.json` (13 flujos).
- **No se modificó nada** en SharePoint, Power Platform ni en `D:\FLUJOS OPPS\backup final`. Los scripts de lectura y sus salidas están en `D:\ClaudeTemp\OPPS-final\analisis\F_aux\` (anexo A).
- **Convención:** "verificado" = comprobado en archivo; "inferido" = deducción a partir de datos; "no verificable" = el respaldo no permite comprobarlo.
- Las fechas de SharePoint están en UTC. Las columnas "solo fecha" se guardan como `…T05:00:00Z`, es decir, medianoche en UTC-5 (zona del sitio inferida; Panamá).

---

## 0. Resumen ejecutivo

1. **La columna `Estado` de OPPSproyectos ha recibido valores que no existen como opción** (verificado). El flujo `OPPSfinalizarRevisión` (acción `Update_item`) escribe `"Pendiente de nueva aprobación posterior a rechazo"`, pero la opción definida es `"Pendiente de aprobación posterior a rechazo"`. SharePoint lo aceptó: dos registros de trazabilidad (#53 y #59) lo copiaron del propio proyecto. El flujo manual `OPPSdiasfaltantes` además escribiría `"Vencido"` y `"Próximo a vencer"`, que tampoco son opciones. Consecuencias: el combo `cmbEstadoTraza` de scrTrazabilidad no encuentra esos registros, y los contadores "próximas a vencer" y "vencidas" de `lblEstadoInicio_1` valen siempre 0.
2. **`Dias_Faltantes` es texto, no se actualiza nunca y se ordena mal** (verificado). Solo se escribe al crear el proyecto. Hoy el proyecto 144 muestra "9" cuando le quedan 3 días. `Gallery2` (scrInicio) ordena por esa columna como texto, así que el proyecto más urgente sale último: orden 22 < 52 < 53 < 67 < 9. Además, 4 de los 5 proyectos superan el máximo de 3 semanas que pide el usuario (52, 22, 53 y 67 días).
3. **`OPPScreateMultiples` reescribe metadatos de toda la biblioteca OPPSrepositorio** (definición verificada; efecto coherente con los datos). Su acción `Get_files_(properties_only)` no tiene carpeta ni filtro, y el `For_each` pone `editcreate = "create"` y `AdjuntosPreliminar = "Creado"` a todos los elementos devueltos, de cualquier proyecto. Ningún archivo conserva el valor `"editado"` que escribe `OPPSpdf`.
4. **Tal como está modelado, el rol "Admin" de OPPSencargados no es fiable** (verificado):
   - hoy no hay ninguna fila Admin;
   - `App.OnStart` toma una sola fila por usuario;
   - la app solo reconoce "OPPS" e "INI";
   - el flujo `OPPScreateSupEncargados` sobrescribe `Seccion` en filas existentes (las pasa a "OPPS" o a "INI"), por lo que un Admin perdería su rol al crear una planta o asignar un especialista.
5. **Delegación: el límite de 500 filas (`DefaultConnectedDataSourceMaxGetRowsCount: 500`) afectará primero a OPPSrepositorio** (verificado con `AppCheckerResult.sarif`). Hay búsquedas por `'Full Path'`, `in`, `EndsWith`, `Lower` y `!IsBlank` que no se delegan. Al ritmo actual (≈6,6 elementos por proyecto), 500 elementos equivalen a unos 75 proyectos. A partir de ahí, el editor puede dejar de encontrar imágenes y el botón FINALIZAR puede quedar deshabilitado sin motivo. La galería principal (`Gallery2`) tampoco se delega.
6. **Ninguna columna propia de ninguna lista OPPS está indexada** (verificado). Por encima de 5000 elementos, los filtros OData de los flujos y de la app sobre columnas sin índice fallarán por el umbral de vista de lista.
7. **Listas sin uso o confusas** (verificado):
   - `OPPStrazabilidad` está vacía y no la usa nadie; su nombre coincide con el del flujo `OPPStrazabilidad`, que escribe en otra lista ("OPP-S trazabilidad").
   - `OPPSdocumentosfinales` está vacía; está conectada a la app pero ninguna fórmula la usa.
   - La app tiene además el origen `Documents` sin uso y un origen duplicado `OPPScomentarios_1` (misma lista que `OPPScomentarios`).
8. **Listas renombradas cuya URL no coincide con el título** (verificado):
   - **OPPSencargados** vive en `/Lists/OPPSproyectos`.
   - **OPPSproyectos** vive en `/Lists/OPPSproyectos1`.
   - **OPP-S trazabilidad** vive en `/Lists/OPPS trazabilidad`. Dos flujos la buscan por título (`getbytitle('OPP-S trazabilidad')`), así que **no debe renombrarse**.
9. **La trazabilidad no es una "foto" exacta** (verificado):
   - Los registros del estado inicial se crean unos 5,5 minutos después del cambio (acción `Esperar_carga_de_adjuntos`) y toman los datos actuales del proyecto. Por eso hay registros "Pendiente por asignar especialista" que ya muestran especialista y que tienen un ID posterior a su estado siguiente.
   - `ModificadoPor` registra siempre la cuenta de la conexión de los flujos (caejaen@pancanal.com), no al usuario que hizo el cambio.
   - Copia los archivos en cada cambio de estado: 14,3 MB de adjuntos frente a 8,9 MB de todo el repositorio.
10. **Proyecto 145 "Completado" sin documentos consolidados** (datos verificados; causa no verificable). No hay carpeta "Adjuntos finales" ni PDF consolidado. Conviene revisar el historial de `OPPSguardadofinal` del 2026-10-26 hacia las 18:38 UTC.
11. **Historial de comentarios incompleto en OPPScomentarios** (verificado):
    - Los comentarios rechazados (IDs 72 y 77) se borraron junto con sus archivos (`Button5.OnSelect` de scrInicio). El rechazo solo queda en la trazabilidad.
    - Hay comentarios huérfanos (71 y 74).
    - El comentario 75 quedó sin evaluar en un proyecto "Completado".

---

## 1. Inventario del sitio

### 1.1 Listas y bibliotecas visibles (13)

| # | Título | URL real (RootFolder) | Tipo (plantilla) | GUID | Elem. | Creada (UTC) | Último cambio (UTC) | Versiones / Adjuntos | ¿Título ≠ URL? | Uso |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Documents | `/sites/OPPS/Shared Documents` | Biblioteca (101) | 16dac70c-46ee-45a0-9df1-495d60c50516 | 7 (3 carpetas, 4 archivos) | 2026-08-16 | 2026-10-23T18:27:40Z | Sí / No | Estándar ("Shared Documents") | Flujos `OPPSguardadofinal` (logo) y `OPPSconsolidadoPDF` (OPPSzip.xlsx). Conectada en la app sin uso. |
| 2 | Form Templates | `/sites/OPPS/FormServerTemplates` | Biblioteca (101) | b845231b-786f-42e7-83d8-8fe38a5ed5ab | 0 | 2026-08-21 | 2026-08-21 | No / No | Sistema | Ninguno |
| 3 | **OPP-S trazabilidad** | `/sites/OPPS/Lists/OPPS trazabilidad` | Lista (100) | 1f7b6195-a666-40fe-8dcf-144f2df55883 | 17 | 2026-10-08T16:21:34Z | 2026-10-26T18:53:42Z | Sí / Sí | **Sí**: la URL dice "OPPS trazabilidad" (con espacio y sin guion) | App `scrTrazabilidad`; flujos `OPPStrazabilidad` y `OPPSconsolidadoPDF` (por título) |
| 4 | OPPSadjuntosFinales | `/sites/OPPS/OPPSadjuntosFinales` | Biblioteca (101) | 3c81d773-0665-4319-a183-aeea95ed40b2 | 11 (3 carpetas, 8 archivos) | 2026-09-15T19:14:59Z | 2026-10-26T18:38:01Z | Sí / No | No | Flujos `OPPSguardadofinal` y `OPPSconsolidadoPDF` (disparador). Conectada en la app; solo aparece en un texto. |
| 5 | OPPScomentarios | `/sites/OPPS/Lists/OPPScomentarios` | Lista (100) | c67a28d6-724b-4def-bbcb-8f2803887b0c | 5 | 2026-09-14T19:51:06Z | 2026-10-26T18:38:49Z | Sí / Sí | No | App `scrInicio` (con el duplicado `OPPScomentarios_1`); flujos `OPPSpdf`, `OPPStrazabilidad`, `OPPSconsolidadoPDF` |
| 6 | OPPSdocumentosfinales | `/sites/OPPS/Lists/OPPSdocumentosfinales` | Lista (100) | 7fe66c5f-50bb-469a-bd75-01596354611c | **0** | 2026-09-15T19:11:41Z | 2026-10-20T11:58:37Z | Sí / Sí | No | **Ninguno** (conectada en la app sin fórmulas) |
| 7 | **OPPSencargados** | `/sites/OPPS/Lists/OPPSproyectos` | Lista (100) | 61031f68-c626-41e3-8141-6981e945fa30 | 4 | 2026-08-21T14:01:21Z | 2026-10-26T20:50:52Z | Sí / Sí | **Sí**: se creó como "OPPSproyectos" (EntityTypeName `OPPSproyectosList`) | App (`App.OnStart`, `srcCrear`, `scrInicio`); 6 flujos |
| 8 | **OPPSproyectos** | `/sites/OPPS/Lists/OPPSproyectos1` | Lista (100) | be121953-9e1f-452d-b92a-fb760c3d72aa | 5 | 2026-08-21T14:31:53Z | 2026-10-26T18:49:09Z | Sí / Sí | **Sí**: URL con sufijo "1" porque "OPPSproyectos" ya estaba ocupada | App (todas las pantallas); 8 flujos (por GUID) |
| 9 | OPPSrepositorio | `/sites/OPPS/OPPSrepositorio` | Biblioteca (101) | d0f1b4ee-a9ec-4044-83d3-edec01daae65 | 33 (9 carpetas, 24 archivos) | 2026-08-21T15:47:46Z | 2026-10-26T18:48:15Z | Sí / No | No | App `scrInicio`, `scrEditorImagenFinal_2`, `scrEditorPdf`; 5 flujos por GUID (y 3 más leen archivos por ruta) |
| 10 | OPPStrazabilidad | `/sites/OPPS/Lists/OPPStrazabilidad` | Lista (100) | 4c1eb544-c4c2-4c25-b43a-5ad18a9f3113 | **0** | 2026-10-08T15:01:30Z | 2026-10-17T00:32:41Z | Sí / Sí | No | **Ninguno** (no está conectada a la app ni la usa ningún flujo) |
| 11 | Site Assets | `/sites/OPPS/SiteAssets` | Biblioteca (101) | b9e8e428-e6cf-4c24-b3ba-4b9cbba6ce4e | 2 | 2026-08-21 | 2026-10-26T12:16:19Z | Sí / No | Sistema | Ninguno |
| 12 | Site Pages | `/sites/OPPS/SitePages` | Páginas (119) | d81e6c85-6ac3-4612-a8f6-271d9bfb2388 | 1 | 2026-08-16 | 2026-10-26T20:47:39Z | Sí / No | Sistema | Ninguno |
| 13 | Style Library | `/sites/OPPS/Style Library` | Biblioteca (101) | b1afc760-e4c9-42d2-bca0-18f5b79d2fda | 0 | 2026-08-16 | 2026-08-16 | Sí / No | Sistema | Ninguno |

Notas del inventario:
- **Listas ocultas del sistema (12; no analizadas en detalle):** appdata, appfiles, Composed Looks (18), Converted Forms, List Template Gallery, Master Page Gallery (175), Solution Gallery, TaxonomyHiddenList (8), Theme Gallery (41), User Information List (25), Web Part Gallery (21) y Web Template Extensions (69). El script de respaldo `D:\ClaudeTemp\OPPS-final\scripts\respaldo_sp.mjs` solo exporta las visibles: `const LISTAS = inventario.Listas.value.filter(l => !l.Hidden);`.
- **Borrados probables hoy en OPPSencargados** (inferido): su `LastItemModifiedDate` (2026-10-26T20:50:52Z) es posterior a la última modificación de sus 4 elementos (18:49:04Z), lo que suele indicar un borrado. Pasa lo mismo en Site Pages (20:47:39Z frente a Home.aspx, de 2026-08-16). Desde el respaldo no se puede saber qué se borró.
- **Saltos de ID:** reflejan limpiezas de datos de prueba. Los IDs empiezan en 144 (OPPSproyectos), 71 (OPPScomentarios), 48 (trazabilidad), 1588 (repositorio) y 153 (adjuntosFinales). En OPPSencargados faltan los IDs 3, 4 y 5.
- **Archivos respaldados:** 67 de 67 correctos (`resumen_listas.json`; `archivos_fallos.json` = `[]`).

### 1.2 Orígenes de datos conectados a la app (verificado en `References\DataSources.json`)

| Nombre en la app | Lista (GUID) | ¿Se usa en fórmulas? |
|---|---|---|
| `OPPSencargados` | 61031f68-… | Sí (App, srcCrear, scrInicio) |
| `OPPSproyectos` | be121953-… | Sí (todas las pantallas) |
| `OPPScomentarios` | c67a28d6-… | Sí (scrInicio) |
| `OPPScomentarios_1` | c67a28d6-… (**la misma lista**) | Sí (scrInicio, líneas 846, 848, 1345, 1376, 1450 y 1478) |
| `OPPSrepositorio` | d0f1b4ee-… | Sí (scrInicio y editores) |
| `'OPP-S trazabilidad'` | 1f7b6195-… | Sí (scrTrazabilidad) |
| `OPPSadjuntosFinales` | 3c81d773-… | **No** (solo aparece dentro de un texto HTML en scrInicio, línea 2277) |
| `OPPSdocumentosfinales` | 7fe66c5f-… | **No** |
| `Documents` | 16dac70c-… | **No** |
| — `OPPStrazabilidad` (4c1eb544-…) | — | **No está conectada** |

La app enlaza las listas por GUID (`TableName`), así que renombrar el título no la rompe. Los flujos usan GUID salvo para "OPP-S trazabilidad", que buscan por título.

---

## 2. Ficha por lista

### 2.1 OPPSencargados (directorio de participantes y su unidad)

- **Identificación:** título `OPPSencargados`, URL `/sites/OPPS/Lists/OPPSproyectos` (renombrada; la URL conserva el nombre original) y GUID `61031f68-c626-41e3-8141-6981e945fa30`. En el esquema, `LinkTitle` tiene `DisplayName="Nombre"`, pero `Title` está vacío en los 4 elementos.
- **Propósito (verificado):** define si cada persona es OPPS o INI. Es el destino de las búsquedas de supervisor, especialista y encargado INI de OPPSproyectos y OPPSadjuntosFinales, y determina el rol del usuario en la app.

**Uso en la app**
- `App.pa.yaml` → `App.OnStart`:
  ```
  Set(
      varUserUnidad,
      LookUp(
          OPPSencargados,
          Email = Lower(User().Email),
          Seccion.Value
      )
  );
  ```
- `srcCrear.pa.yaml`:
  - `ComboBox1.Items` (supervisor OPPS): `Filter(OPPSencargados, Seccion.Value = "OPPS")`.
  - `ComboBox1_1.Items` (encargado INI): `Filter(OPPSencargados, Seccion.Value = "INI")`. **Hallazgo:** `ComboBox1_1` tiene `SearchFields: =["ComplianceAssetId"]`, una columna de sistema vacía, así que al escribir en el combo no se encuentra a nadie. El combo hermano `ComboBox1` usa `["NombreSupervisorOPPS"]`.
- `srcCrear.pa.yaml` y `scrInicio.pa.yaml` (combos de sección `cmbSeccionNueva` y `cmbSeccionNueva_1`): `Items: =Choices([@OPPSencargados].Seccion)`, en modo `DisplayMode: =DisplayMode.View` y con valor por defecto `={ Value: "OPPS" }`. El valor elegido no se envía al flujo.
- `Refresh(OPPSencargados)` en scrInicio (líneas 146 y 1088) y en srcCrear (líneas 26 y 139).

**Uso en flujos**
- `OPPScreateSupEncargados` (único que **escribe**): `Get_items_OPPS` y `Get_items_INI` (`"$filter":"Email eq '@{triggerBody()?['text']}'","$top":1`), `Update_item`, `Update_item_1`, `Create_item_OPPS` y `Create_item_INI`.
- Lectura con `GetItem` (para obtener correos):
  - `OPPSconsolidadoPDF` (`Get_item_EncargadoOPPS`, `Get_item_EncargadoINI`, `Get_item_SupervisorOPPS`);
  - `OPPScreateEncargado` (`Get_item_Supervisor`, `Get_item_EncargadoOPPS`, `Get_item_EncargadoINI`);
  - `OPPScreateFolderProy` (`Get_item_Supervisor`, `Get_item_EncargadoINI`);
  - `OPPSfinalizarRevisión` (`Get_item_*` y `Get_item_*_1`);
  - `OPPSguardadofinal` (`Get_item_EncargadoOPPS`, `Get_item_EncargadoINI`, `Get_item_SupervisorOPPS` y sus `_1`).

**Columnas propias**

| Interna | Tipo | Opciones / destino | Obligatoria | Índice | Única | Descripción en SharePoint | Observación |
|---|---|---|---|---|---|---|---|
| Title | Texto (255) | — | No | No | No | — | Vacía 4/4 |
| Seccion | Elección desplegable (`FillInChoice=FALSE`) | OPPS, INI, Admin | No | No | — | "Elección desplegable. OPPS o INI." | Descripción desactualizada: no menciona Admin |
| Encargado | Persona (solo personas, todo el directorio) | User Information List | No | No | — | "Encargado de la revisión. (Puede ser tanto de OPPS como de INI)" | Coincide con Email en 4/4 |
| Email | Texto (255) | — | No | **No** | **No** | "Email de la persona encargada." | Es la clave de búsqueda de la app y de los flujos, pero no tiene índice ni unicidad |

**Datos (4 elementos)**

| ID | Encargado | Seccion | Email | Versión | Adjuntos |
|---|---|---|---|---|---|
| 1 | caejaen - Carlos Jaen | INI | caejaen@pancanal.com | 181.0 | `__sitelogo__CP_ver_600px.png` |
| 2 | est-jfumarola - Julian Fumarola | OPPS | est-jfumarola@pancanal.com | 109.0 | — |
| 6 | est-kreyes - Kelly Reyes | OPPS | est-kreyes@pancanal.com | 64.0 | — |
| 7 | cpitti - Carlos Pitti | OPPS | cpitti@pancanal.com | 4.0 | — |

**Calidad de datos**
- Email en minúsculas en 4/4 y coincide con `Encargado.EMail` en 4/4. Sin correos duplicados. **Ninguna fila con Seccion = Admin.**
- `Title` vacío en 4/4 (columna sin uso).
- Dos de los tres integrantes OPPS (IDs 2 y 7) no tienen proyectos asignados.
- El adjunto del elemento 1 (`__sitelogo__CP_ver_600px.png`) no lo usa la app ni ningún flujo (búsqueda de "sitelogo" sin resultados).
- Muchas versiones (181, 109, 64). Inferido: `OPPScreateSupEncargados` actualiza `Seccion` aunque no cambie (acciones `Update_item` y `Update_item_1`), y cada creación de planta o asignación genera una versión nueva.
- El correo se guarda tal como lo envía la app, sin pasarlo a minúsculas:
  - `Create_item_OPPS` usa `"item/Email": "@triggerBody()?['text']"`;
  - la app envía `cmbPersonaNueva_1.Selected.Mail` o `cmbPersonaNueva.Selected.Mail` sin `Lower()`.

  Los filtros delegados a SharePoint suelen no distinguir mayúsculas; las comparaciones locales con `=` sí (por ejemplo `User().Email = 'Supervisor_OPPS: Email'.Value` en `lblEstadoInicio_1.Text`). Hoy todos los correos están en minúsculas, así que el riesgo es bajo y no se puede verificar.

**Uso de la opción Admin (detalle)**
- **Estado actual (verificado):**
  - la opción existe en `Seccion`, pero no hay filas Admin;
  - la app nunca compara con "Admin": todas las condiciones son `varUserUnidad = "OPPS"` o `varUserUnidad = "INI"` (scrInicio, líneas 747–1932; `lblAccionesInicio.Text`).
- **Riesgo 1: una persona con varias filas** (verificado en la fórmula).
  - `LookUp(OPPSencargados, Email = Lower(User().Email), Seccion.Value)` devuelve una sola fila, la primera que entregue SharePoint (normalmente la de menor ID).
  - Si un Admin también trabaja como OPPS o INI y su fila Admin sale primero, `varUserUnidad` vale "Admin" y pierde todas las acciones: `lblAccionesInicio.Text` solo genera ASIGNAR, FINALIZAR o COMENTARIOS para "OPPS" o "INI".
- **Riesgo 2: el flujo sobrescribe el rol** (verificado en `OPPScreateSupEncargados`).
  - `Update_item`: `"item/Seccion/Value": "OPPS"`. Afecta a la persona elegida como supervisor o especialista.
  - `Update_item_1`: `"item/Seccion/Value": "@if(equals(items('For_each_3')?['Seccion']?['Value'], 'OPPS'), 'OPPS', 'INI')"`. Afecta al usuario actual, porque la app pasa `Lower(User().Email)` como segundo parámetro, tanto en `scrInicio.btnCrearEncargado_1.OnSelect` como en `srcCrear.btnCrearEncargado.OnSelect`.

  Resultado: una fila Admin pasa a "OPPS" si se la elige como especialista, o a "INI" si ese Admin crea una planta o asigna un especialista. Además, `Get_items_*` usa `$top=1` sin filtrar por `Seccion`, por lo que con varias filas modifica una cualquiera.
- **Riesgo 3: valor fuera de opciones en OPPScomentarios.**
  - `OPPSpdf` guarda `"item/UnidadComentario/Value": "@triggerBody()?['text_9']"`, y la app envía `varUserUnidad` como `text_9` (`scrEditorImagenFinal_2.pa.yaml`, línea 2737).
  - Un Admin que edite una imagen grabaría "Admin" en `UnidadComentario`, cuyas opciones son solo OPPS e INI. SharePoint acepta valores fuera de la lista vía API (ver Estado en 2.2).
- **Riesgo 4: no aparece en los combos.** Los combos de `srcCrear` filtran por `Seccion.Value = "OPPS"` o `"INI"`, así que una persona que solo sea Admin no aparece como supervisor ni como encargado INI. Es aceptable si Admin solo consulta.
- **Recomendación** (ver §8 y §9): modelar Admin como una columna aparte (por ejemplo `EsAdmin`, Sí/No) o en una lista propia, y calcular `varEsAdmin` por separado de `varUserUnidad`. Si se mantiene `Seccion = Admin`, antes de crear filas Admin hay que ajustar el `OnStart` y `OPPScreateSupEncargados`.

---

### 2.2 OPPSproyectos (lista central de plantas)

- **Identificación:** URL `/sites/OPPS/Lists/OPPSproyectos1` (EntityTypeName `OPPSproyectos1List`) y GUID `be121953-9e1f-452d-b92a-fb760c3d72aa`.
- **Propósito (verificado):** un registro por planta arquitectónica con su estado de flujo de trabajo, responsables, fechas y comentarios.

**Uso en la app** (solo lectura: **la app nunca hace `Patch` sobre OPPSproyectos**; todas las escrituras van por flujos):
- **scrInicio:**
  - `Gallery2.Items` (galería principal), `lblEstadoInicio_1.Text` (contadores), `Combobox2.Items` (`=Choices(OPPSproyectos.Estado)`), varios `LookUp(OPPSproyectos, ID = varIDproySeleccionado, …)` y `Refresh`.
  - `Image3.Visible` y `Label7.Text` leen `ComentariosAprobadosRechazados`.
- **srcCrear:** `Form1` (`DataSource: =OPPSproyectos`, solo para adjuntar archivos; nunca se hace `SubmitForm`) y `Refresh`.
- **scrTrazabilidad:** `cmbEstadoTraza.Items: =Choices(OPPSproyectos.Estado)`.
- **Editores:** solo `Refresh(OPPSproyectos)`.

**Uso en flujos** (escrituras):

| Flujo | Acción | Qué escribe |
|---|---|---|
| OPPScreateFolderProy | `Create_item` | No, Descripcion, Recibido_OPPS, Estado = "Pendiente por asignar especialista", Fecha_vencimiento, Dias_Faltantes, Supervisor_OPPS, Encargado_INI, ConceptualFinal |
| OPPScreateFolderProy | `Update_item` | `Seguimiento` = "Entregado al Supervisor en OPPS." |
| OPPScreateEncargado | `Update_item` / `Update_item_1` | `Encargado_OPPS`; Estado = "En revisión" |
| OPPSfinalizarRevisión | `Update_item` / `Update_item_1` | Devuelto_OPPS; Estado = "Pendiente de nueva aprobación posterior a rechazo" / "Pendiente aprobación" |
| OPPSguardadofinal | `Update_item_Completado` / `Update_item_Rechazado` | Estado = "Completado" / "Comentarios rechazados" |
| OPPSpdf | `Update_item` / `Update_item_1` | Comentarios (búsqueda múltiple, con `union` de lo existente más el nuevo comentario) |
| OPPSconsolidadoPDF | `Eliminar_adjunto_anterior`, `Adjuntar_al_proyecto` | Adjuntos (PDF de rechazo o consolidado) |
| OPPSdiasfaltantes (manual) | `Update_item` / `Update_item_1` | Estado = "Próximo a vencer" / "Vencido"; Dias_Faltantes |

Lecturas: `OPPStrazabilidad` (disparador `When_an_item_is_created_or_modified` y `Obtener_proyecto` por HTTP), `OPPSconsolidadoPDF` (`Obtener_proyecto`), `OPPSguardadofinal` (`Obtener_proyecto_final`), `OPPScreateEncargado` y `OPPSfinalizarRevisión` (`Get_item`).

**Columnas propias** (ninguna obligatoria, indexada ni única; las búsquedas no exigen integridad referencial: no hay `RelationshipDeleteBehavior` en el `SchemaXml`)

| Interna | Tipo | Opciones / destino | Descripción en SharePoint | Observación |
|---|---|---|---|---|
| Title | Texto | — | — | Vacía 5/5 |
| No | Texto (255) | — | "Numeración unica para cada planta arquitectónica." | Se forma como `<Descripción>_<Conceptual/Final>_<dd_MM_yyyy_HH_mm hora local>`. **No tiene unicidad exigida** |
| Recibido_OPPS | Fecha (solo fecha) | — | "Fecha de recepción de la planta por parte de OPPS." | Se escribe con fecha **UTC**: `"@formatDateTime(\r\n    utcNow(),\r\n    'yyyy-MM-dd'\r\n)"` |
| Devuelto_OPPS | Fecha (solo fecha) | — | "Fecha de devolución por parte de OPPS a INI." | Se escribe con fecha **local**: `"@formatDateTime(addHours(utcNow(), -5), 'yyyy-MM-dd')"` |
| Supervisor_OPPS | Búsqueda | OPPSencargados.ID; proyecta `Supervisor_OPPS_x003a__x0020_Ema` ("Supervisor_OPPS: Email") | "Supervisor de OPPS" | |
| Encargado_OPPS | Búsqueda **única** (`Mult=FALSE`) | OPPSencargados.ID; proyecta `Encargado_OPPS_x003a__x0020_Emai` ("Encargado_OPPS: Email") | "Encargado asignado para la revisión por parte de OPPS." | La app la trata como si fuera múltiple (`in`), ver §5 |
| Encargado_INI | Búsqueda | OPPSencargados.ID; proyecta `Encargado_INI_x003a__x0020_Email` | "Persona encargada de INI." | |
| Seguimiento | Texto | — | "Columna de información del seguimiento o proceso." | Siempre "Entregado al Supervisor en OPPS." (solo la escribe `OPPScreateFolderProy`) |
| Dias_Faltantes | **Texto (255)** | — | "Días faltantes antes de su vencimiento." | Ver §6 |
| Fecha_vencimiento | Fecha (solo fecha) | — | "Fecha de vencimiento por cambio de estado." | Viene de `Text(DatePicker1.SelectedDate)` (srcCrear), sin formato explícito |
| Estado | Elección desplegable (`FillInChoice=FALSE`) | Pendiente por asignar especialista, En revisión, Pendiente aprobación, Comentarios rechazados, Pendiente de aprobación posterior a rechazo, Completado | "Se define el estado en base a la fecha de vencimiento." | La descripción no corresponde: es el estado del flujo de trabajo |
| Descripcion | Texto | — | "Descripción breve de la planta arquitectónica." | Repite el primer tramo de `No` |
| ConceptualFinal | Elección | Conceptual, Final | | |
| Comentarios | **Búsqueda múltiple** | OPPScomentarios.ID | "Columna Lookup para comentarios asociados a cada proyecto." | Solo crece: OPPSpdf hace `union` |
| ComentariosAprobadosRechazados | Elección | Aprobados, Rechazados | "…comentarios hayan sido aprobados o no." | **Ningún flujo ni la app la escribe; vacía 5/5.** La app la lee |

**Datos (5 elementos; fechas en día local)**

| ID | No | Estado | Recibido | Devuelto | Vence | Dias_Faltantes guardado | Días reales al 26/10 | Comentarios | Adjuntos | Versión |
|---|---|---|---|---|---|---|---|---|---|---|
| 144 | Proyecto 1_Conceptual_20_10_2026_09_19 | En revisión | 20/10 | — | 29/10/2026 | "9" | 3 | — | — | 4.0 |
| 145 | Proyecto 2_Conceptual_20_10_2026_09_20 | Completado | 20/10 | 26/10 | 11/12/2026 | "52" | 46 | 76 | Rechazo.pdf | 11.0 |
| 146 | Proyecto 3_Final_20_10_2026_09_21 | Completado | 20/10 | 20/10 | 11/11/2026 | "22" | 16 | 71, 73, 74, 75 | Consolidado.pdf, Rechazo.pdf | 15.0 |
| 147 | Plano_Conceptual_26_10_2026_13_42 | En revisión | 26/10 | — | 18/12/2026 | "53" | 53 | — | — | 4.0 |
| 148 | Plano Prueba_Conceptual_26_10_2026_13_48 | En revisión | 26/10 | — | 01/01/2027 | "67" | 67 | — | — | 4.0 |

**Calidad de datos**
- **Valores fuera de opciones en Estado (verificado).** `OPPSfinalizarRevisión`, acción `Update_item`, escribe `"item/Estado/Value": "Pendiente de nueva aprobación posterior a rechazo"`.
  - La opción definida es "Pendiente de aprobación posterior a rechazo".
  - La trazabilidad lo confirma: los registros #53 (proyecto 146) y #59 (proyecto 145) toman `Estado` de `@triggerBody()?['Estado']?['Value']`, es decir, del propio proyecto.
  - La app compensa aceptando hasta tres variantes. Por ejemplo, `Gallery2.TemplateFill` y `lblAccionesInicio.Text` comparan con `"Pendiente de aprobación posterior a rechazo"`, `"Pendiente a aprobación posterior a rechazo"` y `"Pendiente de nueva aprobación posterior a rechazo"`.
- **Valores que no existen nunca.** `lblEstadoInicio_1.Text` cuenta `Estado.Value = "Próximo a vencer"` y `Estado.Value = "Vencido"`. No son opciones y ningún proyecto los tiene, así que esos contadores muestran 0 con los datos actuales. Solo el flujo manual `OPPSdiasfaltantes` los escribiría.
- **Datos de prueba homogéneos.** `Supervisor_OPPS` = `Encargado_OPPS` = 6 (est-kreyes) en 5/5, y `Encargado_INI` = 1 (caejaen) en 5/5.
- **Columnas sin mantenimiento.** `Seguimiento` es constante. `Dias_Faltantes` está desactualizado y supera 21 días en 4/5 (ver §6). `ComentariosAprobadosRechazados` está vacía en 5/5, así que el aviso "… comentarios · con rechazos." de `Label7.Text` nunca aparece.
- **Proyecto 145 Completado sin consolidado** (verificado por ausencia; causa no verificable).
  - No tiene carpeta "Adjuntos finales" ni archivo `_Consolidado_` en OPPSadjuntosFinales.
  - Sus adjuntos solo incluyen el PDF de rechazo.
  - `OPPSadjuntosFinales.LastItemModifiedDate` = 2026-10-26T18:38:01Z, anterior al cambio a "Completado" (trazabilidad #60, `FechaCambio` 2026-10-26T18:38:52Z).
  - En cambio, el proyecto 146 sí tiene "Adjuntos finales" y `Proyecto 3_Final_20_10_2026_09_21_Consolidado.pdf`.
  - Hay que revisar el historial de `OPPSguardadofinal` (rama `Condition_AprobadoRechazado`) a esa hora.
- **Nombres desalineados.** El nombre `No` usa hora local y la carpeta del repositorio usa hora UTC (ver 2.7).
- **Fecha de recepción en UTC.** `Recibido_OPPS` se calcula en UTC, así que un proyecto creado después de las 19:00 hora local quedaría con fecha del día siguiente (inferido de la expresión; no ocurre en los datos actuales).

---

### 2.3 OPPScomentarios (comentarios de cada imagen editada)

- **Identificación:** URL `/sites/OPPS/Lists/OPPScomentarios` y GUID `c67a28d6-724b-4def-bbcb-8f2803887b0c`.
- **Propósito (verificado):**
  - `OPPSpdf` crea un comentario cada vez que OPPS guarda un SVG editado (`Create_item` / `Create_item_1`).
  - INI registra su evaluación en `AprobadoRechazado`, `ComentarioRechazado` y `EstadoAnterior` con el `Patch` de scrInicio (línea 2400):
    ```
    Patch(
        OPPScomentarios,
        LookUp(OPPScomentarios, ID = Img.IDComentario),
        {
            AprobadoRechazado: { Value: Img.Estado },
            ComentarioRechazado: Img.ComentarioRechazado,
            EstadoAnterior: Img.Estado
        }
    )
    ```

**Uso en la app (scrInicio)**
- `HtmlText1.HtmlText` (`LookUp(OPPScomentarios, ID = Value(ThisItem.ComentariosImagen.Value), Comentario)`).
- `Combobox3.DefaultSelectedItems`, `Combobox3.DisplayMode`, `Label14.Text` y `lblRevisionListo.Text` (`LookUp(OPPScomentarios_1, ID = ThisItem.ComentariosImagen.Id, AprobadoRechazado.Value)`).
- `Button3.OnSelect` (`colImagenesAExportar`).
- `Button5.OnSelect` (`RemoveIf`).
- **Origen duplicado:** `OPPScomentarios_1` apunta a la misma lista.
  - En unos sitios se refrescan las dos: `Refresh(OPPScomentarios); Refresh(OPPScomentarios_1);` (líneas 147–148 y 834–835).
  - En otros solo una (líneas 818, 1089 y 2460).
  - Riesgo de caché desfasada entre ambas (inferido).

**Uso en flujos**
- `OPPSpdf`: `Create_item` / `Create_item_1` (Comentario, CreadorComentario, UnidadComentario).
- `OPPStrazabilidad` y `OPPSconsolidadoPDF`: `Obtener_comentarios` (HTTP filtrando por rango de ID).

**Columnas propias**

| Interna | Tipo | Opciones | Observación |
|---|---|---|---|
| Title | Texto | — | Vacía 5/5 |
| Comentario | Nota, texto enriquecido (`RichTextMode=FullHtml`) | — | HTML con envoltorios `ExternalClass`. En el 76 hay `<p>` anidados: `<p class="editor-paragraph"><p><strong>PROYECTO EDITADO</strong></p></p>` (OPPSpdf envuelve `text_8` en otro `<p>`) |
| CreadorComentario | Persona | — | Usuario real de la app (`Lower(User().Email)` enviado a OPPSpdf) |
| UnidadComentario | Elección | OPPS, INI | Sin "Admin" (ver 2.1) |
| AprobadoRechazado | Elección | Aprobar, Rechazar | |
| ComentarioRechazado | Nota (texto plano) | — | Vacía 5/5 (los rechazados se borraron) |
| EstadoAnterior | Texto | — | Siempre igual a `AprobadoRechazado`, porque el `Patch` escribe ambos con `Img.Estado`: es redundante |

**Datos (5 elementos):** IDs 71, 73, 74, 75 y 76. `CreadorComentario` = est-kreyes en 5/5 y `UnidadComentario` = OPPS en 5/5. `AprobadoRechazado`: "Aprobar" en 4 y vacío en 1 (el 75). Autor y editor = caejaen en 5/5 (es la cuenta de la conexión del flujo; ver 2.4).

**Calidad de datos**
- **No hay columna que una el comentario con su proyecto o su archivo.** La relación va al revés: `OPPSproyectos.Comentarios` (múltiple) y `OPPSrepositorio.ComentariosImagen`.
- **Los comentarios rechazados se borran** (verificado).
  - La trazabilidad (`AdjuntosJSON`) muestra `IdComentario 72` (archivo 1615, "Rechazar") en el registro #52 e `IdComentario 77` (archivo 1618, "Rechazar") en el #58. Ninguno de los dos existe ya.
  - Los borra `scrInicio.Button5.OnSelect` ("Reemplazo de adjunto seleccionado"):
    ```
    =RemoveIf(
        OPPScomentarios,
        ID = Value(
            LookUp(
                OPPSrepositorio,
                ID = varIDimgReemplazo,
                ComentariosImagen.Value
            )
        )
    );

    RemoveIf(
        OPPSrepositorio,
        ID = varIDimgReemplazo
    );
    ```
  - Por eso el historial de rechazos solo se conserva en "OPP-S trazabilidad" (columna `ComentariosRechazados`, HTML).
- **Comentarios huérfanos** (verificado). El 71 y el 74 no están enlazados a ningún archivo (el archivo 1614 apunta al 73 y el 1616 al 75), pero siguen en `OPPSproyectos(146).Comentarios`.
- **Comentario 75 sin evaluar en un proyecto Completado** (verificado).
  - Es el comentario actual del archivo 1616 y tiene `AprobadoRechazado` vacío, aunque el proyecto 146 está Completado.
  - La aprobación de las 16:00:58 UTC quedó grabada en el 74, que tiene el mismo texto.
  - Inferido: la evaluación se guardó sobre un comentario anterior del mismo archivo. Conviene verificar el caso con el equipo.
- **Vocabulario inconsistente para el mismo concepto:** "Aprobar/Rechazar" (aquí), "Aprobado/Rechazado" (`OPPSrepositorio.ComentarioAprobado`) y "Aprobados/Rechazados" (`OPPSproyectos.ComentariosAprobadosRechazados`).

---

### 2.4 OPP-S trazabilidad (historial de cambios de estado) — la lista en uso

- **Identificación:** título "OPP-S trazabilidad", URL `/sites/OPPS/Lists/OPPS trazabilidad` (renombrada; la URL tiene un espacio y no lleva guion), EntityTypeName `OPPS_x0020_trazabilidadList` y GUID `1f7b6195-a666-40fe-8dcf-144f2df55883`. **No confundir con la vacía "OPPStrazabilidad"** (2.5).
- **Propósito (verificado):** un registro por cada cambio de `Estado` de un proyecto. Guarda una copia de los datos del proyecto, los comentarios en HTML y copias de los archivos como adjuntos.

**Quién escribe**
- Flujo `OPPStrazabilidad`.
  - Disparador `When_an_item_is_created_or_modified` sobre OPPSproyectos, con sondeo cada minuto.
  - Condición `Condicion_cambio_de_Estado`: `ColumnHasChanged/Estado` o elemento nuevo.
  - Acciones: `Crear_registro_trazabilidad` (`_api/web/lists/getbytitle('OPP-S trazabilidad')/items`), `Para_cada_archivo` > `Agregar_adjunto` (`table: OPP-S trazabilidad`) y `Actualizar_adjuntos_registro`.
- Flujo `OPPSconsolidadoPDF`: `Buscar_registro_trazabilidad`, `Adjuntar_a_trazabilidad` y `Actualizar_registro_trazabilidad` (añade el PDF generado al registro correspondiente).

**Quién lee:** `scrTrazabilidad.galRegistrosTraza.Items`. La fórmula es delegable y el comprobador no la marca:
```
=SortByColumns(
    Filter(
        'OPP-S trazabilidad',
        ProyectoID = varProyTraza.ID &&
        (
            IsBlank(cmbEstadoTraza.Selected.Value) ||
            Estado = cmbEstadoTraza.Selected.Value
        ) &&
        (
            IsBlank(dpFechaTraza.SelectedDate) ||
            FechaCambioTexto = Text(dpFechaTraza.SelectedDate, "yyyy-mm-dd")
        )
    ),
    "FechaCambio",
    SortOrder.Descending
)
```

**Columnas propias:** 24 más `Title`, que es obligatorio y guarda el `No`. Todas son texto, salvo:
- números: `ProyectoID`, `CantidadAdjuntos`, `CantidadComentarios`, `CantidadRechazados`;
- fechas: `RecibidoOPPS`, `DevueltoOPPS`, `FechaVencimiento` (solo fecha) y `FechaCambio` (fecha y hora);
- notas: `AdjuntosJSON`, `Comentarios`, `ComentariosRechazados`.

Los correos y el estado se guardan como texto, sin búsquedas (diseño de "foto"). `ProyectoID` es un número que apunta lógicamente a `OPPSproyectos.ID`, sin búsqueda ni integridad. Ninguna columna tiene índice.

**Datos:** 17 registros. Por proyecto: 144 → 2, 145 → 6, 146 → 5, 147 → 2, 148 → 2. Las comprobaciones `CantidadAdjuntos` = número de adjuntos reales = largo de `AdjuntosJSON` cuadran en 17/17.

**Calidad de datos**
- **Estado con texto distinto de la opción** (verificado). Dos registros dicen "Pendiente de nueva aprobación posterior a rechazo". El filtro de la app usa `cmbEstadoTraza.Items: =Choices(OPPSproyectos.Estado)`, que ofrece "Pendiente de aprobación posterior a rechazo", así que **filtrar por ese estado devuelve 0 registros**.
- **La "foto" no es del momento del cambio** (verificado). En `Datos_registro_trazabilidad`, `Estado` y `FechaCambio` salen del disparador (`"Estado": "@triggerBody()?['Estado']?['Value']"`, `"FechaCambio": "@triggerBody()?['Modified']"`). El resto sale de `Obtener_proyecto`, una lectura HTTP del estado **actual**, por ejemplo `"EncargadoINI": "@body('Obtener_proyecto')?['Encargado_INI']?['Email']"`. Además, para el estado inicial el flujo espera 5 minutos:
  ```
  "Esperar_carga_de_adjuntos": { "type": "Wait", "inputs": { "interval": { "count": 5, "unit": "Minute" } } }
  ```
  Resultado:
  - los registros #62 (proyecto 147) y #64 (proyecto 148), "Pendiente por asignar especialista", ya muestran `EncargadoOPPS = est-kreyes@pancanal.com`;
  - se crearon unos 330 segundos después del cambio y **con un ID mayor que el del estado siguiente** ("En revisión", #61 y #63).

  La app ordena por `FechaCambio`, así que se ve bien; cualquier exportación ordenada por ID queda desordenada.
- **`ModificadoPor` no identifica al usuario** (verificado).
  - Viene de `"ModificadoPor": "@triggerBody()?['Editor']?['Email']"`, y todos los cambios de OPPSproyectos los hacen flujos con conexión SharePoint "Embedded" (la del dueño de la conexión).
  - Los 17 registros dicen caejaen@pancanal.com, incluso cambios que la app solo permite a OPPS: ASIGNAR y FINALIZAR exigen `varUserUnidad = "OPPS"` en `lblAccionesInicio.Text`, y caejaen es INI.
  - El usuario real sí queda en `CreadorComentario` de OPPScomentarios (est-kreyes).
- `DiasFaltantes` copia el texto desactualizado. `ComentariosAprobadosRechazados` está vacía en 17/17.
- **Almacenamiento duplicado** (verificado en `adjuntos\`).
  - Los 25 adjuntos suman **14,3 MB**, frente a **8,9 MB** de todo OPPSrepositorio.
  - Por ejemplo, `Ubicación de la maquinaria.pdf` (5,35 MB) está en los registros #48 y #56 además del repositorio.
  - El tamaño crece con (número de cambios de estado) × (tamaño de los archivos).
- **Descripciones con caracteres dañados en SharePoint** (verificado en bytes: `Descripci\303\203\302\263n`): "DescripciÃ³n…", "cambiÃ³…", "DÃ­as…". Las demás listas muestran bien los acentos. Es solo estético.
- **Depende del título.** Seis acciones de dos flujos usan "OPP-S trazabilidad" por título (ver §3), así que renombrar la lista las rompe.

---

### 2.5 OPPStrazabilidad (vacía, sin uso)

- URL `/sites/OPPS/Lists/OPPStrazabilidad` y GUID `4c1eb544-c4c2-4c25-b43a-5ad18a9f3113`. Tiene 0 elementos, una sola columna (`Title`) y una vista ("All Items" con `LinkTitle`).
- Se creó el 2026-10-08 a las 15:01:30Z, 80 minutos antes que "OPP-S trazabilidad". Su `LastItemModifiedDate` es 2026-10-17T00:32:41Z: tuvo actividad hasta el 17/10 (inferido: pruebas borradas).
- **No está conectada a la app** (`DataSources.json`) y **ningún flujo la referencia** (no aparece su GUID ni su título; búsqueda en los 13 JSON).
- **Fuente de confusión:** se llama igual que el flujo "OPPStrazabilidad", que escribe en "OPP-S trazabilidad".
- **Recomendación (decide el usuario):** archivarla o eliminarla. Si no, al menos renombrarla (por ejemplo "zz_OPPStrazabilidad_obsoleta") y poner una descripción. Antes, confirmar que ningún proceso fuera de este respaldo la usa (no verificable).

### 2.6 OPPSdocumentosfinales (vacía, sin uso)

- URL `/sites/OPPS/Lists/OPPSdocumentosfinales` y GUID `7fe66c5f-50bb-469a-bd75-01596354611c`. Tiene 0 elementos y solo `Title`.
- Se creó el 2026-09-15 a las 19:11:41Z, 3 minutos antes que la biblioteca OPPSadjuntosFinales (19:14:59Z). Inferido: fue un primer intento, reemplazado por esa biblioteca. Su `LastItemModifiedDate` es 2026-10-20T11:58:37Z (tuvo actividad hasta el 20/10).
- **Está conectada a la app como origen de datos, pero ninguna fórmula la usa.** Ningún flujo la referencia.
- **Recomendación (decide el usuario):** quitar el origen de datos de la app. Después, archivar o eliminar la lista.

---

### 2.7 OPPSrepositorio (biblioteca de trabajo por proyecto)

- **Identificación:** URL `/sites/OPPS/OPPSrepositorio` y GUID `d0f1b4ee-a9ec-4044-83d3-edec01daae65`.
- **Propósito (verificado):** una carpeta por proyecto con:
  - los originales (PDF o imagen);
  - el `.zip` intermedio que devuelve la conversión de PDF a PNG;
  - una subcarpeta con las páginas `<guid>_<n>.png`;
  - los SVG editados (`<nombre>_img.svg`), cada uno enlazado a su comentario.

**Estructura real**
```
/OPPSrepositorio/<Descripción>_<Conceptual|Final>_<dd_MM_yyyy_HH_mm en UTC>/     ← carpeta (ProyID)
    <original>.pdf  (ProyID, ImgPDF=PDF)
    <original>.zip  (sin ProyID)
    <original>/     ← subcarpeta (sin ProyID)
        <guid>_1.png … <guid>_n.png   (sin ProyID; NameFilter = nombre "amigable")
        <original>_n_img.svg          (ProyID, ImgPDF=IMG, ComentariosImagen)
```

**Quién escribe**
- `OPPScreateFolderProy`: `Create_new_folder`, `Update_file_properties` (ProyID) y `Get_files_(properties_only)` + `For_each` > `Update_file_properties_ProyID`.
- `OPPSpreCreateMultiples`: `Create_file_1_1` / `Create_file_1` y `Update_file_properties_1` / `_2` (`editcreate=create`, `ImgPDF`, `AdjuntosPreliminar=Pendiente`); `For_each` > `Update_file_properties`.
- `OPPScreateMultiples`:
  - disparador `When_a_file_is_created_or_modified_(properties_only)`, con condiciones de no ser carpeta, `AdjuntosPreliminar = 'Pendiente'` y terminar en `.pdf`;
  - acciones `Convert_PDF_to_Image`, `Create_file` (zip), `Create_new_folder`, `Extract_folder` y `Update_file_properties_4` (NameFilter);
  - `For_each` > `Update_file_properties` (ver hallazgo abajo).
- `OPPSpdf`: `Create_file_2` / `Create_file_2_1` y `Update_file_properties` / `_1` (ProyID, `ImgPDF=IMG`, `ComentariosImagen`; `editcreate=editado` en una de las ramas).
- La app: `RemoveIf(OPPSrepositorio, ID = varIDimgReemplazo)` en `scrInicio.Button5.OnSelect`.

**Quién lee**
- **scrInicio:** `Gallery5.Items`, `Gallery5_1.Items`, `Label3_1.Text`, `btnAccion1Inicio` / `btnAccion2Inicio` (`DisplayMode` y `OnSelect`, que llenan `colRevision`), `LookUp(OPPSrepositorio, ID = varImgWithComentario, ThisItem.'Link to item')` y `Button5`.
- **scrEditorImagenFinal_2:** `Timer3.OnTimerStart` (búsqueda por `NameFilter` o por `'Full Path'`), y `btnConfEnviar_2.OnSelect` / `Button1.OnSelect` (comprobación de nombre duplicado).
- **scrEditorPdf:** `Timer6.OnTimerStart` (`'Full Path'`).
- **Flujos:**
  - `OPPStrazabilidad`: `Obtener_archivos_repositorio` (`$filter=ProyIDId eq @{triggerBody()?['ID']}&$top=5000`);
  - `OPPSgetImg`, `OPPSgetPdf` y `OPPSguardadofinal`: por ruta (`GetFileContentByPath`).

**Columnas propias** (ninguna obligatoria ni indexada)

| Interna | Tipo | Opciones / destino | Vacíos | Uso |
|---|---|---|---|---|
| ProyID | Búsqueda | OPPSproyectos.ID; proyecta `ProyID_x003a__x0020_No` y `ProyID_x003a__x0020_Descripcion` | 20/33 | App y flujos. **Las dos proyecciones no se usan** |
| ImgPDF | Texto | Valores usados: "PDF", "IMG" | 25/33 | App (filtros), flujos |
| NameFilter | Texto | Ruta "amigable" de las páginas PNG | 21/33 | Editor (`LookUp(OPPSrepositorio, NameFilter = Label4_3.Text, 'Full Path')`, delegable), OPPScreateMultiples |
| ComentariosImagen | Búsqueda | OPPScomentarios.ID | 30/33 | App y OPPSpdf |
| ComentarioAprobado | Elección | Aprobado, Rechazado | **33/33** | **No se usa en ningún sitio** (ni la app ni los flujos) |
| ComentarioDevueltoINI | Búsqueda | OPPScomentarios.ID | **33/33** | **No se usa en ningún sitio** |
| editcreate | Texto | Valores usados: "create", "editado" | 1/33 | App (`Gallery5.Items`), flujos |
| AdjuntosPreliminar | Elección | Creado, Pendiente | 1/33 | Flujos (disparador de OPPScreateMultiples) |

**Datos:** 9 carpetas y 24 archivos (4 PDF, 4 ZIP, 13 PNG y 3 SVG). Sin `ProyID`: las 4 subcarpetas, los 4 ZIP y los 12 PNG de páginas. `AdjuntosPreliminar` vale "Creado" en 31, "Pendiente" en 1 (el PNG 1626: `OPPScreateMultiples` solo se dispara con `.pdf`, así que las imágenes se quedan en "Pendiente") y está vacío en 1 (carpeta 1625).

**Hallazgo principal: actualización masiva de la biblioteca** (definición verificada; alcance exacto de cada ejecución no verificable)
- En `OPPScreateMultiples`, `Get_files_(properties_only)` solo tiene `"dataset"` y `"table": "d0f1b4ee-a9ec-4044-83d3-edec01daae65"`, sin `folderPath` ni filtro.
- Después de un `Delay` de 1 minuto, el `For_each` actualiza cada elemento devuelto:
  ```
  "item/ProyID/Id": "@items('For_each')?['ProyID/Value']",
  "item/editcreate": "create",
  "item/AdjuntosPreliminar/Value": "Creado"
  ```
- **Evidencia en los datos:**
  - (a) Ningún elemento conserva `editcreate = "editado"`, el valor que escribe `OPPSpdf` en `Update_file_properties_1`: 32/33 dicen "create".
  - (b) Elementos de proyectos distintos tienen `Modified` agrupados en las mismas ventanas: 2026-10-20 14:21:50–14:23:32Z (archivos de los proyectos 144, 145 y 146) y 2026-10-26 18:43:54–18:44:34Z (carpetas y SVG de 144–146 junto con los archivos nuevos de 147).
- **Efectos:**
  - se pierde la distinción creado/editado;
  - se generan versiones nuevas en archivos ajenos al proyecto;
  - la ejecución es proporcional al tamaño de la biblioteca, con riesgo de limitación (throttling) y de cubrir solo la primera página de resultados.

**Otras observaciones**
- **Carpeta en UTC y `No` en hora local** (verificado). Ejemplo: carpeta `Proyecto 1_Conceptual_20_10_2026_14_19` frente a `No` = `Proyecto 1_Conceptual_20_10_2026_09_19`. `OPPScreateFolderProy` crea la carpeta con `formatDateTime(utcNow(),'dd_MM_yyyy_HH_mm')` y el `No` con `addHours(utcNow(), -5)`.
- **`Get_files_(properties_only)` de `OPPScreateFolderProy` apunta a una carpeta que no existe** (inferido; revisar el historial):
  - calcula `folderPath` con hora local y **después** de un `Delay` de 1 minuto: `"folderPath":"@concat(\n    triggerBody()?['text_1'],\n    '_',\n    triggerBody()?['text_7'],\n    '_',\n    formatDateTime(\n        addHours(\n            utcNow(),\n            -5\n        ),\n        'dd_MM_yyyy_HH_mm'\n    )\n)"`;
  - el nombre no coincide con la carpeta creada, así que esa acción y su `For_each` probablemente fallan o no devuelven nada;
  - ocurre después de responder a la app, por lo que el usuario no lo ve.
- **Saltos de ID** en 1591, 1599, 1606, 1615 (SVG rechazado borrado), 1618 (SVG rechazado borrado) y 1622 (temporales o borrados).
- **Índices que faltan:** `ProyID` (filtro HTTP de `OPPStrazabilidad` y filtros de la app) y `NameFilter` (`LookUp` del editor).

---

### 2.8 OPPSadjuntosFinales (biblioteca de entregables finales)

- **Identificación:** URL `/sites/OPPS/OPPSadjuntosFinales` y GUID `3c81d773-0665-4319-a183-aeea95ed40b2`. Descripción en SharePoint: "Librería dedicada al almacenamiento de los adjuntos finales por proyecto."
- **Propósito (verificado):** HTML y PDF de rechazo o consolidado por proyecto, y los SVG finales aprobados (subcarpeta "Adjuntos finales").

**Quién escribe**
- `OPPSguardadofinal`:
  - rama de aprobación: `Create_new_folder_General`, `Create_new_folder_Finales`, `Apply_to_each` > `Create_file` + `Update_file_properties` (4 búsquedas), `Create_file_1` (`…_Consolidado_<yyyyMMdd_HHmmss>.html`) y `Marcar_proyecto_html`;
  - rama de rechazo: `Crear_carpeta_rechazo`, `Guardar_html_rechazo` y `Marcar_proyecto_html_R`.
- `OPPSconsolidadoPDF`:
  - disparador `When_a_file_is_created_(properties_only)`, con la condición `@and(endsWith(toLower(triggerBody()?['{FilenameWithExtension}']), '.html'), or(contains(…, '_Consolidado_'), contains(…, '_Rechazo_')))`;
  - acción `Guardar_pdf_en_biblioteca`.

**Quién lee:** ninguna fórmula de la app. Solo se menciona dentro de un texto HTML en scrInicio, línea 2277.

**Columnas propias**

| Interna | Tipo | Destino | Vacíos | Observación |
|---|---|---|---|---|
| ProyectoId | Búsqueda | OPPSproyectos.ID (proyecta `ProyectoId: Descripcion`) | 6/11 | Solo en los HTML y los SVG; los PDF y las carpetas no la tienen |
| EncargadoINI | Búsqueda | OPPSencargados.ID (proyecta Email) | 9/11 | Solo en los 2 SVG finales |
| EncargadoOPPS | Búsqueda | OPPSencargados.ID (proyecta Email) | 9/11 | Ídem |
| SupervisorOPPS | Búsqueda | OPPSencargados.ID (proyecta Email) | 9/11 | Ídem |

Las 4 columnas proyectadas (`…: Email` y `…: Descripcion`) no se usan.

**Datos:** 3 carpetas y 8 archivos (3 HTML, 3 PDF y 2 SVG). El proyecto 146 está completo (rechazo, consolidado y "Adjuntos finales"). El proyecto 145 solo tiene los archivos de rechazo (ver 2.2).

**Calidad de datos**
- Metadatos incompletos: no se puede filtrar la biblioteca por proyecto de forma fiable.
- Los HTML intermedios (465 KB) se conservan después de convertirlos a PDF.
- La carpeta usa la hora UTC (heredada de la ruta del repositorio) y los archivos usan `No` (hora local) más una marca de tiempo local.

---

### 2.9 Documents (Shared Documents)

| Archivo | ¿Se usa? | Dónde |
|---|---|---|
| `Plantillas/OPPSzip.xlsx` | **Sí, es crítico** | `OPPSconsolidadoPDF` > `Ejecutar_script_zip` (Office Script, `RunScriptProd`) con `"file":"016BTY2DEGWSKR7LEIHZBZVWJ3RR2UEYML"`, que en los metadatos del flujo está mapeado a `"/Plantillas/OPPSzip.xlsx"`. Moverlo, renombrarlo o borrarlo rompe la generación de PDF |
| `Imágenes/canaldepanama.png` | **Sí** | `OPPSguardadofinal` > `Get_file_content_using_path_LogoACP` y `_LogoACP_1`: `"path": "/Shared Documents/Imágenes/canaldepanama.png"` (logo) |
| `Plantillas/Plantilla Consolidación OPPS.docx` (Title "Plantilla Dinamica Power Automate") | No | Ningún flujo ni la app la referencian (búsqueda de ".docx" sin resultados). Probablemente es del diseño anterior |
| `General/Loop paragraph.loop` | No | Artefacto de Teams/Loop |

La app tiene el origen `Documents` conectado sin usarlo. **Recomendación:** documentar y proteger (permisos de edición restringidos) las carpetas `Plantillas` e `Imágenes`, de las que dependen los flujos por ruta o por ID.

### 2.10 Site Assets, Site Pages, Form Templates, Style Library

- **Site Assets:** carpeta "OPPS Notebook" (OneNote del grupo) y `__siteIcon__.png` (13 versiones; modificado el 2026-10-26T12:16:18Z). No los usan la app ni los flujos.
- **Site Pages:** `Home.aspx`. Su `LastItemModifiedDate` es de hoy (20:47:39Z), lo que indica un probable borrado; no se puede verificar qué.
- **Form Templates y Style Library:** vacías, del sistema.

### 2.11 Vistas

Todas las listas OPPS tienen solo su vista predeterminada ("All Items" o "All Documents"), con 30 filas por página y sin filtros. Las bibliotecas tienen además sus vistas ocultas del sistema. Las vistas de `OPPSdocumentosfinales` y `OPPStrazabilidad` solo muestran `LinkTitle`. No hay vistas filtradas que requieran índices.

---

## 3. Relaciones entre listas (diagrama en texto)

**Búsquedas (columna de búsqueda → lista destino.ID).** Ninguna exige integridad referencial: al borrar un elemento de destino, la referencia queda vacía o huérfana.
```
OPPSencargados (61031f68, URL /Lists/OPPSproyectos)
   ◄── ID ── OPPSproyectos.Supervisor_OPPS       (proyecta Email)
   ◄── ID ── OPPSproyectos.Encargado_OPPS        (proyecta Email, valor único)
   ◄── ID ── OPPSproyectos.Encargado_INI         (proyecta Email)
   ◄── ID ── OPPSadjuntosFinales.EncargadoINI    (proyecta Email)
   ◄── ID ── OPPSadjuntosFinales.EncargadoOPPS   (proyecta Email)
   ◄── ID ── OPPSadjuntosFinales.SupervisorOPPS  (proyecta Email)

OPPSproyectos (be121953, URL /Lists/OPPSproyectos1)
   ◄── ID ── OPPSrepositorio.ProyID              (proyecta No, Descripcion; sin uso)
   ◄── ID ── OPPSadjuntosFinales.ProyectoId      (proyecta Descripcion; sin uso)
   ◄·· nº ·· OPP-S trazabilidad.ProyectoID       (Número: relación lógica, sin búsqueda)

OPPScomentarios (c67a28d6)
   ◄── ID ── OPPSproyectos.Comentarios           (búsqueda MÚLTIPLE; solo crece)
   ◄── ID ── OPPSrepositorio.ComentariosImagen
   ◄── ID ── OPPSrepositorio.ComentarioDevueltoINI   (siempre vacía, sin uso)
   ◄·· json ·· OPP-S trazabilidad.AdjuntosJSON[].IdComentario

OPPSrepositorio (d0f1b4ee)
   ◄·· json ·· OPP-S trazabilidad.AdjuntosJSON[].IdRepositorio / Ruta
   ◄·· copia ·· adjuntos de OPP-S trazabilidad ("<IdRepositorio>_<nombre>")

User Information List (oculta)
   ◄── OPPSencargados.Encargado (Persona) ;  OPPScomentarios.CreadorComentario (Persona)

Documents (Shared Documents)
   ◄·· ruta ·· OPPSguardadofinal ("/Shared Documents/Imágenes/canaldepanama.png")
   ◄·· id ··   OPPSconsolidadoPDF ("/Plantillas/OPPSzip.xlsx")

OPPStrazabilidad (4c1eb544) y OPPSdocumentosfinales (7fe66c5f): sin relaciones.
```

**Flujo de datos entre listas** (verificado en las definiciones):
```
srcCrear ─► OPPScreateSupEncargados ─► OPPSencargados (crea o reescribe Seccion)
         ─► OPPScreateFolderProy   ─► OPPSproyectos (Create_item) + carpeta en OPPSrepositorio (hora UTC)
         ─► OPPSpreCreateMultiples ─► archivos en OPPSrepositorio (AdjuntosPreliminar = Pendiente)
                └─(disparador .pdf)─► OPPScreateMultiples ─► PNG/ZIP/subcarpeta + For_each sobre TODA la biblioteca
scrInicio ASIGNAR    ─► OPPScreateSupEncargados + OPPScreateEncargado ─► OPPSproyectos (Encargado_OPPS, "En revisión")
Editor (guardar SVG) ─► OPPSpdf ─► SVG en OPPSrepositorio + comentario en OPPScomentarios + OPPSproyectos.Comentarios
scrInicio FINALIZAR  ─► OPPSfinalizarRevisión ─► OPPSproyectos (Devuelto_OPPS, "Pendiente aprobación" / "…de nueva…")
scrInicio (INI)      ─► Patch OPPScomentarios ─► OPPSguardadofinal ─► OPPSproyectos ("Completado" / "Comentarios rechazados")
                                                                   + .html en OPPSadjuntosFinales
                └─(disparador .html)─► OPPSconsolidadoPDF ─► PDF en OPPSadjuntosFinales + adjunto en OPPSproyectos
                                                           + adjunto y JSON en OPP-S trazabilidad
OPPSproyectos (cualquier cambio de Estado; sondeo cada 1 min) ─► OPPStrazabilidad ─► OPP-S trazabilidad (+ copias de archivos)
```

**Referencias por título o ruta (frágiles):**
- `getbytitle('OPP-S trazabilidad')`: `OPPStrazabilidad` (`Crear_registro_trazabilidad`, `Actualizar_adjuntos_registro`) y `OPPSconsolidadoPDF` (`Buscar_registro_trazabilidad`, `Actualizar_registro_trazabilidad`).
- `table: "OPP-S trazabilidad"` (por título): `Agregar_adjunto` y `Adjuntar_a_trazabilidad`.
- Rutas en Documents: ver 2.9.

---

## 4. Índices y umbral de 5000 elementos

**Índices actuales (verificado, `Indexed=true`):** solo de sistema. Documents tiene `Modified` y `MediaServiceDateTaken`; OPPSrepositorio y Site Assets, `MediaServiceDateTaken`; Site Pages, `FirstPublishedDate` y `Modified`. **Ninguna columna propia de las listas OPPS está indexada.** Los `SchemaXml` de las búsquedas declaran `Indexed="FALSE"`.

**Consultas que fallarían con más de 5000 elementos en la lista** (filtros de servidor sobre columnas sin índice):

| Lista | Consulta | Columna |
|---|---|---|
| OPPSrepositorio | `OPPStrazabilidad` > `Obtener_archivos_repositorio`: `$filter=ProyIDId eq …` | ProyID |
| OPPSrepositorio | `scrEditorImagenFinal_2.Timer3.OnTimerStart`: `LookUp(OPPSrepositorio, NameFilter = Label4_3.Text, 'Full Path')` | NameFilter |
| OPP-S trazabilidad | `scrTrazabilidad.galRegistrosTraza.Items` (ProyectoID, Estado, FechaCambioTexto; orden por FechaCambio) | ProyectoID, FechaCambio |
| OPP-S trazabilidad | `OPPSconsolidadoPDF` > `Buscar_registro_trazabilidad`: `$filter=ProyectoID eq … and Estado eq '…' and Created ge datetime'…'` | ProyectoID |
| OPPSencargados | `App.OnStart` (`Email = Lower(User().Email)`); `OPPScreateSupEncargados` (`Email eq '…'`) | Email |
| OPPSproyectos | Futuro flujo diario (filtrar por Estado o vencimiento) | Estado, Fecha_vencimiento |

**Crecimiento observado:** OPPSrepositorio ≈ 6,6 elementos por proyecto (33/5), trazabilidad ≈ 3,4 por proyecto (17/5) y OPPSproyectos 1 por proyecto. El umbral de 5000 queda lejos, pero crear índices ahora es barato. **El límite de 500 filas de la app llega mucho antes** (§5).

**Índices recomendados** (máximo 20 por lista; crearlos no cambia datos):
1. OPPSrepositorio: `ProyID` y `NameFilter`.
2. OPP-S trazabilidad: `ProyectoID` y `FechaCambio`.
3. OPPSencargados: `Email` (opcionalmente `Seccion`).
4. OPPSproyectos: `Estado` y `Fecha_vencimiento` (para el flujo diario).

---

## 5. Riesgos de delegación y límite de filas para la app

- **Límite configurado** (verificado en `Properties.json`): `"DefaultConnectedDataSourceMaxGetRowsCount": 500`.
- Cuando una fórmula no se delega, la app solo trae las primeras 500 filas (en orden de ID) y filtra localmente. Los elementos nuevos quedan fuera sin aviso.
- Todo lo de esta tabla está **verificado en `AppCheckerResult.sarif`**; la extracción completa está en `D:\ClaudeTemp\OPPS-final\analisis\F_aux\sarif_delegacion.txt`.

| Pantalla.control.propiedad | Lista | Aviso del comprobador | Fragmento literal | Efecto |
|---|---|---|---|---|
| `scrInicio.lblEstadoInicio_1.Text` | OPPSproyectos | `InOpRhs` ×3, `Filter` | `User().Email in 'Encargado_OPPS: Email'.Value` | Contadores calculados sobre los primeros 500 proyectos. Además cuenta estados inexistentes ("Próximo a vencer", "Vencido") |
| `scrInicio.Gallery2.Items` | OPPSproyectos | `Lower`, `Filter` | `Lower('Encargado_INI: Email'.Value) = Lower(User().Email) \|\| Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) \|\| Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)`; `Year(Created) = …`; `Sort(…, Dias_Faltantes, SortOrder.Ascending)` | Pasados 500 proyectos, los nuevos desaparecen del inicio. El orden por `Dias_Faltantes` es de texto (§6) |
| `scrInicio…btnAccion1Inicio.DisplayMode` | OPPSrepositorio | `InOpRhs`, `Filter` | `ProyID.Value = Text(ThisItem.ID) && ".svg" in Lower('File name with extension')` | FINALIZAR se deshabilita sin motivo cuando los SVG del proyecto quedan fuera de las primeras 500 filas |
| `scrInicio…btnAccion2Inicio.DisplayMode` | OPPSrepositorio | `EndsWith`, `LookUp` | `EndsWith(Lower('File name with extension'), ".svg")` | Ídem |
| `scrInicio…btnAccion1Inicio.OnSelect` y `btnAccion2Inicio.OnSelect` (`colRevision`), `ctnComentarios.Gallery5_1.Items`, `ctnComentarios.Label3_1.Text` | OPPSrepositorio | `OpNotSupportedByService(Not)` | `ProyID.Value = Text(varIDproySeleccionado) && !IsBlank(ComentariosImagen)` | El panel de revisión de INI omite archivos |
| `scrEditorImagenFinal_2.Timer3.OnTimerStart` | OPPSrepositorio | `OpNotSupportedByColumn("Full Path")`, `LookUp` | `LookUp(OPPSrepositorio, 'Full Path' = Label4_2.Text, 'Full Path')` | El editor no encuentra la ruta y no carga la imagen de archivos recientes |
| `scrEditorPdf.Timer6.OnTimerStart` | OPPSrepositorio | `OpNotSupportedByColumn("Full Path")` | `LookUp(OPPSrepositorio, 'Full Path' = Label5.Text, 'Full Path')` | Ídem para PDF |
| `scrEditorImagenFinal_2…btnConfEnviar_2.OnSelect` y `…Button1.OnSelect` | OPPSrepositorio | `Lower`, `Filter` ×2 y **error de tipos Texto/Número** | `ProyID.Value = varProyIDeditado && Lower('File name with extension') = Lower(b & "_img.svg")` | La comprobación de nombre duplicado no es fiable. El comprobador marca que `ProyID.Value` (texto) se compara con un número |
| `scrInicio.Container6.Container7.Gallery5.Items` | OPPSrepositorio | **Error de tipos Texto/Número ×3** | `ProyID.Value = varIDproySeleccionado` | El comprobador lo marca como error (nivel "Medium"); el efecto en ejecución no se puede verificar. Comparar con `Text(ThisItem.ID)` como en `btnAccion1Inicio`, o usar `ProyID.Id` |
| `scrInicio.ctnComentarios.Container7_1.Button3.OnSelect` | OPPScomentarios | `OpNotSupportedByColumn(ComentariosImagen.Id)` | `LookUp(OPPScomentarios, ID = Fila.ComentariosImagen.Id, Comentario)` dentro de `ForAll` | Riesgo bajo (búsqueda por ID) |
| 8 propiedades con `CountRows(Gallery.AllItems)` | — | `CountRowsGalleryAllItems` | — | Solo rendimiento (usar `AllItemsCount`) |

**Además:**
- **Falsos positivos por subcadena.** `in` se usa como "contiene" sobre una búsqueda de valor único (`Encargado_OPPS`, `Mult=FALSE`). Por ejemplo, `"kreyes@pancanal.com" in "est-kreyes@pancanal.com"` es verdadero, así que un usuario `kreyes@…` vería los proyectos de `est-kreyes@…`. Es un riesgo real con el patrón "est-" de las cuentas; no se puede verificar si existen esos pares de cuentas.
- **Fórmulas delegables, sin aviso:** `App.OnStart` (`LookUp` por Email), `srcCrear.ComboBox1.Items` y `ComboBox1_1.Items` (Choice `=`), `scrTrazabilidad.galRegistrosTraza.Items` y los `LookUp` por ID.

**Mitigaciones de datos sugeridas** (verificar en Studio que desaparezca el aviso):
- comparar búsquedas por `.Id` (por ejemplo `ProyID.Id = varIDproySeleccionado`) en lugar de `.Value` o `Text()`;
- no aplicar `Lower`, `in` ni `EndsWith` sobre columnas: guardar el tipo de archivo en una columna propia (ya existe `ImgPDF`; se puede añadir un valor "SVG" o una columna Sí/No como `TieneComentario`);
- localizar archivos por ID o por `NameFilter` (indexada) en lugar de `'Full Path'`;
- en `Gallery2`, comparar las búsquedas de personas por ID (`Supervisor_OPPS.Id = varMiId || Encargado_OPPS.Id = varMiId || Encargado_INI.Id = varMiId`, obteniendo `varMiId` en `OnStart`) y sustituir `Year(Created) = …` por un rango de fechas;
- subir el límite de filas a 2000 solo como paliativo.

---

## 6. Columnas de tipo inadecuado

### 6.1 `OPPSproyectos.Dias_Faltantes`: Texto → debería ser Número

Evidencia (verificado):
1. **Ordena mal.** `Gallery2.Items` termina con `Dias_Faltantes, SortOrder.Ascending` y, al ser texto, el orden actual es `146("22") < 145("52") < 147("53") < 148("67") < 144("9")`. El más urgente aparece último.
2. **Conversiones en cada fila:** `Value(Coalesce(ThisItem.Dias_Faltantes, "0"))` en `Subtitle3_10.Color`, `Progress1_1.Value` y `Progress1_1.ProgressColor`.
3. **Nadie lo recalcula.**
   - Solo se escribe al crear: `OPPScreateFolderProy` > `Create_item` con `"item/Dias_Faltantes": "@triggerBody()?['text_6']"`.
   - Ese valor viene de `srcCrear`, que envía `Text(varDiasFaltantes)` calculado en `DatePicker1.OnChange` con `DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)`.
   - Hoy el proyecto 144 dice "9" y faltan 3 días; el 145 dice "52" y faltan 46.
   - Los correos muestran ese valor viejo como "Días Restantes": `@{outputs('Get_item')?['body/Dias_Faltantes']}` en `OPPScreateEncargado` y `OPPSfinalizarRevisión`.
4. **El flujo existente `OPPSdiasfaltantes` no sirve tal como está** (definición verificada; nunca ejecutado o fallido: no verificable):
   - el disparador es manual (`"kind":"Button"`), no programado;
   - compara texto con número: `"lessOrEquals": ["@items('For_each')?['Dias_Faltantes']", 5]` y `"equals": ["@items('For_each')?['Dias_Faltantes']", 1]`;
   - resta sobre texto: `"item/Dias_Faltantes": "@sub(items('For_each')?['Dias_Faltantes'],1)"`;
   - comprueba "no devuelto" con `"equals": ["@items('For_each')?['Devuelto_OPPS']", ""]`, que no es verdadero cuando el valor es nulo;
   - **escribe en Estado** `"Vencido"` y `"Próximo a vencer"`, que no son opciones y además sustituirían el estado del flujo de trabajo (romperían ASIGNAR, FINALIZAR y COMENTARIOS);
   - usa `"$top": 6000`, por encima de 5000.
5. **Sin máximo.** La app solo exige un mínimo (`varDiasFaltantes < 5` → error). No hay máximo de 21 días, y 4 de 5 proyectos lo superan.

**Recomendación:** columna Número (0 decimales).
- **Opción A (más segura):** crear una columna nueva (por ejemplo `DiasRestantes`), llenarla con el flujo diario y migrar la app y los correos; después retirar la de texto (decide el usuario).
- **Opción B:** cambiar el tipo en SharePoint. Hoy todos los valores son numéricos, pero `Coalesce(ThisItem.Dias_Faltantes, "—")` y el envío de texto desde los flujos tendrían que ajustarse. Probar primero en una copia.

### 6.2 Otras columnas

| Columna | Tipo actual | Problema | Sugerencia |
|---|---|---|---|
| `OPP-S trazabilidad.DiasFaltantes` | Texto | Copia del texto desactualizado | Número (como "foto") |
| `OPP-S trazabilidad.Estado` | Texto | Admite variantes que no coinciden con la opción | Normalizar al vocabulario de la opción (o columna Elección con las mismas opciones) |
| `OPP-S trazabilidad.FechaCambioTexto` y `FechaHoraCambioTexto` | Texto | Duplican `FechaCambio`; la descripción dice que son "para filtros delegables" | Aceptable. Alternativa: rango sobre `FechaCambio` indexada |
| `OPPSrepositorio.editcreate` | Texto | Valores fijos ("create" / "editado"); `OPPScreateMultiples` los sobrescribe | Elección, y corregir la sobrescritura |
| `OPPSrepositorio.ImgPDF` | Texto | Valores fijos ("PDF" / "IMG") | Elección (y quizá "SVG") |
| `OPPScomentarios.EstadoAnterior` | Texto | Copia de `AprobadoRechazado` | Elección o retirar (redundante) |
| `OPPSproyectos.Seguimiento` | Texto | Valor fijo | Actualizar en cada flujo o retirar |
| `OPPSproyectos.No` | Texto | "Numeración única" sin unicidad | Exigir valores únicos (requiere índice), si el negocio lo pide |
| `OPPSproyectos.Recibido_OPPS` y `Devuelto_OPPS` | Fecha | Una se escribe en UTC y la otra en local | Usar la misma regla: `addHours(utcNow(), -5)` o `convertTimeZone` |
| `OPPSproyectos.Fecha_vencimiento` | Fecha | Llega como `Text(DatePicker1.SelectedDate)`, que depende de la configuración regional | Enviar `Text(DatePicker1.SelectedDate, "yyyy-mm-dd")` |
| `OPPSencargados.Email` | Texto | Clave sin índice y sin normalizar desde el flujo | Índice y `toLower()` en `Create_item_OPPS` / `Create_item_INI` |

---

## 7. Listas, columnas y archivos sin uso o duplicados

**Listas**
- **"OPPStrazabilidad" (vacía) frente a "OPP-S trazabilidad" (en uso):**

  | | OPP-S trazabilidad (EN USO) | OPPStrazabilidad (SIN USO) |
  |---|---|---|
  | URL | `/Lists/OPPS trazabilidad` | `/Lists/OPPStrazabilidad` |
  | GUID | 1f7b6195-a666-40fe-8dcf-144f2df55883 | 4c1eb544-c4c2-4c25-b43a-5ad18a9f3113 |
  | Elementos | 17 | 0 |
  | Columnas propias | 24 + Title obligatorio | Solo Title |
  | App | Origen `'OPP-S trazabilidad'` (scrTrazabilidad) | No conectada |
  | Flujos | OPPStrazabilidad, OPPSconsolidadoPDF (por título) | Ninguno |

  Recomendación (decide el usuario): archivar o eliminar la vacía. **No** renombrar ni borrar "OPP-S trazabilidad".
- **OPPSdocumentosfinales (vacía):** conectada a la app sin uso y sin flujos. Recomendación (decide el usuario): quitarla de la app y archivarla o eliminarla.

**Orígenes de datos de la app**
- `Documents`: sin uso en fórmulas. Se puede quitar de la app; no se debe borrar la biblioteca, porque la usan los flujos.
- `OPPScomentarios_1`: duplicado de `OPPScomentarios`. Unificar cambiando sus 6 referencias.
- `OPPSadjuntosFinales`: sin uso en fórmulas. Quitar si no se piensa mostrar los finales en la app.

**Columnas sin uso** (recomendación: documentar o retirar; decide el usuario):
- `OPPSrepositorio.ComentarioAprobado` y `ComentarioDevueltoINI` (vacías 33/33 y sin referencias);
- las proyecciones `ProyID: No` y `ProyID: Descripcion` (OPPSrepositorio);
- las cuatro proyecciones de OPPSadjuntosFinales;
- `Title` en OPPSproyectos, OPPScomentarios y OPPSencargados;
- `OPPSproyectos.ComentariosAprobadosRechazados`: la app la lee, pero nadie la escribe. Hay que decidir si un flujo debe escribirla (por ejemplo `OPPSguardadofinal`) o si se retira.

**Archivos sin uso o intermedios**
- `Documents/Plantillas/Plantilla Consolidación OPPS.docx` y `Documents/General/Loop paragraph.loop`.
- El adjunto `__sitelogo__CP_ver_600px.png` del elemento 1 de OPPSencargados.
- Los 4 ZIP de OPPSrepositorio (1,06 MB).
- Los 3 HTML de OPPSadjuntosFinales (465 KB).

**Datos duplicados**
- Adjuntos de la trazabilidad (14,3 MB, copias de archivos del repositorio).
- Comentarios huérfanos (71 y 74).

---

## 8. Implicaciones para los cambios pedidos (vista SharePoint)

1. **Flujo diario de Dias_Faltantes y avisos**
   - No escribir en `Estado`. Si se quiere marcar el plazo, usar una columna aparte (por ejemplo `EstadoPlazo`, Elección: En tiempo / Próximo a vencer / Vencido) o calcularlo en la app.
   - Usar una columna numérica (§6.1).
   - Para que el flujo no repita avisos si se ejecuta dos veces o se reintenta, añadir columnas de control, por ejemplo `SemanasAvisadas` (Número), `FechaUltimoAviso` (Fecha) y `AvisoUltimaSemanaEnviado` (Sí/No).
   - Calcular los días en fecha local: `Fecha_vencimiento` se guarda como `…T05:00:00Z` (medianoche UTC-5). Los flujos actuales usan `addHours(utcNow(), -5)`.
   - Filtrar `Estado ne 'Completado'` y crear índices en `Estado` y `Fecha_vencimiento`.
   - La actualización diaria **no** creará registros de trazabilidad, porque `Condicion_cambio_de_Estado` solo actúa si cambió `Estado` (`ColumnHasChanged/Estado`). Sí disparará una ejecución diaria del sondeo de `OPPStrazabilidad` por cada proyecto y añadirá una versión diaria por proyecto. Además, el siguiente registro de trazabilidad tomará como `ModificadoPor` la cuenta del flujo diario.
   - **"Máximo 3 semanas":** limitarlo al crear la planta (`srcCrear.DatePicker1`, máximo `Today() + 21`). Decidir qué hacer con los 4 proyectos actuales que superan 21 días.
2. **Asunto [ESI] y enlace a la app:** no afecta a SharePoint. Los correos seguirán mostrando el valor viejo de `Dias_Faltantes` en "Días Restantes" hasta que exista el punto 1.
3. **Zoom en el editor:** no afecta a SharePoint. La carga de la imagen depende de `LookUp(OPPSrepositorio, 'Full Path' = …)`, que no se delega (§5).
4. **Símbolos nuevos y renombrados:** ninguna columna de SharePoint guarda nombres de símbolos. Los SVG ya guardados conservan el texto antiguo en su leyenda; por ejemplo, `Solicitud de entrada_1_img.svg` contiene `C&#225;mara fija - Exterior`. No hace falta migrar datos; los archivos históricos mantendrán las etiquetas antiguas.
5. **`btnActualizarInicio_2` solo para OPPS:** depende de que `varUserUnidad` sea fiable (ver riesgo de varias filas en 2.1).
6. **Combo de personas para Admin:**
   - Hoy no hay filas Admin, así que habrá que crearlas a mano en SharePoint.
   - Las personas con proyectos salen de las 3 búsquedas de OPPSproyectos hacia OPPSencargados. Hoy solo los IDs 6 (est-kreyes) y 1 (caejaen) tienen proyectos.
   - Antes de dar de alta Admins hay que corregir los riesgos 1–3 de 2.1, porque `OPPScreateSupEncargados` les quitaría el rol.
   - Recomendación de modelo: columna `EsAdmin` (Sí/No) en OPPSencargados, en lugar de un valor de `Seccion`.
7. **Copia del editor con símbolos móviles:** no afecta a SharePoint.
8. **YAML de pantallas:** no aplica a este análisis.

---

## 9. Recomendaciones priorizadas

> Ninguna recomendación implica borrar sin decisión del usuario. Donde se sugiere eliminar, es solo una propuesta.

**Prioridad 1 (integridad de datos; antes o junto con los cambios pedidos)**
1. **Unificar los valores de Estado.** En `OPPSfinalizarRevisión` > `Update_item`, escribir la opción existente `"Pendiente de aprobación posterior a rechazo"`, o agregar la variante usada como opción (decide el usuario). Opcional: normalizar los registros #53 y #59 de la trazabilidad.
2. **No usar Estado para el vencimiento.** No reutilizar `OPPSdiasfaltantes` tal cual. Si se conserva la idea, separar el plazo del estado (§8.1) y corregir `lblEstadoInicio_1.Text`.
3. **Limitar `OPPScreateMultiples`** a la carpeta del archivo que lo disparó: añadir `folderPath` en `Get_files_(properties_only)` o filtrar por `AdjuntosPreliminar eq 'Pendiente'`. Hoy reescribe metadatos de toda la biblioteca.
4. **Rol Admin.**
   - Modelarlo en una columna aparte (`EsAdmin`) o, como mínimo, cambiar `App.OnStart` para priorizar OPPS e INI y calcular `varEsAdmin` por separado.
   - Hacer que `OPPScreateSupEncargados` busque y actualice solo filas de la sección correspondiente (`Email eq '…' and Seccion eq 'OPPS'`) y que no actualice si no hay cambios.
5. **`Dias_Faltantes` numérico** más el flujo diario (§6.1 y §8.1), con columnas de control de avisos.

**Prioridad 2 (escalabilidad y confiabilidad)**

6. Crear índices: OPPSrepositorio (`ProyID`, `NameFilter`), OPP-S trazabilidad (`ProyectoID`, `FechaCambio`), OPPSencargados (`Email`) y OPPSproyectos (`Estado`, `Fecha_vencimiento`).
7. Hacer delegables las fórmulas sobre OPPSrepositorio (`'Full Path'`, `in`, `EndsWith`, `!IsBlank`, `Lower`) y `Gallery2.Items`. Corregir los errores de tipo Texto/Número (`ProyID.Value = varIDproySeleccionado`, `ProyID.Value = varProyIDeditado`). Ver §5.
8. **Trazabilidad:**
   - tomar los datos de la "foto" del disparador o de la versión del cambio, no del estado actual tras la espera de 5 minutos;
   - registrar al usuario real (pasar `Lower(User().Email)` desde la app a los flujos y guardarlo en una columna nueva, por ejemplo `UsuarioCambio`);
   - no copiar en cada cambio los originales sin modificar: ya existe la ruta y el ID en `AdjuntosJSON`; copiar solo lo nuevo (SVG o PDF generados).
9. Revisar el historial de ejecuciones de:
   - `OPPSguardadofinal` (2026-10-26 ≈18:38Z, proyecto 145 sin consolidado);
   - `OPPScreateFolderProy` (`Get_files_(properties_only)` con una ruta que no existe);
   - `OPPSdiasfaltantes` (si alguna vez se ejecutó).

**Prioridad 3 (limpieza y orden; decide el usuario)**

10. Quitar de la app los orígenes sin uso (`OPPSdocumentosfinales`, `Documents` y, si no se usará, `OPPSadjuntosFinales`) y unificar `OPPScomentarios_1` con `OPPScomentarios`.
11. Archivar o eliminar `OPPStrazabilidad` y `OPPSdocumentosfinales` (o renombrarlas como obsoletas). Recomendación, no acción.
12. Retirar o documentar las columnas sin uso: `ComentarioAprobado`, `ComentarioDevueltoINI` y las proyecciones. Decidir el destino de `ComentariosAprobadosRechazados` (que un flujo la escriba o retirarla).
13. Actualizar descripciones:
    - `Seccion`: incluir Admin;
    - `Estado`: no depende del vencimiento;
    - las de "OPP-S trazabilidad": corregir el texto dañado.
14. Nombrar las carpetas de OPPSrepositorio con la misma hora que `No` (o guardar `No` como metadato), para que coincidan carpeta y proyecto.
15. Normalizar el correo a minúsculas en `OPPScreateSupEncargados` (`toLower(triggerBody()?['text'])`) y en la app (`Lower(cmbPersonaNueva_1.Selected.Mail)`).
16. Corregir `srcCrear.ComboBox1_1.SearchFields` (hoy `["ComplianceAssetId"]`) por `["NombreEncargadoINI"]`.
17. Unificar el vocabulario de aprobación (Aprobar/Rechazar, Aprobado/Rechazado, Aprobados/Rechazados).
18. Documentar y proteger `Documents/Plantillas/OPPSzip.xlsx` y `Documents/Imágenes/canaldepanama.png`, de los que dependen los flujos.
19. Revisar la conservación de comentarios rechazados: hoy `Button5.OnSelect` los borra. Valorar marcarlos como reemplazados en lugar de borrarlos, si el negocio quiere el historial también en OPPScomentarios.
20. Valorar borrar los intermedios (ZIP y HTML) una vez generados los productos finales. Recomendación.

---

## 10. No verificable desde el respaldo / preguntas abiertas

- Historial de ejecuciones de los flujos: no consultado; el encargo era analizar el respaldo en modo solo lectura. Afecta a: `OPPSdiasfaltantes` (¿se ejecutó alguna vez? ¿falló?), `OPPScreateFolderProy` (`Get_files_(properties_only)`), `OPPSguardadofinal` (proyecto 145) y el alcance real de cada `For_each` de `OPPScreateMultiples`.
- Si los IDs de comentarios borrados (72, 77) los limpió SharePoint o los quitó `OPPSpdf` al releer y reescribir `Comentarios` con `union`.
- El comportamiento en ejecución de las comparaciones Texto/Número que marca el comprobador (`Gallery5.Items`, `btnConfEnviar_2`, `Button1`).
- La zona horaria del sitio (inferida UTC-5 por los valores `T05:00:00Z`), el límite de versiones de cada lista y los permisos del sitio y de las listas: no forman parte del inventario.
- Qué elementos se borraron hoy de OPPSencargados (20:50:52Z) y de Site Pages (20:47:39Z).
- Si existen apps o procesos fuera de este respaldo que usen `OPPStrazabilidad`, `OPPSdocumentosfinales`, la plantilla `.docx` o las columnas marcadas como "sin uso".
- Para el equipo: ¿el rol Admin solo consulta (lectura) o también debe poder actuar como OPPS o INI? La respuesta define si basta una columna `EsAdmin` o hacen falta varias filas por persona.
- Para el equipo: ¿se quieren corregir retroactivamente los 4 proyectos con más de 21 días y los estados "Pendiente de nueva aprobación…" de la trazabilidad?

---

## Anexo A. Método y archivos auxiliares

Scripts de solo lectura (Node) y sus salidas, en `D:\ClaudeTemp\OPPS-final\analisis\F_aux\`:

| Archivo | Qué hace |
|---|---|
| `esquemas.mjs`, `esquemas2.mjs` (→ `esquemas2_salida.txt`), `atributos.mjs` | Columnas propias: tipo, opciones, búsquedas, obligatoriedad, índices, atributos XML (`Format`, `ShowField`, `Mult`…) |
| `ocultos.mjs` | Campos ocultos no base, unicidad, obligatorios, `Title`/`LinkTitle` |
| `vistas.mjs` | Vistas, consultas y campos |
| `traz.mjs`, `biblio.mjs` | Resumen de elementos de la trazabilidad y de las bibliotecas |
| `flujos_sp.mjs` (→ `flujos_sp_salida.txt`) | Acciones de SharePoint de cada flujo, con lista y parámetros |
| `uso_columnas.mjs` | Matriz de uso de cada columna en los `.pa.yaml` y los flujos (aproximada cuando los nombres coinciden entre listas) |
| `calidad.mjs` (→ `calidad_salida.txt`) | Nulos, valores distintos, duplicados, coherencias, orden por texto, desfase de la trazabilidad, `Modified` agrupados |
| `msapp_20261026\` | Contenido extraído del `.msapp` (solo para leer `DataSources.json`, `Properties.json` y `AppCheckerResult.sarif`) |
| `sarif_delegacion.txt` | Avisos de delegación y de tipos del comprobador, por control y propiedad |

Nota: la primera versión de `esquemas2.mjs` perdía los atributos XML por un problema de escape en la expresión regular. Los atributos citados en este informe salen de `atributos.mjs`, que los lee correctamente.
