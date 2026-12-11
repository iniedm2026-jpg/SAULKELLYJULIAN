# MAQUETA 1906 – Proyecto multicolor para Bambu Studio (versión 3)

Este paquete contiene las 30 piezas originales de la maqueta, sin ningún cambio de geometría, con sus colores:

- **Rojo:** franjas horizontales que abarcan **toda la capa**, como un corte de color, a las mismas alturas en todas las piezas.
- **Azul y verde:** zonas locales en la superficie (ríos y estuario).

**Novedad de la versión 3:** las franjas rojas **se ven al abrir el proyecto** en Bambu Studio, en la vista de preparación, sin necesidad de laminar. En la versión 2 solo aparecían al laminar.

## Contenido

| Carpeta | Qué contiene |
|---|---|
| `STL_ORIGINALES/` | Los 30 STL originales, idénticos byte a byte a los del ZIP recibido (ver `TABLAS/hashes_stl.csv`). |
| `3MF_POR_PIEZA/` | Un proyecto de Bambu Studio por pieza (`piece_cX_rY.3mf`) con la geometría original, las franjas rojas (pintura visible y rango de altura), las zonas locales y la colocación en la cama. |
| `ENSAMBLAJE/` | `MAQUETA_1906_ENSAMBLADA.3mf`: las 30 piezas como objetos separados, en su posición de montaje y con sus colores. Sirve para revisar; **no es imprimible tal cual** (mide 625 × 2860,5 mm). |
| `COMPARATIVAS/` | Imágenes 01–09, de la vista superior a la vista de preparación de Bambu Studio (lista abajo), más las referencias y los fotogramas del video. |
| `TABLAS/` | Tabla maestra de colores, tabla por pieza, intervalos por pieza, transformaciones, hashes y uniones (CSV separado por `;`, UTF-8). |
| `VALIDACION/` | Informe de validación, resultados en bruto, vistas laminadas, renders de Bambu Studio y el código usado. |

Imágenes de `COMPARATIVAS/`:

- 01: vista superior del conjunto.
- 02: vistas oblicuas.
- 03: límites y nombres de las piezas.
- 04: panorámica con los límites proyectados.
- 05: comparación lado a lado con la panorámica.
- 06: acercamientos de las uniones.
- 07: zonas inciertas.
- 08: cortes transversales, como tu dibujo de ejemplo.
- 09: miniaturas generadas por el propio Bambu Studio.

## Abrir un proyecto

1. Abre Bambu Studio (probado con la versión 02.08.02.61).
2. Usa **Archivo › Abrir proyecto** y elige `3MF_POR_PIEZA/piece_cX_rY.3mf`. Las franjas rojas, el azul y el verde se ven directamente sobre la pieza.
3. En la lista de objetos, debajo de la pieza, aparecen 3 **rangos de altura** con el filamento 2 (rojo). Son los que garantizan que al laminar toda la capa salga roja, interior incluido.
4. Lamina y revisa la vista previa por capas: con el perfil de 0,2 mm, las capas 88–92, 101–105 y 120–124 salen completas en rojo.

No apliques escala, reparación de malla, simplificación ni altura de capa variable: cambiarían la geometría o la relación entre altura y capa.

## Filamentos (identificadores fijos en todo el proyecto)

| ID | Color | Uso |
|---|---|---|
| F1 | Crema `#F2E3C6` | Color base de todas las piezas |
| F2 | Rojo `#C6001A` | Franjas horizontales de **capa completa**, de 1,0 mm cada una, iguales en todas las piezas |
| F3 | Azul `#004EA8` | Zonas locales: ríos, lagos, canal y bahía (superficie, fuera de las franjas) |
| F4 | Verde `#2E8B3E` | Zonas locales: estuario del Pacífico y parches verdes (superficie, fuera de las franjas) |

Carga cada filamento en la ranura del AMS que corresponda a su ID. Si cambias los colores en Bambu Studio, recalcula los volúmenes de purga.

## Tabla maestra del rojo (altura sobre la base común)

| Franja | Desde (mm) | Hasta (mm) | Espesor | Capas (perfil provisional de 0,2 mm) | Respaldo en la referencia |
|---|---|---|---|---|---|
| R1 | 17,4 | 18,4 | 1,0 mm | 88–92 | Fuerte (2,6 veces la proporción media de rojo) |
| R2 | 20,0 | 21,0 | 1,0 mm | 101–105 | Fuerte (2,1 veces la media) |
| R3 | 23,8 | 24,8 | 1,0 mm | 120–124 | Moderado (1,25 veces la media) |

- Las franjas están a las alturas donde la foto, registrada sobre la malla, tiene más rojo (máximos locales). No es una periodicidad inventada.
- Cada pieza llega solo hasta su altura real; las piezas bajas simplemente terminan antes.
- Donde una franja coincide con un río o con el estuario, la franja roja tiene prioridad en esa capa.

## Ajustes del proyecto que conviene no tocar

- **Penetración del color superior e inferior = 1 capa** (`top_color_penetration_layers` y `bottom_color_penetration_layers`). Con el valor del perfil (5 y 3 capas), Bambu extendía el rojo pintado hasta 1 mm por debajo de cada franja. Con 1 capa, el rojo laminado coincide exactamente con la tabla.
- **Ancho máximo de región segmentada = 1 mm.** Limita la profundidad del azul y el verde pintados.
- **Torre de purga desactivada**, porque la mayoría de las piezas ocupan casi toda la cama. Decide tú si la activas en las piezas que tienen espacio.

## Perfil de impresión: PROVISIONAL

Los proyectos llevan la configuración que tenía seleccionada tu Bambu Studio: **Bambu Lab H2S, boquilla de 0,4 mm, proceso «0.20mm Standard»** (primera capa de 0,20 mm y capas de 0,20 mm), tomada de tu proyecto `piece_c3_r9_bandas.3mf`. Está **sin confirmar**: {{impresora, boquilla y perfil definitivos · usuario}}. Los números de capa son provisionales; los intervalos en milímetros son los definitivos.

**Cinco piezas no caben en la cama de la H2S (340 × 320 mm) en ninguna orientación:** c1_r5 (0,9 mm de exceso), c2_r3 (3,0 mm), c2_r9 (3,6 mm), c3_r2 (1,7 mm) y c3_r7 (1,5 mm). No se recortaron ni se escalaron. Cómo imprimirlas lo decides tú (por ejemplo, con otra impresora).

No se entrega G-code ni placas armadas, porque el perfil no está confirmado.

## Referencia vertical común

- Las 30 piezas tienen la base en el mismo plano: Z entre −24,38985 y −24,38973 mm en los STL (diferencia máxima de 0,00012 mm).
- Todas reciben la misma traslación vertical, +24,39 mm, y quedan con la base en la cama.
- **Tus aclaraciones del 1 de octubre de 2026:**
  - El rojo tiene **1 mm de espesor vertical**.
  - El rojo debe abarcar **toda la capa**, como un corte de color.

## Ensamblar la maqueta

- Filas r1–r10 a lo largo de la maqueta; columnas c1–c3 a lo ancho.
- Respecto a la panorámica `20260930_110318.jpg`:
  - **r10 queda a la izquierda** (Atlántico: Chagres, Gatún, canal francés) y **r1 a la derecha** (Pacífico: Río Grande, La Boca).
  - **c3 es el borde del fondo** y **c1 el borde cercano al observador**.
- Usa como mapa `COMPARATIVAS/03_limites_y_nombres_digital.png` y `04_panoramica_con_limites.jpg`. Los encajes son los originales.
- Las franjas rojas también están en las paredes de los encajes y coinciden en altura con las de la pieza vecina.
- Los nombres solo aparecen en imágenes y tablas, no en las piezas. Marca cada pieza (por ejemplo, con una etiqueta adhesiva) al sacarla de la cama.

## Limitaciones que debes conocer

- El relieve STL procede de una reconstrucción fotográfica. Las alturas absolutas son aproximadas, y la correspondencia con la foto tiene un residuo mediano de ~3 mm, peor en r1–r5 por los reflejos del vidrio (ver `07_zonas_inciertas.png`).
- Al ser franjas de capa completa, hay rojo en todas las laderas que cruzan esas alturas, también donde la maqueta original no lo tiene. En planta, el rojo cubre ~15 % de la superficie, frente al ~2,3 % de la foto.
- Los ríos dibujados en gris oscuro, las zonas bajo las barras de aluminio y las zonas bajo reflejos no pudieron verificarse con certeza.

Estos archivos son apoyo técnico. La aprobación de los colores, de la impresora y del montaje te corresponde a ti o al rol que defina el proyecto. Si el material va a salir de la ACP, revísalo antes.

---
Contenido elaborado con apoyo de IA (TD-NCI-013 num. 5.2)
