# Raspberry Pi: portal cautivo, red corporativa PanCanal y NAS

## Qué es
Asistencia con Claude Code para poner en red un Raspberry Pi con Raspberry Pi OS / Debian dentro de la ACP. Cubrió cuatro temas:
1. Por qué no aparecía el **portal cautivo** de la Wi-Fi de invitados y cómo iniciar sesión. Quedó resuelto: el Raspberry obtuvo internet.
2. Guía paso a paso de un **NAS seguro**: Samba SMB3 con cifrado obligatorio, ufw, fail2ban, usuarios sin consola, papelera y copias con versiones usando restic.
3. Diagnóstico de por qué el PC no llegaba al Raspberry: la Wi-Fi de invitados **aísla a los clientes**. Alternativa: cable directo PC ↔ Raspberry.
4. Script **`conectar-pancanal.sh`** para conectar el Raspberry a la Wi-Fi corporativa **PanCanal** (WPA2-Enterprise, PEAP + MSCHAPv2). Valida el certificado del servidor contra la huella que guarda Windows.

![Ilustración del proyecto](DOCUMENTACION/ilustracion_raspberry_red_nas.png)

*Ilustración del proyecto: Raspberry Pi en la Wi-Fi corporativa (WPA2-Enterprise), portal cautivo de invitados y NAS con Samba.*

## Autores y fechas
- Sesión de Claude Code `D--raspberry` (carpeta de trabajo `D:\raspberry`, vacía), los días 12, 13 y 16/11/2026, en el PC de la práctica.
- No se puede confirmar cuál practicante (Julián Fumarola, Saúl Barría o Kelly Reyes) la pidió.

## Versión incluida
- `FUENTE/PanCanal-Raspberry/conectar-pancanal.sh` y `LEEME.txt`, del 13/11/2026 23:09. Es la única versión: no se editaron después.
- **Archivos reconstruidos**: el original se escribió en una carpeta temporal y se copió a una memoria USB (`F:\PanCanal-Raspberry`). Ya no existe en el PC: la carpeta temporal está vacía y la memoria no está conectada. Se recuperaron **byte a byte** del contenido que la herramienta de escritura de Claude guardó en la transcripción `C:\Users\FABLAB\.claude\projects\D--raspberry\487902c4-….jsonl`: 7 760 y 2 972 caracteres, sin ediciones posteriores. `bash -n` comprueba la sintaxis sin errores; el script usa saltos de línea LF.
- `DOCUMENTACION/Pasos_y_soluciones.md`: resumen fiel de lo que se respondió en el chat (portal cautivo, NAS, aislamiento, PanCanal y diagnóstico).

## Estructura de la carpeta
```
FUENTE/PanCanal-Raspberry/conectar-pancanal.sh   script bash (ejecutar con sudo en el Raspberry)
FUENTE/PanCanal-Raspberry/LEEME.txt              instrucciones que acompañaban al script en la memoria USB
DOCUMENTACION/Pasos_y_soluciones.md              pasos y soluciones de toda la sesión
```

## Cómo abrir o usar
1. Copia la carpeta `PanCanal-Raspberry` a una memoria USB y conéctala al Raspberry. Se monta en `/media/rpi/<NOMBRE>`; en la versión Lite hay que montarla a mano en `/mnt/usb`.
2. Ejecuta `sudo bash /media/rpi/<NOMBRE>/PanCanal-Raspberry/conectar-pancanal.sh`.
3. Escribe el usuario y la contraseña de PanCanal (los mismos que en Windows).
4. **No lo intentes muchas veces seguidas: podrías bloquear tu cuenta.**

El script necesita `nmcli`, `wpa_supplicant`, `openssl`, `python3` y `od`, y la interfaz `wlan0`.

Para el NAS, sigue `DOCUMENTACION/Pasos_y_soluciones.md`, sección 2.

## Manual
`FUENTE/PanCanal-Raspberry/LEEME.txt` (script) y `DOCUMENTACION/Pasos_y_soluciones.md` (todo lo demás).

## Tecnologías y librerías
- Raspberry Pi OS / Debian con NetworkManager (`nmcli`, perfiles keyfile), `wpa_supplicant`, OpenSSL, Python 3 (socket de control de wpa_supplicant) y bash.
- Para el NAS: Samba, ufw, fail2ban, unattended-upgrades, restic y smartmontools.
- En Windows: `netsh wlan`, `Test-NetConnection` e `ipconfig`.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `F:\PanCanal-Raspberry\` (memoria USB) | No está conectada; su contenido se reconstruyó desde la transcripción |
| `%TEMP%\pancanal-export\WiFi-PanCanal.xml` | Perfil Wi-Fi exportado de Windows (información de red interna); la carpeta ya está vacía |
| Credenciales de PanCanal | Secreto: el script las pide al ejecutarse y nunca se guardaron en archivos del PC |

La huella SHA-1 de la CA que aparece en el script y en el LEEME es pública (identifica un certificado, no es una clave).

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Portal cautivo: **resuelto** el 13/11/2026.
- NAS: **no se montó**. No había disco USB (solo la tarjeta SD) y la Wi-Fi de invitados aislaba los equipos. Lo que falta: TI (punto de red o PanCanal con IP fija) o el cable directo.
- PanCanal: el 16/11/2026 el usuario dijo que, con las credenciales correctas, **no conectaba**. Claude pidió los registros (`journalctl`), pero la sesión terminó sin ellos: **causa sin confirmar**. Lo más probable, según Claude, es que la red solo acepte dispositivos autorizados por TI.
