# Replicar o continuar la app Modix con Claude Code

## Contexto mínimo

MODIX 8 es un centro de control para la impresora Modix Big Meter, que lleva una controladora Duet con RepRapFirmware 3. Tiene una **principal** (PyQt5 + pyqtgraph + OpenCV; cámara USB y control) y un **cliente** de solo lectura. Para Internet usa un puente HTTPS propio en Render. Se distribuye con instaladores Inno Setup que llevan su propio Python (`_runtime`), lanzado por un `.exe` pequeño en C# (`launcher.cs`).

## Requisitos del equipo

- Windows 10 u 11 x64, .NET Framework 4.x (lanzador) y un controlador OpenGL compatible con Qt.
- Para desarrollar sin instaladores, Python 3.12 (`py`) con los paquetes de la versión 8:
  - interfaz: PyQt5 5.15.11, pyqtgraph 0.14.0 y PyOpenGL 3.1.10;
  - cálculo, cámara y visión: numpy 2.5.4, opencv-python 5.0.0.93, pygrabber 0.2, comtypes 1.5.0, onnxruntime 1.31.1 y Pillow 13.0.0;
  - red: requests 2.34.2.
- En el equipo FABLAB, `pip` puede fallar por el proxy (TLS). El Python embebido completo está dentro de los instaladores originales (`D:\APPMODIX\modix 8\`).
- C: casi lleno: trabaje en D:.
- Para compilar los instaladores hace falta Inno Setup 6. **No hay** script `.iss` de la versión 8 en el equipo: habría que escribirlo.
- Para probar sin impresora: un Duet simulado. La sesión de noviembre escribió `fake_duet.py` (atiende M24, M25 y M0, `heightmap.csv` y `resurrect.g`), pero estaba en un scratchpad temporal que ya no existe: hay que rehacerlo.

## Pasos para reconstruir, ejecutar y probar

1. Copie `FUENTE\MODIX_8_extraido_de_los_instaladores\` a una carpeta de trabajo en D:.
2. Pruebas:
   ```powershell
   cd <trabajo>\01_PRINCIPAL; py -m unittest discover -s tests -v
   ```
   Las 7 suites usan `unittest` y agregan la carpeta padre al `sys.path`. Algunas abren ventanas Qt/OpenGL (`test_native.py`).
3. Ejecutar sin instalar: `py principal.py` (principal) y `py ..\02_CLIENTE\cliente.py` (cliente).
4. Para compartir por Internet, la principal necesita su credencial (`estacion_privada.json`), que **no está en esta copia**:
   - en la estación original, use el instalador privado;
   - para una estación nueva, despliegue `FUENTE\03_PUENTE_HTTPS\bridge.py` en Render con la variable `MODIX_OWNER_TOKEN` (mínimo 32 caracteres) y cree la configuración de la estación (ver `station_config.py` y `private_config.py`).
   - **Nunca** suba esa credencial a GitHub.
5. Empaquetado como en la v7/v8: copie un Python 3.12 embebido con los paquetes en `_runtime\`, compile `launcher.cs` (`csc /target:winexe launcher.cs`, que da `MODIX_Principal_8.exe`) y haga un instalador Inno Setup que instale en `%LOCALAPPDATA%\Programs`.

## Prompt sugerido

```text
Trabajas en la app MODIX 8 para la impresora Modix Big Meter (Duet/RepRapFirmware 3 por HTTP): principal PyQt5 +
pyqtgraph + OpenCV + onnxruntime y cliente de solo lectura con puente HTTPS en Render. Código en <RUTA>\FUENTE\
MODIX_8_extraido_de_los_instaladores (copiado de PROYECTOS_PRACTICA_INI_2026\02_APLICACIONES_DE_ESCRITORIO_Y_WEB\
03_App_Modix_Big_Meter). Lee README.md, REPLICAR_CON_CLAUDE.md y 01_PRINCIPAL\LEEME_PRIMERO.md y VERIFICACIONES.md.
Reglas: no envíes órdenes a la impresora física sin confirmarlo conmigo; prueba con un Duet simulado; no incluyas ni
muestres estacion_privada.json/.dat ni bridge.json; trabaja en D: (C: lleno); usa `py`, no `python`.
Tarea: <DESCRIBE AQUÍ, por ejemplo: «unir varias cámaras en una vista y borrar el brazo usando las capturas de
captura_brazo\capturas y la posición X/Y/Z del Duet»>.
```

## Decisiones de diseño y lecciones aprendidas

Tomadas de la sesión de Claude Code `D--APPMODIX` (09-12/11/2026) y de los LEEME de la v7/v8.

- **API del Duet.** `rr_connect` (con `X-Session-Key` si la hay), `rr_model` con banderas `d99fn` (datos vivos) y `d99vn` (completo), `rr_reply`, `rr_gcode`, `rr_download` y `rr_upload`. Campos usados: `state.status`, `state.currentTool`, `job.filePosition`, `job.file.fileName/size`, `move.axes[].userPosition`, `heat.heaters`, `tools[]` y sensores de filamento.
- **Línea exacta de un evento.** Se calcula por **bytes**: `job.filePosition` sobre los desplazamientos de cada línea del G-code. Al haber un evento se guardan línea, byte, capa, coordenadas y una copia de `resurrect.g`.
- **Filamento** (pedido del usuario el 11/11).
  - Primer error en una boquilla: reanuda solo (M24).
  - Segundo error seguido en la misma boquilla y la misma impresión: **cancela con M0**, después de guardar la línea para poder retomar con el G-code de reanudación o M916.
  - Solo funciona con la app abierta y conectada.
- **Seguridad del acceso remoto.**
  - El cliente no tiene controles.
  - El enlace es privado y se revoca al cerrar.
  - La credencial de publicación va solo en la principal: `estacion_privada.json`, más una copia DPAPI.
  - En la v8, el instalador de la principal es **privado**.
- **Cámara.** Captura continua del último fotograma, sin cola. La compresión, el modelo y el estado van por canales independientes, para que una descarga lenta no corte el vídeo.
- **IA visual.**
  - MobileViT-XXS ONNX de Hugging Face (Apache-2.0), con la revisión fijada en `models\provenance.json`.
  - Use `id2label` del `config.json`: la tabla del README del autor tiene el orden invertido.
  - Solo avisa, nunca pausa.
- **Unir cámaras y quitar el brazo** (plan del 12/11).
  - No entrenar IA para el brazo: el Duet da su posición.
  - Calibrar las cámaras una vez (homografías con marcadores) y, en cada fotograma, deformar y combinar.
  - Lo que tapa el brazo en una cámara se rellena con otra; si ninguna lo ve, se muestra la última imagen buena, marcada.
- **Errores encontrados.**
  - `QTextDocument.toHtmlEscaped` no existe en PyQt5: use `html.escape`.
  - Pedir `/view.jpg` desde el hilo de la interfaz bloqueaba la app: capture bajo demanda con una señal.
  - Escriba los parches con Write, no con heredoc: el heredoc rompe las comillas.
  - Las pruebas dejaban claves en `QSettings` (`FabLab/ModixMonitor`): límpielas al terminar.
- **Render Free.** Se duerme por inactividad y tiene un límite preventivo de 1 GB de salida al mes. No contrate planes de pago sin permiso.

## Cómo verificar que quedó bien

- Las pruebas de `01_PRINCIPAL\tests` pasan.
- Con el Duet simulado:
  - el visor avanza capa a capa;
  - los eventos registran línea y byte;
  - la falta de filamento hace reanudar y luego cancelar;
  - el cliente recibe estado, modelo y JPEG, y pierde el acceso al cerrar el enlace.
- Revise que la carpeta o el instalador del **cliente** no contengan `estacion_privada.*` ni `bridge.json`.
- La prueba en la impresora real la hace el operador, con su supervisión.
