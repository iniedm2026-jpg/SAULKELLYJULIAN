# Replicar o continuar con Claude Code: Rampa de residuos H2S

## Contexto mínimo
Hay dos generadores paramétricos en Python:
- `generar_rampa.py`: rampa de 35 cm en una pieza con 4 escotillas, sus tapas a presión y la versión unida a la pieza
  de la impresora.
- `generar_piezas.py`: la misma rampa dividida en paneles planos con clips de flecha. Es la versión vigente.

Los dos parten de los STL originales del usuario (`Rampa.stl` y `Rampa unión a bambulabh2s.stl`), que deben estar en
la misma carpeta que los scripts.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`, **numpy** y **manifold3d**. Están en el Python global de este PC. Si faltan:
  `py -m pip install --user manifold3d`. Puede fallar por el proxy corporativo (SSL); en ese caso, avisa en vez de
  usar `--trusted-host`.
- Validación: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info <stl>`.
- Cama de la Bambu Lab H2S: 340 × 320 mm.

## Pasos exactos
```
cd FUENTE
py generar_rampa.py     :: crea Rampa_35cm_escotillas.stl, Rampa_35cm_con_union.stl y Tapas_escotilla_x4.stl, y ejecuta las comprobaciones
py generar_piezas.py    :: crea piezas\0..6_*.stl y montaje_vista_previa.stl, y comprueba clips e interferencias
```
Los scripts escriben junto a sí mismos (`HERE`) y en `piezas/`. Para no ensuciar el repositorio, cópialos antes a
`D:\ClaudeTemp\rampa`.

**Parámetros principales:**
- `generar_rampa.py`: `LARGO=350`, `ANGULO=24`, `E_SUELO=3.0`, `ESCOTILLAS=[85,140,195,250]`, `ESC_LARGO=40`,
  `ESC_ANCHO=41`, holguras de las tapas, `RANURA_TORN_ANCHO=8`, `GIRO_CAMA=47`.
- `generar_piezas.py`: `E_PARED=2.0`, `Z_BASE=-2.5`, clip (`CLIP_ANCHO=7`, `CLIP_RANURA=2.2`, `CLIP_PROF=10`,
  `CLIP_GANCHO=0.5`, `CLIP_HOLG=0.15`, `CLIP_REBAJE=0.8`) y posiciones de los clips.

## Prompt sugerido
```
Abre "<ruta>\06_Rampa_Residuos_Bambu_H2S" y lee README.md y REPLICAR_CON_CLAUDE.md. Copia FUENTE a
D:\ClaudeTemp\rampa y trabaja allí (C: está lleno). Es la rampa de residuos de la Bambu Lab H2S (cama 340 x 320),
generada con py + numpy + manifold3d (generar_rampa.py / generar_piezas.py). Quiero <cambio: p. ej. clips más
duros / 5 escotillas / rampa de 40 cm>. Cambia solo los parámetros necesarios, regenera, deja que pasen todas las
comprobaciones del script (comparación con la rampa original, interferencias, retención de clips, paso del tornillo)
y comprueba que cada pieza quepa en la cama. Dame las rutas exactas de los STL nuevos.
```

## Decisiones de diseño y lecciones aprendidas
- **Extremo alto intacto:** es el que pasa por la ventana de 62 × 124 mm de la pieza de unión, así que se conserva
  exactamente.
- **Detalle de encaje:** la primera versión olvidó un recorte en la pared lateral y un agujero de Ø2 mm cerca del
  extremo alto. El usuario lo detectó.
  - Desde entonces, el script **compara automáticamente** la rampa nueva con la original en los 268 mm comunes.
  - Se probó la comprobación quitando a propósito el recorte y el agujero: en los dos casos detecta el fallo.
- **Unión con la pieza de la impresora:** el agujero de Ø2 coincide con el tornillo inferior de la placa, y el recorte
  con la esquina de la ventana. Por eso la placa va pegada a la pared, no separada 22 mm. La ranura de 8 mm en la pared
  opuesta deja pasar el tornillo y un destornillador de hasta Ø7 mm. Sin la ranura, la comprobación falla.
- **Tapas de escotilla:**
  - Primero se hicieron con puentes que había que cortar. El usuario las quería quitar y poner.
  - Ahora apoyan en un escalón del hueco y se sujetan con dos lengüetas elásticas con gancho: 0,45 mm de agarre y
    unos 0,12 mm de juego.
- **Pared final vertical:** con la rampa a 24°, el suelo se alarga unos 18 mm más que la parte alta de las paredes.
  Impresa con el suelo en la cama, la pared queda inclinada 24° hacia dentro y no necesita soportes.
- **Versión por piezas:** las paredes pasaron de 1 a 2 mm para alojar los clips. La deformación de los clips es de
  ~0,9 %, segura en PLA. Las piezas miden como mucho 3 mm de alto, frente a los 184 mm de la versión en una pieza, que
  además tenía una placa de 1 mm que vibraba.

## Cómo verificar que quedó bien
- Las comprobaciones impresas por los dos scripts pasan.
- `prusa-slicer-console --info piezas\1_suelo.stl` devuelve 307,4 × 54,9 × 3,0 mm y `manifold = yes`.
- `montaje_vista_previa.stl` mide unos 404,5 × 55,0 × 186,4 mm, `manifold = yes`.
- En el laminador, la pared de unión solo cabe girada entre 60° y 62°.
