# Flujos varios de Power Automate (INI 2026)

## Qué es

Flujos pequeños e independientes hechos o corregidos con Claude Code durante la práctica. Cada uno tiene su subcarpeta
con su propio `README.md`:

| Subcarpeta | Flujo(s) | Entorno | Qué hace |
|---|---|---|---|
| `01_LM_VMO` | LM_VMO | IN_DevTest | Cada día a las 6:00 copia a la lista maestra «LM-Proyectos» los proyectos de VMO que aún no existen. Solo crea, nunca edita |
| `02_TICKETS_SAA` | TICKETS_SAA_Actualizar_Excel + Office Script ActualizarTICKETS | IN_Prod | Cada día a las 6:00 copia la tabla TICKETS del modelo de Power BI «TICKET_SAA» a `TICKETS.xlsx` y refresca el modelo del dashboard |
| `03_OBS_Calendario_Cumpleanos` | OBS Automatización Calendario | IN_Prod | El día 28 a las 5:00 genera el PNG 4K (3840×2160) con los cumpleaños INI del mes siguiente (HTML → Adobe) |
| `04_Correos_Power_Automate` | Cambio en 11 flujos de **OPP-S** y **Gestión de Entregables** | IN_Prod | Desde el 23/11/2026 todos sus correos salen por el conector Mail y no por el Outlook de la cuenta de trabajo |
| `05_Asig_RMCID` | Asig_RMCID y Asig_RMCID_Terminado | IN_Prod | Asigna los correos del buzón RMCID a la persona disponible más antigua y registra cuándo termina la tarea (con clasificación por IA) |
| `_HERRAMIENTAS` | — | — | Servidor MCP `power-automate` (sin token) y `flujo_temporal.mjs` |

«Correos por Power Automate» no es un flujo propio. Es un cambio transversal que afecta a los proyectos
`01_…OPP-S` y `02_Gestion_Entregables_v2` de esta misma categoría: las versiones vigentes de esos flujos están también
en sus proyectos.

![Vista previa](03_OBS_Calendario_Cumpleanos/DOCUMENTACION/vista_previa_calendario_sin_nombres.png)

*Vista previa: calendario de cumpleaños de diciembre de 2026 para las pantallas, generado por el flujo. Los nombres del personal están difuminados.*

## Autores y fechas

- Práctica profesional INI 2026 de **Julián Fumarola, Saúl Barría y Kelly Reyes**. No consta quién de los tres pidió
  cada flujo.
- Fechas de trabajo con Claude Code:
  - Asig_RMCID: 12, 16 y 23/10/2026.
  - LM_VMO: 20/10/2026.
  - TICKETS_SAA: 21/10/2026.
  - Correos: 23/11/2026.
  - OBS calendario: 01/12/2026.

## Versión incluida

Todas las definiciones de flujo son la **versión viva descargada el 11/12/2026** con `pa_get_flow`, en solo lectura,
a `D:\ClaudeTemp\RepoGitHub_descargas\04_Flujos_Varios\`. La excepción es Correos: sus 11 flujos son los publicados el
23/11; el 11/12 se comprobó que los OPPS son idénticos a la versión viva del 03/12.

| Flujo | Última modificación (UTC) |
|---|---|
| LM_VMO | 20/10/2026 20:49 |
| TICKETS_SAA_Actualizar_Excel | 21/10/2026 15:43 |
| Asig_RMCID | 23/10/2026 18:49 |
| Asig_RMCID_Terminado | 23/10/2026 19:09 |
| OBS Automatización Calendario | 01/12/2026 14:31 |
| 11 flujos con correo (OPPS*/ENT*) | 23/11/2026, 16:36–17:17 |

Rutas originales de trabajo: `D:\ClaudeTemp\FLUJOS-OPPS\` (sesion-2026-10, rmcid-2026-10-23, herramientas),
`D:\ClaudeTemp\OBS-calendario\`, `D:\ClaudeTemp\correos_pa\`, `D:\FLUJOS OPPS\LM VMO\`, `D:\FLUJOS OPPS\flujos\`.

## Estructura de la carpeta

```text
04_Flujos_Varios/
├── README.md · REPLICAR_CON_CLAUDE.md
├── 01_LM_VMO/                       README · ENTREGABLE (flujo) · FUENTE (generador y pruebas) · DATOS (CSV)
├── 02_TICKETS_SAA/                  README · ENTREGABLE (flujo + Office Script) · FUENTE
├── 03_OBS_Calendario_Cumpleanos/    README · ENTREGABLE (flujo + PNG de ejemplo) · FUENTE (generar.py) · DATOS (adornos 4K) · DOCUMENTACION
├── 04_Correos_Power_Automate/       README · ENTREGABLE (11 flujos resultantes) · FUENTE (transformar.py…) · DOCUMENTACION
├── 05_Asig_RMCID/                   README · ENTREGABLE (2 flujos) · FUENTE
└── _HERRAMIENTAS/
    ├── flujo_temporal.mjs           crea, ejecuta y borra un flujo temporal (lecturas de SharePoint/Graph)
    └── mcp-power-automate/          server.mjs, lib.mjs, login.mjs (servidor MCP propio, sin dependencias)
```

## Cómo abrir o usar

Los flujos funcionan en Power Automate. Los JSON sirven para revisar, comparar o restaurar con `pa_update_flow`
(ver `REPLICAR_CON_CLAUDE.md`). Los scripts `.mjs` y `.cjs` se ejecutan con `node`; los `.py` con `py`. Llevan rutas
absolutas de `D:\ClaudeTemp\...` y del MCP en `C:\Users\FABLAB\mcp-servers\power-automate\`.

## Manual

No hay manuales de usuario: son flujos automáticos sin interfaz. Cada `README.md` de subcarpeta explica cómo funciona.

## Tecnologías y librerías

- Power Automate: Recurrence, SharePoint (incluida «Enviar solicitud HTTP»), Excel Online (Business) «Ejecutar script»,
  Power BI (ExecuteDatasetQuery, RefreshDataset), Adobe PDF Services, Office 365 Outlook y Graph `/me/…`, Teams
  (tarjetas adaptables con espera), AI Builder (prompts) y Mail (SendEmailV3).
- Office Scripts (TypeScript).
- Node.js sin npm y Python 3.12 (`py`).

## Archivos no incluidos

| Qué | Ruta original | Motivo |
|---|---|---|
| Token del MCP (`token.json`) | `%USERPROFILE%\.power-automate-mcp\token.json` | Secreto |
| Versiones anteriores de LM_VMO (`original_`, `nuevo`, `v2`–`v4`, `verif`, `respaldos`, `*__ANTES*`) | `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\lmvmo\`, `D:\FLUJOS OPPS\flujos\LM_VMO__ANTES_carga_VMO.json` | Versión anterior |
| Versiones anteriores de TICKETS (`gen.json`, `prueba_TICKETS.json`, `final*.json`, `usuario\`, `verif*`, `respaldos`) | `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\tickets\`, `D:\FLUJOS OPPS\flujos\TICKETS_SAA_Actualizar_Excel__ANTES.json` | Versión anterior |
| Versiones anteriores de Asig_RMCID (antes llamado «Outlook») y Terminado | `D:\FLUJOS OPPS\flujos\Outlook__*.json`, `Asig_RMCID__ANTES_*.json`, `Asig_RMCID_Terminado__ANTES.json`; `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\rmcid\` y `rmcid-2026-10-23\` (`*_nuevo.json`, `*__ANTES*`, `respaldos`, `verif`) | Versión anterior |
| Salidas de la API del correo original de RMCID | `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\rmcid\run\` | Datos de ejecución (correos reales) |
| Versiones anteriores del calendario y pruebas intermedias (`generar.antes_*.py`, `definicion*.json`, `adornos\`, `adornos2\`, `z12*`, `zip_default`, `salida_default.*`, `adobe*_2026-12.*`, `q_*.png`, `zoom_*.png`) | `D:\ClaudeTemp\OBS-calendario\` | Versión anterior o prueba intermedia |
| Lista de cumpleaños descargada (`listas.json`: nombres y fechas) | `D:\ClaudeTemp\OBS-calendario\listas.json` | Datos personales no necesarios: el flujo los lee de SharePoint y `leer_listas.mjs` los vuelve a descargar |
| Flujos de otras áreas leídos como referencia (`OBS-calendario\marcaciones\`, `lmvmo\ref\VMO_TRIGGER…json`) | idem | Fuera de alcance |
| Originales de los 11 flujos antes del cambio de correo y sus respaldos | `D:\ClaudeTemp\correos_pa\original\`, `modificado\respaldos\`, `modificado_cc\respaldos\` | Versión anterior |

## Archivos solo en la copia local (>100 MB)

Ninguno. La carpeta pesa unos 4 MB.

## Estado y pendientes

- Los 5 flujos propios están *Started* al 11/12/2026.
- **TEMP_Leer_TICKETS** (IN_Prod, creado el 21/10/2026) sigue existiendo y *Started*. Es un flujo temporal de lectura
  que debió borrarse. Pendiente: borrarlo, con permiso del usuario.
- LM_VMO: en LM quedaron 3 proyectos con el prefijo «Nombre del proyecto:» duplicado (VMO 111, 115 y 211). Debe
  corregirlos el usuario a mano. La lista LM se busca por título (`'LM-Proyectos'`); ese título se dedujo del nombre del
  CSV.
- OBS: unos 9 nombres están invertidos en la lista de cumpleaños («NOMBRE, APELLIDO»). La lista de feriados llegaba
  solo hasta el 1/1/2027: hay que completarla para 2027.
- Asig_RMCID_Terminado: la clasificación se probó con 17 frases, pero no hubo una prueba real de extremo a extremo.
- Correos: el conector Mail admite 100 correos cada 24 h y 5 cada 5 min por conexión. Cada correo trae un enlace de baja
  que no se puede quitar.
