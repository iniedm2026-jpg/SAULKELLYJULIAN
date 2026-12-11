---
name: opps-pp6
description: "PP-6 OPP-S (19/11/2026) — cuadro de confirmar eliminar, informes en correos/adjuntos del proyecto/trazabilidad; flujos publicados, pantallas por pegar"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-19T19:45:31.376Z
---

PP-6 (pedido y aprobado 2026-11-19) sobre la app publicada versión 192 = 20261119T190015Z (el usuario publicó PP-5 con ajustes de posición; borrador 193 idéntico). Trabajo en D:\ClaudeTemp\OPPS-final\pp6 (generar.py pantallas, generar_flujos.mjs flujos, pfx_pp6 pruebas Power Fx, dif_flujos.mjs). Entrega: "OPP-S entrega final\01_App_pantallas\PP-6_19-11" (scrInicio, scrTrazabilidad + respaldo_antes_publicado_19-11 con msapp, pantallas y 16 flujos).
- Eliminar: btnEliminarInicio abre ctnConfirmarEliminar (+RectangleConfirmarEliminar; vars varEliminarProy, verCtnEliminar, varEliminando).
- Informes: nombre en adjuntos del proyecto "Informe {edición|corrección|revisión} yyyyMMdd-HHmmss - nombre" (corrección = proyecto en "Comentarios rechazados"); en el comentario "Informe {edición|corrección} - nombre". Miniatura de Inicio los excluye.
- Flujos ACTUALIZADOS en IN_Prod 19/11 ~19:43Z (respaldos en pp6/flujos_antes y pp6/flujos_nuevos/respaldos): OPPSinformeAdjunto (adjunta al proyecto y responde después), OPPSfinalizarRevisión (espera 1 min, informes de comentarios sin AprobadoRechazado → correo + registro de trazabilidad del estado "Pendiente aprobación"/"Pendiente de aprobación posterior a rechazo"), OPPSconsolidadoPDF (informe revisión del proyecto de los 30 min previos → correo con el PDF + registro). Correos con informes tienen copia "sin informes" si fallan.
- scrTrazabilidad: htmlInfTraza lista adjuntos del registro con Tipo "Informe…" en AdjuntosJSON; galAdjTraza los excluye.

**Why:** pedido explícito; no tocar OPPSpdf, OPPSguardadofinal, OPPStrazabilidad ni el editor.
**How to apply:** si algo falla, restaurar los flujos desde pp6/flujos_antes y la app a la versión 192. Ver [[opps-pp5]].

- PP-7 (19/11, sobre versión publicada 196 = 20261119T202551Z, tras publicar PP-6 en 194-196): mínimo de símbolos 8 → 2 px en scrEditorImagenFinal_2 (btnSimTamMenos_3, txtSimTam_3, btnSimTamMas_3) y piso de dibujo s/sh 4 → 2 (imgFantasma_3.Image, lblSvg_3.Text); solo 11 líneas. Entrega "01_App_pantallas\PP-7_19-11" (+ respaldo de la 196). Trabajo en D:\ClaudeTemp\OPPS-final\pp7.

- PP-8 (19/11 ~22:21Z, aprobado): prueba real proyecto 163 (ciclo en 4 min) mostró 2 fallas. (1) OPPSfinalizarRevisión: los comentarios de la vuelta ahora se toman AL FINALIZAR (scope Comentarios_al_finalizar → varIdsRonda) antes de Update_item; antes, si el revisor revisaba dentro del minuto de espera, el informe se perdía. Búsqueda del registro de trazabilidad: margen -1 min (antes -5). (2) OPPSconsolidadoPDF: informes de revisión solo posteriores al HTML de la revisión anterior del proyecto (REST ProyectoIdId en OPPSadjuntosFinales, varSelloMinRev) y ≤ HTML actual + 1 min; antes tomaba todos los de 30 min. Probado con flujo temporal (borrado). Generador pp8/generar_flujos.mjs; respaldo previo pp8/flujos_antes y "01_App_pantallas\PP-8_19-11\respaldo_antes_publicado_19-11\flujos". Verificado: aviso diario ya excluye Completado; los 5 flujos con correo ya incluyen al Supervisor OPP-S del proyecto (sin cambios).

- PP-9 (20/11 13:00Z): OPPSdiasfaltantes (1eae07e6) reescrito y publicado: diario 6:50, NO cambia Estado (antes escribía "Vencido"/"Próximo a vencer", que ni existen en la columna), actualiza solo Dias_Faltantes (texto, desde Fecha_vencimiento) y con ≤5 días o vencido envía correo URGENTE importancia High (destinatarios como el aviso diario). Generador pp9/generar_flujos.mjs, prueba temporal OK (correo solo a caejaen). HECHO 20/11 13:09Z a pedido del usuario: OPPSdiasFaltantesDiario pasó de 7:30 a 6:40 (solo la hora) para correr antes que OPPSdiasfaltantes (6:50) y no perder sus avisos.
