# Replicar o continuar «Marcaciones» con Claude Code

## 1. Contexto mínimo

- 16 flujos de producción «CorrectExcel+Message v6 HTTP AUTO \<sección\>» (entorno **IN_Prod**) revisan a diario las
  marcaciones de Teams Shifts. Generan un Excel por período en la biblioteca «Prueba Marcaciones» (sitio
  InventariodeEquipo) y preguntan por Teams al colaborador y al supervisor.
- Los 16 flujos comparten los mismos **Office Scripts** del OneDrive de la cuenta propietaria. Cambiar un script
  afecta a las 16 secciones a la vez.
- La app «Documentos de Marcaciones» sirve para consultar y programar. El flujo de cada sección lee la configuración de
  la lista SupervisoresMarcaciones (Recurrencia, ProximaMarcacion y Supervisor).
- Todo está descrito en `DOCUMENTACION\marcaciones.md`: reglas R1–R9, columnas de `AutoTable`, tarjetas, fallos e IDs.
  **Léalo antes de tocar nada.**

## 2. Requisitos del equipo

| Tema | Detalle |
|---|---|
| Cuenta | Los flujos, la app y los scripts son de la cuenta de trabajo propietaria (ver «Datos internos» del inventario). Claude no elige cuentas ni escribe contraseñas |
| MCP `power-automate` | Servidor propio en `C:\Users\FABLAB\mcp-servers\power-automate\server.mjs` (copia en `..\04_Flujos_Varios\_HERRAMIENTAS\mcp-power-automate`). Inicio de sesión: `node login.mjs`. El token queda en `%USERPROFILE%\.power-automate-mcp\token.json` y **nunca se copia** |
| Node.js | Los scripts `.mjs` no usan paquetes npm (npm no funciona en la red: FortiGate intercepta TLS). Importan `lib.mjs` del MCP para obtener el token |
| TypeScript | `simular.mjs` usa la copia local `D:\ClaudeTemp\tsc\node_modules\typescript` (también para `tsc --strict` de los Office Scripts) |
| Python | 3.12 con `py` (no `python`). pip bloqueado por el proxy |
| Disco | C: casi lleno: todo el trabajo en `D:\ClaudeTemp\marcaciones\<tarea-fecha>\` |
| SharePoint | No hay acceso directo (el CLI de M365 no tiene appId). Se lee y escribe con **flujos temporales** (`FUENTE\herramientas\flujo_temporal.mjs`) que se crean, se ejecutan una vez y se borran |

Las rutas de los scripts están escritas a mano: `D:/ClaudeTemp/...` y
`file:///C:/Users/FABLAB/mcp-servers/power-automate/lib.mjs`. Si se mueven, hay que ajustarlas.

## 3. Pasos exactos

### 3.1 Editar los 16 flujos (patrón usado el 14/10 y el 23/11)

1. **Respaldo y descarga**, solo lectura:
   - Un flujo: `pa_get_flow` con `environment` = IN_Prod, `flow` = id y `output_dir` = `D:\ClaudeTemp\marcaciones\<tarea>\original`.
   - Los 16 a la vez: `node FUENTE\correccion-2026-11-23\descargar.mjs`, después de cambiar `DIR`.
2. **Transformar con un script**, nunca a mano. Use `transformar.py` como modelo: hace `assert` sobre la expresión
   original de cada flujo y se detiene si no coincide. Sale a `modificado\`.
3. **Comparar**: `py diff.py` muestra solo los cambios y revisa que los paréntesis estén balanceados.
4. **Confirmar con el usuario** qué se publica y en qué flujos. Sin su «sí» explícito no se publica.
5. **Publicar** cada flujo con `pa_update_flow` (`flow` = id, `file_path` = `modificado\<sección>.json`). El MCP
   guarda antes un respaldo en `modificado\respaldos\`.
6. **Verificar**:
   - `node verificar.mjs` vuelve a descargar y compara con lo preparado.
   - `pa_list_flows` confirma la fecha de modificación.
   - Al día siguiente, `pa_list_runs` por sección.

### 3.2 Ver por qué falló una ejecución

- `pa_list_runs` lista las ejecuciones; `pa_get_run` muestra el resultado de cada acción.
- **`pa_get_run` solo muestra la última iteración de un bucle.** Para ver cada iteración:
  `node FUENTE\reintentos-2026-10-14\reps.mjs <entorno> <flujo> <run> <acción>`. Consulta
  `/runs/{id}/actions/{acción}/repetitions`. Los `inputsLink`/`outputsLink` son SAS y se piden **sin** cabecera Bearer.

### 3.3 Cambiar un Office Script (patrón del 02/12)

1. Leer los scripts vigentes con `node leer_scripts.mjs`. Usa un flujo temporal y guarda `*.original.osts/.ts`.
2. Editar el `.ts` y comprobarlo con `tsc --strict`. Los tipos mínimos de Excel están en `excelscript*.d.ts`.
3. Probar en local:
   - `node prueba_bordes.mjs`: casos sintéticos sobre `simular.mjs`.
   - `node prueba_semana.mjs`: una semana real descargada.
4. Probar en Excel Online con `node prueba_excel.mjs`. Crea un flujo temporal que:
   - copia la plantilla a una carpeta de prueba;
   - corre los 5 scripts de preparación;
   - carga filas reales;
   - corre Fórmulas y el script nuevo en una copia;
   - devuelve la tabla.

   Después se limpia con `limpiar_prueba.mjs`.
5. Con el «sí» del usuario, publicar con `node aplicar.mjs`. Reemplaza el contenido del **mismo archivo y el mismo id**
   y lo lee de vuelta. Luego verificar con `verificar_produccion.mjs`.

### 3.4 App «Documentos de Marcaciones»

No está en una solución. Los cambios se entregan como YAML de pantalla completa para pegar en Power Apps Studio. La base
es `ENTREGABLE\app_Documentos_de_Marcaciones\Src\*.pa.yaml`, pero antes hay que descargar la versión publicada
actual, porque puede haber cambiado después del 23/10. App.OnStart se entrega en un `.txt` sin el `=` inicial.

## 4. Prompt sugerido

```text
Lee README.md, REPLICAR_CON_CLAUDE.md y DOCUMENTACION\marcaciones.md de esta carpeta (proyecto «Marcaciones»,
flujos CorrectExcel+Message v6 HTTP AUTO en IN_Prod). Responde en español.
Reglas: trabaja en D:\ClaudeTemp\marcaciones\<tarea-fecha>; descarga primero la versión viva de los flujos con
pa_get_flow (solo lectura) y no partas de las copias de este repositorio; transforma con un script con asserts,
muéstrame el diff y NO publiques (pa_update_flow) ni cambies estados (pa_set_flow_state) sin mi confirmación.
Nunca toques Get_Teams_TimeCards_INI-PY. Si hace falta leer SharePoint/OneDrive, usa flujos temporales y bórralos.
Lo que necesito ahora es: <describa el cambio o el fallo, con la sección y la fecha de la ejecución>.
Al terminar dime qué flujos cambiaste, dónde quedó el respaldo y cómo verificarlo mañana.
```

## 5. Decisiones de diseño, lecciones y errores a evitar

- **Get_Teams_TimeCards_INI-PY no se toca nunca** (orden del usuario). Si falla, solo se informa.
- **`retryPolicy` no reintenta errores 4xx.** Ejemplo: 400 «Graph API is unable to open the workbook» cuando el libro
  está ocupado. Por eso cada `Update_a_row*` tiene, además, `Delay_15min_<acción>` (si falla o vence) y
  `<acción>_Reintento` (una copia).
- **Excel devuelve `""` en las celdas vacías**, así que `coalesce(x,'0')` no basta antes de `float()`. Use
  `if(empty(trim(string(coalesce(x,'')))),'0',string(x))` (C2). Otras expresiones (`Wrkd-Break`, `LessThat8Hrs`…)
  aún no tienen esa guarda.
- **Sin correo de supervisor o sin ProximaMarcacion, el flujo no arranca (C1).** Antes, INIE-SM e INIC-AR fallaban a
  diario y quedaron suspendidos.
- **La revisión solo recorre filas con `Date`** (`Filtrar_filas_con_fecha`, C5). `Delay_7` corre aunque falle la
  pre-revisión (C4).
- **DayOff ya no borra la fila con descanso y sin salida** (pedido: «que no se pierdan registros»). Completa
  *Clock Out Time* con:
  - el fin de turno;
  - la hora de entrada, si entró después del fin del turno;
  - entrada + duración habitual, si no tenía turno.

  Deja una nota en *Notes*. Las filas del 2.º descanso (las crea Fórmulas) se siguen borrando.
- La plantilla `marcacionesTemplate.xlsx` **no trae la tabla `AutoTable`**: la crean Script7, Idioma, Idcolumn,
  DíasLibres y Duplicados antes de agregar filas.
- Un archivo abierto en Excel Online queda **«locked for shared use»** varios minutos y no se puede mandar a la
  papelera. Espere antes de limpiar.
- **El secreto de Graph está dentro de la acción HTTP de cada flujo.** No lo imprima, no lo copie a archivos
  compartidos ni a este repositorio. Aquí está reemplazado por `<OMITIDO_POR_SEGURIDAD…>`. Para restaurar, parta de la
  versión viva, no de estas copias.
- INIO-CE nunca procesa (su `Condition_5` compara `varFechaProgramada` cuando aún está vacía). Se dejó así hasta que
  el usuario decida.
- Pruebas con datos de personas: los correos y las tarjetas de prueba van solo a la dirección que indique el usuario.
  Los flujos temporales se borran al terminar.

## 6. Cómo verificar que quedó bien

1. `pa_list_flows` (IN_Prod): los flujos tocados tienen la fecha nueva y siguen *Started*.
2. Volver a descargar un flujo y comparar `definition` con lo preparado. Debe ser igual: así se comprobó el 03/12 con
   INIE-DM.
3. Al día siguiente:
   - `pa_list_runs` de cada sección tocada: *Succeeded*, o *Running* el lunes en las secciones semanales, porque
     esperan tarjetas.
   - Si alguna falla, revisar las iteraciones con `reps.mjs`.
4. Para un script: el `.osts` leído de vuelta es igual al probado y tiene el mismo id (lo imprime `aplicar.mjs`). Luego
   revisar el Excel de la siguiente corrida de una sección semanal.
