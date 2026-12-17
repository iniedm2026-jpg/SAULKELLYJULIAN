# Manual interactivo Formlabs Form 3+ · versión 1.0

## Qué es
Manual de operación, mantenimiento preventivo y correctivo, diagnóstico y posprocesado de la impresora de resina **Formlabs Form 3+** (SLA/LFS), con Form Wash, Form Cure y PreForm, para el laboratorio de impresión 3D de la División de Ingeniería de la ACP.

Se entrega en dos formatos con el mismo contenido. Los dos se generan desde una sola fuente y tienen el estilo de la colección de manuales del laboratorio (manual H2S):
- un **manual interactivo HTML**, con buscador, herramientas, listas de verificación y registros locales;
- un **PDF** de 778 páginas, para imprimir o consultar sin conexión.

![Manual interactivo Form 3+: página de inicio](DOCUMENTACION/vista_previa_manual_interactivo.png)

**Contenido:**
- **41 capítulos en 9 partes:** fundamentos y seguridad, sistema de resina, materiales (con guías de Grey Resin y Flame Retardant Resin), PreForm, operación y posprocesado, calibración y mantenimiento, diagnóstico y conectividad, accesorios y registros, y referencias.
- 163 086 palabras, 408 secciones, 137 procedimientos paso a paso y 48 listas de verificación.
- **Herramientas del HTML:**
  - mapa de componentes sobre fotografías oficiales;
  - simulador del proceso LFS;
  - selector y matriz de resinas;
  - asistente de lavado y curado;
  - diagnóstico guiado con 16 árboles, 59 códigos de error y 38 defectos;
  - calendario y registro de mantenimiento, con 67 actividades;
  - control de tanques, cartuchos y solvente, y calculadora de costos;
  - 72 accesorios, 43 vídeos y glosario de 160 términos.
- **Procedencia marcada en cada dato:** *Oficial*, *Recomendación del laboratorio* o *Pendiente de confirmar*. Hay 121 datos por confirmar en el equipo, listados en `04_Documentacion/Pendientes_de_Confirmar.md`.

## Autores y fechas
- **Kelly Reyes.** Su nombre figura como «Elaborado por: Kelly Reyes» en el README del paquete, en `Control_de_Calidad.md` y en `_herramientas/configuracion.py`. Se hizo con Claude Code.
- **Etapa 1 (02/12/2026):** boceto, hoja de control de fotos y carpeta de material. Quedó superada.
- **Primer alcance (03/12/2026):** se cortó con 23 de 41 capítulos escritos.
- **Versión 1.0 completa (14/12/2026):**
  - fuentes consultadas del 03/12/2026 al 14/12/2026;
  - PDF generado el 14/12/2026 a las 15:13;
  - control de calidad del 14/12/2026.

## Versión incluida
- **v1.0 del 14/12/2026**, copiada el 17/12/2026 desde `D:\manual formlabs3\Formlabs_Form3Plus_Manual\`. Reemplaza el borrador del 03/12/2026, que sigue en el historial de Git.
- Resultados según `04_Documentacion/Control_de_Calidad.md`:
  - 41 de 41 capítulos;
  - compilación con 0 errores y 0 avisos;
  - 68 de 68 rutas del HTML correctas, sin errores de JavaScript;
  - 358 referencias comprobadas;
  - PDF de 778 páginas y 466 marcadores, revisado página por página.
- La investigación previa está en `FUENTE\_investigacion\`.

## Estructura de la carpeta
```
MANUAL\Formlabs_Form3Plus_Manual\
  README.md                                         README del paquete (cómo abrir, contenido, antes de distribuir)
  01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf  manual completo en PDF (778 páginas, 63.5 MB)
  01_Manual_PDF\Fuente_Editable\                    HTML de impresión y estilos del PDF (generados)
  02_Prototipo_Navegable\                           manual interactivo (Manual-Form3Plus.html, index.html, assets, data)
  04_Documentacion\                                 Control_de_Calidad, Fotografias_Pendientes, Guia_Actualizacion, Guia_QR,
                                                    Inventario_de_Recursos, Pendientes_de_Confirmar y Referencias
FUENTE\Formlabs_Form3Plus_Manual\
  _herramientas\                                    compilar.py, generar_pdf.py, generar_documentacion.py, validar_capitulo.py,
                                                    configuracion.py, ESPECIFICACION_CONTENIDO.md, fuente\capitulos\capNN.html,
                                                    fuente\datos\*.json, pruebas\
  03_Recursos_Visuales\                             imágenes originales (oficiales de Formlabs, capturas, miniaturas de vídeos)
FUENTE\_investigacion\                              manual oficial Form 3+ ES REV 01 (PDF y texto), hechos verificados de la etapa 1
DOCUMENTACION\vista_previa_manual_interactivo.png   captura de la página de inicio del manual interactivo
```

## Cómo abrir o usar
- **Manual interactivo:**
  - en línea: [Manual-Form3Plus.html](https://iniedm2026-jpg.github.io/SAULKELLYJULIAN/PROYECTOS_PRACTICA_INI_2026/04_MANUALES_DE_IMPRESORAS_3D/03_Manual_Formlabs_Form3Plus/MANUAL/Formlabs_Form3Plus_Manual/02_Prototipo_Navegable/Manual-Form3Plus.html);
  - en el PC: doble clic en `MANUAL\Formlabs_Form3Plus_Manual\02_Prototipo_Navegable\Manual-Form3Plus.html`. Funciona sin servidor y sin Internet, salvo los vídeos y los enlaces externos.
- **PDF:** `MANUAL\Formlabs_Form3Plus_Manual\01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf`.
- **Para actualizarlo:** siga `04_Documentacion\Guia_Actualizacion.md`, o `REPLICAR_CON_CLAUDE.md` si trabaja con Claude Code.

## Manual
- `MANUAL\Formlabs_Form3Plus_Manual\02_Prototipo_Navegable\Manual-Form3Plus.html`
- `MANUAL\Formlabs_Form3Plus_Manual\01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf`

## Tecnologías y librerías
- **Web:** HTML, CSS y JavaScript sin framework. Parte de la base del manual H2S (`app.css`, `core.js`, `views.js`, `widgets.js`) y agrega `form3plus.css` y módulos propios.
- **Generación:** Python 3.10 o superior (`py`) con Pillow, lxml y PyMuPDF. El PDF se imprime con Microsoft Edge en modo headless.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\manual formlabs3\Etapa1_Boceto_Manual_Form3Plus.html`, `Hoja_control_fotos_Form3Plus.xlsx`, `FORM_3_PLUS_MANUAL\` | Etapa 1, ya superada |
| `D:\manual formlabs3\FORMLABS_FORM3PLUS_MANUAL_COMPLETO_V1.0\` | Copia del mismo paquete v1.0 |
| `_herramientas\__pycache__\` | Caché |

## Archivos solo en la copia local (>100 MB)
Ninguno. El PDF pesa 63.5 MB.

## Estado y pendientes
Lo pendiente está en la sección «Antes de distribuir» del README del paquete:
- tomar las **83 fotografías del laboratorio** de `Fotografias_Pendientes.md`; mientras falten, el manual muestra «Foto pendiente»;
- comprobar en el equipo los **121 datos pendientes de confirmar**;
- escribir en `configuracion.py` la URL publicada, para activar el **código QR** de la portada;
- confirmar los permisos de las **imágenes oficiales © Formlabs** antes de distribuir el manual fuera de la institución.
