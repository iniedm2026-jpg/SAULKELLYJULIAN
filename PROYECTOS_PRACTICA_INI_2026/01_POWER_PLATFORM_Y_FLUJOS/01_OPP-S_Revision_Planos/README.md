# OPP-S — Revisión colaborativa de planos (Power Apps + Power Automate + SharePoint)

## Qué es

OPP-S es la solución con la que el equipo de diseño eléctrico/electrónico de INI («INI» en la app) y la unidad OPP-S
(«OPPS») revisan juntos las plantas arquitectónicas de un proyecto:

1. INI crea el proyecto en la app, sube los planos (imágenes o PDF), elige el supervisor OPP-S y, si quiere, el especialista.
2. OPP-S asigna el especialista, que marca los dispositivos de seguridad (control de acceso, alarma, video) sobre cada
   plano con un **editor de marcas SVG** hecho solo con controles nativos de Power Apps, deja un comentario y un informe.
3. INI aprueba o rechaza cada imagen con su motivo; lo rechazado se corrige y se reenvía.
4. Al cerrar, un flujo arma el documento consolidado (o de rechazo) en HTML, lo convierte a PDF con Adobe, lo adjunta y
   lo envía por correo. Cada cambio de estado queda en la lista de trazabilidad.

Desde noviembre tiene además una pantalla **«Símbolos del editor»** para administrar el catálogo de símbolos (genéricos,
grupos y símbolos oficiales en SVG) y, desde el 01/12/2026, para **cargar símbolos exportados de AutoCAD (.dxf)**, que
convierte el flujo `OPPSdxfASvg` con el Office Script `DxfASvg`.

Componentes: 1 app de lienzo (6 pantallas, ~537 controles), 17 flujos de Power Automate, 2 Office Scripts y el sitio
SharePoint «OPPS» (listas OPPSproyectos, OPPSencargados, OPPScomentarios, OPP-S trazabilidad, OPPSsimbolos y las
bibliotecas OPPSrepositorio y OPPSadjuntosFinales). Todo en el entorno de producción **IN_Prod**. La descripción técnica
completa está en `DOCUMENTACION/inventario_tecnico/inventario_tecnico_OPP-S.md`.

## Autores y fechas

- Practicantes: **Julián Fumarola, Saúl Barría y Kelly Reyes** (División INI, práctica 2026). OPP-S es el subproyecto 3
  del informe de práctica de Julián Fumarola; Kelly Reyes aparece como usuaria OPPS en las pruebas y capturas del manual.
  No consta un reparto más detallado de quién hizo cada parte.
- 03/08/2026: app anterior «OPPS» (sin uso) y primeros flujos (OPPSpdf, OPPSgetImg, OPPSgetPdf).
- 29/09/2026: primera versión de la app actual «OPP-S».
- 26–28/10/2026: entrega final (editor en una sola pantalla, recuperación de objetos al reabrir, flujo diario, etc.).
- 18/11–01/12/2026: iteraciones PP-5 a PP-18 (informes, eliminar proyecto, especialista al crear, símbolos
  administrables, 22 símbolos estándar, grupos y oficiales SVG, adjuntos de OPPS, símbolos desde AutoCAD).
- 01/12/2026 21:05 UTC: última publicación de la app (la incluida aquí).

## Versión incluida

| Pieza | Versión | Origen en el PC |
|---|---|---|
| App OPP-S (id `de1315a7-d3c1-4c5d-9a23-28e31de2af5c`) | **20261201T210542Z**, publicada el 01/12/2026 21:06 UTC. Descripción interna: «Aplicación OPP-S versión 227. Con edición de símbolos y creación de símbolos desde AUTOCAD». | Descargada (solo lectura) el 11/12/2026 con `scripts/descargar_app_publicada.mjs` a `D:\ClaudeTemp\RepoGitHub_descargas\OPPS\app\20261201T210542Z` |
| 17 flujos OPPS* | Definiciones vigentes descargadas el 03/12/2026. El 11/12/2026 se comprobó con `pa_list_flows` que ninguno cambió después (último: OPPSdxfASvg, 01/12 15:51 UTC); los 17 están *Started*. | `D:\ClaudeTemp\InformeFinal\inventario\_trabajo_opps\flujos\` |
| Office Scripts | `DxfASvg` (PP-18, 01/12/2026) y `CrearZipHtml` (09/10/2026) | `D:\ClaudeTemp\OPPS-final\pp18\`, `D:\FLUJOS OPPS\OfficeScript_CrearZipHtml.ts` |
| Manual de usuario | 41 págs., 01/12/2026 | `D:\FLUJOS OPPS\OPP-S entrega final\05_Manual_usuario\Manual_usuario_OPP-S.pdf` |
| Generadores y verificadores | Estado al 01/12/2026 | `D:\ClaudeTemp\OPPS-final\` |

**Ojo:** la memoria del proyecto y el inventario técnico dan como final la versión 20261201T160949Z (PP-18). Después
de esa, el usuario publicó dos veces más en Studio (20261201T202238Z y **20261201T210542Z**). Las diferencias son
pequeñas y están en `DOCUMENTACION/cambios_20261201T160949Z_a_20261201T210542Z.diff`:

- `scrInicio`: dos `Refresh` más (`'OPP-S trazabilidad'` y `OPPSsimbolos`).
- `scrSimbolos`: ícono `Tutorial_3` que abre el manual en `#page=29`; el texto de ayuda pasó a un visor HTML
  (`HtmlText4`) con enlace al manual en `#page=32`; la etiqueta del archivo dice « Archivo .dxf».

## Estructura de la carpeta

```text
01_OPP-S_Revision_Planos/
├── README.md, REPLICAR_CON_CLAUDE.md
├── MANUAL/Manual_usuario_OPP-S.pdf            manual final (41 págs.)
├── ENTREGABLE/
│   ├── app/20261201T210542Z/                  .msapp publicado + Src/*.pa.yaml (6 pantallas + App) + version.json
│   ├── flujos/                                17 flujos (JSON de la API de Power Automate, uno por flujo)
│   ├── office_scripts/                        DxfASvg.ts/.osts, CrearZipHtml.osts, OfficeScript_CrearZipHtml.ts
│   └── sharepoint/OPPSsimbolos.csv            esquema de la lista OPPSsimbolos (formato «ListSchema=» para importar)
├── FUENTE/
│   ├── OPPS-final/                            generadores y pruebas (copia filtrada de D:\ClaudeTemp\OPPS-final)
│   │   ├── scripts/                           editor_unico.py, yaml_utils.py, verificar_pfx.py, verificar_tipos.py, descargas…
│   │   ├── pp5 … pp18/                        generador de cada iteración (generar*.py, generar_flujos.mjs, pruebas)
│   │   ├── pfx_check, pfx_bind, pfx_run, pfx_eval, pfx_botones/   verificadores Power Fx en .NET 8 (solo código)
│   │   ├── payaml, payaml48, yamlnet/         lector oficial PaYaml de pac (reproduce los errores de Studio al pegar)
│   │   ├── diag_svg, diag_v7, diag_v8/        diagnósticos del editor (scripts)
│   │   ├── manual/                            manual.py + cambios_pp11/17/18.py, capturas/, img/, scripts de captura
│   │   └── esquema/pa_schema.json, analisis/, flujos_rechazo/, verificacion*/, BRIEF.md, entrega_registro.json
│   ├── portada/                               aplicar_portada.py (portada del manual), logo, fuente, subir_pdf.mjs
│   └── herramientas/                          mcp-power-automate/ (servidor MCP propio para leer/editar flujos, sin token)
│                                              y flujo_temporal.mjs (crea, ejecuta y borra un flujo temporal de prueba)
├── DOCUMENTACION/
│   ├── inventario_tecnico/                    inventario técnico completo (03/12/2026) + resúmenes por pantalla y flujo
│   ├── entrega_octubre_2026/                  LEEME_ENTREGA.md, 03_Analisis, 04_Pruebas_correos, BRIEF.md
│   ├── memorias_claude/                       memorias de las sesiones de Claude (decisiones y lecciones por iteración)
│   ├── cambios_20261201T160949Z_a_20261201T210542Z.diff
│   └── vista_previa_panel_editor.png
└── DATOS/
    ├── corpus_svg_produccion/                 68 SVG reales del historial de OPPSpdf (prueba de regresión del editor)
    ├── dxf_de_prueba/, svg_de_prueba/         archivos de prueba de PP-18 y PP-17
    ├── requisitos/                            imagen con los símbolos requeridos (PP-12)
    ├── sharepoint_esquemas_26-10-2026/        esquema de campos, vistas y CSV con esquema de cada lista (respaldo 26/10)
    └── sharepoint_csv_listschema_08-10-2026/  CSV «ListSchema=» de 4 listas (08/10)
```

## Cómo abrir o usar

- **Usarla:** la app está publicada en IN_Prod (make.powerapps.com › Aplicaciones › OPP-S; su enlace de reproducción
  contiene `/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c`). El acceso depende de tener una fila en la lista OPPSencargados
  (Sección OPPS, INI o Admin). Siga el manual.
- **Ver el código de las pantallas:** `ENTREGABLE/app/20261201T210542Z/Src/*.pa.yaml` (Power Fx en YAML, con CRLF).
- **Abrir el paquete:** Power Apps Studio › Archivo › Abrir › Examinar › `OPP-S__20261201T210542Z.msapp`. En otro
  entorno hay que volver a conectar el sitio SharePoint OPPS, Office 365 Users y los 12 flujos que llama la app.
- **Flujos:** los JSON son la definición que devuelve la API de Power Automate (`properties.definition` +
  `connectionReferences`). Se aplican sobre un flujo existente con el MCP `power-automate` (`pa_update_flow`); no son
  un paquete de importación. Ver `REPLICAR_CON_CLAUDE.md`.
- **Office Scripts:** el `.osts` se sube a OneDrive (`Documentos/Office Scripts/`) del dueño de los flujos; el `.ts` es
  la fuente legible. Los flujos los ejecutan sobre el libro `/Plantillas/OPPSzip.xlsx` del sitio OPPS.
- **Listas:** los CSV «ListSchema=…» se usan para crear la lista con ese esquema.

## Manual

`MANUAL/Manual_usuario_OPP-S.pdf` (41 págs., por rol y pantalla). La app lo abre desde SharePoint
(`/sites/OPPS/Shared Documents/Manual_usuario_OPP-S.pdf`) con anclas: Inicio INI `#page=6`, Crear `#page=9`,
Inicio OPPS `#page=17`, Editor `#page=20`, Símbolos `#page=29`, Desde AutoCAD `#page=32`.
Fuente para regenerarlo: `FUENTE/OPPS-final/manual/manual.py`.

## Tecnologías y librerías

- Power Apps de lienzo (YAML `pa.yaml`, Power Fx en modo clásico `powerfxv1=false`, `usenonblockingonstartrule=true`).
- Power Automate: SharePoint, Excel Online (Business) «Ejecutar script», Adobe PDF Services (PDF→PNG, HTML→PDF),
  Mail (SendEmailV3), disparadores PowerApps V2, SharePoint y recurrencia. La app usa además Office 365 Users.
- SharePoint Online (sitio `/sites/OPPS`).
- Office Scripts (TypeScript): `DxfASvg` (DXF → SVG, ~680 líneas) y `CrearZipHtml` (HTML → ZIP para Adobe).
- Desarrollo: Python 3.12 (PyYAML, PyMuPDF/fitz), Node.js (scripts `.mjs` sin paquetes npm), .NET 8 con
  `Microsoft.PowerFx.Interpreter`/`Core` 1.8.1 (verificadores), .NET 10 + DLL de `pac` (lector PaYaml), Edge sin ventana
  (PDF del manual y vistas previas), Firefox con WebDriver BiDi (capturas), AutoCAD 2027 por COM (DXF de prueba).

## Archivos no incluidos

| Qué | Ruta original | Motivo |
|---|---|---|
| Versiones anteriores de la app (38 descargas, incl. 20261201T160949Z) | `D:\ClaudeTemp\OPPS-final\app_actual\<versión>\` | Versiones anteriores |
| Pantallas entregadas por iteración (PP-5 … PP-18), `obsoletas`, `ya_aplicadas_27-10_no_volver_a_pegar`, `Respaldo_pantalla_anterior_28-10`, `OnSelect_*.txt` | `D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\` | Versiones anteriores (de PP-17/PP-18 se copiaron solo los SVG/DXF de prueba y el script) |
| Borradores generados | `D:\ClaudeTemp\OPPS-final\borradores*`, `pp*\borradores`, `pp*\pub_*.yaml`, `pp*\base`, `pp*\publicada*` | Salidas intermedias o versiones anteriores |
| Flujos de octubre y respaldos previos a cada cambio | `D:\FLUJOS OPPS\OPP-S entrega final\02_Flujos\` (y `respaldos`), `pp*\flujos_antes`, `flujos_despues`, `flujos_nuevos`, `D:\FLUJOS OPPS\flujos\`, `D:\OPP-S\flujos\` | Versiones anteriores |
| Respaldos completos | `D:\FLUJOS OPPS\backup final\` (26/10; incluye `PAQUETE_IMPORTABLE_OPP-S_app_y_flujos.zip` y adjuntos de SharePoint), `...\OPP-S entrega final\06_Respaldo_24-11-2026`, `07_Respaldo_26-11-2026`, `08_Respaldo_30-11-2026`, `09_Respaldo_01-12-2026`, `D:\Proyectos práctica JFUMAROLA\OPP-S\símbolos sugeridos\símbolos requeridos\Respaldo OPP-S *`, `pp12\respaldo_26-11-2026` | Respaldos antiguos (de `backup final` solo se copiaron los esquemas de listas) |
| Manuales anteriores | `05_Manual_usuario\*_antes_*.pdf`, `D:\ClaudeTemp\OPPS-final\manual\*_antes_*.pdf`, `manual_antes_*.py` | Versiones anteriores |
| Salidas pesadas de pruebas (~1,5 GB) | `D:\ClaudeTemp\OPPS-final\diag_svg\{v6,v6rt,runs,sint}`, `diag_v7\{c6,c7,sint…}`, `pp11/12/13/17\prueba\` (copias del corpus, SVG/PNG generados, copias de los verificadores) | Regenerables con los scripts; el corpus original está en `DATOS` |
| Compilados .NET (`bin`, `obj`) de los verificadores | `D:\ClaudeTemp\OPPS-final\pfx_*\bin`, `payaml\bin`, `yamlnet\bin` | Se reconstruyen con `dotnet build -c Release` |
| Copia de las herramientas de `pac` (186 MB) | `D:\ClaudeTemp\OPPS-final\payaml48\run\` | Copia de software de Microsoft; se rehace desde la instalación de `pac` |
| Perfiles de navegador | `manual\perfil_headless`, `pp12\edgeprof`, `diag_svg\edge_prof`, `diag_v7\perfil`, `flujos_rechazo\perfil`, `pp11\prueba\sint\perfil`, `D:\ClaudeTemp\EdgeSesion\` | **Secretos** (cookies y sesiones) |
| Token del MCP de Power Automate | `%USERPROFILE%\.power-automate-mcp\token.json` | **Secreto** |
| Extracciones de `.msapp` con URL firmadas (SAS) | `D:\ClaudeTemp\OPPS-final\analisis\F_aux\`, `pp*\msapp`, `app_metadatos.json` de los respaldos | Contienen firmas SAS (ya vencidas) |
| `Drawing2.dwg` | `D:\ClaudeTemp\OPPS-final\pp18\autocad\` | Dibujo guardado por error durante la prueba de AutoCAD; no es del proyecto |
| Material antiguo | `D:\OPP-S` (07/10), `D:\FLUJOS OPPS\APPpantallas` (09/10), `D:\Proyectos práctica JFUMAROLA\OPP-S` (copia del 12/10 con `App_OPP-S_codigo_fuente_descargado`), `D:\videos\OPPS\OPPS FINAL` y `D:\videos\OPPS\{ImagePDFEditor,OPPS2,OPPSfinal}` (agosto: componente PCF de referencia que **no se pudo importar** en el entorno) | Versiones anteriores. `C:\Users\FABLAB\Downloads\OPPS` ya no existe en el PC |
| Transcripciones de Claude | `C:\Users\FABLAB\.claude\projects\D--FLUJOS-OPPS\*.jsonl` (~445 MB) | Regla de exclusión |

Nota de secretos: se revisaron todos los JSON copiados (`"secret"`, `client_secret`, `password`, `sig=`, tokens). Los
17 flujos de OPP-S **no** tienen secretos de Azure AD (solo `@parameters('$authentication')` y la clave de conexión del
disparador como expresión). El `.msapp` incluye en `References/Resources.json` URL SAS de solo lectura de las imágenes
de la app que vencieron el 02/12/2026.

Nota para GitHub: el `.gitignore` de la raíz ignora `*.pfx` (pensado para certificados). Aquí hay 3 archivos `.pfx` que
son **texto Power Fx**, no certificados: `FUENTE/OPPS-final/pp11/generico.pfx`, `pp17/pfx/base64.pfx` y
`pp17/pfx/convertir.pfx`. Si se quieren en el repositorio hay que forzarlos (`git add -f`).

## Archivos solo en la copia local (>100 MB)

Ninguno. La carpeta pesa unos 139 MB; el archivo más grande es el manual (8,4 MB).

## Estado y pendientes

- **En producción.** App 20261201T210542Z publicada y 17 flujos *Started* (comprobado el 11/12/2026, solo lectura).
- La app no está en una solución: las pantallas se cambian pegando YAML en Studio y publicando a mano.
- El script `DxfASvg` y las conexiones de los flujos pertenecen a la cuenta dueña de los flujos (OneDrive y conexiones
  *Embedded*); si esa cuenta cambia, hay que mover el script y las conexiones.
- Conector Mail: máx. 100 correos por día y 5 cada 5 min por conexión, 1 adjunto, sin importancia, y un enlace de baja
  que no se puede quitar.
- Pendientes que constan en las memorias, sin confirmación posterior: comprobar que los usuarios OPPS pueden crear
  elementos en «OPP-S trazabilidad» (PP-16); en la lista OPPSsimbolos falta la fila «Lector de acceso (Prox.)» (el
  editor la muestra igual); quedan datos de prueba (proyecto «Planta de prueba manual_Diseño conceptual_30_11_2026_17_33»,
  grupo «Sistema de alarma contra incendio» y sus oficiales inactivos, «Luz estroboscópica» inactiva).
- Decisiones de octubre que siguen vigentes: no corregir la ruta de OPPScreateFolderProy (volvería a disparar
  OPPScreateMultiples y Adobe); OPPScomentarios está conectada dos veces (`OPPScomentarios_1`); OPPSdocumentosfinales y
  OPPStrazabilidad (sin guion) no se usan.
- El App Checker guardado en el `.msapp` tiene 609 avisos (sobre todo accesibilidad: TabIndex, borde de foco, etiquetas);
  no se revisaron uno por uno.
