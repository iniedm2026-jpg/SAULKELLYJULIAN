# Raspberry Pi: portal cautivo, NAS y Wi-Fi corporativa (pasos y soluciones)

Resumen fiel de la sesión de Claude Code `D--raspberry` (12, 13 y 16/11/2026). Casi todo se resolvió con respuestas en el chat. El único archivo generado fue la carpeta `PanCanal-Raspberry`, que se guardó en una memoria USB (ver `FUENTE/`).

Equipo: Raspberry Pi con Raspberry Pi OS / Debian (usuario `rpi`), conectado por Wi-Fi (`wlan0`), y un PC con Windows y adaptador Wi-Fi USB (Linksys AE1200).

---

## 1. El portal cautivo no aparece en el Raspberry (12/11/2026)
**Problema:** en Windows, al conectarse a la red de invitados se abre sola la página de inicio de sesión; en el Raspberry no.

**Explicación:** Windows comprueba la conectividad y detecta el portal cautivo. Raspberry Pi OS / Debian normalmente no hace esa comprobación.

**Soluciones:**
1. **Con escritorio:** abrir en Chromium o Firefox una dirección **http** (no https), por ejemplo `http://neverssl.com`, `http://detectportal.firefox.com` o `http://captive.apple.com`. El portal intercepta la petición y redirige al inicio de sesión.
2. **Desde la terminal:** `curl -I http://neverssl.com`. Si responde 302/307, la cabecera `Location:` es la dirección del portal. Otra opción es abrir `http://<puerta de enlace>`, que se ve con `ip route | grep default`.
3. **Sin pantalla (solo SSH):** el portal autoriza la MAC/IP del equipo que inicia sesión. Opciones:
   - usar `lynx http://neverssl.com` en el Raspberry;
   - usar el Raspberry como proxy SOCKS desde Windows (`ssh -D 1080 usuario@IP_DEL_RASPBERRY`) y configurar Firefox con SOCKS v5 en `127.0.0.1:1080` y «Proxy DNS cuando se usa SOCKS v5».
4. **Aviso automático (opcional, NetworkManager en Bookworm o posterior):**
   ```bash
   sudo tee /etc/NetworkManager/conf.d/20-connectivity.conf <<'EOF'
   [connectivity]
   uri=http://nmcheck.gnome.org/check_network_status.txt
   interval=300
   EOF
   sudo systemctl restart NetworkManager
   nmcli networking connectivity check     # "portal" = falta iniciar sesión
   ```
5. Si no es un portal sino un **proxy con autenticación** (por GPO/WPAD en Windows), hay que configurar `http_proxy`/`https_proxy` con los datos que dé TI.

**Resultado:** el 13/11 el usuario confirmó que el Raspberry ya tenía internet.

---

## 2. NAS seguro en el Raspberry (guía del 12–13/11/2026)
Antes de empezar, Claude advirtió dos cosas:
- **Consultar con TI**: un servidor de archivos en la red de la empresa puede ir contra sus políticas. También conviene pedir una IP fija.
- La red de invitados puede **aislar a los equipos entre sí** (eso es lo que pasó, ver sección 3).

Hardware recomendado:
- Raspberry Pi 4 o 5 con fuente oficial;
- disco USB 3 (mejor SSD o con alimentación propia);
- **un segundo disco para las copias de seguridad**;
- Raspberry Pi OS Lite de 64 bits.

Pasos (comandos tal como se dieron, en orden):

**Paso 1. Datos:**
```bash
ip -4 addr | grep inet; lsblk -o NAME,SIZE,MODEL
SUBRED="10.20.30.0/24"; DISCO="/dev/sda"; USUARIO_NAS="juan"
```

**Paso 2. Sistema:**
```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y unattended-upgrades ufw fail2ban samba restic smartmontools parted
sudo dpkg-reconfigure -plow unattended-upgrades
```

**Paso 3. Firewall:**
```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from $SUBRED to any port 22 proto tcp
sudo ufw allow from $SUBRED to any port 445 proto tcp
sudo ufw --force enable
```

**Paso 4. Disco (borra todo su contenido):**
```bash
sudo wipefs -a $DISCO
sudo parted $DISCO --script mklabel gpt mkpart primary ext4 0% 100%
sudo mkfs.ext4 -L nas ${DISCO}1
sudo mkdir -p /srv/nas
UUID=$(sudo blkid -s UUID -o value ${DISCO}1)
echo "UUID=$UUID  /srv/nas  ext4  defaults,noatime,nofail,x-systemd.device-timeout=10  0  2" | sudo tee -a /etc/fstab
sudo systemctl daemon-reload && sudo mount -a && df -h /srv/nas
```
Con `nofail`, el Raspberry arranca aunque el disco no esté conectado. El cifrado LUKS quedó como opción.

**Paso 5. Usuarios sin consola y carpeta compartida:**
```bash
sudo groupadd nasusers
sudo useradd -M -s /usr/sbin/nologin -G nasusers $USUARIO_NAS
sudo smbpasswd -a $USUARIO_NAS
sudo mkdir -p /srv/nas/datos && sudo chown root:nasusers /srv/nas/datos && sudo chmod 2770 /srv/nas/datos
```

**Paso 6. Samba**, en `/etc/samba/smb.conf`. Primero se hace una copia del original en `smb.conf.original`.
- `[global]`:
  - `server min protocol = SMB3`
  - `server smb encrypt = required`
  - `map to guest = never`
  - `restrict anonymous = 2`
  - `hosts allow = 127.0.0.1 $SUBRED` y `hosts deny = 0.0.0.0/0`
  - `disable netbios = yes`, `smb ports = 445`
  - sin impresoras
  - registro en `/var/log/samba/log.%m`
- `[datos]`:
  - `path = /srv/nas/datos`, `valid users = @nasusers`
  - `force group = nasusers`, `create mask = 0660`, `directory mask = 2770`
  - papelera `vfs objects = recycle` (`.papelera`, con keeptree y versions)

Después:
```bash
testparm -s | head -20
sudo systemctl restart smbd
sudo systemctl disable --now nmbd
```

**Paso 7. Windows:** `\\IP_DEL_RASPBERRY\datos`, o `net use Z: \\IP\datos /user:<usuario> /persistent:yes`. Sin NetBIOS, el NAS no aparece en «Red»: se entra por la IP.

**Paso 8. Copias con versiones (restic, segundo disco en `/srv/backup`):**
```bash
sudo sh -c 'openssl rand -base64 32 > /root/.restic-pass && chmod 600 /root/.restic-pass'
sudo restic init -r /srv/backup/restic --password-file /root/.restic-pass
echo '0 2 * * * root restic -r /srv/backup/restic --password-file /root/.restic-pass backup /srv/nas -q && restic -r /srv/backup/restic --password-file /root/.restic-pass forget --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune -q' | sudo tee /etc/cron.d/nas-backup
```
Hay que guardar una copia de `/root/.restic-pass` **fuera del Raspberry**: sin ella no se pueden recuperar las copias.

**Paso 9. Salud del disco:** `sudo smartctl -H $DISCO`. Con algunos adaptadores USB hay que añadir `-d sat`. Debe responder PASSED.

**Opcional:** SSH solo con llave:
- en Windows: `ssh-keygen -t ed25519` y copiar la clave pública a `~/.ssh/authorized_keys`;
- en el Raspberry: `/etc/ssh/sshd_config.d/10-seguridad.conf` con `PasswordAuthentication no`, `PermitRootLogin no`, `KbdInteractiveAuthentication no` y `MaxAuthTries 3`;
- antes de cerrar la sesión actual, comprobar que se puede entrar desde otra ventana.

Regla general: **no exponerlo nunca a internet**. Para acceso remoto, usar una VPN.

---

## 3. El PC no llega al Raspberry (13/11/2026)
Datos del usuario:
- el Raspberry no tenía disco externo, solo la tarjeta SD (`mmcblk0`, 119 GB);
- su IP estaba en una subred **/20** (unas 4000 direcciones);
- desde Windows, `Test-NetConnection <IP> -Port 22` fallaba.

Diagnóstico en el Raspberry:
- `systemctl status ssh` → active (running);
- `ss -tlnp` → escucha en `0.0.0.0:22`;
- `ufw` no estaba instalado.

Conclusión: el Raspberry estaba bien.

Con `ipconfig`, el PC (Wi-Fi «tucanalonline») resultó estar en **la misma subred** que el Raspberry. Conclusión: la Wi-Fi de invitados tiene **aislamiento de clientes**. Los adaptadores `vEthernet` (Hyper-V) y `Ethernet 2` (VirtualBox) son virtuales y no influyen.

Respuesta a si el PC podía servir de puente para otros: **no**. El aislamiento también impide que otros lleguen al PC, y unir redes con un equipo propio va contra la política de seguridad.

Soluciones:
| Objetivo | Solución |
|---|---|
| NAS solo para el usuario | **Cable directo PC ↔ Raspberry** |
| NAS para varias personas | Pedir a TI un punto de red cableado o una red sin aislamiento, con IP fija |

Configuración del cable directo:
```bash
# Raspberry
sudo nmcli con add type ethernet ifname eth0 con-name nas-directo \
  ipv4.method manual ipv4.addresses 192.168.77.1/24 ipv4.never-default yes \
  ipv6.method disabled connection.autoconnect yes
```
En Windows (`ncpa.cpl` > Ethernet > IPv4):
- dejar «Obtener una dirección IP automáticamente»;
- en **Configuración alternativa**, poner `192.168.77.2/255.255.255.0`, sin puerta de enlace ni DNS. Así no se estropea la red corporativa por cable.

Para probar: `Test-NetConnection 192.168.77.1 -Port 22`.

En el NAS, usar `SUBRED="192.168.77.2"` y añadir en `[global]` `interfaces = lo eth0` y `bind interfaces only = yes`. El NAS queda en `\\192.168.77.1\datos`.

No se recomendó convertir el Raspberry en punto de acceso Wi-Fi propio: suele estar prohibido en una red corporativa.

---

## 4. Conectar el Raspberry a la Wi-Fi corporativa «PanCanal» (13/11/2026)
- Otros dispositivos no conectaban con las credenciales del usuario. Con `netsh wlan show profile name="PanCanal"` se comprobó lo siguiente:
  - **WPA2-Enterprise, PEAP**;
  - «802.1X auth credential: User credential»;
  - «Credentials configured: No», es decir, Windows usa la sesión del dominio.
- Por tanto, es posible conectarse con usuario y contraseña (PEAP + MSCHAPv2). Dos detalles:
  - el SSID es **`PanCanal`**, con P y C mayúsculas;
  - `whoami` devolvía la cuenta local de Windows, no el usuario de PanCanal.
- El perfil Wi-Fi exportado (`netsh wlan export profile`) da la huella SHA-1 de la CA de confianza. Ese certificado **no estaba guardado** en los almacenes de Windows: se aceptó en la primera conexión.
- Solución: el script `conectar-pancanal.sh`, guardado en la memoria USB en `F:\PanCanal-Raspberry` y copiado en `FUENTE/` de esta carpeta. El script:
  1. pide el usuario y la contraseña (esta dos veces);
  2. se conecta un momento a PanCanal **sin enviar la contraseña**, con un `wpa_supplicant` temporal y `ca_cert="probe://"`, para obtener la cadena de certificados del servidor;
  3. compara su SHA-1 con la huella de Windows y **se detiene si no coincide**, para protegerse de redes falsas;
  4. crea el perfil NetworkManager `/etc/NetworkManager/system-connections/PanCanal.nmconnection` (permisos 600, solo root), con prioridad 10 sobre la red de invitados;
  5. se conecta y muestra la IP; si falla, vuelve a la red anterior y desactiva el autoconectar.
- Advertencias que dio Claude:
  - no repetir los intentos muchas veces, porque se puede **bloquear la cuenta**;
  - al cambiar la contraseña de la empresa, volver a ejecutar el script;
  - no saltarse la validación del certificado;
  - no copiar el certificado ni la MAC del PC.

---

## 5. «Con usuario y contraseña correctos igual no conecta» (16/11/2026)
Claude pidió los registros para identificar la causa. **La sesión terminó sin respuesta del usuario**, así que la causa no se confirmó.
```bash
grep PRETTY /etc/os-release
nmcli -f NAME,TYPE,DEVICE connection show
sudo journalctl -u NetworkManager -u wpa_supplicant --since "-3h" --no-pager | grep -iE "eap|tls|ssl|cert|mschap|reason|authenti|pancanal" | tail -60
# un solo intento con registro detallado:
sudo busctl set-property fi.w1.wpa_supplicant1 /fi/w1/wpa_supplicant1 fi.w1.wpa_supplicant1 DebugLevel s debug
sudo nmcli --wait 60 connection up PanCanal
sudo journalctl -u wpa_supplicant --since "-3min" --no-pager | grep -iE "eap|tls|ssl|cert|mschap|fail|alert" | tail -80
sudo busctl set-property fi.w1.wpa_supplicant1 /fi/w1/wpa_supplicant1 fi.w1.wpa_supplicant1 DebugLevel s info
```

Cómo interpretar el registro:
| Pista | Causa | Qué hacer |
|---|---|---|
| `unsafe legacy renegotiation`, `unsupported protocol`, `alert … protocol version`, `handshake failure` | El servidor usa TLS antiguo y el Raspberry lo rechaza (común en Raspberry Pi OS reciente) | Ajuste en el Raspberry (no llegó a darse) |
| `CTRL-EVENT-EAP-TLS-CERT-ERROR`, `certificate verify failed` | Problema con el certificado del servidor | Revisar la configuración del certificado |
| `E=691` | Usuario o contraseña rechazados; casi siempre por el formato del usuario | Probar `usuario`, `DOMINIO\usuario` o el correo, con cuidado de no bloquear la cuenta |
| `E=647` / `E=649` | La cuenta no tiene permiso para Wi-Fi desde ese dispositivo | Hablar con TI |
| MSCHAPv2 correcto pero `EAP-FAILURE` | La red solo acepta dispositivos autorizados (p. ej. por MAC) | Pedir a TI que registren el Raspberry |
| Ningún `EAP` | Poca señal o SSID mal escrito | Revisar la señal y el nombre `PanCanal` |

Lectura de Claude: como **otros dispositivos tampoco conectaban** con esas credenciales, lo más probable es que la red **solo acepte equipos autorizados**. En ese caso la única vía es que TI autorice el Raspberry.
