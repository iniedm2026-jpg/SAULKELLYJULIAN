---
name: opps-proyecto-ids
description: "IDs de listas SharePoint, flujos y app OPP-S en el entorno IN_Prod (sitio /sites/OPPS)"
metadata:
  node_type: memory
  type: project
  originSessionId: 6c09af04-7b16-444d-86bf-923029ed3d0e
  modified: 2026-10-27T12:16:26.112Z
---

Sitio https://pancanal.sharepoint.com/sites/OPPS, entorno Power Platform "IN_Prod" (9abd7fc3-6832-e290-b7fb-b9274ab38415).
- OPPSproyectos be121953-9e1f-452d-b92a-fb760c3d72aa (Estado es Choice; No = nombre del proyecto; Title vacío)
- OPPSrepositorio (biblioteca) d0f1b4ee-a9ec-4044-83d3-edec01daae65 — columnas ProyID (lookup), editcreate (create/editado), ImgPDF (IMG/PDF), ComentariosImagen (lookup a comentarios), AdjuntosPreliminar
- OPPScomentarios c67a28d6-724b-4def-bbcb-8f2803887b0c; OPPSencargados 61031f68-c626-41e3-8141-6981e945fa30; OPPSadjuntosFinales 3c81d773-0665-4319-a183-aeea95ed40b2
- Flujo OPPStrazabilidad ad146232-0cd5-4fb9-8c2d-fac61206cea9 reconstruido el 2026-10-08; escribe por título en la lista "OPP-S trazabilidad" (renombrada ese día; en la app es 'OPP-S trazabilidad').
- PUBLICADO (2026-10-09) OPPScreateSupEncargados: ramas OPPS→INI en secuencia y la rama INI no rebaja a INI a quien ya es OPPS (scrCrear sin cambios). El archivo __CORREGIDO.json anterior quedó obsoleto. Causa del bug: btnCrearEncargado_1 envía User().Email como EmailINI.
- PUBLICADO (2026-10-09): OPPSguardadofinal solo guarda {No}_Consolidado_{fecha}.html / {No}_Rechazo_{fecha}.html en OPPSadjuntosFinales con ProyectoId. OPPSconsolidadoPDF (620d373f-4f78-4880-94f1-d8001e3dda4f, automatizado, NO Power Apps) se dispara con ese HTML → Office Script CrearZipHtml (en /Plantillas/OPPSzip.xlsx) → Adobe CreatePDFFromStaticHtml → guarda PDF, adjunta a proyecto y trazabilidad, envía el correo. Si falla zip/Adobe usa el HTML. Sin probar con ejecución real todavía.
- Flujo "Asig_RMCID" (antes "Outlook"; renombrado por el usuario 2026-10-12) (d2f87692-bc36-44c9-b2dd-d06fadceca59, IN_Prod, botón manual) editado 2026-10-12: sin el 2.º prompt ni el 2.º correo; asigna al más antiguo con Ultima_asignacion > 14 días (lista personas f3075947 en sitio InventariodeEquipo); si nadie cumple, tarjeta Teams con espera a caejaen@pancanal.com. Usa conexión Teams shared-teams-2fc2d5b6-…; la acción de esperar respuesta debe ser tipo OpenApiConnectionWebhook. Desde 2026-10-12 el disparador es "Cuando llega un correo nuevo (V3)" de rmcid@pancanal.com (excluye RE:/RV:/FW:...), lee el mensaje por /me/messages/{id} y SharePoint usa conexión Embedded. 2026-10-16: el correo de asignación se envía por Graph /me/sendMail (Enviar_correo_asignacion_con_adjuntos) con los adjuntos del original (inline con contentId) porque Send_an_email_(V2) no admite imágenes cid; Send_an_email_(V2) quedó solo como respaldo si ese envío falla. Respaldo previo: flujos/Asig_RMCID__ANTES_imagenes_inline.json.
- 2026-10-23 Asig_RMCID: sin filtro RE:/FW: en el disparador (había descartado el FW: del 19-oct, JTE Safety Wheels); ahora solo procesa el PRIMER correo de cada conversationId (busca otros correos de la conversación en el buzón y en Asignaciones_RMCID.ConversacionOrigen). El correo de asignación se crea como borrador + send para guardar ConversacionAsignacion. Lista Asignaciones_RMCID (c2cb02c7) con columnas nuevas Estado (Asignada/Terminada), CorreoAsignado, ConversacionOrigen, ConversacionAsignacion, FechaTerminado, ComentarioCierre. Respaldo: flujos/Asig_RMCID__ANTES_primer_correo.json.
- 2026-10-23 Asig_RMCID_Terminado (b4f9c100-f1f5-48c4-97dd-48638f975b27): correo nuevo con asunto "Asignación para" (no de caejaen) → lee uniqueBody en texto → busca la asignación por ConversacionAsignacion o por remitente+nombre en el asunto → si el remitente es el asignado, clasifica con el prompt del sistema AI Classify (2bcd7b94-50bc-4767-af4a-367c63fb5487, entradas inputText/inputCategories) → si TERMINADA marca Estado=Terminada, FechaTerminado y ComentarioCierre. Clasificación probada con 17 frases; sin prueba real de extremo a extremo.
- App canvas OPP-S no está en una solución: los cambios se entregan como YAML para pegar en Studio.
- 2026-10-27: flujo nuevo OPPSdiasFaltantesDiario df55d5f9-6802-471c-b7b1-1bf383b78b62 (recurrencia diaria 6:00 Panamá; actualiza Dias_Faltantes y envía avisos [ESI]). Detalle de la entrega final en [[opps-entrega-final]].

**Why:** la conexión directa a SharePoint (MCP m365) no está disponible: el CLI de M365 requiere un appId de Entra que no está configurado.
**How to apply:** ver [[opps-forma-de-trabajo]].
