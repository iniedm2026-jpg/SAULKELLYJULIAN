# Historial y diagnóstico: Pocket NC inalámbrica con WT32-ETH01

Resumen de las dos sesiones de Claude Code. Fuente: las transcripciones `D--router` (12/11/2026) y `C--Users-FABLAB--claude-projects-Beagle-Bone` (19/11/2026).

## 1. Situación inicial (12/11/2026)
- La Pocket NC (Penta Machine) se controla con una BeagleBone Black. Hasta entonces se accedía a su interfaz web por **USB** desde un Chromebook, en `192.168.7.2`.
- Se quería crear una red WiFi local para entrar a la máquina sin cable USB. Había un ESP32 DevKit (solo WiFi) y un **WT32-ETH01** (módulo WT32-S1 con RJ45).
- Claude descartó el ESP32 solo: hace falta Ethernet, y un ESP32 no puede actuar como host USB. Propuso el WT32-ETH01 como router WiFi ↔ Ethernet:

```
[Chromebook / celular] ~~WiFi "PocketNC"~~ [WT32-ETH01] ==cable Ethernet== [BeagleBone / Pocket NC]
      red 192.168.4.x                                            red 192.168.5.x
```

- Alternativas mencionadas: Espressif ESP-IoT-Bridge, el ejemplo `eth2ap` de ESP-IDF, o un mini router de viaje en modo WISP (p. ej. GL.iNet). Velocidad esperada con el WT32: 5–20 Mbps.

## 2. Toolchain (12/11/2026)
- El Arduino IDE del PC (`C:\Users\FABLAB\Desktop\arduino`) tenía el core ESP32 **2.0.11**, compilado **sin `IP_FORWARD`**. Con él no se puede reenviar tráfico entre WiFi y Ethernet.
- Se instaló aparte el core **3.3.12** (ESP-IDF 5.5.5, con `IP_FORWARD=y` e `IPV4_NAPT=y`) en `D:\router\.toolchain`, usando el `arduino-cli` incluido en el IDE y `arduino-cli.yaml` como configuración aislada. La instalación del IDE no se tocó.
- La red de la oficina (**Fortinet con inspección SSL**) bloquea las descargas: la CA de Fortinet no está instalada en el PC y aparece el error «x509: certificate signed by unknown authority». Se descargó por el **hotspot de un celular**, con `curl -C -` y reintentos, porque la conexión se cortaba. Las sumas de verificación se comprobaron contra el índice oficial.
- Se descargaron: `esp32-core-3.3.12.zip` (48,7 MB), `esp32-libs-3.3.12.zip` (45,8 MB), el compilador xtensa (~395 MB) y esptool 5.3.1 (~61 MB).
- El firmware compiló a la primera y ocupa el 75 % de la flash de la aplicación.

## 3. Carga en la placa (19/11/2026)
Sin un adaptador USB-TTL, se usó el **ESP32 DevKit (chip CP2102, COM3) como puente USB-serie**: con su pin EN unido a GND, su ESP32 queda en reset y solo trabaja el chip USB.

Cableado final que funcionó:
```
ESP32 DevKit            WT32-ETH01
────────────            ──────────
EN   ──┐
GND  ──┴─────────────── GND
TX0  ────────────────── TXD0     (TX con TX, sin cruzar)
RX0  ────────────────── RXD0     (RX con RX)
                        IO0 ── GND   (modo carga)
5V / VIN ────────────── 5V       ← conectar AL FINAL, con IO0 ya en GND
```

Problemas y soluciones:
1. **Error de Claude en el primer diagrama:** decía TXD/RXD. En el WT32-ETH01, los pines de programación son **TXD0 (IO1) / RXD0 (IO3)**. TXD/RXD (IO17/IO5) son el segundo puerto serie.
2. Hora y media de «Failed to connect to ESP32: No serial data received». Pasos de diagnóstico:
   - **Prueba de eco:** se une TX0 con RX0 del DevKit (con EN a GND), se escribe en COM3 y se lee. Si no vuelve nada, el fallo está en los pines o los cables, no en el WT32.
   - Con el DevKit sin cables, esptool sí habló con su propio ESP32 (ESP32-D0WD-V3). El chip USB funcionaba.
   - Después, el eco salía 10 de 10 incluso con el WT32 conectado: **TX0 y RX0 se estaban tocando** (puente olvidado, misma fila de protoboard o puntas dupont juntas). Por eso esptool recibía sus propios mensajes.
   - Causa final: mal contacto de los dupont y TX0/RX0 en contacto. Las placas estaban bien.
3. Después de cargar: se quita IO0 de GND, se reinicia la alimentación y el monitor serie (115200 baudios) muestra:
   ```
   === PocketNC_Router (WT32-ETH01) ===
   [WiFi] red creada
   [ETH] iniciado
   [ETH] servidor DHCP: activo
   ```

## 4. Resultado (19/11/2026)
- Desde un **celular** conectado a la WiFi `PocketNC` se abrió la interfaz de Penta en **http://192.168.5.2**. Funciona.
- La IP `.2` no está reservada, pero en la práctica siempre es la misma. El WT32 entrega de la `.2` a la `.20` empezando por la primera libre. Con solo la Pocket NC en el cable, siempre recibe la `.2`. También se puede entrar por `http://192.168.4.1/pnc`, que redirige a la IP que tenga la máquina.
- Mientras se esté en la WiFi `PocketNC` no hay internet: es una red solo local.

## 5. Alimentación del WT32 (pregunta final del 19/11/2026)
- El WT32-ETH01 **no admite PoE**: su RJ45 solo lleva datos, y la Pocket NC no da corriente por Ethernet.
- Se alimenta por los pines **5V + GND**, o por **3V3 + GND** solo con 3,3 V exactos.
- Recomendación de Claude: un **cargador USB de 5 V y al menos 1 A** con cable a puntas dupont en 5V/GND, con la polaridad correcta (rojo a 5V, negro a GND), e **IO0 sin conectar a GND**.
- No recomendado: el USB de la propia Pocket NC (~500 mA, al límite) ni PoE con inyector y separador.

## 6. Mejoras propuestas por Claude (sin hacer)
- Fijar la IP de la Pocket NC a 192.168.5.2 (rango DHCP de una sola dirección).
- Cambiar la clave de la WiFi por una que solo conozcan los operadores. Quien entra a esa red puede manejar una máquina CNC.
- Dar internet a la máquina: conectar además el WT32 a una WiFi con salida (modo STA).
