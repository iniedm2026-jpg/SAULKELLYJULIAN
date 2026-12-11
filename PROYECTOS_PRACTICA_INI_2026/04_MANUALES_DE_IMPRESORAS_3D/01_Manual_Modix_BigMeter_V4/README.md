# Manual interactivo Modix BIG-Meter V4

## Qué es
Manual de operación y mantenimiento de la impresora 3D de gran formato **Modix BIG-Meter V4** del laboratorio (sistema IDEX con cabezales Griffin, Duet 2 WiFi + Duex 5, RepRapFirmware 3.5.3), hecho para la División de Ingeniería de la ACP. Incluye:

- **Manual web interactivo**, que funciona sin conexión: 35 capítulos (401 secciones), 30 guías paso a paso, 28 árboles de diagnóstico, 47 comandos G-code, visor de componentes, calendario de mantenimiento, bitácora, buscador, asistente local y descarga de 36 macros oficiales de Modix.
- **Guía resumida en PDF** (41 páginas, carta), con un QR al manual publicado solo en la portada.
- **Versión editable** en DOCX e imprimibles: calendario, checklist y bitácora.

## Autores y fechas
- Se hizo con Claude Code. El boceto es del 01/12/2026, el manual de mantenimiento en PDF del 02/12/2026 y el manual interactivo v1.0 del 03 y 04/12/2026.
- Según la «repartición de archivos» de la presentación final, los manuales de las impresoras son un trabajo conjunto de **Julián Fumarola, Saúl Barría y Kelly Reyes**. No se pudo confirmar quién hizo cada parte.
- El sitio web se publicó desde la cuenta de GitHub `sbarria1209-droid`.

## Versión incluida
- **v1.0, último cambio el 04/12/2026 a las 11:12**: el QR del PDF quedó solo en la portada; en las demás páginas hay un enlace de texto en el pie.
- Original en este PC: `D:\ClaudeTemp\Modix-BigMeter-V4\MODIX_BIGMETER_V4_MANUAL\`. Es idéntico al contenido de `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip`.
- Versión publicada: https://sbarria1209-droid.github.io/MODIX_BIGMETER_V4_MANUAL/Manual-Modix-BigMeter-V4.html

## Estructura de la carpeta
```
MANUAL\MODIX_BIGMETER_V4_MANUAL\       paquete del manual, listo para abrir
  00_LEEME.html                          portada con enlaces a todo
  LEEME.md                               instrucciones originales del paquete
  01_Documentos\                         índice, lista maestra de imágenes, datos por verificar, investigación
  02_Manual_Interactivo\                 manual web (HTML + assets + data + descargas de macros + .nojekyll)
  04_Videos_y_QR\                        tarjetas QR y lista de videos
  05_PDF\                                guía resumida PDF, DOCX editable e imprimibles
  06_Fuentes_y_Referencias\              referencias (HTML y CSV)
  07_Control_de_Calidad\                 informe de calidad, capturas y resultados de pruebas
FUENTE\MODIX_BIGMETER_V4_MANUAL\
  _herramientas\                         generadores, validadores, pruebas y empaquetador
  03_Imagenes_Modix\                     imágenes maestras por tema (MDX-###), originales de las web
```
`MANUAL\MODIX_BIGMETER_V4_MANUAL` y `FUENTE\MODIX_BIGMETER_V4_MANUAL` son dos mitades de la misma carpeta original. Para regenerar el manual hay que juntarlas: ver `REPLICAR_CON_CLAUDE.md`.

## Cómo abrir o usar
- **Manual web:** abra con doble clic `MANUAL\MODIX_BIGMETER_V4_MANUAL\02_Manual_Interactivo\Manual-Modix-BigMeter-V4.html` (`index.html` es igual) en Edge, Chrome o Firefox. No necesita internet, salvo para los videos de YouTube. El HTML no funciona fuera de su carpeta, porque depende de `assets\` y `data\`.
- **PDF:** `MANUAL\MODIX_BIGMETER_V4_MANUAL\05_PDF\Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf`.
- **Publicar o actualizar en GitHub Pages:** suba el contenido de `02_Manual_Interactivo\` sin cambiar el nombre del HTML y conservando `.nojekyll`.

## Manual
- `MANUAL\MODIX_BIGMETER_V4_MANUAL\00_LEEME.html`: punto de entrada.
- `MANUAL\MODIX_BIGMETER_V4_MANUAL\02_Manual_Interactivo\Manual-Modix-BigMeter-V4.html`
- `MANUAL\MODIX_BIGMETER_V4_MANUAL\05_PDF\Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf`
- `MANUAL\MODIX_BIGMETER_V4_MANUAL\05_PDF\Manual_Modix_BIG_Meter_V4_Editable.docx`

## Tecnologías y librerías
- **Web:** HTML, CSS y JavaScript sin framework, con navegación por hash (`#/cap/...`), `localStorage` (prefijo `mdx.`) y un generador de QR en `assets\js\vendor`.
- **Herramientas:** Node.js 18 o superior (`.mjs`) y Python 3 con Pillow, PyMuPDF (fitz), OpenCV (para verificar el QR) y python-docx. El PDF se imprime con Chrome o Edge en modo headless.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\MODIX_BIGMETER_V4_MANUAL_INTERACTIVO_V1.0.zip` (105 MB) | Copia exacta de MANUAL + FUENTE. Se regenera con `_herramientas\empaquetar.py`. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\MODIX_BIGMETER_V4_WEB_GitHubPages.zip` (38 MB) | Igual a `02_Manual_Interactivo\`. Se regenera con `empaquetar.py`. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf` y `Manual-Modix-BigMeter-V4.html` | Duplicados de `05_PDF\` y `02_Manual_Interactivo\`. El HTML suelto no funciona sin sus carpetas. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\Capturas_de_pantalla\` | Duplicado de `07_Control_de_Calidad\capturas\`. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\ENTREGA\MODIX_BIGMETER_V4_MANUAL\` | Copia extraída anterior (08:42 del 04/12), sin el módulo de descargas. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\Boceto_manual_Modix_BigMeter_V4.pdf`, `boceto.html`, `contenido.py`, `generar_boceto.py`, `plantillas.py` | Versión anterior: boceto del 01/12. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\Manual_Modix_BigMeter_V4.pdf` / `.html`, `manual.py`, `generar_manual.py`, `Imagenes\`, `_img_manual\` | Versión anterior: manual de mantenimiento de 30 páginas del 02/12. |
| `D:\ClaudeTemp\Modix-BigMeter-V4\_perfil_edge\` | Perfil de navegador. Es un secreto: tiene la sesión del área de clientes de Modix. |
| `__pycache__\`, `*.pyc` | Cachés. |
| Macros `Network/04` y `05` del paquete «V3-V4 IDEX Macros» | El propio manual las excluye porque son de red y pueden llevar credenciales. |

## Archivos solo en la copia local (>100 MB)
Ninguno. El archivo más grande pesa menos de 10 MB.

## Estado y pendientes
- **Estado:** v1.0 terminada y publicada por el responsable. La URL publicada no debe cambiar: hay que conservar el nombre `Manual-Modix-BigMeter-V4.html` y la estructura.
- **Pendientes:**
  - Datos «POR VERIFICAR» en el equipo (68).
  - Fotografías institucionales.
  - Validar las guías en la impresora real.
  - Autorización de Modix para publicar sus imágenes en un sitio público. La mayoría vienen del área de clientes y son © Modix.
- **No integrados:** `BIG-METER-MACRO-1.4.zip` e `IDEX Auto Calibraiton Tool Macros.zip`. Están en `C:\Users\FABLAB\Downloads\`.
- Ver `MANUAL\MODIX_BIGMETER_V4_MANUAL\07_Control_de_Calidad\Informe_Control_Calidad.md`.
