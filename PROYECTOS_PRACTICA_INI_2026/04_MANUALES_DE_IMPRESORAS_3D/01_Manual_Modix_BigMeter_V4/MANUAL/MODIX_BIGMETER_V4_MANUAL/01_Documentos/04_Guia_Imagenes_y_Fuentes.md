# Guía de imágenes y fuentes — Manual Modix BIG-Meter V4

Versión 1.0 · 3 de diciembre de 2026 · División de Ingeniería.

## 1. Qué imágenes usa el manual

| Tipo | Cantidad | Dónde | Identificación |
|---|---|---|---|
| Imágenes oficiales de Modix | 334 | Maestras ≤1600 px en `03_Imagenes_Modix/<carpeta>/`; copias web ≤1200 px en `02_Manual_Interactivo/assets/img/fotos/` | Código `MDX-###`, ficha con fuente, página, URL, fecha, derechos y usos |
| Ilustraciones educativas propias (SVG) | 54 | Dentro de `data/ilustraciones_*.js` | Rótulo «Ilustración educativa»; nunca representan una pieza real como fotografía |
| Miniaturas de video | 59 | `assets/img/videos/<id>.jpg` | Miniatura pública de YouTube del video enlazado |
| Logotipos | 6 | `assets/img/logos/` y `03_Imagenes_Modix/23_Logos/` | Logotipo Modix (fondo transparente generado sin deformar) y logotipo institucional ACP |
| Fotografías institucionales | 0 tomadas · 40 pendientes en capítulos | Marcadas «Fotografía institucional pendiente» | Ver `03_Checklist_Imagenes.html` |

La lista completa está en `02_Lista_Maestra_Imagenes.html` (con miniaturas) y `02_Lista_Maestra_Imagenes.csv`.

## 2. Estados de una imagen

- **Verificada:** proviene de una página de Modix específica de la V4, la Meter o el sistema IDEX/Griffin.
- **Referencial:** proviene de una página general de Modix (por ejemplo, mantenimiento o solución de problemas comunes a varios modelos). Se usa solo cuando ilustra un procedimiento común; su pie lo indica.
- **Fotografía institucional pendiente:** el manual muestra un recuadro en lugar de la imagen hasta que se fotografíe el equipo de la ACP.

## 3. Reglas

1. No usar imágenes de otras impresoras ni de la generación 5 como si fueran de la V4.
2. No usar imágenes generadas por IA para conexiones eléctricas, pinouts, piezas reales o procedimientos.
3. No eliminar marcas de agua ni atribuciones de las imágenes de origen.
4. No fotografiar pantallas con datos de red (IP, SSID), etiquetas de activos, personas identificables ni documentos internos.
5. Fotografiar con el equipo apagado y frío, sin abrir cubiertas eléctricas, salvo que un procedimiento autorizado indique otra cosa.

## 4. Cómo agregar o cambiar una imagen

1. Coloque el archivo original en la carpeta de fuentes (la que contiene `img_raw/` e `img_web/`) o, para una fotografía institucional, agregue su clave al mapa correspondiente en `_herramientas/fuentes_imagenes/`.
2. En el archivo de datos, use la clave en el bloque (`['fig', 'C8', 'Pie de figura']`, `img: 'C8'` en un paso de guía, etc.). Formato en `_herramientas/FORMATO_DATOS.md`.
3. Ejecute en `_herramientas/`:
   - `node validar_datos.mjs` — comprueba claves, enlaces e ids.
   - `node construir_imagenes.mjs --fuente <carpeta de fuentes>` — asigna códigos, genera las copias y `data/photos.js` (requiere Python con Pillow).
   - `node construir_documentos.mjs` — actualiza la lista maestra, el checklist y los demás documentos.
   - `node construir_index.mjs` — regenera `index.html` si se agregaron archivos de datos.
4. Los códigos `MDX-###` se asignan por orden de primera aparición; si cambia el orden de los capítulos, los códigos pueden cambiar. La referencia estable es la clave (`C8`, `E61`, `W:…`).

## 5. Fuentes

- Centro de soporte de Modix (`support.modix3d.com`, área de clientes, acceso autorizado de la institución).
- Sitio web de Modix (`modix3d.com`) y su copia archivada de 2023 para las especificaciones de la generación 4.
- Documentación de Duet3D (`docs.duet3d.com`).
- Canal oficial de Modix en YouTube y canales de terceros señalados como tales.

Las referencias con URL exacta, autor, fecha de consulta, capítulos relacionados y versión están en `06_Fuentes_y_Referencias/Referencias.html`.

## 6. Derechos

Imágenes © Modix Modular Technologies Ltd., usadas con fines internos de capacitación. La mayoría procede del área de clientes. Antes de publicar el manual en un sitio público, confirme la autorización de Modix o publique en un repositorio privado.


## Fotografía de portada

`02_Manual_Interactivo/assets/img/hero-bigmeter-v4.jpg` (y la versión de 480 px) — impresora Modix BIG-Meter en un taller, publicada por Modix en `https://cdn.shopify.com/s/files/1/0789/2979/files/BIG-Meter-1024x660.jpg` (consultada el 4 de diciembre de 2026). Elegida por la División para la portada del manual web, del PDF, del DOCX y de `00_LEEME.html`. Se recortó el borde derecho (de 1024 a 815 px de ancho) para no mostrar productos ni marcas de terceros; no se alteró la impresora ni se eliminaron atribuciones. Copia maestra: `03_Imagenes_Modix/01_Fotografias_Generales/PORTADA_BIG-Meter_Modix.jpg`. © Modix Modular Technologies Ltd.
