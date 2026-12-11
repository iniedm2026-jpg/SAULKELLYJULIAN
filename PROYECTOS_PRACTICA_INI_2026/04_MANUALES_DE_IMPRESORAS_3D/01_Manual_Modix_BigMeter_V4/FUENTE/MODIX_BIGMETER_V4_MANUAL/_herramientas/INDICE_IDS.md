# Identificadores del manual (para enlaces cruzados)

## Partes y capítulos (`data/caps/NN-id.js`)

| Parte | N.º | id | Título |
|---|---|---|---|
| I · Conoce tu Modix | 1 | `intro` | Introducción, objetivo y alcance |
| | 2 | `seguridad` | Seguridad |
| | 3 | `especificaciones` | Especificaciones y componentes |
| II · Instalación y puesta en marcha | 4 | `ensamblaje` | Ensamblaje e instalación |
| | 5 | `encendido` | Encendido y apagado |
| | 6 | `pantalla` | Pantalla táctil (PanelDue) |
| | 7 | `dwc` | Duet Web Control |
| | 8 | `red` | Conexión WiFi y red |
| III · Materiales y filamento | 9 | `materiales` | Filamentos y materiales |
| | 10 | `filamento` | Carga y descarga de filamento |
| IV · Calibración | 11 | `bltouch` | Calibración inicial y BLTouch |
| | 12 | `calibracion` | Calibración general de la impresora |
| | 13 | `idex` | Sistema IDEX y calibración Auto Dual |
| | 14 | `modos-idex` | Modos de impresión IDEX |
| | 15 | `cama` | Superficie de impresión y cama caliente |
| V · Laminado e impresión | 16 | `laminador` | Instalación y configuración del laminador |
| | 17 | `laminado` | Laminado de modelos 3D |
| | 18 | `primera-impresion` | Primera impresión |
| | 19 | `monitoreo` | Monitoreo de impresiones |
| | 20 | `calidad` | Calidad y defectos de impresión |
| VI · Mantenimiento | 21 | `mant-plan` | Plan de mantenimiento y condiciones de operación en Panamá |
| | 22 | `mant-extrusores` | Mantenimiento de extrusores |
| | 23 | `mant-hotends` | Mantenimiento de hotends y boquillas |
| | 24 | `mant-guias` | Mantenimiento de guías lineales |
| | 25 | `mant-husillos` | Mantenimiento de husillos de bolas del eje Z |
| | 26 | `mant-correas` | Mantenimiento de correas y poleas |
| | 27 | `mant-sensores` | Mantenimiento de sensores |
| | 28 | `mant-electronica` | Mantenimiento de ventiladores y electrónica |
| | 29 | `mant-estructura` | Mantenimiento de estructura y paneles |
| VII · Diagnóstico | 30 | `finales` | Finales de carrera y ejes |
| | 31 | `resolucion` | Resolución de problemas y mensajes de error |
| VIII · Referencia técnica | 32 | `gcode` | Comandos G-code y RepRapFirmware |
| | 33 | `archivos` | Archivos del sistema y configuración |
| | 34 | `firmware` | Firmware y actualizaciones |
| | 35 | `herramientas` | Herramientas y repuestos |

Rutas de módulos: `#/` inicio, `#/indice`, `#/componentes`, `#/materiales`, `#/defectos`, `#/diagnostico`,
`#/diagnostico/<id>`, `#/comandos`, `#/comandos/<M119>`, `#/guias`, `#/guia/<id>`, `#/videos`, `#/calendario`,
`#/bitacora`, `#/marcadores`, `#/asistente`, `#/fotos`, `#/verificar`, `#/referencias`, `#/herramientas-galeria`,
`#/checklists`, `#/historial`.

## Guías paso a paso (`data/guias.js`)

`encender`, `apagar`, `cargar-t0`, `cargar-t1`, `retirar-filamento`, `limpiar-cama`, `limpiar-boquillas`,
`limpiar-extrusores`, `lubricar-husillos`, `limpiar-guias`, `revisar-correas`, `calibrar-bltouch`, `bed-leveling`,
`z-offset`, `idex-auto-dual`, `instalar-herramienta-idex`, `verificar-finales`, `conectar-wifi`, `acceder-dwc`,
`respaldo`, `diagnosticar-sensor-filamento`, `preparar-modelo`, `primera-impresion`, `cambiar-boquilla`,
`mant-trimestral`, `recuperar-paro`, `diagnosticar-extrusion`, `bed-tilt`, `pid-hotend`, `idex-xy`.

## Árboles de diagnóstico (`data/diagnostics.js`)

`no-enciende`, `pantalla`, `duet-no-responde`, `wifi`, `sin-ip`, `cama-no-calienta`, `boquilla-no-calienta`,
`temp-inestable`, `no-sale-filamento`, `extrusor-ruido`, `sensor-filamento`, `pausa-sin-motivo`, `no-homing`,
`ejes-no-mueven`, `ejes-mal`, `final-carrera`, `bltouch-falla`, `bltouch-no-despliega`, `cama-no-nivela`,
`idex-falla`, `boquilla-mas-alta`, `secundario-no-estaciona`, `error-movimiento`, `halted`, `detector-choque`,
`vibraciones`, `capas-desplazadas`, `perdida-comunicacion`.

## Ilustraciones (`data/ilustraciones_<x>.js`)

Prefijo por autor para no chocar: `a-` (caps 1–8), `b-` (9–15), `c-` (16–20 y defectos), `d-` (21–29), `e-` (30–35).
