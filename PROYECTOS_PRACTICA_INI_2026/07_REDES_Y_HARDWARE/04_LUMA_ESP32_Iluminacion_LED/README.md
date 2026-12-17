# LUMA 2.0: iluminación LED con ESP32

## Qué es
Una ESP32 controla la luz de la pieza **«Boris Moreno»**, de la Colección 01: una escultura de 43 láminas con una tira de **150 LED WS2812B**. La placa crea su propia red Wi-Fi, **LUMA**, y desde ella sirve dos aplicaciones web que no necesitan internet ni instalación:

| App | Dirección | Para qué |
|---|---|---|
| **LUMA Control** (usuario) | `http://4.3.2.1/usuario` | Elegir ambientes, colores y crear diseños propios desde el celular |
| **LUMA Light Studio** (programador) | `http://4.3.2.1/programador` | Diseñar escenas, animaciones y efectos sobre el modelo 3D de la pieza; configurar la tira, el arranque y la interfaz del usuario (con PIN) |

![LUMA Light Studio](DOCUMENTACION/app_programador_studio.png)

![LUMA Control](DOCUMENTACION/app_usuario_control.png)

**Detalles técnicos:**
- Firmware: WLED 16.0.1 con la extensión LUMA 2.0, que añade una API REST protegida, escenas compartidas, un motor de efectos y sincronización por WebSocket.
- Tira: GPIO23, límite de 1000 mA y brillo máximo del 5 %, fijado en el servidor.
- Red: punto de acceso abierto con DNS y portal cautivo, y QR para conectarse.

## Dónde está
Todo el proyecto está en el repositorio propio, no en esta carpeta:

| | Enlace |
|---|---|
| **Repositorio** | https://github.com/kellyreyespro/ESP32 |
| **Cómo se usa** | [GUIA_DE_USO.md](https://github.com/kellyreyespro/ESP32/blob/main/GUIA_DE_USO.md): conexión, app de usuario, app de programador, reinstalar y recuperar |
| **Código y compilados** | [LUMA_2.0/](https://github.com/kellyreyespro/ESP32/tree/main/LUMA_2.0): firmware, apps, instalador por USB, pruebas en la placa |
| **Continuarlo** | [REPLICAR_CON_CLAUDE.md](https://github.com/kellyreyespro/ESP32/blob/main/REPLICAR_CON_CLAUDE.md) |

## Autores y fechas
- **Kelly Reyes y Saúl Barría**, con Claude Code.
- Entrega LUMA 2.0 del 16/12/2026, con instalación y pruebas en la ESP32. Repositorio armado el 17/12/2026.

## Seguridad
El repositorio público **no** incluye:
- el PIN de administración ni su hash;
- la clave OTA;
- la imagen `littlefs.bin`, que los contiene;
- el volcado de la flash anterior, que tiene claves Wi-Fi.

El equipo conserva esos archivos en el paquete original `LUMA_2.0.zip`. Para instalar con un PIN nuevo, siga `LUMA_2.0/VERSION_PUBLICA.md` del repositorio.

## Estado y pendientes
- **Verificado en la placa:** instalación, red LUMA, las dos apps, 150 LED, límites, escenas compartidas, permisos, WebSocket, arranque persistente y corrección de destellos.
- **Pendiente:**
  - montar y calibrar la tira en las 43 láminas;
  - probar los QR con la cámara de un teléfono;
  - hacer una prueba prolongada de estabilidad.

## Estructura de la carpeta
```text
README.md                               esta ficha
REPLICAR_CON_CLAUDE.md                  remite a la guía del repositorio ESP32
DOCUMENTACION/app_programador_studio.png
DOCUMENTACION/app_usuario_control.png
DOCUMENTACION/app_usuario_celular.png  capturas de las apps reales con un servidor de demostración (sin la placa)
```
