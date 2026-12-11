# Puzzleverse 1930: rompecabezas 3D de la Maqueta 1930

## Qué es
**PUZZLEVERSE 3D AR, versión web** es un juego de ensamblaje 3D de la **Maqueta topográfica 1930** del área del Canal,
de 30 piezas. Se generó a partir del archivo de impresión `MAQUETA_1930_ENSAMBLADA_FINAL.3mf` de Bambu Studio, con
los colores de terreno, curvas de nivel y agua que se pintan por triángulo.

- **Versión sin conexión:** un solo archivo HTML de 15 MB, con three.js r147 y las 30 piezas, que funciona en Chrome,
  Edge o Safari, sin internet ni servidor.
- **Modos de juego:** construcción libre, construcción guiada, contrarreloj y desafío experto.
- **Más funciones:** galería 3D con vista de explosión, rayos X y animación de construcción; pistas en 5 niveles;
  deshacer y rehacer; récords y logros; guardado automático.
- **Controles:** táctiles para iPad y teléfono, y de ratón y teclado para PC.

El proyecto incluye además un **video de 9:49** (1080p a 30 fps, subtítulos en español, sonidos del juego). Muestra el
armado completo de la maqueta y todas las funciones del HTML, también en iPad vertical y en teléfono.

## Autores y fechas
- **Maquetas 1906 y 1930:** Saúl Barría, según la presentación final de la práctica.
- **Juego web:** creado el 8 y 9/10/2026. Las pruebas son del 08/10 y el HTML sin conexión, del 09/10. La sesión en
  que se hizo no está en este PC y no consta quién lo pidió.
- **Video:** hecho el 10/12/2026 con Claude Code, en la sesión `C--Users-FABLAB` `d5e0fa55…`, que siguió abierta
  hasta el 11/12.

## Versión incluida
- **Juego:** `PUZZLEVERSE_1930_OFFLINE.html` del 09/10/2026. Es la única versión que existe; la versión en línea fue
  un enlace de claude.ai. Ruta original: `D:\1930\`.
- **Video:** `PUZZLEVERSE_1930_VIDEO.mp4` del 10/12/2026, en `D:\1930\`.

## Estructura de la carpeta
```
ENTREGABLE\
  PUZZLEVERSE_1930_OFFLINE.html   juego completo sin conexión
  PUZZLEVERSE_1930_VIDEO.mp4      video del armado y de todas las funciones (9:49)
MANUAL\
  LEEME.md                        manual de usuario y manual técnico (copia de FUENTE\PUZZLEVERSE_WEB\docs\LEEME.md)
FUENTE\
  PUZZLEVERSE_WEB\
    tools\        load3mf.py, paint.py, build_puzzle.py (3MF → paquete de piezas), build_offline.mjs (HTML único),
                  video\ (record.mjs, finalize.py y cdp.mjs: grabación y montaje del video)
    web\          index.html del juego, pv-1..3.txt (piezas en base64), inventario.json, solucion_ensamblaje.json
    tests\        serve.mjs, e2e.mjs y resultados con capturas (en línea y sin conexión)
    vendor\       three.min.js r147 y OrbitControls.js
    docs\LEEME.md
DATOS\
  MAQUETA_1930_ENSAMBLADA_FINAL.3mf   archivo de entrada (Bambu Studio, 30 piezas ensambladas)
```

## Cómo abrir o usar
- **Jugar en una computadora:** doble clic en `ENTREGABLE\PUZZLEVERSE_1930_OFFLINE.html`, que se abre en Chrome, Edge
  o Safari.
- **Jugar en un iPad:** la vista previa de la app Archivos no ejecuta el juego. Hay que abrirlo con una app que permita
  JavaScript en archivos locales.
- **Controles en la PC:**
  - arrastrar: mover piezas o la cámara; rueda: zoom;
  - Q y E: girar 15° (con Mayús, 90°); R: girar 90°;
  - Ctrl+Z y Ctrl+Y: deshacer y rehacer;
  - H: pista; F: centrar la pieza; 1 a 4: vistas; Esc: pausa.
- **Controles en el iPad:** un dedo arrastra la pieza; un segundo dedo la gira; dos dedos sobre la mesa hacen zoom y
  desplazan la vista.
- **Video:** se reproduce con cualquier reproductor de MP4. Está pensado para pausarlo en una presentación.

## Manual
`MANUAL\LEEME.md`, con tres partes: manual de usuario, manual técnico y registro de pruebas.

## Tecnologías y librerías
- **Juego:** three.js r147 con OrbitControls, en HTML y JavaScript, sin dependencias en tiempo de ejecución.
- **Procesamiento del 3MF:** Python 3.12 con NumPy. Lee las mallas del 3MF, decodifica la pintura por triángulo de
  Bambu Studio, verifica las 47 uniones entre piezas y cuantiza a 16 bits.
- **HTML único y pruebas:** Node.js; las pruebas usan Chrome sin ventana por CDP, con eventos de ratón y táctiles.
- **Video:** Chrome sin ventana con GPU (`--use-angle=d3d11`) y `Page.startScreencast`. Lo monta ffmpeg (el de
  imageio_ffmpeg) con Python, NumPy y Pillow; los sonidos del juego se sintetizan a partir de eventos registrados.

## Archivos no incluidos
| Original | Motivo |
|---|---|
| `D:\1930\_video_tmp\` (unos 4 GB) | Temporales del video: segmentos MJPEG, audio, fondos, hojas de control y `registro.json`. `s1_main.mkv` pesa 3,8 GB, más de 2 GB. |
| `D:\1930\1930.rar` (78 MB), `1930F.zip` (80 MB) y `MAQUETA 1930 READY FINAL (1).zip` (60 MB) | Material de la maqueta para impresión: STL de las 30 piezas, STL completo, 3MF de 1906, prompt y reporte de validación. Es otro proyecto (maquetas para impresión 3D); de aquí solo se copió el 3MF que usa el juego. |
| `MAQUETA_1930_UNIFICADA.usdz` | El manual lo menciona para la realidad aumentada, pero no está en `D:\1930`, `D:\1906` ni en Descargas. |

## Archivos solo en la copia local (>100 MB)
- `ENTREGABLE\PUZZLEVERSE_1930_VIDEO.mp4` (153 MB)

## Estado y pendientes
- **Pruebas:** la prueba automática de extremo a extremo pasó 34/34 (08/10/2026, Chrome de escritorio con emulación
  táctil).
- **Pendiente de comprobar:** el rendimiento y los gestos en un iPad físico, guardar la foto en Fotos desde Safari y el
  tema oscuro.
- **Fuera del alcance:**
  - armar dentro de la realidad aumentada (necesita una app nativa con Unity y ARKit en Mac);
  - multijugador;
  - un editor de ensamblaje para archivos 3MF sin posiciones de montaje.
