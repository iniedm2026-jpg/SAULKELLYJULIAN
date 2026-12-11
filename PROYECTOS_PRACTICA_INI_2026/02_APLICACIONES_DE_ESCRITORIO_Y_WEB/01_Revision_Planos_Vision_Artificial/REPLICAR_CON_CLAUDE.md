# Replicar o continuar RevisionPlanos con Claude Code

## Contexto mínimo

RevisionPlanos es una app de escritorio local: un `.exe` con instalador hecho con PySide6, OpenCV y el OCR de Windows. Revisa planos de Diseño de Máquinas de la ACP contra la Guía ACP 2025 y ASME Y14.5-2018, y lista **hallazgos que sean errores reales**: cotas, tolerancias, ortografía, firmas y datos faltantes, notas faltantes. No usa Power Platform ni servicios externos. La versión vigente es la 2.7.5 (09/12/2026).

## Requisitos del equipo

- Windows 10 u 11 de 64 bits. Python 3.12 llamado con `py -3.12`; `python` es el alias de la Microsoft Store.
- Paquetes de `FUENTE\requirements.txt`: PySide6-Essentials 6.11.2, PyMuPDF 1.27.2.3, opencv-python 4.13.0.92, numpy 1.26.4, openpyxl 3.1.5, pillow 12.3.0, requests 2.32.4 y pyinstaller 6.22.3. Además: olefile y fontTools.
- Inno Setup 6. En el equipo FABLAB está en `%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe`.
- Solo para reentrenar el detector:
  - un venv con torch 2.14.1+cu130 (`--system-site-packages`) en `entrenamiento\.venv`, que no se copió;
  - GPU Quadro RTX 4000 de 8 GB.
- Limitaciones del equipo FABLAB:
  - **C: está casi lleno.** Trabaje en D:. Apunte `TEMP`, `TMP` y `PYINSTALLER_CONFIG_DIR` a una carpeta de D: antes de compilar o instalar.
  - **El archivo de paginación está en C: y no crece.** En Windows, `multiprocessing` con `spawn` reimporta el script, así que no importe torch en los procesos que generan datos.
  - **La salida a PyPI depende de la red.** Por TLS o el proxy, a veces falla. Compruébelo antes de asumir que `pip` funciona.

## Pasos para reconstruir, ejecutar y probar

1. Copie `FUENTE\` a una carpeta de trabajo en D:, por ejemplo `D:\RevisionPlanos`. Esa carpeta hace de raíz del proyecto: ahí deben estar `Planos\` y `Nuevo visor artificial\`, porque las pruebas los buscan con esos nombres.
2. Ejecutar desde el código: `py -3.12 RevisionPlanos.py`.
3. Pruebas, desde la raíz:
   ```powershell
   $env:TEMP="D:\RevisionPlanos\entrenamiento\tmp"; $env:TMP=$env:TEMP; New-Item -ItemType Directory -Force $env:TEMP | Out-Null
   py -3.12 pruebas\regresion.py --rapido      # resumen PASA/FALLA; sin --rapido tarda unos 15 min
   py -3.12 pruebas\probar_yoke.py             # plano modelo Panquiaco (33 comprobaciones en 2.7.5)
   py -3.12 pruebas\probar_ingenieria.py       # ISO 286 y espesores (24)
   py -3.12 pruebas\probar_reales.py --verdad entrenamiento\control\verdad   # control ciego 5184
   ```
4. Compilar el instalador:
   ```powershell
   $env:PYINSTALLER_CONFIG_DIR="D:\RevisionPlanos\entrenamiento\tmp\pyi"
   powershell -ExecutionPolicy Bypass -File build.ps1
   ```
   Corre las pruebas, genera el manual, ejecuta PyInstaller e Inno Setup, y deja `salida\RevisionPlanos_Setup_<versión>.exe`. Antes de compilar, suba la versión en `rvp\__init__.py`, `instalador\RevisionPlanos.iss` e `instalador\version_info.txt`, incluida la tupla `filevers`.
5. Instalar en el equipo FABLAB:
   ```text
   RevisionPlanos_Setup_X.exe /VERYSILENT /CURRENTUSER /DIR="D:\Programas\Revision de Planos" /TASKS="escritorio"
   ```
   Hágalo con `TEMP` en D:. Los datos siguen en `D:\Datos\Revision de Planos` gracias a `%LOCALAPPDATA%\RevisionPlanos\configuracion.json`.
6. Reentrenar el detector (opcional): siga `entrenamiento\LEEME.md`. El orden es `etiquetas.py` → `sinteticos.py`/`muestras.py` → `entrenar.py` → `evaluar.py`. El modelo de la app es `rvp\recursos\detector\simbolos.onnx`, con su `clases.json`.

## Prompt sugerido

```text
Trabajas en la app de escritorio «Revisión de Planos por Visión Artificial» (RevisionPlanos 2.7.5), Python 3.12 +
PySide6 + PyMuPDF + OpenCV + OCR de Windows, empaquetada con PyInstaller e Inno Setup (build.ps1). La raíz del proyecto
es <RUTA>\FUENTE (copiada de PROYECTOS_PRACTICA_INI_2026\02_APLICACIONES_DE_ESCRITORIO_Y_WEB\01_Revision_Planos_Vision_Artificial).
Lee primero README.md y REPLICAR_CON_CLAUDE.md de esa carpeta, FUENTE\README.md y DOCUMENTACION\revision_planos.md.
Reglas: trabaja en D: (C: está lleno; TEMP, TMP y PYINSTALLER_CONFIG_DIR en D:), usa `py -3.12`, no agregues pantallas
(solo «Analizar planos» y «Hallazgos»), los hallazgos deben ser errores reales y el plano «25119 - Yoke Panquiaco 2»
es el modelo (lo que hace no es error; pulgadas aceptadas; no opinar de materiales en notas). Mide cada cambio con
pruebas\regresion.py y con el control ciego (entrenamiento\control), que no se usa para ajustar.
Tarea: <DESCRIBE AQUÍ EL CAMBIO>. Al terminar, sube la versión, compila con build.ps1 y dime la ruta del instalador.
```

## Decisiones de diseño y lecciones aprendidas

Tomadas de las memorias del proyecto y del README.

- **Alcance.**
  - Solo Diseño de Máquinas, con la lista DM como datos (`rvp\lista_dm.py`, migraciones en `MIGRACIONES`).
  - Perfiles «Guía ACP 2025» y «Planos históricos». La lista general de la v1 está inactiva.
- **Interfaz mínima.** El usuario pidió (11/11) solo «Analizar planos» y «Hallazgos». Pregunte antes de agregar pantallas; los datos de detalle van al reporte.
- **Solo errores.**
  - `rvp\referencia.py` define el plano modelo y `PRACTICAS_MODELO` (lo que el modelo hace queda en «No aplica»).
  - Antes de crear una regla, pregunte si señala un error o solo una preferencia.
- **Medición honesta.**
  - Mida cada mejora con la verdad transcrita a mano (`pruebas\verdad`) y con el control ciego 5184 (`entrenamiento\control`), que no se usa para ajustar.
  - En la 2.4 una ronda «subió» los números porque se ajustó a los PDF de desarrollo y no generalizaba.
- **PDF.**
  - Use `get_texttrace()` y no `get_text("dict")`: este junta textos vecinos y pierde número, fecha y nombres.
  - AutoCAD escribe cifras, «±» y «°» como U+FFFD. Se decodifican con `fuentes.ORDEN_MAC` (glifo = ASCII − 29).
- **OCR de Windows.**
  - No lee caracteres aislados ni recortes chicos: lea filas de recortes juntos.
  - Pierde p, q, g y j cuando tocan líneas: quite las líneas y amplíe ×2.
  - Lee el «4» de ISOCPEUR como «1+». `MaxImageDimension` es 10000.
- **OpenCV DNN.**
  - No acepta ONNX con ejes dinámicos y `Resize`: exporte con entrada fija.
  - `cv2.imread` y `readNetFromONNX` fallan con rutas con acentos: lea los bytes con `np.fromfile`.
- **Lector `.idw`.** Ingeniería inversa sobre InventorLoader. Las cotas fuera del papel tienen coordenadas negativas: no las recorte a [0,1].
- **Antes de declarar que un formato propietario no se puede leer,** intente decodificarlo localmente («fuerza bruta»).
- **Al diagnosticar «la app no muestra X»,** mire primero `lista_id` y la versión del análisis en la base. La CLI `--analizar` escribe en la base del usuario: borre después el análisis de prueba.
- **Capturas sin pantalla.** Use `QT_QPA_PLATFORM=offscreen` y `QT_QPA_FONTDIR=%WINDIR%\Fonts`; sin las fuentes, los dígitos salen como cuadritos.
- **Parches.** Con heredoc de bash se alteraban las barras invertidas. Use Write/Edit o un `.py` escrito con Write.
- **Uso.** El usuario cortó un Workflow con muchos agentes por el consumo. Haga el trabajo directamente y pregunte antes de orquestar flotas.

## Cómo verificar que quedó bien

- `pruebas\regresion.py` termina sin FALLA, y `probar_yoke.py` y `probar_ingenieria.py` pasan todas sus comprobaciones.
- El control ciego no empeora frente a la versión anterior (`probar_reales.py --verdad entrenamiento\control\verdad`).
- `build.ps1` deja el instalador nuevo en `salida\`.
- Al instalar, la ventana muestra «Versión X» en el pie, y el Panquiaco sigue dando solo errores (12 en la 2.7.4).
