---
name: opps-pp5
description: "PP-5 OPP-S (18/11/2026) — tipos de diseño, eliminar proyecto nuevo, filtro por defecto, informe adjunto; preparado SIN publicar"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-19T19:45:35.896Z
---

PP-5 (pedido 2026-11-18) hecho sobre la app PUBLICADA 20261112T160133Z (descargada con scripts/descargar_app_publicada.mjs: la SAS de versiones viejas expira, se usa appUris del app). Generador D:\ClaudeTemp\OPPS-final\pp5\generar.py (reemplazos exactos) → pp5/borradores; entrega en "OPP-S entrega final\01_App_pantallas\PP-5_18-11" (3 pantallas + respaldo_antes_publicado_12-11 con msapp, pantallas y 14 flujos + flujos_nuevos_sin_publicar).
- 1: srcCrear ComboBox1_2 = Diseño conceptual / Diseño final ACP / Diseño final contratista; lblTipoInicio.Width 165. La columna Choice ConceptualFinal (OPPSproyectos) NO se cambió: hay que poner esas 3 opciones en SharePoint (flujo temporal OPPStmpTiposDiseno preparado). Los flujos solo muestran el valor (nada compara "Conceptual"/"Final").
- 2: btnEliminarInicio (fila de acciones 1, dos clics) → flujo nuevo OPPSeliminarProyecto (recicla carpeta(s) ProyIDId y el proyecto; solo si Estado "Pendiente por asignar especialista", sin Encargado_OPPS ni Comentarios).
- 3: Gallery2 por defecto Estado <> Completado de cualquier año; orden nuevos+rechazados primero.
- 4: informe = adjunto del ítem de OPPScomentarios vía flujo nuevo OPPSinformeAdjunto (Tipo edicion: espera a que OPPSpdf cree el comentario; revision: IDs). Editor: ctnInformeEdicion_2/attInformeEdicion_2; inicio: attInformeRevision en ctnConfirmarFinalizar; HtmlText1 muestra enlaces. OPPSpdf y OPPSguardadofinal NO se tocaron.
- PP-5 correos: revisados 6 correos en 5 flujos + ejecuciones reales: todos incluyen al Encargado INI; sin cambios.
- 2026-11-18 el usuario eligió "No publicar". 2026-11-19 pidió publicar: prueba de solo lectura OK; creados en IN_Prod OPPSinformeAdjunto (fdc1695e-8c22-4661-9328-c76859ba50e1) y OPPSeliminarProyecto (3ef086fd-fef8-4e21-9bf3-d744bae77d7c), ambos Started; columna ConceptualFinal cambiada a las 3 opciones (antes: Conceptual/Final, esquema guardado en pp5/publicacion/columna_ConceptualFinal_antes.json); temporales OPPStmp* borrados. Las pantallas NO se pueden publicar por API: el usuario las pega en Studio. Versión para restablecer: 185 = 20261112T160133Z (pp5/publicacion/versiones_antes.json).

- 19/11 el usuario publicó PP-5 (versión 192); OPPSinformeAdjunto se amplió en PP-6, ver [[opps-pp6]].

**Why:** el usuario exige partir de la versión subida, no de la carpeta local, y no romper lo que funciona.
**How to apply:** antes de publicar, confirmar; ver [[opps-entrega-final]] y [[opps-forma-de-trabajo]].
