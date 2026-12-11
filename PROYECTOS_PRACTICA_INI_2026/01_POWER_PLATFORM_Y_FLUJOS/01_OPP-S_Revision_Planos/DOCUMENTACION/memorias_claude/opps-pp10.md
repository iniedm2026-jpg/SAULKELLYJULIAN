---
name: opps-pp10
description: "PP-10 OPP-S (24/11/2026): especialista OPP-S opcional al crear la planta (srcCrear); respaldo completo 06_Respaldo_24-11-2026; sin cambios de flujos"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-24T18:30:35.516Z
---

Pedido 2026-11-24: en la ventana inicial «1. Supervisor encargado» de srcCrear, elegir también al especialista, de forma opcional. Si se elige, el supervisor no tiene que asignarlo.

- Respaldo completo previo: D:\FLUJOS OPPS\OPP-S entrega final\06_Respaldo_24-11-2026. Contiene la app publicada 20261124T135831Z (216 versiones) más el autoguardado 135949Z, con pantallas y .msapp, y los 16 flujos OPPS. App OPP-S id de1315a7-d3c1-4c5d-9a23-28e31de2af5c. Scripts en D:\ClaudeTemp\OPPS-final\pp10 (respaldar_app.mjs, respaldar_flujos.mjs).
- Generador: pp10/generar.py. Entrega para pegar: 01_App_pantallas\PP-10_24-11\srcCrear.pa.yaml.
- Controles nuevos:
  - en la ventana: cmbEspecialistaNueva (directorio O365), con lblEspTitCrear y lblEspAyudaCrear;
  - en el formulario: cmbEspecialistaCrear (OPPSencargados OPPS), lblEspecialistaCrear e icoQuitarEspCrear;
  - variable varIDEspCrear.
- Funcionamiento:
  - btnCrearEncargado registra al especialista con OPPScreateSupEncargados(...).idopps.
  - Timer1.OnTimerEnd, después de subir los adjuntos, llama a OPPScreateEncargado(Text(ID esp), Text(varIDProy)). Es el mismo flujo de «Asignar especialista»: deja el proyecto «En revisión» y envía el correo a supervisor, especialista e INI.
  - Se asigna después de subir los adjuntos porque OPPStrazabilidad, en «En revisión», no espera los 5 min de carga.
- Verificado:
  - Todos los correos de OPPS (crear, asignar, finalizar, rechazo/completado, avisos diarios) ya van a supervisor, especialista e INI. La excepción es el de creación, que va a INI y supervisor, porque el especialista recibe enseguida el de asignación.
  - Cualquier usuario OPPS que vea el proyecto, incluido el supervisor, puede editar en «En revisión» o «Comentarios rechazados».
- Pendiente: el usuario pega la pantalla y publica. Las capturas del manual de srcCrear quedan desactualizadas.

**Why:** pedido explícito; no se tocan flujos.
**How to apply:** si se cambia srcCrear, partir de la versión publicada más reciente; ver [[opps-pp6]], [[opps-forma-de-trabajo]], [[opps-manual-usuario]].
