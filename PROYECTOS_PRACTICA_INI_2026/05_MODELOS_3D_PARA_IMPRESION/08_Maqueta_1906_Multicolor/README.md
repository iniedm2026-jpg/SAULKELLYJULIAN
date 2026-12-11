# Maqueta topográfica 1906: 30 piezas multicolor para Bambu Studio (v3, pintado desde fotos)

## Qué es
Rompecabezas topográfico del área del Canal en **1906**: 30 piezas STL, columnas c1–c3 y filas r1–r10. Se colorearon
para Bambu Studio **sin tocar su geometría**:
- **crema** como base;
- **rojo** en franjas horizontales de **capa completa**, de 1 mm de espesor, a las mismas alturas en todas las piezas;
- **azul** y **verde** como zonas locales (ríos, lagos, canal, bahía y estuario).

Los colores se dedujeron de 4 fotos y un video de la maqueta original. El encargo completo está en
`DOCUMENTACION/PROMPT.txt`.

> **Importante:** el 20–21/10/2026 se hizo una versión **posterior** de esta maqueta con otro método: el pintado lo hizo
> el usuario sobre el conjunto armado y luego se separó en 30 piezas. Es la que muestra la presentación de la práctica.
> Está en el proyecto **`09_Maquetas_1906_y_1930_Pintado_Original`**. Este proyecto 08 conserva la v3 del 02/10/2026,
> con su cadena completa de análisis de fotos.

## Autores y fechas
- Según la presentación de la práctica, las maquetas topográficas 1906 y 1930 son trabajo de **Saúl Barría**.
- Sesión de Claude Code del 01–02/10/2026 (carpeta `D:\1906`). La transcripción ya no está en el PC; quedan la memoria
  y el código.
- v2 el 01/10/2026; **v3 entregada el 02/10/2026**.

## Versión incluida
**v3**, del 02/10/2026 a las 12:18. Es el contenido de `D:\1906\MAQUETA_1906_MULTICOLOR_FINAL.zip` (221 MB). Se copió
desde la carpeta extraída `D:\1906\MAQUETA_1906_MULTICOLOR_FINAL\MAQUETA_1906_MULTICOLOR_FINAL\`, que comprobé idéntica
al ZIP archivo por archivo (MD5 de los 274 archivos).

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/3MF_POR_PIEZA/` | 30 proyectos de Bambu Studio (`piece_cX_rY.3mf`), uno por pieza, con pintura, rangos de altura y colocación |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/ENSAMBLAJE/` | `MAQUETA_1906_ENSAMBLADA.3mf`: las 30 piezas montadas, solo para revisar (mide 625 × 2860,5 mm, no se imprime así) |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/STL_ORIGINALES/` | Los 30 STL originales, idénticos byte a byte a los recibidos |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/LEEME/LEEME.md` | **Instrucciones completas del paquete**: filamentos, franjas, ensamblaje y limitaciones |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/TABLAS/` | CSV: tabla maestra de colores, tabla por pieza, intervalos, transformaciones, hashes y uniones |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/VALIDACION/` | `INFORME_VALIDACION.md`, resultados, vistas laminadas, renders de Bambu y copia del código |
| `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/COMPARATIVAS/` | Imágenes 01–09 (conjunto, límites y nombres, comparación con la panorámica, uniones, cortes, vista de Bambu), con las fotos de referencia y los fotogramas del video |
| `FUENTE/work/scripts/` | Código de trabajo, que es la versión más completa: `produce3.py`, `build3.py`, `paint3.py`, `paint_codec.py`, `write3mf.py`, `settings4.py`, `colormodel.py`, `validate_cli3.py`, `validate_geom.py`, `report3.py`, `finalize3.py`, etc. |
| `FUENTE/work/tpl/` | Plantillas de 3MF de Bambu (`bd`, `bx`, `pk`) que usa `settings4.py`/`write3mf.py` |
| `FUENTE/work/an/` | `masks.npz` (máscaras de azul, verde y rojo) y `heightmap_0.5.npz` (mapa de alturas): los datos intermedios que necesita `colormodel.py` |
| `DOCUMENTACION/` | `PROMPT.txt` (encargo original, codificación Windows-1252) y el dibujo de ejemplo del rojo de capa completa |

## Cómo abrir o usar
- **Impresión:** en Bambu Studio, **Archivo › Abrir proyecto** con `3MF_POR_PIEZA/piece_cX_rY.3mf`. Probado con la
  02.08.02.61.
- **Perfil provisional:** Bambu Lab H2S, boquilla de 0,4 y «0.20mm Standard». No apliques escala, reparación,
  simplificación ni altura de capa variable.
- **Filamentos:**

| ID | Color | Uso |
|---|---|---|
| F1 | Crema `#F2E3C6` | Base |
| F2 | Rojo `#C6001A` | Franjas de capa completa: 17,4–18,4 / 20,0–21,0 / 23,8–24,8 mm sobre la base (capas 88–92, 101–105 y 120–124 a 0,2 mm) |
| F3 | Azul `#004EA8` | Zonas locales |
| F4 | Verde `#2E8B3E` | Zonas locales |

- **Ensamblaje:**
  - Respecto a la panorámica, r10 queda a la izquierda (Atlántico) y r1 a la derecha (Pacífico).
  - c3 es el borde del fondo.
  - Mapa de piezas: `COMPARATIVAS/03_limites_y_nombres_digital.png`.
- Todo el detalle está en `ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/LEEME/LEEME.md`.

## Manual
`ENTREGABLE/MAQUETA_1906_MULTICOLOR_FINAL/LEEME/LEEME.md` y `VALIDACION/INFORME_VALIDACION.md`.

## Tecnologías y librerías
- Python 3.12 con numpy, OpenCV, Pillow y matplotlib (multiprocessing para pintar las 30 piezas).
- Escritura directa del 3MF de Bambu:
  - atributo `paint_color` codificado a mano;
  - `layer_config_ranges.xml` con rangos de altura en el extrusor 2;
  - ajustes del proyecto: `top/bottom_color_penetration_layers=1`, `mmu_segmented_region_max_width=1`, sin torre de
    purga.
- Bambu Studio CLI (`--slice`, `--export-3mf`) para validar.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\1906\MAQUETA_1906_MULTICOLOR_FINAL.zip` (221 MB) | Mismo contenido que la carpeta copiada en `ENTREGABLE/` (verificado) |
| `D:\1906\MAQUETA_1906_MULTICOLOR_FINAL_v2_anterior.zip` (201 MB) | Versión anterior (v2: el rojo solo se veía al laminar) |
| `D:\1906\MAQUETA_1906_MULTICOLOR_FINAL\MAQUETA_1906_MULTICOLOR_FINAL\FINAL\` (`ENSAMBLAJE.zip` y un ensamblaje del 01/10) | Restos de versiones anteriores |
| `D:\1906\1906.zip` (267 MB: 4 fotos y el video `20260930_110600.mp4` de 211 MB) | Datos de entrada. Las 4 fotos y los fotogramas del video ya están en `COMPARATIVAS/referencias/`. El video no se copió por tamaño |
| `D:\1906\MAQUETA 1906 READY FINAL.zip` (61 MB) | Los 30 STL de entrada, idénticos a `STL_ORIGINALES/` |
| `D:\1906\work\` (2,8 GB: `cache*`, `clitest`, `deliver*`, `valid*_tmp`, `ref`, `stl`, el resto de `an/`) | Cachés, salidas intermedias y pruebas de la CLI. Se copiaron solo los scripts, las plantillas y los 2 datos intermedios necesarios |
| `__pycache__` | Caché de Python |

No hay secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno. El archivo más grande es `COMPARATIVAS/referencias/20260930_110318.jpg`, de 23 MB.

## Estado y pendientes
- **v3 entregada.** Esta línea de trabajo la sustituyó la versión del 21/10 (proyecto 09).
- **Pendientes de la v3:**
  - La impresora y el perfil están **sin confirmar**.
  - **5 piezas no caben** en la cama de la H2S (340 × 320 mm): c1_r5, c2_r3, c2_r9, c3_r2 y c3_r7.
  - En planta, el rojo de capa completa cubre ~15 % de la superficie, frente al ~2,3 % de la foto.
