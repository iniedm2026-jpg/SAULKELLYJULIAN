# OPP-S — Revisión de flujos y de la app (IN_Prod)

- **Fecha:** 26/10/2026.
- **Entorno:** IN_Prod (`9abd7fc3-6832-e290-b7fb-b9274ab38415`).
- **Alcance:** los 13 flujos OPPS, la app OPP-S (`de1315a7-d3c1-4c5d-9a23-28e31de2af5c`) y las listas del sitio https://pancanal.sharepoint.com/sites/OPPS.
- **Respaldo previo:** `D:\FLUJOS OPPS\backup final` (listas con esquema, pantallas, `.msapp`, flujos y paquete importable). Las instrucciones de restauración están en `LEEME_RESPALDO.md`.

---

## 1. Verificación de la última versión

| Elemento | Versión verificada | ¿Cambió después del respaldo? |
|---|---|---|
| App OPP-S | `20261026T175905Z` (publicada el 26/10/2026 a las 17:59 UTC) | No. Volví a consultarla al terminar y sigue siendo la última. |
| 13 flujos OPPS | Fecha de última modificación de cada uno (tabla 2) | No. La fecha actual de cada flujo coincide con la del respaldo. |

Todas las pantallas entregadas se generaron **a partir de esa versión** de la app.

## 2. Inventario de flujos

Resultado de las 10 últimas ejecuciones, consultado el 26/10/2026.

| Flujo | Disparador | Última modificación | Últimas 10 ejecuciones | Situación |
|---|---|---|---|---|
| OPPScreateFolderProy | Power Apps (Crear planta) | 07/10/2026 | **10 con error** | Corregido en esta entrega (ver 3.1) |
| OPPScreateEncargado | Power Apps (Asignar especialista) | 25/09/2026 | 10 correctas | Correo: asunto [ESI] y enlace nuevo |
| OPPSfinalizarRevisión | Power Apps (Finalizar revisión) | 09/10/2026 | 10 correctas | Correo: asunto [ESI], enlace nuevo, tabla reparada y estado válido (ver 3.3) |
| OPPSconsolidadoPDF | Archivo nuevo en OPPSadjuntosFinales | 09/10/2026 | 10 correctas | Correos: asunto [ESI] y enlace nuevo |
| OPPSguardadofinal | Power Apps (Aprobar / rechazar) | 09/10/2026 | 9 correctas, **1 con error** | Corregido en esta entrega (ver 3.2) |
| OPPScreateSupEncargados | Power Apps (alta de encargados) | 09/10/2026 | 10 correctas | Corregido: ya no reescribe filas Admin (ver 3.4) |
| OPPStrazabilidad | Elemento creado o modificado en OPPSproyectos | 08/10/2026 | 10 correctas | Sin cambios |
| OPPScreateMultiples | Archivo creado o modificado en OPPSrepositorio | 01/10/2026 | 10 correctas | Sin cambios; recomendación 4.2 |
| OPPSpreCreateMultiples | Power Apps (subida de adjuntos) | 29/09/2026 | 10 correctas | Sin cambios |
| OPPSpdf | Power Apps (guardar edición) | 25/09/2026 | 10 correctas | Sin cambios |
| OPPSgetImg | Power Apps (cargar imagen en el editor) | 25/09/2026 | 10 correctas | Sin cambios |
| OPPSgetPdf | Power Apps (cargar PDF) | 25/09/2026 | 10 correctas | Sin cambios |
| OPPSdiasfaltantes | Botón manual | 14/09/2026 | Sin ejecuciones | **Recomendación: desactivarlo** (ver 4.1) |
| **OPPSdiasFaltantesDiario** (nuevo) | Recurrencia diaria, 6:00 a. m. de Panamá | — | — | Nuevo en esta entrega |

## 3. Problemas encontrados y corregidos en esta entrega

### 3.1 OPPScreateFolderProy terminaba siempre con error

- **Síntoma:** las 10 últimas ejecuciones terminaron en "Failed".
- **Causa (verificada en la ejecución del 26/10):** la carpeta del proyecto se crea con la hora UTC (`…_18_48`), pero un minuto después `Get_files_(properties_only)` la buscaba con la hora de Panamá (`…_13_49`). El resultado era "Folder Not Found" (404).
- **Corrección:** se eliminaron las 3 acciones finales (`Delay`, `Get_files_(properties_only)` y `For_each`). Solo volvían a asignar el ProyID a los archivos de la carpeta, cosa que ya hace `OPPSpreCreateMultiples`.
  - **No se corrigió la ruta a propósito.** La revisión adversarial confirmó un efecto colateral: si esas acciones funcionaran, modificarían el PDF recién subido mientras todavía está "Pendiente". Eso dispararía otra vez `OPPScreateMultiples` y una segunda conversión con Adobe, que es un conector de pago.
  - Con el cambio, la ejecución termina correctamente después del correo.
- **También en este flujo:**
  - `Recibido_OPPS` se guarda con la fecha de Panamá. Antes se guardaba con la fecha UTC, así que entre las 19:00 y las 23:59 quedaba el día siguiente.
  - El correo muestra la fecha de vencimiento guardada en SharePoint con el formato dd/MM/yyyy, sin depender del formato que envía la app.

### 3.2 OPPSguardadofinal: un proyecto quedó "Completado" sin consolidado ni correo

- **Síntoma:** el proyecto 145 ("Proyecto 2") está en estado Completado, pero no tiene documento consolidado ni se envió el correo de completado.
- **Causa (verificada en la ejecución del 26/10/2026, 18:38 UTC):**
  - La app envió `"Comentario": null` para una imagen aprobada sin comentario.
  - El esquema de `Parse_JSON` exigía que `Comentario` fuera texto. La validación falló **después** de que `Update_item_Completado` ya había cambiado el estado a Completado.
- **Corrección:** en `Parse_JSON` y `Parse_JSON_1`, `Comentario` admite null y deja de ser obligatorio. Solo se usa dentro de `@{...}`, donde un nulo se muestra vacío.
- **Prueba:** ejecuté en un flujo temporal el esquema nuevo con la entrada real que había fallado. Resultado: correcto, y el comentario vacío se muestra como "".
- **Recuperación del proyecto 145 (opcional):** cuando el flujo corregido esté publicado, se puede reenviar la ejecución fallida `08584085669558790271188526178CU10`. Eso genera el consolidado y envía el correo de completado a los participantes.

### 3.3 Correos de cambio de estado

- Los 6 correos de los 4 flujos ahora:
  - empiezan con **[ESI]**;
  - llevan el enlace vigente de la app;
  - tienen un botón "Abrir la aplicación OPP-S".
- **2 de esos correos llevaban a la app antigua "OPPS"** (`8d040485-…`): el de OPPScreateEncargado y el de la rama "No" de OPPSfinalizarRevisión. Ahora llevan a OPP-S.
- Además se corrigió en el HTML:
  - la tabla de responsables dañada del correo de OPPSfinalizarRevisión (le faltaba la fila del especialista);
  - un color de borde inválido (`#d9cd9d9`), en 4 correos.
- **OPPSfinalizarRevisión escribía un estado que no es opción de la columna:** "Pendiente de **nueva** aprobación posterior a rechazo". Ahora escribe la opción definida, "Pendiente de aprobación posterior a rechazo".
  - La app ya acepta las dos variantes en todas sus fórmulas.
  - El filtro por estado (`Combobox2`) y la pantalla de trazabilidad solo encuentran la opción definida.

### 3.4 OPPScreateSupEncargados podía quitar el rol Admin

- **Causa:** buscaba "la primera fila con ese correo" y le reescribía `Seccion` como OPPS o INI. Una fila Admin habría pasado a OPPS o INI.
- **Corrección:** ambas búsquedas agregan `and (Seccion eq 'OPPS' or Seccion eq 'INI')`. Las filas Admin no se tocan nunca.
- **Prueba de solo lectura con el mismo conector:**
  - caejaen → fila 1 (INI);
  - est-kreyes → fila 6 (OPPS);
  - un correo inexistente → 0 filas.

## 4. Problemas previos que NO se cambiaron (recomendaciones)

1. **OPPSdiasfaltantes (manual).**
   - Escribe "Vencido" o "Próximo a vencer" en `Estado`. Esto reemplaza el estado del proceso, y la app deja de mostrar las acciones de cada unidad.
   - Además hace `sub()` sobre una columna de texto.
   - El flujo diario nuevo lo reemplaza sin tocar `Estado`. **Recomendación:** desactivarlo para que nadie lo ejecute por error.
2. **OPPScreateMultiples** actualiza los metadatos de **toda** la biblioteca OPPSrepositorio en cada ejecución:
   - `Get_files_(properties_only)` no tiene carpeta;
   - el resultado es `editcreate = "create"` y `AdjuntosPreliminar = "Creado"` en todos los archivos.

   **Recomendación:** limitarlo a la carpeta del archivo que lo disparó.
3. **Orden de acciones en OPPSguardadofinal.** El estado pasa a Completado o Comentarios rechazados **antes** de generar los documentos, así que si la generación falla el estado ya cambió. Con la corrección 3.2 desaparece la causa conocida. Aun así, conviene mover la actualización del estado al final.
4. **Delegación y límite de 500 filas** en OPPSrepositorio y en la galería principal (detalle en el análisis de SharePoint, §5).
5. **Textos de los correos de OPPSfinalizarRevisión.** El texto de la rama "Sí" y el de la rama "No" parecen intercambiados. Es una interpretación: confírmelo antes de cambiarlo.
6. **`varEdición` nunca vuelve a `false`.** Después de salir del editor con "< Pantalla de Inicio", la siguiente edición en la misma sesión deja el nombre de destino deshabilitado y guarda con el sufijo `.svg` en lugar de `_img.svg`. Hay que confirmar si es intencional.
7. **"Deshacer" del editor no deshacía formas.** `btnDeshacer_3` primero guardaba la tinta actual del lápiz como un trazo (aunque estuviera vacía) y después quitaba el último trazo, que era el que acababa de guardar. En la práctica solo descartaba la tinta sin fijar: nunca quitaba formas, símbolos ni trazos ya fijados.
   - **Corregido el 27/10/2026** con el editor en una sola pantalla: un historial (`colDeshacer`) deshace la última forma agregada o el último movimiento. Con el lápiz funciona igual que antes. Detalle en `03_Editor_unico.md`.

## 5. Revisión adversarial de la entrega

Las pantallas y los flujos de esta entrega se sometieron a una revisión independiente en dos rondas. Cada hallazgo lo revisó un segundo agente que intentaba refutarlo.

- **Confirmados y corregidos:**
  - El efecto colateral de corregir la ruta en `OPPScreateFolderProy` (ver 3.1).
  - La tinta del lápiz sin fijar al cambiar a un símbolo: con zoom, quedaba desplazada.
  - La detección del símbolo tocado en la copia Mover: un rectángulo o una flecha dibujados después "tapaban" a los símbolos de dentro.
  - El lápiz de la copia Mover conservaba tinta de una visita anterior.
  - Los proyectos creados con 5 a 7 días de plazo no recibían el aviso de última semana. Tampoco lo recibían si se perdía la primera ejecución después de crearlos (segunda ronda).
- **Refutados (sin cambio):**
  - Orden de la galería con fecha vacía: con la semántica de esta app, `DateDiff` con un valor en blanco devuelve blanco. Aun así, se reforzó con `If(IsBlank(...))`.
  - Ancho de la barra de zoom: el botón se movió de todos modos al panel derecho.
  - Recorte de los deslizadores con posiciones negativas.
  - Valor de las reglas recortado por el zoom.
  - Recordatorios semanales que no se reenvían si se pierde la ejecución de ese día: es una limitación del diseño, documentada en el LEEME.
- **Segunda ronda, solo de los cambios finales:**
  - App: 0 hallazgos. Se verificaron la detección del toque, el botón nuevo, la ayuda de Mover, `App.OnStart`, el orden de Inicio y el combo INI.
  - Flujos: 1 hallazgo confirmado y corregido (el aviso de última semana citado arriba).

## 6. Actualización del 27/10/2026: editor en una sola pantalla

- El usuario pegó en Studio y publicó las pantallas de esta entrega (versión `20261027T132840Z`, 8:31 a. m. de Panamá). Hizo además ajustes propios: la lista de símbolos del editor, posiciones en `scrInicio`, el texto del combo Admin y rellenos en `srcCrear`. Ninguno se pierde: solo se vuelve a entregar el editor, y se generó a partir de la versión actual.
- A pedido del usuario, la función "Mover con el mouse" pasó al editor normal y se activa al agregar o elegir cualquier objeto. La copia `scrEditorImagenMover` se elimina. El encabezado dice "Editor de Imágenes - OPP-S".
- Diseño, verificación y límites: `03_Editor_unico.md`.
- Por la tarde, el usuario pegó el editor en su borrador (`20261027T171010Z`) y pidió que "Crear nuevo proyecto" (`btnActualizarInicio_2`) se vea **solo para INI**, en vez de solo para OPPS como se pidió el 26/10. `App.OnStart` calcula `varEsINI` igual que los otros roles, y el botón usa `Visible = varEsINI`. Generador: `scripts/onstart_ini.py`.
- También por la tarde, el combo de Admin pasó a listar a todos los encargados (`scripts/inicio_combo_admin.py`). El usuario publicó todo a las 13:17 (`20261027T181702Z`).
- Al final de la tarde pidió cambios en el editor: la leyenda como objeto (se mueve y cambia de tamaño con el mouse), que tocar un símbolo active Mover y flechas para el tamaño del símbolo. Detalle en `03_Editor_unico.md`, §6.

El análisis completo de listas y bibliotecas está en `01_Analisis_SharePoint_OPPS.md`.
