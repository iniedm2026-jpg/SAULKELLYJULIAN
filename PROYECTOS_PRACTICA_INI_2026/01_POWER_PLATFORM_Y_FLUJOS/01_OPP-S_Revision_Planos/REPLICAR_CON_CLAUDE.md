# Replicar o continuar OPP-S con Claude Code

## 1. Contexto mínimo

OPP-S es una app de lienzo de Power Apps (6 pantallas) con 17 flujos de Power Automate, 2 Office Scripts y un sitio
SharePoint, en el entorno de producción **IN_Prod** (`9abd7fc3-6832-e290-b7fb-b9274ab38415`). Sirve para que INI y
OPP-S revisen planos: OPP-S marca dispositivos de seguridad con un editor SVG hecho con controles nativos, INI aprueba o
rechaza, y al cerrar se genera un PDF consolidado. Lea antes `README.md` y, para detalles, el inventario técnico
`DOCUMENTACION/inventario_tecnico/inventario_tecnico_OPP-S.md` (roles, estados, columnas, cada pantalla y cada flujo).
Las memorias de las sesiones (`DOCUMENTACION/memorias_claude/`) explican cada iteración (PP-5 … PP-18) y sus porqués.

Identificadores útiles (de las memorias):

| Elemento | Valor |
|---|---|
| Sitio SharePoint | `https://pancanal.sharepoint.com/sites/OPPS` |
| App OPP-S | `de1315a7-d3c1-4c5d-9a23-28e31de2af5c` (no está en una solución) |
| OPPSproyectos / OPPSrepositorio / OPPScomentarios / OPPSencargados / OPPSadjuntosFinales | `be121953-…` / `d0f1b4ee-…` / `c67a28d6-…` / `61031f68-…` / `3c81d773-…` (ids completos en `memorias_claude/opps-proyecto-ids.md`) |
| Flujos | ids en el nombre de cada archivo de `ENTREGABLE/flujos/` |
| Office Script DxfASvg | OneDrive de la cuenta dueña de los flujos, `/Documents/Documents/Office Scripts/DxfASvg.osts` |
| Libro de los scripts | `/sites/OPPS/Shared Documents/Plantillas/OPPSzip.xlsx` |
| Cuenta de los flujos y del MCP | la del dueño de los flujos (caejaen); confirmada por el usuario |

## 2. Requisitos del equipo

| Tema | Detalle |
|---|---|
| Sistema | Windows 10, disco **C: casi lleno**: todo el trabajo va en `D:\ClaudeTemp\OPPS-final` |
| Python | 3.12 con `py` (no `python`); PyYAML y PyMuPDF ya instalados. **pip bloqueado** por el proxy |
| Node.js | v26. **npm no funciona** (el FortiGate intercepta TLS): los `.mjs` no usan paquetes |
| .NET | SDK 8 (verificadores Power Fx, paquete NuGet `Microsoft.PowerFx.Interpreter` 1.8.1, ya en la caché de NuGet del PC) y SDK 10 (`payaml`) |
| pac CLI | `C:\Users\FABLAB\.dotnet\tools\pac` (sus DLL dan el lector oficial PaYaml) |
| Navegadores | Edge (PDF del manual, vistas previas sin ventana), Firefox (capturas con WebDriver BiDi) |
| AutoCAD | 2027 (solo para generar DXF de prueba por COM o `accoreconsole`) |
| MCP | `power-automate` (propio, `FUENTE/herramientas/mcp-power-automate`) y `pac-cli` |

Registrar el MCP de flujos (una vez):

```powershell
# Copiar FUENTE\herramientas\mcp-power-automate a C:\Users\FABLAB\mcp-servers\power-automate (si no existe)
claude mcp add --scope user power-automate -- node C:\Users\FABLAB\mcp-servers\power-automate\server.mjs
node C:\Users\FABLAB\mcp-servers\power-automate\login.mjs <correo de la cuenta dueña>   # guarda el token en %USERPROFILE%\.power-automate-mcp
```

El token (`token.json`) es secreto y no está en el repositorio. Los scripts `.mjs` que hablan con las API
(`descargar_app_publicada.mjs`, `flujo_temporal.mjs`, …) reutilizan ese token vía `lib.mjs`.

**Rutas fijas:** los generadores y verificadores tienen rutas absolutas `D:/ClaudeTemp/OPPS-final/...`. En este PC esa
carpeta ya existe. En otro equipo, copie `FUENTE/OPPS-final` a `D:\ClaudeTemp\OPPS-final`, copie
`DATOS/corpus_svg_produccion` a `D:\ClaudeTemp\OPPS-final\diag_svg\corpus` y compile los verificadores:

```powershell
cd D:\ClaudeTemp\OPPS-final
foreach ($p in 'pfx_check','pfx_bind','pfx_run','pfx_eval','pfx_botones') { dotnet build $p -c Release }
dotnet build payaml -c Release
```

`flujo_temporal.mjs` se importa desde `D:/ClaudeTemp/FLUJOS-OPPS/herramientas/` (copia en `FUENTE/herramientas`).

## 3. Cómo se trabaja (pasos exactos)

### 3.1 Cambiar una pantalla de la app

La app **no** está en una solución y las pantallas no se publican por API: se entregan como YAML completo para que el
usuario lo **pegue en Power Apps Studio** y publique.

1. **Partir siempre de la versión publicada**, no de archivos locales (el usuario ajusta cosas en Studio):
   `node D:\ClaudeTemp\OPPS-final\scripts\descargar_app_publicada.mjs` → `app_actual\<versión>\Src\*.pa.yaml` y `.msapp`.
   (`scripts\ver_app_version.mjs` muestra las 3 últimas versiones.) La última conocida es **20261201T210542Z**, igual a
   `ENTREGABLE/app/20261201T210542Z/Src`.
2. Hacer un **respaldo** previo (app + flujos) como en `pp10\respaldar_app.mjs` / `respaldar_flujos.mjs` y
   `scripts\respaldo_pp.mjs`; las entregas previas usan `D:\FLUJOS OPPS\OPP-S entrega final\NN_Respaldo_dd-mm-aaaa`.
3. Escribir un **generador** nuevo `ppNN\generar.py` con reemplazos exactos sobre la publicada (función `rep(a, b)` que
   exige que el texto aparezca exactamente una vez; ver `pp17\generar_editor.py`, `pp18\generar_simbolos.py`,
   `scripts\yaml_utils.py`). No editar el YAML a mano: el generador deja constancia y se puede repetir.
4. Validar:
   - `py -I scripts\verificar_pfx.py <pantalla.pa.yaml>` → sintaxis Power Fx con el analizador oficial (pfx_check).
   - `py -I scripts\verificar_tipos.py <pantalla.pa.yaml>` → nombres y tipos aproximados (pfx_bind; declarar ahí las
     variables y colecciones nuevas en `pfx_bind\Program.cs`).
   - Lector oficial PaYaml de `pac` (reproduce los PA1001/PA1011 de Studio): `payaml` (carga las DLL de pac en un
     AssemblyLoadContext propio; `args`: carpeta de las DLL de pac, tipo del modelo, rutas YAML) o `payaml48`.
   - Editor: pruebas de regresión del estilo de `pp12\prueba\verificar.sh` (Power Fx = Python, PfxBind, **corpus de 67
     SVG reales igual a la publicada y en ida y vuelta**, archivo sintético idéntico al reabrir). `pfx_run` ejecuta las
     fórmulas reales de `Timer3` y `lblSvg_3`.
   - Tamaño: el editor (`scrEditorImagenFinal_2`) ronda 737 mil caracteres; a 762 mil Studio dio PA1001. No crecer.
5. Entregar en `D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-NN_dd-mm\` la pantalla **completa** (raíz
   `Screens:`), con saltos de línea **LF**. `App.OnStart` se entrega en un `.txt` sin el `=` inicial. Si hay listas
   nuevas, un CSV «ListSchema=…» para que el usuario las cree y luego actualice el origen de datos en Studio.
6. El usuario pega y publica. Después, descargar la publicada y compararla con lo entregado (`pp13\hist.py`,
   `pp13\diff_pub.py`): Studio suele cambiar `X`/`Width` en plantillas de galería.

### 3.2 Cambiar un flujo

Son flujos de **producción**: confirmar con el usuario antes de publicar o de encender/apagar.

1. `pa_get_flow` (MCP `power-automate`) con `output_dir` en `D:\ClaudeTemp\OPPS-final\ppNN\flujos_antes` (respaldo).
2. Editar el JSON con un script (`ppNN\generar_flujos.mjs`, ver `pp8\generar_flujos.mjs`, `pp9\generar_flujos.mjs`) y
   mostrar la diferencia (`pp6\dif_flujos.mjs`).
3. Con el visto bueno del usuario: `pa_update_flow` (guarda otro respaldo en `respaldos\` junto al archivo).
4. Verificar con `pa_list_runs` / `pa_get_run`. `pa_get_run` solo muestra la última iteración de un bucle: para cada
   iteración, consultar `/runs/{id}/actions/{acción}/repetitions` (ver `pp8\ver_repeticiones.mjs`); los
   `inputsLink`/`outputsLink` son SAS y se piden sin `Bearer`.
5. Los disparadores PowerApps V2 no se pueden invocar con el token local (401/403). Para probar, crear una **copia
   temporal** que reciba la entrada en un `Compose`, ejecutarla y borrarla (`flujo_temporal.mjs`, `pp18\probar_flujo_copia.mjs`).
6. Correos nuevos: conector **Mail SendEmailV3** (no Outlook), `cc` como `''` (nunca `null`), 1 adjunto como máximo,
   asunto con `[ESI]`, reintento fijo PT1M ×10.

### 3.3 Office Script DxfASvg

1. Editar `pp18\DxfASvg.ts`; compilar con `tsc --strict` (instalación local en `D:\ClaudeTemp\tsc`, con
   `pp18\excelscript.d.ts`).
2. Probar en Node (`pp18\probar_local.mjs` con `DATOS\dxf_de_prueba\*.dxf`) y con el convertidor real de la app
   (`pp18\validar_app.py`, que arma también la vista previa con el halo del editor).
3. Regenerar el `.osts` (JSON con `body` y `parameterInfo`) y subirlo con `pp18\subir_osts.mjs` (CreateFile con el
   mismo nombre conserva el id). Confirmar con el usuario: lo usa producción.

### 3.4 Manual de usuario

1. Capturas reales de un ciclo completo (ver `memorias_claude/opps-manual-usuario.md`): Firefox con
   `--remote-debugging-port` y `manual\bidi.mjs`, o Studio en vista previa con `manual\cdp.mjs`. Usar copias de perfil
   (nunca el perfil real, nunca elegir cuentas ni escribir contraseñas).
2. `py -I manual\manual.py` → `manual.html`. Los cambios por iteración están en `cambios_pp11.py`, `cambios_pp17.py`,
   `cambios_pp18.py` (leen la versión anterior del generador y escriben `manual.py`).
3. PDF con Edge sin ventana (comando según las memorias; no quedó en un script):
   `msedge.exe --headless --disable-gpu --no-pdf-header-footer --generate-pdf-document-outline --print-to-pdf=Manual_usuario_OPP-S.pdf file:///D:/ClaudeTemp/OPPS-final/manual/manual.html`
4. Portada: `FUENTE/portada/aplicar_portada.py`. Comprobar las anclas con `fitz` (`get_toc()`): la app abre
   `#page=6, 9, 17, 20, 29, 32`. Si cambian, hay que cambiar los `Launch(...)` de los íconos Tutorial.
5. Subida a SharePoint: `FUENTE/portada/subir_pdf.mjs` (partes de < 1 MB con un flujo temporal; CreateFile sobrescribe
   y conserva el historial). En Git Bash, usar `MSYS_NO_PATHCONV=1` si se pasan rutas `/sites/...`.

## 4. Prompt sugerido

```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta (OPP-S, Power Apps + Power Automate + SharePoint, entorno
IN_Prod) y el inventario DOCUMENTACION/inventario_tecnico/inventario_tecnico_OPP-S.md. Responde en español.
Reglas: trabaja en D:\ClaudeTemp\OPPS-final (C: está lleno); antes de tocar nada descarga la versión PUBLICADA de la
app con scripts/descargar_app_publicada.mjs y haz respaldo de la app y de los flujos afectados; los cambios de pantallas
se hacen con un generador Python nuevo (ppNN/generar.py, reemplazos exactos) sobre la publicada, se validan con
verificar_pfx.py, verificar_tipos.py y el lector PaYaml, y se entregan como pantalla completa en YAML con LF para que yo
la pegue en Studio; los flujos se editan con el MCP power-automate (pa_get_flow → editar JSON → pa_update_flow) y
SIEMPRE me pides confirmación antes de pa_update_flow o pa_set_flow_state. No toques el editor si no es necesario
(tamaño límite al pegar). Al terminar dime en pocas líneas qué cambió y la ruta exacta del archivo a pegar.
Lo que necesito ahora es: <describa el cambio>.
```

## 5. Decisiones de diseño y lecciones aprendidas

**Power Apps / Studio**
- Entregar pantallas completas, nunca fragmentos; `App` no se pega como YAML (OnStart en `.txt` sin `=`).
- **Límite de tamaño al pegar:** el editor de 762 mil caracteres dio PA1001 «YamlInvalidSyntax»; con ~739 mil pegó bien.
  Para no crecer se compactó el dibujo (plantillas, `generico.pfx`) y se redujo la sangría.
- **CRLF/LF:** Studio exporta CRLF; en la PP-18 el pegado falló con CRLF y funcionó con LF (`newline="\n"`). Al
  parchear archivos existentes por script, conservar sus saltos de línea para que el diff sea legible (leer y escribir en
  binario).
- **PA1011 «Variant is required»:** todo GroupContainer, Gallery, Form y TypedDataCard debe llevar `Variant`.
- **Studio cambia X/Width** de los controles de plantilla de galería al pegar (pone `Width: =1` o quita `X`). Usar
  `PaddingLeft`, anchos por fórmula (`Parent.TemplateWidth - N`, `Min(...)`) y revisar el Width antes de publicar.
- `ModernCombobox.ItemDisplayText` **no admite funciones** (If/IsBlank dan error): usar una columna ya armada.
- **Temporizadores:** el temporizador no espera a `OnTimerStart`; si la descarga (OPPSgetImg) tarda más que la duración,
  `OnTimerEnd` monta un lienzo vacío. Montar en `OnTimerStart` después de la llamada al flujo (editor v7).
- **Power Fx: 50 niveles de anidado** como máximo: no encadenar muchos `Substitute`; hacer pasos con colecciones y
  `Concatenate`. Regex de Power Fx 1.0: escapar `/` y `-` en corchetes y no cuantificar grupos con cuantificadores.
- En el intérprete 1.8.1, `First(MatchAll(...)).FullMatch` e `Index(MatchAll(...), n)` fallan: usar
  `Concat(FirstN(MatchAll(...), 1), FullMatch)` o `With`.
- En SVG, nunca formatear números con `"0.##"` (Text escribe «25.» y Edge lo lee mal): usar `"0.00"`.
- La app usa `powerfxv1=false` (DateDiff con blank devuelve blank), `usenonblockingonstartrule=true` (armar colecciones
  de la pantalla en `OnVisible`) y límite de 500 filas no delegables.
- OPPSrepositorio: `File name with extension`, `Full Path`, `Folder path` y `Name` no son delegables; filtrar por
  `ProyID.Id` y comparar la ruta en la app.
- Copiar fórmulas largas desde la terminal las corrompió: dejarlas en un `.txt` o en el portapapeles (`Set-Clipboard`).
- Ante una regresión, **diferenciar contra la versión que funcionaba** antes de teorizar (memoria
  `Downloads-OPPS__diff-contra-version-funcional-primero.md`).
- El entorno **no admite componentes PCF**: todo con controles nativos (memoria `videos-OPPS__no-puede-importar-pcf.md`).

**Editor de marcas**
- Los objetos se guardan dentro del SVG entre `<!--opps-formas-->` y en `<metadata id='opps-formas'>` (JSON), para poder
  reabrir y editar; los archivos anteriores se recuperan por niveles. Todo se dibuja por Id (orden de creación).
- Los códigos de símbolo describen el dibujo (`s|forma|letra|color|marca`, `s|e:<clave>||#000000|e`): los archivos no
  dependen de la lista OPPSsimbolos. Conservar `colSimOtros`, `colSimGrupos` y el `Collect` de oficiales.
- Al corregir un rechazado se guarda con el **mismo nombre** (reemplaza); en los demás casos, nunca un nombre repetido.

**Flujos**
- Conexiones *Embedded*: «Created By» es el dueño del flujo; por eso la app registra en trazabilidad quién agregó un
  adjunto. OPPScreateFolderProy usa una conexión *Invoker* para que el proyecto quede creado por el usuario.
- No corregir la ruta de OPPScreateFolderProy (re-dispararía OPPScreateMultiples y Adobe).
- Un flujo admite ≤ 1 MB de definición; «Enviar solicitud HTTP a SharePoint» corrompe binarios: subir en partes base64.
- El conector de Excel le entrega al Office Script el `file.contentBytes` del disparador PowerApps V2 **ya decodificado**
  (el historial lo muestra en base64): el script acepta las dos formas.
- Conector Mail: 100 correos/día y 5 cada 5 min por conexión, sin importancia («IMPORTANTE - » en el asunto), rechaza
  `cc: null`.

**AutoCAD (pruebas DXF)**: guardar como «AutoCAD 2018 DXF» con «Seleccionar objetos»; DXF R12 parte los sombreados.
`accoreconsole` solo desde PowerShell, con `_.QUIT _Y` al final. Leer el campo del nombre antes de pulsar Guardar.

## 6. Cómo verificar que quedó bien

- La versión publicada coincide con lo entregado (descargar y comparar; solo deben aparecer los cambios esperados).
- `verificar_pfx.py` con 0 errores, `verificar_tipos.py` sin errores nuevos y el lector PaYaml «OK».
- Si se tocó el editor: corpus 67/67 igual a la publicada y en ida y vuelta, y el sintético idéntico al reabrir.
- Flujos: `pa_list_flows` muestra *Started*; una ejecución real (o una copia temporal) termina en *Succeeded*; revisar
  los correos (que salgan por Mail y con `[ESI]`).
- Prueba de uso: un ciclo completo con un proyecto de prueba (crear → asignar → editar → finalizar → aprobar/rechazar →
  consolidado PDF) y avisar al usuario de los datos de prueba que quedan en las listas.
- Manual: número de páginas y anclas (`get_toc()`) coinciden con los `#page` de la app.
