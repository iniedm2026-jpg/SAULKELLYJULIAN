# Manual interactivo Bambu Lab H2S (Fase 1)

## Qué es
Manual de uso, operación y mantenimiento de la impresora **Bambu Lab H2S** (una sola boquilla), hecho para la División de Ingeniería de la ACP. El proyecto se divide en fases; esta es la **Fase 1**, que contiene:

- **Prototipo navegable** (HTML sin conexión), con interfaz por segmentos y logotipo ACP:
  - 27 capítulos y 302 secciones.
  - 40 guías oficiales paso a paso, traducidas de la wiki de Bambu Lab, con una imagen en cada paso.
  - 17 videos oficiales con código QR.
  - Asistente con dictado por voz opcional.
  - Capítulo 27 sobre el módulo láser. Es un accesorio opcional que la ACP **no** ha comprado.
- **Documentos de planificación:** índice completo, bocetos de la interfaz, lista maestra de 128 imágenes, checklist imprimible, guía de imágenes y fuentes, 63 datos por verificar (V01–V63), tarjetas QR y revisión de las guías.
- **Guía resumida en PDF** (16 páginas, carta), con QR al manual publicado.

## Autores y fechas
- Se hizo con Claude Code. La v0.2 de la Fase 1 es del 02/12/2026. El ajuste final del PDF es del 03/12/2026: se quitó la URL visible y se dejó solo el QR.
- Según la «repartición de archivos» de la presentación final, los manuales de las impresoras son un trabajo conjunto de **Julián Fumarola, Saúl Barría y Kelly Reyes**. No se pudo confirmar quién hizo cada parte.
- El manual se publicó desde la cuenta de GitHub `sbarria1209-droid`.

## Versión incluida
- **v0.2 (Fase 1).** El último archivo modificado es el PDF, el 03/12/2026 a las 08:18.
- Original en este PC: `D:\manual BAMBULAB H2S\H2S_Manual_Fase1\`.
- Versión publicada (la publicó el responsable): https://sbarria1209-droid.github.io/H2S_Manual_Fase1/Manual-H2S.html

  En la copia local no existe `Manual-H2S.html`. La página equivalente es `02_Prototipo_Navegable\index.html`. No se pudo confirmar cómo se renombró en el repositorio publicado.

## Estructura de la carpeta
```
MANUAL\H2S_Manual_Fase1\
  00_LEEME.html, LEEME.md        portada e instrucciones del paquete
  01_Documentos_Fase1\           documentos 01–09 y 10_Manual_H2S_Guia_Resumida.pdf
  02_Prototipo_Navegable\        manual web (index.html, assets, data)
  BAMBULAB_H2S_MANUAL\           imágenes oficiales que usa el prototipo (26 carpetas + 30_Guias_Paso_a_Paso)
FUENTE\H2S_Manual_Fase1\
  _herramientas\                 generadores: lista de fotos, descarga y conversión de imágenes,
                                 importación de guías (guias_fuente\*.json), documentos y PDF (pdf_resumen\)
```
`02_Prototipo_Navegable` y `BAMBULAB_H2S_MANUAL` tienen que ir juntas: el prototipo carga las imágenes desde `..\BAMBULAB_H2S_MANUAL`.

## Cómo abrir o usar
- **Manual web:** abra `MANUAL\H2S_Manual_Fase1\02_Prototipo_Navegable\index.html` con doble clic. No necesita internet ni instalación, salvo para los videos.
- **Guía resumida:** `MANUAL\H2S_Manual_Fase1\01_Documentos_Fase1\10_Manual_H2S_Guia_Resumida.pdf`.
- **Revisión:** empiece por `MANUAL\H2S_Manual_Fase1\00_LEEME.html`.

## Manual
- `MANUAL\H2S_Manual_Fase1\02_Prototipo_Navegable\index.html`
- `MANUAL\H2S_Manual_Fase1\01_Documentos_Fase1\10_Manual_H2S_Guia_Resumida.pdf`

## Tecnologías y librerías
- **Web:** HTML, CSS y JavaScript sin framework (`core.js`, `views.js`, `widgets.js`, `asistente.js`). La Web Speech API se usa para el dictado opcional y hay un generador de QR en `assets\js\vendor`.
- **Herramientas:**
  - Node.js 18 o superior para `generar.js`, `importar_guias.js` y `descargar_imagenes.js`.
  - Windows PowerShell con GDI+ y WIC para `convertir_imagenes.ps1`.
  - Python 3 con PyMuPDF y Pillow, más Google Chrome en modo headless, para `pdf_resumen\generar_pdf.py`.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\manual BAMBULAB H2S\H2S_Manual_Fase1.zip` (64 MB) | Copia exacta de la carpeta, con los mismos 727 archivos. |
| Arnés de pruebas de la interfaz (`test_ui2.html`, 44 comprobaciones) | Estaba en el scratchpad de la sesión `D--manual-BAMBULAB-H2S`, que es temporal y puede haberse borrado. |

No hay secretos ni archivos de más de 2 GB.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Estado:** la Fase 1 está entregada y publicada por el responsable.
- **Pendiente para la Fase 2:**
  - Confirmar los datos V01–V63; del V56 al V63 son del láser.
  - Aprobar las guías con el documento `09_Revision_Guias_Paso_a_Paso.html`.
  - Que comunicación corporativa confirme el logotipo ACP, tomado de pancanal.com.
  - Revisar los puntos del visor de componentes.
  - Elaborar el contenido técnico completo, el PDF completo y el Word.
- **Derechos:** las imágenes son © Bambu Lab y se usan internamente con atribución. Hay que confirmar los permisos antes de distribuir el manual fuera de la institución.
