# Manual interactivo Bambu Lab H2S — Entrega Fase 1

División de Ingeniería · Generado 2026-12-02 · v0.2 (Fase 1)

> Fase 1 — Planificación: estructura y diseño del manual, ilustrado con 128 imágenes oficiales de Bambu Lab de la H2S. El contenido técnico completo, PDF y Word se elaborarán en la Fase 2.

## Contenido

- **Índice completo del manual** — `01_Documentos_Fase1/01_Indice_Completo_Manual.html`  
  Partes, capítulos y subcapítulos con el contenido previsto de cada sección (también en .md).
- **Bocetos de la interfaz** — `01_Documentos_Fase1/02_Bocetos_Interfaz.html`  
  Pantalla de inicio (escritorio y teléfono) y pantallas internas, anotadas, con el mapa de navegación y el sistema visual.
- **Prototipo navegable** — `02_Prototipo_Navegable/index.html`  
  Manual interactivo funcional, ilustrado con las imágenes oficiales de la H2S. Ábralo con doble clic.
- **Lista maestra de imágenes** — `01_Documentos_Fase1/03_Lista_Maestra_Imagenes.html`  
  Ficha de cada imagen con miniatura: código, archivo, carpeta, capítulos donde se usa, contenido, finalidad y página de origen (también en .csv para Excel).
- **Checklist imprimible de imágenes** — `01_Documentos_Fase1/04_Checklist_Imprimible_Imagenes.html`  
  Para revisar y aprobar las imágenes en papel (carta, horizontal).
- **Guía de imágenes y fuentes** — `01_Documentos_Fase1/05_Guia_Imagenes_y_Fuentes.html`  
  Origen de las imágenes, criterios de selección, derechos de uso, pendientes y cómo actualizar o sustituir una imagen (también en .md).
- **Datos técnicos por verificar** — `01_Documentos_Fase1/06_Datos_Tecnicos_Por_Verificar.html`  
  63 datos a confirmar en el equipo o con las áreas institucionales (también en .csv).
- **Tarjetas QR de los videos oficiales** — `01_Documentos_Fase1/08_Tarjetas_QR_Videos.html`  
  17 videos oficiales de Bambu Lab con su código QR, para imprimir y colocar junto a la impresora (se abren en el teléfono).
- **Revisión de las guías paso a paso** — `01_Documentos_Fase1/09_Revision_Guias_Paso_a_Paso.html`  
  40 guías oficiales traducidas (547 pasos con imagen): dudas por confirmar e imágenes descartadas, para aprobarlas antes de usarlas en el equipo.
- **Investigación técnica y fuentes** — `01_Documentos_Fase1/07_Investigacion_Tecnica_Fuentes.md`  
  Datos oficiales consultados, enlaces y discrepancias encontradas en la documentación de Bambu Lab.
- **Imágenes del manual** — `BAMBULAB_H2S_MANUAL/`  
  26 carpetas con 128 imágenes oficiales de la lista maestra (cada una con su archivo 00_CHECKLIST) y la carpeta 30_Guias_Paso_a_Paso con 451 imágenes de las guías.

## Cómo trabajar

1. Abrir `02_Prototipo_Navegable/index.html` con doble clic (sin internet ni instalación).
2. Revisar las imágenes en «Imágenes del manual» y marcar cada una como revisada.
3. Leer la guía de imágenes y fuentes (origen y condiciones de uso).
4. Confirmar con comunicación corporativa que el logotipo (tomado de pancanal.com) es la versión vigente.
5. Completar «Datos por verificar» y exportar el CSV.
6. Con la revisión y los datos completos se inicia la Fase 2.

## Derechos de las imágenes

Imágenes © Bambu Lab, tomadas de su wiki oficial (wiki.bambulab.com) para uso interno de capacitación, con atribución. Antes de distribuir el manual fuera de la institución, confirme los permisos de uso con Bambu Lab o con el área legal.

## Regenerar documentos

```
cd H2S_Manual_Fase1
node _herramientas/descargar_imagenes.js   (solo si faltan imágenes; requiere internet)
node _herramientas/generar.js
```

Mantener juntas `02_Prototipo_Navegable` y `BAMBULAB_H2S_MANUAL`. El manual no se conecta con la impresora ni envía comandos.
