# Trofeo «La Chancla de Oro» (Día de la Madre)

## Qué es
Trofeo para el Día de la Madre: una chancla dorada inclinada sobre una columna estriada y un pedestal con la placa
«LA CHANCLA DE ORO / DE LA MEJOR / MAMÁ». Se recreó en Blender a partir de 9 capturas de un modelo hecho antes (en
`DATOS/capturas_referencia/`). Está dividido en **5 piezas con conectores** para imprimirlas por separado y por
colores.

## Autores y fechas
- Trabajo de los practicantes (Julián Fumarola, Saúl Barría y Kelly Reyes). En la presentación de la práctica figura
  «Chancla para el Día de la Madre» en «Impresiones 3D para la división», dentro de los trabajos en conjunto. No consta
  quién llevó la sesión.
- Sesión de Claude Code del 18/11/2026 (carpeta `D:\trofeo día de la madre`).

## Versión incluida
Única versión final, del 18/11/2026 a las 16:26. Original en `D:\trofeo día de la madre\`, carpetas
`STL_Trofeo_Chancla_Final\` y `Blender_Fuente\`.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/STL_Trofeo_Chancla_Final/` | `01_Base_Pedestal.stl`, `02_Placa_Frontal.stl`, `03_Columna.stl`, `04_Suela_Chancla.stl`, `05_Tira_Chancla.stl` y `00_Trofeo_Completo_Ensamblado.stl` (solo para verlo, no para imprimir) |
| `FUENTE/Blender_Fuente/` | `Trofeo_Chancla_de_Oro.blend`, `script_generador/` (`build_trofeo.py`, `params.json`, `sole_outline.json`, `cams.json`) y `vistas_previas/` (renders de comprobación) |
| `DATOS/capturas_referencia/` | Las 9 capturas originales (`Screenshot 2026-11-18 *.png`) |

## Cómo abrir o usar
- **Medidas:** el conjunto mide **86 × 124 × 182 mm**. Las capturas no traían medidas: se fijó el ancho de la base en
  86 mm y lo demás sale de las proporciones.
- **Piezas, colores y conectores:**

| Archivo | Pieza | Color | Conectores |
|---|---|---|---|
| `01_Base_Pedestal.stl` | Pedestal de 86 × 82 × 63 mm | Blanco | Espiga en «D» de Ø14 arriba, que solo entra en una posición, y 2 pernos de Ø4 en el hueco de la placa |
| `02_Placa_Frontal.stl` | Placa con el texto en relieve | Dorado | 2 agujeros traseros para los pernos |
| `03_Columna.stl` | Columna estriada con molduras | Blanco | Agujero en «D» abajo y espiga de Ø8 arriba. La cabeza copia el dibujo de la suela |
| `04_Suela_Chancla.stl` | Suela de 163 mm con dibujo | Dorado | Agujero para la espiga y 3 agujeros pasantes para la tira |
| `05_Tira_Chancla.stl` | Tira en Y trenzada | Dorado | 3 pines de Ø4 |

- **Encajes:** todos tienen 0,2 mm de holgura por lado, pensada para boquilla de 0,4. **No escales en el laminador**:
  la holgura cambiaría. Para otro tamaño, regenera con `params.json`.
- **Orientación:** cada STL ya viene apoyado en su mejor posición.
- **Soportes:** la base, la placa, la columna y la suela no los necesitan. La tira sí: usa soportes de árbol.
- **Montaje:** una gota de cianoacrilato en cada unión.
- **Impresora:** las sesiones no dicen cuál se usó. La presentación muestra la chancla impresa.

## Manual
No tiene manual.

## Tecnologías y librerías
- Blender 5.0.1 en modo `-b`: bmesh, modificadores booleanos con el solver MANIFOLD y EXACT, y texto con la fuente
  Georgia Pro Condensed Bold.
- Exportación STL con `wm.stl_export`.
- Python con numpy.
- Calibración de cámaras con Levenberg–Marquardt y Nelder–Mead contra las capturas.

## Archivos no incluidos
- Carpeta temporal de la sesión (`test*`, `build`, `final_render`): ya estaba vacía.
- No hay secretos ni versiones anteriores en `D:\trofeo día de la madre`.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Terminado: las 5 piezas son estancas (comprobado dentro de Blender y leyendo los STL por fuera) y montadas no se
  interfieren.
- Para cambiar el tamaño o la pose, edita `params.json` y regenera. No lo escales en el laminador.
