# Manual interactivo de OBS Automation Manager

## Qué es
Manual interactivo de Kelly Reyes para la **televisión digital INI**. Explica cómo configurar y operar el circuito de pantallas de la división: OBS Studio, OBS Automation Manager 2.2.3 y las cajillas IPTV. Va desde la solicitud en Canal Desk hasta la operación diaria.

![Manual interactivo OBS Automation Manager](DOCUMENTACION/vista_previa_manual_obs.png)

**Incluye:**
- guías paso a paso con la captura de cada paso: instalación, conexión por WebSocket, escenas, canales, cumpleaños, contadores y cajilla IPTV;
- un asistente de preguntas y diagnóstico por síntomas, por ejemplo «la cajilla no muestra imagen» o «el video sale negro», que también acepta preguntas por voz;
- un visor de las interfaces de Manager, OBS Studio y TV Player, con puntos explicativos;
- un generador y validador de direcciones `udp://`, con la tabla de canales y ubicaciones;
- rutinas de operación con checklists y registro exportable;
- búsqueda con **Ctrl + K**, marcadores y tema claro u oscuro.

Además trae la **guía mejorada v2.2.3** en PDF y Word.

## Dónde está
El manual está en el repositorio propio de Kelly Reyes, no en esta carpeta:

| | Enlace |
|---|---|
| **Abrir el manual** | https://kellyreyespro.github.io/OBS-MANAGER/manual/ |
| **Repositorio** | https://github.com/kellyreyespro/OBS-MANAGER (`manual/` y `guia/`) |
| **Guía mejorada v2.2.3 (PDF)** | https://github.com/kellyreyespro/OBS-MANAGER/blob/main/guia/Guia_OBS_AutomationManager_v2.2.3_Mejorada.pdf |

Para usarlo sin internet: en el repositorio, **Code → Download ZIP**, descomprima el archivo y abra `manual/index.html` con doble clic.

## Autores y fechas
- **Kelly Reyes.** La guía original v2.2.3 fue un trabajo en equipo de la División INI, presentado por Kelly. El manual interactivo y la guía mejorada se hicieron con Claude Code.
- Publicado en GitHub el 14/12/2026.

## Proyectos relacionados
- [OBS Automation Manager](../../02_APLICACIONES_DE_ESCRITORIO_Y_WEB/07_OBS_Automation_Manager/README.md): el programa que explica el manual.
- [Red IPTV de INI e instalación en INO](../../07_REDES_Y_HARDWARE/03_Red_IPTV_Multicast_INI/README.md): la red de pantallas y la guía de usuario original.

## Seguridad y privacidad
- El manual no contiene contraseñas ni la clave de configuración de la cajilla: hay que pedírselas al responsable autorizado.
- En las capturas se cubrieron nombres, cuentas, correos, números de solicitud y códigos de equipo.
- Es solo de consulta: no se conecta con OBS Studio, con Manager ni con las cajillas.

## Estructura de la carpeta
```text
README.md                                  esta ficha
REPLICAR_CON_CLAUDE.md                     cómo continuar el manual
DOCUMENTACION/vista_previa_manual_obs.png  página de inicio del manual (captura del 17/12/2026)
```
