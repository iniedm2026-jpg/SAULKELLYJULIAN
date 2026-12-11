# Manual Formlabs Form 4: paquete del manual interactivo

**División de Ingeniería · Autoridad del Canal de Panamá**
Versión 1.0 · diciembre de 2026 · Material de consulta interna

Este paquete reúne la documentación de operación y mantenimiento de la impresora de resina **Formlabs Form 4** (tecnología Low Force Display™), con Form Wash, Form Cure y PreForm. Todo el contenido se elaboró a partir de la documentación oficial de Formlabs. No constituye aprobación institucional ni del fabricante. Ante una discrepancia, prevalece la documentación oficial vigente. Las «recomendaciones ACP» son propuestas pendientes de aprobación.

> **Estado de publicación:** el proyecto **no se ha publicado**. Ni el manual web, ni el PDF, ni el DOCX contienen enlaces o códigos QR hacia el futuro manual web. Más abajo se explica cómo agregar ese enlace después.

---

## 1. Cómo abrir el manual interactivo

1. Abra `02_Manual_Interactivo/index.html` (o su copia `Manual-Formlabs-Form-4.html`) con doble clic en Chrome, Edge o Firefox.
2. No requiere instalación, servidor ni internet. Solo los videos de YouTube necesitan conexión.
3. Para buscar, use el cuadro superior o `Ctrl + K`. El buscador tolera errores de escritura («mesclador»), entiende sinónimos y frases coloquiales («no se pega», «no prende») y lleva los códigos de error exactos (por ejemplo, 1.1.17) al primer puesto. El asistente responde con el contenido documentado del manual; no usa inteligencia artificial en línea.

**Si el navegador no permite abrir archivos locales.** Algunas políticas institucionales restringen las páginas `file://`. En ese caso, sirva la carpeta solo en el propio equipo con un servidor estático local; por ejemplo, con Python instalado:

```bat
cd 02_Manual_Interactivo
py -m http.server 8000 --bind 127.0.0.1
```

Luego abra `http://127.0.0.1:8000/` en el navegador. El servidor solo es accesible desde ese equipo y se detiene con `Ctrl + C`. Los datos guardados en `file://` y en `http://127.0.0.1:8000` son independientes, así que use «Exportar respaldo» e «Importar respaldo» si cambia de modo. Si el equipo no permite instalar o ejecutar Python, consulte a Tecnología de la Información.

### Datos guardados en el navegador

El progreso, los marcadores, la bitácora, el inventario de resinas, el control de tanques, el calendario y las listas de verificación se guardan en el almacenamiento local del navegador (`localStorage`, claves `fl4.*`).

- **No se sincronizan** entre computadoras, navegadores ni usuarios.
- Si se borran los datos del navegador, se pierden.
- Para conservarlos o moverlos, use **Acerca del manual → Exportar respaldo (JSON)** e **Importar respaldo**. Cada registro tiene además su propia exportación a CSV o JSON.

### Privacidad y seguridad

El manual **no** se conecta con la impresora, no ejecuta trabajos, no modifica configuraciones y no envía datos. Tampoco usa cookies, rastreadores ni perfiles de navegador. No contiene direcciones IP, contraseñas, nombres de redes internas ni números de serie, y no recomienda habilitar el acceso remoto o la nube sin autorización.

---

## 2. Contenido del paquete

| Carpeta o archivo | Contenido |
|---|---|
| `00_LEEME.html` | Página de inicio del paquete, con enlaces a todos los entregables |
| `01_Documentos/` | Índice completo, lista maestra de imágenes (622), checklist de fotografías (253 pendientes, con su imagen de referencia), guía de imágenes y fuentes, datos por verificar (CSV), investigación técnica, tarjetas QR de videos |
| `02_Manual_Interactivo/` | Aplicación web estática: 35 capítulos, 312 secciones, 46 guías paso a paso (489 pasos) y módulos interactivos |
| `03_Imagenes_Formlabs/` | Originales de las imágenes oficiales (incluye 41 animaciones MP4, unos 255 MB), ilustraciones propias (`90_Ilustraciones/`) y carpetas para las fotografías institucionales |
| `04_Videos_y_QR/` | Lista de 49 videos oficiales (CSV y MD) y sus 49 códigos QR en PNG |
| `05_PDF/` | Guía resumida (PDF, 63 páginas), versión editable (DOCX), calendario de mantenimiento, listas de verificación y formatos de registro |
| `06_Fuentes_y_Referencias/` | `Referencias.md` (221 referencias), 7 SDS y 24 TDS en PDF, y 246 copias de texto de artículos oficiales |
| `07_Control_de_Calidad/` | Informe de control de calidad, resultados de la prueba automática y capturas de escritorio y móvil |
| `_herramientas/` | Scripts que regeneran todo el paquete a partir del contenido verificado |

### Manual interactivo: módulos

Mapa de componentes · catálogo y comparador de 32 materiales · tabla oficial de lavado y curado (69 combinaciones) · galería de 24 defectos · 30 casos de diagnóstico interactivo · biblioteca de 90 mensajes de error · 62 herramientas, consumibles y repuestos · guías paso a paso con modo taller · videoteca (49 videos) · asistente de consulta · calendario de mantenimiento (75 tareas) con historial · 4 listas de verificación · inventario de resinas · control de tanques · bitácora con estadísticas locales · datos por verificar · ficha técnica · marcadores · modo oscuro · impresión por capítulo o guía.

### Etiquetas de origen

Cada dato lleva una etiqueta que indica su origen:

| Etiqueta | Origen |
|---|---|
| Oficial | Documentación oficial de Formlabs |
| SDS / TDS | Hoja de datos de seguridad o técnicos |
| Recomendación ACP | Propuesta institucional, aún no aprobada |
| Opcional | Práctica recomendada no obligatoria |
| Por verificar | Dato que debe confirmarse en el equipo o con el fabricante |
| Técnico autorizado | Tarea que no deben realizar los operadores |

---

## 3. Documentos imprimibles (`05_PDF/`)

| Archivo | Descripción |
|---|---|
| `Manual_Formlabs_Form_4_Guia_Resumida.pdf` | Guía resumida de operación y mantenimiento: 31 secciones, 63 páginas, carta |
| `Manual_Formlabs_Form_4_Editable.docx` | La misma guía en Word, con estilos, índice automático, encabezado y pie |
| `Calendario_Mantenimiento.pdf` | Programa oficial y propuestas ACP, con columnas para registrar fechas, responsable y estado, más un registro de ejecución |
| `Checklist_Operacion.pdf` | Listas de verificación: antes de imprimir, después de imprimir, lavado y curado, seguridad |
| `Formatos_Registro.pdf` | Formatos en papel de bitácora, inventario de resinas y control de tanques |

---

## 4. Agregar más adelante el enlace del manual web

Cuando el manual esté publicado y se disponga de la URL definitiva:

- **PDF:** defina la variable de entorno y vuelva a generar la guía. El enlace aparece **solo** en un recuadro de la portada y otro en el cierre, nunca en el pie de página.

  ```bat
  set FL4_URL_MANUAL=<URL definitiva del manual publicado>
  py -I _herramientas\pdf_guia\generar_pdf.py
  ```

- **DOCX:** el documento contiene dos marcadores invisibles, `EnlaceManualWeb_Portada` y `EnlaceManualWeb_Cierre`. Para usarlos, en Word vaya a **Insertar → Marcador**, seleccione uno, pulse **Ir a** y luego **Insertar → Vínculo**.
- No agregue el enlace en los pies de página ni lo repita en cada página.

## 5. Publicación posterior en GitHub Pages

`FORMLABS_FORM_4_GITHUB_PAGES.zip` contiene exactamente el contenido de `02_Manual_Interactivo/` (con `index.html` en la raíz). Todas las rutas son relativas y no hay un paso de compilación.

Para publicarlo:

1. Descomprima el ZIP en la raíz de un repositorio, o en la carpeta `docs/`.
2. En el repositorio, active **Settings → Pages**, con la rama y la carpeta correspondientes.

El sitio funciona en una subruta (`usuario.github.io/repositorio/`).

---

## 6. Mantenimiento del paquete (`_herramientas/`)

| Paso | Comando (desde `_herramientas/`) |
|---|---|
| Regenerar los datos del manual a partir del contenido verificado | `node importar.js contenido_fuente --sin-descarga` |
| Optimizar las imágenes nuevas | `py -I optimizar_imagenes.py` |
| Incorporar fotografías institucionales | `py -I incorporar_fotos.py` (use `--simular` para ver primero qué se incorporaría) |
| Guía resumida en PDF | `py -I pdf_guia\generar_pdf.py` |
| Calendario, listas de verificación y formatos | `py -I pdf_guia\generar_complementos.py` |
| Guía editable (DOCX) | `py -I docx\generar_docx.py` (actualiza el índice con Word si está instalado) |
| Documentos de `01_Documentos`, QR y referencias | `py -I generar_documentos.py` |
| Prueba automática del manual (139 rutas) y capturas | `node qc_navegador.js --capturas` |

Requisitos: Node.js, Python 3 con Pillow, PyMuPDF, python-docx, qrcode e imageio-ffmpeg, y Google Chrome.

## 7. Diferencias con la estructura solicitada

Se cambió la estructura en los puntos siguientes, cada uno por una razón técnica:

- **`data/washcure.js` reemplaza a `wash.js` y `cure.js`.** La tabla oficial de Formlabs combina el lavado y el curado de cada material, así que separarla duplicaría las claves.
- **Archivos de datos adicionales:** `guias.js`, `defects.js`, `tools.js`, `referencias.js` y `materials.js`, uno por catálogo. Se añadió también `assets/js/registros.js`, que contiene el inventario, los tanques y la bitácora.
- **`assets/img/`** reproduce las carpetas de `03_Imagenes_Formlabs/` y añade `marca/` (logotipos) y `videos/` (miniaturas).
- **`05_PDF/Formatos_Registro.pdf`** se añadió para los formatos de bitácora, inventario y control de tanques que pide la sección 50.
- **`_herramientas/contenido_fuente/`** conserva los JSON verificados, para poder regenerar el paquete.

## 8. Pendientes y limitaciones

- **253 fotografías** del equipo institucional están pendientes. Mientras tanto el manual muestra una imagen oficial de referencia del mismo paso (158) o la imagen general de la guía (95), rotulada «no muestra este paso». Consulte `01_Documentos/03_Checklist_Fotografias.html`.
- **21 ilustraciones propias** (esquemas educativos) cubren lo que no tiene imagen oficial adecuada: ocho defectos, equipo de protección y herramientas genéricas, dos componentes sin ubicación documentada y la estructura del código de error. Llevan la leyenda «no es una fotografía».
- **23 secciones** administrativas o de texto (registros, soporte, niveles de autorización) no llevan imagen porque no existe una oficial pertinente.
- **57 datos institucionales** y **239 afirmaciones** del contenido están marcados como **por verificar** (`01_Documentos/05_Datos_Por_Verificar.csv`). Entre ellos están la validez de la certificación UL 94 de Flame Retardant Resin en la Form 4 (obtenida en impresoras Form 3) y varias discrepancias entre artículos oficiales.
- Las posiciones de los puntos del mapa de componentes son aproximadas.
- Dos animaciones oficiales del cambio de solvente del Form Wash no se pudieron descargar.
- Los videos requieren internet.
- **Paleta ámbar propuesta:** `#E99A17`, `#B96808`, `#FFB42A`, `#141414`, `#25272B`. Está sujeta a revisión del manual de marca institucional. Los colores de seguridad se mantienen separados de la marca.
- Imágenes © Formlabs, usadas con fines internos de capacitación. Antes de distribuir el material fuera de la institución, confirme los permisos de uso.
