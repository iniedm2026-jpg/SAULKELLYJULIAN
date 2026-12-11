# Replicar o continuar «Gestión de Entregables v2» con Claude Code

## 1. Contexto mínimo

- App de lienzo **GestionEntregables** (id `3d28b61a-4e7b-4830-a461-8f3e474c3913`) en el entorno **IN_Prod**
  (`9abd7fc3-6832-e290-b7fb-b9274ab38415`). No está en una solución.
- Sitio SharePoint `https://pancanal.sharepoint.com/sites/ENTgestionEntregables`: listas `ENTentregables`,
  `ENTencargados`, `ENThistorial`, `ENTproyectos`, `ENTversiones`, `ENTcomentarios` (id `74362fc8…`) y biblioteca
  `ENTrepositorio`.
- 10 flujos ENT* (todos los de la app y los automáticos). Propietario de la app y de los flujos: cuenta `caejaen`.

| Flujo | Id | Disparador | Qué hace |
|---|---|---|---|
| ENTcrearEntregable | ddf0e08e | Power Apps V2 (14 parámetros) | Crea carpeta, archivo, versión V1 y el registro |
| ENTreemplazarArchivo | de9460f5 | Power Apps V2 | Sube una versión nueva y avisa por correo |
| ENTnotificarEstado | 4ef9434a | Elemento creado o modificado | Correo en cada cambio de estado o de nivel |
| ENTtrazabilidad | 555a429d | Elemento creado o modificado | Historial campo por campo en `ENThistorial` |
| ENTrecordatorioSemanal | ebed5a33 | Recurrencia diaria 7:00 | Recordatorio cada 7 días en el mismo estado |
| ENTnotificarComentario | 458bb688 | Elemento creado (`ENTcomentarios`) | Correo si el comentario es «Correo prioridad alta» |
| ENTnotificarEquipo | d51491aa | Elemento creado (`ENTencargados`) | Aviso de alta de editor, gerente o informado (si `NotificarAlta`) |
| ENTagregarEquipo, ENTcrearProyecto | 198e65ec, 95509885 | Power Apps V2 | De la v1; siguen conectados, no se tocaron |
| ENTsetupSharePoint | b8ec6110 | Botón | Creó el esquema de la v1 (no volver a ejecutarlo) |

Diseño funcional completo (roles, estados, nombres de archivo, columnas): `DOCUMENTACION/diseno.md`. Historial de
decisiones: `DOCUMENTACION/notas_de_sesion_entregables-v2.md`.

## 2. Requisitos del equipo

| Tema | Detalle |
|---|---|
| Disco | C: casi lleno: trabajar en `D:\ClaudeTemp\Entregables` (rutas fijas en los scripts) |
| Python | 3.12 con `py` (no `python`). PyYAML (generadores), Pillow y PyMuPDF (`fitz`, manual). **pip bloqueado** por el proxy |
| Node.js | v26. **npm bloqueado** (el FortiGate intercepta TLS): los `.mjs` no usan paquetes, solo `fetch` y `WebSocket` nativos |
| .NET | SDK 8 y el paquete `Microsoft.PowerFx.Interpreter` 1.8.1 ya en la caché NuGet del equipo (`~\.nuget\packages`) |
| MCP | Servidor propio `power-automate` (`C:\Users\FABLAB\mcp-servers\power-automate\`, sesión con `login.mjs`, token en `%USERPROFILE%\.power-automate-mcp\token.json`). Los scripts importan su `lib.mjs` (`getAccessToken`, `loadToken`). No está en el repositorio |
| SharePoint | No hay acceso directo (el CLI de M365 no tiene appId). Se usa un **flujo temporal** (`flujo_temporal.mjs`) que se crea, se ejecuta y se borra |
| Navegador | Edge sin ventana (PDF del manual, capturas por CDP en el puerto 9222) y Firefox con BiDi (puerto 9223) |

Para que los scripts funcionen sin tocar rutas, copie el contenido así:

```text
FUENTE/generadores/*            → D:\ClaudeTemp\Entregables\
FUENTE/ent_bind/*               → D:\ClaudeTemp\Entregables\ent_bind\
FUENTE/manual/*                 → D:\ClaudeTemp\Entregables\manual\
FUENTE/dependencias/OPPS-final_scripts/*    → D:\ClaudeTemp\OPPS-final\scripts\   (yaml_utils.py, verificar_pfx.py, zip.mjs)
FUENTE/dependencias/FLUJOS-OPPS_herramientas/* → D:\ClaudeTemp\FLUJOS-OPPS\herramientas\
FUENTE/dependencias/portadas/*  → D:\ClaudeTemp\portadas\
```

`verificar_pfx.py` necesita además el comprobador `PfxCheck` de OPP-S compilado en
`D:\ClaudeTemp\OPPS-final\pfx_check\bin\Release\net8.0\PfxCheck.exe` (está en el proyecto OPP-S de esta misma categoría).

## 3. Pasos exactos

### 3.1 Partir siempre de lo publicado (solo lectura)

```bash
cd /d/ClaudeTemp/Entregables
node respaldar_apps.mjs  respaldo_AAAA-MM-DD   # app publicada + versiones + pantallas .pa.yaml (y el último borrador si es posterior)
node respaldar_flujos.mjs respaldo_AAAA-MM-DD  # todos los flujos ENT* / Entregables de los 3 entornos (tarda varios minutos)
```

El usuario publica con sus propios ajustes de diseño (por ejemplo renombró `ctn*_1` en `scrCrearEnt` y cambió anchos en
`scrbuscar` el 07/12). **La base es la pantalla publicada, no la salida de los generadores** `app_inicio.py`,
`app_crear.py`, `app_detalle.py` (esos generaron la v2 del 19-23/11 y ya no coinciden con lo publicado).

### 3.2 Cambiar una pantalla

1. Escribir un generador de **reemplazos exactos** sobre la pantalla publicada, como `app_buscar.py`: lee
   `.../pantallas_publicada_<versión>/scrX.pa.yaml`, aplica cada reemplazo (debe existir una sola vez) y escribe
   `borradores/scrX.pa.yaml` con `newline="\n"`.
2. Validar:
   ```bash
   py -c "import sys; sys.path.insert(0,'D:/ClaudeTemp/OPPS-final/scripts'); import yaml_utils as u; t=open('borradores/scrX.pa.yaml',encoding='utf-8').read(); d,c,p=u.validar(t,'scrX'); print(len(c),'controles',p, u.validar_esquema(d))"
   py D:/ClaudeTemp/OPPS-final/scripts/verificar_pfx.py borradores/scrX.pa.yaml       # sintaxis Power Fx
   py ent_bind/extraer.py borradores/scrX.pa.yaml ent_bind/scrX.json                   # nombres y tipos
   ent_bind/bin/Release/net8.0/PfxBind.exe ent_bind/scrX.json                          # (compilar antes: dotnet build -c Release ent_bind)
   ```
   `ent_bind/Program.cs` modela las listas y los flujos de Entregables; si hay columnas, colecciones o variables
   nuevas, declararlas ahí. Da falsos errores con DropShadow, TextMode, Live, tarjetas de formulario y columnas usadas
   como identificadores (`AddColumns(..., Etiqueta, ...)`).
3. Entregar la pantalla **completa** (raíz `Screens:`) para que el usuario la pegue en Power Apps Studio. `App.OnStart`
   va en un `.txt` sin el `=` inicial. El usuario pega y publica; las pantallas no se publican por API.
4. Después de publicar, volver a descargar (3.1) y revisar `AppCheckerResult.sarif` dentro del `.msapp`: ahí está la
   causa de cada error que muestra Studio.

### 3.3 Cambiar un flujo (producción: confirmar siempre)

1. `pa_get_flow` (MCP `power-automate`) con `output_dir` en `D:\ClaudeTemp\Entregables\...`.
2. Editar el JSON (o un script que lo transforme y que se pueda repetir) y mostrar al usuario el cambio.
3. **Pedir confirmación** y solo entonces `pa_update_flow` (guarda respaldo previo automático). Lo mismo para
   `pa_set_flow_state`.
4. Probar con una ejecución real o reenviando una corrida: `node reenviar_corrida.mjs <flowId> <runId>`; revisar con
   `pa_list_runs` / `pa_get_run` (dentro de un bucle solo se ve la última iteración).

Flujos nuevos: `generar_flujos.mjs` (definiciones) y `publicar.mjs crear|ejecutar|ver|borrar <Nombre>`. Ojo:
`generar_flujos.mjs` produce la versión del 19/11 con Outlook; la vigente usa el conector Mail (cambio del 23/11 hecho
con `D:\ClaudeTemp\correos_pa\transformar.py`).

### 3.4 Cambiar SharePoint

`node esquema_sp.mjs plan` muestra lo que haría; `node esquema_sp.mjs aplicar` crea columnas y la lista
`ENTcomentarios` solo si faltan (idempotente) mediante un flujo temporal. **Requiere aprobación del usuario.** Si el
usuario prefiere hacerlo él, entregar un CSV con la línea `ListSchema=` (como los de `DATOS/`, generados con
`csv_listas.mjs`).

### 3.5 Regenerar el manual

```bash
cd /d/ClaudeTemp/Entregables/manual
py manual_ent.py            # capturas/ → img/*.jpg y manual.html
bash _pdf.sh                # Edge sin ventana → Manual_nuevo.pdf e imprime en qué página cae cada sección
```

Revisar que las anclas sigan en `#page=5` (Inicio y Búsqueda), `#page=8` (Crear) y `#page=10` (Detalle); si cambian,
ajustar el `Launch(...#page=N)` de los íconos de información de cada pantalla. Subir con `node subir_manual.mjs`
(partes de múltiplos de 3 bytes que se unen concatenando su base64; un flujo admite como máximo 1 MB de definición).

## 4. Prompt sugerido

```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta (Gestión de Entregables v2, app de Power Apps + 10 flujos ENT*
en IN_Prod, sitio ENTgestionEntregables). Responde en español.
Antes de cambiar nada: descarga en solo lectura la app publicada y los flujos (respaldar_apps.mjs y
respaldar_flujos.mjs en D:\ClaudeTemp\Entregables\respaldo_<fecha>) y compáralos con ENTREGABLE/ de esta carpeta.
Parte SIEMPRE de la pantalla publicada, con un generador de reemplazos exactos; valida con yaml_utils, verificar_pfx y
ent_bind, y entrégame la pantalla completa (.pa.yaml, LF) para pegar en Studio, con la ruta exacta del archivo.
No publiques flujos, no los actives ni apagues y no toques SharePoint sin mi confirmación explícita.
Lo que necesito ahora es: <describa el cambio>.
```

## 5. Decisiones de diseño y lecciones aprendidas

- **`supportcolumnnamesasidentifiers = true`:** `AddColumns` exige el identificador (`Orden`), no el texto `"Orden"`.
  Fue parte de los 115 errores de la primera publicación (23/11).
- **`Set(var, Blank())` sin tipo en `OnStart`** da error: inicializar con un valor del tipo correcto.
- Si cambia la firma de un flujo (ENTcrearEntregable pasó de 10 a 14 parámetros), hay que **quitarlo y volver a
  agregarlo** en Studio; una lista nueva (`ENTcomentarios`) también hay que agregarla como origen de datos.
- La causa real de los errores tras publicar está en **`AppCheckerResult.sarif`** del `.msapp` descargado.
- La app usa `powerfxv1 = false` y límite de 500 filas. `'Folder path'` de `ENTrepositorio` no sirve para filtrar (no
  delegable y con otro formato que `CarpetaRuta`); filtrar `ENTversiones` por `EntregableID` (delegable).
- Correos de texto en listas como `";a@x;b@x;"` en minúsculas, para buscar con `";" & yo & ";" in campo`.
- En `ENTcomentarios` la versión se llama `VersionArchivo` porque `Version` choca con la columna del sistema.
- Ejecutar dos veces `ENTsetupSharePoint` creó columnas duplicadas «…0». `esquema_sp.mjs` busca cada columna con
  `$filter=InternalName eq '…'` (no por un GET fallido: un fallo transitorio creó `ResponsableActualEmails0`).
- **Conector Mail (`SendEmailV3`)**, desde el 23/11, en vez de Outlook de `caejaen`: rechaza `cc: null` (400); usar `''`.
  No tiene Importancia (el asunto lleva «IMPORTANTE - »), admite un solo adjunto, 100 correos cada 24 h y 5 cada 5 min
  por conexión (compartida con OPP-S), y cada correo trae un enlace de baja que no se puede quitar.
- Correos omitidos a propósito: `NotificarAlta = false` al crear y comentarios «En la app».
- **Capturas sin iniciar sesión:** nunca elegir cuentas ni escribir contraseñas. Para Power Apps sirve una copia del
  perfil de Edge (con Edge cerrado del todo, o por instantánea VSS con `D:\ClaudeTemp\EdgeSesion\copiar_perfil_vss.ps1`;
  caduca en ~24 h) abierta con `--remote-debugging-port=9222`; se captura en Studio en vista previa (Escape sale).
  Firefox: copia del perfil con `-no-remote` y `bidi.mjs` con vigilante (si se corta, «Maximum number of active
  sessions»). Con la pantalla al 110 %, `cdp.mjs` multiplica el recorte por `devicePixelRatio`. Los perfiles copiados
  tienen cookies: no versionarlos y borrarlos al terminar.
- Desde Git Bash no pasar rutas `/sites/...` como argumentos (las convierte en rutas de Windows); escribirlas en el
  script o usar `MSYS_NO_PATHCONV=1`.
- Los círculos numerados del manual son verdes (#1A7F45): el usuario no quiere rojo, naranja ni amarillo porque
  parecen errores. Portada con `aplicar_portada.py` (ojo: también reescribe el generador del manual de OPP-S).
- Forma de trabajo pedida: respaldo antes de cambiar; no publicar ni tocar SharePoint sin aprobación; al terminar,
  aviso corto con la ruta exacta del archivo, sin documentación extra.

## 6. Cómo verificar que quedó bien

1. Descargar de nuevo (3.1) y comparar las pantallas publicadas con lo entregado (`diff`): solo deben cambiar las líneas
   esperadas (más los ajustes que haga el usuario en Studio).
2. `AppCheckerResult.sarif` sin resultados de fórmula (la versión 20261207T163824Z tiene 256 avisos, todos de
   accesibilidad, delegación o variables sin uso).
3. `respaldar_flujos.mjs` debe listar los 10 flujos en *Started*; revisar las últimas corridas de los modificados.
4. Prueba de punta a punta en la app con un entregable de prueba (crear, enviar a revisión, observaciones, aprobar) y
   comprobar los correos y el historial.
5. Manual: número de páginas y anclas 5/8/10 con `_pdf.sh` o `fitz`.
