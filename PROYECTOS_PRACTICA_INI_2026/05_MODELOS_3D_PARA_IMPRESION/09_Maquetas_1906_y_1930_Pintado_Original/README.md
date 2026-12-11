# Maquetas topográficas 1906 y 1930: 30 piezas pintadas cada una, separadas para imprimir

## Qué es
Dos rompecabezas topográficos del área del Canal: **1906** y **1930**, este último ya con el lago Gatún. Cada uno tiene
30 piezas (c1–c3 × r1–r10).

El usuario había pintado cada maqueta **armada** en Bambu Studio («ENSAMBLADA»). Aquí se **separaron las 30 piezas
conservando ese pintado original triángulo a triángulo**. Cada pieza va **en su propia placa** de la Bambu Lab H2S y
hay además un 3MF por pieza.

Es la **última versión** de la maqueta 1906 (21/10/2026) y la de 1930 (20/10/2026). La versión anterior de 1906, del
02/10 y con colores deducidos de fotos, está en el proyecto `08_Maqueta_1906_Multicolor`.

## Autores y fechas
- Según la presentación de la práctica, las maquetas topográficas 1906 y 1930 son trabajo de **Saúl Barría**.
- **1930:** 20/10/2026. **1906:** 21/10/2026. Carpeta `D:\Maqueta`.
- El código tiene el estilo de las sesiones de Claude Code, pero **no hay transcripción ni memoria de estas sesiones en
  este PC**.
- Las fuentes de este README son los scripts (`_trabajo*/scripts`), los JSON de `out/` y las hojas de verificación.

## Versión incluida
- **1906:** `D:\Maqueta\MAQUETA 1906 FINAL PARA SEPARAR\`, del 21/10/2026 a las 12:01.
- **1930:** `D:\Maqueta\MAQUETA 1930 FINAL PARA SEPARAR\`, del 20/10/2026 a las 16:59–17:41.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/MAQUETA 1906 FINAL PARA SEPARAR/` | `MAQUETA_1906_DESARMADA_PINTADA_FINAL.3mf` (30 placas, una pieza por placa), `MAQUETA_1906_PIEZAS_PINTADAS/` (30 3MF individuales) e `INFORME_VERIFICACION_MAQUETA_1906/` (`VERIFICACION_MAQUETA_1906.xlsx`, vistas previas y `PLACAS/` con 30 miniaturas) |
| `ENTREGABLE/MAQUETA 1930 FINAL PARA SEPARAR/` | `MAQUETA_1930_DESARMADA_PINTADA_FINAL.3mf`, `MAQUETA_1930_PIEZAS_PINTADAS/` (30 3MF), `VALIDACION_CALIDAD_MAQUETA_1930.xlsx` y 2 vistas previas |
| `DATOS/1906/` | `MAQUETA_1906_ENSAMBLADA14 (1).3mf` (pintado del usuario, armado) y `MAQUETA 1906 READY FINAL_puzzle_3x10.zip` (30 STL) |
| `DATOS/1930/` | `MAQUETA_1930_ENSAMBLADA_FINAL.3mf` (pintado del usuario, armado) y `MAQUETA 1930 READY FINAL.zip` (30 STL) |
| `FUENTE/_trabajo/` | `scripts/` (cadena de la 1930) y `out/*.json` (correspondencias, plan de placas y validación) |
| `FUENTE/_trabajo_1906/` | `scripts/` (la misma cadena, más `analyze1906.py`, `prepare1906.py`, `mesh1906.py`, `validate1906.py`, `qa1906.py` y `slice_all_1906.sh`) y `out/*.json` |

## Cómo abrir o usar
- **Impresión:**
  - Abre el `*_DESARMADA_PINTADA_FINAL.3mf`, que trae las 30 placas, o un 3MF de `*_PIEZAS_PINTADAS/`.
  - Perfil guardado: **Bambu Lab H2S con boquilla de 0,2 mm, «0.10mm Standard @BBL H2S 0.2 nozzle», Bambu PLA Basic**.
  - Las piezas se giraron solo en Z para que quepan, con una pieza por placa, y se dejó un hueco cuadrado libre para la
    torre de purga.
- **Filamentos de 1906 (6):** crema `#EED39D`, rojo `#E10000`, azul `#0086D6`, verde `#276943`, azul oscuro `#004188`
  y celeste `#04D5EC`. Las hojas de pintado contabilizan sobre todo crema, rojo, azul y verde.
- **Filamentos de 1930 (4):** crema `#EED39D`, rojo `#E10000`, azul `#0086D6` y verde `#3F8E43`.
- **Ensamblaje:** usa `VISTA_PREVIA_MAQUETA_REENSAMBLADA.png` y la hoja «Encaje (reensamblado)» del Excel. Los
  contornos vecinos coinciden: solape de 0 mm² y separación de 0 mm.

## Manual
No hay manual. Los informes de verificación en Excel hacen de documentación: pestañas de verificación de piezas,
encaje, pintado por pieza, casos especiales y placas.

## Tecnologías y librerías
- Python 3.12 con numpy, matplotlib y openpyxl.
- Lectura y escritura literal de los `.model` del 3MF de Bambu, conservando `paint_color` y `face_property` por
  triángulo.
- Decodificador propio de `paint_color` (TriangleSelector).
- CLI de Bambu Studio para laminar cada 3MF (`slice_all*.sh`, 3 en paralelo).

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\Maqueta\MAQUETA 1906 FINAL PARA SEPARAR\MAQUETA_1906_LISTA_PARA_IMPRIMIR.zip` (81 MB) | ZIP con el mismo contenido que el 3MF desarmado, `PIEZAS_PINTADAS/` y el informe, ya copiados (verificado por MD5) |
| `D:\Maqueta\_trabajo\{3mf_in, cli_test, zip_in, out/*.3mf...}` (≈ 455 MB) y `D:\Maqueta\_trabajo_1906\{3mf_in, 3mf_src, cli_test, zip_in, out/...}` (≈ 550 MB) | Entradas descomprimidas, salidas intermedias y pruebas de la CLI. Se regeneran desde `DATOS/` con los scripts |
| `__pycache__` | Caché de Python |

No hay secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno. El más grande es `MAQUETA 1930 READY FINAL.zip`, de 60 MB.

## Estado y pendientes
- **1930:** las 30 piezas se laminan bien con la CLI de Bambu Studio («Success» en las 30).
- **1906:** 25 de 30 laminan bien.
  - Hay **5 piezas que se salen de la cama de la H2S** entre 0,4 y 1,8 mm por un lado, incluso giradas: c1_r5, c2_r3,
    c2_r9, c3_r2 y c3_r7.
  - En su placa, la CLI responde «One of the plate is empty or has no object fully inside it» y `validacion.json`
    marca `dentro_placa: false`. Son las mismas 5 piezas que ya no cabían en la v3 (proyecto 08).
  - No consta cómo se imprimieron.
- **Casos especiales de 1906** (pestaña del Excel):
  - c2_r1 y c3_r1 venían partidas en 2 objetos y se fusionaron con su pintado literal.
  - En c2_r4 se restauró una micro-isla de 8 triángulos (≈ 0,28 mm) que faltaba, sin pintar.
