# Dashboard de asignaciones RMCID (INIE-DM)

## Qué es
Informe de Power BI de una sola página para seguir las asignaciones de trabajo de los ingenieros de INIE-DM. Lee dos listas de SharePoint del sitio `https://pancanal.sharepoint.com/sites/InventariodeEquipo`:
- `Asig_RMCID`: ingenieros, con la columna `Ultima_asignacion`.
- `Asignaciones_RMCID`: bitácora de asignaciones (estado, fechas y comentario de cierre).

Muestra:
- el resumen (total, abiertas y cerradas);
- el **próximo a asignar** y el siguiente en turno, con los días sin asignación;
- la última asignación y la última cerrada;
- la tabla «Turno de asignación» (n.º 1 = más tiempo sin recibir asignación) y las barras de días sin asignación;
- las asignaciones por ingeniero y el detalle, con segmentadores de estado e ingeniero.

El diseño imita el del «INI - DASHBOARD AF26» (proyecto 02 de esta categoría).

![Vista previa](DOCUMENTACION/vista_previa_maqueta_datos_ejemplo.png)

*Vista previa: maqueta del informe, armada con la definición del reporte (posiciones, colores y títulos de cada visual) y **datos de ejemplo**. No muestra datos reales de asignaciones.*

## Autores y fechas
- Hecho con Claude Code el 28 y 29/10/2026, en el PC de la práctica (sesión `D--dashboard-asgrmcid`). La transcripción ya no existe; solo quedan las memorias.
- No se puede confirmar cuál de los practicantes (Julián Fumarola, Saúl Barría o Kelly Reyes) lo pidió.

## Versión incluida
- `Dashboard Asignaciones.pbix` y `Dashboard Asignaciones.pbip` (formato TMDL + PBIR), guardados el **29/10/2026 a las 08:33**. Es la última versión.
- Ruta original: `D:\dashboard asgrmcid\`.
- Proviene de `Dashboard_ASIGRMCID.pbip`, que Claude editó como `model.bim` + PBIR el 28 y 29/10, y que luego se guardó con otro nombre desde Power BI Desktop. El contenido es el mismo: mismas 22 medidas y mismos objetos visuales. Solo cambian el nombre de la página («Page 1» pasó a «Asig_RMCID») y el formato del modelo (`model.bim` pasó a TMDL).
- La última copia de autorrecuperación de Desktop es del 31/10/2026: `C:\Users\FABLAB\Microsoft\Power BI Desktop Store App\AutoRecovery\~$Dashboard Asignaciones (Recovered …).pbix`. No se copió.

## Estructura de la carpeta
```
ENTREGABLE/Dashboard Asignaciones.pbix          informe listo para abrir/publicar
FUENTE/Dashboard Asignaciones.pbip              proyecto PBIP (abre el informe y el modelo)
FUENTE/Dashboard Asignaciones.Report/           definición PBIR (página, visuales, tema y logo)
FUENTE/Dashboard Asignaciones.SemanticModel/    modelo en TMDL (tablas, medidas DAX, relaciones)
FUENTE/.gitignore                               excluye .pbi/localSettings.json y .pbi/cache.abf
DOCUMENTACION/dashboard-asigrmcid-turno.md      reglas de negocio (memoria de Claude)
DOCUMENTACION/estilo-dashboards-ini.md          guía de estilo visual (memoria de Claude)
```

## Cómo abrir o usar
- Abre `ENTREGABLE/Dashboard Asignaciones.pbix` con Power BI Desktop y pulsa **Actualizar**. Necesitas una cuenta de la ACP con acceso al sitio de SharePoint `InventariodeEquipo`.
- Para editar como código, abre `FUENTE/Dashboard Asignaciones.pbip`. Hace falta un Power BI Desktop con soporte de proyectos PBIP/TMDL. La primera vez el modelo se abre sin datos en caché, así que pulsa **Actualizar**.
- Si Desktop queda abierto de un día para otro, las tarjetas muestran los días del día anterior (en caché). Se arregla con **Actualizar**.

## Manual
No existe un manual de usuario. Las reglas de negocio están en `DOCUMENTACION/dashboard-asigrmcid-turno.md`.

## Tecnologías y librerías
- Power BI Desktop con PBIP: informe PBIR y modelo semántico en TMDL.
- DAX y Power Query (M) con el conector `SharePoint.Tables` (Implementation 2.0).
- Tema base `CY24SU10` + `Tema_Personalizado_Power_BI08077577412984793.json` (incluidos en `StaticResources`).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\dashboard asgrmcid\Dashboard_ASIGRMCID.pbip`, `.Report\`, `.SemanticModel\` (con `model.bim`) | Versión anterior (29/10/2026 08:32), mismo contenido |
| `D:\dashboard asgrmcid\Dashboard_ASIGRMCID.pbix` (28/10/2026 15:09) | Versión anterior / `.pbix` original |
| `…\.SemanticModel\.pbi\cache.abf` | Caché de datos de Desktop (en `.gitignore`) |
| `…\.pbi\localSettings.json` | Ajustes locales de Desktop (en `.gitignore`) |
| `C:\Users\FABLAB\Microsoft\Power BI Desktop Store App\TempSaves\` y `AutoRecovery\` | Copias temporales de Desktop |

No se encontraron secretos: el modelo solo contiene la URL del sitio de SharePoint. Las credenciales las pide Desktop.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Terminado y en uso desde el 29/10/2026.
- **Pendiente de confirmar con el usuario**, según la memoria:
  - El desempate del «próximo a asignar» (primero menos asignaciones, luego menor ID) lo eligió Claude.
  - Al 28/10/2026 no había registros cerrados, así que no se sabe qué valor real de `Estado` se usa al cerrar. La medida acepta `FechaTerminado` con valor o un `Estado` que contenga cerrad/terminad/complet/finaliz/resuelt.
