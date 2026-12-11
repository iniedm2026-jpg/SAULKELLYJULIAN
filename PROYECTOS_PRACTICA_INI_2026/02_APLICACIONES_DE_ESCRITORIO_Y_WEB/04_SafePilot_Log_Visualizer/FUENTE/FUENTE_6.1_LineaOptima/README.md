# SafePilot 6.0 — fuente editable

Entrega Windows x64 del 20 de octubre de 2026. Se recuperó la base editable
Completo 5 disponible localmente, se contrastó con la distribución d00843962689
y se integraron las correcciones de esta entrega. No es una descompilación
literal de ese EXE. Todo el código que se compila aquí está incluido.

Requiere Python 3.12 x64. En un entorno virtual instala las versiones de
requirements.lock.txt. Ejecuta `python main.py` para la aplicación.
Compila desde esta carpeta con `python -m PyInstaller --noconfirm build.spec`.
El resultado está en `dist/SafePilot_Log_Visualizer/` y requiere toda la carpeta.

Componentes: análisis en proceso independiente; filas compactas mutables e
índices MessagePack/SQLite; cachés visuales por revisión; tablas paginadas;
reproducción monótona e interpolada; orientación por origen y metadatos de archivo;
mapa MBTiles raster con LRU/atlas; interfaz adaptable y exportación CSV/MP4.
La extensión Rust de la distribución anterior no se necesita para esta entrega.

Pruebas: `python tests/test_robustez.py`, `python tests/test_fast5.py`,
`python tests/test_replay5.py`, `python tests/test_concordance5.py`,
`python tests/test_video5.py`, `python -m mapview.pruebas_orientacion`,
`python -m mapview.pruebas_suavizado`, `python pruebas_aceptacion.py`.
`python tests/paridad_compacta.py ARCHIVO.log` compara cada campo del parseo
normal con el compacto. `--autoprueba peticion.json` prueba el ejecutable y
produce estadísticas y capturas; esquema de ejemplo en tests/peticion_ejemplo.json.

La cartografía no es fotografía satelital; conserva sus avisos y fuentes al
redistribuir. La distribución completa incorpora fuentes y licencias del mapa.
Las bibliotecas y FFmpeg conservan sus licencias originales, incluidas junto
a la aplicación. Los datos reales del usuario no se incluyen en este proyecto.
