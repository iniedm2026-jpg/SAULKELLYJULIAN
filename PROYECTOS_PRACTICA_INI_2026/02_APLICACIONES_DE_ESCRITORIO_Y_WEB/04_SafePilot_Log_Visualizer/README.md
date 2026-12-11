# SafePilot Log Visualizer

## Qué es

Aplicación de escritorio para Windows (Python + PySide6) que convierte los registros (`.log`) de la unidad portátil del práctico (PPU SafePilot) en información útil para analizar tránsitos por el Canal de Panamá:

- **CSV para Excel y Power BI:** NavigationData, AISTraffic, EventLog y VesselMetadata, en UTF-8 con BOM.
- **Bitácora traducida y legible.**
- **Mapa del Canal sin conexión** con las trayectorias del buque propio (PPU) y del tráfico AIS, los buques a escala, la reproducción en el tiempo (1× a 500×) y la exportación de vídeo MP4 (H.264 con FFmpeg incluido).

Todo se procesa en el equipo. La versión 6.13 agrega fotos de los buques (necesita Internet para buscar fotos nuevas), esquema e íconos de buques, fusión de fuentes y un mosaico satelital local.

## Autores y fechas

- Practicante: **Saúl Barría** (`Presentación viernes\repartición de archivos.txt`: «Safe pilot - busca la última versión en la PC»).
- Desarrollo del 24/09/2026 (v1) al 23/10/2026 (6.13), con Claude Code y otras herramientas. Las sesiones originales ya no existen en el equipo: se borran a los 30 días.
- Documentación formal (manual 6.5) del 03/12/2026, hecha con Claude Code.

## Versión incluida

- **6.13, identificador `83f4c8911a65`, del 23/10/2026.** Instalador `SafePilot_6.13_Instalador.exe` (1 717 804 605 B, Inno Setup).
- Ruta original: `C:\Users\FABLAB\Downloads\Instalador_SafePilot\`. Hay una copia comprimida en `D:\SafePilot_Documentacion\Instalador_SafePilot.zip`.
- Instalada en este equipo el 10/12/2026 en `%LOCALAPPDATA%\Programs\SafePilot`. Su `version.json` dice `"version": "6.13"`, con base «6.0 / 88152186d808» y 150 archivos fuente.
- El encargo indicaba como referencia la 6.5 (21/10/2026), que es la que documenta el manual. La **6.13 es posterior**. Frente a la 6.5 trae 19 archivos nuevos (`DOCUMENTACION\version_6.13\MANIFIESTO_FUENTES.txt`), entre ellos:
  - `app/fotos_buques.py`;
  - `app/widgets/esquema_buque.py`, `foto_buque.py` e `iconos_buques.py`;
  - `mapview/fusion_fuentes.py` y `satelite_local.py`;
  - `assets/maps/satelite/`;
  - pruebas de las versiones 6.6, 6.11 y 6.12.
- **No hay código fuente de la 6.13 ni de la 6.5 en el equipo.** Se buscó `navegacion_visual.py` en todo D: y en el perfil de C:, sin resultado. La fuente editable más cercana es la **6.1** (`a129db6619f5`, 20/10/2026), incluida en `FUENTE\`.

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\SafePilot_6.13_Instalador.exe` | Instalador final: app, dependencias, FFmpeg y todos los mapas locales, incluido el satélite. |
| `ENTREGABLE\LEEME_INSTALACION.txt` | Instrucciones de instalación de la 6.13. |
| `MANUAL\Manual_SafePilot_v6.5.pdf` | Manual de usuario y documentación técnica (38 páginas, 29 figuras). Describe la 6.5. |
| `FUENTE\FUENTE_6.1_LineaOptima\` | Fuente editable 6.1: `main.py`, `app\`, `processing\`, `mapview\`, `video\`, `tests\`, `assets\` (incluye `canal_panama.mbtiles`, 21 MB), `build.spec`, `requirements.lock.txt` y `version.json`. |
| `FUENTE\LEEME_6.1_LineaOptima.md` | Qué cambió en la 6.1: la línea óptima del recorrido. |
| `DOCUMENTACION\version_6.13\` | `version.json` y `MANIFIESTO_FUENTES.txt` (los 150 archivos de la 6.13 con su SHA-256). |
| `DOCUMENTACION\manual_v6.5\` | `LEEME.md` del paquete de documentación. Incluye: `fuentes_manual\` (`manual.py` y `generar.ps1`, que pasan de Python a HTML y a PDF con Edge, más las capturas reales y el logo), `herramientas_capturas\` (scripts que extrajeron los módulos del `.exe` y tomaron las capturas sin pantalla) y `ejemplos\` (vídeo de prueba de 6 s). |
| `DOCUMENTACION\Dossier_tecnico_SafePilot_6.5_2026-12-03.md` | Dossier técnico de la 6.5: funciones, arquitectura, algoritmos, historial de versiones del 24-sep al 21-oct, variante Rust y problemas conocidos. |
| `DATOS\logs_ejemplo\` | Dos logs reales de muestra: «NICE 0h01m» (0,7 MB) y «ARCOLA 2h32m» (24 MB, el que se usó para las capturas del manual). |

## Cómo abrir o usar

1. Ejecutar `ENTREGABLE\SafePilot_6.13_Instalador.exe` y pulsar «Instalar».
   - Instala para el usuario actual, sin administrador, en `%LOCALAPPDATA%\Programs\SafePilot`.
   - Necesita unos 2 GB libres.
   - Ni la app ni el instalador están firmados, así que Windows puede mostrar avisos de SmartScreen.
2. Abrir SafePilot desde el escritorio o el menú Inicio.
3. «Abrir archivos de log…», agregar los `.log`, `.txt` o `.nmea` (o una carpeta) y pulsar «Procesar» (F5).
4. Ver el resultado en «Mapa de Navegación»: buques, capas, reproducción y vídeo. También en las pestañas de tabla y en «Resumen».
5. Exportar los CSV completos o solo lo filtrado. La carpeta por omisión es `%USERPROFILE%\Documents\SafePilot_CSV`.

## Manual

`MANUAL\Manual_SafePilot_v6.5.pdf`. Describe la 6.5. Las funciones nuevas de la 6.13 (fotos, esquema de buques, satélite local) **no están documentadas**. El PDF se regenera con `DOCUMENTACION\manual_v6.5\fuentes_manual\generar.ps1`; las rutas internas apuntan a `D:\SafePilot_Documentacion`.

## Tecnologías y librerías

- Python 3.12.14 x64 (la 6.1 usa 3.12.10).
- Interfaz: PySide6-Essentials y shiboken6 6.11.2.
- Datos y medios: Pillow 12.3, numpy 2.5.3, orjson 3.13, msgpack 1.2.3 y psutil 7.2.2.
- Vídeo: imageio-ffmpeg 0.6.0 (FFmpeg 7.1).
- Índices en SQLite con bloques MessagePack.
- Mapas: MBTiles raster (OpenStreetMap, ODbL) y un mosaico satelital Esri editado, solo para uso interno.
- Empaquetado con PyInstaller 6.22.3 (onedir) e Inno Setup.
- Hubo una variante del motor en Rust (pyo3), que la línea 6.x ya no usa.

## Archivos no incluidos

No se encontraron secretos.

| Ruta original | Motivo |
|---|---|
| `D:\SafePilot_Documentacion\Instalador_SafePilot.zip` (1,6 GB) | Duplicado: el mismo instalador 6.13, comprimido. |
| `D:\SafePilot_Satelite\` (1,6 GB), `D:\entrega_6_5\` (1,8 GB, 6.5 portable + 31 logs), `D:\SafePilot_6.0\` (3,3 GB; `SafePilot_Portable.zip` es la 6.5 y `Canal_rectangular_suavizado_sin_conexion.zip` es el mosaico satelital) | Versión anterior (6.5) y material ya incluido en el instalador 6.13. |
| `D:\SafePilot_LineaOptima\SafePilot_Portable\` (243 MB) y `D:\SafePilot_LineaOptima.zip` (124 MB) | Ejecutable de la 6.1, versión anterior. Su fuente sí se incluye. |
| `D:\SafePilot_Estable_Final`, `D:\SafePilot_Final_Probar`, `D:\SafePilot_Corregido`, `D:\SafePilot_BACKUP_c1721f6da8ad`, `D:\SafePilot_Trayectorias`, `D:\SafePilot_Fluido` | Entregas 6.1 anteriores, del 20/10/2026. |
| `D:\build_safepilot`, `D:\dist_safepilot`, `D:\pyi_dist` a `D:\pyi_dist5`, `D:\rust` | Versiones del 7 al 20/10 (incluida la variante Rust) y la cadena de herramientas de Rust. |
| `D:\entrega_6_5\SafePilot Files\` (1,6 GB; 18 logs y 12 carpetas BOW/BRIDGE) y `D:\transitos\` (5 logs de 26 a 592 MB) | Datos de entrada grandes. Solo se copiaron 2 logs de muestra. |
| `D:\ClaudeTemp\SafePilot-doc\` (348 MB) | Archivos de trabajo del manual: copia del entorno 6.5 (`runtime65`) y CSV de prueba. |
| `%LOCALAPPDATA%\SafePilotLogCSV` y `%LOCALAPPDATA%\SafePilotLogVisualizer` | Cachés e índices del usuario. |

## Archivos solo en la copia local (>100 MB)

- `ENTREGABLE\SafePilot_6.13_Instalador.exe` (1,6 GB). GitHub no lo acepta. Es la única pieza de la 6.13 y lleva el mosaico satelital, así que se conservó, aunque este proyecto pasa del presupuesto orientativo de 1,5 GB.

## Estado y pendientes

- La 6.13 está instalada y en uso en el equipo FABLAB (10/12/2026).
- Pendientes heredados del dossier de la 6.5; **no verificados en la 6.13**:
  - en la 6.5, el botón «Satélite» estaba deshabilitado; la 6.13 trae `satelite_local.py`;
  - el diagnóstico decía «Pruebas suavizado: HAY FALLOS»;
  - el título dice «6.0»;
  - «Todas» tarda unos 5 minutos con 458 buques;
  - hay un desfase de unos 13 m en las esclusas;
  - el `.exe` no está firmado.
- No hay fuente editable de la 6.5 ni de la 6.13. Para cambios, partir de la 6.1 (ver `REPLICAR_CON_CLAUDE.md`).
- El manual no cubre la 6.13. Falta actualizarlo y decidir el pie de portada: equipo o división.
