# Replicar o continuar con Claude Code: Trofeo «La Chancla de Oro»

## Contexto mínimo
Trofeo del Día de la Madre recreado desde 9 capturas. Lo genera un script paramétrico de Blender
(`FUENTE/Blender_Fuente/script_generador/build_trofeo.py`) que construye las 5 piezas con conectores, las monta,
comprueba que no se interfieran, renderiza vistas y exporta los STL.

## Requisitos del equipo (PC del FabLab)
- Blender 5.0: `C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`. Se usó la 5.0.1, en modo `-b --factory-startup`.
- Fuente `C:\Windows\Fonts\GeorgiaPro-CondBold.ttf`. Si no está, el script usa `BOD_CB.TTF`.
- Python 3.12 con `py` y numpy para verificar los STL desde fuera. pip suele fallar por el proxy corporativo.
- Disco C: casi lleno: trabaja en `D:\ClaudeTemp\chancla`.
- Validación: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info <stl>`.

## Pasos exactos (regenerar todo)
```
cd FUENTE\Blender_Fuente\script_generador
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --factory-startup -P build_trofeo.py -- ^
  D:\ClaudeTemp\chancla\STL ^
  D:\ClaudeTemp\chancla\Trofeo_Chancla_de_Oro.blend ^
  D:\ClaudeTemp\chancla\vistas_previas ^
  sole_outline.json params.json cams.json
```
Argumentos: `<stl_dir> <blend_path> <render_dir> <outline_json> <params_json> [cams_json]`. Tarda unos 30 s. La
salida muestra las líneas `OK]`, `INTERF` (interferencias) y `todas`.

- **Para cambiar medidas o pose:** edita `params.json`. Ahí están `base` (W, D, H), `column` (radios), `plaque` y
  `sole` (ψ, β, γ, traslación `t` y escala `sigma`).
- **Para cambiar la holgura de los conectores:** edita `CLR = 0.20` en el script.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\chancla (C: está lleno). Abre "<ruta>\02_Trofeo_Dia_de_la_Madre_Chancla" y lee
README.md y REPLICAR_CON_CLAUDE.md. El trofeo "La Chancla de Oro" se genera con Blender 5.0 por línea de comandos
(build_trofeo.py + params.json). Quiero: <cambio, por ejemplo base de 100 mm de ancho / otra frase en la placa>.
Modifica params.json o el script, regenera las 5 piezas con conectores (holgura 0,2 mm), verifica que sean estancas
y sin interferencias, exporta los STL a una carpeta NUEVA y vacía, y termina la respuesta con la ruta exacta para
copiar y pegar.
```

## Decisiones de diseño y lecciones aprendidas
- **Cómo quiere el usuario las entregas:**
  - Modelar en Blender y dividir en piezas imprimibles con conectores.
  - Dejar solo los STL en una carpeta nueva, vacía y específica. El .blend va aparte.
  - **Terminar siempre con la ruta absoluta** del resultado.
- **Escala:** las capturas no traen medidas, así que el ancho de la base se fijó en 86 mm. No se escala en el
  laminador porque los conectores cambiarían.
- **Calibración:** las cámaras se calibraron con las esquinas de la base, realzando el contraste, porque la esquina
  superior era ambigua (blanco sobre gris). Después se hizo un ajuste conjunto por IoU de silueta contra máscaras
  doradas. Resultado: la suela solapa en un 90 % y un 87 % en las dos vistas frontales.
- **Booleanos:** el solver `MANIFOLD` de Blender 5 resolvió las 76 aristas no-manifold de la columna en 2 s. Para el
  texto y la tira se usó `EXACT` con `use_self` y `use_hole_tolerant`.
- **Verificación fuera de Blender:** un verificador externo encontró 5 aristas dudosas en la suela. Eran vértices casi
  coincidentes (< 0,0001 mm) que se funden al pasar a float32 en el STL. Se corrigió antes de exportar.
- **Conectores:**
  - La espiga en «D» obliga a montar la base en una sola posición.
  - La cabeza de la columna copia el dibujo de la suela, así que encaja sin girar.
  - El techo del agujero de la columna es cónico para imprimir sin soportes.

## Cómo verificar que quedó bien
- `prusa-slicer-console --info 00_Trofeo_Completo_Ensamblado.stl` devuelve `manifold = yes`, 5 partes y
  86 × 124,04 × 182,35 mm.
- Cada pieza da `manifold = yes` y `number_of_parts = 1`.
- La salida de Blender no informa interferencias entre piezas: el volumen de intersección por pares es 0.
- Los renders de `vistas_previas/` se superponen a las capturas de `DATOS/`.
