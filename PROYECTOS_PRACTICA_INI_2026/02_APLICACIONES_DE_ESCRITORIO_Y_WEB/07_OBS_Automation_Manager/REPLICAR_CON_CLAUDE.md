# Replicar o continuar con Claude: OBS Automation Manager

## Contexto mínimo
OBS Automation Manager es una aplicación de escritorio en Python 3.12 + PyQt6 que controla OBS Studio por WebSocket (puerto 4455, librería `obsws-python`) para la televisión digital de la División de Ingeniería. Maneja una biblioteca de escenas (imagen, video, web), canales multisalida por UDP con el complemento Source Record, un calendario de cumpleaños, contadores y el **Autopilot v2** (script Lua dentro de OBS). Guarda sus datos en SQLite y la contraseña de OBS en un `.env` local. La versión de esta carpeta es la **2.2.3** (12/11/2026). El repositorio vivo es `ioseluiz/obs_manager` en GitHub; Kelly Reyes contribuyó con commits y con la guía de usuario.

## Requisitos del equipo
- Windows 10 con **OBS Studio 28 o posterior** (WebSocket incluido). En la ACP, la instalación se pide por Canal Desk.
- Python 3.12 y las dependencias de `requirements-dev.txt` (PyQt6, obsws-python, python-dotenv, Pillow, PyInstaller, lupa).
  - En el PC de la práctica **pip está bloqueado** por el proxy. Trabaje en un equipo con pip o con las librerías ya instaladas.
  - No desactive la verificación SSL.
- Para compilar: PyInstaller e **Inno Setup 6** (`ISCC.exe`). El instalador oficial lo genera GitHub Actions al crear una etiqueta `vX.Y.Z`.
- El disco C: está casi lleno: trabaje en `D:\ClaudeTemp\obs_manager`.

## Pasos para reconstruir, ejecutar y probar
1. Copie `FUENTE\obs_manager` a `D:\ClaudeTemp\obs_manager`, o mejor, clone el repositorio de GitHub para tener el historial.
2. Prepare el entorno y ejecute:
   ```powershell
   cd D:\ClaudeTemp\obs_manager
   py -3.12 -m venv venv
   venv\Scripts\activate
   pip install -r requirements-dev.txt
   python scripts\bundle_source_record.py
   python main.py
   ```
3. Ejecute las pruebas sin OBS, con interfaz sin ventana:
   ```powershell
   $env:QT_QPA_PLATFORM = "offscreen"
   python scripts\test_canal_model.py
   python scripts\test_autopilot_hot_reload.py
   ```
   La lista completa que corre antes de cada publicación está en `.github/workflows/release.yml`.
4. Compile en local con `build.bat` (PyInstaller, modo carpeta) y luego
   `ISCC.exe /DMyAppVersion=X.Y.Z /DMyAppVersionNumeric=X.Y.Z installer.iss`. El instalador queda en `Output\`.

## Prompt sugerido
```text
Lee README.md y REPLICAR_CON_CLAUDE.md de 02_APLICACIONES_DE_ESCRITORIO_Y_WEB\07_OBS_Automation_Manager y el
README.md y CHANGELOG.md de FUENTE\obs_manager. Es OBS Automation Manager 2.2.3 (Python 3.12 + PyQt6 + obsws-python),
la app que controla OBS Studio para la TV digital de INI (ver también 07_REDES_Y_HARDWARE\03_Red_IPTV_Multicast_INI).
Trabaja en una copia en D:\ClaudeTemp\obs_manager, no toques el repositorio. No leas ni muestres el .env.
Respeta el estilo del código (MVC: controllers/core/models/views, tema en views/theme) y agrega una prueba en
scripts\test_*.py por cada cambio. Responde en español.
Cambio que necesito: <describa el cambio>
Al terminar dime qué archivos cambiaste, qué pruebas corriste y qué no pudiste probar sin OBS.
```

## Decisiones de diseño y lecciones aprendidas
Según el `CHANGELOG.md` y el `README.md` del código:
- **Canales en lugar de un rotador global** (v2): cada canal es una rotación con su propio filtro Source Record y su URL UDP. Las secuencias de la Biblioteca se reutilizan entre canales sin duplicarse.
- **Autopilot v2 en Lua**: la rotación vive dentro de OBS para no depender de que la aplicación esté abierta. Desde la 2.2.3 el script detecta su nueva versión y se recarga solo. Si la nueva no compila, conserva la anterior.
- **Edición sin perder la sesión**: los cambios a una escena web se aplican al navegador vivo de OBS sin recrearlo, para no perder el inicio de sesión de Power BI.
- **Multicast**: en VLC se usa `udp://@IP:PUERTO`; la `@` es obligatoria. El cortafuegos corporativo suele bloquear UDP entrante a VLC sin avisar.
- **Secretos**: la contraseña de OBS va en `.env`, que está en el `.gitignore`. Los registros ocultan contraseñas y tokens desde la 2.1.0.
- El `.gitignore` excluye las copias de conflicto de OneDrive (`*-O-*-NINCZL.*`). Si el proyecto está en OneDrive, revise que no se cuelen duplicados.

## Cómo verificar que quedó bien
- `python main.py` abre la ventana con el menú lateral (Inicio, Calendario de cumpleaños, Biblioteca de escenas, Contadores, Producción, Logs).
- Con OBS abierto y WebSocket activo, el indicador pasa a «Conectado» y la tarjeta de OBS muestra la versión de OBS y la de la aplicación.
- Un canal de prueba en Producción, con «Transmitir», se ve en VLC con `udp://@IP:PUERTO`.
- Las pruebas de `scripts\test_*.py` terminan sin fallos.
