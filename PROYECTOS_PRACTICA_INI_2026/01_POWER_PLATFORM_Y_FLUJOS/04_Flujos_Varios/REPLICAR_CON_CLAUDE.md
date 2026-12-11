# Replicar o continuar los «Flujos varios» con Claude Code

## 1. Contexto mínimo

Son cinco trabajos independientes de Power Automate:

- **LM_VMO** (IN_DevTest);
- **TICKETS_SAA** (IN_Prod);
- **OBS calendario** (IN_Prod);
- **Correos por Mail** (cambio en 11 flujos de OPP-S y Entregables);
- **Asig_RMCID** y **Asig_RMCID_Terminado** (IN_Prod).

Todos pertenecen a la cuenta de trabajo propietaria. Se editan con el servidor MCP propio `power-automate` y, cuando
hace falta leer o escribir en SharePoint, OneDrive o Graph, con **flujos temporales** que se crean, se ejecutan una vez
y se borran. Lea primero el `README.md` de la subcarpeta del flujo que va a tocar.

## 2. Requisitos del equipo

| Tema | Detalle |
|---|---|
| MCP `power-automate` | `C:\Users\FABLAB\mcp-servers\power-automate\server.mjs` (copia en `_HERRAMIENTAS\mcp-power-automate`). Se registra en Claude Code como servidor stdio: `node C:\Users\FABLAB\mcp-servers\power-automate\server.mjs`. Herramientas: `pa_list_environments`, `pa_list_flows`, `pa_get_flow`, `pa_update_flow`, `pa_set_flow_state`, `pa_list_runs`, `pa_get_run` |
| Sesión | `node login.mjs [correo]` abre el navegador (cliente público de Azure CLI, PKCE) y guarda el token en `%USERPROFILE%\.power-automate-mcp\token.json`. **Ese archivo es secreto**: no se copia ni se muestra. Claude no elige cuentas ni escribe contraseñas: el usuario inicia la sesión |
| Entornos | IN_Prod `9abd7fc3-6832-e290-b7fb-b9274ab38415`; IN_DevTest `e42f9227-da75-e921-a616-9693cdb45315` |
| Node.js | Sin npm: FortiGate intercepta TLS y npm falla. Los scripts usan solo módulos nativos y `fetch` |
| Python | 3.12 con `py`; pip bloqueado |
| Disco | C: casi lleno. Trabajar en `D:\ClaudeTemp\<proyecto>\` y pasar `output_dir` en D: a `pa_get_flow` |
| SharePoint directo | No hay: el CLI de M365 no tiene appId. No intentar reutilizar tokens de otras herramientas, porque fue bloqueado |

## 3. Pasos exactos para editar un flujo

1. Descargar la versión viva:
   `pa_get_flow(environment=<entorno>, flow=<id o nombre>, output_dir="D:\ClaudeTemp\<proyecto>\<fecha>")`.
2. Editar el JSON **con un script** (`.cjs`/`.py`) que compruebe la forma original antes de cambiarla. Modelos:
   - `01_LM_VMO\FUENTE\construir.cjs`;
   - `02_TICKETS_SAA\FUENTE\definicion.cjs`;
   - `05_Asig_RMCID\FUENTE\2026-10-23\modificar_asig.cjs`;
   - `03_OBS_Calendario_Cumpleanos\FUENTE\generar.py`;
   - `04_Correos_Power_Automate\FUENTE\transformar.py`.
3. Mostrar el diff al usuario y **pedir confirmación**.
4. Publicar con `pa_update_flow(environment, flow, file_path)`. El MCP guarda antes un respaldo en una carpeta
   `respaldos\` junto al archivo.
5. Verificar:
   - volver a descargar y comparar `definition`;
   - `pa_list_flows` muestra la fecha nueva;
   - probar con una ejecución.
6. Activar o apagar un flujo (`pa_set_flow_state`) también requiere confirmación del usuario.

### Probar sin tocar producción

- `_HERRAMIENTAS\flujo_temporal.mjs` exporta `ejecutarTemporal({env, nombre, actions, resultado,
  connectionReferences})`. Crea un flujo `TEMP_<nombre>` con disparador de recurrencia, lo ejecuta, devuelve la salida
  de la acción «Resultado» y lo borra. También exporta `spGet` (SharePoint REST) y `graph` (Graph vía Outlook
  HttpRequest).
- Los disparadores **PowerAppV2 o manuales no se pueden llamar con estos tokens** (devuelven 401/403). Para probarlos,
  haga una copia temporal que reciba la entrada por un Compose.
- `pa_get_run` solo muestra la **última iteración** de un bucle. Para verlas todas, use
  `/runs/{id}/actions/{acción}/repetitions`, con un script como `..\03_Marcaciones_CorrectExcel_v6\FUENTE\reintentos-2026-10-14\reps.mjs`.
  Los enlaces `inputsLink`/`outputsLink` son SAS y se piden sin Bearer.

## 4. Prompt sugerido

```text
Lee README.md y REPLICAR_CON_CLAUDE.md de 04_Flujos_Varios y el README de la subcarpeta <01_LM_VMO | 02_TICKETS_SAA |
03_OBS_Calendario_Cumpleanos | 04_Correos_Power_Automate | 05_Asig_RMCID>. Responde en español.
Reglas: trabaja en D:\ClaudeTemp\<proyecto>; descarga la versión viva con pa_get_flow (no partas de las copias del
repositorio); cambia el JSON con un script, enséñame el diff y NO publiques (pa_update_flow) ni cambies el estado
(pa_set_flow_state) sin mi confirmación. Las pruebas que lean SharePoint van en flujos temporales que borras al final;
los correos de prueba solo a la dirección que yo te indique.
Lo que necesito ahora es: <describa el cambio>.
Al terminar dime qué publicaste, dónde quedó el respaldo y cómo comprobarlo.
```

## 5. Decisiones de diseño y lecciones (de las memorias)

- **Respaldo antes de publicar y confirmación del usuario siempre**: son flujos de producción.
- **LM_VMO**:
  - solo crea, nunca edita;
  - recorre VMO por orden de ID, de uno en uno, para comparar con las claves recién creadas;
  - sin pausas;
  - el nombre se limpia de «Nombre del proyecto:».
- **TICKETS_SAA**:
  - el modelo falla a menudo: hay reintentos tras 15 y 30 min, tanto al consultar el modelo como al escribir el
    Excel (que puede estar abierto);
  - use `results[0].tables[0].rows`, no `firstTableRows`;
  - el script no toca el Excel si cambian los encabezados;
  - `Todo_actualizado` fuerza *Failed* para que el fallo se vea.
- **OBS**:
  - Adobe exporta a 72 ppp (px CSS × 0,75): para 3840×2160 la página mide 5120×2880;
  - **nada transparente**: pasa por CMYK y apaga los colores;
  - verifique la cabecera PNG (24 bytes) antes de dar por buena la imagen;
  - se reutiliza el Office Script CrearZipHtml de OPP-S: si OPP-S cambia ese libro, revise este flujo.
- **Correos (Mail V3)**:
  - sin Importance ni ReplyTo;
  - un solo adjunto;
  - `cc` nunca `null` (usar `''`);
  - 100 correos por día y 5 cada 5 min por conexión;
  - enlace de baja obligatorio.
- **Asig_RMCID**:
  - la espera de la tarjeta de Teams debe ser `OpenApiConnectionWebhook`;
  - las imágenes inline solo funcionan enviando por Graph (borrador + send), no con SendEmailV2;
  - se procesa solo el primer correo de cada conversación, porque los filtros RE:/FW: descartaban correos válidos.
- **Git Bash convierte los argumentos que empiezan por `/sites/…` en rutas de Windows.** Escríbalos dentro del script o
  use `MSYS_NO_PATHCONV=1`.
- Si un flujo temporal queda sin borrar, bórrelo con permiso. Hoy queda **TEMP_Leer_TICKETS** en IN_Prod.

## 6. Cómo verificar que quedó bien

1. `pa_list_flows`: fecha de modificación nueva y estado *Started*.
2. Descargar otra vez y comparar `definition` con lo preparado.
3. Ejecución real:
   - LM_VMO: `control.mjs`. Una segunda corrida debe crear 0 registros.
   - TICKETS: `probar.mjs`. Revisar el número de filas y que el refresco haya arrancado.
   - OBS: `ejecutar_real.mjs` con `MesAGenerar`. Abrir el PNG y comprobar que mide 3840×2160.
   - Asig_RMCID: un correo de prueba acordado con el usuario.
4. `pa_list_runs` al día siguiente: la ejecución programada salió *Succeeded*.
