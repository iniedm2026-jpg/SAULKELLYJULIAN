# Manual UltiMaker S5 (Word) y versión 2 en progreso

## Qué es
Manual de la impresora 3D **UltiMaker S5**. Tiene dos entregas.

### 1. Documento Word (`.docx`), terminado el 02/12/2026
Título: «Manual de uso, mantenimiento y solución de problemas de la UltiMaker S5».
- **Extensión:** 97 páginas en español, editables.
- **Estructura:**
  - Portada con campos para rellenar: institución, departamento, elaborado por, fecha con calendario y versión.
  - Índice automático y guía rápida de una página.
  - Capítulos 1 a 7: equipo, operación, materiales y print cores, nivelación y calibración, Cura, mantenimiento y diagnóstico.
  - Referencias y créditos al final.
- **Imágenes:** 46 imágenes incrustadas.
  - Fotos de Wikimedia Commons con licencia libre, cada una con su crédito.
  - Capturas propias de UltiMaker Cura 5.1.0.
  - Esquemas rotulados «ESQUEMA — no es una fotografía».
  - 15 recuadros de «toma pendiente» para las fotos del equipo.
- **Enlaces:** 86, comprobados el 02/12/2026.

### 2. Versión 2 «Manual profesional e interactivo», en progreso desde el 03/12/2026
Es la reformulación del manual como PDF + HTML interactivo con el estilo del manual H2S. Está avanzada así:
- Contenido de 28 capítulos y datos de los módulos.
- PDF borrador de 182 páginas.
- El manual HTML todavía **no** está construido.

## Autores y fechas
- **Word:** se hizo con Claude Code el 02/12/2026, en la sesión `C:\Users\FABLAB\.claude\projects\D--\3b2faaf2-…jsonl`.
- **Versión 2:** del 03/12/2026, en la misma sesión. Su `config.json` indica como autora a **Kelly Reyes**.
- La «repartición de archivos» de la presentación asocia a Kelly los temas UltiMaker (alimentador y limpieza) y atribuye los manuales a los tres practicantes en conjunto. No se pudo confirmar quién hizo el Word.

## Versión incluida
- **Word final:** `D:\Manual_UltiMaker_S5_Uso_Mantenimiento_y_Diagnostico.docx` (6,8 MB), del 02/12/2026 a las 12:19.
- **Versión 2:** `D:\Ultimaker_S5_Manual\`, estado del 03/12/2026 a las 13:02. Ese día se cortó la sesión por el límite de uso.
- **Generador del Word:** está en el scratchpad de la sesión, en `C:\Users\FABLAB\AppData\Local\Temp\claude\0fa2f3b7e932577a\3b2faaf2-e83a-4182-a3ff-b222c3650a13\scratchpad\` (carpetas `build`, `tools`, `scripts` y `work\fig`). Es una carpeta temporal.

## Estructura de la carpeta
```
MANUAL\
  Manual_UltiMaker_S5_Uso_Mantenimiento_y_Diagnostico.docx    entregable final (Word)
  Version2_en_progreso\Manual_Ultimaker_S5_V1.0.pdf             borrador v2 (182 págs., sin revisión completa)
FUENTE\
  Generador_DOCX\                 generador del Word, copiado del scratchpad de la sesión
    build\                        docx-js: main.js, lib.js, content_a/b/c.js, refs.js
    tools\                        schematics.py (esquemas), photos.py (recortes), post.vbs y post16.vbs
                                  (posproceso en Word), render.py y sheet.py (control de calidad), links.py y otros
    scripts\                      búsqueda y verificación de videos para la v2 (build.py, ytcheck.py…)
    work\fig\                     las 48 figuras finales que usa el Word
  Ultimaker_S5_Manual_v2\         copia de D:\Ultimaker_S5_Manual (sin el PDF, que está en MANUAL)
    01_Manual_PDF\Fuente_Editable\  generar.js, generar_pdf.py, render.js, plantilla_pdf.js, contenido\
    02_Prototipo_Navegable\         datos (data\*.json) y assets ya generados; falta el HTML
    03_Recursos_Visuales\           fotos oficiales y de licencia libre, capturas de Cura, diagramas
    04_Documentacion\               Fotografias_Pendientes.md
```

## Cómo abrir o usar
- **Word:** abra el `.docx` con Microsoft Word. Si el índice no aparece actualizado, use clic derecho → «Actualizar campos».
- **Versión 2:** el PDF borrador se abre con cualquier visor. No hay HTML navegable todavía.

## Manual
- `MANUAL\Manual_UltiMaker_S5_Uso_Mantenimiento_y_Diagnostico.docx`
- `MANUAL\Version2_en_progreso\Manual_Ultimaker_S5_V1.0.pdf` (borrador)

## Tecnologías y librerías
- **Word:**
  - Node.js con **docx (docx-js) 9.16.2**.
  - Posproceso con Word COM mediante VBScript (`cscript`): controles de contenido, actualización de campos y exportación a PDF.
  - Python con matplotlib para los esquemas y Pillow y PyMuPDF para las figuras y el control de calidad.
- **Versión 2:**
  - Node.js (`generar.js`).
  - Python 3 con PyMuPDF. El PDF se imprime con Chrome o Edge en modo headless.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `…\scratchpad\build\node_modules\`, `package.json`, `package-lock.json`, `dims.json` | `node_modules` está excluido por norma. Los otros tres archivos ya no existían en el scratchpad el 11/12/2026, porque se limpió el 10/12. `dims.json` se regenera con Pillow (ver REPLICAR). |
| `…\scratchpad\dl\` (53 MB) y `…\scratchpad\research\` (72 MB) | Investigación temporal: textos y PDF oficiales de UltiMaker descargados (manual S3/S5 v2.4, Pro Bundle) y fotos originales de Wikimedia. Se pueden volver a descargar. |
| `…\scratchpad\cura\shots\` (7 MB) | Capturas originales de Cura 5.1.0. Sus versiones finales están en `work\fig\cura_*.png`. |
| `…\scratchpad\tools\schematics_k1_backup.py` | Respaldo de una versión anterior de `schematics.py`. |
| `…\scratchpad\pdfpng\`, `qa\`, `tmp\`, `h2s\`, `cand.png` | Temporales de control de calidad y referencia. |
| PDF exportado del Word | No quedó guardado en ninguna ruta del PC. Se puede exportar desde Word. |

No hay secretos ni archivos de más de 2 GB.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Word:** terminado. Faltan las 15 fotos del equipo (recuadros «toma pendiente») y revisar en la impresora los textos de pantalla.
- **Versión 2 (en progreso):**
  - Revisar el catálogo de accesorios y sus precios. Está en `contenido\datos_accesorios.json`; quedó sin verificar.
  - Terminar la revisión del PDF página por página.
  - Construir el HTML (`Manual-S5.html`, `index.html` y sus scripts).
  - Agregar el QR cuando exista la URL publicada.
  - Redactar `04_Documentacion` y el `README.md`.
  - Control de calidad completo y buscar restos de Bambu Lab, MODIX u otros modelos.
  - Crear el ZIP `ULTIMAKER_S5_MANUAL_COMPLETO_V1.0.zip`.
- **Imágenes de UltiMaker:** en el Word no se usó ninguna, porque sus condiciones prohíben reproducirlas sin permiso escrito. La v2 sí usa fotos oficiales (`03_Recursos_Visuales\Fotografias\Oficiales_*`), así que hay que confirmar los permisos antes de distribuirla.
