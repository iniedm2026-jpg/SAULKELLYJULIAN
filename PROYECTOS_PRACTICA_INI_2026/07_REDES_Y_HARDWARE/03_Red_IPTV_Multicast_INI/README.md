# Red IPTV multicast de INI (OBS)

## Qué es
Documentación de la red de televisión digital interna de la División de Ingeniería:
- **OBS Studio** prepara la señal (MPEG-TS / mpeg2video / MP2, por UDP);
- **OBS Automation Manager** la controla por WebSocket (4455);
- la señal se distribuye por **UDP multicast** a **cajillas IPTV** conectadas a televisores.

Incluye:
- el **plan para pasar de 1 a 3 señales** (Institucional / Actividades y Comunidad / Operativo, septiembre de 2026);
- las **direcciones multicast** de cada canal;
- las ubicaciones con cajillas;
- los pasos para ver un canal en VLC.

## Autores y fechas
- **Kelly Reyes** (repartición de la presentación del 09/12/2026: «Proyecto OBS», «Instalación en INO», «Documentación, manual de usuario de OBS»). La guía incluida dice «Presentado por: Kelly Reyes».
- Sesiones de Claude Code relacionadas:
  - **04/09/2026**, sesión `29563135-…` en `C:\Users\FABLAB\Downloads\kelly`: plan de 3 canales en PPTX + PDF. La transcripción ya no existe; solo quedan las memorias.
  - **23/11/2026**, sesión `C--WINDOWS-system32`: lista de IP multicast y pregunta sobre VLC, que **quedó sin respuesta** porque se alcanzó el límite de uso.
- No se puede confirmar si la guía `.docx` se generó con Claude.

## Versión incluida
- `MANUAL/Guia_OBS_AutomationManager 1.docx`: versión 2.2.3 del manual, 3,8 MB, archivo del 09/12/2026. Ruta original: `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\OBS manager\`. Es la versión más reciente encontrada.
- `DOCUMENTACION/Resumen_red_IPTV.md`: resumen fiel redactado a partir de las memorias, de la sesión del 23/11 y de la guía.
- `DOCUMENTACION/plan-tres-canales-iptv-ini.md` y `entregables-ppt-y-pdf.md`: memorias originales de Claude del 04/09/2026, copiadas tal cual.

## Estructura de la carpeta
```
MANUAL/Guia_OBS_AutomationManager 1.docx         manual de configuración y operación de la TV digital INI (v2.2.3)
DOCUMENTACION/Resumen_red_IPTV.md                arquitectura, plan 1→3 canales, IP multicast, ubicaciones y prueba con VLC
DOCUMENTACION/plan-tres-canales-iptv-ini.md      memoria de Claude (04/09/2026)
DOCUMENTACION/entregables-ppt-y-pdf.md           memoria de Claude: cómo se generaron PPTX y PDF en este PC
```

## Cómo abrir o usar
- Abre la guía con Microsoft Word. Explica la puesta en servicio completa:
  - solicitudes en Canal Desk;
  - instalación de OBS y de Manager;
  - salida UDP multicast;
  - canales en Producción;
  - configuración de la cajilla IPTV;
  - tabla de direcciones y solución de problemas.
- Para ver un canal en un PC: VLC > Medio > Abrir ubicación de red > `udp://@230.2.1.37:8000`. La `@` es obligatoria en multicast. Detalles en `DOCUMENTACION/Resumen_red_IPTV.md`, sección 5.

## Manual
`MANUAL/Guia_OBS_AutomationManager 1.docx`

## Tecnologías y librerías
- OBS Studio 28 o posterior (WebSocket incluido) con el complemento Source Record.
- OBS Automation Manager 2.2.3: aplicación de escritorio en Python de Kelly Reyes. Su código está en el proyecto
  [`02_APLICACIONES_DE_ESCRITORIO_Y_WEB/07_OBS_Automation_Manager`](../../02_APLICACIONES_DE_ESCRITORIO_Y_WEB/07_OBS_Automation_Manager/README.md).
- UDP multicast con MPEG-TS, IGMP y PIM; cajillas IPTV (TV Player / TV Config); VLC.
- Para los entregables del plan: python-pptx y PowerPoint por COM.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| PPTX + PDF del plan de 3 canales (04/09/2026), en `C:\Users\FABLAB\Downloads\kelly\` | **No se encontraron**: esa carpeta ya no existe y no hay archivos IPTV en C: ni en D: |
| `C:\Users\FABLAB\Downloads\Presentación viernes\Kelly\OBS manager\obs_manager\` | Código de la aplicación OBS Automation Manager (otro proyecto, con su propio `.git`); copiado al proyecto `07_OBS_Automation_Manager` |

La guía incluye la clave de configuración de fábrica de la cajilla (TV Config) y las capturas propias del manual. Se copió tal cual, por ser el manual interno oficial. Si se considera secreto, hay que retirarla antes de subirla.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- En operación: canales con IP multicast asignada; cajillas instaladas en los edificios 721 y 550 (Corozal) y 9212 (Pedro Miguel).
- Pendiente:
  - cajillas en el 676-B (Corozal), el 79 (Pedro Miguel, Geodesia) y el 89 (Gamboa);
  - equipo para el canal INIE (230.2.1.25:8000).
- La consulta del 23/11/2026 («la imagen no sale en VLC») **no tuvo respuesta de Claude**. Los pasos de diagnóstico documentados (sintaxis `udp://@`, `--demux=ts`, enrutamiento multicast entre edificios) están en el resumen.
- Los archivos del plan de 3 canales (PPTX/PDF) se perdieron del PC.
