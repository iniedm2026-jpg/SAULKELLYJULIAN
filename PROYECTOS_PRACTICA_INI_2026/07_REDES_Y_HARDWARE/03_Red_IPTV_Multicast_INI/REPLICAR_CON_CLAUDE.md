# Replicar o continuar con Claude: red IPTV multicast de INI

## Contexto mínimo
La División de Ingeniería emite su televisión digital interna con OBS Studio y OBS Automation Manager (WebSocket 4455, complemento Source Record). La señal va por **UDP multicast**, en MPEG-TS (mpeg2video + MP2), a cajillas IPTV conectadas a televisores. Cada canal tiene su IP multicast (230.2.x.x:8000). En septiembre de 2026 se planificó pasar de 1 a 3 canales con un solo servidor potenciado.

## Requisitos del equipo
- Windows 10 con OBS Studio 28 o posterior y OBS Automation Manager 2.2.3 en el equipo emisor; VLC en un PC receptor para hacer pruebas.
- La instalación de software pasa por **Canal Desk**, y las cajillas por TecDesk > Electrónica y Telecomunicaciones > Cable TV. Las IP multicast y el enrutamiento entre edificios los da **Redes**.
- Para documentos: python-pptx (con `py -m pip`; el proxy corporativo puede bloquear pip) y PowerPoint, para exportar a PDF por COM. No hay LibreOffice ni pandoc.
- El disco C: está casi lleno: trabaja en `D:\ClaudeTemp\<proyecto>`.

## Pasos exactos
1. **Probar un canal en un PC:**
   ```powershell
   & "C:\Program Files\VideoLAN\VLC\vlc.exe" --demux=ts udp://@230.2.1.37:8000
   ```
2. **Si no hay imagen, comprobar que llegan paquetes** (sin instalar nada):
   ```powershell
   $udp = New-Object System.Net.Sockets.UdpClient 8000
   $udp.JoinMulticastGroup([System.Net.IPAddress]::Parse("230.2.1.37"))
   $ep = New-Object System.Net.IPEndPoint([System.Net.IPAddress]::Any, 0)
   while ($true) { $b = $udp.Receive([ref]$ep); "Recibido $($b.Length) bytes de $ep" }
   ```
   - Si no llega nada, revisa que el canal esté en **Transmitir**, en Producción de Manager.
   - Si estás en otro edificio o subred, pide a Redes el enrutamiento multicast (PIM).
3. **Agregar un canal:** pide a Redes una IP multicast y un puerto nuevos. En Manager: Producción > Nuevo Canal > URL `udp://IP:PUERTO`, con TTL y pkt_size según Redes. Registra la misma URI en TV Player de la cajilla.
4. **Generar documentos del plan** (PPTX + PDF): python-pptx para el PPTX y, para el PDF, PowerPoint por COM:
   ```powershell
   $ppt = New-Object -ComObject PowerPoint.Application
   $pres = $ppt.Presentations.Open("D:\ruta\plan.pptx", $true, $false, $false)
   $pres.SaveAs("D:\ruta\plan.pdf", 32); $pres.Close(); $ppt.Quit()
   ```

## Prompt sugerido
```text
Trabajo con la red IPTV de la División de Ingeniería (Canal de Panamá): OBS Studio + OBS Automation
Manager 2.2.3 (WebSocket 4455, Source Record), salida MPEG-TS por UDP multicast a cajillas IPTV.
Lee 07_REDES_Y_HARDWARE\03_Red_IPTV_Multicast_INI\README.md y DOCUMENTACION\Resumen_red_IPTV.md
(tabla de IP multicast 230.2.x.x:8000 y ubicaciones: 721 y 550 Corozal, 9212 Pedro Miguel; pendientes
676-B, 79 y Gamboa 89). Usa la marca del Canal (azul #003E6B, rojo #AE122A) y entrega siempre
PPTX + PDF (python-pptx y PowerPoint por COM con SaveAs(...,32)); nombres de archivo en ASCII.
Necesito: <p. ej. diagnosticar por qué VLC no muestra el canal 230.2.1.37:8000 / actualizar el plan de 3 canales>
```

## Decisiones de diseño y lecciones aprendidas
- **Un solo servidor potenciado** para 3 canales, en lugar de ampliar la red de pantallas (plan de septiembre de 2026).
- Cada canal adicional necesita **su propia IP multicast** asignada por Redes.
- En VLC, el multicast exige **`udp://@IP:PUERTO`**. Sin `--demux=ts`, VLC puede tomar el flujo como MPEG-PS y mostrar la pantalla negra.
- Entre edificios, el multicast depende del enrutamiento de Redes (PIM). Mientras tanto, el unicast directo a la IP del receptor funciona.
- Documentos (memoria del 04/09/2026):
  - entrega siempre el par **PPTX + PDF**;
  - usa **nombres de archivo en ASCII**: un nombre con tildes generó un archivo duplicado;
  - escribe los textos con tildes y ñ desde el principio, porque corregirlos después con expresiones regulares falla tras `\n`;
  - `ExportAsFixedFormat` falla por la conversión de tipos: usa `SaveAs(…, 32)`.
- La sesión del 23/11/2026 quedó sin respuesta por el límite de uso. Si se retoma, empieza por el paso 2 (comprobar si llegan paquetes).

## Cómo verificar que quedó bien
- VLC muestra imagen y audio con `udp://@IP:PUERTO`, y el oyente de PowerShell muestra «Recibido N bytes».
- En la cajilla, Live TV muestra el canal con imagen, audio y al menos dos cambios de contenido si el canal está en rotación (criterio de la guía).
- Los PDF generados se abren y coinciden con el PPTX. Para revisarlos, se renderizan las diapositivas con `$sl.Export($png, "PNG", 1400, 788)`.
