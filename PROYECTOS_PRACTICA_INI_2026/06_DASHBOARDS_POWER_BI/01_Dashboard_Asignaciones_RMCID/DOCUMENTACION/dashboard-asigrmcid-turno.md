---
name: dashboard-asigrmcid-turno
description: "Reglas de negocio del dashboard ASIGRMCID (turno de asignación, cerradas) y su estructura PBIP"
metadata:
  node_type: memory
  type: project
  originSessionId: 90bd2250-3bb8-4de6-95ce-f58dc2e6f0ff
  modified: 2026-10-29T12:32:56.610Z
---

Dashboard Power BI de asignaciones RMCID (INIE-DM). Fuentes: listas SharePoint `Asig_RMCID` (ingenieros, con `Ultima_asignacion`) y `Asignaciones_RMCID` (bitácora). Desde 2026-10-28 se trabaja como proyecto `Dashboard_ASIGRMCID.pbip` (model.bim + PBIR) junto al `.pbix` original, que se dejó intacto.

- Próximo a asignar = fecha de última asignación más antigua (máx. entre `Ultima_asignacion` y la última fila de la bitácora); desempate: menos asignaciones, luego menor ID en la lista. Elegido por Claude, pendiente de que el usuario lo confirme.
- "Cerrada" = `FechaTerminado` con valor o `Estado` que contenga cerrad/terminad/complet/finaliz/resuelt. Al 2026-10-28 no había registros cerrados, así que no se sabe aún qué valor real de Estado se usa al cerrar.
- "Hoy" es la medida oculta `[Hoy]` (UTCNOW − 5 h, Panamá sin horario de verano), no TODAY(), porque el servicio corre en UTC. Si Desktop queda abierto de un día para otro, las tarjetas sin filtro muestran resultados en caché del día anterior (el usuario lo reportó el 2026-10-29 como "23 vs 24 días"): se resuelve con Actualizar.
- La relación original estaba autodetectada por `Color Tag` (vacío); se cambió a bitácora[`AsignadoID: Asignado_mail`] → lista[`Asignado_mail`].

**Why:** el usuario pidió ver el próximo a asignar según la fecha más lejana de la última asignación.
**How to apply:** conservar estas reglas al modificar medidas; si el usuario aclara el desempate o el estado de cierre, actualizar este archivo. Estilo visual: [[estilo-dashboards-ini]].
