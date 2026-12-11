# Replicar o continuar el análisis de la cámara de Cocolí con Claude Code

## Contexto mínimo

`analyze_chamber.py` (paquete `chamber`, v1.3.0) lee una nube `.PTS` ASCII de una cámara de esclusa y produce validación, protuberancias, secciones, luz de barrido, mapas, modelos 3D y un reporte técnico, frente a un ancho ideal de 55 m. La especificación completa está en `DOCUMENTACION\Prompt.txt`. Para una nube nueva hay que repetir los dos modos y comparar con los resultados incluidos.

## Requisitos del equipo

- Windows 10, Python 3.12.10 llamado con `py`; `python` es el alias de la Store.
- Paquetes de `FUENTE\requirements.txt`: numpy 1.26, pandas 2.1, pyarrow, matplotlib 3.8, opencv 4.13, plotly 6.2, XlsxWriter, openpyxl, PyMuPDF y Pillow. **No** hay scipy, sklearn, open3d, pyvista, trimesh ni skimage, y **PyPI está bloqueado** (TLS no confiable): no intente instalar ni saltarse la verificación.
- Microsoft Edge en `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`, sin cabeza, para el PDF y las capturas. Para WebGL: `--use-angle=swiftshader --enable-unsafe-swiftshader`.
- RAM de 64 GB y 8 CPU lógicas. **C: casi lleno:** el programa fuerza su temporal a `<salida>\_tmp` y lo borra al terminar; ponga además `TEMP` y `TMP` en D:. La salida completa ocupa decenas de GB: trabaje en D:.

## Pasos para reconstruir, ejecutar y probar

1. Copie `FUENTE\` a D: y deje el `.PTS` en D: (el original está en `D:\coclímedia\cocoli admedina pts.pts`, 22,1 GB).
2. Entrega final, solo concreto y como un bloque:
   ```powershell
   py analyze_chamber.py "<nube>.pts" --barrido-completo --solo-concreto --output .\Barrido_Completo
   ```
3. Modo de secciones cada 5 m con el sistema de defensas:
   ```powershell
   py analyze_chamber.py "<nube>.pts" --output .\RESULTADOS_RECAMARA
   ```
4. Opciones útiles: `--ideal-width 55`, `--station-spacing 5`, `--registration auto|none|force`, `--k-sigma 3`, `--fender-min-relief 0.10`, `--attach-relief 0.10`, `--revalidate`. Ver `py analyze_chamber.py -h`.
5. Revise `07_REPORTE\QC_CHECKS.txt` y `VERIFICACION_ARCHIVOS.txt`, y abra los visores HTML.

## Prompt sugerido

```text
Eres un ingeniero especialista en nubes de puntos y metrología. Programa: analyze_chamber.py + paquete chamber v1.3.0
en <RUTA>\FUENTE (copia de PROYECTOS_PRACTICA_INI_2026\02_APLICACIONES_DE_ESCRITORIO_Y_WEB\06_Analisis_Camara_Cocoli).
Lee README.md, REPLICAR_CON_CLAUDE.md, DOCUMENTACION\Prompt.txt y ENTREGABLE\Barrido_Completo\07_REPORTE\RESUMEN_GLOBAL.txt.
Restricciones: Python 3.12 con `py`, sin scipy/open3d (PyPI bloqueado), todo en D: (C: lleno), Edge sin cabeza para PDF.
Nube nueva: <RUTA AL .PTS>. Ejecuta los dos modos (--barrido-completo --solo-concreto, y el de 5 m con defensas),
compara registro, líneas de defensa y luces de barrido con los resultados del 01/10/2026 y explica las diferencias.
No borres carpetas de resultados anteriores sin preguntarme.
```

## Decisiones de diseño y lecciones aprendidas

Tomadas de las memorias `cocoli-chamber-analysis` y `environment-constraints`.

- **El usuario quiere solo la pared de concreto.** El 01/10 corrigió: «te dije que omitieras las 2 defensas… solamente tomar toda la pared de concreto». El barrido final excluye:
  - la defensa fija;
  - las defensas de la línea de agua;
  - los elementos adosados: guías verticales, escaleras, anclajes y herrajes.

  Lo omitido va a `03_PROTUBERANCIAS\ELEMENTOS_OMITIDOS_DEFENSAS` y `05_MAPAS\ELEMENTOS_OMITIDOS_DEFENSAS`.
- **Cómo se separa el concreto** (`concrete.py`). Fuera de las defensas, el relieve es bimodal: concreto de 10 a 50 mm y elementos adosados de 150 a 250 mm, con un valle de 75 a 100 mm.
  - Núcleos: ≥ 100 mm en vertical o cerca de una defensa; ≥ 150 mm en cualquier lugar.
  - Histéresis: ≥ 50 mm conectado.
  - En la banda de la defensa fija, ≥ 50 mm cuenta como herraje.
  - El relieve se mide contra max(base, plano), porque la base se hunde junto a los nichos de las escaleras.
- **Lo propio de este conjunto de datos.**
  - Defensa fija en Z ≈ 26,8-27,35 m, con un relieve de unos 0,40 m.
  - Elementos de la línea de agua con un relieve de 0,62 a 0,64 m.
  - Guías verticales en pares, cada ~1,75 m, a los lados de los nichos de escalera.
- **Sin librerías nuevas.** KDTree, DBSCAN, RANSAC y los escritores de mallas se implementaron con numpy y OpenCV.
- **Espacio en disco.**
  - Escribir temporales grandes en `%TEMP%` llenó C: una vez.
  - Los *pickles* de exploración (`RESULTADOS_RECAMARA\_explore_tmp`, unos 13-22 GB) los debe borrar el usuario: el borrado automático lo bloqueó una comprobación de seguridad.
- **Los resultados se informan con su incertidumbre.** El registro en planta no se corrigió porque no se pudo corroborar. Los abultamientos que definen el mínimo se marcan como «por verificar en campo».

## Cómo verificar que quedó bien

- Con la misma nube y el modo final, `RESUMEN_GLOBAL.txt` repite los valores de la entrega:
  - luz de barrido 54,758 m a Z 24,888;
  - mínimo enfrentado 54,812 m en Y 114,288;
  - base 54,877 m;
  - 11 689 protuberancias.
- `QC_CHECKS.txt` no tiene fallos y `VERIFICACION_ARCHIVOS.txt` confirma que se abren todos los XLSX, PNG, PDF y HTML.
- Los visores HTML abren sin conexión.
