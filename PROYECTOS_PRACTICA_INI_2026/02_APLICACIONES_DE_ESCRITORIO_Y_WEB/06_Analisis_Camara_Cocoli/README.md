# Análisis geométrico de la cámara de Cocolí (nube de puntos)

## Qué es

Programa en Python que analiza una nube de puntos `.PTS` (escaneo láser o LiDAR) de una cámara de la esclusa de Cocolí y mide su geometría frente al ancho ideal de **55,000 m**:

- registro del marco local de la cámara;
- separación de las paredes y del sistema de defensas;
- protuberancias de cada pared, clasificadas por confianza;
- secciones transversales;
- luz de barrido (*clearance*) y ancho mínimo enfrentado;
- mapas de desviación, modelos 3D (STL, PLY, OBJ y GLB) y un reporte técnico en HTML y PDF.

Sigue la especificación de `DOCUMENTACION\Prompt.txt`.

La entrega final (01/10/2026) es el modo **barrido completo, solo concreto**. Analiza toda la cámara como un solo bloque y solo la cara de concreto; omite las defensas fija y de la línea de agua y los elementos adosados (guías, escaleras, anclajes, herrajes). Incluye el visor `VISOR_BARRIDO_CONCRETO.html`.

## Autores y fechas

- Practicante: **no se pudo confirmar**. La sesión de Claude Code ya no existe en el equipo; solo quedan sus memorias (`D--cocl-media`).
- Del 30/09 al 01/10/2026. Programa versión 1.3.0 (`chamber/__init__.py`).

## Versión incluida

- Programa **1.3.0**: `analyze_chamber.py` y el paquete `chamber\`.
- Resultados del **01/10/2026**: carpeta `Barrido_Completo`, generada a las 16:30-16:37.
- Ruta original: `D:\coclímedia\`.
- Datos analizados: `cocoli admedina pts.pts` (22,1 GB, 282 142 257 puntos).

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\Barrido_Completo\VISOR_BARRIDO_CONCRETO.html` | Visor autocontenido: pared desarrollada en 2D con estaciones, vista 3D, barrido X–Z y resumen. |
| `ENTREGABLE\Barrido_Completo\00_VALIDACION\` | Sistema de coordenadas, resumen y validación de la nube, densidad, histograma Z y registro. |
| `ENTREGABLE\Barrido_Completo\02_SECCION_BARRIDO_COMPLETO\` | Sección del barrido completo y secciones críticas, con zoom. |
| `ENTREGABLE\Barrido_Completo\03_PROTUBERANCIAS\` | `PROTRUSIONS_MASTER.csv`/`.xlsx`, grupos sueltos y elementos omitidos (defensas). |
| `ENTREGABLE\Barrido_Completo\04_CLEARANCE\` | Barrido por cota y luz de barrido (CSV, XLSX y PNG). |
| `ENTREGABLE\Barrido_Completo\05_MAPAS\` | Mapas de desviación y de protuberancias por pared, vista superior y mosaicos. |
| `ENTREGABLE\Barrido_Completo\06_MODELOS_3D\` | `chamber_3D_viewer.html` (visor sin conexión), `chamber_comparison.glb`, `ideal_chamber_55m.stl`, capturas de validación y `LEEME_MODELOS.txt`. |
| `ENTREGABLE\Barrido_Completo\07_REPORTE\` | `technical_report.pdf`/`.html`, `RESUMEN_GLOBAL.txt`, `QC_CHECKS.txt`, verificación de archivos y registro de la corrida. |
| `FUENTE\analyze_chamber.py`, `FUENTE\chamber\` | Programa: lectura del `.PTS`, registro, paredes, defensas, concreto, protuberancias, secciones, barrido, mapas, mallas, reportes y visores. |
| `FUENTE\requirements.txt` | Dependencias, con notas sobre lo que se reimplementó porque PyPI estaba bloqueado. |
| `DOCUMENTACION\Prompt.txt` | Especificación completa del análisis. |
| `DOCUMENTACION\*.jfif` | Imágenes de referencia del usuario (corte transversal y vista superior). |
| `DOCUMENTACION\RESULTADOS_RECAMARA_modo_5m_con_defensas\` | Validación, *clearance* y reporte técnico de la corrida anterior (modo de secciones cada 5 m con el sistema de defensas). |

## Cómo abrir o usar

- **Ver resultados:**
  - `ENTREGABLE\Barrido_Completo\VISOR_BARRIDO_CONCRETO.html` y `06_MODELOS_3D\chamber_3D_viewer.html` en Edge o Chrome, sin conexión;
  - el reporte en `07_REPORTE\technical_report.pdf`.
- **Volver a ejecutar** (requiere el `.PTS` original):
  ```powershell
  py analyze_chamber.py "<nube>.pts" --barrido-completo --solo-concreto --output .\Barrido_Completo   # entrega final
  py analyze_chamber.py "<nube>.pts" --output .\RESULTADOS_RECAMARA                                  # modo 5 m con defensas
  ```
  Tarda unos 17 a 20 minutos con 282 M de puntos y 64 GB de RAM.

## Manual

No hay manual. La documentación es el reporte técnico (`07_REPORTE\technical_report.pdf`) y `Prompt.txt`.

## Tecnologías y librerías

- Python 3.12.10 con numpy, pandas, pyarrow (lectura del `.PTS` por bloques), matplotlib, opencv-python, plotly (visor 3D HTML), XlsxWriter, openpyxl, PyMuPDF y Pillow.
- Microsoft Edge sin cabeza para generar el PDF y las capturas.
- Sin scipy, scikit-learn, open3d ni trimesh: KDTree, DBSCAN, RANSAC, regresión robusta y los escritores STL, PLY, OBJ y GLB se implementaron con numpy y OpenCV.

## Archivos no incluidos

| Ruta original (bajo `D:\coclímedia\`) | Motivo |
|---|---|
| `cocoli admedina pts.pts` (22,1 GB) | Más de 2 GB. |
| `Barrido_Completo\01_NUBE_PROCESADA\` (18 GB: `.npy` de hasta 2,26 GB, `.ply` y `.npz`) | Nube procesada: archivos de más de 2 GB o intermedios regenerables. |
| `Barrido_Completo\06_MODELOS_3D\chamber_real.stl` (583 MB), `wall_left_real.stl` (366 MB), `wall_right_real.stl` (217 MB), `chamber_comparison.obj` (204 MB), `chamber_comparison.ply` (88 MB), `chamber_relief_EXAGERACION_VISUAL_x5.glb` y `_x10.glb` (89 MB cada uno) | Modelos pesados y regenerables. Se priorizó el GLB comparativo y el visor. Las exageraciones son solo visuales. |
| `RESULTADOS_RECAMARA\` salvo `00_VALIDACION`, `04_CLEARANCE` y `07_REPORTE` (41 GB en total) | Corrida anterior con defensas: su nube procesada, secciones, mapas y modelos. |
| `RESULTADOS_RECAMARA\_explore_tmp\` (22 GB) | Temporales de exploración (*pickles*). Según la memoria, el usuario debe borrarlos. |
| `__pycache__\` | Caché. |

## Archivos solo en la copia local (>100 MB)

Ninguno. El mayor es `chamber_comparison.glb`, con 89 MB.

## Estado y pendientes

- Resultados del barrido de concreto:
  - luz de barrido mínima: **54,758 m** a Z = 24,89 m (reducción de 241,6 mm);
  - ancho mínimo enfrentado: **54,812 m** en la estación 0+114,288;
  - ancho entre superficies base: 54,877 m;
  - protuberancias: 11 689.
- **Por verificar en campo:** los mínimos los definen abultamientos amplios y suaves de la cara (izquierda Y ≈ 71-75 m, derecha Y ≈ 106-120 m). Pueden ser deformación real o un desajuste local del registro entre escaneos.
- La cámara estaba inundada y el nivel del agua cambió durante el levantamiento. No se corrigió el registro en planta, y el desfase vertical entre cadenas (+0,10 a 0,13 m) solo se informa.
- Antes, en el modo operable con defensas, el barrido daba 53,437 m.
