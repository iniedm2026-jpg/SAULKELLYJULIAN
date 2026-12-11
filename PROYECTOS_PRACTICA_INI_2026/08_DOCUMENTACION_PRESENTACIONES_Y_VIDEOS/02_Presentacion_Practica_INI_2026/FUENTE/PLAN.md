# Presentación viernes (práctica de Julián, Saúl y Kelly) — plan y estado

Pedido (09/12/2026): presentación PPT editable en Canva, no técnica, con lo que hicieron los 3 practicantes,
siguiendo C:\Users\FABLAB\Downloads\Presentación viernes\repartición de archivos.txt (fuente de cada ítem).
Lo que falte o necesite permisos → archivo .txt de pendientes en esa misma carpeta. No hay administrador hasta mañana.
Salida: C:\Users\FABLAB\Downloads\Presentación viernes\ (C: tiene ~4 GB libres: trabajar en D:\ClaudeTemp\PresentacionViernes).

## Herramientas
- Power Apps: copia de Edge en 9222 (APP="OPP-S" node paso.mjs edge ...; preview.mjs). Canva también en 9222 (pestaña "Plantillas - Canva").
- SharePoint / INI-PY: Edge real con D:\ClaudeTemp\EdgeSesion\edgereal\edgereal.exe (ventana hwnd 12520594). Cerrar pestañas propias con Ctrl+W.
- PPTX con python-pptx (pptxgenjs no instalado; instalar paquetes fue bloqueado). Fuente: Arial. QA con PowerPoint COM → PNG.
- HEIC → JPG con WIC de Windows (PowerShell PresentationCore): fuentes\heic_jpg.

## Hecho
- Capturas: capturas\opps_0[1-4], vmo_01_inicio, vmo_03_gerencia, marc_01/02, inipy_01..07 (07 = lista Calendario_Cumpleaños).
- Entregables: D:\ClaudeTemp\Entregables\manual\capturas\n_*.png (07/12). OPP-S con datos: D:\ClaudeTemp\OPPS-final\manual\capturas\ini_01_inicio.png, ed_04_simbolos_colocados.png.
- Zip de Saúl distribuido: Saul\ (FOTOS INI-PY, MAQUETA 1930 Y 1906, MIRAFLORES_LOCKS_V1.7, Instalador_SafePilot), Saul kelly Julian\ (Manual de Impresoras, Instalador_Modix Big Meter V4).
- Extraído a fuentes\: actividades, kelly (SIA pdf + index.html bitácora), planos3d, fotos_inipy, maqueta (miniaturas 3mf), miraflores (láminas), manuales (H2S, Form 4, Modix).

## Fuentes en el PC (agente)
- Pasamanos 5.8.4: D:\Pasamanos versión 7\Capturas\ (66 png). Tour 360 (Quest, túnel Miraflores): D:\MetaQuest3\MetaQuest_Test\Tour 360, C:\Users\FABLAB\Desktop\tour 360 map.PNG, C:\Users\FABLAB\Pictures\MetaScreenshot1777325739.jpeg.
- Miraflores Locks (juego PC, túnel PE-3 réplica del Tour 360): zip V1.7 (fuentes\miraflores).
- SafePilot: última = 6.13 (instalador dentro de Instalador_SafePilot.zip; instalar puede pedir admin). Manual v6.5: D:\SafePilot_Documentacion\Manual_SafePilot_v6.5.pdf. Portable 6.5: D:\SafePilot_Satelite\SafePilot_Portable\SafePilot_Log_Visualizer.exe.
- Maquetas: D:\Maqueta\MAQUETA 1906 FINAL PARA SEPARAR\VISTA_PREVIA_MAQUETA_REENSAMBLADA.png y D:\Maqueta\MAQUETA 1930 FINAL PARA SEPARAR\ (ídem).
- Revisión de planos 2.7.5: D:\Proyectos práctica JFUMAROLA\Planos visión artificial\docs\capturas\*.png.
- Manuales extra (no en carpeta): Form 3+ (D:\manual formlabs3\...), UltiMaker S5 (D:\Ultimaker_S5_Manual\...).
- H2S boquilla: sin fotos propias; referencia D:\manual BAMBULAB H2S\...\16_Defectos_Impresion\H2S_074_Deteccion_Obstruccion_Boquilla.jpg.
- Kelly: faltan Render Pasamanos, Ultimaker alimentador/limpieza, tela comedor, despedida Gianina Buendía, instalación INO (no están en su carpeta).

## Fotos de actividades (asignación propia, a verificar)
- Madden: 20260922_091527/091653/093523/093545. Administración: 20260930_111518/111628/111816. Miraflores: 20261006_115331/115541.
- Pedro Miguel: 20261013_093541. Agua Clara: 20261118_113140(1) (+ 20261118_123811). Tránsito (remolcador junto a buque): 20260925_151059/151107(1); tránsito Julian.jfif.
- Social run: 20261024_0829xx/083532. Maratón: 20261115_084153 (grupo), 084847, 112639. Día de campo: "día de campo con saul y julian.jpg".
- Cocolí (personal de campo?): 20261120_113215, 112717. Desayuno?: 20261125_073329. Limpieza laboratorio: 20261029_154736. Pastel: 20260914_135629. tmp_84c3...: evento (?)
- Día de la Madre: Apoyo actividad día de la madre kelly/saul.

## Pendiente
- Capturas: Planos a 3D (html), bitácora (index.html), SIA pdf, OBS (docx/app), SafePilot, Tour 360, Formlabs Form 3 (internet), INI-PY fotos (ver), Pasamanos (elegir).
- Generar PPTX, QA, txt de pendientes, importar a Canva (opcional).

## ESTADO 09/12/2026 (fin de jornada): TERMINADO
- PPTX: C:\Users\FABLAB\Downloads\Presentación viernes\Presentación práctica INI 2026 - Julián, Saúl y Kelly.pptx (39 diap.)
- Canva: https://www.canva.com/design/DAHdRQIaSyY/3ZCewFxZokif4ZAO544dBQ/edit (importado del PPTX; 39 págs.)
- Pendientes: C:\Users\FABLAB\Downloads\Presentación viernes\Pendientes y notas de la presentación.txt
- Regenerar: py -I generar_ppt.py <salida.pptx>; QA: exportar_png.ps1 (PowerPoint COM).
