# Guía de imágenes y fuentes — Manual Formlabs Form 4

Versión 1.0 · diciembre de 2026 · División de Ingeniería, Autoridad del Canal de Panamá · Material de consulta interna.

## 1. Principios

- Solo se usan imágenes **oficiales de Formlabs** (dominios `formlabs.com` y `formlabs-media.formlabs.com`), logotipos institucionales y fotografías reales del equipo de la ACP.
- **No** se usan imágenes generadas por inteligencia artificial, imágenes de otros modelos presentadas como Form 4, ni imágenes de terceros.
- Cada imagen conserva su página de origen (campo `pag`) y el crédito «© Formlabs». Las imágenes se usan con fines internos de capacitación; antes de distribuir el manual fuera de la institución, confirme los permisos de uso.
- Cuando un paso requiere una fotografía del equipo institucional que aún no existe, la foto queda **pendiente** (código y descripción de lo que debe fotografiarse) y el manual muestra mientras tanto una **imagen oficial de referencia** del mismo paso o, si no la hay, la **imagen general de la guía**, rotulada «no muestra este paso». La marca de pendiente se mantiene en ambos casos.
- Las **ilustraciones propias** (código `ILU-`) son esquemas educativos elaborados a partir de las descripciones oficiales de Formlabs, solo donde no existe una imagen oficial adecuada: defectos sin foto oficial de la Form 4, equipo de protección y herramientas genéricas, componentes sin ubicación documentada y la estructura del código de error. Llevan la leyenda «no es una fotografía».
- Las imágenes oficiales que mostraban otra generación de equipo o no coincidían con su descripción se retiraron tras revisión (por ejemplo, un cartucho de Form 2/Form 3); la lista está en `contenido_fuente/imagenes_complementarias.json` (clave `excluir`).
- El diagrama del principio LFD es una ilustración propia, simplificada y no a escala.

## 2. Estado actual

| Concepto | Cantidad |
|---|---|
| Imágenes registradas | 622 |
| Imágenes oficiales (fotos, capturas, diagramas) | 305 |
| Animaciones oficiales (MP4 optimizado + fotograma) | 41 |
| Fotografías pendientes del equipo institucional | 253 |
| Fotografías institucionales incorporadas | 0 |
| Ilustraciones propias (esquemas educativos) | 21 |
| Logotipos | 2 |
| Fotografías pendientes con imagen oficial de referencia del paso | 158 |
| Fotografías pendientes con la imagen general de su guía | 95 |

## 3. Códigos

| Prefijo | Uso | Ejemplo |
|---|---|---|
| `C<cap>-NN` | Imagen de un capítulo | `C01-01` |
| `G-<guía>-NN` | Paso de una guía (oficial o pendiente; el número es el paso) | `G-desembalar-01` |
| `CMP-` | Mapa de componentes | `CMP-01` |
| `MAT-` | Catálogo de materiales | `MAT-01` |
| `DEF-` | Galería de defectos | `DEF-01` |
| `ERR-` | Biblioteca de errores | `ERR-01` |
| `HER-` | Herramientas y consumibles | `HER-01` |
| `R-<guía>-NN` | Imagen oficial de referencia para un paso con foto pendiente | `R-encender-01` |
| `S<cap>-NN` | Imagen oficial añadida a una sección | `S02-01` |
| `ILU-NN` | Ilustración propia (esquema educativo) | `ILU-01` |
| `F4-PORTADA` | Fotografía de portada | — |
| `LOGO-ACP`, `LOGO-FL` | Logotipos | — |

## 4. Tipos

| Tipo | Significado |
|---|---|
| `F` | Vista general |
| `D` | Detalle de componente |
| `S` | Paso de procedimiento |
| `P` | Pantalla táctil |
| `W` | Captura de PreForm o Dashboard |
| `M` | Material o pieza impresa |
| `E` | Equipo complementario |
| `I` | Ilustración propia |
| `L` | Logotipo |
| `X` | Fotografía pendiente (institucional) |

## 5. Carpetas

Originales en `03_Imagenes_Formlabs/<carpeta>/` y copias web optimizadas (JPEG ≤ 1600 px, calidad 82; MP4 H.264 de 960 px sin audio) en `02_Manual_Interactivo/assets/img/<carpeta>/`.

| Carpeta | Imágenes |
|---|---|
| `01_Impresora` | 14 |
| `02_Seguridad` | 6 |
| `03_Componentes` | 13 |
| `04_Instalacion` | 12 |
| `05_Pantalla` | 8 |
| `06_Red` | 7 |
| `07_Cartuchos` | 2 |
| `08_Resinas` | 41 |
| `09_Tanques` | 5 |
| `10_Mezclador` | 2 |
| `11_Plataforma` | 11 |
| `12_PreForm` | 19 |
| `13_Impresion` | 14 |
| `14_Form_Wash` | 11 |
| `15_Secado` | 2 |
| `16_Form_Cure` | 11 |
| `17_Acabados` | 14 |
| `18_LPU` | 11 |
| `19_Mantenimiento` | 19 |
| `20_Diagnostico` | 15 |
| `21_Derrames` | 2 |
| `22_Herramientas` | 14 |
| `30_Guias_Paso_a_Paso` | 346 |
| `90_Ilustraciones` | 21 |
| `marca` | 2 |

## 6. Cómo incorporar las fotografías institucionales

1. Consulte `01_Documentos/03_Checklist_Fotografias.html` (código, guía, paso y qué fotografiar).
2. Revise que la fotografía **no** muestre números de serie, direcciones IP, nombres de red, contraseñas, pantallas con datos institucionales, documentos internos ni personas sin consentimiento.
3. Guarde el archivo con el código exacto en la carpeta indicada, por ejemplo `03_Imagenes_Formlabs/30_Guias_Paso_a_Paso/desembalar/G-desembalar-01.jpg`.
4. Ejecute `py -I _herramientas/incorporar_fotos.py` (use `--simular` para ver qué se incorporaría). El script crea la copia web sin metadatos EXIF/GPS y cambia la ficha a «Fotografía institucional · ACP».
5. Abra el manual y revise la guía. Si vuelve a importar el contenido (`node importar.js contenido_fuente`), las fotografías existentes se reconocen automáticamente.

## 7. Fuentes

- Artículos de soporte, páginas de producto, hojas SDS y TDS de Formlabs consultados en diciembre de 2026 (lista completa en `06_Fuentes_y_Referencias/Referencias.md`).
- Copias de texto de los artículos consultados en `06_Fuentes_y_Referencias/Documentacion_Oficial/` y PDF de SDS y TDS en `SDS/` y `TDS/`, para verificación sin conexión.
- Videos oficiales: `04_Videos_y_QR/Lista_Videos.md`.
