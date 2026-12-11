# Replicar o continuar con Claude: Dashboard de asignaciones RMCID

## Contexto mínimo
Informe de Power BI que indica a qué ingeniero de INIE-DM le toca la siguiente asignación y cómo van las asignaciones (abiertas, cerradas y detalle). Lee dos listas de SharePoint del sitio `https://pancanal.sharepoint.com/sites/InventariodeEquipo`:
- `Asig_RMCID`: ingenieros, con `Ultima_asignacion` y `Asignado_mail`.
- `Asignaciones_RMCID`: bitácora, con `AsignadoID: Asignado_mail`, `Estado`, `FechaTerminado` y `ComentarioCierre`.

## Requisitos del equipo
- Windows 10 con **Power BI Desktop** (versión de la Microsoft Store en este PC) y la vista previa de **proyectos PBIP / TMDL** activada.
- Cuenta de la ACP con permiso de lectura en el sitio de SharePoint `InventariodeEquipo`.
- El disco C: está casi lleno: trabaja en `D:\` (por ejemplo `D:\ClaudeTemp\<proyecto>`).
- Claude no puede pulsar «Actualizar» en Desktop sin automatizar la interfaz. Lo normal es que Claude edite los archivos de texto (TMDL/PBIR) con Desktop **cerrado**, y que el usuario los abra y actualice.

## Pasos para reconstruir, ejecutar y probar
1. Copia la carpeta `FUENTE\` a una ruta de trabajo, por ejemplo `D:\dashboard asgrmcid\`.
2. Abre `Dashboard Asignaciones.pbip` en Power BI Desktop y pulsa **Actualizar** (pedirá iniciar sesión con la cuenta de la ACP).
3. Para cambiar medidas, edita `Dashboard Asignaciones.SemanticModel\definition\tables\Asig_RMCID.tmdl` o `Asignaciones_RMCID.tmdl` con Desktop cerrado. Las medidas del turno están en la carpeta de visualización «Turno de asignación».
4. Para cambiar visuales, edita `Dashboard Asignaciones.Report\definition\pages\82dcc9b9a73339c99268\visuals\<id>\visual.json`. Los ID legibles (`proximo_*`, `turno_*`, `resumen_*`, `ultima_*`, `cerrada_*`) son los que creó Claude.
5. Abre de nuevo el `.pbip` y comprueba que no haya errores. Para obtener un `.pbix`, usa **Archivo > Guardar como > .pbix**.

## Prompt sugerido
```text
Trabaja en D:\dashboard asgrmcid (copia de 06_DASHBOARDS_POWER_BI\01_Dashboard_Asignaciones_RMCID\FUENTE).
Es un informe Power BI en formato PBIP (PBIR + modelo TMDL) que lee las listas de SharePoint
Asig_RMCID y Asignaciones_RMCID del sitio pancanal.sharepoint.com/sites/InventariodeEquipo.
Lee primero README.md y DOCUMENTACION\dashboard-asigrmcid-turno.md y respeta esas reglas:
- Próximo a asignar = fecha de última asignación más antigua (máx. entre Ultima_asignacion y la
  última fila de la bitácora); desempate: menos asignaciones y luego menor ID.
- "Hoy" es la medida oculta [Hoy] = UTCNOW() - 5 h (Panamá), no TODAY().
- Relación: Asignaciones_RMCID[AsignadoID: Asignado_mail] -> Asig_RMCID[Asignado_mail].
- Estilo visual igual al de "INI - DASHBOARD AF26" (DOCUMENTACION\estilo-dashboards-ini.md).
Edita solo con Power BI Desktop cerrado y dime qué debo abrir y actualizar para comprobarlo.
Cambio que necesito: <describe el cambio>
```

## Decisiones de diseño y lecciones aprendidas
- **Próximo a asignar**: es el ingeniero con la última asignación más antigua. Se toma el máximo entre `Ultima_asignacion` de la lista y la última fila de la bitácora. Desempate: menos asignaciones y, si siguen iguales, menor ID. Lo eligió Claude y falta que el usuario lo confirme.
- **Cerrada**: `FechaTerminado` con valor, o `Estado` que contenga cerrad/terminad/complet/finaliz/resuelt. Al 28/10/2026 no había cerradas, así que el valor real de `Estado` está por confirmar.
- **Hoy**: medida oculta `[Hoy]` = `UTCNOW() - 5/24`. El servicio de Power BI corre en UTC y Panamá no tiene horario de verano. Si Desktop queda abierto de un día para otro, las tarjetas muestran el día anterior («23 vs 24 días», reportado el 29/10/2026). Se arregla con **Actualizar**.
- **Relación**: Desktop había autodetectado una relación por `Color Tag`, una columna vacía. Se reemplazó por bitácora `[AsignadoID: Asignado_mail]` → lista `[Asignado_mail]`.
- **Estilo**:
  - Tema `CY24SU10` + tema personalizado (#03405c principal, #ff7c44 naranja).
  - Encabezado azul marino #262548 de 680 px con el logo del Canal, la sigla y «División de Ingeniería».
  - Tarjetas blancas redondeadas con sombra, montadas sobre el borde del encabezado.
  - Títulos en mayúsculas #3F3E6C y lienzo gris.
- **Errores a evitar**:
  - No edites los archivos con Desktop abierto, porque Desktop los sobrescribe al guardar.
  - No subas `cache.abf` ni `localSettings.json`.

## Cómo verificar que quedó bien
- El `.pbip` abre sin errores de esquema y **Actualizar** termina sin fallos de consulta.
- La tarjeta «Próximo a asignar» coincide con la fila n.º 1 de la tabla «Turno de asignación».
- Los días sin asignación cambian al día siguiente después de **Actualizar**.
- Total = Abiertas + Cerradas en las tarjetas de resumen.
