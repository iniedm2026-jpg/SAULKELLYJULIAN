# Informe de control de calidad — Manual Formlabs Form 4

Versión 1.0 · Fecha de la prueba automática: 2026-12-04 21:10 (UTC) · División de Ingeniería, Autoridad del Canal de Panamá

Este informe se genera con `_herramientas/generar_informe_qc.py` a partir de los resultados reales de `qc_navegador.json` y `qc_contenido.json`.

## 1. Resumen

| Prueba | Resultado | Estado |
|---|---|---|
| Rutas del manual abiertas en Chrome sin interfaz | 139 rutas: 0 con errores, 0 excepciones, 0 imágenes rotas, 0 páginas vacías | Correcto |
| Capturas de pantalla | 70 capturas (390 px: 14, 768 px: 14, 1024 px: 14, 1440 px: 14, 1920 px: 14) | Correcto |
| Términos de otros equipos o tecnologías (Bambu, H2S, FDM, láser, boquilla, AMS…) y marcadores provisionales | 0 coincidencias | Correcto |
| Datos sensibles (IPv4, credenciales, rutas de red) | 0 coincidencias | Correcto |
| Reglas de seguridad (IPA en la piel, desagüe, destilación, herramientas metálicas) | 2 frases señaladas para revisión manual | Revisado (ver 4.3) |
| Dominios de las URL de los entregables | 326 URL únicas; 0 fuera de Formlabs/YouTube | Correcto |
| Enlaces al futuro manual web en PDF y DOCX | ninguno | Correcto |
| Enlaces relativos (00_LEEME, LEEME, 01_Documentos) | 492 comprobados, 0 rotos | Correcto |
| Enlaces externos (referencias, videos, páginas de origen) | 272 comprobados, 272 correctos, 0 con problema | Correcto |
| Privacidad del código (sección 53) | sin fetch/XHR, WebSocket, cookies ni rastreadores; localStorage con prefijo `fl4.` | Correcto |

## 2. Prueba automática del manual (`qc_navegador.js`)

Se abrió cada ruta en Chrome sin interfaz (perfil temporal, caché desactivada), registrando excepciones, errores de consola, recursos fallidos, imágenes rotas y páginas sin contenido.

| Tipo de ruta | Rutas |
|---|---|
| guía | 46 |
| capítulo | 35 |
| diagnóstico | 30 |
| módulo o página | 23 |
| asistente | 5 |

Incluye los 35 capítulos, las 46 guías, los 30 árboles de diagnóstico, todos los módulos, consultas del asistente y la página «no encontrada». Las capturas (escritorio de 1920, 1440 y 1024 px; tableta de 768 px; móvil de 390 px; modo oscuro) están en `capturas/`.

### 2.1 Compatibilidad con navegadores (sección 52)

| Navegador | Prueba | Resultado |
|---|---|---|
| Google Chrome | Automática: todas las rutas y capturas | 139 rutas; 0 con errores, 0 excepciones, 0 imágenes rotas |
| Microsoft Edge | Automática: todas las rutas, sin capturas | 139 rutas; 0 con errores, 0 excepciones, 0 imágenes rotas |
| Mozilla Firefox | Capturas sin interfaz de rutas representativas, con una copia de prueba que muestra en pantalla cualquier error de JavaScript o recurso fallido | 7 rutas: inicio, capítulo 11, guía de la release texture, calendario de mantenimiento, asistente, catálogo de resinas y diagnóstico. Además, el mapa de componentes en sus dos vistas con numeración oficial. Tras añadir imágenes complementarias, ilustraciones y el nuevo buscador se repitió con 8 rutas: inicio, mensajes de error, guía «Limpiar el tanque», defectos, mantenimiento, herramientas, diagnóstico y capítulo 18. Sin errores; contenido e imágenes completos. No se recorrieron todas las rutas en Firefox. |

El manual funciona con doble clic (`file://`) en los tres navegadores, porque no usa `fetch` ni módulos ES y los datos se cargan como scripts. Si una política institucional bloquea los archivos locales, se puede servir la carpeta con cualquier servidor estático local; el paso a paso está en `LEEME.md`.

## 3. Revisión visual

- **Manual interactivo:** portada con logotipos ACP y Formlabs, identidad ámbar, menú lateral, buscador, asistente, capítulos, guías con modo taller, mapa de componentes, materiales, mantenimiento, registros y modo oscuro, en escritorio y móvil.
- **Guía resumida (PDF):** portada, índice con números de página reales, encabezados ámbar, tablas con títulos oscuros y filas alternas, fotografías, diagrama LFD, avisos, listas de verificación, procedimientos numerados y columnas. Sin enlaces ni QR al manual web.
- **DOCX:** renderizado con Microsoft Word: portada, índice automático actualizado, estilos de título, tablas con encabezado repetido, avisos y pie con «Página X de Y».
- **Calendario, listas de verificación y formatos:** revisión página a página de la primera y última página de cada PDF.
- **Documentos HTML de 01_Documentos:** índice, lista maestra, checklist de fotografías y tarjetas QR.

## 4. Contenido

### 4.1 Términos no permitidos y datos sensibles

Se revisaron 41 archivos: datos y código del manual, documentos, LEEME, lista de videos, referencias, y el texto de los PDF y del DOCX. Sin coincidencias.

### 4.2 Menciones de Form 3

82 menciones, todas contextuales. Son de cuatro tipos:

- exclusión del alcance (incluida la nota sobre la imagen retirada por mostrar un cartucho de Form 2/Form 3);
- materiales cuya certificación se obtuvo en impresoras Form 3 (Flame Retardant Resin, UL 94, por verificar);
- accesorios incompatibles;
- artículos oficiales que cubren varias generaciones.

Ningún procedimiento de Form 3 se presenta como de la Form 4.

### 4.3 Frases señaladas por las reglas de seguridad

- *IPA sobre la piel sin negación* — `02_Manual_Interactivo\data\chapters.js`: «1 para contacto con la piel: las condiciones ambientales y el diseño (paredes gruesas o zonas donde se acumula IPA) pueden requerir más tiempo de secado [oficial]",». **Revisado:** se refiere a piezas que estarán en contacto con la piel (lavado o secado), no a aplicar IPA sobre la piel; es correcto.
- *IPA sobre la piel sin negación* — `02_Manual_Interactivo\data\washcure.js`: «Si las piezas se usarán en contacto con la piel, deben lavarse con IPA ≥99 % en una Form Wash/Form Wash L durante 20 minutos». **Revisado:** se refiere a piezas que estarán en contacto con la piel (lavado o secado), no a aplicar IPA sobre la piel; es correcto.

Las reglas confirmadas en el contenido son las siguientes:

- La piel se limpia con agua y jabón, nunca con IPA.
- No se vierte resina ni solvente por el desagüe.
- La resina curada no se considera automáticamente un residuo ordinario.
- No se destila IPA en casa; solo se mencionan sistemas comerciales.
- No se usan herramientas metálicas sobre la película.
- No hay una vida útil universal del tanque.
- No hay valores universales de lavado ni de curado: se usa la tabla oficial de cada material.
- Se lubrica solo el tornillo del eje Z, con el lubricante oficial.

### 4.4 Enlaces

- PDF y DOCX: Calendario_Mantenimiento.pdf: 0 enlaces (—); Checklist_Operacion.pdf: 0 enlaces (—); Formatos_Registro.pdf: 0 enlaces (—); Manual_Formlabs_Form_4_Guia_Resumida.pdf: 283 enlaces (formlabs.com 208, media.formlabs.com 51, www.youtube.com 24); Manual_Formlabs_Form_4_Editable.docx: 283 enlaces (formlabs.com 208, media.formlabs.com 51, www.youtube.com 24).
- Ningún PDF ni DOCX enlaza o muestra un QR hacia el futuro manual web. La plantilla queda preparada: variable `FL4_URL_MANUAL` en el PDF y marcadores en el DOCX.
- Enlaces externos: 272 comprobados, 272 correctos.
  - Corregidos en esta revisión: dos direcciones de especificaciones de la Form 4 que devolvían 404 (`/3d-printers/form-4/tech-specs/` y `/global/3d-printers/form-4/tech-specs/`). Se reemplazaron por la página oficial vigente, `https://formlabs.com/3d-printers/resin/tech-specs/`.

### 4.5 Cobertura de imágenes

Elementos que muestran una imagen (oficial de Formlabs, institucional o ilustración propia). En los pasos con fotografía institucional pendiente se cuenta la imagen oficial de referencia que se muestra mientras tanto.

| Contenido | Con imagen |
|---|---|
| Componentes | 31 de 31 |
| Resinas | 32 de 32 |
| Defectos | 24 de 24 |
| Mensajes de error | 90 de 90 |
| Herramientas y consumibles | 62 de 62 |
| Diagnósticos | 30 de 30 |
| Tareas de mantenimiento | 75 de 75 |
| Pasos de guía | 489 de 489 |
| Secciones de capítulo | 289 de 312 |

- Fotografías institucionales pendientes: 253. Con imagen oficial de referencia del mismo paso: 158. Con la imagen general de su guía, rotulada «no muestra este paso»: 95.
- Ilustraciones propias (esquemas educativos, leyenda «no es una fotografía»): 21. Se usan solo donde no existe una imagen oficial adecuada.
- Las secciones sin imagen son administrativas o de texto (registros, soporte, niveles de autorización, discrepancias de fuentes) y no tienen una imagen oficial pertinente.
- Cada imagen nueva se revisó a la vista. Se descartaron las que mostraban otra generación (Form 2/Form 3, Form Wash de 1.ª generación) o PreForm con una impresora de otra generación. Se retiraron dos imágenes que ya estaban en el manual: un cartucho de Form 2/Form 3 (C04-06) y una foto mal descrita como lámina de limpieza (C16-05).

### 4.6 Buscador y asistente

- Índice invertido con ponderación BM25F (título, alias y texto), raíces en español, sinónimos y expresiones coloquiales («no se pega», «no prende», «cable de red»), autocompletado del último término y corrección de errores de escritura por fonética y distancia de edición.
- Códigos de error exactos (por ejemplo, 1.1.17) al primer puesto; filtros por tipo, «mejor resultado» con imagen, resaltado de términos y búsquedas recientes guardadas solo en este navegador.
- El asistente combina sus conceptos con la misma relevancia del buscador e incluye las tablas de lavado y curado.
- Prueba de consultas (Chrome): «mesclador no detectado» → corrige a «mezclador»; «1.1.17» → el error en primer lugar; «wifi» → guía de Wi-Fi; «como limpio el tanque» → guía «Limpiar el tanque»; «cuanto tiempo lavo tough 2000» → tabla de lavado y curado de Tough 2000. Índice en unos 100 ms; cada consulta en menos de 10 ms.

## 5. Privacidad y límites del manual (sección 53)

| Comprobación | Resultado |
|---|---|
| Llamadas de red en el código (fetch, XMLHttpRequest) | ninguna |
| WebSocket o sendBeacon | ninguno |
| Cookies | no se usan |
| Rastreadores o analítica | ninguno |
| Scripts u hojas de estilo externos en index.html | ninguno (todo es local: fuentes, iconos, QR) |
| Almacenamiento | localStorage con prefijo `fl4.` (respaldo y borrado desde «Acerca del manual»); no se sincroniza entre computadoras |
| Dominios presentes en el código | www.youtube-nocookie.com (1), formlabs.com (1) |
| Conexión con la impresora, envío de trabajos, IP, números de serie, contraseñas | no existe ninguna función de este tipo |

Los videos se reproducen solo cuando el usuario los abre, en un reproductor `youtube-nocookie.com`, y requieren internet.

## 6. Entregables verificados

| Archivo | Tamaño | Páginas |
|---|---|---|
| `05_PDF/Calendario_Mantenimiento.pdf` | 446 KB | 8 |
| `05_PDF/Checklist_Operacion.pdf` | 256 KB | 4 |
| `05_PDF/Formatos_Registro.pdf` | 268 KB | 3 |
| `05_PDF/Manual_Formlabs_Form_4_Editable.docx` | 3.6 MB |  |
| `05_PDF/Manual_Formlabs_Form_4_Guia_Resumida.pdf` | 6.6 MB | 63 |
| `02_Manual_Interactivo/` | 35 MB | — |
| `03_Imagenes_Formlabs/` | 345 MB | — |

| Contenido del manual | Cantidad |
|---|---|
| Capítulos / secciones | 35 / 312 |
| Guías / pasos | 46 / 489 |
| Imágenes registradas | 622 (oficiales 346, de ellas 41 animaciones; ilustraciones propias 21; pendientes 253; logotipos 2) |
| Videos oficiales | 49 |
| Referencias | 221 |
| Materiales / combinaciones de lavado y curado | 32 / 69 |
| Errores / defectos / diagnósticos | 90 / 24 / 30 |
| Componentes / herramientas | 31 / 62 |
| Tareas de mantenimiento / datos por verificar | 75 / 57 |

## 7. Pendientes y limitaciones conocidas

- **253 fotografías institucionales pendientes.** Mientras tanto se muestra una imagen oficial de referencia del paso (158) o la imagen general de la guía (95), con la marca de foto pendiente y su código.
- **Datos «por verificar».** Están marcados como tales en el manual y en `01_Documentos/05_Datos_Por_Verificar.csv`.
- **Puntos del mapa de componentes.** En las dos vistas con numeración oficial (vista general y vista posterior), los puntos están sobre los números de la imagen de la Quick Start Guide y llevan esa misma numeración. En las otras tres vistas (interior, tanque y mezclador, unidad óptica) los puntos son aproximados; se pueden ajustar desde el propio mapa con «Ajustar puntos».
- **Videos.** Requieren internet.
- **Animaciones no descargadas.** Dos animaciones oficiales del Form Wash no estaban disponibles.
- **Tamaño del paquete completo.** Las animaciones originales MP4 de `03_Imagenes_Formlabs/` ocupan unos 230 MB. El manual web usa copias optimizadas.
- **Accesibilidad sin auditar.** No se ejecutó una auditoría formal de accesibilidad ni se midió el contraste. El manual usa controles nativos y etiquetas ARIA en los botones de icono.

## 8. Cómo repetir las pruebas

```bat
cd _herramientas
node qc_navegador.js --capturas
py -I qc_contenido.py
py -I generar_informe_qc.py
```

Prueba opcional en Microsoft Edge (antes de generar el informe), en una consola aparte:

```bat
cd _herramientas
set "FL4_NAVEGADOR=C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
set FL4_QC_SALIDA=qc_edge.json
node qc_navegador.js
```
