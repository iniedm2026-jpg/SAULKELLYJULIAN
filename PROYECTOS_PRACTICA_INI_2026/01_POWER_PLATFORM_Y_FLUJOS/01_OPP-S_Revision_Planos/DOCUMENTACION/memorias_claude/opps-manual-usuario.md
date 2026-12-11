---
name: opps-manual-usuario
description: "Manual de usuario OPP-S (PDF por rol y pantalla, 20/11/2026): ubicación, páginas para los botones Tutorial, cómo se capturó y cómo se sube a SharePoint"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-24T22:14:27.575Z
---

Manual (27 págs) generado el 2026-11-20 con capturas reales de un ciclo completo con el proyecto de prueba "Planta ejemplo manual_Diseño conceptual_20_11_2026_10_30" (queda Completado en OPPSproyectos).
- Fuente: D:\ClaudeTemp\OPPS-final\manual (manual.py → manual.html → Edge headless --print-to-pdf --generate-pdf-document-outline; capturas/, img/). Entrega: D:\FLUJOS OPPS\OPP-S entrega final\05_Manual_usuario\Manual_usuario_OPP-S.pdf. SharePoint: /sites/OPPS/Shared Documents/Manual_usuario_OPP-S.pdf.
- Páginas (#page=N): Inicio INI 6, Crear 9, Aprobar/rechazar 11, Trazabilidad 14, Inicio OPPS 17, Asignar 18, Adjuntos 19, Editor imágenes 20, PDF 23, Finalizar 25, Corregir 26. Botones Tutorial: Tutorial (scrInicio), Tutorial_1 (srcCrear), Tutorial_2 (editor). Si se regenera el PDF, revisar páginas con fitz get_toc().
- Capturas: Firefox con --remote-debugging-port 9223 (WebDriver BiDi, perfil normal, cuenta OPPS est-kreyes); los clics deben ser eventos sintéticos dentro del iframe (bidi.mjs clicJS) y siempre cerrar la sesión (si no, "Maximum number of active sessions" hasta reiniciar Firefox). Edge no deja depurar el perfil principal: se usó una copia del perfil (perfil_edge2) y Power Apps Studio en vista previa (cuenta caejaen INI); cdp.mjs.
- Subida: un flujo admite ≤1 MB de definición; "Enviar solicitud HTTP a SharePoint" corrompe binarios. Funciona: partes de 999.999 bytes con CreateFile (body base64) y una corrida final que concatena el $content de GetFileContentByPath y crea el PDF (subir_unir.mjs).

- 23/11: portada nueva en los dos manuales (OPP-S y Entregables) con el estilo de «D:\FLUJOS OPPS\MANUAL DE CONFIGURACIÓN… Versión 2.2.3.png».
  - Diseño: logo del Canal recortado de esa imagen (img/logo_canal.png), título en League Spartan 800 (LeagueSpartan.ttf local), barra negra, «Versión 1.0» espaciado, pie «Trabajo en equipo por la División INI / Noviembre de 2026».
  - Script de la portada: D:\ClaudeTemp\portadas\aplicar_portada.py.
  - Resto de páginas idéntico (mismas páginas e índice): los #page no cambian.
  - Se subió con subir_pdf.mjs, mismo nombre y ruta; CreateFile sobrescribe.
  - Ojo: no pasar rutas «/sites/…» como argumentos desde Git Bash, porque las convierte a rutas de Windows y el recycle da 400. Escribirlas dentro del script o usar MSYS_NO_PATHCONV=1.
- 23/11: los círculos numerados (.marca) se cambiaron de naranja #E8590C a verde #1A7F45 en manual.py y manual_ent.py. El usuario no quiere nada cercano al rojo, naranja o amarillo porque parecen errores.
  - subir_pdf.mjs ya no manda a la papelera el PDF anterior: CreateFile sobrescribe y se conserva el historial.

- 24/11 (PP-10/PP-11): manual de 30 págs.
  - Cambios: creación con especialista opcional (ini_05b/06b), botón Símbolos del editor en B1 (recorte opps_29) y B9 nuevo «Símbolos del editor» (págs. 28-30, opps_30-32).
  - Los #page de la app no cambian (6, 9, 17, 20).
  - Script: cambios_pp11.py (lee manual_antes_pp11.py + seccion_b9.py y escribe manual.py).
  - Pendiente: la figura 7 (ini_08, formulario) sigue sin el campo de especialista. El clasificador bloqueó «Crear encargado» en la vista previa porque ejecuta OPPScreateSupEncargados; falta permiso del usuario. Falta también confirmar la subida a SharePoint.
- Capturas 24/11, lo que funcionó:
  - Firefox: copia perfil_ff (Entregables\manual), app en modo play como Kelly (OPPS).
    - Nunca usar `timeout` externo menor que el vigilante de bidi.mjs (95 s): deja la sesión colgada ("Maximum number of active sessions") y hay que reiniciar la copia.
    - ff_viewport.mjs se cuelga.
  - Edge: la copia de perfil del 23/11 venció (refresh_token_expired). Se volvió a copiar con copiar_edge_opps.ps1 (OPPS-final\manual) y Edge cerrado del todo.
    - El «Inicio rápido» deja procesos msedge --no-startup-window. El clasificador no permite matarlos; el usuario usó `! taskkill //IM msedge.exe //F` (barras dobles en Git Bash).
    - Studio en vista previa con edge_play.mjs.

**Why:** pedido del usuario: manual formal con imágenes, por rol (OPPS/INI) y pantalla, abierto desde los botones Tutorial.
**How to apply:** al cambiar pantallas, regenerar con manual.py y volver a subir; ajustar los #page de los OnSelect. Ver [[opps-pp6]], [[opps-entrega-final]].

- 30/11 (PP-12 a PP-17): manual de 37 págs. (7,5 MB). Los #page de la app no cambian (6, 9, 17, 20).
  - Script: cambios_pp17.py. Lee manual_antes_pp17.py y escribe manual.py. Crea los recortes sim_12 (formulario genérico de sim_01 con 50 px de margen para los marcadores) y sim_13 (lista de sim_10).
  - Cambios:
    - B9 reescrito: grupos, oficial SVG, editar/versiones, genéricos, tabla de efectos.
    - B10 nuevo: «Agregar adjunto».
    - B4: carpetas (ed_04) y papelera (ed_06).
    - B3: adj_01.
    - A4: nota del registro «Adjunto agregado por OPPS».
    - A1, 1.2 y B1: Símbolos del editor también para INI.
  - Datos de prueba que quedan:
    - proyecto «Planta de prueba manual_Diseño conceptual_30_11_2026_17_33», En revisión;
    - grupo «Sistema de alarma contra incendio» y sus 3 oficiales, inactivos.
  - sim_10 muestra la paleta rota (rctSimColor Height=1). No se usó; el formulario sale de sim_01.
  - No se subió a SharePoint; falta confirmar.
  - Lecciones de captura:
    - Firefox: browsingContext.setViewport se cuelga; matar solo el árbol de perfil_ff y reiniciar.
    - Edge: cdp.mjs debe elegir el frame de Studio con más [data-control-name].
    - Firefox: el selector de archivos se llena con bidi.mjs archivos() (input.setFiles).
- 01/12 (PP-18): manual de 41 págs. Nuevo enlace para un ícono en scrSimbolos: #page=29 (B9 Símbolos del editor; «Desde AutoCAD» empieza en la 32). Si se regenera el PDF, revisar también esa página.
