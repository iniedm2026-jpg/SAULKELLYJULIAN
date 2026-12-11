---
name: opps-forma-de-trabajo
description: Cómo quiere el usuario recibir cambios de SharePoint y de la app OPP-S
metadata:
  node_type: memory
  type: feedback
  originSessionId: 6c09af04-7b16-444d-86bf-923029ed3d0e
  modified: 2026-10-26T23:27:32.701Z
---

Para esquemas de listas SharePoint, el usuario pide un CSV con el formato de exportación "ListSchema=..." que él importa; para la app OPP-S, código YAML de pantallas/fórmulas para pegar en Studio. Las pantallas actuales las deja en D:\FLUJOS OPPS\APPpantallas.
Las pantallas se entregan COMPLETAS (raíz "Screens:"), listas para copiar y pegar "manteniendo todo el orden", igual que la pantalla de inicio. El objeto App no se pega como YAML: App.OnStart va en un .txt sin el "=" inicial para la barra de fórmulas. Pide respaldo completo antes de cambiar nada.

**Why:** no hay acceso directo a SharePoint desde la sesión y la app no está en una solución.
**How to apply:** no intentar reutilizar tokens de otras herramientas para llegar a SharePoint (fue bloqueado); entregar CSV + YAML y publicar flujos con el MCP power-automate. Relacionado: [[opps-proyecto-ids]].
