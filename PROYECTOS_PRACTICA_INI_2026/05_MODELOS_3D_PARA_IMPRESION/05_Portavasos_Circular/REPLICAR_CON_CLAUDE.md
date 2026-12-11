# Replicar o continuar con Claude Code: Portavasos circular

## Contexto mínimo
Portavasos monocolor (blanco) de Ø 100 mm para la Modix Big Meter V4. Los colores del diseño se traducen a alturas de
relieve: azul +1,0 mm, rojo +0,6 mm y blanco plano. Las formas salen de fotos rectificadas y el texto de fuentes
reales.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py` y numpy 1.26.4, opencv (cv2), manifold3d y matplotlib. Todo está en el Python global de este PC.
  pip suele fallar por el proxy corporativo.
- Fuentes de `C:\Windows\Fonts` (Segoe UI y otras: ver `fonts.py`).
- Validación: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info Portavasos_Circular_D100.stl`.
- Disco C: casi lleno: trabaja en `D:\ClaudeTemp\portavasos`.

## Scripts (`FUENTE/scripts_recuperados_de_la_sesion/`)
La carpeta temporal se borró. Los scripts se **reconstruyeron desde la transcripción**: escrituras, Edit, heredocs y
parches `sed`/Python en orden. Leen y escriben imágenes intermedias en la carpeta actual. La cadena original fue:

1. `rectify.py`: detecta la elipse del portavasos en `D:\portavasos\Portavaso.png` (ruta absoluta).
2. `warp.py`: rectifica la perspectiva y genera `rect.png`.
3. `seg.py`: genera las máscaras de rojo y azul (`m_red.png`, `m_blue.png`).
4. `comps.py`, `zoom.py`, `probe.py`, `fonts.py`: análisis auxiliares.
5. `build.py`: primera versión, la variante con íconos. **Además escribe `final_blue.png` y `final_red.png`**, que son
   la estrella limpia que usa la versión final.
6. `build2.py <salida.stl>`: **versión final** con el interior del hexagonal, a escala de 0,13 mm/px. Genera el STL,
   `hex_levels.png` y `hex_render.png`.
7. `check.py`, `check2.py`: grosores mínimos y huecos estrechos para boquilla de 0,4.

```
cd D:\ClaudeTemp\portavasos\work
py rectify.py & py warp.py & py seg.py & py build.py & py build2.py D:\ClaudeTemp\portavasos\Portavasos_Circular_D100.stl
```
Ajusta las rutas absolutas de `D:\portavasos\...` si las imágenes están en otra carpeta. Están en `DATOS/`.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\portavasos (C: está lleno). Lee README.md y REPLICAR_CON_CLAUDE.md de
"<ruta>\05_Portavasos_Circular". Quiero <cambio: p. ej. Ø 90 mm / relieve azul de 1,2 mm / otro texto>. Parte de
FUENTE\scripts_recuperados_de_la_sesion\build2.py (py con numpy, cv2, manifold3d y matplotlib, sin pip). Se imprime
todo en blanco en la Modix Big Meter V4, así que cada color debe ser una altura de relieve distinta. Comprueba que el
STL sea un solo cuerpo cerrado y que los trazos midan 0,6 mm o más, y dame la ruta exacta.
```

## Decisiones de diseño y lecciones aprendidas
- **Monocolor:** el rojo y el azul se distinguen por la sombra, gracias a dos alturas distintas (0,6 y 1,0 mm). Ambas
  son múltiplos de 0,2 y 0,1 mm, así que el relieve cae en capas exactas.
- **Engrosado de trazos finos:** creaba «gotas» en las esquinas agudas, como las puntas de la estrella. Se limitó a
  los trazos realmente largos y finos.
- **Aro de la canasta:** en la primera versión medía unos 0,25 mm, que no se imprime. Se rehízo con un contorno limpio
  de 0,6 mm.
- **Cambio de alcance:** a mitad de la sesión apareció `Hexagonal.png`. El usuario quería el interior del hexagonal en
  formato circular. La primera versión quedó como `variante_con_iconos` en `D:\portavasos` y no se copió aquí.
- El chaflán inferior de 0,5 mm evita que la primera capa se ensanche («pata de elefante»).

## Cómo verificar que quedó bien
- `prusa-slicer-console --info` devuelve 100 × 100 × 4,4 mm, `manifold = yes`, `number_of_parts = 1` y unos
  26 740 mm³.
- Compara `hex_render.png` con `DOCUMENTACION/Portavasos_Circular_vista_relieve.png`.
