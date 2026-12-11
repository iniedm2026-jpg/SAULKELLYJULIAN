---
name: entregables-v2
description: "Gestión de Entregables v2 (19/11/2026): reformulación de la app GestionEntregables siguiendo OPP-S; respaldo, diseño, entregables y pendientes"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-23T17:27:05.225Z
---

Pedido 2026-11-19 (después de cerrar OPP-S PP-8). App GestionEntregables 3d28b61a-4e7b-4830-a461-8f3e474c3913 (IN_Prod, publicada 20261020T153915Z, powerfxv1=false, límite 500 filas); sitio https://pancanal.sharepoint.com/sites/ENTgestionEntregables (listas ENTentregables, ENTencargados, ENThistorial, ENTproyectos, ENTversiones, biblioteca ENTrepositorio). 7 flujos ENT* en IN_Prod (ENTcrearEntregable ddf0e08e, ENTreemplazarArchivo de9460f5, ENTnotificarEstado 4ef9434a, ENTtrazabilidad 555a429d, ENTagregarEquipo 198e65ec, ENTcrearProyecto 95509885, ENTsetupSharePoint b8ec6110). App vieja Entregables1 (lista Entregables1 en sitio InventariodeEquipo).
- Respaldo completo (apps, 7 flujos, sitio y lista vieja): D:\FLUJOS OPPS\Entregables\00_Respaldo_19-11-2026. Las columnas "…0" duplicadas vienen de correr ENTsetupSharePoint dos veces (createfieldasxml Options 25).
- Diseño en D:\ClaudeTemp\Entregables\diseno.md: categorías DC/DPF/E/PFE/IT, secciones INIEDM/INIEEE/INIESM, roles Responsable→Supervisor→Editores→Gerente(+Informado), estados En edición/Pendiente de revisión/En revisión/Con observaciones/Completado/Anulado + NivelRevision, listas de correos ";a;b;", comentarios ENTcomentarios (En la app | Correo prioridad alta), sin proyectos obligatorios.
- Generadores: esquema_sp.mjs (idempotente, flujo temporal), generar_flujos.mjs (7 flujos → flujos_nuevos), generar_app.py + pa.py/app_*.py (pantallas → borradores, valida YAML/esquema/sintaxis), ent_bind (tipos con Power Fx 1.8.1; errores restantes solo de DropShadow/TextMode/Live/datacard).
- Entregado para pegar: D:\FLUJOS OPPS\Entregables\01_App_pantallas (scrInicioEnt, scrCrearEnt, scrDetalleEnt, App_OnStart.txt). scrUsuariosEnt queda obsoleta.
- APLICADO 2026-11-20 (aprobado): esquema SharePoint (lista ENTcomentarios 74362fc8, 32 columnas; en comentarios la versión es VersionArchivo porque Version choca con la del sistema; Estado/Rol con opciones nuevas; Admin caejaen ID 15). Un duplicado ResponsableActualEmails0 creado por un GET transitorio fallido se borró; esquema_sp.mjs ahora busca por $filter InternalName (no por fallo). Flujos publicados y verificados: 4 actualizados (respaldos en ClaudeTemp/Entregables/flujos_nuevos/respaldos) + ENTrecordatorioSemanal ebed5a33 (diario 7:00), ENTnotificarComentario 458bb688, ENTnotificarEquipo d51491aa. Prueba de nombres OK. Falta: el usuario pega pantallas, agrega ENTcomentarios y vuelve a agregar ENTcrearEntregable en Studio, publica; primera prueba real desde la app.
- 20/11: scrDetalleEnt tiene btnSharePointDet ("Ver en SharePoint", Launch a Lists/ENTentregables/DispForm.aspx?ID=varEnt.ID) en la barra superior; entrega actualizada antes de que el usuario pegue.
- 23/11: el usuario pegó las pantallas y publicó (20261123T144404Z) con 115 errores. La causa la da el AppCheckerResult.sarif del .msapp (revision_2026-11-23 en ClaudeTemp/Entregables, descargado con respaldar_apps.mjs):
  - ENTcomentarios no está agregada.
  - ENTcrearEntregable está con la firma vieja (10 parámetros vs 14).
  - La app tiene supportcolumnnamesasidentifiers=true, así que AddColumns exige el identificador Orden, no "Orden".
  - 3 Set(...Blank()) sin tipo en OnStart.
  Los dos últimos ya se corrigieron en 01_App_pantallas, borradores y generadores. Los 10 flujos ENT* están Started.
- 23/11 16:40Z: el usuario corrigió y publicó la versión 20261123T154019Z, que tiene 0 errores. Hizo además sus propios cambios de diseño y quedaron ctn*_1 renombrados en scrCrearEnt.
  - 01_App_pantallas se sobrescribió con lo publicado (incluye el .msapp). Esa es la nueva base, no los borradores.
  - La app tiene datos duplicados sin uso: ENTrepositorio_1 y ENTversiones_1.
  - Las pruebas del usuario de las 15:11–15:35 de los 10 flujos ENT* salieron todas bien. Los correos omitidos son a propósito (NotificarAlta=false al crear; comentario «En la app»).
  - Los 5 correos (SendEmailV2, conexión de Outlook de caejaen) salen como caejaen. Para cambiarlo: buzón compartido (lo crea TI y da Send As) o conector Mail (sale como Microsoft Power Automate, sin Importance ni ReplyTo). caejaen ya tiene la conexión Mail shared-sendmail-160a2b09…
- 23/11: manual de usuario de 19 págs, hecho con un ciclo real (entregable de prueba IT-20261123-120453, Completado; responsable Carlos/caejaen, supervisora Kelly/EST-KReyes).
  - Fuente: D:\ClaudeTemp\Entregables\manual (manual_ent.py → manual.html → Edge headless print-to-pdf).
  - Entrega: D:\FLUJOS OPPS\Entregables\02_Manual_usuario.
  - SharePoint: /sites/ENTgestionEntregables/Shared Documents/Manual_usuario_Gestion_Entregables.pdf (subir_manual.mjs, partes con flujo temporal).
  - Botones de información: Icon1 (scrInicioEnt) #page=5, Icon1_1 (scrCrearEnt) #page=8, Icon1_2 (scrDetalleEnt) #page=10. Revisor en la pág. 16, responsable en la 13.
  - Capturas, Edge:
    - Hay que copiar el perfil (Default, karomero) con Edge cerrado del todo; el inicio rápido de Edge se cierra si no tiene ventanas.
    - La URL play pide iniciar sesión (no hay SSO de navegador en la copia), pero make.powerapps.com entra como caejaen. Por eso se usa Studio en vista previa: Escape sale de la vista previa.
    - El clasificador bloquea elegir una cuenta en la página de inicio de sesión.
  - Capturas, Firefox: copia del perfil con Firefox abierto + -no-remote; bidi.mjs con vigilante, porque si se corta queda «Maximum number of active sessions».
  - Los perfiles copiados siguen en manual\perfil_edge y manual\perfil_ff (con cookies): borrarlos cuando el usuario apruebe el manual.
- HECHO 20/11 (PP-9 en [[opps-pp6]]): OPPSdiasfaltantes 6:50 sin tocar Estado; diario movido a 6:40.

- 04/12/2026: pantalla scrbuscar (la creó el usuario; publicada 20261203T210639Z, respaldo en ClaudeTemp/Entregables/revision_2026-12-04). Entregada en 01_App_pantallas/scrbuscar.pa.yaml (generador app_buscar.py): combo cmbVersionesGalEnt_1 = versiones de ENTversiones (EntregableID = ThisItem.ID, delegable; cada fila apunta a su archivo en ENTrepositorio) y OnChange abre ArchivoURL; botón btnSharePointGalEnt_1 abre la carpeta CarpetaRuta en ENTrepositorio/Forms/AllItems.aspx?id=. Se quitó el Switch(varVistaEnt) sobrante de Items y se restauró lblMotivoGalEnt_1 (tenía un JSON de prueba). 'Folder path' de ENTrepositorio no sirve para filtrar (no delegable, formato distinto de CarpetaRuta). ent_bind no entiende columnas como identificadores (AddColumns Etiqueta da falso error).

**Why:** pedido explícito "guíate bastante de OPPS"; respaldo previo obligatorio.
**How to apply:** no publicar flujos ni tocar SharePoint sin aprobación; partir de la versión publicada. Ver [[opps-pp6]], [[opps-forma-de-trabajo]].

07/12/2026: manual v1.1 (19 págs.) publicado en la misma ruta de SharePoint. Cambios: Vista general sin «Todos» y con botón Búsqueda (capturas n_*), nuevo 2.2 «Búsqueda de entregables» (scrbuscar). Anclas: 5 inicio, 8 crear, 10 detalle. Capturas en Studio en vista previa (modo solo lectura) con perfil_edge copiado; cdp.mjs ahora multiplica el recorte por devicePixelRatio (pantalla a 110 %). Las capturas de la supervisora (f_*) siguen siendo de noviembre.
