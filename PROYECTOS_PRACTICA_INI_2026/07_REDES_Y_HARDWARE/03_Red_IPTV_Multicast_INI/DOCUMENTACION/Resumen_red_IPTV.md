# Red IPTV multicast de la División de Ingeniería (INI): resumen

Este resumen reúne lo que consta en tres fuentes. No se añadió nada que no esté en ellas.
- **(M)** Memoria de Claude `plan-tres-canales-iptv-ini.md`, del 04/09/2026, de la sesión `29563135-…` en `C:\Users\FABLAB\Downloads\kelly`. Esa transcripción ya no existe.
- **(S)** Sesión de Claude Code `C--WINDOWS-system32`, del 23/11/2026.
- **(G)** Guía `MANUAL/Guia_OBS_AutomationManager 1.docx`, «Manual de configuración y operación para la transmisión de televisión digital INI», versión 2.2.3, de Kelly Reyes, en la carpeta de la presentación del 09/12/2026. Incluye datos de la sección «Reproducir un canal en una pantalla» del README de OBS Automation Manager.

## 1. Arquitectura
- Antes: Raspberry Pi con scripts ejecutados a mano y acceso por escritorio remoto (VNC) (G).
- Ahora: sistema centralizado de IPTV (M, G):
  - **OBS Studio** prepara el video y el audio. Salida manual: FFmpeg personalizado, contenedor **MPEG-TS**, video **mpeg2video**, audio **MP2**, 10 000 Kbps, `udp://IP:PUERTO?pkt_size=1316`.
  - **OBS Automation Manager** (v1.7.1 en septiembre; **v2.2.3** en diciembre) se conecta a OBS por **WebSocket, puerto 4455**. Con el complemento **Source Record**, cada canal emite por separado a su propia dirección multicast.
  - La señal se distribuye por la red local con **UDP multicast**. Las **cajillas IPTV** reciben el canal asignado (en TV Player / TV Config) y lo muestran en los televisores por HDMI.

## 2. Plan de 1 a 3 señales (septiembre de 2026) (M)
- Pasar de **1 señal única a 3 canales**: **Institucional**, **Actividades y Comunidad** y **Operativo**.
- Recomendación: **un solo servidor potenciado** en lugar de ampliar la red de pantallas.
- Trámites: **Canal Desk** (solicitud de software OBS y de cajillas IPTV en TecDesk > Electrónica y Telecomunicaciones > Cable TV) y **TDNT-ST**.
- Colores de marca del Canal en los documentos: azul #003E6B y rojo #AE122A.
- Formato de entrega: el usuario pide siempre **PPTX + PDF**. El PPTX se hizo con python-pptx y el PDF se exportó con PowerPoint por COM (`$pres.SaveAs($dst, 32)`). **Esos archivos del plan no se encontraron en el PC** (la carpeta `C:\Users\FABLAB\Downloads\kelly` ya no existe).
- En la versión 2.2.3 de la guía, cada canal adicional necesita **su propia IP multicast** asignada por Redes (G).

## 3. Direcciones multicast de los canales
Lista que pegó el usuario el 23/11/2026 (S). Dice venir de la «pág. 8 del manual anterior»:

| Dirección | Nota en la lista del 23/11 |
|---|---|
| 230.2.1.36:8000 | INO 550 |
| 230.2.1.37:8000 | INI |
| 230.2.1.24 | Disponible. Puerto por confirmar |
| 230.2.1.25 | Disponible. Puerto por confirmar |
| 230.2.2.44:8000 | Canal y uso por confirmar |
| 230.2.1.31:8000 | Figura en la pág. 8 del manual anterior. Vigencia por confirmar |

Tabla de la guía v2.2.3, más reciente (G):

| Dirección | Canal o estado |
|---|---|
| 230.2.1.36:8000 | INO 550 |
| 230.2.1.37:8000 | INI 2 721 |
| 230.2.1.24:8000 | INIT (Topografía) |
| 230.2.1.25:8000 | INIE (falta equipo) |
| 230.2.2.44:8000 | INIO 721 |
| 230.2.1.31:8000 | INI 721 |

En TV Player se registra con `udp://` delante, por ejemplo `udp://230.2.1.36:8000` (G).

## 4. Ubicaciones (M, G)
| Ubicación | Estado según la guía (G) |
|---|---|
| Corozal Oeste, edificio 721 (ubicación principal, lobby) | 3 cajillas instaladas |
| Corozal, edificio 550 | 2 cajillas instaladas (2 televisores) |
| Corozal, edificio 676-B | 1 cajilla pendiente |
| Pedro Miguel, edificio 9212 (Cartografía) | 1 cajilla instalada |
| Pedro Miguel, edificio 79 (lobby de Geodesia) | 1 cajilla pendiente |
| Gamboa, edificio 89 | 1 cajilla pendiente |

## 5. «Tengo las IP para VLC pero no sale la imagen» (23/11/2026)
- El usuario preguntó por qué VLC no mostraba imagen con esas direcciones (S).
- **Claude no llegó a responder**: la sesión alcanzó el límite de uso de 5 horas. La sesión siguiente, del 24/11, quedó vacía.
- Los pasos que siguen **no son de esa sesión**. Son los que documentan la guía y el README de OBS Automation Manager:
  1. Para recibir **multicast** en VLC, la dirección lleva **`@`**: `udp://@230.2.1.37:8000`. Sin la `@`, VLC no se une al grupo y no recibe nada. En unicast se usa `udp://@:PUERTO`.
  2. Hay que forzar el demultiplexor **MPEG-TS**: `vlc.exe --demux=ts udp://@IP:PUERTO`, o en Preferencias (Mostrar todo) > Entrada/Códecs > Demuxers > MPEG-TS. Si no, VLC lo toma como MPEG-PS y muestra la pantalla negra con el contador de tiempo avanzando.
  3. Hay que confirmar que el canal esté **transmitiendo** (Producción > Transmitir en Manager) y que la URI coincida con la salida asignada.
  4. Para comprobar sin VLC que llegan paquetes, en PowerShell del receptor (con la IP y el puerto del canal):
     ```powershell
     $udp = New-Object System.Net.Sockets.UdpClient 8000
     $udp.JoinMulticastGroup([System.Net.IPAddress]::Parse("230.2.1.37"))
     $ep = New-Object System.Net.IPEndPoint([System.Net.IPAddress]::Any, 0)
     while ($true) { $b = $udp.Receive([ref]$ep); "Recibido $($b.Length) bytes de $ep" }
     ```
  5. Dentro de la misma subred, el multicast funciona con IGMP snooping. **Entre subredes u otros edificios**, el router necesita enrutamiento multicast (PIM). Si el emisor envía pero el receptor no recibe nada, es un ticket para **Redes**. Para multicast entre subredes, el README de Manager da como valores típicos **TTL 32** y **pkt_size 1316**; la guía dice que se completen «según Redes».
  6. Si tienes permisos de administrador, puedes autorizar VLC en el firewall de Windows para UDP entrante (`New-NetFirewallRule … -Program vlc.exe -Protocol UDP -Action Allow`).
