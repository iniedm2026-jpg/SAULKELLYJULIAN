# Replicar o continuar con Claude: Raspberry Pi en la red de la ACP

## Contexto mínimo
Raspberry Pi con Raspberry Pi OS / Debian (usuario `rpi`, Wi-Fi `wlan0`). Objetivos:
1. tener internet (portal cautivo de la Wi-Fi de invitados): **resuelto**;
2. conectarlo a la Wi-Fi corporativa **PanCanal** (WPA2-Enterprise, PEAP + MSCHAPv2): **sin resolver**;
3. montar un **NAS** interno seguro: **sin montar**.

## Requisitos del equipo
- Raspberry Pi 4 o 5 con NetworkManager (Bookworm o posterior) y los paquetes `wpa_supplicant`, `openssl` y `python3`.
- Para el NAS: un disco USB 3 y, si se puede, un segundo disco para las copias.
- PC con Windows en la misma red, con PowerShell.
- **Claude no tiene acceso directo al Raspberry.** La Wi-Fi de invitados aísla los equipos, así que no hay SSH desde el PC. El usuario ejecuta los comandos y pega la salida; los archivos se pasan con una memoria USB.
- La red corporativa del PC usa Fortinet con inspección SSL. Puede bloquear descargas desde el PC, pero no afecta al Raspberry en la red de invitados.

## Pasos exactos
1. **Internet en el Raspberry (portal cautivo):** abrir `http://neverssl.com` en su navegador, o `curl -I http://neverssl.com` y abrir la dirección de `Location:`.
2. **PanCanal:** copiar `FUENTE\PanCanal-Raspberry\` a una memoria USB y, en el Raspberry:
   ```bash
   ls /media/rpi/
   sudo bash /media/rpi/<NOMBRE>/PanCanal-Raspberry/conectar-pancanal.sh
   ```
   Si falla, **no repetir**. Recoger los registros (sección 5 de `DOCUMENTACION\Pasos_y_soluciones.md`) y dárselos a Claude.
3. **Comprobar si PanCanal aísla equipos:** desde Windows, también en PanCanal:
   ```powershell
   Test-NetConnection <IP_DEL_RASPBERRY> -Port 22
   ```
4. **NAS:** seguir los pasos 1 a 9 de la sección 2 de `DOCUMENTACION\Pasos_y_soluciones.md`. Si solo lo usará una persona, usar el cable directo de la sección 3 (`192.168.77.1` ↔ `192.168.77.2`, `bind interfaces only = yes`).

## Prompt sugerido
```text
Ayúdame con mi Raspberry Pi (Raspberry Pi OS, usuario rpi, Wi-Fi wlan0) en la red de la ACP.
Lee 07_REDES_Y_HARDWARE\02_Raspberry_Pi_Red_Corporativa_y_NAS\README.md y DOCUMENTACION\Pasos_y_soluciones.md.
Estado: el portal cautivo de la red de invitados ya funciona; esa red aísla a los equipos.
PanCanal es WPA2-Enterprise PEAP+MSCHAPv2; el script FUENTE\PanCanal-Raspberry\conectar-pancanal.sh
valida el certificado contra la huella de Windows. Con credenciales correctas no conectaba.
Te pego la salida de los comandos de diagnóstico de la sección 5: <pegar aquí>
Dime la causa y el siguiente paso. No me hagas repetir intentos de conexión (riesgo de bloqueo de cuenta).
```

## Decisiones de diseño y lecciones aprendidas
- **Nunca saltarse la validación del certificado de PanCanal.** Sin ella, una red falsa con el mismo nombre podría capturar la contraseña corporativa. El script obtiene el certificado sin enviar la contraseña (`ca_cert="probe://"` con un `wpa_supplicant` temporal) y lo compara con la huella SHA-1 del perfil de Windows.
- La contraseña queda en un perfil keyfile con permisos `600` (solo root), con `autoconnect-retries=2`, para no bloquear la cuenta. Si la conexión falla, el script desactiva el autoconectar y vuelve a la red anterior.
- Escapado: el usuario `DOMINIO\usuario` va en hexadecimal (`od -tx1`) en la conexión de prueba. En el keyfile, `\` se escribe como `\\`. Las pruebas de escapado hechas en línea alteraban las barras; hay que probar desde un archivo.
- El SSID distingue mayúsculas: **`PanCanal`**.
- `whoami` en Windows devuelve la cuenta local, **no** el usuario de PanCanal.
- No usar el PC como puente hacia el NAS, ni convertir el Raspberry en punto de acceso: va contra la política de seguridad. Para varias personas, el camino es TI.
- NAS:
  - SMB3 con cifrado obligatorio, sin invitados y sin NetBIOS (se entra por IP);
  - `hosts allow` y ufw limitados a la IP del PC (la subred es /20, unas 4000 direcciones);
  - `nofail` en fstab;
  - guardar `/root/.restic-pass` fuera del Raspberry.

## Cómo verificar que quedó bien
- PanCanal: `nmcli device status` muestra `wlan0` conectado a `PanCanal`, y `hostname -I` da una IP de la red corporativa.
- Alcance: `Test-NetConnection <IP> -Port 22` devuelve `TcpTestSucceeded : True` desde Windows.
- NAS:
  - `testparm -s` sin errores, con `hosts allow` mostrando la subred real (no el texto `$SUBRED`);
  - `\\IP\datos` abre con el usuario de Samba;
  - `sudo restic … snapshots` lista copias;
  - `smartctl -H` responde PASSED.
