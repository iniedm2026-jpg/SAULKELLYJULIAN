# Control de calidad — Manual Formlabs Form 3+ v1.0

Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D
Fecha de las pruebas: 2026-12-14 · Elaborado por: Kelly Reyes

## 1. Resumen

| Elemento | Resultado |
|---|---|
| Capítulos | 41 de 41, en 9 partes |
| Secciones, procedimientos y listas de verificación | 408 secciones · 137 procedimientos · 48 listas |
| Extensión | 163 086 palabras |
| Imágenes | 432 oficiales o propias registradas, con origen y crédito · 83 fotografías pendientes del laboratorio |
| Datos | 25 materiales · 59 mensajes de error · 38 defectos · 16 árboles de diagnóstico · 67 actividades de mantenimiento · 72 accesorios · 49 artículos del kit · 43 vídeos · 160 términos del glosario |
| Referencias | 358 fuentes, todas con respuesta correcta (HTTP 200/206) el 2026-12-14 |
| Compilación (`compilar.py`) | 0 errores · 0 avisos |
| Validador de capítulos (`validar_capitulo.py 1…41`) | 0 errores |
| Prueba de rutas del HTML | 68 de 68 rutas correctas, 0 errores de JavaScript |
| PDF | 778 páginas · 466 marcadores · 63.5 MB · revisado página por página en miniaturas |

## 2. Verificaciones de contenido

### 2.1 Fuentes
- La fuente principal es el **Manual oficial Form 3+ (ES, REV 01)**. Se completa con los artículos de soporte de Formlabs, las fichas TDS y SDS, la tienda oficial y la certificación UL E530674.
- Cada dato técnico cita su fuente en un párrafo «Fuente:», con la fecha de consulta.
- Los precios proceden de la tienda oficial de Formlabs, en USD, con fecha 2026-12-14. Si no hay precio público, se indica «Precio no publicado; solicitar cotización».
- Las 358 URL se comprobaron una por una. Las que no respondieron al consultarlas en paralelo se reintentaron de forma individual y todas respondieron.

### 2.2 Procedencia marcada
En los capítulos aparecen:
- 46 marcas **Oficial**;
- 166 marcas **Recomendación del laboratorio**;
- 163 marcas **Pendiente de confirmar**, que corresponden a 121 datos distintos, listados por capítulo y sección en `Pendientes_de_Confirmar.md`.

### 2.3 Solo procedimientos válidos para la Form 3+
- Se retiraron las capturas de nivelación de la Form 4 (capítulo 5). El aviso explica que el punto verde corresponde a la Form 4.
- **Grey Resin V5** figura solo como «exclusiva de Form 4» (capítulos 11, 12 y 13).
- Fast Model Resin, los cartuchos de la serie Form 4 y la clasificación UL de la Form 4 se mencionan solo para excluirlos.
- Los vídeos grabados con otros modelos están marcados y no sustituyen el procedimiento (capítulo 39).
- La revisión visual de las imágenes de mantenimiento y accesorios no encontró fotos de Form 4, Form 2 ni Form 3L.

### 2.4 Lavado y curado por material, versión y equipo
- Los parámetros dependen del material, la versión y la generación del Form Wash o el Form Cure (`posprocesado.json`, capítulos 21 y 22).
- Si no hay un dato oficial, el asistente muestra «Sin procedimiento confirmado» y no extrapola.

### 2.5 Seguridad
Se revisaron una por una todas las menciones de estos temas. Todas son prohibiciones o advertencias:
- desagüe (13 capítulos);
- puentear o *bypass* (capítulos 3, 25 y 30);
- desactivar sensores o interbloqueos (capítulo 37).

El manual no enseña a abrir la LPU ni la carcasa. Las imágenes del glosario oficial que muestran piezas retiradas llevan esta aclaración: «solo para identificar el componente; ese desmontaje es tarea del servicio especializado». Además, se quitó una de ellas del procedimiento de inspección del operador (capítulo 25).

### 2.6 Discrepancias entre fuentes
En todos estos casos el manual cita ambas fuentes:

| Tema | Fuente A | Fuente B | Cómo lo trata el manual |
|---|---|---|---|
| Inspecciones trimestrales | Manual REV 01 | Calendario web de Formlabs | Cita ambas (capítulos 25 y 26) |
| Hidrómetro para TPM | Artículo de soporte: 0.962–1.000 | Manual del Form Wash 2.ª gen.: 0.9–1.2 | Usa 0.962–1.000 y menciona el otro rango (capítulos 21 y 25) |
| Color de la cubierta de la válvula del cartucho | Manual: naranja | Algunas fotos oficiales: blanca | Nota en el capítulo 3 |
| Pantalla de nivelación | Form 3: puntos azules | Artículo web: punto verde (Form 4) | Aviso en el capítulo 5 |
| FR en Resin Washing Solution | Formlabs: no compatible | — | Marcado «no compatible» (capítulo 14 y asistente) |
| FR y FAR 25.853 | Ensayo en Form 3L / Wash L / Cure L | Sin ensayo publicado en la Form 3+ | Pendiente de confirmar (capítulos 14 y 22) |
| FR y UL 94 | UL E530674 cubre la generación Form 3 con Form Cure / Cure v2 / Cure v2L | — | Oficial, con capas de 0.05 y 0.10 mm (capítulos 14 y 22) |
| Husillo X, lubricante del eje Z, ventana óptica, ruta del firmware | Manual | Web o PDF de soporte | Notas en `mantenimiento.json` y en el capítulo 25 |

### 2.7 Imágenes
- Cada imagen oficial tiene registrados:
  - el archivo de origen y la página de Formlabs donde aparece;
  - el crédito «© Formlabs»;
  - el modelo que muestra.
- 89 imágenes de mantenimiento y accesorios se compararon por huella sha256 o píxel a píxel con el original.
- Tres capturas de pantalla no tienen origen confirmado y están marcadas en su registro: `eq-pantalla-cola-local`, `eq-pantalla-cola-trabajos` y `eq-pantalla-error-inicio`.
- Las 17 ilustraciones de defectos (`diag-ilus-*`) son de elaboración propia.
- Se retiraron dos imágenes del catálogo: la de Form Auto, porque no se puede confirmar si es la versión para la Form 3, y la del hidrómetro de la 1.ª gen., porque el dibujo es de la 2.ª gen.
- Se repararon tres PNG con el perfil de color dañado. Se guardaron sin perfil y se comprobaron visualmente.

## 3. Pruebas del manual interactivo (HTML)

| Prueba | Resultado |
|---|---|
| Recorrido automático de rutas (`_herramientas/pruebas/rutas.html`) con Microsoft Edge | 68 de 68 rutas correctas, 0 errores: 27 páginas de herramientas y 41 capítulos |
| Apertura con doble clic, sin servidor (`file://`) | Correcta: inicio, mapa de componentes, capítulo 14 y calendario revisados en captura de pantalla |
| Corrección visual | Se ajustó el campo «Horas de impresión acumuladas» del calendario, que aparecía cortado |
| Filtros por material | El filtro por identificador exacto se corrigió en el HTML y en el PDF: `grey` ya no incluye «Grey Pro» |

## 4. PDF

| Prueba | Resultado |
|---|---|
| Generación (`generar_pdf.py`, Edge sin interfaz y 2 pasadas) | Correcta: 778 páginas, tamaño carta, metadatos (título, autora, institución) y apertura con el panel de marcadores |
| Índice con números de página y marcadores | Índice de 10 páginas, con número de página en cada sección y enlaces activos. Hay 466 marcadores: partes, capítulos, secciones y anexos 42, 43 y formatos imprimibles |
| Revisión visual | Se revisaron las 778 páginas en hojas de miniaturas. También se revisaron a tamaño de lectura la portada, el capítulo 14, la sección 22.7, la página 402 y el anexo 43. No hay páginas en blanco ni contenido cortado |
| Tamaño | De 95 MB a 63.5 MB: las 68 imágenes más grandes se recomprimen a JPEG sin pérdida visible. Se descartó `rewrite_images` de PyMuPDF porque eliminaba el fondo de la portada |
| Fotografías pendientes | El anexo 43 usa los mismos nombres de archivo (F3P_…jpg) que el HTML y `Fotografias_Pendientes.md` |
| Módulos repetidos | Cada tabla o herramienta se imprime completa en su capítulo principal; en los demás capítulos aparece una remisión |

## 5. Pendientes para el laboratorio

1. **Fotografías propias:** son 83 y se describen en `Fotografias_Pendientes.md`. Hasta que se tomen, el manual muestra un recuadro «Foto pendiente».
2. **Datos por confirmar en el equipo:** son 121 y están en `Pendientes_de_Confirmar.md`, como lista de comprobación. Los principales son:
   - la generación del Form Wash y del Form Cure del laboratorio;
   - la versión de Grey y FR de los cartuchos;
   - las rutas de menú según el firmware instalado;
   - la instalación eléctrica;
   - el número de serie;
   - la red y Dashboard.
3. **URL de publicación** para el código QR de la portada (`Guia_QR.md`).
4. **Permisos de las imágenes oficiales**, si el manual se distribuye fuera de la institución.
