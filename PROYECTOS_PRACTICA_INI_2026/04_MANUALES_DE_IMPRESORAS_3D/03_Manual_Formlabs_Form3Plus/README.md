# Manual Formlabs Form 3+ (en construcción)

## Qué es
Manual profesional de uso, mantenimiento y diagnóstico de la impresora de resina **Formlabs Form 3+** (SLA/LFS), con Form Wash, Form Cure y PreForm, para la División de Ingeniería de la ACP. Se entrega en dos formatos, **PDF y manual HTML interactivo**, con el mismo estilo que el manual H2S, y ambos se generan desde una sola fuente.

El alcance pedido son **41 capítulos**. El HTML incluye estos módulos:
- mapa de componentes;
- simulador LFS, rotulado como simulación educativa;
- calendario y registro de mantenimiento;
- control de tanques, cartuchos y solvente;
- calculadora de costos en USD o B/.

**El trabajo quedó a medias** porque se agotó el límite de uso el 03/12/2026. Ver «Estado y pendientes».

## Autores y fechas
- `_herramientas\configuracion.py` indica como autora a **Kelly Reyes**; la memoria del proyecto dice «elaborado por Kelly Reyes, v1.0». Se hizo con Claude Code.
- **Etapa 1 (02/12/2026):** boceto, hoja de control de fotos y carpeta de material. Quedó superada.
- **Alcance completo (03/12/2026):** el último archivo es del 03/12/2026 a las 13:02.

## Versión incluida
- **v1.0 en construcción.** Es el estado del 03/12/2026 a las 13:02, cuando se cortó la sesión `D--manual-formlabs3`.
- Original en este PC: `D:\manual formlabs3\Formlabs_Form3Plus_Manual\`. La investigación está en `D:\manual formlabs3\_investigacion\`.

## Estructura de la carpeta
```
MANUAL\Formlabs_Form3Plus_Manual\
  01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf   borrador de 215 páginas (solo 11 capítulos compilados)
  01_Manual_PDF\Fuente_Editable\                    HTML de impresión y estilos del PDF
  02_Prototipo_Navegable\                           manual web (Manual-Form3Plus.html, index.html, assets, data)
  04_Documentacion\                                 Guia_Actualizacion.md y Guia_QR.md
FUENTE\Formlabs_Form3Plus_Manual\
  _herramientas\                                    compilar.py, configuracion.py, generar_pdf.py,
                                                    ESPECIFICACION_CONTENIDO.md, fuente\capitulos\capNN.html,
                                                    fuente\datos\*.json, pruebas\rutas.html, informe_compilacion.md
  03_Recursos_Visuales\                             imágenes originales (fotografías oficiales, PreForm, Wash, Cure, miniaturas)
FUENTE\_investigacion\                              manual oficial Form 3+ ES REV 01 (PDF y texto), hechos verificados de la etapa 1
```

## Cómo abrir o usar
- **Manual web:** abra `MANUAL\Formlabs_Form3Plus_Manual\02_Prototipo_Navegable\Manual-Form3Plus.html` (o `index.html`) con doble clic. Solo muestra los capítulos que ya están compilados.
- **PDF:** `MANUAL\Formlabs_Form3Plus_Manual\01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf`. Es un borrador.

## Manual
- `MANUAL\Formlabs_Form3Plus_Manual\02_Prototipo_Navegable\Manual-Form3Plus.html`
- `MANUAL\Formlabs_Form3Plus_Manual\01_Manual_PDF\Manual_Formlabs_Form3Plus_V1.0.pdf` (borrador)

## Tecnologías y librerías
- **Web:** HTML, CSS y JavaScript sin framework. La base de arquitectura es la del manual H2S (`app.css`, `core.js`, `views.js`, `widgets.js`), a la que se sumaron `form3plus.css` y módulos propios.
- **Generación:**
  - Python 3.10 o superior (`py`), con Pillow, lxml y PyMuPDF.
  - Microsoft Edge en modo headless para imprimir el PDF. El índice se numera en dos pasadas y el PDF lleva marcadores.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\manual formlabs3\Etapa1_Boceto_Manual_Form3Plus.html`, `Hoja_control_fotos_Form3Plus.xlsx`, `FORM_3_PLUS_MANUAL\` | Versión anterior (etapa 1, superada). `FORM_3_PLUS_MANUAL\` solo contiene carpetas vacías y un `LEEME.txt` para las fotos del usuario. |
| `D:\manual formlabs3\Formlabs_Form3Plus_Manual\_herramientas\__pycache__\` | Caché. |

No hay secretos, archivos de más de 2 GB ni ZIP de entrega: `FORMLABS_FORM3PLUS_MANUAL_COMPLETO_V1.0.zip` nunca llegó a crearse.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Capítulos escritos:** hay 23 de 41 en `fuente\capitulos`: 01–04, 07–10, 13, 15–17, 20, 25–30 y 35–38.
- **Última compilación:** solo incluyó 11 capítulos (1, 2, 8, 15, 16, 25, 26 y 35–38). Dejó 66 errores en `informe_compilacion.md`, sobre todo imágenes citadas que no están registradas en `fotos_*.json` y dos identificadores duplicados entre los capítulos 8 y 25.
- **Capítulos que faltan:** 05, 06, 11, 12, 14, 18, 19, 21–24, 31–34, 39, 40 y 41 (referencias).
- **Otras tareas pendientes:**
  - Foto real de la portada, que se define en `configuracion.py`.
  - Script `generar_documentacion.py`, que debe producir `Referencias.md`, `Fotografias_Pendientes.md` e `Inventario_de_Recursos.md`.
  - `README.md` y `Control_de_Calidad.md`.
  - Revisar el PDF página por página y verificar los enlaces externos y los precios.
  - Crear el ZIP final.
- **Pruebas:** ninguna función se ha verificado en el navegador con el contenido completo. La prueba de 68 rutas se hizo cuando faltaban la mayoría de los capítulos.
- **Publicación:** el usuario la hará manualmente. No hay que publicar Artifacts.
