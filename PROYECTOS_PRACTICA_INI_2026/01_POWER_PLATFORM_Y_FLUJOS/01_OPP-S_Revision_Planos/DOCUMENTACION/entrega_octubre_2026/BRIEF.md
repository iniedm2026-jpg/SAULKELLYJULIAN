# Contexto común para el análisis de OPP-S (léelo completo antes de empezar)

## Sistema
- Proyecto "OPP-S": revisión colaborativa de plantas arquitectónicas entre el equipo de diseño (unidad "INI") y la Unidad de Sistemas de Protección y Evaluación de Riesgo ("OPPS"). OPP-S indica dispositivos de seguridad (cámaras, lectores, contactos, etc.) sobre imágenes de planos; INI aprueba o rechaza.
- Entorno Power Platform "IN_Prod" (9abd7fc3-6832-e290-b7fb-b9274ab38415). App canvas "OPP-S" (id de1315a7-d3c1-4c5d-9a23-28e31de2af5c), última versión publicada hoy 2026-10-26 17:59 UTC.
- Sitio SharePoint https://pancanal.sharepoint.com/sites/OPPS.
- Enlace de la app que debe ir en los correos: https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&sourcetime=1793037381608

## Archivos (SOLO LECTURA: no modifiques nada dentro de "D:\FLUJOS OPPS\backup final")
- Pantallas de la app (formato YAML de Power Apps Studio, `Screens:` en la raíz): `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\`
  - `App.pa.yaml` (OnStart), `scrInicio.pa.yaml`, `srcCrear.pa.yaml`, `scrEditorImagenFinal_2.pa.yaml`, `scrEditorPdf.pa.yaml`, `scrTrazabilidad.pa.yaml`
- Flujos (JSON con `definition` y `connectionReferences`): `D:\FLUJOS OPPS\backup final\flujos\*.json` (13 flujos OPPS)
- SharePoint: `D:\FLUJOS OPPS\backup final\sharepoint\`
  - `inventario_sitio.json` (todas las listas), `listas\<Lista>\esquema_campos.json`, `vistas.json`, `elementos.json` (valores crudos, búsquedas y usuarios expandidos), `elementos_texto.json`, `<Lista>_con_esquema.csv`
  - `archivos\` (archivos de bibliotecas), `adjuntos\` (adjuntos de elementos)
- Escribe tus resultados SOLO en `D:\ClaudeTemp\OPPS-final\analisis\` (crea la carpeta si no existe).

## Datos clave ya conocidos
- OPPSencargados (lista, URL /Lists/OPPSproyectos por un renombrado antiguo): columnas Seccion (Choice: OPPS | INI | Admin), Encargado (persona), Email (texto en minúsculas). Un usuario podría tener varias filas.
- OPPSproyectos (lista, URL /Lists/OPPSproyectos1): No (nombre), Recibido_OPPS, Devuelto_OPPS (fecha), Supervisor_OPPS / Encargado_OPPS / Encargado_INI (búsquedas a OPPSencargados.ID con columna proyectada Email), Seguimiento (texto), Dias_Faltantes (TEXTO), Fecha_vencimiento (fecha), Estado (Choice: Pendiente por asignar especialista | En revisión | Pendiente aprobación | Comentarios rechazados | Pendiente de aprobación posterior a rechazo | Completado), Descripcion, ConceptualFinal (Conceptual | Final), Comentarios (búsqueda múltiple a OPPScomentarios), ComentariosAprobadosRechazados.
- App.OnStart: `Set(varUserUnidad, LookUp(OPPSencargados, Email = Lower(User().Email), Seccion.Value))`.

## Cambios que pidió el usuario (para orientar el análisis)
1. Flujo NUEVO que se ejecute diariamente, actualice Dias_Faltantes de cada proyecto y envíe avisos: por cada semana transcurrida, un recordatorio (indicando que transcurrió una semana o que hay atraso); cuando falte una semana para el vencimiento, un aviso de "falta una semana" con importancia máxima (High). "Los días faltantes de cada proyecto serán creados con un máximo de 3 semanas". Los avisos deben parecerse a los correos que ya envían los flujos al cambiar de estado.
2. En todos los flujos que envían correo por cambio de estado: el asunto debe iniciar con "[ESI]" en vez de "[OPPS]", y todos los correos deben incluir el enlace a la app (arriba).
3. App, editor de imágenes (scrEditorImagenFinal_2): botón de zoom para ver la imagen ampliada SIN editarla (hoy existe la herramienta "Recortar", que sí edita); no debe dañar ninguna otra funcionalidad.
4. App, editor: nuevo símbolo "Lector biométrico" = cuadrado rosado con una "B" adentro; renombrar "Cámara fija - Exterior" → "Cámara fija" y "Cámara fija - Interior" → "Cámara PTZ"; sin dañar otras funciones.
5. App, scrInicio: el botón btnActualizarInicio_2 solo visible para integrantes de OPPS.
6. App, scrInicio: si el usuario es Admin (su correo está en OPPSencargados con Seccion = Admin), mostrar SOLO a él un combo box para buscar personas que tienen proyectos y filtrar con eso las plantas/proyectos que muestra la pantalla de inicio. No debe afectar ni verse para nadie que no sea Admin.
7. Opcional: una COPIA de la nueva pantalla del editor donde los símbolos se puedan mover con el mouse (idea del usuario: un temporizador de 500 ms que capte la posición).
8. Las pantallas corregidas se entregan como YAML completo de pantalla (mismo formato que los .pa.yaml) listo para copiar y pegar en Studio.
