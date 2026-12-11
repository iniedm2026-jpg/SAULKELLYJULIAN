# App Modix: monitor y control de la Modix Big Meter (MODIX 8)

## Qué es

Programa para Windows que se conecta a la impresora 3D de gran formato **Modix Big Meter** (controladora Duet con RepRapFirmware 3, por su API HTTP) para vigilar y controlar la impresión. Tiene dos partes:

- **Principal**, en la PC de la impresora y su cámara USB. Hace todo esto:
  - visor 3D del G-code por capas: en vivo, completo o manual, con un color por capa;
  - mapa de la cama (heightmap) con deformación visual;
  - posición de la boquilla, herramienta activa, temperaturas, tiempos y eventos con la línea exacta del G-code;
  - archivos de reanudación;
  - control de máquina (ejes, home, temperaturas, velocidad, flujo, ventilador, parada de emergencia, consola) y luces por macros;
  - preparación STL/OBJ/3MF y laminado con PrusaSlicer o CuraEngine;
  - M591 dinámico del sensor de filamento;
  - en la versión 8, alertas y un clasificador visual ONNX local (normal o posible fallo).
- **Cliente**, en otra PC. Solo mira estado, cámara y modelo, por la red local o por Internet. La conexión pasa por un puente HTTPS propio desplegado en Render (plan gratuito), con un enlace privado que se revoca al cerrar el acceso.

## Autores y fechas

- Practicante: **Julián Fumarola**, según la presentación del 09/12/2026 («Espacios reservados: Modix (Julián)»).
- El puente está desplegado como `modix-puente-saul.onrender.com` y su código está en el GitHub `SafePilot/modix-puente`. Eso sugiere que se usaron cuentas de **Saúl Barría**; no se pudo confirmar.
- Fechas:
  - del 09 al 11/11/2026: una sesión de Claude Code amplió `Modix app.py` (ver `ANTECEDENTES\`);
  - del 11 al 12/11/2026: versiones 7 y 8;
  - 12/11/2026: se analizó la 8 y se preparó la herramienta de captura de varias cámaras.
- No se pudo confirmar con qué herramienta se construyeron las versiones 4 a 8. No hay transcripción de esas sesiones en el equipo.

## Versión incluida

- **MODIX 8 del 12/11/2026.** Instaladores `MODIX_Principal_8_Instalador.exe` (125 546 483 B) y `MODIX_Cliente_8_Instalador.exe` (65 942 219 B), compilados el 12/11/2026 a las 09:39.
- Ruta original: `D:\APPMODIX\modix 8\`.
- La versión 8 se entregó **solo como instaladores**, sin carpeta de código. Su código Python está dentro de los instaladores (Inno Setup).
  - Para esta copia se **extrajeron los archivos de la aplicación** con un lector de solo lectura del formato Inno Setup: el mismo método que usó la sesión de Claude Code del 12/11.
  - No se extrajeron el entorno `_runtime` ni las licencias de los paquetes, y **se excluyeron los archivos secretos**.
  - Los 37 `.py` extraídos se comprobaron con `ast.parse`, sin errores.

## Estructura de la carpeta

| Ruta | Contenido |
|---|---|
| `ENTREGABLE\MODIX_Cliente_8_Instalador.exe` | Instalador del **cliente** de supervisión. Se puede compartir. |
| `FUENTE\MODIX_8_extraido_de_los_instaladores\01_PRINCIPAL\` | Código de la principal 8: `principal.py`, `native_monitor.py`, `modix_core.py`, `server.py`, `machine_controls.py`, `dynamic_filament.py`, `vision_monitor.py`, `studio_*.py`, `web\`, `tests\` (7 suites), `models\` (clasificador ONNX MobileViT-XXS, Apache-2.0), `launcher.cs`, `LEEME_PRIMERO.md` y `VERIFICACIONES.md`. |
| `FUENTE\MODIX_8_extraido_de_los_instaladores\02_CLIENTE\` | Código del cliente 8: `cliente.py`, `receiver.py`, `connection.py` y otros. |
| `FUENTE\03_PUENTE_HTTPS\bridge.py` | Servidor del puente HTTPS desplegado en Render. Lee el token del dueño de la variable de entorno `MODIX_OWNER_TOKEN`; no trae claves. Viene de la carpeta de la versión 7: no se encontró una versión 8 del puente fuera de Render. |
| `FUENTE\captura_brazo\` | `CAPTURAR.bat` y `capturar_camaras.py`, del 12/11/2026. Herramienta para capturar varias cámaras con la posición X/Y/Z del Duet; es el insumo de la función pendiente «unir cámaras y borrar el brazo». |
| `ANTECEDENTES\Modix app (original).py` | App original de un solo archivo (PyQt5), entregada por el usuario. |
| `ANTECEDENTES\Modix app.py` | La misma app ampliada en la sesión de Claude Code del 09 al 11/11: eventos con la línea exacta, coordenadas y boquilla, heightmap, acceso remoto, vista en vivo por capa, reanudación automática por falta de filamento y cancelación en el segundo error. |
| `DOCUMENTACION\capturas_demo_v7\` | Capturas DEMO de la versión 7, con datos simulados. No hay capturas de la 8. |
| `DOCUMENTACION\Explicación técnica - librerías y cómo se hizo.txt` | Explicación para la presentación (sección 4: Modix). |

## Cómo abrir o usar

- **Cliente:** ejecutar `ENTREGABLE\MODIX_Cliente_8_Instalador.exe` en la PC de supervisión. Instala en el perfil de Windows sin pedir administrador y con Python incluido. Luego pegar el enlace que genera la principal y pulsar «Conectar».
- **Principal:** su instalador **no está en esta copia** porque contiene la credencial privada del puente (ver «Archivos no incluidos»). Para instalarla, usar el original en `D:\APPMODIX\modix 8\MODIX_Principal_8_Instalador.exe`, que es privado y no se comparte.
- Pasos de uso:
  1. Conectar el Duet con su IP.
  2. Activar la cámara USB (perfil «Fluida»).
  3. Ir a «Segunda PC → Internet → Compartir por Internet»: el enlace se copia solo.
  4. Pegarlo en el cliente.
- El detalle está en `FUENTE\MODIX_8_extraido_de_los_instaladores\01_PRINCIPAL\LEEME_PRIMERO.md`.

## Manual

No hay manual de usuario de la app. La guía de uso está en `LEEME_PRIMERO.md` (dentro de `FUENTE\...\01_PRINCIPAL\` y `02_CLIENTE\`). El «Manual Modix BIG-Meter V4» que existe en el equipo es de la impresora, no de esta app, y pertenece a otra categoría.

## Tecnologías y librerías

- Python 3.12 embebido (`_runtime`).
- Interfaz: PyQt5 5.15.11 y pyqtgraph 0.14.0 con PyOpenGL 3.1.10 (visor 3D).
- Cálculo, cámara y visión: numpy 2.5.4, opencv-python 5.0.0.93, pygrabber 0.2 y comtypes 1.5.0 (cámaras por nombre), onnxruntime 1.31.1 (clasificador visual) y Pillow 13.0.0.
- Red: requests 2.34.2 y `http.server` (servidor web local).
- Lanzador en C# (`launcher.cs`), instalador Inno Setup y puente HTTPS en Python desplegado en Render (plan Free).
- Externos: PrusaSlicer y CuraEngine (laminado) y la API HTTP de RepRapFirmware 3 (Duet).

## Archivos no incluidos

| Ruta original | Motivo |
|---|---|
| `D:\APPMODIX\modix 8\MODIX_Principal_8_Instalador.exe` (125 MB) | **Secreto:** el instalador incluye `estacion_privada.json` y `estacion_privada.dat`, la credencial para publicar en el puente. Su propio `LEEME_PRIMERO.md` dice que la principal es privada. |
| `estacion_privada.json` y `estacion_privada.dat` de la principal 8 | **Secreto.** No se extrajeron. Siguen dentro del instalador original. |
| `D:\APPMODIX\MODIX_7_COMPLETO_WINDOWS\` (551 MB) | Versión anterior (7). Además contiene `01_PRINCIPAL\estacion_privada.json` y `.dat` (**secreto**). |
| `D:\APPMODIX\MODIX_APP_SEGUMIENTO.zip` (210 MB) | Empaquetado de la versión 7. Incluye los mismos archivos secretos. |
| `_runtime\` de las versiones 7 y 8 | Entorno Python embebido; va dentro de los instaladores. |
| `bridge.json` (datos locales) y `%LOCALAPPDATA%\MODIX_6`, `%LOCALAPPDATA%\MODIX_6_Cliente` | Secreto y datos locales de cada estación. No se copiaron. |
| `D:\APPMODIX\registros\` | Vacía. |

`private_config.py` sí se incluye: solo tiene el código DPAPI, sin claves.

## Archivos solo en la copia local (>100 MB)

Ninguno. El instalador del cliente ocupa 63 MB.

## Estado y pendientes

- La versión 8 se probó con datos simulados: 59 pruebas automatizadas y 12 comprobaciones nativas (`VERIFICACIONES.md`). **No se accionó la impresora física.** Quedan por comprobar en la máquina real:
  - cámara, FPS y red;
  - medidas de la placa y boquillas;
  - macros de luces;
  - M591.
- La IA visual solo avisa (umbral 0,85 y 4 s de persistencia). No pausa la impresión y su utilidad no está validada con piezas reales.
- **Pendiente desde el 12/11/2026:** unir varias cámaras en una sola vista y borrar el brazo de la impresora. Se preparó `FUENTE\captura_brazo\`; falta que el usuario tome las capturas:
  - fondo: 3 a 5;
  - posiciones: 50 a 75;
  - marcadores: 12 a 15;
  - impresión: 300 a 450.

  También faltan el número y el modelo de cámaras y una foto de su montaje.
- El puente depende del plan gratuito de Render: puede dormirse y tiene un límite preventivo de 1 GB de salida al mes.
