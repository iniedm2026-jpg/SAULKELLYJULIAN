# SAUL-KELLY-JULIAN · Proyectos de la práctica INI 2026

Repositorio de los proyectos realizados durante la práctica profesional en la **División de Ingeniería (INI) de la
Autoridad del Canal de Panamá**, en 2026, por **Julián Fumarola, Saúl Barría y Kelly Reyes**.

Contiene la **última versión** de cada proyecto, ordenada por categorías. Cada proyecto trae:

- `README.md`: qué es, versión incluida, cómo usarlo y qué no se incluyó;
- `REPLICAR_CON_CLAUDE.md`: cómo reconstruirlo o continuarlo en otra sesión de Claude Code, con un prompt listo para pegar;
- `MANUAL/`, cuando el proyecto tiene manual, más `ENTREGABLE/`, `FUENTE/`, `DOCUMENTACION/` y `DATOS/` según aplique.

**Para empezar:** lea [REPLICAR_CON_CLAUDE.md](REPLICAR_CON_CLAUDE.md). Tiene el contexto común: el equipo, sus
limitaciones y las reglas de trabajo. Después abra el `README.md` del proyecto que le interese.

## Proyectos

<!-- indice -->
**47 proyectos** · 7.2 GB en la copia local completa.

### 01 · Power Platform y flujos

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_OPP-S_Revision_Planos](PROYECTOS_PRACTICA_INI_2026/01_POWER_PLATFORM_Y_FLUJOS/01_OPP-S_Revision_Planos/README.md) | OPP-S es la solución con la que el equipo de diseño eléctrico/electrónico de INI («INI» en la app) y la unidad OPP-S («OPPS») revisan juntos las plantas arquitectónicas de un proyecto: | Sí | 136 MB |
| [02_Gestion_Entregables_v2](PROYECTOS_PRACTICA_INI_2026/01_POWER_PLATFORM_Y_FLUJOS/02_Gestion_Entregables_v2/README.md) | Aplicación de lienzo de Power Apps **GestionEntregables** con 10 flujos de Power Automate (`ENT*`) y listas de SharePoint (sitio `ENTgestionEntregables`, entorno de producción IN_Prod de la ACP). Sirve para registrar los… | Sí | 19 MB |
| [03_Marcaciones_CorrectExcel_v6](PROYECTOS_PRACTICA_INI_2026/01_POWER_PLATFORM_Y_FLUJOS/03_Marcaciones_CorrectExcel_v6/README.md) | Solución de Power Platform que revisa las marcaciones (entrada, descanso y salida) que los colaboradores registran en el reloj de **Turnos (Shifts) de Microsoft Teams**. El usuario la llama «flujos de marcaciones»; ningún flujo… | Sí | 10 MB |
| [04_Flujos_Varios](PROYECTOS_PRACTICA_INI_2026/01_POWER_PLATFORM_Y_FLUJOS/04_Flujos_Varios/README.md) | Flujos pequeños e independientes hechos o corregidos con Claude Code durante la práctica. Cada uno tiene su subcarpeta con su propio `README.md`: | — | 4 MB |
| [05_VMO_Dimensionamiento](PROYECTOS_PRACTICA_INI_2026/01_POWER_PLATFORM_Y_FLUJOS/05_VMO_Dimensionamiento/README.md) | Aplicación de lienzo de Power Apps **VMO Dimensionamiento** (`VMO_INI_APP`, entorno IN_Prod) para seguir el portafolio de proyectos de VMO de la División de Ingeniería: prioridad, ola, NIP, sección, etapa FEL, horas y… | — | 1 MB |

### 02 · Aplicaciones de escritorio y web

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Revision_Planos_Vision_Artificial](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/01_Revision_Planos_Vision_Artificial/README.md) | Aplicación de escritorio para Windows, con instalador, que apoya la revisión de planos de **Diseño de Máquinas** de la ACP. Lee el plano (Inventor `.idw` sin Inventor, PDF vectorial, PDF escaneado, imagen o DXF), extrae su… | Sí | 286 MB |
| [02_Planos_a_3D](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/02_Planos_a_3D/README.md) | Aplicación web *offline* en un solo archivo HTML. Abre un plano 2D (PDF vectorial o DXF) y reconstruye un modelo 3D aproximado de la pieza. Se abre con doble clic en Edge o Chrome: no se instala nada, no usa servidor ni Internet,… | — | 77 MB |
| [03_App_Modix_Big_Meter](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/03_App_Modix_Big_Meter/README.md) | Programa para Windows que se conecta a la impresora 3D de gran formato **Modix Big Meter** (controladora Duet con RepRapFirmware 3, por su API HTTP) para vigilar y controlar la impresión. Tiene dos partes: | — | 68 MB |
| [04_SafePilot_Log_Visualizer](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/04_SafePilot_Log_Visualizer/README.md) | Aplicación de escritorio para Windows (Python + PySide6) que convierte los registros (`.log`) de la unidad portátil del práctico (PPU SafePilot) en información útil para analizar tránsitos por el Canal de Panamá: | Sí | 1,697 MB |
| [05_Clasificacion_Planos_INI](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/05_Clasificacion_Planos_INI/README.md) | Proceso que identifica, dentro de la bóveda de planos electrónicos de la ACP (biblioteca **SMPE-Raster** del sitio de Ingeniería en SharePoint), los planos que pertenecen a la **División de Ingeniería (INI)**. Parte de una… | — | 22 MB |
| [06_Analisis_Camara_Cocoli](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/06_Analisis_Camara_Cocoli/README.md) | Programa en Python que analiza una nube de puntos `.PTS` (escaneo láser o LiDAR) de una cámara de la esclusa de Cocolí y mide su geometría frente al ancho ideal de **55,000 m**: | — | 205 MB |
| [07_OBS_Automation_Manager](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/07_OBS_Automation_Manager/README.md) | Aplicación de escritorio para Windows (Python + PyQt6) que controla **OBS Studio** por WebSocket para la televisión digital interna de la División de Ingeniería. Rota imágenes, videos y tableros en vivo (por ejemplo, de Power BI)… | — | 13 MB |
| [08_Prototipos_Bitacora_y_SIA](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/08_Prototipos_Bitacora_y_SIA/README.md) | Propuesta de Kelly Reyes para mejorar la herramienta de seguimiento de trabajos de la División de Ingeniería: un **prototipo funcional de la Bitácora INI**, en un solo archivo HTML que se abre con doble clic y usa datos de… | — | 5 MB |
| [09_Propuesta_SIGSI_SIA](PROYECTOS_PRACTICA_INI_2026/02_APLICACIONES_DE_ESCRITORIO_Y_WEB/09_Propuesta_SIGSI_SIA/README.md) | Propuesta de Kelly Reyes del **SIGSI** (Sistema Integrado de Gestión de Servicios de Ingeniería). Replantea la gestión que hoy se hace en el SIA. Es un PDF de 145 páginas. | — | 8 MB |

### 03 · Simuladores 3D y realidad virtual

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Miraflores_Locks_VR](PROYECTOS_PRACTICA_INI_2026/03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/01_Miraflores_Locks_VR/README.md) | Simulador interactivo 3D de las esclusas de Miraflores (Canal de Panamá), hecho con three.js. Es un único archivo HTML autocontenido (40,7 MB, con modelos GLB, texturas y sonidos dentro) que se abre con doble clic en Edge o… | — | 202 MB |
| [02_Simulador_Pasamanos_Pedro_Miguel](PROYECTOS_PRACTICA_INI_2026/03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/02_Simulador_Pasamanos_Pedro_Miguel/README.md) | Simulador 3D del pasamanos (barandal retráctil) de la pasarela que va sobre las compuertas Miter de las esclusas de Pedro Miguel. El modelo se hizo con este flujo: CAD de Autodesk Inventor → Blender → GLB → web. Uso interno ACP. | Sí | 550 MB |
| [03_Puzzleverse_Maqueta_1930](PROYECTOS_PRACTICA_INI_2026/03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/03_Puzzleverse_Maqueta_1930/README.md) | **PUZZLEVERSE 3D AR, versión web** es un juego de ensamblaje 3D de la **Maqueta topográfica 1930** del área del Canal, de 30 piezas. Se generó a partir del archivo de impresión `MAQUETA_1930_ENSAMBLADA_FINAL.3mf` de Bambu Studio,… | Sí | 211 MB |
| [04_Juegos_Meta_Quest_para_PC](PROYECTOS_PRACTICA_INI_2026/03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/04_Juegos_Meta_Quest_para_PC/README.md) | El 25/11/2026 se respaldaron todos los juegos instalados desde «orígenes desconocidos» en el Meta Quest 3 del FabLab. Luego se prepararon versiones que se juegan **en la PC, sin visor**, con ratón y teclado. Los juegos de Unity… | — | 1,470 MB |
| [05_Remolcador_Cerro_Pando_3D](PROYECTOS_PRACTICA_INI_2026/03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/05_Remolcador_Cerro_Pando_3D/README.md) | Réplica digital exterior del remolcador **CERRO PANDO**, un tractor azimutal de la Autoridad del Canal de Panamá construido por Astilleros Armon en 2013 (casco C-723). Se reconstruyó desde cero en Blender con un generador… | — | 247 MB |

### 04 · Manuales de impresoras 3D

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Manual_Modix_BigMeter_V4](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/01_Manual_Modix_BigMeter_V4/README.md) | Manual de operación y mantenimiento de la impresora 3D de gran formato **Modix BIG-Meter V4** del laboratorio (sistema IDEX con cabezales Griffin, Duet 2 WiFi + Duex 5, RepRapFirmware 3.5.3), hecho para la División de Ingeniería… | Sí | 114 MB |
| [02_Manual_BambuLab_H2S](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/02_Manual_BambuLab_H2S/README.md) | Manual de uso, operación y mantenimiento de la impresora **Bambu Lab H2S** (una sola boquilla), hecho para la División de Ingeniería de la ACP. El proyecto se divide en fases; esta es la **Fase 1**, que contiene: | Sí | 66 MB |
| [03_Manual_Formlabs_Form3Plus](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/03_Manual_Formlabs_Form3Plus/README.md) | Manual de operación, mantenimiento preventivo y correctivo, diagnóstico y posprocesado de la impresora de resina **Formlabs Form 3+** (SLA/LFS), con Form Wash, Form Cure y PreForm, para el laboratorio de impresión 3D de la… | Sí | 243 MB |
| [04_Manual_Formlabs_Form4](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/04_Manual_Formlabs_Form4/README.md) | Paquete de documentación de operación y mantenimiento de la impresora de resina **Formlabs Form 4** (Low Force Display), con Form Wash, Form Cure y PreForm, para la División de Ingeniería de la ACP. Incluye: | Sí | 429 MB |
| [05_Manual_UltiMaker_S5](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/05_Manual_UltiMaker_S5/README.md) | Manual de la impresora 3D **UltiMaker S5**. Tiene dos entregas. | Sí | 53 MB |
| [06_Soporte_Modix_Gcode_y_macros](PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/06_Soporte_Modix_Gcode_y_macros/README.md) | Dos casos de soporte técnico a la impresora **Modix BIG-Meter V4** del laboratorio. La impresora tiene RepRapFirmware, Duet 2 + Duex 5, IDEX con cabezales Griffin, cama de 1010 × 1010 mm y un pórtico que ocupa todo el ancho en X. | — | 7 MB |

### 05 · Modelos 3D para impresión

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Trofeos_INI_2026_Personal_de_Campo](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/01_Trofeos_INI_2026_Personal_de_Campo/README.md) | Maqueta de impresión 3D multicolor con los 4 trofeos del Día del Personal de Campo INI 2026 (Canal de Panamá): **Baloncesto**, **Juegos recreativos** (saco), **Búsqueda del tesoro** (cofre con llave) y **Just Dance**. La imagen… | — | 12 MB |
| [02_Trofeo_Dia_de_la_Madre_Chancla](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/02_Trofeo_Dia_de_la_Madre_Chancla/README.md) | Trofeo para el Día de la Madre: una chancla dorada inclinada sobre una columna estriada y un pedestal con la placa «LA CHANCLA DE ORO / DE LA MEJOR / MAMÁ». Se recreó en Blender a partir de 9 capturas de un modelo hecho antes (en… | — | 28 MB |
| [03_Trofeo_Baloncesto_Colores_Separados](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/03_Trofeo_Baloncesto_Colores_Separados/README.md) | Proyecto de Bambu Studio de un trofeo de baloncesto (aro con red y balón, cabezal, columna con franja y base), cortado en piezas con conectores y con una placa con letras. El original (`DATOS/Baloncesto 1.3mf`) tenía el color… | — | 8 MB |
| [04_Trofeos_55mm_Musculo_y_Ping_Pong](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/04_Trofeos_55mm_Musculo_y_Ping_Pong/README.md) | Dos trofeos pequeños modelados desde imágenes en la misma sesión de Claude Code (carpeta `D:\musculo`): | — | 42 MB |
| [05_Portavasos_Circular](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/05_Portavasos_Circular/README.md) | Portavasos redondo de 100 mm para imprimir **todo en blanco** en la **Modix Big Meter V4**. Combina el formato circular de `DATOS/Portavaso.png` con todo el interior del modelo hexagonal de `DATOS/Hexagonal.png`: - la estrella y… | — | 6 MB |
| [06_Rampa_Residuos_Bambu_H2S](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/06_Rampa_Residuos_Bambu_H2S/README.md) | Rampa que recoge los residuos (purgas) de la **Bambu Lab H2S**, rediseñada a partir de la rampa original del usuario (`FUENTE/Rampa.stl`) y de su pieza de unión a la impresora (`FUENTE/Rampa unión a bambulabh2s.stl`). Cambios: -… | — | 1 MB |
| [07_Carcasa_Pocket_NC_WT32_CH341A](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/07_Carcasa_Pocket_NC_WT32_CH341A/README.md) | Caja y tapa imprimibles que alojan juntos, uno al lado del otro: - un **WT32-ETH01 V1.4**, que va por Ethernet a la Pocket NC y crea su red WiFi con el firmware `PocketNC_Router`; - un **CH341A**, que solo lo alimenta a 5 V por… | — | 1 MB |
| [08_Maqueta_1906_Multicolor](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/08_Maqueta_1906_Multicolor/README.md) | Rompecabezas topográfico del área del Canal en **1906**: 30 piezas STL, columnas c1–c3 y filas r1–r10. Se colorearon para Bambu Studio **sin tocar su geometría**: - **crema** como base; - **rojo** en franjas horizontales de… | — | 295 MB |
| [09_Maquetas_1906_y_1930_Pintado_Original](PROYECTOS_PRACTICA_INI_2026/05_MODELOS_3D_PARA_IMPRESION/09_Maquetas_1906_y_1930_Pintado_Original/README.md) | Dos rompecabezas topográficos del área del Canal: **1906** y **1930**, este último ya con el lago Gatún. Cada uno tiene 30 piezas (c1–c3 × r1–r10). | — | 282 MB |

### 06 · Dashboards de Power BI

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Dashboard_Asignaciones_RMCID](PROYECTOS_PRACTICA_INI_2026/06_DASHBOARDS_POWER_BI/01_Dashboard_Asignaciones_RMCID/README.md) | Informe de Power BI de una sola página para seguir las asignaciones de trabajo de los ingenieros de INIE-DM. Lee dos listas de SharePoint del sitio `https://pancanal.sharepoint.com/sites/InventariodeEquipo`: - `Asig_RMCID`:… | — | 1 MB |
| [02_Dashboard_INI_Seguimiento_Proyectos](PROYECTOS_PRACTICA_INI_2026/06_DASHBOARDS_POWER_BI/02_Dashboard_INI_Seguimiento_Proyectos/README.md) | Tablero de Power BI de la División de Ingeniería (INI) para seguir sus proyectos y solicitudes. Tiene 6 páginas: **GENERAL**, **EQUIPO**, **SEGUIMIENTO**, **PROYECTOS**, «Page 2» y «Page 1». Muestra: - las solicitudes SAA (SR)… | — | 52 MB |
| [03_Dashboard_Horas_Hombre](PROYECTOS_PRACTICA_INI_2026/06_DASHBOARDS_POWER_BI/03_Dashboard_Horas_Hombre/README.md) | Arreglo del tablero de Power BI **«INI - DASHBOARD - HORAS HOMBRE v7»**, que muestra la distribución de horas hombre de la División de Ingeniería. Tiene 5 páginas, según las capturas: 1. **Proyectos por macrocuenta**:… | — | 1 MB |
| [04_Pagina_y_Calendario_INI_PY](PROYECTOS_PRACTICA_INI_2026/06_DASHBOARDS_POWER_BI/04_Pagina_y_Calendario_INI_PY/README.md) | Nueva página de SharePoint del **Equipo de Ingeniería de Proyectos (INI-PY)**, dentro del sitio de Ingeniería en SharePoint, y su **calendario de cumpleaños**: una lista de SharePoint con los cumpleaños del equipo y un informe de… | — | 3 MB |

### 07 · Redes y hardware

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_PocketNC_Router_WT32_ETH01](PROYECTOS_PRACTICA_INI_2026/07_REDES_Y_HARDWARE/01_PocketNC_Router_WT32_ETH01/README.md) | Firmware de Arduino para una placa **WT32-ETH01** (ESP32 + Ethernet LAN8720) que funciona como router WiFi ↔ Ethernet para la fresadora **Pocket NC** (Penta Machine, controlada por una BeagleBone Black). Así se entra a la… | — | 0 MB |
| [02_Raspberry_Pi_Red_Corporativa_y_NAS](PROYECTOS_PRACTICA_INI_2026/07_REDES_Y_HARDWARE/02_Raspberry_Pi_Red_Corporativa_y_NAS/README.md) | Asistencia con Claude Code para poner en red un Raspberry Pi con Raspberry Pi OS / Debian dentro de la ACP. Cubrió cuatro temas: 1. Por qué no aparecía el **portal cautivo** de la Wi-Fi de invitados y cómo iniciar sesión. Quedó… | — | 0 MB |
| [03_Red_IPTV_Multicast_INI](PROYECTOS_PRACTICA_INI_2026/07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI/README.md) | Documentación de la red de televisión digital interna de la División de Ingeniería: - **OBS Studio** prepara la señal (MPEG-TS / mpeg2video / MP2, por UDP); - **OBS Automation Manager** la controla por WebSocket (4455); - la… | Sí | 4 MB |
| [04_LUMA_ESP32_Iluminacion_LED](PROYECTOS_PRACTICA_INI_2026/07_REDES_Y_HARDWARE/04_LUMA_ESP32_Iluminacion_LED/README.md) | Una ESP32 controla la luz de la pieza **«Boris Moreno»**, de la Colección 01: una escultura de 43 láminas con una tira de **150 LED WS2812B**. La placa crea su propia red Wi-Fi, **LUMA**, y desde ella sirve dos aplicaciones web… | — | 1 MB |

### 08 · Documentación, presentaciones y videos

| Proyecto | Qué es | Manual | Tamaño |
|---|---|:---:|---:|
| [01_Informe_Final_y_Documento_Tecnico_UTP](PROYECTOS_PRACTICA_INI_2026/08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/01_Informe_Final_y_Documento_Tecnico_UTP/README.md) | Documentos del trabajo de graduación (modalidad práctica profesional, UTP, Facultad de Ingeniería de Sistemas Computacionales) de **Julián Fumarola**, generados por programa a partir del anteproyecto, el reglamento de la FISC de… | — | 25 MB |
| [02_Presentacion_Practica_INI_2026](PROYECTOS_PRACTICA_INI_2026/08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/02_Presentacion_Practica_INI_2026/README.md) | Presentación no técnica de todo lo que hicieron los tres practicantes en la División de Ingeniería (INI) de la ACP: apps, tableros, modelos 3D, realidad virtual, apoyo al laboratorio de impresión 3D y actividades… | — | 43 MB |
| [03_Boveda_de_Planos_Manual_y_Videos](PROYECTOS_PRACTICA_INI_2026/08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/03_Boveda_de_Planos_Manual_y_Videos/README.md) | Material de presentación del proyecto **Bóveda de planos** de Saúl Barria. El proyecto tuvo dos partes: - Se ordenó el catálogo de la bóveda (255,852 planos) con el índice de series madre. 74,879 planos quedaron ligados a su… | Sí | 358 MB |
| [04_Planos_en_Excel](PROYECTOS_PRACTICA_INI_2026/08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/04_Planos_en_Excel/README.md) | Libro de Excel con la lista de planos de la biblioteca **SMPE** del sitio de SharePoint de Ingeniería (INI). Tiene 256,010 registros y es una tabla con consulta conectada a la lista de SharePoint. Por pedido del usuario se le… | — | 21 MB |
| [05_Manual_Interactivo_OBS](PROYECTOS_PRACTICA_INI_2026/08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/05_Manual_Interactivo_OBS/README.md) | Manual interactivo de Kelly Reyes para la **televisión digital INI**. Explica cómo configurar y operar el circuito de pantallas de la división: OBS Studio, OBS Automation Manager 2.2.3 y las cajillas IPTV. Va desde la solicitud… | — | 0 MB |
<!-- /indice -->

## Qué no está en GitHub

- **Archivos de más de 100 MB:** GitHub no los acepta. Solo están en la copia local completa
  (`D:\SAULKELLYJULIAN` en el PC de la práctica). Se listan en `.gitignore` y en el README de cada proyecto.
- **Secretos:** llaves de firma, contraseñas, tokens, secretos de Azure AD de los flujos y configuraciones privadas.
  En las copias se reemplazaron por un marcador o se dejaron fuera, y cada README dice dónde está el original.
- Transcripciones de las sesiones de Claude, entornos virtuales, cachés y temporales.

## Mantener el repositorio

Copie la nueva versión en la carpeta del proyecto, actualice su README y ejecute `SUBIR_A_GITHUB.bat`.
El índice de arriba se regenera con `py -I _HERRAMIENTAS_REPO\generar_indice.py`.

El catálogo con los enlaces de todos los proyectos está en
[Catalogo_Proyectos_Practica_INI_2026.pdf](Catalogo_Proyectos_Practica_INI_2026.pdf). Si se agrega o cambia un
proyecto, edite `_HERRAMIENTAS_REPO\catalogo\catalogo_datos.py` y regenérelo con
`py -I _HERRAMIENTAS_REPO\catalogo\generar_catalogo.py`.
