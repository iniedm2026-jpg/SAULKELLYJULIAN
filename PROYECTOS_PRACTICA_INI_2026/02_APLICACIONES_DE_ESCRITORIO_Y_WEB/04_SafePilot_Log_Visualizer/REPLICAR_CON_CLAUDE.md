# Replicar o continuar SafePilot Log Visualizer con Claude Code

## Contexto mínimo

SafePilot Log Visualizer convierte los logs de la PPU SafePilot (NMEA/AIS por `#NetMsg`, `#OwnVes`, MQTT…) en 4 CSV, una bitácora traducida y un mapa del Canal con reproducción y vídeo. La versión entregada es la **6.13** (solo el instalador). La fuente editable disponible es la **6.1** (`FUENTE\FUENTE_6.1_LineaOptima`). Entre una y otra faltan:

- los módulos de reconstrucción en esclusas de la 6.5: `navegacion_visual`, `transito_esclusa`, `orientacion_visual` y `compuertas_visuales`;
- los de la 6.13: fotos y esquema de buques, fusión de fuentes y satélite local.

## Requisitos del equipo

- Windows 10 u 11 x64 y Python 3.12 x64 (`py`).
- Paquetes de `requirements.lock.txt`: PySide6-Essentials 6.11.2, Pillow 12.3.0, imageio-ffmpeg 0.6.0, orjson 3.13.0, msgpack 1.2.3, numpy 2.5.3, psutil 7.2.2 y PyInstaller 6.22.3.
- En el equipo FABLAB, `pip` puede fallar por el proxy (TLS); comprobarlo antes.
- **Compile desde una ruta sin acentos:** con caracteres no ASCII en la ruta, PyInstaller genera un `.exe` roto sin avisar.
- C: está casi lleno: trabaje y compile en D:, con `TEMP` y `TMP` en D:.
- Para el manual: Python con Pillow y Microsoft Edge (HTML a PDF sin cabeza).

## Pasos para reconstruir, ejecutar y probar

1. Copie `FUENTE\FUENTE_6.1_LineaOptima` a una ruta sin acentos, por ejemplo `D:\SafePilot_trabajo`.
2. Cree un venv e instale `requirements.lock.txt`. Ejecute con `py main.py`.
3. Pruebas:
   ```powershell
   py tests\test_robustez.py; py tests\test_fast5.py; py tests\test_replay5.py; py tests\test_concordance5.py; py tests\test_video5.py
   py -m mapview.pruebas_orientacion; py -m mapview.pruebas_suavizado; py pruebas_aceptacion.py
   ```
4. Compile: `py -m PyInstaller --noconfirm build.spec`. El resultado queda en `dist\SafePilot_Log_Visualizer\`; distribuya la carpeta completa.
5. Recuperar la lógica de la 6.5 o la 6.13. Los módulos están compilados dentro del `.exe` (PYZ de PyInstaller):
   - `DOCUMENTACION\manual_v6.5\herramientas_capturas\extraer_pyz.py` los extrae (`py -3 -I extraer_pyz.py <exe> <carpeta>`), y los textos y la estructura se leen con `marshal` y `dis`;
   - es bytecode, no código fuente. Para rehacer un módulo, compare con el manifiesto (`DOCUMENTACION\version_6.13\MANIFIESTO_FUENTES.txt`) y con los docstrings;
   - el ejecutable instalado está en `%LOCALAPPDATA%\Programs\SafePilot\`.
6. Instalador: la 6.13 usó Inno Setup. **No hay `.iss` en el equipo**: habría que escribirlo (instalación por usuario en `%LOCALAPPDATA%\Programs\SafePilot`, sin elevación).
7. Datos de prueba: `DATOS\logs_ejemplo\` (NICE, de 1 minuto, y ARCOLA, de 2 h 32 min).

## Prompt sugerido

```text
Trabajas en «SafePilot Log Visualizer» (Python 3.12 + PySide6), app de la ACP que convierte logs de la PPU SafePilot
en CSV, bitácora, mapa del Canal con reproducción y vídeo MP4. Carpeta: <RUTA> (copia de PROYECTOS_PRACTICA_INI_2026\
02_APLICACIONES_DE_ESCRITORIO_Y_WEB\04_SafePilot_Log_Visualizer). Lee README.md, REPLICAR_CON_CLAUDE.md,
DOCUMENTACION\Dossier_tecnico_SafePilot_6.5_2026-12-03.md y FUENTE\LEEME_6.1_LineaOptima.md.
Importante: la versión en uso es la 6.13 (solo instalador); la fuente editable es la 6.1. Antes de cambiar nada,
dime qué funciones de la 6.5/6.13 faltan en la 6.1 para esa tarea. Trabaja en una ruta sin acentos en D:, no toques
los CSV ni los datos (el suavizado y la orientación solo cambian el dibujo) y prueba con DATOS\logs_ejemplo.
Tarea: <DESCRIBE AQUÍ EL CAMBIO>.
```

## Decisiones de diseño y lecciones aprendidas

Tomadas del dossier, del manual y de los LEEME de cada entrega.

- **Los datos nunca se alteran.**
  - El suavizado (mediana más ajuste local, con un tope de 12 m), la línea óptima (λ = 5), la orientación del casco y la reconstrucción en esclusas solo cambian el dibujo.
  - Los CSV conservan lo registrado.
  - Navegación y AIS van en tablas separadas, porque el AIS no trae HDOP, PDOP ni RMS.
- **Asociación por tiempo.** `$HEHDT` llega antes que `$GPGGA`, así que cada sentencia se asocia al GGA más cercano dentro de una ventana de 1,5 s.
- **Orientación del casco.**
  - Prioridad: Heading, luego COG, luego bearing.
  - Corrección de montaje: rumbo registrado − `headingOffset`.
  - Un rumbo ESG girado un cuarto de vuelta se detecta por buque (TALOS).
- **Rendimiento.**
  - El análisis corre en procesos aparte, con índices SQLite y MessagePack en `%LOCALAPPDATA%\SafePilotLogCSV\ram-v3`.
  - Hay caché del fotograma y simplificación por píxel.
  - La memoria tiene un tope configurable (Automático, o de 2 a 10 GB).
- **Mapas.**
  - El mapa vectorial OSM se incluye como MBTiles (zoom 9-15).
  - El mosaico satelital es una imagen Esri **editada** (se quitaron los barcos): solo uso interno, no es un levantamiento.
- **Lecciones.**
  - Sin acentos en la ruta de compilación.
  - El título de la ventana quedó en «6.0»: actualice `setApplicationVersion` y `version.json` juntos.
  - Ninguna compilación 6.1 se vio en pantalla real; las capturas automáticas sin fuentes muestran cuadros en lugar de letras.
  - Las sesiones de Claude Code se borran a los 30 días: deje siempre un `LEEME`, un `MANIFIESTO` y la fuente junto a cada entrega. Por eso no existe la fuente de la 6.5 y la 6.13.
- **Para documentar sin abrir ventanas:** extraer los módulos del `.exe`, ejecutarlos con su `_internal` y capturar cada control con `grab()` de Qt. Así se hizo en `herramientas_capturas`.

## Cómo verificar que quedó bien

- Las pruebas del paso 3 pasan.
- Procesar `DATOS\logs_ejemplo\2026-10-16 05-34 (ARCOLA) 2h32m.log` da unos 458 buques, 9 217 filas de navegación, 52 424 AIS y 173 482 de bitácora, en unos 19 s la primera vez, según el manual de la 6.5.
- La exportación produce 4 CSV de 54, 23, 15 y 42 columnas.
- El MP4 se genera y la cancelación no deja archivos.
- El ejecutable compilado arranca fuera de la carpeta de trabajo, por ejemplo copiado a otra PC.
