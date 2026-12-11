# Bóveda de planos (Saúl): manual y videos

## Qué es
Material de presentación del proyecto **Bóveda de planos** de Saúl Barria. El proyecto tuvo dos partes:
- Se ordenó el catálogo de la bóveda (255,852 planos) con el índice de series madre. 74,879 planos quedaron ligados a su
  edificio o lugar (1,195 lugares).
- Se hizo una demostración, «Búsqueda de planos», en un mapa de ArcGIS: se pulsa un edificio, se filtra por disciplina
  y se descarga el plano. El caso de prueba fue el edificio 721 de Corozal Oeste, plano 2077-405.

Esta carpeta reúne:
- **Manual de la Bóveda de planos v1.0** (PDF, 33 págs.).
- **Video Bóveda de planos.mp4** (6:28, 1080p, con voz), en cinco partes:
  1. portada;
  2. «Cómo se ordenó el catálogo», con tarjetas animadas sin voz;
  3. la grabación de la demostración, con su narración original y subtítulos;
  4. el acceso desde el Portal Interno, también con narración y subtítulos;
  5. cierre.
- **Guía visual Búsqueda de planos.mp4** (3:43, 1080p, sin voz): 20 pantallas con números verdes y una leyenda de
  para qué sirve cada parte. Está pensada para pausarla en Canva mientras se explica.
- La **diapositiva** «Bóveda de planos» en PPTX. Su contenido se pegó en la página 11 de la copia de Canva del equipo.

## Autores y fechas
- Proyecto, capturas, grabaciones narradas y manual: **Saúl Barria**. Según dijo el usuario en la sesión, el manual se
  hizo enviando las fotos y el video a ChatGPT; **no se hizo con Claude**. Se incluye porque es el manual del entregable.
- Videos y diapositiva: los generó Claude Code el **10/12/2026**, a partir del material de Saúl.

## Versión incluida
- Manual: `Manual_Boveda_de_Planos_v1.0.pdf`, del 10/12/2026.
- Videos: los del 10/12/2026. El de la Bóveda se generó a las 14:22 y la guía a las 15:23.
- Ruta original de los entregables: `C:\Users\FABLAB\Downloads\Presentación viernes\BOVEDA DE PLANOS\`.
- Ruta original de los generadores: `D:\ClaudeTemp\PresentacionViernes\boveda\`.

## Estructura de la carpeta
```text
MANUAL/Manual_Boveda_de_Planos_v1.0.pdf
ENTREGABLE/
  Video Bóveda de planos.mp4
  Guía visual Búsqueda de planos.mp4
  diapositiva_canva/boveda_contenido.pptx   solo el contenido (lo que se pegó en la pág. 11 de Canva)
  diapositiva_canva/boveda_completa.pptx    la diapositiva completa, para revisar el aspecto
FUENTE/
  video.py          video narrado: tarjetas animadas + grabaciones V1/V2 con subtítulos (OpenCV, Pillow, ffmpeg)
  guia/guia.py      guía visual sin voz (reutiliza la cabecera de video.py)
  guia/grid.py      recorte con cuadrícula para ubicar coordenadas en capturas o fotogramas
  analiza_v1.py     ubica cada captura dentro de la grabación V1 (template matching) → v1_match.json
  analiza_v2.py     clasifica los tramos de la grabación V2 (SharePoint / GIS)
  calibra.py        posición y recorte de cada captura en los fotogramas → calibra.json
  calibra.json, v1_match.json   datos de calibración que usa video.py
  diapositiva.py    genera los dos PPTX de la diapositiva (usa la cabecera de generar_ppt.py del proyecto 02)
  cv.mjs            pasos por CDP sobre la pestaña de Canva (clic, teclas, Ctrl+A/C/V, subir archivos, capturas)
DOCUMENTACION/
  render.log                     duración de cada parte del video (total 387,9 s)
  revision_video/, revision_guia/   fotogramas de control y hojas de contacto del resultado final
  vista_diapositiva_boveda.png   exportación de la diapositiva completa
DATOS/FOTOS Y VIDEO/BOVEDA DE PLANOS.zip   material original de Saúl: 18 capturas y 2 grabaciones narradas (277 MB)
```

## Cómo abrir o usar
- Los videos se abren con cualquier reproductor y se pueden subir a Canva.
- El manual es un PDF.
- Para pegar la diapositiva en otro diseño de Canva, importe `boveda_contenido.pptx` y copie la página.

## Manual
`MANUAL/Manual_Boveda_de_Planos_v1.0.pdf`

## Tecnologías y librerías
- Python 3.12:
  - OpenCV 4.11 y NumPy 1.26: fotogramas, template matching y tapado de zonas;
  - Pillow 12: tarjetas, textos, subtítulos y números;
  - python-pptx 1.0.2: la diapositiva.
- ffmpeg 7.1 del paquete `imageio_ffmpeg` 0.6.0:
  - lee las grabaciones;
  - detecta silencios con `silencedetect`;
  - codifica en H.264 + AAC con `loudnorm`.
- Node.js con CDP para Canva (`cv.mjs`).
- Fuente Arial (`C:\Windows\Fonts`) y el logo de la ACP del OBS Manager de Kelly. El logo está copiado en
  `02_Presentacion_Practica_INI_2026/DATOS/logos/`.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\ClaudeTemp\PresentacionViernes\boveda\hh\` | Capturas y piloto (`piloto.exe/.cs`) del video del dashboard de horas hombre, que se interrumpió (no es de este proyecto) |
| `…\boveda\frames\`, `video\audio.f32` (143 MB), `video\qa\`, `guia\qa\`, `guia\grid\`, `canva\`, `qa\`, `pdf\` (páginas del manual en PNG y su texto), `hoja_*.jpg`, `c12_bajo.png`, `c17_bajo.png` | Temporales: fotogramas, audio intermedio y capturas de control |
| `…\boveda\zip\` (301 MB) | Es el zip de `DATOS` ya descomprimido |
| `…\boveda\video\boveda_de_planos.mp4`, `guia\guia_busqueda_de_planos.mp4` | Idénticos a los de `ENTREGABLE` (los que están en Descargas con el nombre final) |

## Archivos solo en la copia local (>100 MB)
- `DATOS/FOTOS Y VIDEO/BOVEDA DE PLANOS.zip` (277 MB). Original: `C:\Users\FABLAB\Downloads\Presentación viernes\BOVEDA DE PLANOS\FOTOS Y VIDEO\`.

## Estado y pendientes
- Terminado el 10/12/2026.
- Opcional: las tarjetas del catálogo del video no tienen voz, porque no hay voces en español instaladas. Se pueden
  narrar en vivo o agregar música en Canva.
- En la guía visual, tres explicaciones se escribieron según cómo suelen funcionar esos menús de ArcGIS, porque las
  grabaciones no muestran su uso: «Related data», «Set filter» y «Statistics». **Hay que revisarlas.**
- En Canva quedó un diseño auxiliar «boveda_contenido.pptx», que solo se usó para copiar la página. Se puede borrar.
- Siguiente paso del proyecto de Saúl, según el manual y la diapositiva: incorporar la búsqueda al visor
  Infraestructura de la ACP.
