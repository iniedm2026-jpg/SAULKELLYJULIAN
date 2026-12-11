# Notas de investigación — Software PreForm, diseño, flujo de impresión y conectividad

Capítulos: 15, 16, 17, 18, 19 y 32. Fecha de consulta de todas las fuentes: 2026-12-03.
Autor del bloque: equipo de contenido (bloque «software»). Equipo: Formlabs Form 3+ exclusivamente.

## 1. Fuentes leídas (todas respondieron HTTP 200 el 2026-12-03)

Manual oficial Form 3+ ES REV 01 (sept. 2023), §4.4 (conexión), §5.2 (impresión), §5.3 (acabado), §5.4 (gestión),
§6.5.1 (firmware), §7.1–7.4 (registros, restablecimiento, problemas). Manual Form 3+ EN REV 02 (sept. 2023) para los
nombres en inglés («select pause, then abort the print», «Tap the file name from the queue», «Dashboard logging»).

Artículos de formlabs.com/support usados (ver `referencias_software.json`): PreForm Release Notes, Firmware Release Notes,
Updating firmware SLA, Install PreForm Software, Opening PreForm, Opening a model in PreForm, Selecting a material,
Adjusting layer thickness, Selecting a printer, Moving and rotating, Creating multiple copies, Automatic layout settings (SLA),
Working with projects, Advanced support structure settings, How supports work, What are Supports V2, Reducing unsupported
minima, Preventing suction cups, Cupping blowout, Hollowing models, Model orientation best practices, Designing with PreForm
in mind, Design specifications (Form 3/Form 3B), Form 3 Design Guide PDF (marzo 2022), Summary panel, One-Click Print,
Sending a print job, Starting a remote print, Starting a print job on the touchscreen, Deleting a print job, Quick Start
Guide (Form 3/Form 3+), Print Settings Editor, Connecting SLA printers, Connectivity and security, Manually adding a printer,
Offline LAN (Windows), PreForm software issues, Diagnostic logs, Dashboard (overview, what is, adding printers, materials,
tracking, notifications, login via PreForm), Industrial investment casting (solo para el dato de IPA atrapado).

## 2. Hechos verificados clave

### PreForm (cap. 15–16)
- Versión más reciente publicada: **PreForm 3.65.1 (20-nov-2026)**; 3.65.0 (17-nov-2026). Fuente: Release Notes.
- Requisitos (formlabs.com/software/preform y tech-specs): Windows 10 64 bits (versión 1809) o posterior, ARM no compatible;
  macOS 13 o posterior (Apple Silicon e Intel tienen descargas separadas desde 3.63.0); OpenGL 2.1; runtime C++ de Microsoft
  (Windows); 4 GB RAM (8 GB recomendados). No se publican CPU, GPU ni disco.
- DISCREPANCIA: el artículo «Installing PreForm software» aún dice «macOS 10.12 or higher»; las notas 3.56.0 dicen
  «You now require macOS 13 or higher». Se usa el dato más reciente (macOS 13) y se cita la discrepancia.
- Formatos que abre (Opening a model): FORM, FPS, STL, OBJ, 3MF, STEP/STP/STPZ, SLDPRT/SLDASM, PRT/ASM (Creo), JT,
  CATPart/CATProduct, IPT/IAM, 3DM. El manual Form 3+ (2023) solo menciona STL y OBJ (versión antigua).
- Import Folder (3.43+), ensamblajes con «Separate models» (3.52.0+), proyectos multi-build (3.62.0+), árbol de
  operaciones de modelo (3.65.0+), cortes en X/Y/Z en Slicer y conmutador del estimador de tiempo (3.52.1), estimador de
  costo SLA (3.54.0), herramienta de medida (3.53), Supports V2 (3.54.0), Edge Offset Distance 0–1.5 mm (3.64.0),
  hollowing (3.41.0), «Print Now?» con confirmación de plataforma (Form 3 y posteriores, PreForm 3.29+).
- Bonjour: el manual (2023) exige Bonjour en Windows; las notas 3.58.1 (23-abr-2026) eliminan la dependencia:
  «When using PreForm 3.58.0 or later, Bonjour-related troubleshooting steps are no longer needed.» Se citan ambas.
- Compatibilidad con Form 3/3+: notas 3.52.1 «Form 3/3+: compatible with firmware version 1.19.7 and later»;
  3.56.1 corrige herramientas Layout para Form 3/3B/3+/3B+; 3.50.0 añade Grey V4.1 a 25 y 160 µm para la generación Form 3.
- Funciones NO verificadas para Form 3+ / exclusivas de otras: Z-Bleed Compensation (Form 4/4L, 3.55.0); parámetros del
  Print Settings Editor que solo figuran en la sección Form 4 (Cup Mitigation Enabled, Custom Peel, Custom Squish, Coarse Early
  Layers, Scrape Routine, Resin Viscosity); Supports V2: todas las notas lo vinculan a ajustes de Form 4/4L y Form Studio 1,
  ninguna a la generación Form 3 → «pendiente de confirmar en PreForm con la Form 3+ seleccionada».
  Fuse (SLS) usa Pack/Fill Build Chamber, no aplica.
- One-Click Print: artículo oficial existe (pasos: Job Info › Job Setup › One-Click Print › Set up your print › Upload Job),
  sin versión ni impresoras indicadas → «si está disponible en su versión».
- Print Now solo si la impresora está «Ready to Print» y cartucho y tanque coinciden con la resina del trabajo; si no,
  Upload to Queue (Sending a print job).

### Diseño (cap. 17) — Design specifications (Form 3/Form 3B) y Form 3 Design Guide (marzo 2022)
Condiciones: Clear Resin, 100 µm, Form 3; «minimum features are not guaranteed».
Pared soportada 0.2 mm; pared no soportada 0.2 mm; voladizo horizontal máx. 5.0 mm (deformación desde 1 mm según PDF);
ángulo mínimo de voladizo 10° (pieza 35 × 10 × 3 mm); puente máx. 29 mm (viga 5 × 3 mm); alambre vertical 0.2 mm (7 mm de
alto) a 1.5 mm (30 mm); relieve 0.1 mm; grabado 0.15 mm; holgura 0.5 mm; orificio 0.5 mm; drenaje 2.5 mm.
PDF: lavar paredes delgadas y alambres el menor tiempo posible (el IPA los hincha/debilita); drenaje «not entirely necessary
when using a Form 3 printer» pero recomendado (la web dice que sin él la pieza puede atrapar resina o aire).
Material: páginas de material (Tough 1000, FR, Rigid 10K) citan 1.0 mm de pared para Form 3/Form 4; FR: 3 mm para
clasificación al fuego → el capítulo remite a cap. 12–14.
Volumen de impresión: manual Form 3+ 145 × 145 × 185 mm; artículo «Designing with PreForm in mind» indica
145 × 145 × 193 mm para «Form 3 and Form 3B» → discrepancia citada; se usa el manual.
Ventosa (Preventing suction cups): cavidad hacia arriba atrapa aire contra el tanque; girar la abertura hacia abajo o a
5–15°; Show Cups (Alt+2 / Option-2) resalta en amarillo. Mínimos: Show Minima (Alt+1 / Option-1) en rojo; «Support All
Minima» desde 3.32.0; las advertencias no bloquean el envío.
Orientación (Model orientation): 45° autosoportado para material rígido; secciones grandes cerca de la plataforma;
evitar uniones de ramas; en LFS (Form 3/3L) orientar hacia el lado del mezclador reduce el recorrido de la LPU en X.
IPA atrapado: «any remaining liquid can cause vapor in burnout and lead to shell cracking» (contexto fundición).

### Tiempo (cap. 18)
- «Prints with a 25 micron layer thickness take roughly four times as long as prints with a 100 micron layer thickness.»
- Summary panel (SLA): Total Print Cost excluye la resina de llenado del tanque; Model Cost; Support & Raft Cost.
- Mini Rafts ahorran tiempo y resina pero pueden requerir más soporte; Full Raft para piezas < 30 mm.
- Ejemplo del blog de hollowing (Form 4, no Form 3+): 228.90 mL → 51.88 mL (77 %); se cita solo como ilustración de orden de magnitud
  y se aclara que es otra impresora.
- No se encontraron tiempos oficiales de la Form 3+ por pieza → todos los tiempos se dejan como «estimación de PreForm, pendiente».

### Conectividad, firmware y Dashboard (cap. 32)
- Manual §4.4: USB, Ethernet RJ-45 10/100/1000, Wi-Fi 802.11 b/g/n 2.4/5 GHz WPA/WPA2; IP manual: Settings › Wi-Fi o
  Ethernet › Manual IP ON; campos IP address, subnet mask, default gateway, name server.
- Connecting SLA printers: Wi-Fi: icono de engranaje › Connectivity › Wi-Fi › Use Wi-Fi ON. IP manual Ethernet: › Connectivity ›
  Ethernet › Manual IP Settings › Use Manual IP. (El manual 2023 nombra «icono de la llave inglesa» para Settings → discrepancia
  de icono, pendiente de confirmar en la pantalla.)
- Connectivity and security: PreForm‑impresora: puerto 35; Dashboard: 443 (HTTPS); descubrimiento mDNS; NTP UDP 123;
  devices.formlabs.com:7422 (en despliegue); dominios api.formlabs.com, gateway.formlabs.com, updates.formlabs.com,
  telemetry.formlabs.com, etc. Datos de rendimiento solo si se habilitan en la pantalla; PreForm: «Help › Help Improve PreForm».
- Firmware: Form 3/Form 3+ **2.5.6 (24-mar-2026)**, «Compatible with PreForm 3.33.0 and later». Ruta: Settings › System ›
  Firmware Update. Manual por PreForm: Edit Job Setup › impresora › Firmware Update › Update (o Upload File) › Continue en la
  pantalla; reinicio en 30 s. Archivo `.formware2`.
- Dashboard: registro Form 3 generación: Settings › Connectivity › Register to Dashboard › Register → código de 4 caracteres →
  Dashboard › Printers › + Add Printer. Dashboard Logging: Settings › Connectivity › Dashboard Logging. LAN sin internet no basta.
  Remote Printing: Settings › Connectivity › Remote Printing. Notificaciones: My Account › Notifications (SMS/Email; Print Started,
  Print Finished, Print Error, Print Aborted, Print Interruption, Resin Low < 250 mL; máx. 7 de error por impresión).
- Diagnóstico: Settings (llave) › System › Upload Diagnostic Info; PreForm: Edit Job Setup › serie › Download Logs (FORMLOGS);
  PreForm: Help › Open Log Directory (log.txt). Restablecimiento de fábrica borra los registros (manual §7.2).
- Cola: icono de cola › trabajo › Delete; almacenamiento: Settings › System › Printer Details › Storage.

## 3. Decisiones editoriales
- Política informática: el capítulo 32 indica que registrar en Dashboard, activar Remote Printing, telemetría y Wi-Fi requieren
  autorización de la unidad de TI de la ACP; no se dan pasos de configuración de adaptadores de Windows ni comandos.
- Imágenes descartadas tras verlas: hero de PreForm (muestra Form 4), proyectos y hollowing (Job Setup con Form 4/Grey V5),
  escena 3D (Fuse 1), duplicados (línea de tiempo recortada, bloqueo de rotación, mínimos) y dos capturas con correos de
  personas visibles.
- Las ilustraciones de diseño de Formlabs (321 px) se usan como iconos de referencia junto a ilustraciones SVG propias.

## 4. Pendientes para el laboratorio
- Versión de PreForm instalada y nombres exactos de menús en esa versión (Job Setup, Supports, Slicer).
- Disponibilidad de Supports V2, One-Click Print y opciones del Print Settings Editor con la Form 3+ seleccionada.
- Versión de firmware de la Form 3+ del laboratorio e icono del menú Settings (engranaje o llave).
- Estimaciones reales de PreForm (tiempo, volumen) para las piezas tipo del laboratorio (cap. 18).
- Autorización de TI: red cableada o Wi-Fi, registro en Dashboard, Remote Printing, telemetría.
