# Replicar o continuar con Claude Code: Trofeos INI 2026

## Contexto mínimo
Proyecto de Bambu Studio con 4 trofeos generados con IA (MakerLab «Image to 3D v2»). La malla y la pintura se
corrigieron por script. La versión vigente es `ENTREGABLE/Trofeos_Corregido_Final_v2.3mf`. El usuario revisa en Bambu
Studio y reporta los defectos de uno en uno con capturas; pide precisión y que **no se cambie nada fuera de lo pedido**.

## Requisitos del equipo (PC del FabLab)
- Windows 10. El disco C: está casi lleno: trabaja en `D:\ClaudeTemp\<proyecto>` y manda allí los temporales.
- Python 3.12 con el lanzador `py`; en Bash no uses `python`, que es el alias de la Store. En el Python global hay
  numpy 1.26.4, manifold3d, opencv, lxml, matplotlib, Pillow y openpyxl.
- **pip suele fallar por el proxy corporativo** (rompe la verificación SSL). No uses `--trusted-host` sin permiso.
  Tampoco instales nada en el Python global: pandas necesita numpy 1.26.4. Si hace falta, crea un venv en D:.
- Blender 5.0 por script:
  `"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --factory-startup --python script.py -- args`.
  Trae numpy y el solver booleano `MANIFOLD`, rápido y robusto.
- Validación independiente de STL:
  `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info archivo.stl` (manifold, tamaño, volumen).
- CLI de Bambu Studio 02.08.04.57:
  `"C:\Program Files\Bambu Studio\bambu-studio.exe" --slice 0 --outputdir <dir> --export-3mf x.3mf entrada.3mf`.
  No imprime nada en consola; deja `plate_1.gcode` y `result.json`. Si el archivo es de una versión más nueva, añade
  `--allow-newer-file`.

## Pasos
1. Copia el 3MF a una carpeta de trabajo en `D:\ClaudeTemp\trofeos` y descomprímelo. Es un ZIP: la malla está en
   `3D/Objects/object_1.model` y la pintura en el atributo `paint_color` de cada triángulo.
2. Haz los cambios por script: lee los vértices y triángulos, modifica, reescribe el `.model` y vuelve a comprimir.
3. Valida laminando con la CLI de Bambu y revisa el G-code: perímetros «classic», sin detección de paredes finas.
4. Si cambias algo, guarda con otro nombre (`..._v3.3mf`) y deja intacta la v2.

Para regenerar la serie paramétrica de STL (no es la que se imprime):
```
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --factory-startup --python FUENTE\trofeos.py -- D:\ClaudeTemp\trofeos\STL 1,2,3,4
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --factory-startup --python FUENTE\render.py -- D:\ClaudeTemp\trofeos\STL 1,2,3,4 vista.png front
```
`trofeos.py` usa las fuentes de `C:\Windows\Fonts` y `logo_estrella.json`, que está en la misma carpeta.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\trofeos (C: está lleno). Tengo el proyecto de Bambu Studio
"<ruta>\ENTREGABLE\Trofeos_Corregido_Final_v2.3mf" con 4 trofeos (baloncesto, saco, cofre y Just Dance) en un solo
objeto, pintados con 3 filamentos (1 azul, 2 crema, 6 rojo) para una Bambu Lab H2S 0.4 con PLA. Lee primero
README.md y REPLICAR_CON_CLAUDE.md de esa carpeta. Quiero que corrijas SOLO esto: <defecto, con captura>. No cambies
nada más. Trabaja por script sobre el 3MF (malla y paint_color), sin pip: Blender 5.0 por línea de comandos o
py con numpy/manifold3d. Valida laminando con la CLI de Bambu Studio. Guarda el resultado como un 3MF nuevo con otro
nombre y dime la ruta exacta.
```

## Decisiones de diseño y lecciones aprendidas
- **No sustituyas el modelo de la IA por uno propio.** Al principio se generaron STL nuevos con `trofeos.py`, pero el
  usuario imprime el 3MF de MakerLab. Parte siempre del último 3MF.
- **Formato `paint_color` de Bambu:**
  - Es un hex invertido de nibbles, con el bit 0 primero.
  - Hoja: si el estado es menor que 3, el nibble es `s<<2` («4» = filamento 1, «8» = filamento 2). Si es 3 o más, es
    «C» + (s−3): «0C» = filamento 3 … «9C» = filamento 12.
  - Nodo dividido en 3 lados: nibble 3, con los hijos en orden 3, 2, 1, 0.
  - Con esto se pinta detalle fino sin tocar la malla. Se verificó laminando.
- `bmesh.ops.dissolve_degenerate` sobre resultados booleanos rompió la topología manifold. Es mejor dejar las pocas caras
  de área cero, que el laminador elimina.
- **Las paredes de menos de ~0,5 mm desaparecen al laminar a escala 1** (perímetros «classic», sin detección de
  paredes finas). Por eso la v2 engrosó la pared trasera de la tapa del cofre a un mínimo de 0,55 mm.
- Las piezas que flotaban sueltas en el original, como la llave o el aro con el balón, se unieron con postes ocultos.

## Cómo verificar que quedó bien
- `bambu-studio.exe --slice 0 ...` termina con `result.json` → `"error_string": "Success."`.
- En la vista de capas, el cofre no tiene huecos, las cabezas están unidas al cuerpo y el texto y el logo de la placa
  se leen.
- El conjunto mide 99,9 × 29,0 × 52,8 mm y tiene 4 cuerpos, uno por trofeo.
