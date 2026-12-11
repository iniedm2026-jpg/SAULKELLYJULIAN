---
name: opps-power-automate
description: Dónde están los flujos de Power Automate de la app OPPS y cómo editarlos desde Claude Code (MCP power-automate)
metadata:
  node_type: memory
  type: reference
  originSessionId: 87234e32-c0d6-4c9e-87b1-c5e9e745b669
  modified: 2026-10-07T20:29:32.396Z
---

Flujos de la app OPPS (Power Apps sobre SharePoint: OPPSproyectos, OPPSrepositorio, OPPScomentarios) están en el entorno **IN_Prod** (producción, https://org5f846991.crm.dynamics.com/), no en una solución. Ej.: OPPSfinalizarRevisión (1723d498-bdcf-4ad0-a94c-20ee0e73fa8e), OPPSguardadofinal, OPPStrazabilidad, OPPSgetPdf, OPPScreate*. IN_DevTest solo tiene OPPScreate/OPPStestcreate.

Cuenta autorizada para los flujos: caejaen@pancanal.com (confirmado por el usuario el 2026-10-07).

Edición: MCP propio "power-automate" (scope user) en C:\Users\FABLAB\mcp-servers\power-automate\ (server.mjs sin dependencias; login.mjs para sesión; token en %USERPROFILE%\.power-automate-mcp\token.json). Flujo de trabajo: pa_get_flow → editar JSON en D:\OPP-S\flujos\ → pa_update_flow (respaldo automático en flujos\respaldos\). El MCP pac-cli no edita flujos.

npm no funciona en esta red (FortiGate intercepta TLS con certificado no confiable) — no usar paquetes npm.

**How to apply:** son flujos de producción; confirmar con el usuario antes de pa_update_flow / pa_set_flow_state.
