# Gestión de Entregables v2

## Qué es

Aplicación de lienzo de Power Apps **GestionEntregables** con 10 flujos de Power Automate (`ENT*`) y listas de
SharePoint (sitio `ENTgestionEntregables`, entorno de producción IN_Prod de la ACP). Sirve para registrar los entregables
de ingeniería de la División INI (diseños conceptuales, planos finales, especificaciones, informes técnicos), subir el
archivo, enviarlo a revisión y seguir su ciclo:

- **Roles por entregable:** Responsable (lo crea) → Supervisor → Editores → Gerente, más «Informado» (solo ve). Admin
  = fila de `ENTencargados` con Rol «Admin».
- **Estados:** En edición → Pendiente de revisión → En revisión → Completado | Con observaciones (vuelve a revisión) |
  Anulado; `NivelRevision` indica si revisa el supervisor o la gerencia.
- **Categorías (sigla):** DC, DPF, E, PFE, IT. **Secciones:** INIEDM, INIEEE, INIESM.
- Versiones del archivo (`ENTversiones` + biblioteca `ENTrepositorio`), historial campo por campo (`ENThistorial`),
  comentarios «En la app» o «Correo prioridad alta» (`ENTcomentarios`), recordatorio diario y correos por cada cambio
  de estado.
- Pantallas: `scrInicioEnt` (vista general con vistas y filtros), `scrCrearEnt`, `scrDetalleEnt` (acciones por rol y
  estado) y `scrbuscar` (búsqueda de entregables con sus versiones y su carpeta).

Es la reformulación (v2, noviembre de 2026) de la versión de octubre, hecha «guiándose bastante de OPP-S».

## Autores y fechas

- Practicantes de la División INI 2026: Julián Fumarola, Saúl Barría y Kelly Reyes. Según la documentación de la
  práctica, Gestión de Entregables es el subproyecto 2 del anteproyecto de Julián Fumarola. Kelly Reyes aparece como
  supervisora en el ciclo de prueba con el que se hicieron las capturas del manual. No consta un reparto más detallado.
- Desarrollo asistido por Claude Code (generadores, flujos, manual).
- Fechas: v1 el 14/10/2026; reformulación v2 del 19/11/2026 al 23/11/2026 (SharePoint y flujos publicados el 20/11,
  correos por el conector Mail el 23/11); pantalla de búsqueda el 03-04/12/2026; manual v1.1 el 07/12/2026.

## Versión incluida

| Elemento | Versión | Ruta original |
|---|---|---|
| App GestionEntregables | **Publicada 20261207T163824Z** (07/12/2026 16:38 UTC, versión 45 de 45). Descargada en solo lectura el 11/12/2026 | `D:\ClaudeTemp\Entregables\descarga_repo_2026-12-11\app\GestionEntregables\` |
| 10 flujos ENT* | Definiciones vigentes descargadas en solo lectura el 11/12/2026; todos en estado *Started* | `D:\ClaudeTemp\Entregables\descarga_repo_2026-12-11\flujos\` |
| Manual de usuario | v1.1, 19 páginas, 07/12/2026 (también publicado en SharePoint: `/sites/ENTgestionEntregables/Shared Documents/Manual_usuario_Gestion_Entregables.pdf`) | `D:\FLUJOS OPPS\Entregables\02_Manual_usuario\` |
| Generadores y fuentes | Los últimos de la carpeta de trabajo | `D:\ClaudeTemp\Entregables\` |

La versión 20261207T163824Z la publicó el usuario: respecto de la del 04/12 (20261204T184116Z) solo cambia el diseño de
`scrbuscar` (anchos `Parent.Width/4`, `FillPortions`, `LayoutMinWidth`). Las otras pantallas son idénticas.

## Estructura de la carpeta

```text
02_Gestion_Entregables_v2/
├── README.md
├── REPLICAR_CON_CLAUDE.md
├── MANUAL/Manual_usuario_Gestion_Entregables.pdf        manual v1.1 (19 págs.)
├── ENTREGABLE/
│   ├── app/GestionEntregables__publicada_20261207T163824Z.msapp
│   ├── app/pantallas_publicada_20261207T163824Z/        App, scrInicioEnt, scrCrearEnt, scrDetalleEnt, scrbuscar (.pa.yaml)
│   ├── app/app_versiones.json                           lista de las 45 versiones de la app
│   └── flujos/IN_Prod__ENT*__<id>.json                  10 flujos vigentes + _resumen_flujos.json
├── FUENTE/
│   ├── generadores/       app_*.py, pa.py, generar_app.py (pantallas); generar_flujos.mjs, publicar.mjs (flujos);
│   │                      esquema_sp.mjs, csv_listas.mjs, respaldo_sp.mjs (SharePoint); respaldar_apps.mjs,
│   │                      respaldar_flujos.mjs, revisar_flujos.mjs, reenviar_corrida.mjs y otros de diagnóstico
│   ├── ent_bind/          comprobador de nombres y tipos Power Fx (C#, solo código; sin bin/obj)
│   ├── manual/            manual_ent.py → manual.html → PDF; capturas/, img/, muestras/, scripts de captura (cdp.mjs, bidi.mjs…)
│   └── dependencias/      archivos de otras carpetas que importan los scripts (OPP-S y herramientas comunes)
├── DOCUMENTACION/
│   ├── diseno.md                                        diseño funcional de la v2 (roles, estados, listas, flujos, pantallas)
│   ├── esquema_resultado.json                           resultado de aplicar el esquema de SharePoint (20/11)
│   ├── revision_2026-11-23/errores_checker.txt          análisis de los 115 errores de la primera publicación
│   └── notas_de_sesion_entregables-v2.md                memoria de trabajo de Claude (historial y decisiones)
└── DATOS/sharepoint_esquema_base_19-11-2026/            <Lista>_con_esquema.csv (formato «ListSchema=») de las 6 listas ENT antes de la v2
```

## Cómo abrir o usar

- **Usar la app:** está publicada en IN_Prod (app id `3d28b61a-4e7b-4830-a461-8f3e474c3913`); se abre desde Power Apps
  con una cuenta de la ACP con acceso al sitio `ENTgestionEntregables`.
- **Ver el código:** abrir los `.pa.yaml` de `ENTREGABLE/app/pantallas_publicada_20261207T163824Z/` con cualquier editor.
- **Restaurar la app:** en make.powerapps.com, *Abrir* el `.msapp` en Power Apps Studio (Archivo › Abrir › Examinar) y
  volver a conectar las fuentes de datos y los flujos. La app no está en una solución.
- **Restaurar o revisar un flujo:** cada JSON trae `definition` y `connectionReferences`; se publica con el MCP
  `power-automate` (`pa_update_flow`) o se copia la definición en un flujo nuevo. Ver `REPLICAR_CON_CLAUDE.md`.
- **Recrear las listas:** los CSV de `DATOS/` (línea `ListSchema=`) dan el esquema base; las columnas y la lista
  `ENTcomentarios` de la v2 las agrega `FUENTE/generadores/esquema_sp.mjs` (idempotente).

## Manual

`MANUAL/Manual_usuario_Gestion_Entregables.pdf` (v1.1, 19 páginas). Los botones de información de la app lo abren en
`#page=5` (Inicio y Búsqueda), `#page=8` (Crear) y `#page=10` (Detalle).

## Tecnologías y librerías

- Power Apps (app de lienzo; `powerfxv1 = false`, `supportcolumnnamesasidentifiers = true`, límite de 500 filas).
- Power Automate: SharePoint, conector **Mail** (`SendEmailV3`, desde el 23/11/2026) y PowerApps V2.
- SharePoint Online: listas `ENTentregables`, `ENTencargados`, `ENThistorial`, `ENTproyectos`, `ENTversiones`,
  `ENTcomentarios` y biblioteca `ENTrepositorio`. Office 365 Users (`SearchUser`).
- Python 3.12 (generadores con PyYAML; manual con Pillow y PyMuPDF), Node.js 26 (scripts `.mjs` sin dependencias npm), .NET 8 con
  `Microsoft.PowerFx.Interpreter` 1.8.1 (`ent_bind`), Microsoft Edge sin ventana (PDF del manual y capturas por CDP),
  Firefox con WebDriver BiDi (capturas).

## Archivos no incluidos

| Qué | Ruta original | Motivo |
|---|---|---|
| Respaldo completo previo a la v2 (apps, 7 flujos, sitio, archivos y lista vieja) | `D:\FLUJOS OPPS\Entregables\00_Respaldo_19-11-2026` | Respaldo antiguo (solo se copiaron los CSV de esquema de las 6 listas ENT) |
| Pantallas y `.msapp` del 23/11 + `scrbuscar` entregada el 04/12 | `D:\FLUJOS OPPS\Entregables\01_App_pantallas` | Versión anterior (la publicada del 07/12 la reemplaza) |
| Manual anterior (respaldo del 07/12) y PDFs `*_antes_*` | `D:\FLUJOS OPPS\Entregables\02_Manual_usuario\respaldo_2026-12-07`, `D:\ClaudeTemp\Entregables\manual\` | Versiones anteriores |
| Borradores de pantallas y flujos generados el 19-20/11 | `D:\ClaudeTemp\Entregables\borradores`, `flujos_nuevos` (+ `respaldos`), `despues` | Versiones intermedias; las vigentes están en `ENTREGABLE/` |
| Descargas de revisión de la app y los flujos | `D:\ClaudeTemp\Entregables\revision_2026-11-23*`, `revision_2026-12-04*` | Versiones anteriores |
| Fórmulas extraídas de `ent_bind` (`scr*.json`), `Program.cs.bak_*`, `bin/`, `obj/` | `D:\ClaudeTemp\Entregables\ent_bind` | Intermedios y compilados |
| Perfiles de navegador copiados (`perfil_edge`, `perfil_ff`, `perfil_headless`) | `D:\ClaudeTemp\Entregables\manual\` | **Secretos**: contienen cookies y sesiones |
| Registro `edge_log.txt`, `cdp.mjs.bak`, `__pycache__` | `D:\ClaudeTemp\Entregables\` | Temporales |
| Token del MCP `power-automate` y su `lib.mjs` | `%USERPROFILE%\.power-automate-mcp\token.json`, `C:\Users\FABLAB\mcp-servers\power-automate\` | **Secreto** (token) / herramienta del equipo |
| App vieja «Entregables1» (junio de 2026) | `D:\ClaudeTemp\Entregables\descarga_repo_2026-12-11\app\Entregables1` | Versión anterior, sin uso |
| Versión v1 de octubre (README, flujos, pantallas, `build_flujos.js`) | `D:\Proyectos práctica JFUMAROLA\Entregables` | Versión anterior |
| Transformación de correos Outlook → Mail (`transformar.py`, originales) | `D:\ClaudeTemp\correos_pa` | Proyecto común a OPP-S y Entregables; va con «Correos por Power Automate» |

## Archivos solo en la copia local (>100 MB)

Ninguno. La carpeta pesa unos 20 MB.

## Estado y pendientes

- **En producción.** App publicada 20261207T163824Z; los 10 flujos están *Started*. El App Checker guardado en el
  `.msapp` no tiene errores de fórmula: 256 avisos de accesibilidad, delegación y variables sin uso.
- La app conserva orígenes de datos duplicados sin uso (`ENTrepositorio_1`, `ENTversiones_1`) y la pantalla vieja
  `scrUsuariosEnt` ya no existe en la versión publicada.
- Las capturas de la supervisora en el manual (`f_*`) siguen siendo de noviembre.
- Límites del conector Mail: 100 correos cada 24 h y 5 cada 5 min por conexión (compartida con OPP-S).
- El ciclo de prueba del manual dejó el entregable `IT-20261123-120453` (Completado) en las listas; no consta que se
  haya borrado.
- No se pudo confirmar si los perfiles de navegador copiados en `D:\ClaudeTemp\Entregables\manual\` ya se borraron
  (la nota de sesión pedía borrarlos cuando el usuario aprobara el manual).
