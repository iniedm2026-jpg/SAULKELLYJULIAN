---
name: correos-mail-power-automate
description: "Desde 23/11/2026 todos los correos de OPP-S y Entregables salen por el conector Mail (Microsoft Power Automate), no por el Outlook de caejaen; límites y adaptaciones"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-23T19:54:54.640Z
---

Pedido del usuario 2026-11-23: «haz que todo lo envíe power automate, tanto para OPPS como para Entregables. absolutamente todo».

**Publicado (verificado)**
- 11 flujos en IN_Prod, con 17 acciones SendEmailV2 cambiadas a SendEmailV3 del conector Mail. La conexión Mail de caejaen es shared-sendmail-160a2b09-d910-4472-b5d9-472b88617019 (no la usa ningún otro flujo).
- Flujos ENT: notificarEstado, notificarComentario, notificarEquipo, recordatorioSemanal, reemplazarArchivo.
- Flujos OPPS: consolidadoPDF, finalizarRevisión, createEncargado, createFolderProy, diasFaltantesDiario, diasfaltantes.
- Script, originales y respaldos: D:\ClaudeTemp\correos_pa (transformar.py, original/, modificado/respaldos/).

**Adaptaciones**
- Mail no tiene Importancia. Donde era High, el asunto lleva «IMPORTANTE - » después de la etiqueta [ESI]/[Entregables]. La excepción es el aviso URGENTE de diasfaltantes.
- Mail admite un solo adjunto:
  - finalizarRevisión ya no adjunta informes; los pone como enlaces (AbsoluteUri) en el cuerpo.
  - consolidadoPDF adjunta solo el documento final y pone los informes como enlaces (Select Enlaces_informes_revision).
  - El respaldo _sin_informe de consolidadoPDF va sin adjunto y con un enlace al adjunto del proyecto (para PDF > 10 MB).
- Cada envío tiene retryPolicy fija PT1M ×10.

**Corrección 23/11 17:17Z**
- Mail V3 rechaza `cc: null` con un 400 («'cc' property expected to be the type of string»). Outlook V2 sí lo aceptaba.
- Se cambió `if(...length=0, null, join(...))` por `''` en 5 flujos: ENTnotificarEstado, ENTnotificarEquipo, ENTrecordatorioSemanal, OPPSdiasFaltantesDiario y OPPSdiasfaltantes (modificado_cc/).
- Detectado porque falló el correo «Completado» del ciclo del manual.
- CONFIRMADO 23/11 19:54Z: la corrida fallida se reenvió con D:\ClaudeTemp\Entregables\reenviar_corrida.mjs y el correo salió bien (Enviar_correo OK).

**Límites del conector Mail**
- Por conexión: 100 llamadas cada 24 h y 5 cada 5 min. Volumen medido en 30 días: 102 correos; máximo 34 en un día y 4 en 5 min.
- Cada correo trae un enlace para darse de baja que no se puede quitar. Si alguien lo usa, deja de recibir los correos de Power Automate.

**Why:** el usuario no quiere que los correos salgan como caejaen.
**How to apply:** en flujos nuevos de OPP-S/Entregables, usar Mail SendEmailV3 (request/to, cc, subject, text, files, filenames), no Outlook. Si el volumen crece, repartir los flujos en una segunda conexión Mail. Ver [[entregables-v2]], [[opps-proyecto-ids]].
