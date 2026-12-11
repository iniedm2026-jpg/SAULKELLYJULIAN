# Revisión de planos con visión artificial (RevisionPlanos)

## Qué es

Aplicación de escritorio para Windows, con instalador, que apoya la revisión de planos de **Diseño de Máquinas** de la ACP. Lee el plano (Inventor `.idw` sin Inventor, PDF vectorial, PDF escaneado, imagen o DXF), extrae su contenido (cajetín, revisiones, vistas y escalas, cotas con tolerancias, tablas, notas, globos, símbolos y zonas) y aplica la lista de verificación DM, basada en la «Guía para el desarrollo de planos 2025» de la ACP (§2.8, §B y Anexos 32 a 34) y en ASME Y14.5-2018. Entrega **hallazgos** con evidencia, ubicación, fundamento, corrección propuesta, prioridad y certeza, numerados sobre la hoja. No aprueba planos: el revisor confirma o descarta cada hallazgo.

La interfaz tiene dos pantallas, «Analizar planos» y «Hallazgos», más Configuración. El plano «25119 - Yoke Panquiaco 2» es el plano modelo: lo que ese plano hace no se marca como error.

## Autores y fechas

- Practicante: **Julián Fumarola** (según `Presentación viernes\repartición de archivos.txt`: «Revisión de planos - app en esta PC»). Desarrollado con Claude Code.
- Del 12/10/2026 (versión 1.0.0) al 09/12/2026 (versión 2.7.5).

## Versión incluida

- **2.7.5 del 09/12/2026** (`VERSION = "2.7.5"` en `rvp/__init__.py`; instalador `RevisionPlanos_Setup_2.7.5.exe`, 92 900 072 B, 09/12/2026 12:52).
- El encargo mencionaba la 2.7.4, pero en la carpeta existe la 2.7.5, que es posterior. La 2.7.5 agrega el punto **D-07**: toda escala escrita debe tener el formato «1:N»; «1/8», «1/4"=1'» o «FULL SIZE» son hallazgo con su equivalente. Pruebas: `probar_yoke.py` (33) y `probar_ingenieria.py` (24).
- El inventario técnico de `DOCUMENTACION\revision_planos.md` describe la **2.7.4** (03/12/2026). Todo lo que dice sigue valiendo, salvo D-07 y los conteos de esas dos pruebas.
- Ruta original: `D:\Proyectos práctica JFUMAROLA\Planos visión artificial\`.

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\RevisionPlanos_Setup_2.7.5.exe` | Instalador final (Inno Setup). |
| `MANUAL\Manual_de_usuario.pdf` | Manual de usuario de la 2.7.5 (9 páginas, generado el 09/12/2026). |
| `FUENTE\` | Copia de la raíz del proyecto sin compilados ni temporales. Conserva la disposición original para que las pruebas encuentren sus rutas. |
| `FUENTE\rvp\` | Código de la aplicación: paquete Python, recursos, lector `.idw` e interfaz. |
| `FUENTE\pruebas\` | Regresión, verdad transcrita a mano (`verdad\`) y PDF reales (`reales\`). |
| `FUENTE\entrenamiento\` | Código del detector de símbolos (`red.py`, `sinteticos.py`, `muestras.py`, `entrenar.py`, `evaluar.py`, `etiquetas.py`). También `modelos\` (ONNX y `.pt` validados, con los intentos 1 y 2), `control\` (control ciego del juego 5184 con su verdad) y `datos\` (`etiquetas.json` y hojas a 10 px/mm). |
| `FUENTE\Nuevo visor artificial\` | Base de conocimiento del piloto: `CLAUDE.md`, lista DM, criterios, normas (Guía ACP 2025, ASME Y14.5-2018, escalas), estilos `.styxml` de Inventor, casos y resultados. |
| `FUENTE\Planos\` | Juego 5029: `Planos.zip` (31 `.idw`) y `PDF\` (30 PDF reconstruidos). |
| `FUENTE\docs\` | Generadores del manual y del documento «Siguientes pasos», con las capturas. |
| `FUENTE\build.ps1`, `RevisionPlanos.spec`, `instalador\` | Compilación: PyInstaller e Inno Setup. |
| `FUENTE\conversor_idw\` | Conversor `.idw` a PDF por lotes, versión antigua que usa FreeCAD portable. |
| `DOCUMENTACION\revision_planos.md` | Inventario técnico completo de la 2.7.4 (04/12/2026). |
| `DOCUMENTACION\Siguientes_pasos_RevisionPlanos_2.7.0.pdf` | Plan de siguientes pasos (23/11/2026). |
| `DOCUMENTACION\CONSULTA.png` | Captura de la consulta que originó la 2.7.2 (fracciones en la pestaña Cotas). |
| `DOCUMENTACION\Explicación técnica - librerías y cómo se hizo.txt` | Explicación no técnica para la presentación del 09/12/2026. Cubre esta y otras apps. |

## Cómo abrir o usar

1. Ejecutar `ENTREGABLE\RevisionPlanos_Setup_2.7.5.exe`. Requiere Windows 10 u 11 de 64 bits. No pide administrador ni Python.
   - En el equipo FABLAB está instalada en `D:\Programas\Revision de Planos` (`/DIR=`) y guarda sus datos en `D:\Datos\Revision de Planos`, según `%LOCALAPPDATA%\RevisionPlanos\configuracion.json`.
2. En «Analizar planos», agregar archivos o una carpeta y analizar.
3. En «Hallazgos», revisar la lista (por omisión «Solo hallazgos (errores)»), validar cada uno y exportar el reporte en PDF, Excel o Markdown.
4. Línea de comandos: `RevisionPlanos.exe --analizar <archivo|carpeta> --salida <carpeta> [--lista "históricos"] [--juego]`. Ojo: guarda en la base del usuario.

## Manual

`MANUAL\Manual_de_usuario.pdf`. Se regenera con `FUENTE\docs\generar_manual.py`, que es el paso 5 de `build.ps1`.

## Tecnologías y librerías

- Python 3.12, PySide6 6.11 (Qt) y PyMuPDF 1.27.
- OpenCV 4.13 (visión y ejecución de la red ONNX) y NumPy 1.26.
- OCR de Windows (`Windows.Media.Ocr`, llamado desde PowerShell).
- InventorLoader vendorizado (GPL-2.0) y olefile para leer `.idw`.
- fontTools (fuente GD&T), diccionarios Hunspell, SQLite, openpyxl y Pillow.
- Detector de símbolos propio: 0,86 M de parámetros, entrenado con PyTorch con CUDA y exportado a ONNX con entrada fija de 1536 × 1536.
- Empaquetado con PyInstaller 6.22 e Inno Setup 6.

## Archivos no incluidos

Ninguno de estos es un secreto. El código no tiene claves: la revisión con IA, que está inactiva, toma la clave de la configuración del usuario.

| Ruta original (bajo `D:\Proyectos práctica JFUMAROLA\Planos visión artificial\`) | Motivo |
|---|---|
| `salida\RevisionPlanos_Setup_1.0.0.exe` … `_2.7.4.exe` (15 instaladores, unos 90 MB cada uno) | Versiones anteriores. |
| `respaldo_v1.0.0_2026-10-29.zip`, `respaldo_v2.3.1_2026-11-04.zip` | Respaldos de versiones anteriores. |
| `dist\` (318 MB) y `build\` (32 MB) | Compilados intermedios de PyInstaller; se regeneran con `build.ps1`. |
| `entrenamiento\.venv\` | Entorno virtual de PyTorch con CUDA (regla: no copiar `.venv`). |
| `entrenamiento\tmp\` (16 GB) | Temporales de trabajo, mediciones y copias. |
| `entrenamiento\datos\cache_npy\` (622 MB) | Caché de entrenamiento; se regenera desde `etiquetas.json` y `hojas\`. |
| `entrenamiento\copias\` (26 MB) | Copias de trabajo aisladas de rondas anteriores; tienen enlaces a carpetas reales. |
| `Nuevo visor artificial\99_archivo_original\` (61 MB) | Duplicados: `Planos_5029_idw_recibido_2026-10-23.zip` tiene el mismo MD5 que `Planos\Planos.zip`, y `OneDrive_1_10-13-2026.zip` trae los `.styxml` y la norma ASME que ya están en `03_` y `04_`. |
| `__pycache__\`, `*.pyc` | Cachés. |
| `D:\Datos\Revision de Planos\` (base SQLite con los análisis del usuario y sus respaldos) | Datos de uso del usuario, no forman parte del proyecto. |

## Archivos solo en la copia local (>100 MB)

Ninguno. El instalador ocupa 89 MB.

## Estado y pendientes

- La 2.7.5 está compilada. La memoria del proyecto dice que el usuario tenía instalada la 2.7.4; no se confirmó si instaló la 2.7.5.
- Pendiente del revisor senior: decidir los conflictos C-01 a C-07 (`Nuevo visor artificial\00_control\CONFIGURACION.md` §5) y completar la base de verdad del juego 5029. Hasta ahora ninguna validación de la base viene del senior.
- Límites conocidos:
  - El detector de soldaduras tiene sensibilidad 0,45.
  - La lectura solo está medida con 18 PDF de desarrollo y 4 hojas de control.
  - En `instalador\version_info.txt` la tupla `filevers` sigue en `(2, 7, 2, 0)`, aunque las cadenas dicen 2.7.5.
- Más detalle en `FUENTE\README.md` («Limitaciones conocidas») y en `DOCUMENTACION\revision_planos.md`.
