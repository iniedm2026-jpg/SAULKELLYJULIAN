# Manual Formlabs Form 3+ · versión 1.0

**Manual de Operación, Mantenimiento Preventivo, Correctivo, Diagnóstico y Posprocesado**
Autoridad del Canal de Panamá · División de Ingeniería · Laboratorio de impresión 3D
Elaborado por: Kelly Reyes · Fecha de consulta de las fuentes: 2026-12-03 a 2026-12-14

Este paquete contiene el manual de la impresora Formlabs Form 3+ en dos formatos que comparten el mismo contenido:

- un **PDF** para imprimir o consultar sin conexión;
- un **manual interactivo HTML** con buscador, herramientas, listas de verificación y registros locales.

Ambos tienen el mismo estilo visual que la colección de manuales del laboratorio (manual Bambu Lab H2S).

## Cómo abrirlo

| Quiero… | Abra |
|---|---|
| Leer o imprimir el manual | `01_Manual_PDF/Manual_Formlabs_Form3Plus_V1.0.pdf` |
| Usar el manual interactivo | `02_Prototipo_Navegable/Manual-Form3Plus.html` (doble clic; funciona sin servidor y sin Internet, salvo los vídeos y los enlaces externos) |
| Ver las fotos que faltan por tomar | `04_Documentacion/Fotografias_Pendientes.md` |
| Ver los datos que el laboratorio debe confirmar | `04_Documentacion/Pendientes_de_Confirmar.md` |
| Ver las pruebas realizadas | `04_Documentacion/Control_de_Calidad.md` |
| Actualizar o corregir el manual | `04_Documentacion/Guia_Actualizacion.md` |

Navegadores probados: Microsoft Edge (Chromium). También funciona en Chrome y Firefox actuales.

## Contenido

- **41 capítulos en 9 partes:** fundamentos y seguridad, sistema de resina, materiales (con guías especiales de **Grey Resin** y **Flame Retardant Resin**), PreForm, operación y posprocesado (Form Wash y Form Cure), calibración y mantenimiento, diagnóstico y conectividad, accesorios y registros, y referencias.
- Más de 160 000 palabras, 408 secciones, 137 procedimientos paso a paso y 48 listas de verificación.
- **Herramientas interactivas del HTML:**
  - mapa de componentes sobre fotografías oficiales;
  - simulador del proceso LFS;
  - selector y matriz de resinas;
  - asistente de lavado y curado por material y equipo;
  - diagnóstico guiado (16 árboles), buscador de códigos de error (59 mensajes) y biblioteca de 38 defectos;
  - calendario y registro de mantenimiento (67 actividades);
  - control de tanques, cartuchos y solvente, y calculadora de costos;
  - catálogo de accesorios (72), kit del laboratorio (49), biblioteca de 43 vídeos y glosario de 160 términos.
- **Procedencia marcada:**
  - <kbd>Oficial</kbd> es información de Formlabs;
  - <kbd>Recomendación del laboratorio</kbd> son prácticas internas;
  - <kbd>Pendiente de confirmar</kbd> son datos que se deben comprobar en el equipo del laboratorio o con el fabricante (121 puntos, en `04_Documentacion/Pendientes_de_Confirmar.md`).
- **Niveles de intervención** en cada procedimiento: Operador, Técnico capacitado y Servicio especializado.

## Estructura de carpetas

```
Formlabs_Form3Plus_Manual/
├── README.md                      este archivo
├── 01_Manual_PDF/
│   ├── Manual_Formlabs_Form3Plus_V1.0.pdf
│   └── Fuente_Editable/           HTML de impresión y hoja de estilos del PDF (generados)
├── 02_Prototipo_Navegable/
│   ├── Manual-Form3Plus.html      manual interactivo (abrir con doble clic)
│   ├── index.html                 redirige al anterior (útil al publicar en un servidor)
│   ├── assets/                    estilos, scripts, iconos, logotipos e imágenes optimizadas
│   │   └── images/laboratorio/    aquí van las fotos propias del laboratorio
│   └── data/                      datos en JSON y datos.js (generados por compilar.py)
├── 03_Recursos_Visuales/          imágenes originales (oficiales de Formlabs, capturas, miniaturas de vídeos)
├── 04_Documentacion/
│   ├── Control_de_Calidad.md      verificaciones hechas, pendientes y discrepancias entre fuentes
│   ├── Fotografias_Pendientes.md  fotos que tomará el laboratorio (nombre, ángulo, seguridad)
│   ├── Guia_Actualizacion.md      cómo editar, regenerar y publicar
│   ├── Guia_QR.md                 cómo activar el código QR de la portada
│   ├── Inventario_de_Recursos.md  imágenes, datos y vídeos del paquete
│   ├── Pendientes_de_Confirmar.md lista de comprobación de los datos marcados «Pendiente de confirmar»
│   └── Referencias.md             las 358 fuentes, por tipo, con fecha de consulta
└── _herramientas/                 fuente editable y scripts (para quien mantiene el manual)
    ├── fuente/capitulos/capNN.html  texto de cada capítulo
    ├── fuente/datos/*.json          datos de materiales, errores, mantenimiento, etc.
    ├── compilar.py                  genera 02_Prototipo_Navegable/data e imágenes web
    ├── generar_pdf.py               genera el PDF (Microsoft Edge + PyMuPDF)
    ├── generar_documentacion.py     genera Referencias, Fotografías pendientes e Inventario
    ├── validar_capitulo.py          valida capítulos sin modificar nada
    └── ESPECIFICACION_CONTENIDO.md  reglas de redacción y formato
```

## Regenerar después de editar

Requisitos: Windows con Microsoft Edge, Python 3.10 o posterior (`py`), y los paquetes `pillow lxml pymupdf`.

```
cd Formlabs_Form3Plus_Manual
py _herramientas/compilar.py
py _herramientas/generar_pdf.py
py _herramientas/generar_documentacion.py
```

Revise `_herramientas/informe_compilacion.md`: debe indicar **0 errores**. Los detalles están en `04_Documentacion/Guia_Actualizacion.md`.

## Antes de distribuir

1. **Fotos del laboratorio:** tome las 83 fotografías de `Fotografias_Pendientes.md` y guárdelas con el nombre indicado en `02_Prototipo_Navegable/assets/images/laboratorio/`. Mientras falten, el manual muestra un recuadro «Foto pendiente».
2. **Datos pendientes de confirmar:** compruebe los 121 puntos de `Pendientes_de_Confirmar.md` en el equipo del laboratorio, por ejemplo:
   - la versión de Grey y FR de los cartuchos;
   - la generación del Form Wash y del Form Cure;
   - las rutas de menú según el firmware instalado;
   - la instalación eléctrica.
3. **Código QR:** cuando publique el manual, escriba la URL en `_herramientas/configuracion.py` y regenere (ver `Guia_QR.md`).
4. **Imágenes oficiales:** se reproducen con crédito «© Formlabs» para capacitación interna. Confirme los permisos antes de distribuir el manual fuera de la institución.

## Avisos

- Este manual complementa, y no sustituye, la documentación oficial de Formlabs, las fichas de datos de seguridad (SDS) de cada producto y las normas de seguridad de la institución. Ante cualquier diferencia, prevalece la documentación oficial vigente.
- El manual interactivo no se conecta con la impresora ni la controla.
- Los registros, casillas e inventarios se guardan solo en el navegador de cada computadora: exporte respaldos con regularidad.
- Formlabs, Form 3+, PreForm, Form Wash, Form Cure y Dashboard son marcas de Formlabs.
