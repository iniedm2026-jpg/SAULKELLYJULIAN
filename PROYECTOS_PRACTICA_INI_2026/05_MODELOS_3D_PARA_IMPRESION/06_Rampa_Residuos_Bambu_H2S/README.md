# Rampa de residuos para la Bambu Lab H2S (35 cm, escotillas, por piezas)

## Qué es
Rampa que recoge los residuos (purgas) de la **Bambu Lab H2S**, rediseñada a partir de la rampa original del usuario
(`FUENTE/Rampa.stl`) y de su pieza de unión a la impresora (`FUENTE/Rampa unión a bambulabh2s.stl`). Cambios:
- **35 cm de largo**.
- **Pared final vertical** con la rampa instalada a 24°.
- **4 escotillas** en el suelo con tapas que se quitan y se ponen a presión.
- La pieza de unión va integrada, con una ranura para meter el tornillo inferior.
- Todo está **dividido en piezas planas** que se ensamblan con clips de flecha, para imprimir sin soportes y con menos
  tiempo y filamento.

## Autores y fechas
- La rampa original la diseñó el usuario («una rampa que hice»). Lleva en relieve la firma **«by JF»**, que coincide
  con las iniciales de Julián Fumarola, aunque las sesiones no lo confirman.
- El rediseño se hizo con Claude Code el 11/11/2026 (carpeta `D:\rampabambulab`).

## Versión incluida
Última versión, **por piezas**, del 11/11/2026 a las 12:47. Original en `D:\rampabambulab\piezas\`. Los generadores
`generar_rampa.py` y `generar_piezas.py` son del mismo día.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/piezas/` | `0_prueba_clip.stl`, `1_suelo.stl`, `2_pared_union.stl`, `3_pared_frontal.stl`, `4_tapa_extremo_alto.stl`, `5_pared_final.stl`, `6_tapas_escotilla_x4.stl` y `montaje_vista_previa.stl` (solo para ver, **no imprimir**) |
| `FUENTE/` | `generar_rampa.py` (rampa en una pieza y tapas), `generar_piezas.py` (versión por piezas, que importa `generar_rampa`) y los STL originales del usuario que leen los scripts: `Rampa.stl` y `Rampa unión a bambulabh2s.stl` |

## Cómo abrir o usar
**Piezas:**

| Archivo | Pieza | Tamaño | En la cama de la H2S (340 × 320) |
|---|---|---|---|
| `0_prueba_clip.stl` | Trozo de suelo y pared con un clip | pequeña | **Imprímela primero** |
| `1_suelo.stl` | Suelo con 4 escotillas y hueco de salida | 307 × 55 × 3 mm | Cabe recta |
| `2_pared_union.stl` | Pared trasera con la placa de unión | 404 × 186 × 2,5 mm | Ya girada 61°: solo cabe entre 60° y 62° |
| `3_pared_frontal.stl` | Pared delantera con la ranura del tornillo | 351 × 42 × 2 mm | Ya girada 37° |
| `4_tapa_extremo_alto.stl` | Tapa del lado de la impresora | 42 × 55 × 2 mm | Cabe recta |
| `5_pared_final.stl` | Pared final, vertical una vez montada | 47 × 55 × 2 mm | Cabe recta |
| `6_tapas_escotilla_x4.stl` | 4 tapas iguales e intercambiables | — | Boca abajo |

**Impresión:** PLA, capa de **0,2 mm**, todas las piezas planas y sin soportes. El texto «Bambu Lab H2S» y la firma
quedan hacia arriba.

**Montaje (23 clips):**
1. Encaja el suelo en la tapa alta.
2. Pon la pared de unión, que recibe los 6 clips del suelo y los 2 de la tapa.
3. Encaja la pared final.
4. Presiona la pared frontal de un extremo al otro.
5. Pon las tapas de las escotillas.

Para desmontar un clip, aprieta sus dos patas con unas pinzas.

**Escotillas:** centros a 85, 140, 195 y 250 mm del extremo bajo. Huecos de 40 × 41 mm. Las tapas se cierran desde
arriba con un clic y se abren empujando desde abajo.

**Medidas que cambian respecto a la original:**
- Paredes de 2 mm (antes 1 mm), que crecen hacia fuera: el canal interior sigue midiendo 51 mm.
- Suelo de 3 mm.
- Las paredes bajan 2,5 mm por debajo del suelo.
- El montaje mide unos 404 × 55 × 186 mm y suma unos 100 cm³ de piezas.

**Ajuste de los clips:** si entran muy duros, sube `CLIP_HOLG` (0,15). Si quedan flojos, sube `CLIP_GANCHO` (0,5). Los
dos están en `generar_piezas.py`. Después ejecuta `py generar_piezas.py`.

## Manual
No tiene manual. Para la H2S, consulta la categoría `04_MANUALES_DE_IMPRESORAS_3D`, si está incluido.

## Tecnologías y librerías
- Python 3.12 con numpy y **manifold3d** (CSG).
- STL binario escrito con `struct`.
- Comprobaciones automáticas en los scripts:
  - comparación con la rampa original en la zona común (diferencia máxima de 0,002 mm);
  - interferencias entre piezas y retención de los clips;
  - paso del tornillo y de un destornillador de Ø7 mm por la ranura.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\rampabambulab\Rampa_35cm_escotillas.stl`, `Tapas_escotilla_x4.stl` (12:28) | Versión anterior, en una pieza. Se regenera con `generar_rampa.py` |
| `D:\rampabambulab\Rampa_35cm_con_union.stl` (12:28) | Versión anterior: rampa y unión en una pieza, girada 47° en la cama. Se regenera con `generar_rampa.py` |
| `D:\rampabambulab\__pycache__\` | Caché de Python |

Los originales del usuario (`Rampa.stl` y `Rampa unión a bambulabh2s.stl`) sí se copiaron, en `FUENTE/`. No hay
secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Diseño verificado en el modelo, pero **ninguna pieza se había impreso** al cerrar la sesión. Imprime primero
  `0_prueba_clip.stl` y ajusta `CLIP_HOLG` o `CLIP_GANCHO` si hace falta.
- Supuestos de diseño:
  - 24° es el ángulo real de instalación.
  - Los 35 cm se miden a lo largo de la rampa.
  - La placa de unión va pegada a la pared, no separada 22 mm como en los archivos originales.
