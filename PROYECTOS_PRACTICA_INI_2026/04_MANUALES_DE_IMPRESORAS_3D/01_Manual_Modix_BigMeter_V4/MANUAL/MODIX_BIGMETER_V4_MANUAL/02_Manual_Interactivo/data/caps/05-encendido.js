/* Capítulo 5 · Encendido y apagado.
   Fuentes: Power Supply & Cable Management (V4), Safety (V4), Safety and Warning Symbols, Bed Heater Configuration (V4),
   V4 Printer commissioning, V4 General Macros Guide, Tech Specs Gen4; docs.duet3d.com (Duet 2 WiFi, PanelDue).
   Modix no publica un orden de activación de los interruptores de la BIG-Meter: no se inventa; se marca {VERIFICAR}.
   La secuencia de apagado es una propuesta {ACP}. */
MDX.cap({
  id: 'encendido',
  n: 5,
  t: 'Encendido y apagado',
  icon: 'power',
  resumen: 'Conexión eléctrica de la BIG-Meter V4 (cinco cables, tomas independientes y PDU), interruptores y controles, comprobaciones al encender (LED de la Duet, BLTouch, pantalla y controlador de la cama), apagado seguro, SAI opcional y recuperación tras un corte de energía.',
  aut: 'MIXTO',
  portada: 'E112',
  secs: [
    {
      id: 'condiciones', t: 'Condiciones del lugar antes de encender', aut: 'OPERADOR', b: [
        ['ul', [
          'Detección de humo y llama operativa en el local. {MODIX}',
          'Tomas eléctricas cerca de la impresora y fácilmente accesibles, lejos de material inflamable. {MODIX}',
          'Zona de trabajo despejada: nada guardado dentro de la impresora ni sobre la tapa. {MODIX}',
          'Temperatura ambiente compatible con la electrónica: la PanelDue admite como máximo 50 °C de ambiente. {DUET}',
          'Humedad y polvo controlados, especialmente para el filamento. Ver [Condiciones de operación en Panamá](#/cap/mant-plan). {ACP}',
        ]],
        ['av', 'info', 'La configuración del local (climatización, extracción, ubicación de extintores) debe acordarse con Seguridad Ocupacional y Mantenimiento de la ACP. {ACP}'],
      ]
    },
    {
      id: 'alimentacion', t: 'Alimentación: cables, tomas y PDU', aut: 'TECNICO', b: [
        ['p', 'La guía de Modix indica que la **BIG-Meter usa cinco cables de alimentación**. En la PDU se identifican como **fuente de alimentación**, **puesta a tierra** y **calentadores de cama 1, 2 y 3**. {MODIX}'],
        ['fig', 'E112', 'Conexiones de la BIG-Meter en la PDU: calentadores 1, 2 y 3, puesta a tierra y fuente de alimentación (imagen de Modix).'],
        ['tabla', ['Regla', 'Fuente'], [
          ['Cada cable va a una toma con protección de **15 A o más**.', '{MODIX}'],
          ['**No conectar todos los cables a una regleta**; no usar ladrones ni derivaciones.', '{MODIX}'],
          ['No conectar a tomas sin puesta a tierra.', '{MODIX}'],
          ['Usar solo los cables y conectores suministrados con la impresora.', '{MODIX}'],
          ['Con PDU, los cables pueden ir a cualquier toma de la PDU; la PDU se conecta a la toma de pared (NEMA L6-30P en Norteamérica).', '{MODIX}'],
          ['Etiquetas de color en ambos extremos de cada cable y en la PDU para saber qué alimenta cada uno.', '{MODIX}'],
        ], 'Reglas de conexión'],
        ['figs', [
          ['E133', 'Cables conectados a la PDU (imagen de Modix).'],
          ['E109', 'Prohibido: regletas o enchufes múltiples.'],
          ['E152', 'Etiquetas de color en los cables de la PDU.'],
        ]],
        ['av', 'peligro', 'La conexión y desconexión de cables de alimentación para trabajos de mantenimiento corresponde al técnico autorizado. Recordar la calcomanía de **energía almacenada**: esperar 1 minuto antes de desconectar el cable de la fuente. {MODIX} {TEC}'],
        ['pendiente', 'PDU y tomas del equipo de la ACP con las etiquetas de color visibles.'],
      ]
    },
    {
      id: 'interruptores', t: 'Interruptores y controles de encendido', aut: 'OPERADOR', b: [
        ['p', 'Según la documentación de Modix, la BIG-Meter V4 tiene estos elementos de encendido y control:'],
        ['tabla', ['Elemento', 'Ubicación', 'Documentación'], [
          ['Interruptor frontal', 'Cubierta del botón de paro, junto a la pantalla abatible.', '«Botón de encendido/apagado de fácil acceso». Cableado junto con el interruptor de la caja electrónica (esquema «front switch wiring»). {MODIX}'],
          ['Interruptor de la caja electrónica', 'Caja electrónica (calcomanías Power On / Power Off).', 'El ventilador de la tapa de la caja se conecta en el conector del interruptor principal. {MODIX}'],
          ['Controlador Autonics y sus interruptores', 'Caja de control de la cama (calcomanías Power On / Power Off y peligro eléctrico).', 'Muestra la temperatura ambiente en cuanto recibe tensión de red; los interruptores habilitan las zonas o calentadores. {MODIX}'],
          ['PDU', 'Parte trasera de la impresora.', 'Distribuye la toma de pared a los cinco cables. {MODIX}'],
        ], 'Controles de encendido'],
        ['av', 'advertencia', 'Modix **no publica** un orden de activación de los interruptores para la BIG-Meter, ni la relación exacta entre el interruptor frontal y el de la caja electrónica. Este manual **no inventa** un orden. El técnico autorizado debe comprobar en el equipo de la ACP qué circuito acciona cada interruptor, cuántos interruptores tiene la cama y cuál es la secuencia adecuada, y registrarlo en [Datos por verificar](#/verificar). {VERIFICAR}', 'Orden de activación no documentado'],
        ['figs', [
          ['E111', 'Interruptor basculante de encendido (imagen de la guía Power Supply V4).'],
          ['E31', 'Esquema de conexión del interruptor frontal y del interruptor de la caja electrónica (Modix).'],
          ['E159', 'Controlador Autonics de la cama con los interruptores de zona encendidos (imagen de Modix).'],
        ]],
        ['pendiente', 'Interruptor frontal, interruptor de la caja electrónica y caja de control de la cama del equipo de la ACP, con su rotulación I/O.'],
      ]
    },
    {
      id: 'verificaciones', t: 'Qué debe verse al encender', aut: 'OPERADOR', b: [
        ['p', 'Modix describe esta **prueba de encendido**. Es la forma de confirmar que el equipo arrancó correctamente: {MODIX}'],
        ['ilus', 'a-secuencia-encendido', 'Fases documentadas: conexión, encendido y comprobaciones de arranque (el orden de los interruptores no está documentado). {ILUS}'],
        ['tabla', ['Elemento', 'Indicación correcta', 'Si no ocurre'], [
          ['Placa Duet 2 WiFi', 'LED **amarillo, rojo y azul** encendidos en la parte superior derecha de la placa.', '[No enciende](#/diagnostico/no-enciende)'],
          ['BLTouch y LED del extrusor', 'Se iluminan al encender.', '[Falla del BLTouch](#/diagnostico/bltouch-falla)'],
          ['BLTouch en reposo', 'Pin retraído y **LED rojo fijo**. Si el pin queda desplegado y el LED apagado, reiniciar y comprobar que el pin sube y baja. LED azul o rojo intermitente: posible problema de cableado.', '[El BLTouch no se despliega](#/diagnostico/bltouch-no-despliega)'],
          ['Pantalla PanelDue', 'Se enciende y muestra la pantalla de arranque de Duet3D.', '[Problemas de pantalla](#/diagnostico/pantalla)'],
          ['Módulo WiFi', 'El LED azul parpadea al buscar la red y queda fijo al conectarse. {DUET}', '[WiFi](#/diagnostico/wifi)'],
          ['Controlador de la cama', 'Muestra la temperatura ambiente (en rojo).', '[La cama no calienta](#/diagnostico/cama-no-calienta)'],
        ], 'Prueba de encendido'],
        ['figs', [
          ['E103', 'LED amarillo, rojo y azul de la Duet al encender.'],
          ['E134', 'LED del cabezal encendidos tras la prueba de encendido (imagen de Modix).'],
          ['E158', 'Controlador Autonics: temperatura actual (rojo) y objetivo (verde).'],
        ]],
        ['diag', 'no-enciende'],
        ['diag', 'duet-no-responde'],
      ]
    },
    {
      id: 'procedimiento-encendido', t: 'Procedimiento de encendido para uso diario', aut: 'OPERADOR', b: [
        ['p', 'Procedimiento propuesto por la ACP con base en las indicaciones de Modix. Los pasos marcados {VERIFICAR} se completarán cuando el técnico confirme el comportamiento del equipo. {ACP}'],
        ['pasos', [
          { t: 'Inspección visual', d: 'Comprobar que no hay objetos dentro de la impresora, que las puertas y la tapa están en buen estado y que los cables no están dañados ni tensos.', img: 'E143' },
          { t: 'Comprobar la cama y los cabezales', d: 'La superficie PEI debe estar limpia y sin piezas. Los cabezales no deben estar apoyados sobre la cama.' },
          { t: 'Confirmar la alimentación', d: 'Los cinco cables deben estar conectados a la PDU o a sus tomas. Si algún cable está desconectado, avisar al técnico: el operador no reconecta cables. {TEC}', img: 'E112' },
          { t: 'Encender', d: 'Accionar los interruptores en el orden definido para el equipo de la ACP. {VERIFICAR}', img: 'E111', av: ['advertencia', 'Mantener las manos fuera del área de movimiento: algunos dispositivos pueden moverse al arrancar (por ejemplo, el pin del BLTouch).'] },
          { t: 'Comprobar el arranque', d: 'LED de la Duet, BLTouch con LED rojo fijo, pantalla de arranque de Duet3D y temperatura ambiente en el controlador de la cama.', img: 'E103' },
          { t: 'Conectar Duet Web Control (opcional)', d: 'Desde un equipo autorizado de la red local. Ver [Duet Web Control](#/cap/dwc/acceso).' },
          { t: 'Referenciar los ejes', d: 'Ejecutar «Home All» en la pantalla o en DWC antes de cualquier movimiento. En la V4 la referencia X-Y está en la **esquina delantera izquierda**. {MODIX}', av: ['precaucion', 'Si algo bloquea el movimiento, pulsar STOP o accionar el interruptor principal, como indica Modix.'] },
          { t: 'Registrar', d: 'Anotar en la bitácora la fecha, el operador y cualquier anomalía.' },
        ]],
        ['cmd', 'G28', 'Referencia de todos los ejes (Home All).'],
        ['guia', 'encender'],
        ['check', 'enc-diario', [
          'Interior y superficie de impresión libres.',
          'Cables de alimentación conectados y sin daños.',
          'LED de la Duet encendidos.',
          'BLTouch con LED rojo fijo y pin retraído.',
          'Pantalla operativa y sin mensajes de error.',
          'Controlador de la cama mostrando la temperatura ambiente.',
          'Referencia de ejes completada sin ruidos anormales.',
        ]],
      ]
    },
    {
      id: 'cama', t: 'Calentar la cama: controlador Autonics', aut: 'OPERADOR', b: [
        ['p', 'En la BIG-Meter la cama se calienta con corriente alterna y la gobierna un **controlador PID Autonics independiente** de la Duet. El controlador viene preconfigurado de fábrica y Modix **no recomienda** cambiar su configuración. {MODIX}'],
        ['pasos', [
          { t: 'Leer la temperatura actual', d: 'El número rojo (PV) es la temperatura actual de la cama.', img: 'E158' },
          { t: 'Fijar la temperatura objetivo', d: 'Con las flechas ↑↓ se ajusta el número verde (SV). Modix aconseja fijar **5 °C más** que la temperatura deseada porque el sensor está bajo la placa gruesa (por ejemplo, 65 °C para imprimir a 60 °C); con cama magnética, 3–5 °C adicionales. Mantener pulsadas las flechas más de 2 s cambia el valor más rápido.' },
          { t: 'Guardar', d: 'Pulsar MODE para guardar el valor.' },
          { t: 'Encender las zonas o calentadores', d: 'Con los interruptores de la caja de control. En un calentador de dos zonas, Modix recomienda calentar con ambas y, si se desea, apagar la exterior al alcanzar la temperatura. El número de interruptores del equipo de la ACP debe verificarse. {VERIFICAR}', img: 'E159' },
        ]],
        ['av', 'advertencia', 'No superar **110 °C** (límite de las especificaciones Gen4 con cerramiento). La guía del calentador menciona 120 °C como máximo absoluto; ver la discrepancia en [Especificaciones](#/cap/especificaciones/cama). Los menús internos del controlador (PAr1, PAr2, autoajuste) son tarea del técnico. {TEC}'],
        ['av', 'info', 'Como la cama no la controla la Duet, los comandos de temperatura de cama del G-code (`M140`, `M190`) podrían no tener efecto real sobre ella en este equipo. {VERIFICAR}', 'Temperatura de la cama en el G-code'],
        ['cmd', 'M140', 'Comando estándar de temperatura de cama; comprobar su efecto en la BIG-Meter de la ACP.'],
      ]
    },
    {
      id: 'despues', t: 'Después de encender: preparación para imprimir', aut: 'OPERADOR', b: [
        ['p', 'Macros de la pantalla principal útiles tras el encendido: {MODIX}'],
        ['tabla', ['Macro', 'Qué hace'], [
          ['Move to the front / Move head to the front', 'Estaciona el cabezal en la parte delantera izquierda para acercarlo al operador.'],
          ['Preheat hotends', 'Precalienta los hotends a 205 °C (los dos, si hay dos cabezales).'],
          ['LED Toggle (cerramiento y hotend)', 'Enciende o apaga la iluminación.'],
          ['Filament change', 'Cambio de filamento durante la impresión. Ver [Carga y descarga de filamento](#/cap/filamento).'],
        ], 'Macros de uso inmediato'],
        ['p', 'Antes de cada impresión, seguir la lista previa de Modix en [Primera impresión](#/cap/primera-impresion).'],
        ['guia', 'primera-impresion'],
      ]
    },
    {
      id: 'apagado', t: 'Apagado seguro', aut: 'OPERADOR', b: [
        ['p', 'Modix no publica una secuencia de apagado para la BIG-Meter. La siguiente es una **propuesta de la ACP** basada en los peligros documentados (superficies calientes, energía almacenada). {ACP}'],
        ['pasos', [
          { t: 'Esperar el fin del trabajo', d: 'No apagar con un trabajo en curso; si hay que detenerlo, pausarlo y cancelarlo. Ver [Seguridad › Pausa y paro](#/cap/seguridad/detener).' },
          { t: 'Apagar calentadores', d: 'Poner en «off» los hotends desde la pantalla o DWC y apagar los interruptores de la cama en la caja de control.' },
          { t: 'Retirar la pieza cuando la cama esté fría', d: 'La PEI de Modix libera la pieza cuando la cama se enfría a temperatura ambiente. {MODIX}' },
          { t: 'Esperar a que las boquillas se enfríen', d: 'Dejar que los hotends bajen de unos **50 °C** antes de cortar la energía, para que el ventilador del disipador (termostático, por encima de unos 45 °C) termine de enfriar el heatbreak. {ACP}', av: ['precaucion', 'Cortar la energía con el hotend caliente puede favorecer atascos en el heatbreak.'] },
          { t: 'Apagar los interruptores', d: 'En el orden definido para el equipo de la ACP. {VERIFICAR}', img: 'E111' },
          { t: 'Registrar', d: 'Anotar en la bitácora las horas de uso y cualquier incidencia.' },
        ]],
        ['guia', 'apagar'],
        ['av', 'info', 'Para periodos largos sin uso o mantenimiento, el técnico puede desconectar la PDU de la toma de pared. Guardar el filamento abierto en bolsas herméticas con desecante. Ver [Filamentos y materiales](#/cap/materiales). {ACP}', 'Inactividad prolongada'],
      ]
    },
    {
      id: 'sai', t: 'Sistema de alimentación ininterrumpida (SAI/UPS) opcional', aut: 'TECNICO', b: [
        ['p', 'Modix indica que las subidas o caídas de tensión pueden reiniciar la máquina durante un trabajo y que un SAI evita el reinicio ante cortes muy breves, lo que resulta útil en impresiones largas con red eléctrica inestable. Todas las Modix pueden conectarse a un **SAI básico para computadoras de 390 W**. {MODIX}'],
        ['ol', [
          'Conectar el cable principal de la fuente de alimentación al SAI.',
          'Conectar el SAI a la toma de pared.',
        ]],
        ['fig', 'E110', 'Esquema de Modix: caja electrónica ← fuente de alimentación ← SAI de 390 W ← toma de pared.'],
        ['av', 'info', 'En el esquema de Modix solo la fuente de la electrónica pasa por el SAI; los calentadores de la cama no. Ante un corte, la cama se enfría y la pieza puede despegarse. La instalación de un SAI en la ACP debe coordinarse con el área eléctrica. {OPC} {VERIFICAR}'],
      ]
    },
    {
      id: 'corte-energia', t: 'Recuperación tras un corte de energía', aut: 'OPERADOR', b: [
        ['p', 'La macro **Power out recovery** (carpeta de macros generales) reanuda un trabajo interrumpido por un corte de energía. Las coordenadas de la última capa se guardan durante la impresión; al ejecutar la macro, la impresión continúa desde el punto en que se detuvo con los ajustes del G-code anterior. {MODIX}'],
        ['pasos', [
          { t: 'No mover los ejes', d: 'Al volver la energía, no mover la cama ni el cabezal a mano.' },
          { t: 'Esperar la temperatura de la cama', d: 'Antes de iniciar la macro, la cama debe haber alcanzado su temperatura original de impresión. {MODIX}', img: 'E158' },
          { t: 'Ejecutar la macro', d: 'Macros › General Macros › Power out recovery. Confirmar el mensaje.', img: 'C90' },
          { t: 'Supervisar', d: 'Modix recomienda **permanecer presente** durante la reanudación. Si algo no se guardó bien o la pieza se movió, **cancelar la impresión de inmediato**. {MODIX}', av: ['advertencia', 'Si la pieza se despegó de la cama durante el corte, no reanudar: el cabezal podría chocar con ella.'] },
        ]],
        ['diag', 'perdida-comunicacion'],
      ]
    },
    {
      id: 'videos', t: 'Videos de apoyo', aut: 'OPERADOR', b: [
        ['p', 'Video de operación general de una BIG-Meter publicado por una institución usuaria. No es material oficial de Modix: verificar que lo mostrado coincide con la V4 de la ACP antes de aplicarlo.'],
        ['video', 'Qx_5xkBC9IM'],
        ['video', 'aGBRLB6vkn8'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Ensamblaje', t: 'Power Supply & Cable Management (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/power-supply-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety and Warning Symbols', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/warning-symbols/', v: 'Gen4' },
    { cat: 'Modix', t: 'Bed Heater Configuration (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/bed-heater-configuration-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Printer commissioning', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-printer-comissioning/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – General Macros Guide', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Touchscreen (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/touchscreen-v4-meter/', v: 'Gen4' },
    { cat: 'Duet', t: 'Getting connected to your Duet', a: 'Duet3D', u: 'https://docs.duet3d.com/en/How_to_guides/Getting_connected/Getting_connected_to_your_Duet', v: 'Duet 2' },
    { cat: 'Videos', t: 'Modix Big Meter General Operations', a: 'SWOSU', u: 'https://www.youtube.com/watch?v=Qx_5xkBC9IM', v: 'No oficial' },
  ],
});
