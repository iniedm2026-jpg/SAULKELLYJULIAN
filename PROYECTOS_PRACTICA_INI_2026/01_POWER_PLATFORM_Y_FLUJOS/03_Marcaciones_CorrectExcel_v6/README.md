# Marcaciones — revisión automática de marcaciones (CorrectExcel+Message v6 HTTP AUTO)

## Qué es

Solución de Power Platform que revisa las marcaciones (entrada, descanso y salida) que los colaboradores registran en el
reloj de **Turnos (Shifts) de Microsoft Teams**. El usuario la llama «flujos de marcaciones»; ningún flujo lleva esa
palabra en el nombre.

- **16 flujos «CorrectExcel+Message v6 HTTP AUTO \<sección\>»** (15 secciones de INI y el grupo INIE-SUPERVISORES), uno
  por sección, programados a diario entre las 7:00 y las 7:10. Cada uno:
  1. lee en SharePoint la configuración del supervisor (recurrencia y próxima fecha) y decide si toca procesar;
  2. pide a Microsoft Graph las *timeCards* y los *shifts* del equipo de Teams;
  3. crea el Excel del período desde una plantilla y lo prepara con una cadena de **Office Scripts**;
  4. revisa fila por fila con reglas (horas extra, jornada corta, descansos, ausencias, feriados) y pregunta al
     colaborador o al supervisor con tarjetas adaptables de Teams;
  5. escribe correcciones y notas, marca «Revisado» y avisa al supervisor con el enlace al archivo.
- **App de lienzo «Documentos de Marcaciones»**: consulta de reportes, generación bajo demanda, programación de reportes
  automáticos y de horas «SIA», administración de usuarios y secciones.
- **Flujos de apoyo** de la app (reporte bajo demanda v4, identificación del usuario, reportes SIA) y el correo diario
  **Get_Teams_TimeCards_INI-PY**.

El detalle completo (reglas, columnas, tarjetas, fallos, métricas) está en `DOCUMENTACION\marcaciones.md`.

## Autores y fechas

- Práctica profesional INI 2026 de **Julián Fumarola, Saúl Barría y Kelly Reyes**. Marcaciones es el subproyecto 1 del
  anteproyecto e informe final de Julián Fumarola. El manual de usuario lo guardó por última vez Julián Fumarola
  (30/07/2026). No consta el reparto exacto de tareas entre los tres.
- Cronología resumida (detalle en `DOCUMENTACION\marcaciones.md`, §2.2):
  - 06/2026: consulta directa a Teams por Graph (v4) y app «Documentos de Marcaciones».
  - 29–30/07/2026: versión v6 (un flujo por sección, período según la recurrencia).
  - 14/10/2026: reintentos en todas las acciones `Update_a_row*` (con Claude Code).
  - 23/11/2026: corrección C1–C5 en los 16 flujos (con Claude Code).
  - 02/12/2026: el Office Script DayOff completa las salidas no marcadas en vez de borrar la fila (con Claude Code).

## Versión incluida

| Componente | Versión | Origen de la copia |
|---|---|---|
| 16 flujos v6 | Publicados el **23/11/2026 13:15–13:18 UTC** (estado comprobado con `pa_list_flows` el 11/12/2026: siguen con esa fecha) | `D:\ClaudeTemp\marcaciones\correccion-2026-11-23\modificado\*.json` (el 03/12 se comprobó que INIE-DM vivo = este archivo) |
| Office Script DayOff+ID+Change+ErrorMarcaciones | Publicado el **02/12/2026** | `D:\ClaudeTemp\marcaciones\script-salida\dayoff.publicado.osts` (+ `dayoff.nuevo.ts`, mismo código) |
| Office Script Fórmulas | Sin cambios; copia leída el 02/12/2026 | `...\script-salida\formulas.original.osts/.ts` |
| Get_Teams_TimeCards_INI-PY | Versión viva modificada el **10/12/2026 14:19 UTC**, descargada el 11/12/2026 (solo lectura) | `D:\ClaudeTemp\RepoGitHub_descargas\03_Marcaciones\` |
| Flujos de apoyo de la app (v4 HTTP, GetEmployeeID - Julian, FlujoReporteSIA, FlujoReporteSIA-AUTO) | Última modificación 24/08, 30/07 y 14/09/2026; copia del 23/10/2026 | `D:\ClaudeTemp\Anteproyecto\inventario\flujos_marc\` |
| App «Documentos de Marcaciones» | Versión de app 2026-09-28T14:18:22Z (última modificación 12/10/2026); `.msapp` descargado el 23/10/2026 | `D:\ClaudeTemp\Anteproyecto\inventario\Documentos_de_Marcaciones.msapp` y `marc_src\Src` |

Entorno: IN_Prod. Los IDs de flujos, listas, equipos y scripts están en `DOCUMENTACION\marcaciones.md`, sección final
«Datos internos (no publicar)».

## Estructura de la carpeta

```text
03_Marcaciones_CorrectExcel_v6/
├── README.md · REPLICAR_CON_CLAUDE.md
├── MANUAL/Manual_Usuario_Reportes_SIA_Marcaciones.docx      manual de la app (v1.0, 30/07/2026)
├── ENTREGABLE/
│   ├── flujos_v6/<sección>.json                               16 flujos publicados (secreto de Graph omitido)
│   ├── flujos_apoyo/                                          TimeCards INI-PY (vivo 10/12) y 4 flujos de la app
│   ├── office_scripts/                                        DayOff publicado (.osts + .ts) y Fórmulas
│   └── app_Documentos_de_Marcaciones/                         .msapp + Src/*.pa.yaml
├── FUENTE/
│   ├── correccion-2026-11-23/     transformar.py (C1–C5), diff.py, verificar.mjs, descargar.mjs, análisis
│   ├── script-salida-2026-12-02/  simulación local, prueba en Excel Online, publicación (aplicar.mjs)
│   ├── reintentos-2026-10-14/     agregar_reintento.cjs y réplica a los 16 flujos
│   ├── analisis-inipy-2026-12-01/ comparación diario vs AUTO y correo vs Excel
│   ├── herramientas/flujo_temporal.mjs  crea, ejecuta y borra un flujo temporal de solo lectura
│   └── inventario_aux/            scripts que extrajeron el árbol y las tarjetas del flujo
└── DOCUMENTACION/
    ├── marcaciones.md             inventario técnico completo (03/12/2026)
    ├── arbol_INIE-DM.txt, cards_INIE-DM.txt   árbol de acciones y textos de tarjetas
    ├── resumen_marcaciones.txt, app_Documentos_de_Marcaciones.json   resumen y metadatos de la app
    ├── resumenes_flujos/*.txt     resumen legible de los flujos de apoyo
    ├── figuras/                   diagramas as-is, to-be, arquitectura, ER y secuencia
    └── pruebas/resultado_prueba_excel.json   prueba real del script DayOff (84 filas, 02/12)
```

## Cómo abrir o usar

- **Flujos**: viven en Power Automate (IN_Prod). Los JSON sirven para revisar, comparar o restaurar. Para editar uno,
  ver `REPLICAR_CON_CLAUDE.md` (MCP `power-automate`). Ojo: en las copias el `secret` de la acción HTTP a Graph está
  reemplazado por `<OMITIDO_POR_SEGURIDAD…>`; si se restaura un flujo desde aquí hay que volver a poner el secreto.
- **Office Scripts**: los `.osts` son el formato de OneDrive (JSON con `body`); el `.ts` es el mismo código legible.
- **App**: abrir el `.msapp` en Power Apps Studio (Abrir › Examinar) o leer las pantallas en `Src\*.pa.yaml`.
- **Usuarios**: el supervisor programa su sección en la app (pantalla ReportesAuto); el flujo de su sección corre solo.

## Manual

`MANUAL\Manual_Usuario_Reportes_SIA_Marcaciones.docx` — «Manual de usuario. Módulo de Reportes, SIA y Marcaciones
Automáticas», versión 1.0 del 30/07/2026 (su índice llega a la pág. 13). En la app, el menú de Reportes abre una copia en SharePoint. No
describe los cambios de octubre a diciembre (son internos de los flujos).

## Tecnologías y librerías

Power Automate (Recurrence, HTTP con OAuth de aplicación a Microsoft Graph, Excel Online Business «Run script» y
«Update a row», SharePoint, Teams Flow bot con tarjetas adaptables, conector Mail), Office Scripts (TypeScript), Power
Apps de lienzo (SharePoint, Office 365 Users, Power BI), SharePoint Online (sitio InventariodeEquipo). Herramientas de
trabajo: Node.js (scripts `.mjs`, sin paquetes npm), Python 3.12 (`py`), TypeScript local en `D:\ClaudeTemp\tsc` para
`simular.mjs`, servidor MCP propio `power-automate` (copia en `..\04_Flujos_Varios\_HERRAMIENTAS\mcp-power-automate`).

## Archivos no incluidos

| Qué | Ruta original | Motivo |
|---|---|---|
| Secreto de cliente de la app de Graph (campo `secret` de las acciones HTTP) | Dentro de cada flujo en Power Automate | Secreto: reemplazado en las copias |
| Versiones anteriores de los 16 flujos (antes del 23/11 y del 14/10) | `D:\ClaudeTemp\marcaciones\correccion-2026-11-23\original\` y `modificado\respaldos\`; `D:\ClaudeTemp\FLUJOS-OPPS\sesion-2026-10\` (`original_*`, `replica\`, `reintento\`, `respaldos\`, `verif*\`) | Versión anterior (además contienen el secreto) |
| Script DayOff anterior y respaldos del 02/12 | `D:\ClaudeTemp\marcaciones\script-salida\dayoff.original.*`, `respaldo_2026-12-02\` | Versión anterior |
| Get_Teams_TimeCards_INI-PY antes del 10/12 | `D:\ClaudeTemp\marcaciones\Get_Teams_TimeCards_INI-PY__*.json` | Versión anterior |
| Descargas previas a la corrección (INIC-IH, INIE-SUPERVISORES) y «Listas Unificadas INIE-SUPERVISORES» (entorno predeterminado, relación no confirmada) | `D:\ClaudeTemp\marcaciones\*.json` | Versión anterior / fuera de alcance |
| Datos de las corridas de diciembre (entradas y salidas de ejecuciones con datos personales y enlaces SAS) | `D:\ClaudeTemp\marcaciones\inipy-2026-12-01\0858…\`, `sem_*\`, `diario\`, `mapa_usuarios.json` | Datos de ejecución, no necesarios para reconstruir; los scripts de análisis sí se copiaron |
| Versiones antiguas y prototipos (CorrectExcel+Message, v1 HTTP AUTOMÁTICO, v3, SUPERVISORES v4, HTTP request, descargaarchivo) | `D:\ClaudeTemp\Anteproyecto\inventario\flujos_marc\` y Power Automate | Versión anterior (listadas en `DOCUMENTACION\marcaciones.md` §5.5) |
| App 939-INIE-DM | `D:\ClaudeTemp\Anteproyecto\inventario\939-INIE-DM.msapp` | Fuera del alcance de marcaciones |
| Plantilla `marcacionesTemplate.xlsx` y los otros 9 Office Scripts (Script7, Idioma, Idcolumn, DíasLibres, Duplicados, DuplicadosSupervisores, Separador, Excepciones, Excepciones2) | SharePoint (`/Shared Documents/Templates/`) y OneDrive de la cuenta propietaria | No hay copia local |
| Carpeta vieja | `D:\Proyectos práctica JFUMAROLA\Marcaciones` | Está vacía |

**Archivos saneados en esta copia (los originales no se tocaron):**

- El valor `secret` de la autenticación ActiveDirectoryOAuth a Graph se reemplazó por
  `<OMITIDO_POR_SEGURIDAD: ver el flujo original en Power Automate>` en 52 sitios:
  - los 16 `ENTREGABLE\flujos_v6\*.json` (3 cada uno);
  - `ENTREGABLE\flujos_apoyo\CorrectExcel+Message_INIE-DM_v4_HTTP.json` (3);
  - `Get_Teams_TimeCards_INI-PY__…json` (1).
- Las firmas `sig=` de 7 enlaces SAS en `DOCUMENTACION\app_Documentos_de_Marcaciones.json` se cambiaron por `<OMITIDO>`.
- Se dejaron el inquilino y el `clientId`, que no son secretos.
- El script que hace este saneamiento es `D:\ClaudeTemp\RepoGitHub_descargas\_scripts\sanear.py`.

Además, el `.msapp` trae dentro (`References\Resources.json`) 3 enlaces SAS de solo lectura que vencieron el
29/09/2026. Es normal en los `.msapp` y ya no dan acceso; el paquete no se modificó.

## Archivos solo en la copia local (>100 MB)

Ninguno. La carpeta pesa unos 10 MB.

## Estado y pendientes

- En producción: los 16 flujos *Started*; INIE-SM e INIC-AR reactivados el 23/11 con 10/10 ejecuciones correctas.
- **Get_Teams_TimeCards_INI-PY no se toca nunca** (pedido del usuario). Aun así, el 10/12/2026 alguien lo modificó:
  ahora los descansos sin hora muestran «--» (antes fallaba `Select_End`) y el correo lleva copia a una dirección más.
  En las memorias no consta quién hizo ese cambio.
- Pendientes conocidos (lista completa en `DOCUMENTACION\marcaciones.md` §11):
  - INIO-CE nunca procesa (su `Condition_5` compara una variable todavía vacía); el usuario no decidió.
  - El 2.º descanso se pierde.
  - Las salidas marcadas al día siguiente generan «24 Hrs Extras».
  - Las notas «Hrs Extras» pueden reemplazar notas de Teams.
  - Las ejecuciones de los lunes quedan abiertas por tarjetas sin tiempo límite.
  - `Wrkd-Break` y otras expresiones no tienen la guarda de vacíos (posible causa del fallo de INIC-IH del 30/11).
  - Restos de prueba en producción (`Delay_para_pruebas`, «Prueba de nueva funcionalidad»).
- La app no se pudo releer después del 23/10: no consta si cambió.
