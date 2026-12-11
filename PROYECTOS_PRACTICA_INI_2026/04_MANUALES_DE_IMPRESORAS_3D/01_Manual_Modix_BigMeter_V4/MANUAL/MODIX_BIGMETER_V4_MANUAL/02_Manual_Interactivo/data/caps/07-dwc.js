/* Capítulo 7 · Duet Web Control.
   Fuentes: V4 – Duet Web Interface Introduction (capturas anotadas de Modix, áreas 1–6 y 6.1–6.9), V4 Pre-printing checklist,
   V4 Hotend tightening & Filament Loading, WiFi troubleshooting, V4 Automatic Z offset (plugin Endstop Monitor);
   docs.duet3d.com: Duet Web Control Manual y Getting connected to your Duet.
   Las capturas de Modix muestran una BIG-60 («Big 60») con la misma interfaz. Incluye el simulador educativo ['mod','dwc'] {SIM}. */
MDX.cap({
  id: 'dwc',
  n: 7,
  t: 'Duet Web Control',
  icon: 'monitor',
  resumen: 'Uso de Duet Web Control (DWC) con la BIG-Meter V4: acceso desde la red local, áreas del tablero, temperaturas, movimiento y extrusión, estado del trabajo y babystepping, consola, mapa de alturas, macros, archivos del sistema, ajustes y un simulador educativo sin conexión con la impresora.',
  aut: 'MIXTO',
  portada: 'C84',
  secs: [
    {
      id: 'que-es', t: 'Qué es Duet Web Control', aut: 'OPERADOR', b: [
        ['p', '**Duet Web Control (DWC)** es la interfaz de usuario de las placas Duet con RepRapFirmware que se abre en un navegador a través de la red. Permite controlar la impresora, subir y supervisar trabajos, ver errores y alertas, ver el mapa de alturas en 3D, gestionar macros y editar la configuración. {DUET}'],
        ['dl', [
          ['Navegadores compatibles', 'Chrome, Firefox y Edge basado en Chromium. Internet Explorer y versiones antiguas de Edge y Safari dan problemas. {DUET}'],
          ['Versión', 'Se recomienda la versión de DWC publicada junto con la versión de RepRapFirmware instalada. {DUET}'],
          ['Pantalla adaptable', 'Funciona en computadora, tableta o teléfono; en pantallas pequeñas los menús se agrupan. {DUET}'],
          ['Contenido dinámico', 'Solo muestra las herramientas, ejes y funciones configuradas en la impresora. {DUET}'],
        ]],
        ['av', 'info', 'Modix recomienda realizar la **puesta en marcha y las calibraciones desde DWC**, porque algunos mensajes solo aparecen en la interfaz web. {MODIX}', 'Uso recomendado'],
        ['av', 'nota', 'Las capturas anotadas de este capítulo son de Modix y se tomaron en una BIG-60 («Big 60»). La interfaz es la misma; en la BIG-Meter IDEX aparecerán dos herramientas (E0 y E1) y el eje del segundo cabezal.'],
      ]
    },
    {
      id: 'acceso', t: 'Acceso desde la red local', aut: 'OPERADOR', b: [
        ['p', 'DWC se abre escribiendo en el navegador la **dirección IP de la impresora** en la red local. La dirección la informa la propia impresora cuando el módulo WiFi se conecta (mensaje de `M552`), y la configuración de red corresponde al técnico con autorización de TI. Ver [Conexión WiFi y red](#/cap/red).'],
        ['pasos', [
          { t: 'Usar un equipo autorizado', d: 'Computadora o tableta institucional conectada a la misma red local que la impresora. {ACP}' },
          { t: 'Obtener la dirección', d: 'Consultarla en la hoja de configuración interna del equipo o pedirla al técnico. No se publica en este manual. {ACP}' },
          { t: 'Abrir el navegador', d: 'Escribir la dirección con el formato `http://<dirección-de-la-impresora>`.', img: 'C84' },
          { t: 'Aceptar la conexión http', d: 'Las sesiones de DWC son **http sin cifrar**; el navegador puede advertirlo o intentar forzar https. En RRF 3.6 y anteriores, DWC en modo autónomo no admite https. {DUET}' },
          { t: 'Comprobar la conexión', d: 'Debe aparecer el nombre de la impresora en la barra superior y el estado (por ejemplo, Idle).' },
        ]],
        ['av', 'advertencia', 'No abrir puertos, no publicar la impresora en internet y no conectarla a redes no autorizadas. El acceso remoto fuera de la red local no está contemplado en este manual. {ACP}', 'Seguridad de la red'],
        ['av', 'precaucion', 'Modix **no recomienda iniciar impresiones ni referenciar la impresora a distancia**: siempre debe haber alguien presente durante la referencia de ejes. {MODIX}'],
        ['guia', 'acceder-dwc'],
        ['diag', 'sin-ip'],
        ['diag', 'perdida-comunicacion'],
      ]
    },
    {
      id: 'tablero', t: 'El tablero (Dashboard): áreas 1 a 6', aut: 'OPERADOR', b: [
        ['fig', 'C84', 'Tablero de DWC con las áreas numeradas por Modix (captura en una BIG-60).'],
        ['ilus', 'a-dwc-areas', 'Ubicación esquemática de las seis áreas del tablero de DWC según la guía de Modix. {ILUS}'],
        ['tabla', ['Área', 'Nombre', 'Contenido (anotaciones de Modix)'], [
          ['1', 'Barra superior', 'Nombre de la impresora, acceso rápido a la consola G-code («Send»), «Upload & Start» (el trabajo empieza en cuanto termina la carga) y **«Emergency Stop»** (detiene todas las operaciones de inmediato).'],
          ['2', 'Estado', 'Posición de la herramienta (X, Y, Z), posición de los extrusores (Drive 0 primario, Drive 1 secundario), velocidades, tensión de entrada (Vin), temperatura del controlador (MCU) y estado de la sonda Z.'],
          ['3', 'Herramientas', 'Herramienta (E0 primario, E1 secundario), estado del calentador, temperatura actual, objetivo activo y de espera.'],
          ['4', 'Movimiento, extrusión y ventiladores', 'Referencia de ejes, desplazamiento manual, control de extrusión y velocidad del ventilador de capa.'],
          ['5', 'Macros', 'Carpetas Calibration, General y PID Tuning, y macros de uso diario.'],
          ['6', 'Menú principal', 'Control (Dashboard, Console, Height Map), Job (Status), Files (Filaments, Jobs, Macros, System) y Settings (General, Machine-Specific).'],
        ], 'Áreas del tablero'],
        ['figs', [
          ['C76', 'Área 1: barra superior con «Emergency Stop».'],
          ['C77', 'Área 2: estado, sensores y sonda Z.'],
          ['C80', 'Área 5: macros.'],
          ['C81', 'Área 6: menú principal (6.1 a 6.9).'],
        ]],
        ['pendiente', 'Tablero de DWC del equipo de la ACP con las dos herramientas (E0 y E1), recortando la barra de direcciones del navegador.'],
        ['av', 'advertencia', 'El valor **Z-Probe** del área 2 debe ser **0** en reposo. Si indica **1000**, el BLTouch está en estado de error. {MODIX} Ver [Falla del BLTouch](#/diagnostico/bltouch-falla).', 'Sonda Z'],
      ]
    },
    {
      id: 'herramientas', t: 'Herramientas y temperaturas', aut: 'OPERADOR', b: [
        ['fig', 'C78', 'Área 3: herramienta E0 Primary, estado del calentador, temperatura actual, activa y de espera (captura de Modix).'],
        ['ul', [
          '**Seleccionar la herramienta:** pulsar el nombre «E0 Primary» o «E1 Secondary». La seleccionada tiene **fondo azul claro**; con fondo blanco no está seleccionada y la extrusión dará error. {MODIX}',
          '**Estado del calentador:** pulsar sobre el calentador alterna entre apagado (off), activo (active) y espera (standby). {MODIX}',
          '**Temperatura activa y de espera:** se elige un valor de la lista o se escribe.',
        ]],
        ['av', 'info', 'La cama de la BIG-Meter tiene controlador propio (Autonics). Si DWC muestra o no un calentador de cama en el equipo de la ACP, y qué controla, debe verificarse. {VERIFICAR}'],
        ['cmd', 'M115', 'La versión de firmware también se ve en Settings › Machine-Specific.'],
      ]
    },
    {
      id: 'movimiento', t: 'Movimiento de ejes, extrusión y ventilador', aut: 'OPERADOR', b: [
        ['fig', 'C79', 'Área 4: referencia de ejes, desplazamiento manual, extrusión y ventilador (captura anotada de Modix).'],
        ['tabla', ['Control', 'Dirección o regla (Modix)'], [
          ['HOME ALL / HOME X / Y / Z', 'Referencia de todos los ejes o de uno. La posición de referencia está junto a los finales de carrera.'],
          ['Eje X', '(−) hacia la izquierda; (+) hacia la derecha.'],
          ['Eje Y', '(−) hacia el frente; (+) hacia atrás.'],
          ['Eje Z', '(−) la cama **sube** (se acerca a la boquilla); (+) la cama **baja**.'],
          ['«Compensation & Calibration»', '**No usar** (indicación expresa de Modix): las calibraciones se hacen con las macros de Modix.'],
          ['Extrusion Control', 'Elegir la longitud y la velocidad; **no usar más de 5 mm/s**. Solo funciona con la herramienta seleccionada a **180 °C o más**.'],
          ['Fan Control', 'Velocidad del ventilador de capa.'],
        ], 'Área 4'],
        ['av', 'advertencia', 'Con los ejes sin referencia aparece el aviso «The following axes are not homed». Referenciar antes de mover. Los pasos de 50 mm en Z pueden provocar choques si la boquilla está cerca de la cama o de una pieza.'],
        ['fig', 'C16', 'Control de extrusión en la interfaz web (captura de Modix).'],
        ['cmd', 'G28', 'Referencia de ejes (lo que ejecuta HOME ALL).'],
        ['guia', 'cargar-t0'],
      ]
    },
    {
      id: 'trabajos', t: 'Subir, iniciar y supervisar trabajos', aut: 'OPERADOR', b: [
        ['fig', 'C82', 'Files › Jobs (6.5): lista de archivos G-code con altura, altura de capa, filamento y tiempo estimado (captura de Modix).'],
        ['ul', [
          '**Upload G-Code File(s)** (en Jobs) sube archivos sin iniciarlos. Para imprimir, se pulsa el archivo. {MODIX}',
          '**Upload & Start** (barra superior) sube el archivo y **comienza la impresión en cuanto termina la carga**. {MODIX}',
          'En Jobs se pueden crear carpetas, renombrar, descargar, simular o eliminar archivos. {DUET}',
        ]],
        ['fig', 'C74', 'Job › Status (6.3): pausa, babystepping, gráfico de capas, factor de velocidad, ventiladores y factores de extrusión (captura de Modix).'],
        ['tabla', ['Elemento de Job › Status', 'Uso'], [
          ['Pause Print', 'Pausa el trabajo en curso; luego se puede reanudar o cancelar.'],
          ['Z Babystepping', 'Ajusta la distancia de la boquilla durante la primera capa: (−) **acerca** la boquilla a la cama; (+) la **aleja**. Paso de 0,05 mm (más grueso que la pantalla, de 0,02 mm).'],
          ['Layer Chart', 'Tiempo de cada capa; el firmware lo usa para estimar el tiempo restante.'],
          ['Speed Factor', 'Porcentaje de velocidad del trabajo.'],
          ['Fans / Extrusion Factors', 'Ventiladores y factor de extrusión de cada extrusor.'],
          ['Job Information', 'Altura, altura de capa, consumo de filamento y programa que generó el archivo.'],
        ], 'Estado del trabajo'],
        ['av', 'precaucion', 'Iniciar un trabajo solo con la cama limpia, el filamento correcto en cada cabezal y alguien presente. Revisar antes la [lista previa a la impresión](#/cap/primera-impresion). {MODIX}'],
        ['figs', [
          ['C70', 'Upload & Start en la barra superior.'],
          ['C106', 'Babystepping en la interfaz web.'],
        ]],
        ['cmd', 'M290', 'Babystepping.'],
        ['video', 'UtQmxm-joH0'],
        ['p', 'El video anterior es de una institución usuaria (no oficial de Modix); verificar que coincide con la V4 de la ACP.'],
      ]
    },
    {
      id: 'consola', t: 'Consola G-code', aut: 'MIXTO', b: [
        ['fig', 'C72', 'Control › Console (6.1): envío de comandos y registro de respuestas (captura de Modix).'],
        ['p', 'La consola muestra la respuesta completa de cada comando y el registro de mensajes, avisos y errores del firmware. También se puede enviar un comando rápido desde el campo «Send code…» de la barra superior. {DUET}'],
        ['tabla', ['Comando', 'Para qué', 'Nivel'], [
          ['`M115`', 'Versión de firmware.', 'Operador'],
          ['`M122`', 'Diagnóstico completo (incluye RSSI del WiFi).', 'Operador'],
          ['`M119`', 'Estado de los finales de carrera.', 'Operador'],
          ['`M114`', 'Posición actual.', 'Operador'],
          ['`M552`, `M587`', 'Estado y redes del módulo WiFi.', 'Técnico {TEC}'],
          ['Comandos que mueven ejes o calientan', '—', 'Solo con el procedimiento correspondiente'],
        ], 'Comandos de consulta habituales'],
        ['cmd', 'M122', 'Diagnóstico del controlador.'],
        ['cmd', 'M119', 'Comprobar finales de carrera.'],
        ['p', 'Biblioteca completa en [Comandos G-code](#/comandos).'],
      ]
    },
    {
      id: 'mapa-alturas', t: 'Mapa de alturas (Height Map)', aut: 'OPERADOR', b: [
        ['fig', 'C73', 'Control › Height Map (6.2): mapa de alturas de la cama (captura de Modix).'],
        ['p', 'Muestra los resultados de la compensación de la cama (archivo heightmap.csv). Según Modix, **solo está disponible después de completar la calibración**. En DWC 3.2 y posteriores, el complemento Height Map debe activarse en Settings › General › Plugins. {MODIX} {DUET}'],
        ['p', 'Interpretación del mapa y procedimiento en [Calibración general](#/cap/calibracion).'],
        ['guia', 'bed-leveling'],
      ]
    },
    {
      id: 'macros-sistema', t: 'Macros y archivos del sistema', aut: 'MIXTO', b: [
        ['fig', 'C75', 'Files › Macros (6.6): carpetas Calibration, General y PID Tuning y macros de uso diario (captura de Modix).'],
        ['ul', [
          'Un clic en una macro la ejecuta (siempre aparece antes un mensaje de confirmación). {MODIX}',
          '«New Directory» crea una carpeta; «Upload Macro File(s)» sube macros. Crear o modificar macros es tarea del técnico. {TEC}',
        ]],
        ['fig', 'C83', 'Files › System (6.7): archivos de configuración del firmware (config.g, bed.g, cancel.g, deployprobe.g, etc.) (captura de Modix).'],
        ['p', 'Los archivos de System indican al firmware cómo debe funcionar la impresora; los terminados en «.g» son archivos de configuración que se pueden editar. Durante la calibración, Modix pide ajustes puntuales, por ejemplo en config.g. «Upload System Files» sube archivos del sistema, incluidos firmware y configuración. {MODIX}'],
        ['av', 'peligro', 'Un error en config.g puede dejar la impresora sin movimiento, sin protecciones o sin red. Antes de editar cualquier archivo del sistema, el técnico debe hacer un respaldo. {TEC}', 'Archivos del sistema'],
        ['guia', 'respaldo'],
        ['p', 'Descripción de cada archivo en [Archivos del sistema](#/cap/archivos).'],
      ]
    },
    {
      id: 'ajustes', t: 'Ajustes: General y Machine-Specific', aut: 'TECNICO', b: [
        ['tabla', ['Apartado', 'Contenido'], [
          ['Settings › General (6.8)', 'Ajustes generales, versión de DWC, apariencia (tema oscuro) y complementos integrados. {MODIX} {DUET}'],
          ['Settings › Machine-Specific (6.9)', 'Ajustes propios de la impresora, diagnósticos, versiones de firmware, pasos de babystepping y velocidad de los botones de movimiento, y complementos de terceros. {MODIX} {DUET}'],
        ], 'Ajustes de DWC'],
        ['ul', [
          'Para mejorar la estabilidad del WiFi, Modix indica comprobar en Machine-Specific que «Maximum number of AJAX retries» sea **al menos 8**. {MODIX}',
          'Modix distribuye el complemento **Endstop Monitor** para DWC. Los complementos se suben con «Upload System Files» y se activan en Machine-Specific › External Plugins. {MODIX} {DUET}',
          'Duet3D no se hace responsable del comportamiento de complementos de terceros: instalar solo los indicados por Modix. {DUET} {TEC}',
        ]],
        ['fig', 'C166', 'Página de complementos externos en DWC (captura de Modix).'],
      ]
    },
    {
      id: 'simulador', t: 'Simulador educativo de DWC', aut: 'OPERADOR', b: [
        ['av', 'nota', 'El siguiente módulo es una **simulación educativa** que reproduce la organización de Duet Web Control para practicar. **No se conecta con la impresora, no envía comandos y no cambia ninguna configuración.** {SIM}', 'Simulación'],
        ['mod', 'dwc'],
        ['check', 'dwc-practica', [
          'Identifico las seis áreas del tablero.',
          'Sé dónde está «Emergency Stop» y qué hace.',
          'Sé seleccionar E0 o E1 y ajustar su temperatura activa.',
          'Conozco la dirección de los ejes X, Y y Z en el área de movimiento.',
          'Sé la diferencia entre «Upload G-Code File(s)» y «Upload & Start».',
          'Sé dónde están la pausa y el babystepping durante un trabajo.',
          'Sé que no debo usar «Compensation & Calibration» ni editar archivos del sistema.',
        ]],
      ]
    },
    {
      id: 'buenas-practicas', t: 'Buenas prácticas con DWC', aut: 'OPERADOR', b: [
        ['ul', [
          'Una sola persona controla la impresora a la vez; si hay varias sesiones abiertas, coordinar antes de enviar órdenes. {ACP}',
          'No iniciar trabajos ni referenciar a distancia; estar presente al iniciar. {MODIX}',
          'Cerrar la pestaña de DWC al terminar en equipos compartidos. {ACP}',
          'No guardar en el navegador datos de red ni contraseñas de la impresora. {ACP}',
          'Registrar en la bitácora cualquier error mostrado en las ventanas emergentes o en la consola.',
          'Ante cualquier duda, usar la pausa o el paro de emergencia: ver [Seguridad](#/cap/seguridad/detener).',
        ]],
        ['diag', 'duet-no-responde'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'V4 – Duet Web Interface Introduction', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-duet-web-interface-introduction/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Pre-printing checklist', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Hotend tightening & Filament Loading', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Automatic Z offset calibration (Endstop Monitor)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-automatic-z-offset-calibration/', v: 'Gen4' },
    { cat: 'Modix', t: 'Troubleshoot: WiFi issues', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/wifi-troubleshooting/', v: 'Gen4' },
    { cat: 'Duet', t: 'Duet Web Control Manual', a: 'Duet3D', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual', v: 'DWC 3.x' },
    { cat: 'Duet', t: 'Getting connected to your Duet', a: 'Duet3D', u: 'https://docs.duet3d.com/en/How_to_guides/Getting_connected/Getting_connected_to_your_Duet', v: 'Duet 2' },
    { cat: 'Videos', t: 'Modix Big Meter Slicing', a: 'SWOSU', u: 'https://www.youtube.com/watch?v=UtQmxm-joH0', v: 'No oficial' },
  ],
});
