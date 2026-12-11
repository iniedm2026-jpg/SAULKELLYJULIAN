/* Capítulo 6 · Pantalla táctil (PanelDue 7i).
   Fuentes: V4 General Macros Guide, V4 Hotend tightening & Filament Loading, V4 Pre-printing checklist, Crash Detector
   Calibration, WiFi troubleshooting, Touchscreen (V4 Meter), V4 Printer commissioning (support.modix3d.com);
   docs.duet3d.com (PanelDue, Updating PanelDue firmware, M112).
   Las capturas de Modix se tomaron en otras impresoras de la gama (BIG-40, BIG-60) con la misma interfaz: se indica en cada pie. */
MDX.cap({
  id: 'pantalla',
  n: 6,
  t: 'Pantalla táctil (PanelDue)',
  icon: 'touch',
  resumen: 'Uso de la pantalla táctil Duet3D PanelDue 7i de la BIG-Meter V4: pestañas Control, Status, Console y Setup, temperaturas, extrusión, babystepping, macros de Modix (generales, calibración y PID), consola y estado «Halted».',
  aut: 'OPERADOR',
  portada: 'C15',
  secs: [
    {
      id: 'descripcion', t: 'La pantalla PanelDue 7i', aut: 'OPERADOR', b: [
        ['p', 'La BIG-Meter V4 utiliza la **PanelDue 7i** de Duet3D, montada en un brazo articulado a la izquierda del bastidor que permite orientarla hacia el operador. {MODIX}'],
        ['dl', [
          ['Tamaño y resolución', '7 pulgadas, 800 × 480 píxeles. {DUET}'],
          ['Conexión', 'Cable de 4 hilos (5 V, tierra y dos hilos serie) al conector de pantalla de la Duet. El cable de 10 hilos no se usa en la BIG-Meter. {DUET} {MODIX}'],
          ['Calentadores mostrados', 'Hasta 7 entre herramientas y cama. {DUET}'],
          ['Temperatura ambiente máxima', '50 °C. {DUET}'],
          ['Relación con DWC', 'La pantalla y Duet Web Control son muy similares; Modix usa la misma guía básica para ambas. {MODIX}'],
        ]],
        ['av', 'info', 'Modix recomienda hacer la **puesta en marcha y las calibraciones desde Duet Web Control** y no desde la pantalla, porque algunos mensajes solo aparecen en la interfaz web. {MODIX}', 'Pantalla o DWC'],
        ['av', 'nota', 'Las capturas de Modix de este capítulo se tomaron en impresoras BIG-40 y BIG-60 con la misma pantalla y firmware equivalentes. El nombre de la impresora y algunos valores serán distintos en el equipo de la ACP.'],
        ['pendiente', 'Pantalla PanelDue del equipo de la ACP en la pestaña Control, con ambos cabezales visibles.'],
      ]
    },
    {
      id: 'pestanas', t: 'Pestañas principales', aut: 'OPERADOR', b: [
        ['p', 'En la parte inferior hay cuatro pestañas fijas. En la parte superior se ven siempre el botón **STOP**, el nombre de la impresora y su estado (por ejemplo, Idle, Printing o Halted).'],
        ['ilus', 'a-paneldue-pestanas', 'Organización de la pantalla PanelDue: barra superior con STOP y estado, área de trabajo y pestañas inferiores. {ILUS}'],
        ['tabla', ['Pestaña', 'Para qué sirve'], [
          ['**Control**', 'Temperaturas, selección de herramienta, posición, referencia de ejes y botones de archivos, movimiento, extrusión y macros.'],
          ['**Status**', 'Seguimiento del trabajo en curso: velocidad, ventilador, factor de extrusión, pausa, babystepping y tiempo restante.'],
          ['**Console**', 'Envío de comandos G-code con teclado en pantalla y lectura de las respuestas del firmware.'],
          ['**Setup**', 'Ajustes propios de la pantalla. En la parte superior muestra la versión del firmware de la PanelDue. {DUET}'],
        ], 'Pestañas de la PanelDue'],
      ]
    },
    {
      id: 'control', t: 'Pestaña Control', aut: 'OPERADOR', b: [
        ['fig', 'C15', 'Pestaña Control de la PanelDue (captura de Modix en una BIG-40): STOP, herramientas 0 y 1, temperaturas, posición, referencia de ejes y botones inferiores.'],
        ['tabla', ['Zona', 'Contenido'], [
          ['STOP (arriba a la izquierda)', 'Paro de emergencia (`M112`). Ver [Seguridad](#/cap/seguridad/botones).'],
          ['Herramientas 0 y 1', 'Pulsar sobre el número selecciona la herramienta; la seleccionada se resalta en **rojo**. Si ambas están grises, no hay herramienta activa y la extrusión dará error. {MODIX}'],
          ['Current °C', 'Temperatura actual de cada hotend.'],
          ['Active °C / Standby °C', 'Temperatura objetivo en uso y en espera. La temperatura se ajusta cambiando el valor «Active». {MODIX}'],
          ['X, Y, Z', 'Posición actual.'],
          ['Botones de casa', 'Referencia de todos los ejes o de X, Y o Z por separado.'],
          ['Archivos, Move, Extrusion, Macro', 'Lista de trabajos de la tarjeta, movimiento manual, menú de extrusión y macros.'],
          ['Macros rápidas (derecha)', 'LED Toggle, Filament Change, Move head to the front.'],
        ], 'Elementos de la pestaña Control'],
        ['av', 'precaucion', 'Modix recomienda **estar siempre presente durante la referencia de ejes** y no iniciar impresiones ni referenciar la impresora a distancia. {MODIX}'],
        ['av', 'info', 'La temperatura de la cama de la BIG-Meter se ajusta en el controlador Autonics, no en la pantalla. Ver [Encendido › Calentar la cama](#/cap/encendido/cama). {VERIFICAR}'],
      ]
    },
    {
      id: 'extrusion', t: 'Menú de extrusión: cargar y purgar filamento', aut: 'OPERADOR', b: [
        ['fig', 'C14', 'Menú de extrusión de la PanelDue (captura de Modix en una BIG-40): cantidad 100 mm y velocidad 5 mm/s seleccionadas.'],
        ['pasos', [
          { t: 'Calentar el hotend', d: 'Fijar la temperatura «Active» de la herramienta según el material y esperar a que «Current» la alcance.' },
          { t: 'Seleccionar la herramienta', d: 'Pulsar 0 (T0, primario) o 1 (T1, secundario) en la parte superior; debe quedar resaltada en rojo.' },
          { t: 'Abrir «Extrusion»', d: 'Elegir la cantidad (100, 50, 20, 10, 5 o 1 mm) y la velocidad (50, 20, 10, 5 o 2 mm/s).' },
          { t: 'Extruir', d: 'Modix indica **100 mm a 5 mm/s** y pulsar «Extrude». **No usar 15 mm/s o más**, porque no funcionará correctamente. {MODIX}', av: ['precaucion', 'Si no sale filamento, comprobar que el filamento avanza entre los engranajes del extrusor antes de repetir.'] },
          { t: 'Retraer si es necesario', d: '«Retract» hace retroceder el filamento la cantidad elegida.' },
        ]],
        ['av', 'info', 'El firmware impide extruir con el hotend frío (extrusión en frío). Modix señala en su guía de la interfaz web que la extrusión solo funciona con la herramienta a **180 °C o más**; la macro «Allow cold extrusion» permite extruir por debajo de 160 °C solo para limpieza y es tarea del técnico. {MODIX} {TEC}', 'Extrusión en frío'],
        ['guia', 'cargar-t0'],
        ['guia', 'cargar-t1'],
        ['diag', 'no-sale-filamento'],
      ]
    },
    {
      id: 'status', t: 'Pestaña Status durante la impresión', aut: 'OPERADOR', b: [
        ['fig', 'C104', 'Pestaña Status con un trabajo en curso (captura de Modix): velocidad, ventilador, Pause, Baby step y tiempo restante.'],
        ['tabla', ['Elemento', 'Uso'], [
          ['Nombre del archivo', 'Trabajo que se está imprimiendo.'],
          ['Speed %', 'Factor de velocidad del trabajo.'],
          ['Fan %', 'Velocidad del ventilador de capa.'],
          ['Extruder %', 'Factor de extrusión de cada herramienta.'],
          ['Pause', 'Pausa el trabajo; después aparecen las opciones para reanudar o cancelar. Ver [Pausa y paro](#/cap/seguridad/detener).'],
          ['Baby step', 'Ajuste fino de la altura de la boquilla durante la primera capa.'],
          ['Time left', 'Tiempo restante estimado según el laminador, el filamento y el avance del archivo.'],
        ], 'Pestaña Status'],
        ['h', 'Babystepping desde la pantalla'],
        ['fig', 'C105', 'Ventana de babystepping de la PanelDue: desplazamiento Z actual y botones de ±0,02 mm (captura de Modix).'],
        ['p', 'La pantalla mueve la boquilla en pasos de **0,02 mm**, y la interfaz web en pasos de 0,05 mm. Por eso Modix aconseja usar **la pantalla** para el ajuste de la primera capa. {MODIX}'],
        ['ul', [
          '**Boquilla demasiado baja:** crestas en la superficie, ondulación, material arrastrado o primeras capas más anchas que el resto («pata de elefante»).',
          '**Boquilla demasiado alta:** líneas separadas que no se unen o que no se adhieren a la cama.',
        ]],
        ['cmd', 'M290', 'Babystepping: es el comando que envían los botones de ajuste fino.'],
        ['p', 'Más detalle en [Primera impresión](#/cap/primera-impresion) y [Monitoreo de impresiones](#/cap/monitoreo).'],
      ]
    },
    {
      id: 'macros', t: 'Macros de Modix desde la pantalla', aut: 'MIXTO', b: [
        ['p', 'Las macros contienen órdenes para el uso básico, el mantenimiento y el ajuste fino; se pueden ejecutar desde la pantalla o desde la interfaz web. **Antes de cada macro aparece un mensaje que pregunta si se desea continuar.** {MODIX}'],
        ['figs', [
          ['C92', 'Menú raíz de macros en la PanelDue (captura de Modix en una BIG-40).'],
          ['C95', 'Acceso a la carpeta «General Macros».'],
        ]],
        ['tabla', ['Macro (menú raíz)', 'Qué hace', 'Nivel'], [
          ['*Calibration Macros', 'Carpeta de calibración y puesta en marcha (inclinación, compensación, Z offset, detector de choque, IDEX). Ver [Calibración general](#/cap/calibracion).', 'Con capacitación {ACP}'],
          ['*General Macros', 'Carpeta de macros generales (tabla siguiente).', 'Según la macro'],
          ['*Heaters PID Autotune macros', 'Ajuste PID de E0 y E1 a temperaturas predefinidas.', 'Técnico {TEC}'],
          ['LED Toggle', 'Enciende o apaga la iluminación (cerramiento y hotend).', 'Operador'],
          ['Filament Change', 'Pausa el trabajo, lleva el cabezal al frente izquierdo y descarga el filamento; tras insertar el nuevo y pulsar «continue» extruye; con «resume» se reanuda la impresión.', 'Operador'],
          ['Move head to the front', 'Estaciona el cabezal en la parte delantera izquierda para acercarlo al operador.', 'Operador'],
        ], 'Menú raíz de macros'],
        ['tabla', ['Macro general', 'Qué hace (Modix)', 'Nivel'], [
          ['Allow cold extrusion', 'Permite extruir por debajo de 160 °C, útil para limpiar restos en la boquilla.', 'Técnico {TEC}'],
          ['Allow unhomed moves (!)', 'Permite mover ejes sin referencia y fuera del volumen. Tras usarla hay que **reiniciar** para restaurar la protección. Riesgo de choque: la impresora obedece cualquier orden, incluso subir la cama a través de la boquilla.', 'Técnico {TEC}'],
          ['BLTouch self-test', 'Borra los errores del BLTouch e intenta subir y bajar el pin diez veces.', 'Operador'],
          ['Move bed down 50mm', 'Baja la cama 50 mm. Funciona sin referencia: usar con cuidado cerca del recorrido máximo.', 'Operador con precaución'],
          ['Power out recovery', 'Reanuda un trabajo tras un corte de energía. Ver [Encendido › Corte de energía](#/cap/encendido/corte-energia).', 'Operador'],
          ['WiFi reset', 'Intenta una nueva conexión WiFi y, si no es posible, ofrece reinstalar el firmware del módulo WiFi. **Solo funciona desde la pantalla.**', 'Técnico {TEC}'],
          ['Enable continuous filament change', 'Citada en la guía de Modix sin descripción. {VERIFICAR}', '—'],
        ], 'Carpeta General Macros'],
        ['figs', [
          ['C85', 'BLTouch self-test en la carpeta de macros generales.'],
          ['C87', 'Move bed down 50mm.'],
          ['C90', 'Power out recovery.'],
          ['C91', 'WiFi reset (solo desde la pantalla).'],
        ]],
        ['av', 'advertencia', 'Después de usar «Allow unhomed moves», reiniciar la impresora para restaurar las protecciones por defecto. {MODIX}', 'Movimientos sin referencia'],
        ['h', 'Macros PID'],
        ['p', 'Hay macros para E0 (primario) y E1 (secundario) entre 220 y 270 °C. Se elige la más cercana a la temperatura del material **redondeando hacia arriba** (por ejemplo, 240 °C para imprimir a 230 °C). Cada ajuste tarda unos **10 minutos** y no se debe dejar la máquina sin atención. La impresora debe estar «lista para imprimir»: filamento cargado, cama a temperatura de impresión y puertas y tapa como durante la impresión. Los mensajes de la Duet que piden añadir parámetros a config.g se pueden ignorar: los valores se guardan solos. {MODIX}'],
        ['figs', [
          ['C86', 'Acceso a las macros de ajuste PID.'],
          ['C89', 'Ajuste PID en ejecución.'],
        ]],
        ['guia', 'pid-hotend'],
      ]
    },
    {
      id: 'consola', t: 'Pestaña Console', aut: 'TECNICO', b: [
        ['p', 'La consola permite escribir un comando G-code, enviarlo con «Enter» y leer la respuesta del firmware. Modix la utiliza, por ejemplo, para diagnosticar el WiFi cuando no hay acceso a la interfaz web. {MODIX}'],
        ['ul', [
          'Las comillas dobles (") se escriben con la tecla de mayúsculas del teclado en pantalla. {MODIX}',
          'Al escribir una contraseña desde la pantalla, la tecla de mayúsculas está activada por defecto; las contraseñas distinguen mayúsculas y minúsculas. {MODIX}',
          'Escribir exactamente cada comando; un error en un comando de configuración puede dejar la impresora sin conexión.',
        ]],
        ['tabla', ['Comando', 'Uso desde la pantalla'], [
          ['`M115`', 'Ver la versión del firmware de la Duet.'],
          ['`M122`', 'Diagnóstico completo (incluye la intensidad de señal WiFi).'],
          ['`M552`', 'Estado del módulo WiFi; `M552 S1` lo activa como cliente.'],
          ['`M587`', 'Lista las redes guardadas (no muestra las contraseñas).'],
          ['`M997 S1`', 'Reinstala el firmware del módulo WiFi (tarda alrededor de un minuto; después hay que enviar `M552 S1`). {TEC}'],
          ['`M999`', 'Reinicia el firmware tras un paro de emergencia.'],
        ], 'Comandos útiles en la consola'],
        ['av', 'advertencia', 'Los comandos que modifican la configuración o la red solo los envía el técnico autorizado. Ver [Comandos G-code](#/cap/gcode) y [Conexión WiFi y red](#/cap/red). {TEC}'],
        ['cmd', 'M122', 'Diagnóstico del controlador.'],
        ['mod', 'comandos'],
      ]
    },
    {
      id: 'setup', t: 'Pestaña Setup y firmware de la pantalla', aut: 'TECNICO', b: [
        ['p', 'La pestaña Setup contiene los ajustes propios de la pantalla. En su parte superior se lee la **versión del firmware de la PanelDue**. {DUET}'],
        ['ul', [
          'Duet3D recomienda usar la misma versión de firmware de pantalla que la de RepRapFirmware (para RRF 3.5.x, PanelDue 3.5.x). {DUET}',
          'Modix publica la actualización de la PanelDue 7i en su página de Descargas, como parte de su proceso de actualización. {MODIX}',
          'Con RRF 3.4 a 3.6 la comunicación se configura en config.g con `M575 P1 S4 B57600`. {DUET}',
        ]],
        ['av', 'advertencia', 'No actualizar el firmware de la pantalla ni de la Duet fuera del procedimiento de Modix (versión soportada 3.5.3). Ver [Firmware y actualizaciones](#/cap/firmware). {TEC}'],
        ['pendiente', 'Pestaña Setup de la PanelDue del equipo de la ACP mostrando la versión de firmware.'],
      ]
    },
    {
      id: 'estados', t: 'Estados y mensajes en la pantalla', aut: 'OPERADOR', b: [
        ['tabla', ['Estado o mensaje', 'Significado', 'Qué hacer'], [
          ['Idle', 'En reposo, sin trabajo.', '—'],
          ['Printing', 'Imprimiendo.', 'Supervisar.'],
          ['Paused', 'Trabajo en pausa (por el operador o por el sensor de filamento).', 'Revisar la causa; reanudar o cancelar.'],
          ['Halted', 'Paro de emergencia: STOP, botón físico o detector de choque.', 'Ver [Recuperación del estado «Halted»](#/cap/seguridad/halted).'],
          ['Mensaje con botones OK / Cancel', 'Confirmación de una macro o paso de calibración.', 'Leer el mensaje completo antes de confirmar.'],
          ['Pantalla sin respuesta o en blanco', 'Posible fallo de comunicación o de alimentación de la pantalla.', '[Diagnóstico de pantalla](#/diagnostico/pantalla)'],
        ], 'Estados'],
        ['fig', 'C55', 'Estado «Halted» en la esquina superior derecha tras el disparo del detector de choque (captura de Modix).'],
        ['diag', 'pantalla'],
        ['diag', 'pausa-sin-motivo'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'V4 – General Macros Guide', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Hotend tightening & Filament Loading', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Pre-printing checklist', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Duet Web Interface Introduction', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-duet-web-interface-introduction/', v: 'Gen4' },
    { cat: 'Modix', t: 'Troubleshoot: WiFi issues', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/wifi-troubleshooting/', v: 'Gen4' },
    { cat: 'Modix', t: 'Crash Detector Calibration', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/crash-detector-calibration/', v: 'Gen4' },
    { cat: 'Duet', t: 'Duet3D PanelDue', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Accessories/PanelDue', v: 'PanelDue 7i' },
    { cat: 'Duet', t: 'Updating PanelDue firmware', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/RepRapFirmware/Updating_PanelDue', v: 'PanelDue 3.x' },
  ],
});
