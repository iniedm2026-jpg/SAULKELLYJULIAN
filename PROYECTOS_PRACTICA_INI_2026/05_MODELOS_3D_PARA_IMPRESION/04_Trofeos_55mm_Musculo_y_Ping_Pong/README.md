# Trofeos de 55 mm: «Músculo» y «Ping Pong» (trofeo 05 de la serie INI 2026)

## Qué es
Dos trofeos pequeños modelados desde imágenes en la misma sesión de Claude Code (carpeta `D:\musculo`):

1. **Músculo:** brazo flexionado sobre una estrella con base, de **55,00 mm de alto**, modelado desde `DATOS/Músculo.png`
   (imagen generada por IA). Hay una pieza única y un kit de dos piezas para FDM.
2. **Ping Pong (trofeo 05):** una raqueta vertical con la bola al pie, sobre la base y la placa de la serie «Día del
   Personal de Campo INI 2026». Tiene texto, logo y 8 piezas sólidas de un solo color cada una. Se hizo desde
   `DATOS/pinpon trofeo.jpeg` en dos escalas: **55 mm** y **179,5 mm** (la escala de la serie).

## Autores y fechas
- Sesión de Claude Code del 16/11/2026: el Músculo entre las 10:42 y las 11:05 y el Ping Pong v1–v3 entre las 13:05 y las
  16:04 (hora local). No consta qué practicante la llevó (Julián Fumarola, Saúl Barría o Kelly Reyes).

## Versión incluida
- **Músculo:** única versión, `D:\musculo\modelo_3d\`, del 16/11/2026 a las 11:05.
- **Ping Pong:** v3 («piezas sólidas»), `D:\musculo\modelo_3d_pingpong\`, del 16/11/2026 a las 16:00–16:04.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/modelo_3d/` | `Musculo_trofeo_55mm.stl` / `.3mf` (pieza única), `Musculo_kit_A_figura_plana.stl` y `Musculo_kit_B_base.stl` (kit FDM), `Musculo_perfil_figura_mm.svg` (perfil 2D en mm), `Musculo_vista_previa.png` y `LEEME.txt` (ficha técnica) |
| `ENTREGABLE/modelo_3d_pingpong/` | `05_ping_pong_55mm/` y `05_ping_pong_escala_serie/`: cada una con un proyecto de Bambu Studio (`*_BambuStudio.3mf`) y `piezas_stl/` (8 STL numerados con su color). También `05_ping_pong_vista_previa.png` y `LEEME.txt` |
| `DATOS/` | `Músculo.png` y `pinpon trofeo.jpeg` (imágenes de partida) |
| `FUENTE/scripts_recuperados_de_la_sesion/` | `t02`–`t09` (Músculo) y `p01`–`p07` (Ping Pong), reconstruidos desde la transcripción |

## Cómo abrir o usar
**Músculo:**
- Medidas: **55,00 mm de alto**; ancho máximo 33,56 mm; base de 33 × 14 × 6 mm; figura de 5 mm de espesor; volumen
  6,59 cm³ (unos 8 g de PLA).
- **Resina:** imprime la pieza única inclinada 30–45°, con soportes ligeros por detrás.
- **FDM:** usa el kit. La figura va acostada sin soportes, con capa de 0,12–0,16 mm, boquilla de 0,4 y 3 perímetros.
  La base va de pie. Se unen con una espiga de 3 mm y 0,15 mm de holgura por lado, y se pegan con cianoacrilato.
- Detalle mínimo: trazos de unos 0,9 mm y cortes de unos 0,8 mm.

**Ping Pong:**
- Abre `05_ping_pong_55mm/05_ping_pong_55mm_BambuStudio.3mf` y responde **Sí** a cargar la configuración del proyecto.
  Perfil: **Bambu Lab H2S 0.4, PLA Basic**.
- Es un objeto con 8 partes, ya asignadas a su filamento:

| Parte | Filamento |
|---|---|
| Base | 1 azul `#122961` |
| Placa | 2 blanco `#EBEBE6` |
| Texto azul y logo | 1 azul |
| PING PONG y logo rojo | 3 rojo `#CC1F1A` |
| Mango y madera de la raqueta | 2 blanco |
| Goma frontal | 3 rojo |
| Goma trasera | 1 azul |
| Bola | 2 blanco |

- Imprímelo de pie, con soportes de árbol solo bajo la pala. Para el texto de 55 mm usa capa de 0,12 mm (o 0,08). El
  relieve es de 0,4 mm, con trazos engrosados.
- **No escales la versión de la serie (179,5 mm) a 55 mm:** el texto quedaría demasiado fino.
- Versión de 55 mm: base de 34,3 × 22,1 mm. Pala de 20,8 × 21,9 mm, mango de 11 mm a la vista y bola de Ø 6,1 mm.

## Manual
No tiene manual. Las fichas técnicas son `ENTREGABLE/modelo_3d/LEEME.txt` y `ENTREGABLE/modelo_3d_pingpong/LEEME.txt`.

## Tecnologías y librerías
- Python 3.12 en un venv temporal con numpy 2.x, scipy, scikit-image (marching cubes), opencv, **manifold3d** (CSG),
  trimesh, shapely, fast-simplification, matplotlib (texto con TextPath), lxml y networkx.
- 3MF de Bambu Studio escrito a mano, con el perfil tomado de `Trofeos_Corregido_Final_v2.3mf`.
- Base, placa, logo y textos copian las cotas de `D:\modelar stl\fuente\trofeos.py` (proyecto 01). Fuentes: Arial Bold
  y Arial Black.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\musculo\modelo_3d_pingpong\versiones_anteriores\` (v1 sin texto y v2 con texto por vóxeles, 46 MB) | Versiones anteriores |
| `D:\musculo\modelo_3d_pingpong\05_ping_pong_escala_serie\05_ping_pong_multicolor_montado.3mf` (16/11, 17:26) | Lo guardó Bambu Studio después de la entrega, pero tiene la geometría de la **v2** (6 partes de vóxeles, mismas caras que la v2). No es la v3 |
| Venv y carpetas de trabajo de la sesión (`work`, `work3`) | Borrados. Solo se recuperaron los scripts |

No hay secretos.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Músculo:** terminado. Las 3 mallas son estancas, comprobado con PrusaSlicer.
- **Ping Pong v3:** entregado. Las 8 mallas son cerradas y no se solapan. En la sesión no se pudo abrir en Bambu Studio
  para comprobarlo visualmente: revísalo al cargarlo.
- El fondo de la base y el espesor de la figura del Músculo no se ven en la foto. Se fijaron por criterio de diseño
  (14 mm y 5 mm).
