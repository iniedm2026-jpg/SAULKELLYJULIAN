# Informe de control de calidad — Manual interactivo Modix BIG-Meter V4, versión 1.0

División de Ingeniería · Autoridad del Canal de Panamá · 3 de diciembre de 2026
Material de consulta interna. No es una publicación aprobada oficialmente por la ACP ni por Modix.

Este informe recoge **solo lo que se construyó y se probó**. Las cifras salen de los propios datos del manual (`_herramientas/salida/conteos.json`, generado por `construir_documentos.mjs`) y de las pruebas automáticas guardadas en `07_Control_de_Calidad/resultados/`.

## 1. Contenido real

| Elemento | Cantidad |
|---|---|
| Capítulos | **35** (en 8 partes), con 401 secciones |
| Procedimientos | **30 guías paso a paso** (309 pasos) y **73 procedimientos** dentro de los capítulos |
| Árboles de diagnóstico | 28 (309 nodos de pregunta o resultado) |
| Comandos G-code | 47 fichas con nivel de riesgo y botón copiar |
| Componentes | 48 en 4 vistas con puntos interactivos |
| Actividades de mantenimiento | 58 (calendario por frecuencia) |
| Datos por verificar | 68 |
| Materiales / defectos / herramientas y repuestos | 13 / 24 / 34 |
| Listas de verificación | 7 |
| Fotografías | **334** imágenes oficiales de Modix catalogadas con código `MDX-###` (316 de páginas de la V4; 18 de páginas generales de Modix, marcadas como «Referencial») |
| Ilustraciones educativas | 54 (esquemas SVG rotulados como ilustración, no como fotografía) |
| Videos | **59** enlazados a YouTube (50 de canales oficiales de Modix; 9 de terceros, identificados), con miniatura local y QR |
| Referencias | 167, por categoría, con URL y fecha de consulta |
| Descargas | 36 macros oficiales de Modix (paquete «V3-V4 IDEX Macros») y un ZIP con todas; 2 archivos de red del paquete excluidos por contener credenciales o crear una red propia |

## 2. Funciones implementadas

- Portada propia con logotipos de Modix y de la ACP y fotografía de la BIG-Meter publicada por Modix (`cdn.shopify.com/s/files/1/0789/2979/files/BIG-Meter-1024x660.jpg`, recortada por la derecha para no mostrar marcas de terceros); la misma foto en la portada del PDF, del DOCX y de `00_LEEME.html`, menú lateral por partes con filtro, índice completo, progreso de lectura, marcadores e historial.
- Buscador (Ctrl+K y página de resultados) sin acentos, con sinónimos en español e inglés (por ejemplo «sinfines» → husillos, «nozzle» → boquilla) y resaltado.
- Asistente local: responde con el capítulo o la sección más pertinente, avisos de seguridad, imágenes y enlaces relacionados; prioriza el diagnóstico cuando la pregunta describe un problema; lectura en voz alta y dictado opcional (con aviso de privacidad). No usa servicios externos.
- Visor de componentes con puntos interactivos; galería de defectos; comparador de materiales; galería de herramientas y repuestos.
- 28 árboles de diagnóstico con avance, retroceso y reinicio.
- Biblioteca de comandos G-code con riesgo, ejemplos y copia al portapapeles (no envía nada a la impresora).
- Guías paso a paso con reproductor (anterior/siguiente, teclado, lectura en voz alta).
- Calendario de mantenimiento con registro de la última ejecución, próxima fecha, estado (al día, próxima, vencida), exportación CSV y respaldo JSON.
- Bitácora: registrar, editar, eliminar (con confirmación), exportar CSV, respaldo y restauración JSON.
- «Datos por verificar»: marcar como revisado y anotar el valor encontrado en el equipo.
- Videos con miniatura local: el reproductor de YouTube (dominio sin cookies) solo se carga al pulsar; cada video tiene QR y enlace.
- Simulaciones educativas rotuladas: Duet Web Control (la consola no envía comandos), malla de nivelación, modos IDEX y finales de carrera (M119).
- Modo claro, oscuro y automático; diseño adaptable a escritorio, tableta y celular; impresión de capítulos.
- Respaldo general (todas las anotaciones) y restauración con validación del archivo.
- Descargas de Modix: 36 macros oficiales por carpeta, con descripción, nivel (operador o técnico), riesgo, tamaño, SHA-256, vista del contenido, descarga individual y ZIP completo; también aparecen en el buscador.
- Sin recuadros vacíos: el manual no muestra marcadores de «fotografía pendiente»; los pasos sin foto oficial se presentan solo con texto, los defectos sin foto solo con su ilustración y las guías sin duración documentada no muestran ese campo. Las fotografías por tomar se gestionan aparte en `01_Documentos/03_Checklist_Imagenes.html`.
- Los imprimibles en PDF y las tarjetas QR que enlaza el manual están dentro de la carpeta web (`documentos/`), por lo que también funcionan en GitHub Pages.
- Aviso claro si el HTML se abre sin sus carpetas `assets/` y `data/`.

## 3. Pruebas realizadas

Navegador: Microsoft Edge 158 (motor Chromium) sin interfaz, perfil temporal vacío que se borra al terminar, abriendo el manual desde disco (`file://`). Herramientas: Node.js 26, Python 3.12, PyMuPDF 1.27.

| # | Prueba | Método | Resultado |
|---|---|---|---|
| 1 | Validación de los datos | `validar_datos.mjs --estricto`: bloques, claves de imagen, enlaces internos, ids de guías, diagnósticos, comandos y videos, textos prohibidos | 0 errores; 66 avisos «paso sin imagen» (fotografías institucionales pendientes) |
| 2 | Todas las rutas a cuatro anchos | `qa_navegador.mjs`: 162 rutas (inicio, índice, 35 capítulos, 30 guías, 28 diagnósticos, 47 comandos y todos los módulos) a 1440, 1024, 768 y 390 px | **648 cargas: 0 errores de JavaScript, 0 recursos o imágenes rotas, 0 vistas con error, 0 desbordes horizontales** |
| 3 | Pruebas funcionales | `pruebas/funcional_1.js` + recarga con `funcional_2_recarga.js`, a 1440 y 390 px | **49 de 49 comprobaciones correctas en cada ancho**, más 6 tras recargar (ver detalle abajo) |
| 4 | Botones sin funcionamiento | `pruebas/botones.js`: pulsa cada tipo de botón, casilla o selector visible en 29 vistas y comprueba que produce un efecto | 296 controles probados. 0 botones sin función. 10 sin efecto visible, todos justificados: «Anterior»/«Atrás» desactivados en el primer paso, los cuatro «Restaurar» abren el selector de archivos (la restauración se probó aparte), dos listas desplegables y el botón «Guardar» de un formulario vacío (validación del navegador), y una casilla que guarda su estado sin cambiar la página |
| 5 | Persistencia | Registro en calendario, bitácora, datos por verificar y marcadores; recarga de la página | Los datos se conservan |
| 6 | Respaldo y restauración | Exportación JSON del respaldo; restauración de un respaldo válido con confirmación | Correcto (el selector de archivos del sistema se sustituyó en la prueba por la lectura directa del archivo) |
| 7 | Búsqueda | «sinfines», «no sale filamento», «ZC0», «m18», «calibracion bltouch» (sin acento), «nozzle» | Resultados pertinentes en todos los casos |
| 8 | Asistente | 19 preguntas de operación, mantenimiento y fallas, y una ajena al tema | Respuestas pertinentes; la pregunta ajena responde «Sin coincidencias» |
| 9 | HTML abierto sin sus carpetas | Copia suelta de `Manual-Modix-BigMeter-V4.html` | Muestra el aviso «Faltan los archivos del manual» |
| 10 | Revisión visual | 36 capturas (9 vistas × 4 anchos) en `capturas/`, revisadas una a una; además diagnóstico, guía, componentes, calendario y asistente | Sin cortes ni solapamientos; se corrigieron la unión de la foto de portada, una nota del calendario que mostraba código y textos que se juntaban |
| 11 | Seguridad y datos sensibles | Búsqueda en todos los archivos publicables de direcciones IP, correos, rutas personales, perfiles de navegador, contraseñas y SSID | Sin IP ni credenciales (solo marcadores genéricos «NombreDeRed», «ContraseñaDeRed»); único correo: el público de soporte de Modix; ninguna ruta personal; la carpeta del perfil de Edge no forma parte del proyecto. El empaquetador repite esta revisión y se detiene si encuentra algo |
| 12 | Política de contenido (CSP) | `connect-src 'none'`, `object-src 'none'`, solo `youtube-nocookie.com` en marcos | Sin errores de CSP en ninguna ruta; el manual no hace peticiones de red salvo al abrir un video |
| 13 | Descargas | `pruebas/descargas.js` a 1440 y 390 px; comprobación en disco | 36 filas y 37 enlaces de descarga; los 36 archivos y el ZIP coinciden con su SHA-256; vista del contenido, filtro, buscador y enlace desde el capítulo 33 funcionan; sin contraseñas ni direcciones IP |
| 14 | Sin recuadros vacíos | `pruebas/sin_vacios.js`: 54 vistas, los 339 pasos y comprobaciones de las 30 guías y las 24 fichas de defectos, a 1440 y 390 px | Ningún marcador de foto pendiente, recuadro vacío, «No indicado» ni enlace fuera de la carpeta web |
| 15 | Imprimibles | Calendario (6 páginas), listas de operación (2) y formato de bitácora (2) renderizados y revisados página a página | Correctos |
| 16 | Avisos retirados | `pruebas/sin_avisos.js` a 1440 y 390 px: portada, recuadro final de inicio, pie de 7 vistas y menú lateral | Sin el aviso de portada ni el recuadro de funcionamiento sin conexión; pie «Manual interactivo Modix BIG-Meter V4 · División de Ingeniería · v1.0»; Referencias conserva sus atribuciones |

Detalle de la prueba funcional (los resultados completos están en `resultados/pruebas_funcionales_1440.txt` y `_390.txt`): sinónimos y búsqueda sin acentos; paleta Ctrl+K (abre, resultados, resaltado, Enter navega); guía (avanza, retrocede, teclado); diagnóstico (llega a un resultado, atrás, reiniciar); ficha de comando, copiar con aviso y leyenda «no envía comandos»; calendario (registra, calcula la próxima fecha y el estado, CSV, respaldo); bitácora (guarda, edita, confirma y elimina, CSV); datos por verificar; ciclo de tema claro/oscuro/automático; video (ventana, el reproductor no carga hasta pulsar, QR, enlace); ampliación de imagen (abre, cierra); componente; comparación de materiales; ficha de defecto; las cuatro simulaciones (la consola de DWC responde «No enviado»); asistente; marcadores; historial; filtro del menú; ruta inexistente con mensaje controlado.

## 4. Guía resumida en PDF

`05_PDF/Manual_Modix_BIG_Meter_V4_Guia_Resumida.pdf` — carta, **41 páginas**, 22 secciones, generado con `pdf_resumen/generar_pdf.py` (Chrome sin interfaz + PyMuPDF).

| Comprobación | Resultado |
|---|---|
| Revisión visual | Las 41 páginas se renderizaron y se revisaron una a una (hojas de contacto); ninguna página queda casi vacía |
| Portada | Logotipos de la ACP y de Modix, título, datos de configuración, foto oficial, fecha y versión |
| Índice | Números de página reales, calculados del propio PDF; índice navegable (marcadores) de las 22 secciones |
| Cambios de la actualización | Se retiraron la nota de portada y el recuadro «Control del documento». El número de página pasó al centro del pie para dejar a la derecha el enlace al manual web; márgenes y paginación originales (41 páginas; índice recalculado) |
| Imágenes | 36 fotografías oficiales con su código `MDX-###` y «© Modix», más la foto de portada, sin deformar; 10 ilustraciones rotuladas «ILUSTRACIÓN» |
| Tablas, márgenes, numeración | Completas, sin contenido cortado; encabezado y pie «Página N de 41» en todas las páginas interiores |
| Advertencias | Recuadros de peligro, advertencia, precaución, información y nota visibles |
| Referencias | Sección 22 por categoría, con dirección completa, versión, sección relacionada y fecha de consulta. Las 142 direcciones son hipervínculos activos (documentación de Modix, Duet3D, fabricantes y videos); el índice tiene además 22 enlaces internos |
| **Acceso al manual web** | **Portada:** QR vectorial de 22 mm con margen blanco y el texto «Manual completo en línea», abajo a la derecha; ambos son hipervínculos al manual publicado. **Páginas 2 a 41:** solo el texto «Manual completo en línea», enlazado, en el pie a la derecha y en la misma posición. `verificar_acceso_pdf.py`: el QR de la portada decodifica (OpenCV) exactamente la dirección indicada; ninguna otra página tiene QR; el texto enlaza a la dirección en las 41 páginas; la dirección, el dominio y el nombre del archivo no aparecen escritos en el PDF |

## 5. Documento editable

`05_PDF/Manual_Modix_BIG_Meter_V4_Editable.docx` — generado con `generar_docx.py` desde la misma plantilla del PDF (49 imágenes: 36 fotografías, foto de portada, 2 logotipos y 10 ilustraciones convertidas a PNG; 46 tablas; 29 recuadros de aviso; índice como campo de Word). Se abrió en Microsoft Word y se actualizó el índice: **77 páginas**, sin errores de apertura. Refleja los mismos retiros que el PDF (nota de portada y «Control del documento»); el QR de acceso es propio del PDF. El diseño es más sencillo que el del PDF (pensado para editar el texto).

## 6. Datos pendientes de verificar en el equipo

El manual marca **68 datos** (módulo «Datos por verificar» y `01_Documentos/05_Datos_Tecnicos_Por_Verificar.csv`): 23 deben confirmarse en el equipo instalado, 13 proceden de Modix, 5 de Duet3D y 5 de fabricantes de componentes pero requieren confirmación de aplicación, 6 son recomendaciones propuestas para la ACP, 8 son opcionales y 8 corresponden a tareas del técnico autorizado. Los 23 que requieren revisar el equipo:

Modelo y revisión de la placa principal · placa Duex 5 · versión de RepRapFirmware instalada · versión de Duet Web Control · modelo y firmware de la PanelDue · configuración eléctrica de la instalación · zonas y potencia de la cama (discrepancia entre 1370 W y 3 × 1000 W en las fuentes) · temperatura máxima de la cama (discrepancia 110 °C / 120 °C) · si el paro de emergencia corta el calentador de la cama · aplicabilidad de M140/M190 · comportamiento de la cama con los motores Z sin energía · tipo de cabezal · diámetro y material de las boquillas · presencia y configuración del IDEX · herramienta de calibración IDEX automática o «puck» · conectores ZC0 y ZC1 tras instalar la herramienta IDEX · sensores de filamento · finales de carrera · detector de choque · macros instaladas · laminador usado en el taller · superficie de impresión · diámetro de filamento configurado en el laminador.

## 7. Fotografías institucionales pendientes

**131** lugares donde convendría una foto propia del equipo de la ACP (lista y registro en `01_Documentos/03_Checklist_Imagenes.html`; en el manual no se muestran como recuadros vacíos): 40 en capítulos, 66 pasos de guía sin imagen, 20 defectos que solo tienen ilustración, 1 componente y 4 herramientas sin foto propia. Las fotos deben tomarse en el equipo de la ACP, con la máquina apagada y fría, sin abrir cubiertas eléctricas y sin mostrar datos de red, etiquetas de activos ni personas.

## 8. Limitaciones encontradas

- **Navegadores y dispositivos:** las pruebas automáticas se hicieron en Edge (Chromium) con emulación de celular a 390 px. No se probó en Firefox, Safari ni en teléfonos o tabletas físicos.
- **Validación en el equipo:** ninguna guía se ha ejecutado aún en la impresora de la ACP; el registro para hacerlo está en `01_Documentos/08_Revision_Guias_Paso_a_Paso.html`.
- **Pinout y conexiones:** no se documenta ningún pinout ni conexión que no esté en una fuente oficial; los conectores ZC0/ZC1 con la herramienta IDEX quedan «POR VERIFICAR EN EL EQUIPO».
- **Discrepancias en las fuentes:** potencia y temperatura máxima de la cama (ver sección 6 y `01_Documentos/06_Investigacion_Tecnica.md`).
- **Derechos de las imágenes:** las 334 fotografías son © Modix y la mayoría proceden del área de clientes (acceso autenticado). Se usan con fines internos de capacitación. Publicar el manual en un sitio público requiere la autorización de Modix o un repositorio privado.
- **Macros descargables:** son de 2023 (generadas para la configuración Modix 3.4.x); antes de instalarlas hay que confirmar que coinciden con la configuración y el firmware instalados (RRF 3.5.3). Al abrir el manual desde disco, el navegador puede mostrar una macro como texto en lugar de descargarla; el ZIP siempre se descarga.
- **Videos:** necesitan internet; los identificadores de YouTube se comprobaron descargando sus miniaturas públicas (59 de 59). No se descargó ni redistribuye ningún video.
- **Selector de archivos y dictado:** la restauración se probó con la lectura directa de un archivo, no con el diálogo del sistema; el dictado por voz depende del navegador y no se probó (requiere micrófono).
- **Tamaño:** el manual web ocupa unos 40 MB, casi todo imágenes (copias web de hasta 1200 px).
- **Versión de firmware:** el manual se basa en RepRapFirmware 3.5.3, la versión que Modix indica como soportada; no se recomienda actualizar a 3.6.x sin indicación de Modix.

## 9. Evidencias

- `capturas/`: 36 capturas reales (inicio, capítulo de husillos, guía de carga en T1, diagnóstico, comando M119, componentes, calendario, asistente y descargas) a 1440, 1024, 768 y 390 px.
- `resultados/pruebas_funcionales_1440.txt`, `resultados/pruebas_funcionales_390.txt`, `resultados/prueba_botones_1440.json`, `resultados/qa_rutas_4_anchos.json`.
- `Checklist_Revision_Pruebas.html`: pruebas realizadas y revisiones manuales pendientes, con casillas para el revisor.
- Scripts reproducibles en `_herramientas/` (ver `LEEME.md`).
