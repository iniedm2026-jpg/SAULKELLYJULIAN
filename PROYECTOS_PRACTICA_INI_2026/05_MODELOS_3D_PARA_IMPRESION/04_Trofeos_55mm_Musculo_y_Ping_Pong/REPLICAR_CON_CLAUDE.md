# Replicar o continuar con Claude Code: Trofeos «Músculo» y «Ping Pong» (55 mm)

## Contexto mínimo
Dos trofeos modelados desde una imagen, con escala única X/Z sacada de la foto:
- **Músculo:** extrusión de la silueta, 55 mm.
- **Ping Pong (trofeo 05 de la serie INI 2026):** 8 piezas sólidas por CSG exacto, a 55 mm y a 179,5 mm, con un
  proyecto de Bambu Studio en el que cada parte ya tiene su filamento.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`. Los scripts necesitan **scipy, scikit-image, trimesh, shapely y fast-simplification**, que no
  están en el Python global. Además, el global debe quedarse en **numpy 1.26.4** porque pandas lo necesita.
  - En la sesión se creó un venv: `py -m venv D:\ClaudeTemp\musculo\venv`, y luego
    `D:\ClaudeTemp\musculo\venv\Scripts\python.exe -m pip install numpy scipy scikit-image opencv-python-headless manifold3d trimesh shapely matplotlib pillow fast-simplification lxml networkx`.
  - **pip suele fallar por el proxy corporativo**, aunque el 16/11 funcionó. No instales nada en el Python global.
- Fuentes: `C:\Windows\Fonts\arialbd.ttf` y `ariblk.ttf`.
- **Rutas absolutas que leen los scripts del Ping Pong:**
  - `D:/modelar stl/fuente/logo_estrella.json` (también está en el proyecto 01, en `FUENTE/`).
  - `D:/modelar stl/Trofeos_Corregido_Final_v2.3mf`, del que toman el perfil de impresión H2S.
- Validación: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info <stl>`.
- Disco C: casi lleno: trabaja en `D:\ClaudeTemp\musculo`.

## Scripts (`FUENTE/scripts_recuperados_de_la_sesion/`)
La carpeta temporal se borró. Los scripts se **reconstruyeron desde la transcripción**: escrituras, heredocs y los
parches `sed`/Python aplicados en orden. No se han vuelto a ejecutar desde entonces. Usan una carpeta de trabajo
(`work`, `work3`) que hay que crear.

**Músculo:**

| Script | Función |
|---|---|
| `t02_mask.py`, `t03_zoombase.py` | Análisis de la imagen |
| `t04_trace.py`, `t05_figmask.py` | Silueta con precisión de subpíxel. Lee `D:/musculo/Músculo.png` |
| `t06_qa.py` | Control de calidad de la silueta |
| `t07_build.py work out` | Construye la malla: extrusión de 5 mm, redondeo R0,6, base y kit con espiga |
| `t08_render.py` | Vistas previas |
| `t09_export.py work <carpeta_salida>` | Exporta STL, 3MF y SVG |

**Ping Pong:**

| Script | Función |
|---|---|
| `p01_zoom.py` | Análisis de la foto |
| `p02_build.py`, `p03_render.py`, `p04_export.py` | v1 |
| `p05_series.py`, `p06_export.py` | v2, con texto |
| `p07_solidos.py <serie\|55> <work> <carpeta_salida>` | **v3 final**: genera `piezas_stl/` y el proyecto `*_BambuStudio.3mf` |

Ejemplo de la v3:
```
D:\ClaudeTemp\musculo\venv\Scripts\python.exe p07_solidos.py 55 D:\ClaudeTemp\musculo\work3 D:\ClaudeTemp\musculo\salida\05_ping_pong_55mm
D:\ClaudeTemp\musculo\venv\Scripts\python.exe p07_solidos.py serie D:\ClaudeTemp\musculo\work3 D:\ClaudeTemp\musculo\salida\05_ping_pong_escala_serie
```

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\musculo (C: está lleno). Lee README.md y REPLICAR_CON_CLAUDE.md de
"<ruta>\04_Trofeos_55mm_Musculo_y_Ping_Pong". Quiero <cambio: p. ej. el trofeo de ping pong a 80 mm / otra
disciplina con la misma base y placa de la serie INI 2026>. Usa como base FUENTE\scripts_recuperados_de_la_sesion
(p07_solidos.py para el ping pong; t07/t09 para el músculo) en un venv en D: (no instales nada en el Python global;
si pip falla por el proxy, avísame). Cada pieza debe ser un sólido cerrado de un solo color, sin solaparse, y el
proyecto de Bambu Studio debe traer cada parte con su filamento (1 azul, 2 blanco, 3 rojo, perfil H2S 0.4 PLA Basic).
Verifica con PrusaSlicer --info y dame las rutas exactas.
```

## Decisiones de diseño y lecciones aprendidas
- **Escala única desde la foto**, sin deformar: 0,09466 mm/px en el Músculo y 0,0466 mm/px en el Ping Pong.
- **Lo que no se ve en la foto se decide por diseño:** espesor de la figura de 5 mm, fondo de la base de 14 mm (Músculo)
  y 21,1 mm (Ping Pong).
- **Correcciones a la imagen de la IA:** se quitó un reflejo flotante bajo el bíceps y se cerró un microhueco de
  0,02 mm² en la estrella.
- **El usuario rechazó la v2 del Ping Pong** («hay muchas imperfecciones, que cada pieza sea un sólido que se pinte
  solo»). La raqueta hecha con vóxeles y marching cubes salía ondulada.
  - La v3 se hizo **todo por CSG exacto** con manifold3d: una pieza por color, sin solapes, asignada a su filamento en
    el 3MF.
  - No vuelvas a usar vóxeles para superficies que se ven.
- **Texto a 55 mm:** las letras miden entre 1,0 y 1,8 mm. Se engrosaron los trazos (offset de 0,06) y el relieve quedó
  en 0,4 mm.
- **Estanqueidad exacta:** `Manifold.simplify(1e-3)` y un bucle de estabilización en float32, comprobado con trimesh
  (`is_watertight`, `is_winding_consistent`). En el 3MF no se recentra (`ctr = 0`), así que las coordenadas son las
  mismas que en los STL.
- **Entorno:** en la sesión, pip actualizó numpy a 2.x en el Python global y rompió pandas. Se restauró numpy 1.26.4 y
  se pasó a un venv.

## Cómo verificar que quedó bien
- `prusa-slicer-console --info Musculo_trofeo_55mm.stl` devuelve 33,56 × 14,00 × 55,00 mm, `manifold = yes` y 1 parte.
- Las 8 `piezas_stl` son estancas. El 3MF abre en Bambu Studio con 8 partes y su filamento: no hay que pintar nada.
- El alto total es 55,000 mm (o 179,5 mm en la versión de la serie).
