# Portavasos circular «Día del Personal de Campo» (Ø 100 mm, monocolor)

## Qué es
Portavasos redondo de 100 mm para imprimir **todo en blanco** en la **Modix Big Meter V4**. Combina el formato circular
de `DATOS/Portavaso.png` con todo el interior del modelo hexagonal de `DATOS/Hexagonal.png`:
- la estrella y CANAL DE PANAMÁ;
- DÍA DEL, con líneas rojas a los lados;
- la franja azul inclinada, con PERSONAL DE recortado;
- CAMPO, el triángulo rojo y la franja azul inferior.

Como es de un solo color, cada color del diseño se convierte en una altura de relieve distinta.

## Autores y fechas
- Sesión de Claude Code del 16/11/2026 (carpeta `D:\portavasos`). No consta qué practicante la llevó (Julián Fumarola,
  Saúl Barría o Kelly Reyes).

## Versión incluida
`ENTREGABLE/Portavasos_Circular_D100.stl`, del 16/11/2026 a las 10:33. Original en
`D:\portavasos\Portavasos_Circular_D100.stl`.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/` | `Portavasos_Circular_D100.stl` (1 cuerpo cerrado) |
| `DOCUMENTACION/` | `Portavasos_Circular_vista_relieve.png` (cómo se verá impreso en blanco) y `Portavasos_Circular_mapa_alturas.png` (cada color del diseño = una altura) |
| `DATOS/` | `Portavaso.png` y `Hexagonal.png` (imágenes de partida) |
| `FUENTE/scripts_recuperados_de_la_sesion/` | `rectify.py`, `warp.py`, `seg.py`, `build.py` (primera versión, con íconos), **`build2.py` (final)**, `fonts.py`, `check*.py`, etc., reconstruidos desde la transcripción |

## Cómo abrir o usar
- **Medidas:** Ø 100 mm. Base de 3,0 mm y 4,4 mm en el aro, que tiene 3,5 mm de ancho, sube 1,4 mm y tiene el borde
  redondeado.
- **Relieve:**
  - Lo que era azul sube 1,0 mm.
  - Lo que era rojo sube 0,6 mm.
  - Lo que era blanco queda plano.
  - PERSONAL DE va recortado 1,0 mm dentro de la franja azul.
  - Chaflán inferior de 0,5 mm.
- **Impresión en la Modix Big Meter V4:**
  - Pieza acostada con el relieve hacia arriba, sin soportes.
  - Capa de 0,2 mm (o 0,1 mm), ancho de línea de 0,4–0,45 mm, con la detección de paredes finas activada.
  - 3 perímetros, 5 capas superiores y relleno del 15–20 %.
  - El alisado (ironing) es opcional.
- **Material:** para bebidas calientes conviene PETG o ASA. El PLA se ablanda a unos 55–60 °C.
- Validado con PrusaSlicer: 100 × 100 × 4,4 mm, `manifold = yes`, 1 parte, 26,7 cm³.

## Manual
No tiene manual. Para la impresora, consulta el manual de la Modix Big Meter V4 en la categoría
`04_MANUALES_DE_IMPRESORAS_3D`, si está incluido.

## Tecnologías y librerías
- Python 3.12 con numpy, opencv (rectificación de perspectiva y segmentación por color), manifold3d (CrossSection y
  extrusiones) y matplotlib (TextPath para el texto).
- Los textos usan fuentes reales de Windows parecidas a las de la imagen (Segoe UI), no las originales.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\portavasos\variante_con_iconos\` (`Portavasos_DiaPersonalCampo_D100.stl` y 2 PNG) | Primera versión, hecha solo con `Portavaso.png` (canasta, saco, cofre y figura saltando). La superó la versión con el interior del hexagonal |
| Carpeta temporal de la sesión (`rect.png`, `final_blue.png`, `final_red.png`, etc.) | Borrada. Solo se recuperaron los scripts |

No hay secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Entregado. Los trazos miden 0,6 mm o más, salvo las puntas de las tildes. El aro de la canasta, que medía 0,25 mm en
  la primera versión, se reforzó a 0,6 mm.
- No consta si ya se imprimió.
