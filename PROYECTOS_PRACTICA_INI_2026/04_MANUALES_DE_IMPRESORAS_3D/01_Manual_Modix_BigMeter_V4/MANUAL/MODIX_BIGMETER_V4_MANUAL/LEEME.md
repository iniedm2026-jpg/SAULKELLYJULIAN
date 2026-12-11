# Manual interactivo Modix BIG-Meter V4 — versión 1.0

División de Ingeniería · Autoridad del Canal de Panamá · 3 de diciembre de 2026
Material de consulta interna. No es una publicación aprobada oficialmente por la ACP ni por Modix.

Manual de capacitación y consulta técnica de la impresora 3D de gran formato **Modix BIG-Meter V4** (generación 4, sistema IDEX con cabezales Griffin, controlador Duet 2 WiFi + Duex 5, RepRapFirmware 3.5.3).

## Cómo abrirlo

- **Manual interactivo:** abra `02_Manual_Interactivo/Manual-Modix-BigMeter-V4.html` (o `index.html`, que es idéntico) con doble clic en Edge, Chrome o Firefox. No necesita internet, servidor ni instalación. El HTML **necesita la carpeta completa** `02_Manual_Interactivo/` (assets y data) para funcionar.
- **Guía resumida en PDF:** `05_PDF/Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf`.
- **Imprimibles:** `05_PDF/Calendario_Mantenimiento.pdf`, `Checklist_Operacion.pdf`, `Formato_Bitacora.pdf`.
- **Documento editable:** `05_PDF/Manual_Modix_BIG_Meter_V4_Editable.docx`.
- **Portada de navegación:** `00_LEEME.html` enlaza todo lo anterior.

Internet solo se usa si el usuario abre un video (YouTube, se carga al pulsar), un enlace externo a la documentación oficial, o escanea un QR con el teléfono.

## Estructura

| Carpeta | Contenido |
|---|---|
| `01_Documentos/` | Índice completo, lista maestra de imágenes (HTML y CSV), checklist de fotografías institucionales, guía de imágenes y fuentes, datos técnicos por verificar (CSV), investigación técnica, tarjetas QR de videos y registro de revisión de las guías |
| `02_Manual_Interactivo/` | La aplicación web: `index.html`, `Manual-Modix-BigMeter-V4.html`, `assets/` (css, js, img), `data/` (contenido) y `descargas/` (macros de Modix) |
| `03_Imagenes_Modix/` | Copias maestras de las imágenes por tema (`MDX-###_nombre`) y logotipos |
| `04_Videos_y_QR/` | Tarjetas QR imprimibles, lista de videos (CSV) y QR en SVG |
| `05_PDF/` | Guía resumida, imprimibles y documento editable |
| `06_Fuentes_y_Referencias/` | Referencias por categoría (HTML y CSV) |
| `07_Control_de_Calidad/` | Informe de control de calidad, checklist de pruebas y capturas de pantalla |
| `_herramientas/` | Scripts de mantenimiento del proyecto (ver abajo) |

## Qué contiene el manual

35 capítulos (401 secciones) en 8 partes; 30 guías paso a paso (309 pasos); 28 árboles de diagnóstico; biblioteca de 47 comandos G-code con nivel de riesgo y botón copiar; visor de 48 componentes en 4 vistas; calendario de mantenimiento con 58 actividades; bitácora; 68 datos por verificar; comparador de 13 materiales; descargas de 36 macros oficiales de Modix (paquete «V3-V4 IDEX Macros», individual o en ZIP); galería de 24 defectos; 34 herramientas y repuestos; 7 listas de verificación; 59 videos con QR; 334 imágenes oficiales catalogadas; 54 ilustraciones educativas; buscador (Ctrl+K) con sinónimos en español e inglés; asistente local; simulaciones educativas de Duet Web Control, malla de nivelación, modos IDEX y finales de carrera; modo claro y oscuro; marcadores, historial y progreso de lectura.

## Seguridad y privacidad

- El manual **no se conecta a la impresora**, no envía comandos, no activa calentadores ni mueve motores. Las simulaciones están rotuladas como tales. «Copiar» solo copia texto.
- No contiene direcciones IP, SSID, contraseñas ni credenciales. No usa cookies, analítica, rastreadores ni servicios externos (salvo YouTube al pulsar un video).
- Los datos que el usuario registra (bitácora, calendario, listas, datos por verificar, marcadores) se guardan **solo en el navegador** (localStorage, prefijo `mdx.`). Exporte respaldos JSON o CSV desde cada módulo.
- El dictado por voz del asistente es opcional y avisa que el navegador puede procesar el audio en servidores de su fabricante.

## Publicación en GitHub Pages (la realiza el responsable)

El manual está publicado por el responsable en el repositorio `MODIX_BIGMETER_V4_MANUAL`; la guía en PDF enlaza a `Manual-Modix-BigMeter-V4.html` de ese sitio. Para actualizarlo, reemplace los archivos del repositorio con el contenido de `MODIX_BIGMETER_V4_WEB_GitHubPages.zip`, sin cambiar el nombre de `Manual-Modix-BigMeter-V4.html` ni la estructura de carpetas.

Para una publicación nueva:

1. Cree el repositorio (se recomienda **privado** o confirmar antes la autorización de Modix: ver «Derechos»).
2. Suba el contenido de `MODIX_BIGMETER_V4_WEB_GitHubPages.zip` (equivale a `02_Manual_Interactivo/`) a la raíz del repositorio o a una carpeta.
3. En *Settings › Pages*, elija la rama y la carpeta. La página de entrada es `index.html`; `Manual-Modix-BigMeter-V4.html` es la misma página.
4. Todo usa rutas relativas y navegación por hash (`#/cap/...`), por lo que no hay errores 404 al navegar.
5. Conserve el archivo vacío `.nojekyll`: sin él, GitHub Pages omite los archivos que empiezan con guion bajo (`data/_base.js` y una miniatura de video) y el manual no carga.

### Acceso al manual web desde el PDF

`URL_MANUAL_WEB`, en `generar_pdf.py`, contiene la dirección del manual publicado. Al generar el PDF se dibuja en la portada, abajo a la derecha, un QR de 22 mm con el texto «Manual completo en línea»; en las demás páginas queda solo ese texto, en el pie a la derecha. Todo enlaza a esa dirección, que no se escribe en el documento. Para cambiarla:

```
cd _herramientas/pdf_resumen
py -I generar_pdf.py --url https://<usuario>.github.io/<repositorio>/Manual-Modix-BigMeter-V4.html
py -I verificar_acceso_pdf.py
```

(o edite `URL_MANUAL_WEB`). `verificar_acceso_pdf.py` decodifica el QR de la portada y prueba los enlaces de todas las páginas. Con `URL_MANUAL_WEB` vacía no se agrega ningún acceso.

## Herramientas de mantenimiento (`_herramientas/`)

Requieren Node.js 18+ y, para imágenes y PDF, Python 3 con Pillow y PyMuPDF, y Chrome o Edge.

| Script | Uso |
|---|---|
| `validar_datos.mjs [--estricto]` | Valida los datos: bloques, claves de imagen, enlaces internos, ids de guías, diagnósticos, comandos y videos, y textos prohibidos |
| `construir_imagenes.mjs --fuente <carpeta>` | Asigna códigos `MDX-###`, copia y optimiza imágenes (con `redimensionar.py`) y genera `data/photos.js` |
| `construir_descargas.py --fuente <zip>` | Incorpora el paquete de macros de Modix a `descargas/` y genera `data/descargas.js` (excluye los archivos de red con credenciales) |
| `construir_index.mjs` | Regenera `index.html` y `Manual-Modix-BigMeter-V4.html` con la lista de scripts |
| `construir_documentos.mjs` | Regenera los documentos de `01_Documentos`, `04_Videos_y_QR`, `06_Fuentes_y_Referencias` y los imprimibles de `05_PDF` |
| `descargar_miniaturas.mjs` | Descarga las miniaturas públicas de los videos |
| `pdf_resumen/generar_pdf.py` | Genera la guía resumida en PDF (índice con páginas reales, QR en la portada y enlace al manual web en todas las páginas) |
| `pdf_resumen/verificar_acceso_pdf.py` | Decodifica el QR de la portada del PDF (requiere OpenCV) y comprueba los enlaces de todas las páginas |
| `generar_docx.py` | Genera el documento editable a partir de la plantilla del PDF |
| `qa_navegador.mjs` | Prueba todas las rutas en un navegador sin interfaz y toma capturas |
| `evaluar_en_navegador.mjs` | Ejecuta un script de prueba dentro del manual (por ejemplo `pruebas/funcional_1.js` con `pruebas/funcional_2_recarga.js`, `pruebas/botones.js`, `pruebas/sin_vacios.js` o `pruebas/sin_avisos.js`) |
| `empaquetar.py` | Genera los archivos de entrega en `../ENTREGA` y comprueba que no incluyan datos sensibles |
| `FORMATO_DATOS.md` | Formato de los archivos de datos para editar o ampliar el contenido |

Para editar contenido: modifique `02_Manual_Interactivo/data/...`, ejecute `validar_datos.mjs` y, si agregó imágenes o archivos, los constructores correspondientes.

## Derechos

Textos e imágenes de origen © Modix Modular Technologies Ltd. y Duet3D, usados con fines internos de capacitación; la mayoría de las imágenes proceden del área de clientes de Modix (acceso autenticado). **Publicar el manual en un sitio público redistribuiría ese material: confirme la autorización de Modix o use un repositorio privado.** Los videos se enlazan a YouTube y no se redistribuyen. Logotipo institucional de la ACP: uso sujeto a las normas de identidad de la institución.

## Pendientes

Ver `07_Control_de_Calidad/Informe_Control_Calidad.md`: datos por verificar en el equipo, fotografías institucionales pendientes y limitaciones conocidas.
