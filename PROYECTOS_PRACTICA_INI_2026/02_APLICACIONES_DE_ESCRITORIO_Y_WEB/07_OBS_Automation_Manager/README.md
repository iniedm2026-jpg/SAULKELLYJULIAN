# OBS Automation Manager (código fuente 2.2.3)

## Qué es
Aplicación de escritorio para Windows (Python + PyQt6) que controla **OBS Studio** por WebSocket para la televisión digital interna de la División de Ingeniería. Rota imágenes, videos y tableros en vivo (por ejemplo, de Power BI) en las pantallas de la división, con programación por días y horas y varios canales de salida por UDP. Aquí está su **código fuente en la versión 2.2.3** (12/11/2026).

Qué hace, según su `README.md` original y la guía de usuario:
- **Inicio**: indicadores (canales activos, escenas programadas, tableros, conexión), estado de OBS Studio y vista previa en vivo de cada canal.
- **Biblioteca de escenas**: imágenes, videos y páginas web con sesión persistente (sirve para tableros de Power BI que piden iniciar sesión). Cada escena tiene duración, zoom y desplazamiento que se ajustan en vivo, y días y horas en que se muestra.
- **Producción**: canales multisalida. Cada canal emite su propia rotación por UDP (unicast o multicast) con el complemento Source Record de OBS.
- **Calendario de cumpleaños** y **Contadores** (cuentas regresivas que actualizan textos en OBS).
- **Autopilot v2**: un script Lua que corre dentro de OBS y mantiene la rotación aunque la aplicación esté cerrada. Desde la 2.2.3 se recarga solo cuando la aplicación lo actualiza.
- Calibración de capacidad (cuántos canales aguanta el equipo), exportar e importar la configuración en JSON, reconexión automática y registros que ocultan contraseñas y tokens.

Es la pieza central de la red IPTV de INI. La arquitectura, las direcciones de los canales y la guía de usuario están en el proyecto [`07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI`](../../07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI/README.md).

Pantalla de Inicio real de la versión 2.2.3 (imagen de la guía de usuario):

![Inicio de OBS Automation Manager 2.2.3](DOCUMENTACION/capturas_guia/manager_2.2.3_inicio.png)

Maquetas de diseño de la interfaz que trae el código en `assets/screens/`. Su `CHANGELOG.md` (versión 2.0.0) las describe como «4 mockups entregados por el equipo de diseño»: **no son capturas de la aplicación**, y la versión final difiere en algunos detalles.

| Inicio | Producción |
|---|---|
| ![Maqueta de Inicio](FUENTE/obs_manager/assets/screens/inicio.png) | ![Maqueta de Producción](FUENTE/obs_manager/assets/screens/produccion.png) |
| **Biblioteca de escenas** | **Contadores** |
| ![Maqueta de Biblioteca de escenas](FUENTE/obs_manager/assets/screens/biblioteca_escenas.png) | ![Maqueta de Contadores](FUENTE/obs_manager/assets/screens/contadores.png) |

## Autores y fechas
- **Kelly Reyes**, según la presentación de la práctica (diapositivas 21 y 22) y la repartición de archivos: «Proyecto obs», «Instalación en INO» y «Documentación, manual de usuario de obs», todo en la carpeta de Kelly.
- El historial de git del código muestra que es un trabajo compartido:
  - el repositorio es `ioseluiz/obs_manager`, en GitHub;
  - tiene 157 commits entre el 11/05/2026 y el 12/11/2026;
  - 148 commits son de la cuenta `ioseluiz`, dueña del repositorio;
  - 9 commits son de **Kelly Reyes**, entre el 30/10 y el 07/11/2026:
    - imagen del Canal y datos de la conexión con OBS en vivo;
    - pantalla de Inicio completa y diseño que se adapta al tamaño de la pantalla (ventana de 1366 × 768 por defecto);
    - acciones de Producción, versión visible en la aplicación y encabezados del calendario;
    - iconos de las acciones;
    - estado de OBS, vista previa de escenas, imágenes en vivo de los canales en Inicio y reparaciones de arranque;
    - la versión 2.1.0 (07/11/2026), que reúne esas mejoras.
- La guía de usuario v2.2.3 dice «Trabajo en equipo por la División INI. Presentado por: Kelly Reyes». Según los metadatos del `.docx`, Kelly Reyes la creó el 26/11/2026 y se modificó por última vez el 07/12/2026.
- La copia del código llegó a este PC el 09/12/2026 para la presentación.
- No hay sesiones de Claude Code de este PC sobre el código. La sesión del 04/09/2026 en `Downloads\kelly` trató el plan de 3 canales (ver el proyecto IPTV).

## Versión incluida
- `FUENTE/obs_manager/`: el código de la etiqueta **v2.2.3** más 3 commits posteriores, solo de documentación del README (último commit `ff836ab` del 12/11/2026, 14:44; `git describe` = `v2.2.3-3-gff836ab`). La copia de trabajo no tenía cambios sin confirmar.
  - Ruta original: `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\OBS manager\obs_manager\`, copiada el 14/12/2026.
  - Son 179 archivos (13 MB).
  - Se respetó su `.gitignore`: no se copió `models/scene_model-O-387404-NINCZL.py`, una copia de conflicto de OneDrive que coincide con el patrón `*-O-*-NINCZL.*` aunque está versionada. Tampoco se copió la carpeta `.git`.
  - No había `.env`, bases de datos, cachés, entornos virtuales ni binarios.
  - `core/version.py` dice `2.1.0`. Es normal: según el propio archivo, el flujo de publicación pone la versión de la etiqueta al compilar.
- `DOCUMENTACION/capturas_guia/`: 3 imágenes extraídas tal cual de la guía v2.2.3 (`word/media/image15.png`, `image21.png` e `image28.png`).
- **No hay instalador.** No se encontró `OBS_Automation_Manager_Setup_v2.2.3.exe` en D: ni en `C:\Users\FABLAB`, y la aplicación no está instalada en este PC. Según la guía, se descarga de la sección Releases (v2.2.3) del repositorio de GitHub.

## Estructura de la carpeta
```text
FUENTE/obs_manager/
  main.py                              punto de entrada (PyQt6)
  controllers/ core/ models/ views/    lógica, cliente de OBS WebSocket, base SQLite e interfaz
  obs_scripts/                         autopilot_v2.lua y PROTOCOL_v2.md (rotación dentro de OBS)
  scripts/                             pruebas (test_*.py), sondas UDP y diagnóstico
  assets/                              iconos, logos e imágenes; assets/screens/ = 4 maquetas de diseño
  installer.iss                        instalador de Inno Setup
  OBS_Automation_Manager.spec, build.bat   empaquetado con PyInstaller
  .github/workflows/release.yml        compila y publica el instalador al crear una etiqueta
  requirements.txt, requirements-dev.txt
  README.md, CHANGELOG.md              documentación original del código
DOCUMENTACION/capturas_guia/
  manager_2.2.3_inicio.png             pantalla de Inicio real (v2.2.3)
  manager_biblioteca_de_escenas.png    Biblioteca de escenas
  cajilla_IPTV_en_pantalla.png         cajilla IPTV en un televisor (TV Config y Apps)
```

## Cómo abrir o usar
- **Para usarla**: instale `OBS_Automation_Manager_Setup_v2.2.3.exe` desde la sección Releases (v2.2.3) del repositorio de GitHub `ioseluiz/obs_manager`. Se instala por usuario, sin permisos de administrador, en `%LOCALAPPDATA%\Programs\OBS_Automation_Manager\`. Después siga la guía (ver **Manual**). En un equipo de la ACP, la instalación de OBS Studio se pide por Canal Desk.
- **Desde el código** (en una copia de `FUENTE\obs_manager`, no en el repositorio):
  ```powershell
  py -3.12 -m venv venv
  venv\Scripts\activate
  pip install -r requirements-dev.txt
  python scripts\bundle_source_record.py   # descarga el complemento Source Record a vendor\
  python main.py
  ```
  En el PC de la práctica, pip está bloqueado por el proxy corporativo, así que estos pasos no funcionan ahí.
- En OBS Studio hay que activar el servidor WebSocket (puerto 4455). Los detalles están en `FUENTE/obs_manager/README.md` y en la guía.

## Manual
- Guía de usuario v2.2.3 (Word): [`07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI/MANUAL/Guia_OBS_AutomationManager 1.docx`](<../../07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI/MANUAL/Guia_OBS_AutomationManager 1.docx>). No se duplica aquí.
- Además, `FUENTE/obs_manager/README.md` es una guía técnica completa: instalación, conexión a OBS en otro equipo, canales, VLC y multicast, calibración y Autopilot.

## Tecnologías y librerías
- Python 3.12 (el que usa el flujo de publicación; el README pide 3.10 o superior).
- PyQt6 6.11, obsws-python 1.8 (OBS WebSocket 5), python-dotenv, Pillow 12 y SQLite.
- OBS Studio 28 o posterior, con el complemento **Source Record** de Exeldro (0.5.0, GPL-2.0), que se embebe al compilar.
- Lua 5.1 (el LuaJIT de OBS) para el Autopilot v2; `lupa` para sus pruebas.
- PyInstaller 6.20 (modo carpeta), Inno Setup 6 y GitHub Actions para compilar y publicar el instalador.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\OBS manager\obs_manager\.git\` | Historial de git (12 MB). Está en el repositorio de GitHub |
| `…\obs_manager\models\scene_model-O-387404-NINCZL.py` | Copia de conflicto de OneDrive; su `.gitignore` la excluye |
| `.env`, `*.db`, `vendor/`, `build/`, `dist/`, `Output/`, `venv/` | No están en la copia: los generan la aplicación o el empaquetado. El `.env` guarda la contraseña de OBS WebSocket |
| `OBS_Automation_Manager_Setup_v2.2.3.exe` | **No se encontró** en este PC; se publica en GitHub |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\OBS manager\Guia_OBS_AutomationManager 1.docx` | Es la guía de usuario; ya está, idéntica, en el `MANUAL/` del proyecto IPTV |
| `C:\Users\FABLAB\Music\obs manager\` (guía «mejorada» v2.2.3 en Word y PDF, y manual interactivo HTML, con un commit del 14/12/2026) | Material creado después de la presentación, el mismo día en que se armó este proyecto. No se revisó ni se copió |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- La versión 2.2.3 se publicó el 12/11/2026, según su `CHANGELOG.md`. Según la guía y el proyecto IPTV, está en operación en las pantallas de la división.
- Instalación en INO (diapositiva 22): la presentación usó las fotos de pantallas y los pasos de la guía. No hay otra documentación de esa instalación en el PC.
- Al armar este proyecto **no se ejecutó ni se compiló** el código. Solo se comprobó que sus 118 archivos `.py` se pueden analizar sin errores de sintaxis.
- Pendiente: si se quiere tener el instalador en esta copia, descargar `OBS_Automation_Manager_Setup_v2.2.3.exe` de GitHub (Releases, v2.2.3) y guardarlo en `ENTREGABLE/`.
