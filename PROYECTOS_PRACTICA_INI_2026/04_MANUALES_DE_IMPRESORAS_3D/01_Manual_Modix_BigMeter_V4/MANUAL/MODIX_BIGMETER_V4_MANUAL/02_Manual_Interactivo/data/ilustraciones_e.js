/* Ilustraciones educativas propias (prefijo e-) para los capítulos 30–35.
   Diagramas esquemáticos, no a escala. Se basan en la documentación de Modix y de Duet3D citada en cada capítulo.
   Colores: currentColor para trazos y textos; variables del tema con valor de respaldo. */

/* Vista superior: ejes, finales de carrera y sensores de la V4 IDEX */
MDX.ilus('e-finales-ubicacion', '<svg viewBox="0 0 760 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Vista superior esquemática de la BIG-Meter V4 IDEX con la viga X, los cabezales T0 y T1, los finales de carrera y los motores Z" font-family="inherit" font-size="13">' +
  /* marco y cama */
  '<g fill="none" stroke="currentColor" stroke-width="2">' +
  '<rect x="70" y="50" width="520" height="320" rx="8" stroke-opacity=".5"/>' +
  '<rect x="110" y="90" width="440" height="240" rx="4" fill="var(--surface-2,#e9ecef)" fill-opacity=".5" stroke-dasharray="6 4" stroke-opacity=".6"/>' +
  /* rieles X delantero y trasero */
  '<path d="M80 345 h500 M80 75 h500" stroke-width="4" stroke-opacity=".55"/>' +
  /* viga */
  '<rect x="236" y="62" width="34" height="296" rx="4" fill="var(--surface,#fff)"/>' +
  /* cabezales */
  '<rect x="212" y="232" width="82" height="58" rx="6" fill="var(--surface,#fff)"/>' +
  '<rect x="212" y="128" width="82" height="58" rx="6" fill="var(--surface,#fff)"/>' +
  /* flecha de movimiento de la viga (X) */
  '<path d="M300 400 h150 M300 400 l10 -6 M300 400 l10 6 M450 400 l-10 -6 M450 400 l-10 6"/>' +
  /* flecha de movimiento de cabezales (Y / U) */
  '<path d="M190 140 v140 M190 140 l-6 10 M190 140 l6 10 M190 280 l-6 -10 M190 280 l6 -10" stroke-opacity=".7"/>' +
  '</g>' +
  /* finales ópticos de horquilla (símbolo U) */
  '<g fill="none" stroke="var(--brand,#C71924)" stroke-width="3">' +
  '<path d="M224 334 v18 h16 v-18"/><path d="M224 68 v18 h16 v-18"/>' +
  '<path d="M286 270 v14 h14 v-14"/><path d="M286 166 v14 h14 v-14"/>' +
  '</g>' +
  /* BLTouch y detector de choque en T0 */
  '<circle cx="226" cy="246" r="6" fill="var(--info,#1F5FA8)"/>' +
  '<rect x="250" y="238" width="12" height="12" fill="var(--ok,#1A7F45)"/>' +
  /* motores Z en las esquinas */
  '<g fill="var(--surface,#fff)" stroke="currentColor" stroke-width="2"><circle cx="110" cy="90" r="13"/><circle cx="110" cy="330" r="13"/><circle cx="550" cy="330" r="13"/><circle cx="550" cy="90" r="13"/></g>' +
  '<g fill="currentColor" font-size="11" text-anchor="middle"><text x="110" y="94">Z1</text><text x="110" y="334">Z2</text><text x="550" y="334">Z3</text><text x="550" y="94">Z4</text></g>' +
  /* textos */
  '<g fill="currentColor">' +
  '<text x="330" y="36" text-anchor="middle" font-weight="700">ATRÁS</text>' +
  '<text x="330" y="432" text-anchor="middle" font-weight="700">FRENTE</text>' +
  '<text x="253" y="214" text-anchor="middle" font-size="11" transform="rotate(-90 253 214)">VIGA</text>' +
  '<text x="253" y="268" text-anchor="middle" font-weight="700">T0</text>' +
  '<text x="253" y="164" text-anchor="middle" font-weight="700">T1</text>' +
  '<text x="375" y="392" text-anchor="middle" font-size="12">La viga se mueve en X</text>' +
  '<text x="176" y="214" text-anchor="middle" font-size="12" transform="rotate(-90 176 214)">Cabezales: Y (T0) · U (T1)</text>' +
  '<text x="130" y="112" font-size="11">Z1 · Z-B-L</text><text x="130" y="318" font-size="11">Z2 · Z-F-L</text>' +
  '<text x="530" y="318" font-size="11" text-anchor="end">Z3 · Z-F-R</text><text x="530" y="112" font-size="11" text-anchor="end">Z4 · Z-B-R</text>' +
  '</g>' +
  /* rótulos de sensores */
  '<g fill="var(--brand,#C71924)" font-size="12" font-weight="700">' +
  '<text x="300" y="358">X-F-S</text><text x="300" y="66">X-B-S</text>' +
  '<text x="306" y="282">Y-S</text><text x="306" y="178">Y-1-S</text>' +
  '</g>' +
  /* leyenda */
  '<g font-size="12" fill="currentColor">' +
  '<text x="608" y="70" font-weight="700">Leyenda</text>' +
  '<path d="M610 84 v14 h14 v-14" fill="none" stroke="var(--brand,#C71924)" stroke-width="3"/><text x="632" y="96">Final óptico</text>' +
  '<circle cx="617" cy="118" r="6" fill="var(--info,#1F5FA8)"/><text x="632" y="122">BLTouch (T0)</text>' +
  '<rect x="611" y="136" width="12" height="12" fill="var(--ok,#1A7F45)"/><text x="632" y="147">Detector de</text><text x="632" y="162">choque (T0)</text>' +
  '<circle cx="617" cy="184" r="9" fill="none" stroke="currentColor" stroke-width="2"/><text x="632" y="188">Motor Z</text>' +
  '<path d="M610 206 h22" stroke="currentColor" stroke-width="4" stroke-opacity=".55"/><text x="638" y="210">Riel X</text>' +
  '<text x="608" y="250" font-size="11">X-F-S / X-B-S:</text><text x="608" y="265" font-size="11">soportes de la viga</text>' +
  '<text x="608" y="285" font-size="11">Y-S / Y-1-S:</text><text x="608" y="300" font-size="11">soporte del extrusor</text>' +
  '<text x="608" y="330" font-size="11" font-style="italic">Esquema, no a escala.</text><text x="608" y="345" font-size="11" font-style="italic">Posiciones y sentidos</text><text x="608" y="360" font-size="11" font-style="italic">de referencia: verificar</text><text x="608" y="375" font-size="11" font-style="italic">en la máquina.</text>' +
  '</g></svg>');

/* Flujo de respaldo, comparación y restauración */
MDX.ilus('e-respaldo-flujo', '<svg viewBox="0 0 760 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Flujo de respaldo, cambio, comparación y restauración de los archivos de la impresora" font-family="inherit" font-size="13">' +
  '<defs><marker id="e-rf-f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>' +
  '<g fill="var(--surface,#fff)" stroke="currentColor" stroke-width="2">' +
  '<rect x="10" y="30" width="160" height="96" rx="10"/>' +
  '<rect x="200" y="30" width="160" height="96" rx="10"/>' +
  '<rect x="390" y="30" width="160" height="96" rx="10"/>' +
  '<rect x="580" y="30" width="170" height="96" rx="10"/>' +
  '<path d="M665 170 l60 40 l-60 40 l-60 -40 z"/>' +
  '<rect x="390" y="176" width="170" height="80" rx="10" stroke="var(--danger,#B3121B)"/>' +
  '<rect x="200" y="176" width="160" height="80" rx="10"/>' +
  '<rect x="10" y="176" width="160" height="80" rx="10" stroke="var(--ok,#1A7F45)"/>' +
  '</g>' +
  '<g fill="none" stroke="currentColor" stroke-width="2" marker-end="url(#e-rf-f)">' +
  '<path d="M170 78 h26"/><path d="M360 78 h26"/><path d="M550 78 h26"/><path d="M665 126 v40"/>' +
  '<path d="M605 210 h-41"/><path d="M390 216 h-26"/><path d="M200 216 h-26"/>' +
  '<path d="M665 250 v40 h-575 v-30"/>' +
  '</g>' +
  '<g fill="currentColor" text-anchor="middle">' +
  '<text text-anchor="middle" x="90" y="54" font-weight="700">1 · Respaldar</text><text text-anchor="middle" x="90" y="76" font-size="12">Descargar /sys,</text><text text-anchor="middle" x="90" y="92" font-size="12">/macros y /filaments</text><text text-anchor="middle" x="90" y="110" font-size="12">+ versiones (M115)</text>' +
  '<text text-anchor="middle" x="280" y="54" font-weight="700">2 · Guardar</text><text text-anchor="middle" x="280" y="76" font-size="12">Nombre con fecha,</text><text text-anchor="middle" x="280" y="92" font-size="12">máquina y versión.</text><text text-anchor="middle" x="280" y="110" font-size="12">Repositorio interno</text>' +
  '<text text-anchor="middle" x="470" y="54" font-weight="700">3 · Cambio</text><text text-anchor="middle" x="470" y="76" font-size="12">Actualización,</text><text text-anchor="middle" x="470" y="92" font-size="12">calibración o</text><text text-anchor="middle" x="470" y="110" font-size="12">edición (técnico)</text>' +
  '<text text-anchor="middle" x="665" y="54" font-weight="700">4 · Comparar</text><text text-anchor="middle" x="665" y="76" font-size="12">Archivo actual frente</text><text text-anchor="middle" x="665" y="92" font-size="12">al respaldo con una</text><text text-anchor="middle" x="665" y="110" font-size="12">herramienta de texto</text>' +
  '<text text-anchor="middle" x="665" y="206" font-size="12" font-weight="700">¿Funciona</text><text text-anchor="middle" x="665" y="222" font-size="12" font-weight="700">bien?</text>' +
  '<text text-anchor="middle" x="582" y="202" font-size="12">No</text><text x="680" y="272" font-size="12" text-anchor="start">Sí</text>' +
  '<text text-anchor="middle" x="475" y="200" font-weight="700">5 · Restaurar</text><text text-anchor="middle" x="475" y="220" font-size="12">Técnico · misma máquina</text><text text-anchor="middle" x="475" y="236" font-size="12">y misma versión</text>' +
  '<text text-anchor="middle" x="280" y="200" font-weight="700">6 · Reiniciar</text><text text-anchor="middle" x="280" y="220" font-size="12">M115 · Initialization</text><text text-anchor="middle" x="280" y="236" font-size="12">G28 · primera capa</text>' +
  '<text text-anchor="middle" x="90" y="200" font-weight="700">7 · Registrar</text><text text-anchor="middle" x="90" y="220" font-size="12">Bitácora: fecha,</text><text text-anchor="middle" x="90" y="236" font-size="12">motivo y resultado</text>' +
  '<text text-anchor="middle" x="380" y="314" font-size="12" font-style="italic">Ilustración educativa. El manual no descarga ni sube archivos: el respaldo se hace en Duet Web Control.</text>' +
  '</g></svg>');

/* Jerarquía de firmware y software */
MDX.ilus('e-jerarquia-firmware', '<svg viewBox="0 0 760 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Relación entre RepRapFirmware en la Duet 2 WiFi, la tarjeta SD, el módulo WiFi, Duet Web Control, la pantalla PanelDue y la Duex 5" font-family="inherit" font-size="13">' +
  '<g fill="var(--surface,#fff)" stroke="currentColor" stroke-width="2">' +
  '<rect x="250" y="130" width="260" height="110" rx="12" stroke="var(--brand,#C71924)" stroke-width="3"/>' +
  '<rect x="250" y="290" width="260" height="76" rx="10"/>' +
  '<rect x="560" y="140" width="190" height="90" rx="10"/>' +
  '<rect x="560" y="20" width="190" height="90" rx="10"/>' +
  '<rect x="10" y="20" width="200" height="90" rx="10"/>' +
  '<rect x="10" y="150" width="200" height="70" rx="10"/>' +
  '<rect x="10" y="270" width="200" height="90" rx="10" stroke-dasharray="6 4"/>' +
  '</g>' +
  '<g fill="none" stroke="currentColor" stroke-width="2">' +
  '<path d="M380 240 v50"/><path d="M510 185 h50"/><path d="M655 140 v-30" stroke-dasharray="5 4"/>' +
  '<path d="M210 65 h20 v95 h20"/><path d="M210 185 h40"/><path d="M210 315 h20 v-95 h20"/>' +
  '</g>' +
  '<g fill="currentColor" text-anchor="middle">' +
  '<text text-anchor="middle" x="380" y="158" font-weight="700">Duet 2 WiFi</text><text text-anchor="middle" x="380" y="180">RepRapFirmware 3.5.3</text><text text-anchor="middle" x="380" y="200" font-size="12">Controla motores, calentadores,</text><text text-anchor="middle" x="380" y="216" font-size="12">sensores y ejecuta config.g</text><text text-anchor="middle" x="380" y="232" font-size="11">Versión: M115</text>' +
  '<text text-anchor="middle" x="380" y="312" font-weight="700">Tarjeta microSD</text><text text-anchor="middle" x="380" y="332" font-size="12">/sys (config.g) · /macros · /gcodes</text><text text-anchor="middle" x="380" y="350" font-size="12">/www (DWC) · /firmware · /filaments</text>' +
  '<text text-anchor="middle" x="655" y="166" font-weight="700">Módulo WiFi</text><text text-anchor="middle" x="655" y="186" font-size="12">Firmware propio</text><text text-anchor="middle" x="655" y="204" font-size="12">(3.5.1 según Modix)</text><text text-anchor="middle" x="655" y="220" font-size="11">Reinstalar: M997 S1</text>' +
  '<text text-anchor="middle" x="655" y="44" font-weight="700">Navegador</text><text text-anchor="middle" x="655" y="64" font-size="12">Duet Web Control</text><text text-anchor="middle" x="655" y="82" font-size="12">+ Endstops Monitor 3.5.0</text><text text-anchor="middle" x="655" y="98" font-size="11">(red autorizada)</text>' +
  '<text text-anchor="middle" x="110" y="44" font-weight="700">PanelDue 7i</text><text text-anchor="middle" x="110" y="64" font-size="12">Firmware propio</text><text text-anchor="middle" x="110" y="82" font-size="12">(3.5.2 según Modix)</text><text text-anchor="middle" x="110" y="98" font-size="11">Versión: botón Setup</text>' +
  '<text text-anchor="middle" x="110" y="178" font-weight="700">Duex 5</text><text text-anchor="middle" x="110" y="198" font-size="12">Sin firmware propio:</text><text text-anchor="middle" x="110" y="212" font-size="12">la gobierna la Duet</text>' +
  '<text text-anchor="middle" x="110" y="294" font-weight="700">Configuración Modix</text><text text-anchor="middle" x="110" y="314" font-size="12">config.g, home*.g, macros</text><text text-anchor="middle" x="110" y="332" font-size="12">Debe corresponder a la</text><text text-anchor="middle" x="110" y="348" font-size="12">versión del firmware</text>' +
  '<text text-anchor="middle" x="535" y="178" font-size="11">en la placa</text>' +
  '</g></svg>');

/* Cadena del paro de emergencia */
MDX.ilus('e-paro-cadena', '<svg viewBox="0 0 760 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Cadena del paro de emergencia: orígenes del paro, efecto en la Duet, lo que no se desconecta y la recuperación" font-family="inherit" font-size="13">' +
  '<defs><marker id="e-pc-f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="currentColor"/></marker></defs>' +
  '<g fill="var(--surface,#fff)" stroke="currentColor" stroke-width="2">' +
  '<rect x="10" y="20" width="210" height="44" rx="8"/><rect x="10" y="74" width="210" height="44" rx="8"/><rect x="10" y="128" width="210" height="44" rx="8"/><rect x="10" y="182" width="210" height="44" rx="8"/>' +
  '<rect x="280" y="80" width="190" height="90" rx="12" stroke="var(--brand,#C71924)" stroke-width="3"/>' +
  '<rect x="530" y="20" width="220" height="86" rx="10" stroke="var(--ok,#1A7F45)"/>' +
  '<rect x="530" y="128" width="220" height="98" rx="10" stroke="var(--danger,#B3121B)" stroke-dasharray="6 4"/>' +
  '<rect x="10" y="262" width="740" height="106" rx="10"/>' +
  '</g>' +
  '<g fill="none" stroke="currentColor" stroke-width="2" marker-end="url(#e-pc-f)">' +
  '<path d="M220 42 l58 50"/><path d="M220 96 l58 14"/><path d="M220 150 l58 -14"/><path d="M220 204 l58 -46"/>' +
  '<path d="M470 110 l58 -40"/><path d="M470 140 l58 30"/><path d="M375 170 v88"/>' +
  '</g>' +
  '<g fill="currentColor">' +
  '<text x="115" y="47" text-anchor="middle">Botón ES / ES-1 del panel</text>' +
  '<text x="115" y="101" text-anchor="middle">Botón de paro de la pantalla</text>' +
  '<text x="115" y="155" text-anchor="middle">DWC o comando M112</text>' +
  '<text x="115" y="209" text-anchor="middle">Detector de choque (M581 T0)</text>' +
  '<text x="375" y="112" text-anchor="middle" font-weight="700">Duet 2 WiFi</text><text x="375" y="134" text-anchor="middle">Paro de emergencia</text><text x="375" y="154" text-anchor="middle" font-weight="700">Estado «Halted»</text>' +
  '<text x="545" y="44" font-weight="700">Se detiene / apaga</text><text x="545" y="66" font-size="12">Todos los movimientos</text><text x="545" y="82" font-size="12">Motores y calentadores de la Duet</text><text x="545" y="98" font-size="12">La impresión en curso se pierde</text>' +
  '<text x="545" y="150" font-weight="700">NO se desconecta</text><text x="545" y="172" font-size="12">Fuente y red eléctrica</text><text x="545" y="188" font-size="12">Ventiladores permanentes</text><text x="545" y="204" font-size="12">Cama (controlador Autonics):</text><text x="545" y="220" font-size="12">verificar en la máquina</text>' +
  '<text x="30" y="286" font-weight="700">Recuperación</text>' +
  '<text x="30" y="308" font-size="12">1. Situación segura  →  2. Eliminar la causa (detector: separar la cama hasta que se apague su LED)</text>' +
  '<text x="30" y="330" font-size="12">3. Reiniciar: botón de reinicio, M999 o apagado y encendido  →  4. Revisar boquilla, sonda y cama</text><text x="30" y="352" font-size="12">5. Referencia G28 frente a la máquina</text>' +
  '</g></svg>');
