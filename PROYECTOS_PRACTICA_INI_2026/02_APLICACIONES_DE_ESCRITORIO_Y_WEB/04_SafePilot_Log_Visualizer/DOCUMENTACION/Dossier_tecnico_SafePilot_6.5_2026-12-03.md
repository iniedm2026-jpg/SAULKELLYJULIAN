> Copia literal del dossier técnico elaborado el 03/12/2026 por un agente de Claude Code (sesión `C:\Users\FABLAB\.claude\projects\D--\aee3c599-0c35-4b29-a61d-32ea9992faff.jsonl`) antes de redactar el manual 6.5.
> Describe la versión 6.5; la 6.13 (23/10/2026) se encontró después y no está cubierta. Las rutas del final (scratchpad) ya pueden no existir.

# Dossier técnico de SafePilot Log Visualizer

No modifiqué nada en las carpetas del proyecto. Las únicas escrituras fueron dos scripts y unos volcados de texto en el scratchpad: leen el PYZ del .exe con `marshal` y no ejecutan nada.

Convenciones del dossier:
- **[DOC]**: está escrito en un LEEME, INFORME, README o en un prompt (cito la ruta).
- **[CÓD]**: lo verifiqué en el código fuente, en el .exe (cadenas o desensamblado) o en los datos.
- **[INF]**: es una inferencia mía.

---

## 0. Tres hallazgos que condicionan el manual

1. **La versión más reciente (6.5, `a7c4940d186c`) no tiene su código fuente en disco.**
   - De 6.5 solo existen el .exe y su manifiesto, `D:\entrega_6_5\SafePilot_Portable\_internal\MANIFIESTO_FUENTES.txt` (131 archivos).
   - La fuente editable más cercana es `D:\SafePilot_LineaOptima\FUENTE` (6.1, `a129db6619f5`).
   - Comparé hashes [CÓD]. La interfaz es idéntica: `main_window.py`, `diseno.py`, `panel_escala.py`, `panel_buques.py`, diálogos, tablas.
   - Difieren 12 archivos: `theme.py`, `barra_reproduccion.py`, `panel_dimensiones.py`, `linea_optima.py`, `movimiento.py`, `realismo.py`, `render.py`, `suavizado.py`, `cache_visual.py`, entre otros.
   - Faltan en la 6.1 los módulos nuevos de 6.5: `navegacion_visual.py`, `transito_esclusa.py`, `orientacion_visual.py`, `compuertas_visuales.py`, `corredores_esclusas.json` y `ejes_orientacion.json`.
   - Los textos de 6.5 de este dossier los saqué del propio .exe.
2. **El botón «Satélite» está deshabilitado en 6.5** [CÓD, desensamblado de `app.diseno.modernizar_panel` en el .exe 6.5].
   - El código ejecuta `btn_fondo_sat.setEnabled(False)` con el tooltip «El paquete incluido es cartográfico. No se suministró un mapa satelital offline.».
   - Esto contradice `D:\SafePilot_Satelite\LEEME.md`, que dice que el botón funciona sin conexión con el mosaico. El .exe es idéntico (mismo SHA-256) y solo se añadió la carpeta `mapas`.
   - **Hay que verificarlo en pantalla antes de documentar la función satélite.**
3. **El diagnóstico del .exe 6.5 reporta «Pruebas suavizado: HAY FALLOS».**
   - Fuente: `C:\Users\FABLAB\AppData\Local\SafePilotLogVisualizer\diagnostico.txt`, generado el 21-oct a las 16:26 desde `D:\SafePilot_Satelite`.
   - Las pruebas de orientación pasan todas.

---

## 1. Propósito y alcance

**Qué es y para quién.** «SafePilot Log Visualizer — Visualización y análisis de tránsito marítimo — Autoridad del Canal de Panamá» [CÓD `app/widgets/cabecera.py`].
- Convierte los logs de la unidad portátil del práctico (PPU SafePilot) en CSV para Excel y Power BI.
- Traduce el log a una bitácora legible, dibuja las trayectorias sobre un mapa del Canal, reproduce el tránsito en el tiempo y lo exporta a MP4 [DOC `D:\build_safepilot\README.md` §0].
- Público: personal de la ACP que analiza tránsitos [INF].
- Todo se procesa en local. Nada se envía a servidores, salvo las teselas de mapa por coordenadas cuando se usa un fondo en línea [DOC README §10].

**Origen.** El primer prompt (24-sep) dice: «en base al word haz una aplicación… que guarde esto en un .csv entendible… búsqueda por fecha o latitud» [DOC `...\scratchpad\safepilot_prompts.md` #1].
- El Word no está en disco.
- El parser cita «Las 42 columnas acordadas en el documento de referencia» [CÓD `processing/parser.py`].

**Entrada** [CÓD: `processing/parser.py`, `processing/mqtt.py`, `app/widgets/zona_archivos.py`, y la muestra `D:\entrega_6_5\SafePilot Files\2026-03-01 07-28 (NICE) 0h01m.log`].
- Tipos de archivo: `.log`, `.txt`, `.nmea`. También se puede soltar una carpeta entera.
- Cabecera de texto:
  - `* File: SafePilot logfile`
  - `* Version: 2.2`
  - `* Creator: SafePilot App 26.0.3`
  - `* IP Address:`
  - y la declaración de cada formato de línea.
- Tipos de línea (todas con epoch en ms):
  - `#NetMsg:time|ip|port|bytes|payload`. El payload trae NMEA y AIS: `$GPGGA/$GNGGA`, `$GPVTG`, `$GNGSA`, `$GNGST`, `$HEHDT/$GPHDT`, `$HEROT`, `#HEADING2A`, `!AIVDM/!AIVDO`, `$GPGSV` y las propietarias `$PTMSL/S/I/D/T`. Las propietarias se registran en crudo y no se interpretan.
  - `#OwnVes:time|mmsi|imo|name|callId|length|width|bridgeOffset|alignmentPoint|lengthOffset|widthOffset|headingOffset|draught|hdgAdjustment|lengthOffsetAIS|widthOffsetAIS|lengthOffsetGPS|widthOffsetOriginGPS|widthOffsetGPS|headingOffsetGPS|keelOffset|vesselShapeType`
  - `#NTRIPMsgMP:time|what|mountpoint|isNMEA|lat|lon`
  - `#//NTRIPMsgCnct:` y `#//Event:time|type`
  - `#MQTTMsg:time|?|?|largoTopico|topico|largoPayload|payload`, del formato 2.3 / SafePilot 26.3. Tópicos:
    - `mmsi/<MMSI>/VTSPPU/vessel`: JSON.
    - `area/../mmsi/<MMSI>/ESG/A/n`: binario. Se clasifica como PPU porque se midió que su HDG coincide con `$HEHDT`.
    - `.../AIS/n`: `!AIVDM`.
- Particularidades que el parser maneja:
  - Varias sentencias en un payload y la última cortada (trozos TCP).
  - Bytes NUL en el archivo.
  - `$HEHDT` llega antes que `$GPGGA`. Por eso las sentencias se asocian por cercanía temporal, con «Ventana de asociación» de 1,5 s por omisión.
- Nombres de archivo reales: `AAAA-MM-DD HH-MM (BUQUE) XhYYm[ BOW|BRIDGE].log`.
  - BOW y BRIDGE serían las dos PPU, en proa y en puente [INF].
  - Hay un `.ukc` en `...\FEDERAL IMPACT) 1h55m - BOW\` que la app no admite [CÓD: extensiones aceptadas].

**Salida: cuatro CSV**, en UTF-8 con BOM para que Excel abra las tildes [CÓD `processing/export.py`].
- Carpeta por omisión: `%USERPROFILE%\Documents\SafePilot_CSV` [CÓD `app/recursos.py`].
- Prefijo: el nombre del buque si hay un solo log, o `SafePilot` si hay varios.
- El filtrado se guarda como `<base>_<Tabla>_filtrado_<AAAAmmdd_HHMMSS>.csv`.

| Archivo | Contenido | Columnas [CÓD `processing/parser.py`] |
|---|---|---|
| `*_NavigationData.csv` | Buque propio, 1 fila por `$GPGGA` (1 Hz), con calidad GNSS | 54: `Transit_ID, File_Name, Row_Index` + las 42 del documento (`Vessel_Name, IMO, MMSI, Call_Sign, Length_m, Beam_m, Draft_m, Vessel_Type, Timestamp_Local, Timestamp_UTC, Elapsed_Time_s, Latitude, Longitude, Altitude_m, Geoid_Separation_m, SOG_kn, SOG_kmh, COG_deg, Heading_deg, ROT_deg_min, Distance_From_Previous_m, Distance_From_Start_m, Acceleration_m_s2, Heading_Change_deg, Fix_Type, Satellites_Used, HDOP, PDOP, VDOP, RMS_Error_m, Latitude_Error_m, Longitude_Error_m, Heading2A_Status, Solution_Type, Receiver_Mode, Heading2A_Heading, Heading2A_Pitch, Heading2A_Roll, Heading_StdDev, Number_Satellites, Base_Station, Receiver_ID`) + `Fix_Quality_Code, GSA_Fix_Mode, Age_Diff_Corr_s, Diff_Station_ID, Heading2A_Baseline_Length_m, Heading2A_Pitch_StdDev, Data_Completeness_pct, Fuente, Feed` |
| `*_AISTraffic.csv` | Resto del tráfico, decodificado del AIS | 23: `Transit_ID, File_Name, Line_No, Vessel, MMSI, Vessel_Name, IMO, Call_Sign, Vessel_Type, Timestamp_Local, Timestamp_UTC, Latitude, Longitude, SOG_kn, COG_deg, Heading_deg, ROT_deg_min, Nav_Status, Message_Type, Message_Type_Desc, Channel, Fuente, Feed` |
| `*_EventLog.csv` | Bitácora traducida | 15: `Transit_ID, File_Name, Line_No, Timestamp_Local, Timestamp_UTC, Vessel, MMSI, Source_IP, Source_Port, Category, Sentence, Description, Latitude, Longitude, Raw` |
| `*_VesselMetadata.csv` | Un registro por embarcación (tabla de dimensión) | 42: `Transit_ID, File_Name, Source, Vessel, MMSI, Vessel_Name, IMO, Call_Sign, Vessel_Type, Length_m, Beam_m, Draft_m, Destino, Positions, First_Seen_Local, Last_Seen_Local, Color_Index, Color, Bridge_Offset_m, Length_Offset_m, Width_Offset_m, Heading_Offset_deg, Keel_Offset_m, Vessel_Shape_Type, Log_Version, Log_Creator, Log_IP_Address, Start/End_Timestamp_UTC/Local, Duration_s, Navigation_Rows, Total_Lines, Distance_Total_m, UTC_Offset_Hours, Processed_At_Local, Dim_Bow_m, Dim_Stern_m, Dim_Port_m, Dim_Starboard_m, Dim_Source` |

- Las tablas se unen por `MMSI` y `Transit_ID`.
- Navegación y AIS van separadas a propósito: el AIS no trae HDOP, PDOP ni RMS [DOC README §3].
- Categorías de la bitácora [CÓD]: Posición, Velocidad, Rumbo, Giro, Calidad GNSS, Compás GNSS, Satélites, Reloj, AIS, Propietario, Buque, Grabación, Correcciones, Otro.

---

## 2. Funcionalidades para el usuario final (versión 6.5)

Los textos son literales, sacados del .exe 6.5 y de la fuente 6.1. Entre paréntesis indico la versión en que apareció cada cosa. «v1» son las del 24-sep, documentadas solo por los prompts.

**Ventana y cabecera.**
- Título de la ventana: «SafePilot Log Visualizer · 6.0». En 6.5 sigue diciendo 6.0, igual que `setApplicationVersion("6.0")`.
- Cabecera azul con el logo «CANAL DE PANAMÁ» y los botones «Ayuda (F1)» y «Configuración».
- Atajos: **F1** abre la Ayuda y **F5** inicia Procesar [CÓD `main_window.py`].

**Banda superior** (6.0, `app/diseno.py`):
- «Archivo de log» → botón «Abrir archivos de log…». Muestra el nombre del archivo o «N archivos de log».
- «Rango de fecha y hora · local»: Desde y Hasta, en formato `MM-dd HH:mm:ss`.
- «Embarcación»: desplegable del buque a seguir.
- «Fuente del buque»: series del tipo «PPU · ESG · archivo» (Completo 5).
- «Búsqueda» → «Buscar registros…» y Enter.
- Botones «Filtros» y «Procesar» (rojo).
- Debajo, la barra de progreso con «Procesando archivo i de n: …» y el botón «Cancelar».

**Diálogo «Archivos, filtros y exportación»** (se abre con «Abrir archivos de log…» o «Filtros»). Conserva las tres tarjetas originales (v1 y 28-sep; diálogo desde 6.0):
1. «1. Archivos de log (.log / .txt)»
   - Zona de arrastrar y soltar, con el aviso «Suelta tus archivos aquí».
   - Botones «Agregar archivos…», «Agregar carpeta…», «Quitar selección» y «Limpiar lista».
   - Omite los repetidos e ignora lo incompatible.
2. «2. Opciones de procesamiento»
   - «Hora local (UTC):» de −8 a 0; por omisión **−5**.
   - «Ventana de asociación (s):» 0.5, 1.0, **1.5**, 2.0 o 3.0.
   - Casillas «Incluir AIS de otros buques en la bitácora», «Incluir satélites a la vista (GSV)» e «Incluir sentencias propietarias».
   - «Carpeta de salida:» con el botón «Elegir…».
   - «Un solo juego de CSV para todos los tránsitos».
   - Botones «Procesar», «Cancelar», «Exportar los CSV completos», «Exportar sólo lo filtrado» y «Abrir carpeta de salida».
   - La exportación corre en segundo plano y muestra «Exportando los CSV... Puedes seguir usando el mapa.».
3. «3. Búsqueda y filtros» (el filtro por fecha con calendario es de v1):
   - «Desde:» y «Hasta:» (`yyyy-MM-dd HH:mm:ss`), «Filtrar por fecha», «Comparar contra UTC», «Todo el registro».
   - «Latitud mín:/máx:» y «Longitud mín:/máx:».
   - «Categoría (bitácora):» con la opción «(todas)».
   - «El texto contiene…».
   - Botones «Aplicar búsqueda» y «Limpiar».
- Botón «Cerrar».

**Pestañas (abajo):** «Mapa de Navegación», «Navegación», «Bitácora traducida», «Tráfico AIS», «Embarcaciones», «Resumen».
- Antes de la reforma había dos pestañas de mapa, «Mapa del recorrido» y «Buque a escala» (29-sep). Se fusionaron en «Mapa de Navegación» antes del 8-oct [DOC `D:\dist_safepilot\safepilot\RESULTADO_PRUEBAS.txt`].

**Pestaña «Mapa de Navegación»** (`app/widgets/panel_escala.py` + `diseno.modernizar_panel`).

*Panel izquierdo «EMBARCACIONES (n)»* (dropdown multiselección con colores: v1, 24-sep; Top 3, Todas y Ninguna: Rápido 3, 7-oct):
- Buscador «Filtrar embarcaciones…» y casillas de selección múltiple.
- Botones «Todas», «Ninguna» y «Top 3» (tooltip «Mostrar los tres buques con más posiciones»).
- Al procesar se marcan los tres MMSI con más posiciones.
- Tooltip de cada buque: Tipo, Posiciones, Origen.
- Colores (de `processing/buques.py`):
  - Las ocho primeras llevan cuatro tonos (azul `#2a78d6`, naranja `#eb6834`, aguamarina `#1baf7a`, violeta `#4a3aa7`), en trazo continuo y luego discontinuo.
  - A partir de la novena van en gris, con su nombre rotulado [DOC README §9].
  - El color sigue a la embarcación, no al filtro.

*Barra flotante del mapa* (6.0):
- «Mapa»: mapa del Canal incluido, sin conexión.
- «Satélite»: ver hallazgo 2.
- «Capas y rótulos» ▾, un menú con:
  - «PPU» (trazo continuo) y «AIS» (discontinuo).
  - «Atenuar».
  - «Nombres sobre el mapa».
  - «Velocidad» (SOG, «0.2 kn») y «Heading» (Velocidad y Rumbo: 30-sep; el nombre «Heading» es anterior al 8-oct).
  - «Punto de la PPU».
  - «Casco a escala» (29-sep).
  - «Corregir montaje del compás» (~1-oct).
  - «Leyenda con cada fuente».
  - «Vector de desplazamiento (COG)».
- «Ajustes» abre el diálogo «Representación del mapa», con:
  - «Trayectoria:» Desactivado, Suave (5 s), **Normal (7 s)** o Fuerte (15 s) (29-sep).
  - «Orientación del casco:» Rumbo registrado, Rumbo suavizado o Según la trayectoria (29-sep). En la fuente 6.1 el valor por omisión es «registrado»; no lo pude confirmar en 6.5.
  - «Estela:» Sin estela, 1 min, **5 min**, 10 min, 30 min o Completa.
- Desplegable del buque seguido, «Seguir ▶» («Seguir y reproducir la embarcación seleccionada»), «Seguir cámara» ☐, el botón de brújula («Centrar en la embarcación seleccionada») y «Ver canal» (seguimiento: Completo 4, 8-oct).
- Arriba a la derecha: ▲N, «+» y «−».
- Panel derecho con pestañas «Buque» y «Bitácora».
  - «Buque» muestra «INFORMACIÓN DEL BUQUE»: eslora y manga, distancias antena→proa/popa/babor/estribor, origen del dato, «Casco orientado por», «Comprobación de escala: el polígono dibujado mide…» y «Ver detalles completos ›», que abre «Datos originales y diagnóstico de orientación».
  - «Bitácora» es la «Bitácora del punto seleccionado» (v1, 24-sep).
- Con la ventana a menos de 1200 px aparece el botón «Ficha» (abre «Información de la embarcación») y los rótulos se acortan a «Capas», «Canal», «Cámara» y «Vídeo» [CÓD `PoliticaVentana`].

*Barra de reproducción* (replay: v1, 24-sep; 1×–500×: Completo 4):
- «Ir al inicio».
- «Reproducir / pausar (barra espaciadora)».
- «Detener y volver al inicio».
- «Ir al final».
- «Velocidad:» 1×, 2×, 5×, 10×, 20×, **30×**, 50×, 100×, 200× o 500×.
- Reloj `AAAA-MM-DD HH:MM:SS` y barra temporal que se puede arrastrar.
- «⛶» («Ampliar mapa» / «Restaurar paneles»).
- «Generar vídeo».

*Ratón y teclado* [CÓD ayuda y `widget_mapa.py`]:
- Rueda: acercar y alejar. Arrastrar: mover. Doble clic: acercar. Clic: seleccionar un punto.
- Teclas: Espacio (reproducir o pausar), Inicio (ajustar a la vista), + y −.
- Tocar el casco pausa la reproducción en ese instante (Completo 5).

*Selección sincronizada* (~1-oct y Completo 5; base en v1 «al tocar en Navegación se marca en el mapa», 24-sep):
- El punto elegido se resalta en ámbar en Navegación, AIS, Bitácora y Embarcaciones, y la tabla salta de página.
- Clave estable: `archivo#L<línea>` o `archivo#N<índice>`.
- El aviso muestra «MMSI · Instante del mapa · Fila · Row_Index · Línea» e indica «Posición interpolada; se resalta una muestra real».
- En la otra tabla se busca la muestra del mismo MMSI y archivo dentro de 120 s; en la bitácora, dentro de 5 s [DOC `D:\dist_safepilot\safepilot\LEEME_COMPLETO_5.md`].

**Pestañas de tabla** «Navegación», «Bitácora traducida», «Tráfico AIS», «Embarcaciones» (paginación: Rápido 3):
- «Filtrar dentro de esta tabla…» busca en la página actual.
- Paginación «‹ Página n ›» de 5 000 filas.
- «Copiar selección» (Ctrl+C) y «Ajustar columnas».
- Se ordena con clic en el encabezado y se ven todas las columnas del CSV.

**Pestaña «Resumen»:**
- Tarjetas Buques, Registros de navegación, Mensajes AIS y Registros de bitácora.
- Por archivo: Tránsito, Buque propio, IMO/MMSI/Indicativo, Dimensiones, Inicio, Fin, Duración, Filas, Recorrido, Líneas del log y Registrador.
- Control de calidad: sentencias truncadas, checksum inválido y AIS multiparte incompletos.

**Barra de estado:** contadores «Buques / Navegación / AIS / Bitácora: x de y» y la leyenda «Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)».

**Diálogo «Generar video del tránsito»** (MP4: antes del 29-sep; hay MP4 de esa fecha en AppData):
- «Rango»: Todo el tránsito, Rango actualmente filtrado o Desde / Hasta.
- «Embarcaciones»: Todas las visibles, Sólo la embarcación seleccionada o Seleccionar embarcaciones.
- «Video»:
  - Velocidad 1×–500×.
  - Estela.
  - «Resolución:» 1280 × 720 (HD), 1920 × 1080 (Full HD), 2560 × 1440 (2K) o Resolución actual del mapa.
  - «FPS:» 24, 30 o 60.
  - «Calidad:» Alta, Media u Optimizada.
  - «Encuadre:» Ajustar a todo el recorrido o Conservar el encuadre actual del mapa.
- «Mostrar en el video»: Fecha y hora, Nombre de embarcaciones, Rutas, Escala, Logo del Canal de Panamá, Mapa de fondo, Velocidad, Rumbo y Buques a escala (casco).
- Durante la generación muestra el fotograma y el «Tiempo restante estimado», con el botón «Cancelar generación».
- Al terminar: «Reproducir video», «Guardar / Descargar video» y «Abrir ubicación».
- Nombre: `SafePilot_Transit_AAAA-MM-DD_HH-MM-SS.mp4`, escrito primero en `%LOCALAPPDATA%\SafePilotLogVisualizer`.
- Es H.264 con FFmpeg 7.1 incluido.

**Ayuda (F1):** texto de uso y botones «Abrir el registro de la aplicación», «Comprobar orientación del casco», «Comprobar suavizado» y «Cerrar».

**Configuración (engranaje):** diálogo «Configuración de rendimiento». «Memoria:» Automático o Hasta 2, 4, 6, 8 o 10 GB, con el botón «Guardar» [CÓD `diseno.configurar_memoria`].

**Ocultos en 6.x** [CÓD]: siguen en el código pero no se ven:
- «Sin fondo», «Mapa local», «Pregrabar…» (pregrabado del corredor, ~1-oct) y «Cargar mapa…» (importar `.mbtiles`).
- `DialogoConfig`: privacidad y páginas de 5 000.

**Línea de comandos** [CÓD `main.py`]:
- `--diagnostico`, `--autoprueba <peticion.json>`, `--indexar`, `--comprobar-empaquetado`.
- Las rutas de archivo pasadas como argumento se agregan a la lista.

---

## 3. Flujo de uso paso a paso (6.5)

1. Copiar la carpeta `SafePilot_Portable` completa y ejecutar `SafePilot_Log_Visualizer.exe`.
   - La primera vez puede aparecer SmartScreen, porque el .exe no está firmado. Se sigue con «Más información → Ejecutar de todas formas» [DOC README §1].
2. Pulsar «Abrir archivos de log…» y agregar los `.log` (o una carpeta, o arrastrarlos).
   - Opcional: ajustar la hora UTC, la ventana de asociación, las casillas de bitácora y la carpeta de salida.
3. Pulsar «Procesar» o F5.
   - Avanza la barra de progreso y se puede cancelar.
   - La primera vez se indexa el archivo; las aperturas siguientes usan la caché.
   - Termina con «Listo: N archivo(s) procesado(s).» y queda el Top 3 marcado.
4. En «Mapa de Navegación», marcar o desmarcar buques (Todas, Ninguna, Top 3) y ajustar las capas en «Capas y rótulos» y en «Ajustes».
5. Hacer clic en un punto o casco para ver la ficha y la bitácora. Al cambiar de pestaña se ve la fila resaltada.
6. Reproducir: elegir la Embarcación y la Fuente, pulsar «Seguir» o ▶, ajustar la Velocidad y usar «Seguir cámara», ⛶ y «Ver canal».
7. Filtrar con la banda superior o el diálogo «Filtros» (fecha, coordenadas, categoría, texto) y pulsar «Aplicar búsqueda».
8. Exportar con «Exportar los CSV completos» o «Exportar sólo lo filtrado», y luego «Abrir carpeta de salida».
9. Vídeo: «Generar vídeo» → elegir opciones → «GENERAR VIDEO» → «Guardar / Descargar video».
10. Si algo falla: Ayuda → «Abrir el registro», o ejecutar `SafePilot_Log_Visualizer.exe --diagnostico`.

---

## 4. Arquitectura técnica

**Pila de la línea 6.x** [CÓD `D:\SafePilot_LineaOptima\FUENTE\requirements.lock.txt`; versión de Python en `version.json`]:

| Componente | Versión |
|---|---|
| Python x64 | 3.12.10 (6.1) / 3.12.14 (6.5) |
| PySide6-Essentials / shiboken6 (Qt) | 6.11.2 |
| Pillow | 12.3.0 |
| imageio-ffmpeg | 0.6.0 (FFmpeg 7.1 essentials) |
| orjson | 3.13.0 |
| msgpack | 1.2.3 |
| numpy | 2.5.3 |
| psutil | 7.2.2 |
| PyInstaller | 6.22.3 |

- El motor del parser usa solo la biblioteca estándar.
- El estilo es Qt «Fusion» con hoja de estilos propia y fuente Segoe UI (`app/theme.py`, `app/diseno.py`).

**Módulos** (rutas relativas a `FUENTE\`):

*`app/`*
- `main_window.py`: orquesta la ventana, los filtros, la exportación y la selección.
- `diseno.py`: banda, diálogos compactos y diseño adaptable.
- `theme.py`: colores institucionales.
- `seleccion.py`, `correspondencia.py`, `indice_filas.py`: selección central y correspondencia entre tablas.
- `recursos.py`, `registro.py`: rutas y log de la aplicación.
- `widgets/`: `cabecera`, `zona_archivos`, `panel_buques`, `panel_escala` (pestaña del mapa), `panel_dimensiones`, `panel_bitacora`, `barra_reproduccion`, `tabla`, `resumen`.
- `dialogs/`: `dialogo_video`, `dialogo_ayuda` (con `DialogoConfig`), `dialogo_mapa_local`.
- `workers/`: `worker_proceso`, `worker_indexado`, `worker_filtro`, `worker_exportacion`. Hilos y procesos.

*`processing/`*
- `parser.py`: log → tablas.
- `nmea.py`: NMEA 0183, NovAtel ASCII y AIS con reensamblado multiparte.
- `mqtt.py`: VTSPPU, ESG y AIS.
- `telemetria.py`: reenvíos, velocidades imposibles, saltos y huecos.
- `buques.py`: identidad y colores.
- `export.py`: escritura de CSV.
- `ram.py`, `cache.py`, `cache_visual.py`, `index_process.py`, `sesion.py`, `memoria.py`, `compacto.py`, `preparacion.py`: índices y memoria.
- `fondo.py`, `teselas_locales.py`, `mapa_local.py`: mapas base.
- `esclusas.py`: geometría de cámaras.

*`mapview/`*
- `proyeccion.py`: Web Mercator.
- `pistas.py`: trayectorias.
- `casco.py`, `orientacion.py`: buque a escala y rumbo.
- `suavizado.py`, `suavizado_rapido.py`, `linea_optima.py`, `realismo.py`: capas visuales de trayectoria.
- `movimiento.py`, `indice_bearing.py`, `representacion.py`.
- `render.py`: dibujo único para pantalla y vídeo.
- `widget_mapa.py`, `teselas.py`, `mbtiles_native.py`, `mapa_incluido.py`.
- Solo en 6.5: `navegacion_visual.py`, `transito_esclusa.py`, `orientacion_visual.py`, `compuertas_visuales.py`.

*`video/`*: `generador.py` (fotogramas → FFmpeg en un hilo) y `ffmpeg.py`.

*`tests/`*: unas 40 pruebas y mediciones, más `pruebas_aceptacion.py` (62 comprobaciones).

**Algoritmos.** Ninguno toca los datos ni los CSV: solo cambian el dibujo.

1. *Parseo* [CÓD `parser.py`]: cada sentencia se asocia al `$GPGGA` más próximo dentro de la ventana configurada.
2. *Suavizado visual* (29-sep) [DOC README §6]:
   - Mediana móvil, luego ajuste local de segundo grado, con ventana simétrica por tiempo (5, 7 o 15 s).
   - Límite duro de **12 m** por punto.
   - Se calcula una sola vez y queda en caché: 0,067 s para 437 trayectorias.
3. *Orientación del casco* [DOC README §5–7, `Corregido\LEEME.md`]:
   - Prioridad: Heading → COG → bearing.
   - Corrección de montaje: `rumbo = registrado − headingOffset`, solo en las filas del equipo propio.
   - Modos: registrado, suavizado (promedio circular de seno y coseno sobre 4× la ventana) y según la trayectoria. Salvaguardas: «sin arrancada no hay dirección» y deriva mayor de 60°.
   - 6.1: un rumbo ESG girado un cuarto de vuelta se detecta *por buque* (mediana ≈ ±90° e IQR < 20°) y se deshace. TALOS pasó de −90,8° a −0,7°.
4. *Casco a escala* [DOC README §5; `Estable_Final\INFORME.md`]:
   - Polígono en metros con origen en la antena y las cuatro distancias del AIS (tipo 5 o 24) o de `#OwnVes`.
   - Corrección por cos(latitud). `verificar_escala` da 0,00000 % de error.
   - 6.1: una referencia lateral apoyada en un canto se centra (MUHUT SILVER: 16 m → 0 m) y el signo del desplazamiento transversal se corrige para `#OwnVes` y ESG (JAG AANCHAL: 7,78 → 0,14 m del eje).
5. *Interpolación en la reproducción* [DOC `LEEME_COMPLETO_5.md`; CÓD `build_safepilot\mapview\instante.py`]:
   - Interpola posición y giro entre muestras, por el camino corto en 359/0°.
   - No extrapola, no interpola huecos de más de 2 min y no mezcla fuentes.
6. *Realismo en esclusas* (6.1 Trayectorias) [DOC]:
   - Ventanas de 20 s. Si la extensión (IQR) es de 6 m o menos, el buque se considera parado y se dibuja la muestra real más cercana a la mediana.
   - Dentro de una cámara, la desviación se comprime de forma progresiva.
7. *Línea óptima* (6.1 LineaOptima) [DOC `LineaOptima\LEEME.md`, CÓD `linea_optima.py`]:
   - Minimiza Σwᵢ|qᵢ−pᵢ|² + λΣ|segunda diferencia|², con la curvatura medida en el tiempo y **λ = 5**.
   - Sistema pentadiagonal resuelto por LDLᵀ en O(n).
   - La serie se corta en huecos y en saltos de más de 30 m/s.
8. *6.5, reconstrucción en esclusas* [CÓD, docstrings del .exe]:
   - `transito_esclusa`: regresión isotónica y Hermite monótono con medianas por tiempo. La banda lateral sale del propio buque, sin llevarlo al centro.
   - `navegacion_visual`: curva Hermite C1 sobre el reloj; encaja el contorno del casco dentro de un «carril» de 33,53 m (`corredores_esclusas.json`: Miraflores ×2, Pedro Miguel ×2, Gatún ×2, Cocolí y Agua Clara).
   - `orientacion_visual`: eje dado por el movimiento sostenido, continuidad de proa o popa, y límites de velocidad y aceleración angular según la eslora (`ejes_orientacion.json`).
   - `compuertas_visuales`: dibuja las compuertas abiertas durante un paso reconstruido. No indica su estado operativo real.
9. *Rendimiento del dibujo* (~1-oct) [DOC `D:\dist_safepilot\safepilot\INFORME_RENDIMIENTO.md`]:
   - Caché del fotograma con firma, recorte por vista, simplificación por píxel y un trazo por pluma. El fondo anterior se conserva mientras se desplaza el mapa.
   - Repintado sin cambios: 307 → 0 ms. Redibujado con 913 trayectorias: 307 → 51 ms.
10. *Datos y memoria* [CÓD `ram.py`, `cache.py`, `memoria.py`, `index_process.py`]:
    - Índices SQLite con bloques MessagePack comprimidos, uno por hash de archivo, en `%LOCALAPPDATA%\SafePilotLogCSV\ram-v3` y `resultados-v1` (tope de 2 GB).
    - El análisis corre en procesos aparte, dos en paralelo si la RAM lo permite.
    - Presupuesto de memoria: el menor entre 10 GB y el 55 % de la RAM.
11. *Mapas base* [CÓD `fondo.py`, `teselas_locales.py`, `mbtiles_native.py`]:
    - Incluido: `assets\maps\canal_panama.mbtiles` (21 MB, PNG, zoom 9–15, 6 614 teselas, cubre −80,05…−79,35 / 8,75…9,55). Generado del extracto OSM de Geofabrik `panama-261018.osm.pbf` (`procedencia.json`), con licencia ODbL.
    - En línea: Esri Satélite (World_Imagery), Calles, Topográfico y Gris claro, con caché en `%LOCALAPPDATA%\SafePilotLogCSV\teselas`. En 6.x el modo solo local está activo por omisión (`_SOLO_LOCAL=[True]`).
    - Raíces de búsqueda de `.mbtiles`: `SAFEPILOT_MAP_DIR` → `<exe>\mapas` → `_internal\mapas` → `%LOCALAPPDATA%\SafePilotLogCSV\mapas`.
    - Mosaico satelital: `mapas\World_Imagery.mbtiles`.
      - 1 377 MB, WebP, zoom 8–18, 158 435 teselas, esquema TMS [CÓD metadatos].
      - Cubre de 8,80° a 9,48° N y de 79,45° a 80,11° O.
      - Detalle de 0,6 m/píxel en el Canal y 4,8 m/píxel en el contexto.
      - Viene de `D:\SafePilot_6.0\Canal_rectangular_suavizado_sin_conexion.zip`. Es una imagen **editada**: se retiraron los barcos con la herramienta image_gen [DOC `Edicion_y_fuentes.txt` y `LEEME.txt` dentro del zip]. Uso personal o interno, © Esri y sus licenciantes.
12. *Geometría de las esclusas* [CÓD `esclusas.json`]: 12 cámaras (Gatún 6, Miraflores 4, Pedro Miguel 2) tomadas de los elementos `lock=yes` de OSM.

**Rendimiento medido** [DOC]:

| Prueba | Resultado | Fuente |
|---|---|---|
| FEDERAL IMPACT, 10,6 MB | 6,6 s de proceso, redibujado ~150 ms | `build_safepilot\README.md` §13 |
| 5 logs (1,55 GB, 5 059 768 registros), ya indexados | 8,16 s; RAM 460 MB | `INFORME_COMPLETO_4.md` |
| 6.1, MUHUT SILVER 268 MB, primera indexación | 58,2 s; RSS 865 MiB; dibujo p95 7,8 ms | `Corregido\LEEME.md` |
| Motor Rust, MSC LEILA 27,1 MB | 0,92 s (29 MB/s) | `%LOCALAPPDATA%\SafePilotLogVisualizer\medicion.txt` |

**Empaquetado** [CÓD `build.spec`; DOC `compilar_portable.bat`]:
- PyInstaller en modo **carpeta** (onedir). El resultado es `SafePilot_Portable\` con `SafePilot_Log_Visualizer.exe` (≈5,5 MB) y `_internal\` (Qt, FFmpeg, recursos y mapa).
- Hay que compilar desde una ruta **sin acentos**: si la ruta lleva caracteres no ASCII, PyInstaller produce un .exe roto sin avisar.
- El identificador de compilación es el hash de las fuentes (`MANIFIESTO`, `version.json`).
- Existió también un .exe de archivo único de 88–93 MB (`D:\build_safepilot\build.spec`; `D:\pyi_dist\SafePilot_Log_Visualizer.exe`).
- **No hay instalador** (ni MSI ni Inno Setup): la distribución es portable.

**Dónde guarda datos:**
- `%LOCALAPPDATA%\SafePilotLogVisualizer\`: `SafePilot.log`, `diagnostico.txt` y MP4 temporales.
- `%LOCALAPPDATA%\SafePilotLogCSV\`: `ram-v3` (hoy 628 MB), `teselas` (24,8 MB), `mapas` y `resultados-v1`.
- Preferencias con QSettings, organización «Autoridad del Canal de Panama» y aplicación «SafePilot Log Visualizer». En Windows irían al registro, en `HKCU\Software\...` [INF].

---

## 5. Historial de versiones y entregas

| Fecha | Carpeta o evidencia | Versión / id | Cambios principales | Fuente |
|---|---|---|---|---|
| 24-sep | `C:\Users\FABLAB\Downloads\LOG A CSV\` (**ya no existe**) | v1 | GUI Python, log → CSV, búsqueda por fecha y latitud, .exe sin Python, calendario, puntos en el mapa con bitácora al clic, mapa de fondo Esri, marcar en el mapa desde Navegación, replay y dropdown multibuque con colores | prompts #1–7; teselas en AppData del 24-sep |
| 28–29-sep | idem | — | prompt.txt; buques a escala (manga y eslora) en su propia pestaña; suavizado de «ganchos»; casco sin giro; MP4 | prompts #9–15; MP4 del 29-sep en AppData |
| 30-sep–1-oct | «SafePilotFinal», «NUEVA CORRECCIÓN» | — | Velocidad y Heading activables; optimización (caché del fotograma, selección central, «Pregrabar», «Mapa local»). No se hizo la carga por bloques de 2 h | prompts #16–18; `D:\dist_safepilot\safepilot\INFORME_RENDIMIENTO.md`, `Prompt.txt` |
| 7–8-oct | `C:\ChatGPT\safepilot` (**no existe**); copia en `D:\dist_safepilot\safepilot` (5,44 MB + `_internal`, 229 MB) | Rápido 3, Completo 4, Completo 5 | Top 3, índices `ram-v3`, tablas de 5 000 filas, mapa vectorial OSM incluido, seguimiento de cámara, 1×–500×, «Archivos y filtros», una sola representación por MMSI, concordancia mapa↔tablas | `LEEME_*`/`INFORME_*` en `D:\dist_safepilot\safepilot\`. Hecho con otro flujo en `C:\ChatGPT` [INF por la ruta] |
| 8-oct → 20-oct 08:15 | `D:\build_safepilot` (fuente) → `D:\pyi_dist`…`D:\pyi_dist5` | ad9ccca3ac0b, 6faa17b4c918, **d00843962689** | **Variante Rust**, `canal_panama.mbtiles`, interpolación `instante.py` | `MANIFIESTO.txt`, `version.json`, prompts #20–37 |
| 20-oct (mañana) | `SafePilot_Lista_Para_Entregar` (**no está en disco**) | 6.0 / 88152186d808 | Base Completo 5 contrastada con d00843962689; nuevo diseño (`diseno.py`); **sin Rust** | `Estable_Final\FUENTE\README.md` |
| 20-oct 11:01 | `D:\SafePilot_Estable_Final` | 6.1 / 2a3ea3ca5b7c | Referencia lateral apoyada en un canto (esclusa). Problemas 1, 3 y 4 sin resolver | `INFORME.md` |
| 20-oct 13:28 | `D:\SafePilot_Final_Probar` | 6.1 / 22c888c9bafd | Buques girados (regla 85–95°), desplegable de velocidades legible, casillas de la lista | `LEEME.md` |
| 20-oct 14:03 | `D:\SafePilot_Corregido` = `D:\SafePilot_BACKUP_c1721f6da8ad` (respaldo) | 6.1 / c1721f6da8ad | Giro de cuarto de vuelta diagnosticado por buque (TALOS); signo lateral corregido | `LEEME.md`, `LEEME_RESPALDO.md` |
| 20-oct 15:10 | `D:\SafePilot_Trayectorias` | 6.1 / be0d53817dd2 | Capa de realismo en esclusas | `LEEME.md` |
| 20-oct 15:38 | `D:\SafePilot_Fluido` | 6.1 / 326c262bbbe9 | Bug de `__slots__` que recalculaba en cada repintado; cálculo anticipado | `LEEME.md` |
| 20-oct 16:41 | `D:\SafePilot_LineaOptima` | 6.1 / a129db6619f5 | Línea óptima (λ = 5) | `LEEME.md` |
| 21-oct 10:27 | `D:\SafePilot_6.0\SafePilot_Portable.zip` (109 MB; el nombre engaña: dentro es **6.5**) | **6.5 / a7c4940d186c** | Reconstrucción visual en esclusas, corredores, compuertas, orientación robusta | `version.json` y `MANIFIESTO_FUENTES.txt` del zip; no se generó en estas sesiones [INF] |
| 21-oct 15:59 | `D:\entrega_6_5` | 6.5 | El portable descomprimido más `SafePilot Files` (31 logs) | — |
| 21-oct 16:23 → 22-oct 01:25 | `D:\SafePilot_Satelite` | 6.5 + mosaico | Se añade `mapas\World_Imagery.mbtiles`. El .exe no cambia | `LEEME.md` |

Las sesiones terminan el 23-oct con `/clear` [DOC prompts].

**Variante en Rust: sí se hizo.**
- Lo pidió el prompt #20 del 8-oct: «crea otra versión de safepilot. pero usa RUST».
- Fuente original: `C:\Users\FABLAB\Downloads\LOG A CSV\ULTIMAVERSIÓN\safepilot-rust\`, con `core\src\{ais,bitacora,buques,columnas,construir,lib,mqtt,nmea,parser,sentencias,suavizado,tiempo,valor}.rs` y `pyo3\src\lib.rs`. **Esa carpeta ya no existe.** Las rutas salen de `D:\rust\target\release\safepilot_rs.d`.
- Compilados y toolchain:
  - `D:\rust\target\release\safepilot_rs.dll` (672 256 bytes).
  - `D:\rust` (rustup, toolchain stable-x86_64-pc-windows-msvc, rustc 1.99.0).
- Integración:
  - `D:\build_safepilot\processing\safepilot_rs.pyd` y `motor_rust.py`. La variable `SAFEPILOT_MOTOR=rust|python` elige el motor; si falta el .pyd, se usa Python.
  - Se distribuyó solo en `D:\pyi_dist5\SafePilot_Portable\` (d00843962689, `_internal\safepilot_rs.pyd`).
- La línea 6.x **no** lo incluye [CÓD: no existe `safepilot_rs` en 6.1 ni en 6.5].

---

## 6. Requisitos e instalación / distribución

**Requisitos.**
- Windows x64 [DOC `version.json`]. Probado en Windows 10 Pro 19045, i5-10210U y 16 GB [DOC INFORMEs].
- No requiere Python, FFmpeg ni permisos de administrador.
- RAM: de 114 MiB a 865 MiB según el log [DOC].
- Disco para la caché: los índices `ram-v3` ocupan hoy 628 MB.
- Funciona sin Internet con el mapa incluido.
- La interfaz se ajusta a 1366×768 y superiores [CÓD `main.py`].

**Qué se entrega.**
- La carpeta `SafePilot_Portable\` completa: el .exe más `_internal\`. No se debe separar el .exe.
  - Sin satélite: 251 MB en 281 archivos.
  - Con satélite (`mapas\`): **1 564 MB** en 282 archivos.
  - Comprimido: el zip del portable 6.5 ocupa 109 MB.
- Instalar = copiar la carpeta y ejecutar. Desinstalar = borrar la carpeta y, si se quiere, `%LOCALAPPDATA%\SafePilotLogCSV` y `%LOCALAPPDATA%\SafePilotLogVisualizer` [INF].
- Licencias incluidas: `_internal\assets\licencias\` (ODbL-1.0, Database-Contents-1.0, Leaflet BSD-2, Código y estilo MIT).

---

## 7. Problemas conocidos, limitaciones y pendientes

- **6.5:** el botón Satélite está deshabilitado (hallazgo 2), las pruebas de suavizado fallan (hallazgo 3) y el título y la versión siguen diciendo «6.0».
- **La ayuda está desactualizada:** menciona la pestaña «Buque a escala», el desplegable «Fondo» y que el fondo viene apagado y consulta a Esri [CÓD textos de `dialogo_ayuda` y `panel_bitacora`].
- **No hay fuente editable de 6.5** (hallazgo 1).
- **Esclusas:**
  - La traza registrada y el eje cartográfico están desfasados unos 13 m.
  - JAG AANCHAL declara cuatro valores contradictorios de `widthOffset`.
  - MUHUT SILVER queda a 2,52 m del eje.
  - Queda un 26,9 % de pasos de lado y una banda de 5,5 m frente a 1,54 m geométricos.
  - Hace falta la geometría autorizada de las cámaras [DOC `Corregido`, `Trayectorias`, `LineaOptima\LEEME.md`].
  - 6.5 lo aborda con los corredores, pero no hay documentación ni medidas de esa versión.
- **No verificado en las compilaciones 6.1:** «Nadie ha visto la ventana real», porque se compilaron sin pantalla ni fuentes. Tampoco se probaron 20 min de reproducción, cinco logs juntos, «Todas», el MP4, la cancelación repetida ni el escalado al 100/125/150 % [DOC LEEMEs 6.1].
- **Rendimiento:**
  - El tope de memoria sigue en 10 GB.
  - Con 913 trayectorias no se llega a 60 FPS (20–26 FPS).
  - La carga por bloques de 2 h no se implementó [DOC `INFORME_RENDIMIENTO.md` §8].
  - El primer análisis de un archivo grande sigue siendo lento (58 s para 268 MB).
- **Datos:**
  - Las sentencias `$PTMSx` no se interpretan.
  - El `Vessel_Type` del buque propio queda vacío (`vesselShapeType=0`).
  - Solo ocho buques tienen color propio.
  - Cuando faltan dimensiones o rumbo, el buque se dibuja como punto.
- **Distribución:**
  - El .exe no está firmado (aviso de SmartScreen).
  - No se puede compilar desde rutas con acentos.
  - El mosaico satelital es una imagen editada, no un levantamiento.

---

## 8. Versión más reciente y definitiva

**SafePilot 6.5, identificador `a7c4940d186c`, del 21-oct-2026.**

- **Recomendada (la más completa y reciente):** `D:\SafePilot_Satelite\SafePilot_Portable\SafePilot_Log_Visualizer.exe`. Lleva además `D:\SafePilot_Satelite\SafePilot_Portable\mapas\World_Imagery.mbtiles`.
- Misma versión sin mosaico, con logs de ejemplo: `D:\entrega_6_5\SafePilot_Portable\SafePilot_Log_Visualizer.exe`.
- Los dos .exe son idénticos: SHA-256 `471028F9779FE36BAAC4D7CB0ADC23BB9316091A332C62F5F8D4E70095011233`, 5 536 528 bytes.
- La fuente editable más cercana es `D:\SafePilot_LineaOptima\FUENTE\` (6.1).
- Respaldo «estable» designado por el usuario: `D:\SafePilot_BACKUP_c1721f6da8ad\SafePilot_Portable\SafePilot_Log_Visualizer.exe`.

---

## 9. Imágenes disponibles para el manual

**No existe ninguna captura real de la ventana 6.5** [DOC `Estable_Final\INFORME.md`: «Sin capturas de interfaz»]. Conviene tomarlas.

Errores reportados, útiles para la sección de historial y correcciones:
- `D:\SafePilot_Estable_Final\Correciones\barcos girados de forma ilógica.png`: casco verde atravesado respecto a su estela este-oeste, marcado en rojo. Es el fallo del rumbo girado 90°.
- `D:\SafePilot_Estable_Final\Correciones\error visual en las velocidades.png`: el desplegable «Velocidad:» se ve blanco sobre blanco y solo se lee «100x».
- `D:\SafePilot_Estable_Final\Correciones\marcado de las embarcaciones.png`: lista «EMBARCACIONES (805)» con «Filtrar embarcaciones…» y casillas pintadas como cuadros negros. Sirve para ilustrar el panel de buques y los colores.
- `D:\SafePilot_Estable_Final\Correciones\Movimiento irreal..png`: casco de JAG AANCHAL en la cámara de Miraflores, con estela serpenteante y el tooltip «lat 8.998739 lon -79.591936».
- `D:\SafePilot_Final_Probar\Error\barco irreal.png`: TALOS dibujado de través a la salida de la esclusa, con su estela norte-sur y la flecha del COG.
- `D:\SafePilot_Final_Probar\Error\ubicación mal.png`: JAG AANCHAL montado sobre el muro de la cámara, con estela en zigzag.
- Hay copias idénticas de los seis en `D:\SafePilot_Final_Probar\Correciones\`, `D:\SafePilot_Corregido\Errores_reportados\` y `D:\SafePilot_BACKUP_c1721f6da8ad\Errores_reportados\`.

Diseño, recursos y pruebas:
- `D:\build_safepilot\assets\referencia_diseno.png`: maqueta de referencia del diseño anterior a 6.0, no una captura real. Muestra la cabecera, las tarjetas 1, 2 y 3 con sus etiquetas (que coinciden con el diálogo «Archivos, filtros y exportación»), las pestañas, la lista de buques, el mapa satélite, la barra de reproducción y el panel «Bitácora del punto seleccionado».
- `D:\build_safepilot\assets\canal_logo.png`: logo institucional de la cabecera.
- `D:\build_safepilot\assets\safepilot.ico`: icono de la aplicación.
- `D:\SafePilot_LineaOptima\FUENTE\tests\follow5_layout.png`: captura automática 1366×768 del diseño 6.x. Los textos salen como cuadros porque no había fuentes, así que solo sirve como esquema de disposición: banda, lista, barra flotante, reproducción, panel derecho y pestañas abajo.
- `D:\SafePilot_LineaOptima\FUENTE\tests\map3_preview.png`: vista del mapa del Canal incluido sin conexión (Colón, Lago Gatún, Panamá).
- `D:\SafePilot_LineaOptima\FUENTE\tests\concordance5_fixture.png`: casco de prueba con el rótulo «PRUEBA 3.0 kn 045°», el punto de la antena y la flecha del COG. Ilustra Velocidad y Heading.

Otros:
- Dentro de `D:\SafePilot_6.0\Canal_rectangular_suavizado_sin_conexion.zip` está `Canal_rectangular_suavizado/Vista_general_4K.jpg` (6,3 MB), una vista general del mosaico satelital. Se puede extraer esa sola entrada.
- Vídeos de ejemplo del 29-sep: `C:\Users\FABLAB\AppData\Local\SafePilotLogVisualizer\SafePilot_Transit_2026-09-29_*.mp4` (4 archivos).

---

Archivos de apoyo que generé en el scratchpad:
- Volcados de cadenas del .exe 6.5: `C:\Users\FABLAB\AppData\Local\Temp\claude\0fa2f3b7e932577a\aee3c599-0c35-4b29-a61d-32ea9992faff\scratchpad\out65\` (un .txt por módulo).
- Scripts:
  - `C:\Users\FABLAB\AppData\Local\Temp\claude\0fa2f3b7e932577a\aee3c599-0c35-4b29-a61d-32ea9992faff\scratchpad\tools\pyz_strings.py`
  - `C:\Users\FABLAB\AppData\Local\Temp\claude\0fa2f3b7e932577a\aee3c599-0c35-4b29-a61d-32ea9992faff\scratchpad\tools\consts.py`
  - `C:\Users\FABLAB\AppData\Local\Temp\claude\0fa2f3b7e932577a\aee3c599-0c35-4b29-a61d-32ea9992faff\scratchpad\tools\dis_check.py`
