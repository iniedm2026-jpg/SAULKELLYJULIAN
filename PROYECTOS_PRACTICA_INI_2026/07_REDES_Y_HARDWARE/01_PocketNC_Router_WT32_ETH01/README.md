# Pocket NC inalámbrica: router WiFi con WT32-ETH01

## Qué es
Firmware de Arduino para una placa **WT32-ETH01** (ESP32 + Ethernet LAN8720) que funciona como router WiFi ↔ Ethernet para la fresadora **Pocket NC** (Penta Machine, controlada por una BeagleBone Black). Así se entra a la interfaz web de la máquina desde un celular o Chromebook, sin el cable USB.
- Crea la red WiFi **`PocketNC`** (192.168.4.x) y entrega IP a quien se conecte.
- Por el cable Ethernet entrega a la BeagleBone la IP **192.168.5.2**, con un servidor DHCP propio (rango .2–.20).
- Reenvía el tráfico entre las dos redes (NAPT), así que la máquina no necesita ninguna configuración.
- Página de estado en **http://192.168.4.1**:
  - estado del cable;
  - IP que recibió la máquina;
  - equipos vistos por ARP;
  - botón «Abrir Pocket NC» (`/pnc` redirige a la máquina).

![Ilustración del montaje](DOCUMENTACION/ilustracion_pocketnc_inalambrica.png)

*Ilustración del montaje: el celular se conecta a la red Wi-Fi «PocketNC» del WT32-ETH01, que pasa la conexión por Ethernet a la Pocket NC.*

## Autores y fechas
- Hecho con Claude Code en el PC de la práctica:
  - **12/11/2026**, sesión `D--router`: diseño, toolchain, firmware y compilación;
  - **19/11/2026**, sesión `C--Users-FABLAB--claude-projects-Beagle-Bone`: carga en la placa y prueba con la máquina.
- No se puede confirmar cuál practicante (Julián Fumarola, Saúl Barría o Kelly Reyes) lo trabajó, porque no figura en la repartición de la presentación.
- **Funciona desde el 19/11/2026**: la interfaz Penta abrió en http://192.168.5.2 desde un celular en la WiFi PocketNC.

## Versión incluida
- `PocketNC_Router.ino` del 12/11/2026 15:20. Es la única versión: se compiló ese día y se cargó en el WT32 el 19/11/2026.
- `cargar.ps1` del 19/11/2026 08:51, con el mensaje de error corregido (TXD0/RXD0).
- Ruta original: `D:\router\`.

## Estructura de la carpeta
```
FUENTE/PocketNC_Router/PocketNC_Router.ino    sketch Arduino (clave del WiFi retirada, ver abajo)
FUENTE/cargar.ps1                             carga el binario con esptool (DevKit como puente USB-serie)
FUENTE/toolchain_config/arduino-cli.yaml      configuración aislada de arduino-cli (core en D:\router\.toolchain)
FUENTE/toolchain_config/partitions.csv        tabla de particiones usada al compilar
FUENTE/toolchain_config/flash_args            direcciones de flash (bootloader 0x1000, particiones 0x8000, app 0x10000)
FUENTE/toolchain_config/build.options.json    opciones de compilación (fqbn esp32:esp32:esp32)
DOCUMENTACION/Historial_y_diagnostico.md      resumen de las dos sesiones: cableado, errores y soluciones
```

## Cómo abrir o usar
1. **Antes de compilar**, pon una clave de al menos 8 caracteres en la línea 30 del `.ino` (`AP_PASS = "CAMBIAR_CLAVE"`).
2. Compila con el core ESP32 **3.x**. Con el 2.0.x no funciona, porque no tiene `IP_FORWARD`. La placa es «ESP32 Dev Module» (`esp32:esp32:esp32`). Los comandos están en `REPLICAR_CON_CLAUDE.md`.
3. Carga el firmware con un adaptador USB-TTL, o con un ESP32 DevKit con EN a GND como puente: TX0→TXD0, RX0→RXD0, IO0 del WT32 a GND y el 5V al final. Luego ejecuta `powershell -ExecutionPolicy Bypass -File cargar.ps1 [-Port COM3] [-Baud 115200]`.
4. Quita IO0 de GND, alimenta el WT32 con 5 V (≥1 A) y conecta el cable Ethernet a la Pocket NC.
5. Conéctate a la WiFi `PocketNC` y abre http://192.168.4.1 o http://192.168.5.2.

## Manual
No existe un manual formal. La guía de cableado, carga y diagnóstico está en `DOCUMENTACION/Historial_y_diagnostico.md`.

## Tecnologías y librerías
- Arduino core ESP32 **3.3.12** (ESP-IDF 5.5.5): `WiFi.h`, `ETH.h` y `WebServer.h`, más lwIP (`dhcpserver`, NAPT, `etharp`) y `esp_netif`.
- `arduino-cli` (el incluido en Arduino IDE 2, `C:\Users\FABLAB\Desktop\arduino\resources\app\lib\backend\resources\arduino-cli.exe`).
- esptool 5.3.1 y PowerShell.
- Hardware: WT32-ETH01, ESP32 DevKit (CP2102) como puente, 5 cables dupont y un cable Ethernet.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| Línea 30 de `D:\router\PocketNC_Router\PocketNC_Router.ino` | **Secreto**: clave de la WiFi `PocketNC`. En esta copia se sustituyó por `CAMBIAR_CLAVE`; es el único cambio respecto al original. |
| `D:\router\build\*.bin`, `*.elf`, `*.map` y `D:\router\PocketNC_Router\build\esp32.esp32.esp32\*.bin/.elf/.map` (12/11/2026) | Binarios compilados que llevan la clave embebida (secreto). Se regeneran compilando. |
| `D:\router\.toolchain\` (casi todo el tamaño de `D:\router`, que ocupa ~2,6 GB) | Toolchain descargable (core 3.3.12, compilador xtensa, esptool, descargas); no es código del proyecto |
| `PocketNC_Router\build\esp32.esp32.esp32\sdkconfig` | Archivo generado por la compilación |

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- **Funciona** (probado el 19/11/2026 con un celular).
- Pendientes que propuso Claude y que no se hicieron:
  - fijar la IP de la máquina en .2;
  - cambiar la clave de la WiFi por una solo para operadores;
  - alimentar el WT32 de forma definitiva con un cargador de 5 V (no admite PoE);
  - opcionalmente, dar internet a la máquina.
- No se sabe si quedó instalado de forma permanente.
- Proyecto relacionado: la carcasa impresa en 3D para la Pocket NC (sesión `D--carcasa-pocket-NC`), en la categoría de modelos 3D.
