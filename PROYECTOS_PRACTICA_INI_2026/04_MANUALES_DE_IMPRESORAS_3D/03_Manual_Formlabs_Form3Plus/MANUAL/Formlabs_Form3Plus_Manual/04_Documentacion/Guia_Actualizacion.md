# Guía de actualización — Manual Formlabs Form 3+ v1.0

Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D

Esta guía explica cómo mantener el manual al día sin romper la coherencia entre el **manual interactivo (HTML)** y el **PDF**. Ambos se generan desde **una sola fuente**.

## 1. Principio: una sola fuente

| Qué | Dónde se edita | Qué lo usa |
|---|---|---|
| Texto de los 41 capítulos | `_herramientas/fuente/capitulos/capNN.html` | HTML y PDF |
| Datos estructurados (materiales, lavado y curado, tanques, errores, defectos, diagnóstico, mantenimiento, accesorios, kit, vídeos, glosario, componentes) | `_herramientas/fuente/datos/*.json` | HTML y PDF |
| Registro de imágenes | `_herramientas/fuente/datos/fotos_*.json` | HTML y PDF |
| Referencias | `_herramientas/fuente/datos/referencias_*.json` | Capítulo 41, HTML y PDF |
| Identidad, guía rápida, avisos, versiones, URL del QR | `_herramientas/configuracion.py` | HTML y PDF |
| Estilos del HTML | `02_Prototipo_Navegable/assets/css/app.css` y `form3plus.css` | HTML |
| Estilos del PDF | `01_Manual_PDF/Fuente_Editable/estilos_impresion.css` | PDF |

**No edite a mano** `02_Prototipo_Navegable/data/*` ni `Fuente_Editable/Manual_Form3Plus_impresion.html`: se regeneran.

El formato de los capítulos y de los datos está descrito en `_herramientas/ESPECIFICACION_CONTENIDO.md`.

## 2. Requisitos

- Windows con **Microsoft Edge** (para imprimir el PDF).
- **Python 3.10 o superior** (en este equipo se ejecuta con `py`).
- Paquetes: `Pillow`, `lxml`, `PyMuPDF` (`py -m pip install pillow lxml pymupdf`).

## 3. Regenerar el manual

Desde la carpeta `Formlabs_Form3Plus_Manual`:

```
py _herramientas/compilar.py
py _herramientas/generar_pdf.py
py _herramientas/generar_documentacion.py
```

1. `compilar.py` une capítulos, datos e imágenes, optimiza las imágenes para la web y escribe `02_Prototipo_Navegable/data/`. Revise `_herramientas/informe_compilacion.md`: debe terminar **sin errores** (imágenes no registradas, enlaces internos rotos, módulos desconocidos).
2. `generar_pdf.py` crea `01_Manual_PDF/Manual_Formlabs_Form3Plus_V1.0.pdf` con índice numerado, marcadores y metadatos. Al final recomprime las imágenes grandes a JPEG (unos 5 minutos más; de ~95 MB a ~64 MB); para una prueba rápida use `py _herramientas/generar_pdf.py --sin-comprimir`.
3. `generar_documentacion.py` actualiza `Referencias.md`, `Fotografias_Pendientes.md`, `Inventario_de_Recursos.md` y `Pendientes_de_Confirmar.md`.

Para revisar uno o varios capítulos sin regenerar nada (por ejemplo, mientras los edita), use el validador:

```
py _herramientas/validar_capitulo.py 14 25
py _herramientas/validar_capitulo.py --datos _herramientas/fuente/datos/accesorios.json
```

Comprueba metadatos, numeración de secciones, identificadores duplicados, enlaces internos, imágenes registradas, módulos y etiquetas sin cerrar.

## 4. Tareas frecuentes

### 4.1 Corregir o ampliar un capítulo
Edite `capNN.html`. Mantenga la numeración de secciones (`<section class="sec" id="sN-M"><h2>N.M Título</h2>`), los identificadores únicos (`proc-…`, `cl-…`) y la distinción entre **Oficial**, **Recomendación del laboratorio** y **Pendiente de confirmar**. Cite la fuente de todo dato técnico con `<p class="fuente">…</p>`.

### 4.2 Agregar las fotografías del laboratorio
1. Consulte `04_Documentacion/Fotografias_Pendientes.md` (o el anexo 43 del PDF, o la página *Fotografías* del HTML): cada foto tiene **nombre de archivo**, ángulo, distancia, elementos visibles, objetivo y condiciones de seguridad.
2. Oculte contraseñas, direcciones IP y otros datos internos en capturas de pantalla.
3. Guarde la foto con el **nombre exacto** en `02_Prototipo_Navegable/assets/images/laboratorio/` (JPG, ≥ 1600 px de ancho recomendado).
4. El HTML la muestra automáticamente. Para incluirla en el PDF, vuelva a ejecutar `generar_pdf.py`.
5. Copie también el original a `03_Recursos_Visuales/Fotografias/<carpeta>/` como archivo de respaldo.

### 4.2 bis Resolver un dato «Pendiente de confirmar»
`04_Documentacion/Pendientes_de_Confirmar.md` lista todos los puntos por capítulo y sección. Compruebe el dato en el equipo del laboratorio (pantalla, etiqueta, firmware, factura) o con Formlabs, corrija el texto del capítulo, quite la marca `<span class="tag verificar">` o cambie el aviso `callout verificar` por el que corresponda (`oficial` o `acp`) y regenere.

### 4.3 Reemplazar una imagen oficial
Coloque el nuevo archivo en `03_Recursos_Visuales/…`, actualice su entrada en `fotos_*.json` (`archivo`, `origen_url`, `descripcion`, `modelo`) y compile. **Abra la imagen** antes de registrarla: no use fotografías de la Form 4, Form 3L ni Form 2 como si fueran de la Form 3+.

### 4.4 Ajustar los puntos del mapa de componentes
En el HTML, abra *Mapa de componentes* → *Ajustar puntos*, active el ajuste, seleccione cada componente y pulse sobre la imagen. Pulse *Exportar coordenadas* y copie los valores `x`, `y` al archivo `componentes.json`. Compile.

### 4.5 Actualizar precios y disponibilidad
Edite `accesorios.json` (y `materiales.json` si corresponde): `precio: {valor, moneda, fecha, url}`. Solo precios publicados por una fuente verificable, con fecha de consulta. Si no hay precio público, deje `precio: null` (se muestra «Precio no publicado; solicitar cotización»).

### 4.6 Agregar un vídeo
Agregue un objeto a `videos.json` con el identificador de YouTube (`yt`), título en español, título original, canal, **duración verificada**, capítulos relacionados y fecha de verificación. Guarde la miniatura en `03_Recursos_Visuales/Videos_Miniaturas/<yt>.jpg`.

### 4.7 Cambiar parámetros de lavado o curado
Solo a partir de la tabla oficial de Formlabs para **ese material, esa versión y esa generación de equipo** (`posprocesado.json`). Nunca extrapole entre resinas. Si no hay dato oficial, no agregue fila: el asistente mostrará «Sin procedimiento confirmado».

### 4.8 Nueva versión del manual
1. Agregue una fila en `configuracion.py` → `versiones` (versión, fecha, descripción, responsable) y actualice `version` y `fecha`.
2. Si cambia la versión, cambie también el nombre del PDF en `generar_pdf.py` (`PDF_FINAL`) y en `02_Prototipo_Navegable/assets/js/core.js` (`H.PDF_URL`).
3. Regenere todo y ejecute las pruebas (sección 5).

## 5. Pruebas antes de distribuir

1. `informe_compilacion.md` sin errores.
2. Prueba automática de rutas: sirva la carpeta con `py -m http.server 8765` y abra `http://127.0.0.1:8765/_herramientas/pruebas/rutas.html`; al terminar, todas las líneas deben empezar por `ok`.
3. Abra `02_Prototipo_Navegable/index.html` con doble clic (sin servidor) y revise inicio, búsqueda (Ctrl + K), un capítulo, el diagnóstico y el calendario.
4. Revise el PDF completo: índice con números de página, marcadores, portada y anexos.
5. Registre el resultado en `04_Documentacion/Control_de_Calidad.md`.

## 6. Datos del navegador

Casillas, marcadores, registros de mantenimiento, inventarios y estimaciones se guardan en el almacenamiento local del navegador con el prefijo `f3p.`. **No se sincronizan** entre computadoras. Pida a los usuarios que exporten respaldos JSON antes de cambiar de equipo o borrar el historial.
