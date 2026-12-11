# Replicar o continuar con Claude: Bóveda de planos (manual y videos)

## Contexto mínimo
Saúl Barria hizo el proyecto Bóveda de planos: ordenó el catálogo y armó la «Búsqueda de planos» en un mapa. Entregó un
manual en PDF y un zip con 18 capturas y 2 grabaciones narradas:
- **V1**: la demostración de la búsqueda;
- **V2**: el acceso desde el Portal Interno hasta el visor GIS.

El 10/12/2026 Claude generó, con ese material:
1. un **video explicativo** narrado (`video.py`);
2. una **guía visual sin voz** con números (`guia/guia.py`);
3. la **diapositiva** de la página 11 de la copia de Canva del equipo (`diapositiva.py` + `cv.mjs`).

## Requisitos del equipo
- Windows 10 y **Python 3.12 con `py`**. Ya instalados: opencv-python 4.11, numpy 1.26, Pillow 12, python-pptx 1.0.2 e
  imageio_ffmpeg 0.6.0. **pip está bloqueado** por el proxy.
- **ffmpeg**: el binario que trae imageio_ffmpeg,
  `C:/Users/FABLAB/AppData/Local/Programs/Python/Python312/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe`
  (constante `FF` en cada script).
- Fuentes Arial en `C:/Windows/Fonts`.
- Logo de la ACP: `CP_hor_800px (1).png`, en `02_Presentacion_Practica_INI_2026/DATOS/logos/`. `video.py` lo busca en
  `ASSETS` (la carpeta del OBS Manager de Kelly).
- Espacio: el render escribe un audio intermedio de unos 150 MB. Trabajar en `D:\ClaudeTemp\...`, porque C: está casi
  lleno.
- No hay voces de texto a voz en español instaladas. Las tarjetas animadas van sin voz.
- Para Canva: la copia del perfil de Edge con depuración en el puerto 9222 (ver el proyecto 02) y Node.js.

## Pasos para reconstruir
1. Copie `FUENTE/*` a `D:\ClaudeTemp\PresentacionViernes\boveda\`. Los scripts usan
   `B = D:/ClaudeTemp/PresentacionViernes/boveda`.
2. Descomprima `DATOS/FOTOS Y VIDEO/BOVEDA DE PLANOS.zip` en `D:\ClaudeTemp\PresentacionViernes\boveda\zip\`. Debe
   quedar `zip\BOVEDA DE PLANOS\Screenshot 2026-12-10 *.png` y los dos `.mp4`.
3. Ajuste `ASSETS` en `video.py` si el logo no está en la ruta original.
4. Si cambian las grabaciones, recalibre. Si no, use `calibra.json` y `v1_match.json` tal como están:
   ```powershell
   cd D:\ClaudeTemp\PresentacionViernes\boveda
   py -I analiza_v1.py      # → v1_match.json (qué captura se ve en cada medio segundo de V1)
   py -I calibra.py         # → calibra.json (posición y recorte de cada captura en los fotogramas)
   py -I analiza_v2.py      # informe en consola de los tramos de V2
   ```
5. Genere fotogramas de control y luego el video:
   ```powershell
   py -I video.py muestras                                   # PNG de control en video\qa
   py -I video.py video D:\ClaudeTemp\PresentacionViernes\boveda\video\boveda_de_planos.mp4
   cd guia
   py -I guia.py muestras                                    # PNG de control en guia\qa
   py -I guia.py video D:\ClaudeTemp\PresentacionViernes\boveda\guia\guia_busqueda_de_planos.mp4
   ```
6. Genere la diapositiva. Requiere `D:\ClaudeTemp\PresentacionViernes\generar_ppt.py` del proyecto 02, porque ejecuta su
   cabecera, y las rutas de imágenes de ese script:
   ```powershell
   py -I diapositiva.py salida\boveda_completa.pptx salida\boveda_contenido.pptx
   ```
7. Para pasar la diapositiva a Canva:
   1. Importe `boveda_contenido.pptx` como diseño auxiliar con `canva.mjs importar` del proyecto 02.
   2. En ese diseño, ejecute `TAB=<id del auxiliar> CMDS=1 node cv.mjs "tecla:Ctrl+A" "tecla:Ctrl+C"`.
   3. Vaya a la página destino del diseño del equipo y ejecute `TAB=DAHdWgyY2AA CMDS=1 node cv.mjs "tecla:Ctrl+V"`.

   Con `commands` copy y paste, se pega respetando las posiciones.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta. Son el manual y los dos videos (video narrado y guía visual sin
voz) de la Bóveda de planos de Saúl, generados con video.py y guia/guia.py a partir del zip de DATOS.
Copia FUENTE a D:\ClaudeTemp\PresentacionViernes\boveda y descomprime el zip en boveda\zip (sin borrar nada existente).
Lo que necesito ahora es: <p. ej., corregir la explicación de «Statistics» en la guía visual y volver a generarla>.
Antes del render completo, genera las muestras (modo «muestras») y revísalas. No muestres la barra de tareas, las
direcciones internas ni el nombre de la cuenta. Usa el ffmpeg de imageio_ffmpeg. Responde en español y dame la ruta
exacta del MP4 al terminar.
```

## Decisiones de diseño y lecciones aprendidas
- **Narración original.** Se usó la voz de Saúl de las grabaciones, porque no hay voces en español para TTS. Se quitaron
  las pausas largas con `silencedetect` (−38 dB, 0,8 s; se cortan los silencios de más de 1,4 s y se dejan 0,4 s por
  lado). Se igualó el volumen de V2 y se aplicó `loudnorm` (−16 LUFS).
- **Privacidad.** No se muestran:
  - la barra de tareas;
  - las direcciones internas;
  - el explorador de archivos;
  - el nombre de la cuenta en la barra de SharePoint (en `v2_visual` se tapa al detectar el color de la barra);
  - las fotos de perfil sobre el mapa (`AVATARES` en `guia.py`).

  También se cortó el final de V1, que era una página con error; V2 muestra ese recorrido completo.
- **Calibración.** Las capturas PNG se ubican en los fotogramas con `matchTemplate`. Así los números de la guía caen
  exactamente sobre la interfaz.
- **Subtítulos.** Describen lo que se ve en pantalla y salen con fundido al cambiar. Conviene ver el video una vez
  antes de presentarlo.
- **Formato.** 1920 × 1080 a 30 fps, H.264 (crf 20, bt709, yuv420p) + AAC a 160 kbps, con `+faststart` para Canva.
  Cada cambio de escena lleva un fundido de 10 fotogramas y una barra de progreso.
- **Cifras.** Las del catálogo (255,852 / 74,879 / 1,195) salen del manual. No las cambie sin fuente.
- **Lo que no se verificó.** Tres leyendas de la guía («Related data», «Set filter», «Statistics») se escribieron sin
  verlas usadas en las grabaciones. Hay que confirmarlas con Saúl.
- **Canva.** Verifique el número de página («N de 44») después de cada clic. En esa pestaña, las coordenadas de la
  captura son coordenadas CSS.

## Cómo verificar que quedó bien
1. `video.py video` imprime la duración de cada parte (como `DOCUMENTACION/render.log`, total ~388 s) y termina con
   «listo … 68.7 MB».
2. `guia.py video` termina con «listo …» (~17 MB, 3:43).
3. Revise fotogramas de cada parte (`muestras` o capturas a distintos segundos con ffmpeg):
   - subtítulos legibles;
   - números sobre el elemento correcto;
   - sin la cuenta, sin direcciones internas y sin barra de tareas;
   - audio sin silencios largos.
4. Compare con las hojas de contacto de `DOCUMENTACION/revision_video` y `revision_guia`.
