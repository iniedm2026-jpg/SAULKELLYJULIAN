# Manual interactivo Formlabs Form 4

## Qué es
Paquete de documentación de operación y mantenimiento de la impresora de resina **Formlabs Form 4** (Low Force Display), con Form Wash, Form Cure y PreForm, para la División de Ingeniería de la ACP. Incluye:

- **Manual web interactivo sin conexión**:
  - 35 capítulos, 312 secciones y 46 guías paso a paso (489 pasos).
  - 32 materiales, 69 combinaciones de lavado y curado, 24 defectos y 30 diagnósticos interactivos.
  - 90 mensajes de error, 62 herramientas y repuestos, 49 videos y 75 tareas de calendario.
  - Bitácora, inventario de resinas y control de tanques.
  - Buscador inteligente: BM25F con sinónimos y corrección de errores de escritura.
- **Guía resumida en PDF** (63 páginas) y su versión editable en DOCX.
- **Imprimibles:** calendario, checklists y formatos de registro.
- **Documentación de apoyo:** documentos complementarios, QR de videos, referencias (SDS/TDS) e informe de control de calidad.

## Autores y fechas
- Se hizo con Claude Code entre el 03/12/2026 y el 04/12/2026. El 04/12 se amplió para que todo tuviera imagen y se mejoró el buscador.
- Según la «repartición de archivos» de la presentación final, los manuales de las impresoras son un trabajo conjunto de **Julián Fumarola, Saúl Barría y Kelly Reyes**. No se pudo confirmar quién hizo cada parte.

## Versión incluida
- **v1.0 del 04/12/2026**, ampliada el mismo día. Los últimos archivos son del 04/12/2026 a las 16:16.
- Original en este PC: `D:\manual formslabs4\FORMLABS_FORM_4_MANUAL\`. Es idéntico al contenido de `D:\manual formslabs4\ENTREGA_FINAL\FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0.zip`.
- **No está publicado.** El usuario lo publicará en GitHub Pages y luego dará la URL.

## Estructura de la carpeta
```
MANUAL\FORMLABS_FORM_4_MANUAL\
  00_LEEME.html, LEEME.md             portada e instrucciones completas del paquete
  01_Documentos\                      índice, lista maestra de imágenes (622), checklist de fotos, datos por verificar
  02_Manual_Interactivo\              manual web (Manual-Formlabs-Form-4.html = index.html, assets, data)
  04_Videos_y_QR\                     49 videos (CSV/MD) y sus QR
  05_PDF\                             guía resumida PDF, DOCX editable, calendario, checklists, formatos
  06_Fuentes_y_Referencias\           Referencias.md, 7 SDS y 24 TDS en PDF, textos de artículos oficiales
  07_Control_de_Calidad\              informe de calidad, resultados JSON y capturas
FUENTE\FORMLABS_FORM_4_MANUAL\
  _herramientas\                      importar.js, optimizar_imagenes.py, generar_documentos.py, pdf_guia\,
                                      docx\, qc_navegador.js, qc_contenido.py, generar_informe_qc.py,
                                      incorporar_fotos.py, empaquetar.py, contenido_fuente\ (JSON verificados)
  03_Imagenes_Formlabs\               originales de las imágenes y animaciones MP4, e ilustraciones propias (90_Ilustraciones)
```
Para regenerar, `MANUAL\FORMLABS_FORM_4_MANUAL` y `FUENTE\FORMLABS_FORM_4_MANUAL` se juntan en una sola carpeta. El enlace «03_Imagenes_Formlabs/» de `00_LEEME.html` solo funciona con las dos mitades juntas.

## Cómo abrir o usar
- **Manual web:** abra `MANUAL\FORMLABS_FORM_4_MANUAL\02_Manual_Interactivo\index.html` (o `Manual-Formlabs-Form-4.html`) con doble clic. No necesita internet, salvo para los videos.
- **Si la política del navegador bloquea las páginas `file://`:** ejecute `py -m http.server 8000 --bind 127.0.0.1` dentro de `02_Manual_Interactivo` y abra `http://127.0.0.1:8000/`.
- **PDF:** `MANUAL\FORMLABS_FORM_4_MANUAL\05_PDF\Manual_Formlabs_Form_4_Guia_Resumida.pdf`.

## Manual
- `MANUAL\FORMLABS_FORM_4_MANUAL\00_LEEME.html`
- `MANUAL\FORMLABS_FORM_4_MANUAL\02_Manual_Interactivo\index.html`
- `MANUAL\FORMLABS_FORM_4_MANUAL\05_PDF\Manual_Formlabs_Form_4_Guia_Resumida.pdf` y `Manual_Formlabs_Form_4_Editable.docx`

## Tecnologías y librerías
- **Web:** HTML, CSS y JavaScript sin framework, con `localStorage` (claves `fl4.*`). El buscador usa BM25F con sinónimos y tolera errores de escritura.
- **Herramientas:**
  - Node.js para `importar.js` y `qc_navegador.js`.
  - Python 3 con Pillow, PyMuPDF, python-docx, qrcode e imageio-ffmpeg.
  - Google Chrome y Edge en modo headless.
  - Word, opcional, para actualizar el índice del DOCX.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\manual formslabs4\ENTREGA_FINAL\FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0.zip` (423 MB) y la carpeta extraída `ENTREGA_FINAL\FORMLABS_FORM_4_MANUAL_INTERACTIVO_V1.0\` (433 MB) | Duplicados exactos de MANUAL + FUENTE. Se regeneran con `_herramientas\empaquetar.py`. |
| `D:\manual formslabs4\ENTREGA_FINAL\FORMLABS_FORM_4_GITHUB_PAGES.zip` (34 MB) | Igual a `02_Manual_Interactivo\`. |
| `D:\manual formslabs4\ENTREGA_FINAL\Manual_Formlabs_Form_4_Guia_Resumida.pdf` | Idéntico a `05_PDF\` (mismo hash MD5). |
| `D:\manual formslabs4\ENTREGA_FINAL\Capturas_Escritorio\`, `Capturas_Tableta\`, `Capturas_Movil\` | Duplicados de `07_Control_de_Calidad\capturas\`. |
| `D:\manual formslabs4\ENTREGA_FINAL.zip` (886 MB, del 07/12/2026) | ZIP de la carpeta `ENTREGA_FINAL`: duplicado. |
| `_herramientas\pdf_guia\img\` y `_herramientas\__pycache__\` | Temporales: `generar_pdf.py` vuelve a crear las copias ligeras de las imágenes. |
| `catalogo/fusionar.py` | Estaba en el scratchpad de la sesión `D--manual-formslabs4` y se perdió. Generaba `contenido_fuente\imagenes_complementarias.json`; ahora ese JSON se edita directamente. |

No hay secretos ni archivos de más de 2 GB.

## Archivos solo en la copia local (>100 MB)
- `FUENTE\FORMLABS_FORM_4_MANUAL\03_Imagenes_Formlabs\30_Guias_Paso_a_Paso\imprimir-lamina-limpieza\G-imprimir-lamina-limpieza-06.mp4` (158 MB). Es una animación oficial original. El manual web usa su versión optimizada, que está en `02_Manual_Interactivo`.

## Estado y pendientes
- **Estado:** v1.0 completa, solo en local y sin publicar. El PDF y el DOCX no tienen enlace al manual web hasta que exista la URL.
  - Para el PDF hay que definir `FL4_URL_MANUAL`. El enlace va solo en la portada y en el cierre, nunca en el pie.
  - El DOCX trae los marcadores `EnlaceManualWeb_Portada` y `EnlaceManualWeb_Cierre`.
- **Pendientes:**
  - 253 fotografías institucionales. Se incorporan con `incorporar_fotos.py`.
  - 57 datos y 239 afirmaciones «POR VERIFICAR».
  - Validez de la clasificación UL 94 de Flame Retardant Resin en la Form 4.
  - Posibles fotos de la Form Wash de 1.ª generación: G-usar-form-wash-04, 05 y 07 y C17-03.
  - Las posiciones del mapa de componentes son aproximadas.
- **Control de calidad del 04/12/2026:** 139 de 139 rutas sin errores en Chrome y Edge; 8 rutas de muestra en Firefox.
- **Derechos:** las imágenes son © Formlabs y se usan para capacitación interna.
