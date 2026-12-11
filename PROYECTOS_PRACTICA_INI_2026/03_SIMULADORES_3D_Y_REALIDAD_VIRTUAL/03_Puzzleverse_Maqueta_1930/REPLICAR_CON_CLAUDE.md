# Replicar o continuar Puzzleverse 1930 con Claude Code

## Contexto mínimo
Rompecabezas 3D de la Maqueta topográfica 1930 (30 piezas `piece_c<columna>_r<fila>`, 3 columnas × 10 filas). Las
piezas salen del 3MF de Bambu Studio que se usó para imprimir la maqueta. El juego es una página web: `web\index.html`
con three.js r147 y las piezas en `pv-1..3.txt`, en base64. Se empaqueta en un HTML único sin conexión.

El video del armado se grabó automáticamente con Chrome controlado por CDP y se montó con ffmpeg.

## Requisitos del equipo
- **Python 3.12:** con `py` y NumPy para `build_puzzle.py`. Para `finalize.py` del video hacen falta además Pillow y
  NumPy.
- **Node.js:** en este PC, 26.4. Los scripts usan `fetch` y `WebSocket` globales, sin Playwright.
- **Google Chrome:** las pruebas y la grabación usan `C:/Program Files/Google/Chrome/Application/chrome.exe`.
- **ffmpeg:** no hay ffmpeg del sistema. Se usa el binario de imageio_ffmpeg (trae libx264 y h264_nvenc):
  `C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe`.
- **Rutas fijas en los scripts del video:** `record.mjs` y `finalize.py` tienen escritas `D:/1930/_video_tmp`,
  `file:///D:/1930/PUZZLEVERSE_1930_OFFLINE.html`, Chrome y ffmpeg. Cámbialas si el equipo es otro.
- **Espacio:** la grabación ocupa unos 4 GB en segmentos MJPEG. C: tiene poco espacio, así que todo lo pesado va en D:.
- **GPU:** Chrome con `--headless=new --use-angle=d3d11 --ignore-gpu-blocklist` usa la Quadro RTX 4000 (60 fps). Sin
  esas opciones, el renderizado cae a software y va lento.

## Pasos para reconstruir, ejecutar y probar
Desde `FUENTE\PUZZLEVERSE_WEB`:
```powershell
# 1. 3MF → paquete de piezas (web\pv-*.txt, inventario.json, solucion_ensamblaje.json)
py -I tools/build_puzzle.py "<esta carpeta>\DATOS\MAQUETA_1930_ENSAMBLADA_FINAL.3mf" web

# 2. Pruebas automáticas (servidor solo en 127.0.0.1)
node tests/serve.mjs web 8765
node tests/e2e.mjs "C:/Program Files/Google/Chrome/Application/chrome.exe" http://127.0.0.1:8765/ tests/resultados

# 3. HTML único sin conexión
node tools/build_offline.mjs . "D:/1930/PUZZLEVERSE_1930_OFFLINE.html"

# 4. Video (opcional; tarda unos 10 min en tiempo real y ocupa unos 4 GB temporales)
cd tools/video
node record.mjs                                    # graba los segmentos y registro.json en D:/1930/_video_tmp
py finalize.py "D:/1930/PUZZLEVERSE_1930_VIDEO.mp4"   # sonidos, fondos de iPad y teléfono y unión → MP4
```
Ejecuta `serve.mjs` en otra ventana o en segundo plano mientras corre `e2e.mjs`. Al terminar el video, la carpeta
`_video_tmp` se puede borrar.

## Prompt sugerido
```
Trabaja en «Puzzleverse 1930», el rompecabezas 3D de la Maqueta 1930. La copia está en <ruta de esta carpeta>; lee
README.md, REPLICAR_CON_CLAUDE.md y MANUAL\LEEME.md. El juego es FUENTE\PUZZLEVERSE_WEB\web\index.html (three.js r147)
y se empaqueta con «node tools/build_offline.mjs . <salida.html>». Antes de cambiar algo, ejecuta la prueba
e2e (tests\serve.mjs + tests\e2e.mjs) y confirma 34/34. Mantén el HTML único sin conexión y los controles táctiles.
Si hay que rehacer el video, usa tools\video\record.mjs y finalize.py (ajusta sus rutas fijas) y deja los temporales
en D:. Respóndeme en español.
Lo que quiero: <describir aquí>.
```

## Decisiones de diseño
- **Piezas fieles al 3MF:** se dibujan con la malla original de cada pieza (1 200 224 triángulos en total). Se
  cuantizan a 16 bits, con un error máximo de 0,0027 mm. El tablero usa el contorno exacto de la base de cada pieza.
- **Verificación del ensamblaje:** se revisan las 47 uniones entre vecinas, con una tolerancia menor de 0,05 mm.
  `piece_c2_r4` y `piece_c3_r4` estaban desplazadas y se registraron contra sus vecinas. Si una unión no se puede
  verificar, el proceso se detiene en vez de suponer una solución.
- **El 3MF debe cumplir:** piezas como objetos separados, ya colocadas en su posición de montaje, sin rotaciones y con
  nombres `piece_c<col>_r<fila>`.
- **Encaje:** 5 cm y 20° de tolerancia, o 3 cm y 12° en el modo experto. La colisión en la mesa usa cajas
  envolventes. El progreso se guarda en el navegador de cada dispositivo.
- **API de pruebas:** el juego expone `window.puzzleverse` (`state`, `ids()`, `piece(id)`, `screenPos(id, lift)`,
  `worldToScreen(x, z)`, `planeAt(x, y)` y `pickAt(x, y)`), que usan las pruebas y la grabación.
- **Video:**
  - **Captura en tiempo real:** `Page.startScreencast` (JPEG q92, `metadata.timestamp` en segundos epoch). La salida es
    de 30 fps constantes: en cada hueco se duplica el último cuadro.
  - **Sonidos:** se interceptan los osciladores WebAudio del juego y se vuelven a sintetizar en Python.
  - **Capa de presentación en la página (`window.__vc`):** cursor simulado, anillos de clic, dedos, subtítulos, teclas
    y resaltado.

## Lecciones aprendidas y errores a evitar
- **Fin del toque en CDP:** `Input.dispatchTouchEvent` con `touchEnd` levanta los puntos que se le pasan. Para soltar
  el segundo dedo hay que pasar ese dedo; si se pasa el primero, se suelta el equivocado.
- **Clic táctil:** `synthesizeTapGesture` no dispara el clic. Un `touchStart` + `touchEnd` directo sí lo hace.
- **Desplazamiento en el teléfono:** `synthesizeScrollGesture` no desplazaba la página emulada. Se usó un deslizamiento
  propio dentro de la página.
- **Formato del MP4:** queda marcado como yuvj420p (rango completo, porque viene de MJPEG). Se reproduce bien en
  reproductores que respetan la marca; no se recodificó.
- **Revisión de cuadros:** revisa cuadros concretos además de las hojas de control. Una hoja de miniaturas hizo creer
  que faltaba la introducción.

## Cómo verificar que quedó bien
1. **Paquete de piezas:** `build_puzzle.py` termina sin errores y confirma que las 47 uniones coinciden.
2. **Pruebas:** `e2e.mjs` da 34/34 y deja capturas en `tests\resultados\`.
3. **HTML sin conexión:** abre con doble clic y desconectado de la red, carga las 30 piezas y permite completar una
   partida.
4. **Video:** dura unos 9:49 y está en 1920×1080 a 30 fps, con audio AAC. Coloca las 30 piezas y muestra los segmentos
   de iPad y teléfono.
