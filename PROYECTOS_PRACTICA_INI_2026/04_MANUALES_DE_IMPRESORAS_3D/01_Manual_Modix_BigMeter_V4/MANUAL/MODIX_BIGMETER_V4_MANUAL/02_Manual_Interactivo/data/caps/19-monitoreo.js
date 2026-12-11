/* Capítulo 19 · Monitoreo de impresiones.
   Fuentes: Safety Guidelines, V4 – General Macros Guide, General Troubleshooting, Crash Detector Calibration, V4 – Pre-printing
   checklist (Modix); Tech Specs Gen4 archivadas (detector de atascos, detector de choque, botón de emergencia);
   DWC Manual, M486 y documentación de sensores de filamento (Duet3D). */
MDX.cap({
  id: 'monitoreo',
  n: 19,
  t: 'Monitoreo de impresiones',
  icon: 'eye',
  resumen: 'Cómo vigilar una impresión en la BIG-Meter V4 desde la pantalla y desde Duet Web Control: temperaturas, progreso y tiempo restante, extrusión y detectores, cámara, pausa, reanudación, cancelación, impresiones de varios días y precauciones de seguridad.',
  aut: 'OPERADOR',
  portada: 'W:IMG_20221030_120855.jpg',
  secs: [
    {
      id: 'principios', t: 'Principios de supervisión', aut: 'OPERADOR',
      b: [
        ['av', 'advertencia', 'Modix indica **no dejar la impresora sin supervisión mientras está en funcionamiento** y que el recinto cuente con detección de humo y llama operativa {MODIX}.', 'Supervisión'],
        ['ul', [
          'Presenciar siempre la referencia de ejes y la primera capa {MODIX}.',
          'Revisar la impresión de forma periódica según un plan de turnos definido por la División {ACP} {VERIFICAR}.',
          'Usar la supervisión remota (DWC) como complemento, no como sustituto de la presencia en el recinto {ACP}.',
          'Registrar en la bitácora cada intervención (pausa, cambio de filamento, babystepping, cancelación) {ACP}.'
        ]],
        ['figs', [['W:IMG_20221030_120855.jpg', 'Pantalla abatible de la BIG-Meter V4 IDEX con la pantalla de estado y el botón de emergencia (sitio web de Modix).'], ['W:IMG_20221030_123658.jpg', 'Operación de la BIG-Meter desde la pantalla táctil (sitio web de Modix).']]]
      ]
    },
    {
      id: 'pantalla', t: 'Seguimiento desde la pantalla táctil', aut: 'OPERADOR',
      b: [
        ['p', 'La pantalla PanelDue 7i muestra el estado general en la pestaña de estado. La interfaz es similar a la de DWC {MODIX}.'],
        ['fig', 'C104', 'Pantalla de estado durante una impresión (Modix).'],
        ['dl', [
          ['STOP', 'Paro de emergencia por software. No es una pausa.'],
          ['Current °C / Active °C / Standby °C', 'Temperatura actual, objetivo de trabajo y objetivo de espera de cada herramienta.'],
          ['Speed %, Fan %, Extruder %', 'Factor de velocidad, ventilador de capa y factor de extrusión aplicados durante la impresión.'],
          ['Pause', 'Pausa la impresión (ejecuta la macro de pausa del equipo).'],
          ['Baby step', 'Ajuste fino de Z en pasos de 0,02 mm {MODIX}.'],
          ['X, Y, Z (y U en IDEX)', 'Posición de los ejes. U corresponde al cabezal secundario.'],
          ['Time left', 'Tiempo restante estimado según el laminador, el consumo de filamento y el avance del archivo.']
        ]],
        ['av', 'precaucion', 'Cambiar «Speed %» o «Extruder %» durante la impresión afecta toda la pieza. Usarlo solo para correcciones puntuales y registrarlo {ACP}.']
      ]
    },
    {
      id: 'dwc', t: 'Seguimiento desde Duet Web Control', aut: 'OPERADOR',
      b: [
        ['p', 'La página **Status** de DWC no muestra información útil hasta que comienza un trabajo. Luego presenta el archivo, los tiempos por capa y las estimaciones, y permite ajustar ventilador, extrusión y velocidad en tiempo real {DUET}.'],
        ['fig', 'C106', 'Página Status de DWC con el panel de babystepping (Modix).'],
        ['tabla', ['Panel', 'Qué muestra o permite'], [
          ['Barra de progreso', 'Avance por capas y por filamento'],
          ['Job Control', 'Pausar; una vez en pausa, reanudar o cancelar'],
          ['Z Babystepping', 'Ajuste fino de Z (0,05 mm por clic en la configuración de Modix)'],
          ['Job Information', 'Altura, altura de capa, filamento y laminador usados, si el laminador los escribió en el encabezado'],
          ['Layer Chart', 'Tiempo de cada capa; todas o las últimas 30'],
          ['Estimaciones', 'Por filamento, avance del archivo, tiempo de capa, laminador y simulación']
        ], 'Página Status de DWC'],
        ['p', 'En el **Dashboard** se ven las temperaturas de cada herramienta con su gráfico, y en **Console** los mensajes del firmware.'],
        ['fig', 'C84', 'Dashboard de DWC: estado, herramientas, temperaturas, movimiento, extrusión y macros (Modix).'],
        ['guia', 'acceder-dwc']
      ]
    },
    {
      id: 'temperaturas', t: 'Temperaturas', aut: 'OPERADOR',
      b: [
        ['ul', [
          'Cada herramienta tiene temperatura **activa** (imprimiendo) y de **espera** (estacionada). En IDEX, la boquilla estacionada baja a su temperatura de espera.',
          'Si la temperatura no es estable y se aleja más de 15 °C del objetivo, el firmware muestra «Heating fault … temperature excursion exceeded 15.0°C» y apaga el calentador como medida de seguridad {MODIX}.',
          'Una lectura de unos 2000 °C indica termistor desconectado {MODIX}.',
          'La cama de la BIG-Meter es de corriente alterna con controlador de temperatura propio; qué temperatura de cama muestran la pantalla y DWC en el equipo de la ACP: {VERIFICAR}.'
        ]],
        ['av', 'advertencia', 'Ante un error de calentamiento no se debe reanudar ni reiniciar repetidamente: se registra el mensaje y se sigue el diagnóstico. Las revisiones de calentadores y termistores las realiza un técnico con el equipo apagado {TEC}.'],
        ['diag', 'temp-inestable']
      ]
    },
    {
      id: 'progreso', t: 'Progreso y tiempo restante', aut: 'OPERADOR',
      b: [
        ['p', 'DWC calcula varias estimaciones: consumo de filamento, avance del archivo, tiempo por capa, tiempo del laminador y tiempo de simulación. Su exactitud varía con cada trabajo; la simulación previa da el valor más preciso {DUET}.'],
        ['ul', [
          'En IDEX, el tiempo del laminador no incluye los cambios de herramienta (unos 30 s cada uno) {MODIX}.',
          'Comparar el filamento restante en el carrete con el consumo pendiente en los trabajos largos.'
        ]]
      ]
    },
    {
      id: 'extrusion', t: 'Extrusión y detectores', aut: 'OPERADOR',
      b: [
        ['p', 'La BIG-Meter V4 incorpora de serie dos detectores con funciones distintas que no deben confundirse:'],
        ['tabla', ['Detector', 'Qué vigila', 'Qué ocurre al activarse'], [
          ['Detector de atascos (clog detector), uno por cabezal', 'Codificador sensible que detecta atascos del hotend, nudos en el carrete, fin del filamento y subextrusión {MODIX}', 'Pausa del trabajo según la configuración del firmware {VERIFICAR}'],
          ['Detector de choque (crash detector), inductivo', 'Que la cama suba contra el cabezal si falla la sonda BLTouch {MODIX}', 'El equipo queda en estado «Halted» mientras el LED del detector esté encendido {MODIX}']
        ], 'Detector de atascos frente a detector de choque'],
        ['pasos', [
          { t: 'Si el trabajo se pausa por el detector de atascos', d: 'Revisar el filamento del cabezal correspondiente: carrete vacío, nudo, filamento roto, engranaje con restos o boquilla obstruida.' },
          { t: 'Corregir la causa', d: 'Usar la macro Filament change si hay que reemplazar el filamento: lleva el cabezal al frente izquierdo y descarga; tras insertar el nuevo, «continue» extruye y «resume» reanuda desde el mismo punto {MODIX}.' },
          { t: 'Reanudar solo con la causa resuelta', d: 'Reanudar sin corregir la causa provoca nuevas pausas o una pieza defectuosa.' }
        ]],
        ['av', 'peligro', 'No desactivar ni puentear los detectores para «terminar» una impresión. Si un detector se activa sin causa aparente, se informa al técnico {TEC}.'],
        ['diag', 'sensor-filamento'],
        ['diag', 'pausa-sin-motivo'],
        ['diag', 'detector-choque']
      ]
    },
    {
      id: 'camara', t: 'Cámara', aut: 'OPERADOR',
      b: [
        ['p', 'Duet Web Control permite mostrar la imagen de una cámara IP configurándola en **Settings › General › Webcam** {DUET}. La especificación Gen4 de la BIG-Meter no incluye cámara de serie.'],
        ['ul', [
          'Cámara instalada en el equipo de la ACP: {VERIFICAR}.',
          'Cualquier cámara debe conectarse solo a la red institucional autorizada y con aprobación de Tecnología {ACP}.',
          'La cámara no sustituye la presencia en el recinto.'
        ]],
        ['pendiente', 'Vista de la cámara de supervisión (si existe) mostrada en DWC del equipo de la ACP.']
      ]
    },
    {
      id: 'pausa', t: 'Pausa y reanudación', aut: 'OPERADOR',
      b: [
        ['p', 'Al pausar, el firmware ejecuta la macro `pause.g` y, al reanudar, `resume.g`; las acciones (retraer, apartar el cabezal) dependen de esas macros del equipo {DUET}.'],
        ['pasos', [
          { t: 'Pausar', d: 'Botón **Pause** en la pantalla o en Job Control de DWC.' },
          { t: 'Esperar a que se detenga', d: 'El cabezal termina el movimiento en curso y se aparta según la macro de pausa.' },
          { t: 'Intervenir', d: 'Hacer solo lo necesario: cambio de filamento, retirar un hilo suelto lejos del cabezal caliente, verificar algo visualmente.' },
          { t: 'Reanudar', d: 'Botón **Resume**. Observar las primeras líneas tras reanudar.' }
        ]],
        ['av', 'precaucion', 'Durante la pausa, la boquilla puede seguir caliente según la macro {VERIFICAR}. No dejar el trabajo en pausa largos períodos: el material se degrada en la boquilla caliente y la pieza se enfría y puede despegarse {MODIX} {ACP}.'],
        ['av', 'peligro', 'La pausa **no** es un estado seguro para meter las manos en el área de impresión: los motores siguen energizados y las superficies están calientes. Para intervenciones mecánicas se usa el procedimiento de mantenimiento, no la pausa.']
      ]
    },
    {
      id: 'cancelar', t: 'Cancelación', aut: 'OPERADOR',
      b: [
        ['p', 'En DWC, una vez pausado el trabajo, se puede **cancelar**; se ejecuta la macro `cancel.g` {DUET}. Desde la pantalla, la cancelación también se hace desde el estado de pausa.'],
        ['ul', [
          'Cancelar cuando la pieza se despegó, hay spaghetti, desplazamiento de capas, la primera capa es irrecuperable o el material es el equivocado.',
          'Tras cancelar, esperar a que boquillas y cama se enfríen antes de retirar restos; usar guantes.',
          'Revisar después si el BLTouch se dañó, si el cabezal se mueve libremente y si cada eje hace la referencia por separado {MODIX}.'
        ]],
        ['av', 'info', 'RepRapFirmware 3.1 y posteriores permiten cancelar un objeto individual (`M486`) si el laminador etiquetó los objetos en el G-code. Su uso en la ACP requiere validación técnica {DUET} {VERIFICAR}.'],
        ['p', 'Diferencia con el paro de emergencia: ver [capítulo 18](#/cap/primera-impresion/cancelar) y [capítulo 2](#/cap/seguridad).']
      ]
    },
    {
      id: 'largas', t: 'Impresiones de larga duración', aut: 'OPERADOR',
      b: [
        ['check', 'mon-larga-duracion', [
          'Prueba pequeña previa realizada {MODIX}.',
          'Filamento suficiente para todo el trabajo, sin nudos y seco {MODIX}.',
          'Materiales solubles en cámara sellada también durante la impresión {MODIX}.',
          'Turnos de supervisión asignados y registrados {ACP}.',
          'Detector de humo operativo y extintor accesible {MODIX} {ACP}.',
          'Responsable de contacto definido para emergencias fuera de horario {ACP}.'
        ]],
        ['h', 'Corte de energía'],
        ['p', 'La configuración de Modix guarda las coordenadas de la última capa durante la impresión. Tras un corte, la macro **Power out recovery** continúa desde la última capa {MODIX}.'],
        ['ul', [
          'Antes de ejecutar la macro, la cama debe haber alcanzado su temperatura de impresión original {MODIX}.',
          'Estar presente durante la reanudación: si algo no se guardó bien o se movió, la reanudación puede fallar; en ese caso cancelar de inmediato {MODIX}.'
        ]],
        ['h', 'Cambio automático de filamento con IDEX'],
        ['p', 'Con el mismo filamento en ambos cabezales, Modix describe el uso del IDEX como cambiador automático: al detectar fin de filamento, la impresora cambia de cabezal {MODIX}. Disponibilidad en la configuración instalada: {VERIFICAR}.'],
        ['video', 'JILVWyzOBjU']
      ]
    },
    {
      id: 'seguridad', t: 'Precauciones especiales de seguridad', aut: 'OPERADOR',
      b: [
        ['ul', [
          'Cabezales y cama alcanzan altas temperaturas: no tocar en caliente {MODIX}.',
          'No apoyarse ni subirse a la cama, al bastidor ni a la tapa superior {MODIX}.',
          'Durante el movimiento de cualquier eje, mantener personas y objetos alejados del cabezal y de la cama {MODIX}.',
          'No guardar objetos dentro de la impresora {MODIX}.',
          'En emergencia: STOP en la pantalla o desconectar la impresora de la toma {MODIX}.',
          'El botón de emergencia del frente de la Gen4 es un reinicio por software del controlador {MODIX}. Si corta o no el calentador AC de la cama: {VERIFICAR}.',
          'Para materiales distintos de PLA, Modix recomienda un filtro de aire (MAAF) y ventilación del recinto {MODIX} {OPC}.',
          'No abrir la caja eléctrica sin desconectar el equipo {MODIX}.'
        ]],
        ['av', 'peligro', 'Humo, olor a quemado, chispas o llama: paro de emergencia, desconectar si es seguro, alejar a las personas y aplicar el plan de emergencia del edificio.', 'Emergencia']
      ]
    },
    {
      id: 'remoto', t: 'Supervisión remota y red', aut: 'OPERADOR',
      b: [
        ['ul', [
          'Acceder a DWC solo desde la red institucional autorizada ([capítulo 8](#/cap/red)).',
          'No exponer la impresora a internet ni abrir puertos {ACP}.',
          'No iniciar la referencia de ejes ni una impresión de forma remota {MODIX}.',
          'Si se pierde la conexión con DWC, la impresión continúa desde la tarjeta SD; verificar en la pantalla del equipo.'
        ]],
        ['diag', 'perdida-comunicacion']
      ]
    }
  ],
  fuentes: [
    { cat: 'Modix', t: 'Safety Guidelines', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-guidelines/' },
    { cat: 'Modix', t: 'V4 – General Macros Guide (Filament change, Power out recovery)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'Gen4' },
    { cat: 'Modix', t: 'General Troubleshooting (Heater fault)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/general-troubleshooting/' },
    { cat: 'Modix', t: 'Crash Detector Calibration (estado Halted)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/crash-detector-calibration/' },
    { cat: 'Modix', t: 'Tech Specs – Generation 4 (detectores, botón de emergencia, filtro de aire, IDEX)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4, 03-10-2023' },
    { cat: 'Duet', t: 'Duet Web Control Manual (Status, Job Control, Webcam)', a: 'Duet3D', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' },
    { cat: 'RepRapFirmware', t: 'M486: Object cancellation', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m486-object-cancellation', v: 'RRF 3.1+' },
    { cat: 'Duet', t: 'Filament monitors', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Connecting_hardware/Sensors_filament' }
  ]
});
