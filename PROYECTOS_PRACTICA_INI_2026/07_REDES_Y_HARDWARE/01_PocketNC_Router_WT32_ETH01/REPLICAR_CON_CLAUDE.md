# Replicar o continuar con Claude: Pocket NC inalámbrica (WT32-ETH01)

## Contexto mínimo
Un WT32-ETH01 crea la WiFi `PocketNC` y hace de router hacia la BeagleBone de la Pocket NC, conectada por Ethernet. La interfaz de Penta se abre en `http://192.168.5.2`; la página de estado del WT32 está en `http://192.168.4.1`. Funcionó el 19/11/2026.

## Requisitos del equipo
- Windows 10 con PowerShell. Arduino IDE 2 en `C:\Users\FABLAB\Desktop\arduino`: se usa su `arduino-cli.exe`, en `resources\app\lib\backend\resources\`.
- **Core ESP32 3.x** (probado con 3.3.12). El core 2.0.11 instalado en `%LOCALAPPDATA%\Arduino15` **no sirve**, porque no tiene `IP_FORWARD`. En este PC, el 3.3.12 está instalado aparte en `D:\router\.toolchain` (configuración `FUENTE\toolchain_config\arduino-cli.yaml`).
- **La red corporativa (Fortinet con inspección SSL) bloquea las descargas**: arduino-cli, curl y PowerShell fallan con «unknown authority». Para descargar el core, usa el hotspot de un celular, con `curl -C -` y reintentos.
- El disco C: está casi lleno: deja el toolchain en `D:\`.
- Hardware:
  - WT32-ETH01.
  - Un adaptador USB-TTL (CP2102/CH340) **o** un ESP32 DevKit como puente.
  - 5 cables dupont.
  - Cable Ethernet.
  - Fuente de 5 V ≥1 A.

## Pasos exactos
1. Copia `FUENTE\PocketNC_Router\` a `D:\router\PocketNC_Router\` y cambia `AP_PASS` (línea 30, mínimo 8 caracteres).
2. Si no existe `D:\router\.toolchain`, instala el core con la configuración aislada:
   ```powershell
   $cli = "C:\Users\FABLAB\Desktop\arduino\resources\app\lib\backend\resources\arduino-cli.exe"
   New-Item -ItemType Directory -Force D:\router\.toolchain | Out-Null
   Copy-Item <copia>\FUENTE\toolchain_config\arduino-cli.yaml D:\router\.toolchain\
   & $cli --config-file D:\router\.toolchain\arduino-cli.yaml core update-index
   & $cli --config-file D:\router\.toolchain\arduino-cli.yaml core install esp32:esp32@3.3.12
   ```
   Si la red lo bloquea, conéctate al hotspot.
3. Compila:
   ```powershell
   & $cli --config-file D:\router\.toolchain\arduino-cli.yaml compile --fqbn esp32:esp32:esp32 --output-dir D:\router\build D:\router\PocketNC_Router
   ```
   Genera `D:\router\build\PocketNC_Router.ino.merged.bin`.
4. Cablea para la carga. Con el DevKit como puente:
   - EN del DevKit a GND;
   - GND con GND;
   - TX0→**TXD0** y RX0→**RXD0** del WT32 (no TXD/RXD);
   - IO0 del WT32 a GND;
   - **el 5V al final**.
5. Carga el firmware. `cargar.ps1` usa `--before no-reset`, así que el WT32 ya debe estar en modo carga:
   ```powershell
   powershell -ExecutionPolicy Bypass -File D:\router\cargar.ps1 -Port COM3
   # si falla:  ... -Baud 115200
   ```
   El script espera esptool en `D:\router\.toolchain\data\packages\esp32\tools\esptool_py\5.3.1\esptool.exe` y el binario en `D:\router\build\`.
6. Quita IO0 de GND y reinicia la alimentación. Mira el monitor serie a 115200 baudios.

## Prompt sugerido
```text
Trabaja en D:\router. Es el firmware PocketNC_Router para un WT32-ETH01 que crea la WiFi "PocketNC"
(192.168.4.x) y da IP 192.168.5.2 por Ethernet a la BeagleBone de una Pocket NC, con NAPT y página
de estado en 192.168.4.1. Lee README.md, REPLICAR_CON_CLAUDE.md y DOCUMENTACION\Historial_y_diagnostico.md
de 07_REDES_Y_HARDWARE\01_PocketNC_Router_WT32_ETH01.
Compila SOLO con el core ESP32 3.3.12 de D:\router\.toolchain (arduino-cli del Arduino IDE con
--config-file D:\router\.toolchain\arduino-cli.yaml); el core 2.0.11 del IDE no tiene IP_FORWARD.
La red de la oficina bloquea descargas (Fortinet): si hay que bajar algo, pídeme el hotspot.
Para cargar uso un ESP32 DevKit como puente (EN a GND, TX0->TXD0, RX0->RXD0, IO0 del WT32 a GND, 5V al final).
Cambio que necesito: <p. ej. fijar la IP de la Pocket NC en .2 / cambiar la clave / darle internet>
```

## Decisiones de diseño y lecciones aprendidas
- **Por qué WT32-ETH01:** la BeagleBone no tiene WiFi, y un ESP32 común no puede ser host USB, así que hace falta un ESP32 con Ethernet.
- **DHCP propio en el puerto Ethernet** (lwIP `dhcpserver`, rango .2–.20). Así la BeagleBone no necesita configuración. Antes de la prueba no se sabía si su Ethernet tenía IP fija; la página de estado muestra los equipos vistos por ARP para detectarlo.
- **Pines del WT32 (no tocar):** PHY LAN8720, dirección 1, MDC 23, MDIO 18, POWER 16, reloj `ETH_CLOCK_GPIO0_IN`.
- **Errores a evitar:**
  - Confundir **TXD0/RXD0** (programación) con TXD/RXD (segundo puerto serie). Claude se equivocó en esto en el primer diagrama.
  - Conectar el 5V antes de poner IO0 a GND: el WT32 no entra en modo carga.
  - Dejar TX0 y RX0 tocándose (puente olvidado o misma fila de protoboard): esptool recibe su propio eco.
  - Cargar desde el Arduino IDE: usa el core 2.0.11.
- **Diagnóstico rápido si la carga falla:** con EN a GND en el DevKit, une TX0↔RX0 y haz una prueba de eco en COM3. Si no vuelve nada, el problema está en los cables o pines, no en las placas.
- El WT32 **no admite PoE**. Aliméntalo con 5 V ≥1 A en los pines 5V/GND.

## Cómo verificar que quedó bien
- En el monitor serie aparecen `[WiFi] red creada`, `[ETH] iniciado` y `[ETH] servidor DHCP: activo`. Al conectar el cable: `[ETH] La Pocket NC recibió la IP 192.168.5.2 …`.
- En la línea `[estado]` aparece `cable:OK`, y `wifi:N` con N mayor que 0 cuando hay un celular conectado.
- Desde un celular en la WiFi `PocketNC`, `http://192.168.4.1` muestra la página de estado y `http://192.168.5.2` abre la interfaz de Penta.
