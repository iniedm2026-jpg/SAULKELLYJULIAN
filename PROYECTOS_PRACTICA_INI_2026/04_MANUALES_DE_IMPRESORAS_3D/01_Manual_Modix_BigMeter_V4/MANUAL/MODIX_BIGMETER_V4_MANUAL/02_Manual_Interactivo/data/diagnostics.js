/* =====================================================================
   Árboles de diagnóstico — Manual interactivo Modix BIG-Meter V4.
   Basados en la documentación de Modix (Gen4/V4) y Duet3D. Finales:
   'accion' = el operador puede actuar; 'ok' = resuelto; 'stop' = PELIGRO, detener y pedir técnico;
   'tecnico' = escalar a técnico autorizado. Los comandos sugeridos son solo de consulta.
   Reglas: nunca conectar ni desconectar conectores o sensores con la electrónica energizada;
   nunca desactivar ni puentear sensores de seguridad; no publicar datos de red.
   ===================================================================== */
(function () {
  'use strict';
  MDX.diagCats = [
    { id: 'Energía y arranque', icon: 'power' },
    { id: 'Red y comunicación', icon: 'wifi' },
    { id: 'Temperatura', icon: 'thermo' },
    { id: 'Extrusión', icon: 'nozzle' },
    { id: 'Movimiento y ejes', icon: 'axes' },
    { id: 'Sensores y calibración', icon: 'sensor' },
    { id: 'IDEX', icon: 'idex' },
    { id: 'Errores del firmware', icon: 'terminal' },
    { id: 'Calidad', icon: 'layers' }
  ];
  function Q(q, op) { return { q: q, op: op }; }
  function F(fin, t, links, cmd) { var o = { fin: fin, t: t }; if (links) o.links = links; if (cmd) o.cmd = cmd; return o; }
  function D(id, t, cat, sint, nodos) { MDX.diag({ id: id, t: t, cat: cat, sint: sint, ini: 'n1', nodos: nodos }); }
  var NOCON = ' Nunca conecte ni desconecte conectores o sensores con la electrónica energizada.';
  var STOP_HUMO = 'PELIGRO. No toque el equipo ni partes dañadas. Si puede hacerlo sin riesgo, pulse el paro de emergencia y apague el interruptor general o el del circuito. Aléjese, avise a Seguridad y a un técnico autorizado. No vuelva a encender hasta que el técnico lo revise.';

  /* ======================= ENERGÍA Y ARRANQUE ======================= */
  D('no-enciende', 'La impresora no enciende', 'Energía y arranque', ['no enciende', 'sin energía', 'apagada', 'no arranca', 'pantalla negra'], {
    n1: Q('¿Hay olor a quemado, humo, chispas o cables de alimentación dañados?', [['Sí', 'stop1'], ['No', 'n2']]),
    stop1: F('stop', STOP_HUMO, ['#/cap/seguridad']),
    n2: Q('¿Enciende alguna parte: LED de la Duet, pantalla o controladores Autonics de la cama?', [['Nada enciende', 'n3'], ['Solo los controladores Autonics', 'tec2'], ['Los LED encienden, pero la pantalla no', 'a3']]),
    n3: Q('Con el interruptor frontal apagado, ¿están los cables de alimentación bien enchufados en sus tomas dedicadas (sin regletas)?', [['No', 'a1'], ['Sí', 'n4']]),
    a1: F('accion', 'Con el interruptor frontal apagado, enchufe cada cable de alimentación en su toma dedicada (Modix: una toma de 15 A o más por cable, sin regletas). Luego encienda. Al arrancar, los LED de la Duet se encienden, el BLTouch hace su autoprueba y la pantalla muestra el arranque.', ['#/guia/encender', '#/cap/encendido']),
    n4: Q('¿Está liberado el botón de paro tipo hongo (no queda hundido)?', [['No, está hundido', 'a2'], ['Sí', 'n5']]),
    a2: F('accion', 'Gire el botón de hongo para liberarlo y vuelva a encender. Si el paro se activó por un peligro, confirme primero que la causa se eliminó.', ['#/guia/recuperar-paro', '#/cap/seguridad']),
    n5: Q('¿Hay energía en la toma (otros equipos del mismo circuito funcionan)?', [['No', 'a4'], ['Sí', 'tec1']]),
    a4: F('accion', 'El problema está en la instalación del edificio. Avise a mantenimiento eléctrico de la ACP. No use extensiones ni regletas comunes.', ['#/cap/seguridad']),
    tec1: F('tecnico', 'Posible falla de la fuente de 24 V, de un fusible o de la conexión interna. Solo un técnico autorizado abre la caja electrónica, con todas las alimentaciones desconectadas y tras esperar 1 minuto (energía almacenada).' + NOCON, ['#/cap/mant-electronica', '#/componentes']),
    tec2: F('tecnico', 'La cama (alimentada desde la red por los Autonics) tiene energía, pero la electrónica de 24 V no. Posible falla de la fuente o de su cable. Avise a un técnico autorizado.', ['#/cap/mant-electronica']),
    a3: F('accion', 'La electrónica arranca; el problema está en la pantalla. Siga el diagnóstico de la pantalla.', ['#/diagnostico/pantalla', '#/cap/pantalla'])
  });

  D('pantalla', 'La pantalla PanelDue no enciende o no responde', 'Energía y arranque', ['pantalla', 'PanelDue', 'táctil', 'no responde', 'pantalla en blanco'], {
    n1: Q('¿Cómo está la pantalla?', [['Completamente apagada', 'n2'], ['Encendida, pero no responde al tacto', 'n4'], ['Muestra un mensaje o se queda en el arranque', 'a2']]),
    n2: Q('Al encender, ¿el BLTouch hace su autoprueba (la punta baja y sube) y se enciende el LED del cabezal?', [['Sí', 'n3'], ['No', 'a1']]),
    a1: F('accion', 'La electrónica no arranca: no es un problema de la pantalla. Siga el diagnóstico «La impresora no enciende».', ['#/diagnostico/no-enciende']),
    n3: Q('¿Puede abrir Duet Web Control desde un equipo autorizado?', [['Sí', 'tec1'], ['No', 'tec2']]),
    tec1: F('tecnico', 'La Duet funciona: la falla está en la pantalla o en su cable de 4 hilos (el cable plano de 10 pines no es compatible con la Meter). Mientras tanto use DWC. Revisión solo por técnico, con el equipo apagado.' + NOCON, ['#/cap/pantalla', '#/cap/dwc']),
    tec2: F('tecnico', 'Ni la pantalla ni DWC responden. Siga «La Duet no responde» y avise a un técnico.', ['#/diagnostico/duet-no-responde']),
    n4: Q('¿Se movió o apretó recientemente el soporte de la pantalla?', [['Sí', 'a3'], ['No', 'n5']]),
    a3: F('accion', 'Modix indica que los tornillos del soporte demasiado apretados pueden bloquear el tacto. Con el equipo apagado, afloje ligeramente los tornillos del soporte (sin tocar el cable) y encienda de nuevo.', ['#/cap/pantalla']),
    n5: Q('¿Responde tras apagar, esperar 1 minuto y volver a encender?', [['Sí', 'ok1'], ['No', 'tec3']]),
    ok1: F('ok', 'Resuelto. Si se repite, anótelo en la bitácora con la hora y lo que se estaba haciendo.', ['#/bitacora']),
    tec3: F('tecnico', 'Posible falla de la pantalla táctil o de su firmware. Use DWC y avise a un técnico.', ['#/cap/pantalla', '#/cap/firmware'], ['M115']),
    a2: F('accion', 'Anote el mensaje exacto. Si menciona firmware o versión, avise a un técnico (Modix soporta RepRapFirmware 3.5.3). Consulte la tabla de mensajes de error.', ['#/cap/resolucion', '#/cap/firmware'], ['M115'])
  });

  D('duet-no-responde', 'La Duet no responde (ni pantalla ni DWC)', 'Energía y arranque', ['Duet', 'no responde', 'bloqueada', 'colgada', 'reinicia'], {
    n1: Q('¿Hay olor a quemado o humo cerca de la caja electrónica?', [['Sí', 'stop1'], ['No', 'n2']]),
    stop1: F('stop', STOP_HUMO, ['#/cap/seguridad']),
    n2: Q('¿Responde la pantalla PanelDue?', [['Sí, pero DWC no abre', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'La Duet funciona; el problema es de red. Siga el diagnóstico de WiFi.', ['#/diagnostico/wifi', '#/diagnostico/sin-ip']),
    n3: Q('¿La última indicación visible fue «Halted» o un paro de emergencia?', [['Sí', 'a2'], ['No', 'n4']]),
    a2: F('accion', 'El firmware está detenido por un paro. Siga la guía de recuperación tras un paro.', ['#/guia/recuperar-paro', '#/diagnostico/halted'], ['M999']),
    n4: Q('Tras apagar, esperar 1 minuto y encender, ¿hace el BLTouch su autoprueba?', [['Sí', 'n5'], ['No', 'tec1']]),
    tec1: F('tecnico', 'La Duet no arranca. Posible falla de alimentación, tarjeta SD o placa. Solo un técnico autorizado revisa la caja electrónica, con el equipo desconectado.' + NOCON, ['#/cap/mant-electronica']),
    n5: Q('¿Se bloqueó al iniciar un archivo o una macro concreta?', [['Sí', 'a3'], ['No', 'tec2']]),
    a3: F('accion', 'No repita ese archivo. Vuelva a laminarlo con el perfil Meter_V4 y anote el nombre del archivo o macro en la bitácora. Si es una macro de Modix, avise a un técnico.', ['#/cap/laminado', '#/bitacora']),
    tec2: F('tecnico', 'Bloqueos sin causa clara. Un técnico obtiene el informe de diagnóstico con M122 y revisa la tarjeta SD y el firmware.', ['#/cap/firmware', '#/cap/archivos'], ['M122', 'M115'])
  });

  /* ======================= RED Y COMUNICACIÓN ======================= */
  D('wifi', 'No conecta a la red WiFi', 'Red y comunicación', ['WiFi', 'red', 'no conecta', 'DWC no abre', 'módulo WiFi'], {
    n1: Q('Consulte el estado del módulo con M552 en la consola de la pantalla. ¿Qué indica?', [['«no known networks found» o el módulo está inactivo', 'n2'], ['Conectado a la red', 'a4'], ['Módulo desactivado o sin respuesta', 'tec2']]),
    n2: Q('¿Confirmó TI que la red autorizada para la impresora está disponible en esa área?', [['No', 'a1'], ['Sí', 'n3']]),
    a1: F('accion', 'Consulte a TI de la ACP. No cree redes ni puntos de acceso propios: el modo punto de acceso de la Duet solo se usa con autorización de TI. No anote datos de red en este manual.', ['#/cap/red']),
    n3: Q('¿TI verificó que la red guardada en la impresora coincide exactamente con la autorizada (M587 lista las redes; distingue mayúsculas y caracteres especiales)?', [['No o no sé', 'a2'], ['Sí', 'n4']]),
    a2: F('accion', 'Solicite a TI que revise o vuelva a registrar la red con la guía de conexión. Modix ofrece la macro «WiFi reset» en la pantalla; úsela solo con indicación de TI.', ['#/guia/conectar-wifi', '#/cap/red'], ['M587', 'M552']),
    n4: Q('En el informe de M122, ¿la señal es más débil que −70 dBm?', [['Sí', 'a3'], ['No', 'tec1']]),
    a3: F('accion', 'Señal débil. Compruebe que nada metálico tape la antena de la caja electrónica. La mejora de cobertura la decide TI.', ['#/cap/red', '#/componentes'], ['M122']),
    tec1: F('tecnico', 'Señal suficiente pero sin conexión. TI revisa la autorización del equipo en la red.', ['#/cap/red']),
    a4: F('accion', 'El módulo está conectado. Si DWC no abre, siga el diagnóstico «No obtiene dirección o no abre DWC».', ['#/diagnostico/sin-ip']),
    tec2: F('tecnico', 'Posible falla del firmware del módulo WiFi. Un técnico lo reinstala (M997 S1) con respaldo previo y coordinación con TI.', ['#/cap/firmware', '#/cap/red'], ['M115'])
  });

  D('sin-ip', 'No obtiene dirección o no abre DWC', 'Red y comunicación', ['dirección', 'IP', 'DWC', 'navegador', 'no carga'], {
    n1: Q('¿La pantalla informa que el módulo WiFi está conectado y muestra una dirección?', [['Sí', 'n2'], ['No', 'a1']]),
    a1: F('accion', 'El módulo no está conectado. Siga el diagnóstico de WiFi.', ['#/diagnostico/wifi'], ['M552']),
    n2: Q('¿El computador desde el que intenta entrar está en la misma red autorizada?', [['No o no sé', 'a2'], ['Sí', 'n3']]),
    a2: F('accion', 'Consulte a TI qué equipos pueden acceder a la impresora. No abra puertos ni exponga la impresora a internet.', ['#/cap/red']),
    n3: Q('¿Escribió en el navegador la dirección que muestra la pantalla en este momento (no una anterior)?', [['No', 'a3'], ['Sí, pero no carga', 'n4']]),
    a3: F('accion', 'Use la dirección que muestra la pantalla; puede cambiar tras reiniciar. No la anote en documentos públicos.', ['#/guia/acceder-dwc', '#/cap/dwc']),
    n4: Q('¿Otro computador autorizado sí abre DWC?', [['Sí', 'a4'], ['No', 'tec1']]),
    a4: F('accion', 'El problema está en su computador: pruebe otro navegador o limpie la caché. Si persiste, consulte a soporte de TI.', ['#/cap/dwc']),
    tec1: F('tecnico', 'Ningún equipo accede. TI revisa la red y la reserva de dirección.', ['#/cap/red'], ['M552'])
  });

  D('perdida-comunicacion', 'Pérdida de comunicación durante el uso', 'Red y comunicación', ['desconexión', 'conexión perdida', 'DWC se desconecta', 'pantalla congelada'], {
    n1: Q('¿Qué se pierde?', [['La conexión de DWC', 'n2'], ['La pantalla deja de actualizarse', 'n4'], ['Todo, y el equipo se reinicia', 'n5']]),
    n2: Q('¿La impresión continúa normalmente?', [['Sí', 'n3'], ['No', 'n5']]),
    n3: Q('En el informe de M122, ¿la señal es más débil que −70 dBm?', [['Sí', 'a2'], ['No', 'a1']]),
    a1: F('accion', 'La impresión se ejecuta desde la tarjeta SD de la Duet: no la relance. Vuelva a abrir DWC con la dirección que muestra la pantalla. Evite tener varias sesiones abiertas.', ['#/cap/dwc', '#/cap/monitoreo']),
    a2: F('accion', 'Señal débil. Supervise desde la pantalla y pida a TI que evalúe la cobertura.', ['#/diagnostico/wifi'], ['M122']),
    n4: Q('¿DWC sigue respondiendo mientras la pantalla está congelada?', [['Sí', 'tec1'], ['No', 'n5']]),
    tec1: F('tecnico', 'Posible falla del cable de 4 hilos de la pantalla o de la pantalla. Revisión por técnico con el equipo apagado.' + NOCON, ['#/cap/pantalla']),
    n5: Q('¿Hubo cortes o bajones de energía en el edificio?', [['Sí', 'tec2'], ['No', 'tec3']]),
    tec2: F('tecnico', 'Problema de alimentación. Avise a mantenimiento eléctrico. Modix menciona un UPS opcional y la macro «Power out recovery» (solo con el operador presente).', ['#/cap/encendido', '#/guia/recuperar-paro']),
    tec3: F('tecnico', 'Reinicios sin corte de energía: un técnico revisa el informe M122 y los cables de la cadena portacables con el equipo apagado.', ['#/cap/mant-electronica'], ['M122'])
  });

  /* ============================ TEMPERATURA ============================ */
  D('cama-no-calienta', 'La cama no calienta', 'Temperatura', ['cama', 'no calienta', 'Autonics', 'zona fría', 'bed'], {
    n1: Q('¿Hay olor a quemado, humo o cables dañados cerca de la cama o de los controladores?', [['Sí', 'stop1'], ['No', 'n2']]),
    stop1: F('stop', STOP_HUMO + ' Los calentadores y controladores de la cama funcionan con tensión de red.', ['#/cap/seguridad']),
    n2: Q('¿Están encendidas las pantallas de los controladores Autonics?', [['No', 'n3'], ['Sí', 'n4']]),
    n3: Q('¿Están encendidos los interruptores de la cama junto a los controladores?', [['No', 'a1'], ['Sí', 'tec1']]),
    a1: F('accion', 'Encienda los interruptores de la cama y fije la temperatura en cada controlador.', ['#/cap/cama', '#/componentes']),
    tec1: F('tecnico', 'Sin alimentación en los controladores o falla del calentador. Circuito con tensión de red: solo técnico autorizado, con el equipo desconectado.', ['#/cap/cama', '#/cap/mant-electronica']),
    n4: Q('¿Falla una sola zona o todas?', [['Una sola zona', 'n5'], ['Todas', 'n6']]),
    n5: Q('¿El controlador de esa zona muestra un código de error o una lectura anómala?', [['Sí', 'tec1'], ['No', 'a2']]),
    a2: F('accion', 'Compruebe la consigna de esa zona (Modix recomienda 5 °C más que la temperatura deseada) y que su interruptor esté encendido. Espere: la cama de la Meter tarda en calentar. No cambie parámetros del controlador.', ['#/cap/cama']),
    n6: Q('¿Fijó la temperatura en los controladores Autonics (no solo en el laminador)?', [['No', 'a3'], ['Sí', 'tec1']]),
    a3: F('accion', 'En la Meter V4 la cama la regulan los controladores Autonics, independientes de la Duet. Fije la consigna en cada controlador. Si M140/M190 del laminador tienen efecto está POR VERIFICAR.', ['#/cap/cama', '#/verificar'])
  });

  D('boquilla-no-calienta', 'La boquilla no calienta', 'Temperatura', ['hotend', 'boquilla', 'no calienta', 'heater', '2000'], {
    n1: Q('¿Hay humo, olor a quemado o cables dañados en el cabezal?', [['Sí', 'stop1'], ['No', 'n2']]),
    stop1: F('stop', STOP_HUMO, ['#/cap/seguridad']),
    n2: Q('¿Qué temperatura muestra el hotend?', [['Un valor absurdo (por ejemplo 2000 °C) o negativo', 'tec1'], ['Temperatura ambiente y no sube', 'n3'], ['Sube, pero aparece «Heating fault»', 'a1']]),
    tec1: F('tecnico', 'Lectura fuera de rango: sensor PT1000 abierto o en corto, o cable dañado. Técnico, con el equipo apagado y el cabezal frío.' + NOCON, ['#/cap/mant-hotends', '#/componentes']),
    a1: F('accion', 'Siga el diagnóstico de temperatura inestable.', ['#/diagnostico/temp-inestable']),
    n3: Q('¿Hay una falla de calentador activa o el estado es «Halted»?', [['Sí', 'a2'], ['No', 'n4']]),
    a2: F('accion', 'Identifique y corrija la causa antes de reiniciar la falla (M562) o el firmware (M999). Si la falla se repite, no insista: avise a un técnico.', ['#/guia/recuperar-paro', '#/cap/resolucion'], ['M122']),
    n4: Q('¿Seleccionó la herramienta correcta (T0 primario, T1 secundario) y fijó su temperatura activa?', [['No', 'a3'], ['Sí', 'n5']]),
    a3: F('accion', 'Seleccione la herramienta y fije la temperatura activa (no solo la de espera). El calentador 0 es el primario y el 1 el secundario.', ['#/cap/pantalla', '#/cap/dwc']),
    n5: Q('¿El otro cabezal sí calienta?', [['Sí', 'tec2'], ['No, ninguno calienta', 'tec3']]),
    tec2: F('tecnico', 'Falla del calentador de 50 W o de su cable en ese cabezal. Reemplazo por técnico, con el equipo apagado; después, afinar PID.', ['#/cap/mant-hotends', '#/guia/pid-hotend']),
    tec3: F('tecnico', 'Ningún hotend calienta: posible fusible (rojo: calentadores del hotend y motores) o falla de la placa. Solo técnico, con el equipo desconectado.', ['#/cap/mant-electronica'])
  });

  D('temp-inestable', 'Temperatura inestable o «Heating fault»', 'Temperatura', ['Heating fault', 'temperature excursion', 'oscila', 'PID', 'inestable'], {
    n1: Q('¿Aparece «Heating fault … temperature excursion exceeded»?', [['Sí', 'n2'], ['No, solo oscila', 'n4']]),
    n2: Q('¿La falla aparece al encender el ventilador de capa?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'El aire del ventilador de capa enfría el bloque. Compruebe la funda de silicona y la orientación del conducto. Repita la afinación PID con el parámetro F de velocidad del ventilador.', ['#/guia/pid-hotend', '#/cap/mant-hotends']),
    n3: Q('¿Se hizo una afinación PID después del último cambio de calentador, sensor o hotend?', [['No', 'a2'], ['Sí', 'n5']]),
    a2: F('accion', 'Ejecute la macro de PID del cabezal afectado (220–270 °C, unos 10 minutos) con supervisión. Los resultados se guardan en PID_tune_E0.g o PID_tune_E1.g.', ['#/guia/pid-hotend']),
    n4: Q('¿La gráfica de temperatura muestra picos irregulares (no una curva suave)?', [['Sí, picos', 'tec1'], ['No, oscilación suave', 'a2']]),
    n5: Q('Con el cabezal frío, ¿están firmes los tornillos del calentador y el prisionero del PT1000?', [['No o no sé', 'tec2'], ['Sí', 'tec1']]),
    tec1: F('tecnico', 'Picos irregulares suelen indicar un sensor o un cable defectuoso (por ejemplo, roto dentro de la cadena portacables). Revisión por técnico con el equipo apagado.' + NOCON, ['#/cap/mant-hotends', '#/cap/resolucion']),
    tec2: F('tecnico', 'Calentador o sensor flojos. El prisionero del PT1000 no debe apretarse en exceso. Ajuste por técnico con el cabezal frío y el equipo apagado.', ['#/cap/mant-hotends'])
  });

  /* ============================== EXTRUSIÓN ============================== */
  D('no-sale-filamento', 'No sale filamento o hay subextrusión', 'Extrusión', ['atasco', 'clog', 'subextrusión', 'no extruye', 'no sale'], {
    n1: Q('¿El hotend alcanzó la temperatura del material?', [['No', 'a1'], ['Sí', 'n2']]),
    a1: F('accion', 'Siga el diagnóstico «La boquilla no calienta».', ['#/diagnostico/boquilla-no-calienta']),
    n2: Q('Con la herramienta seleccionada, extruya 100 mm a 5 mm/s (no a 15 mm/s o más). ¿Qué hace el motor del extrusor?', [['No gira', 'n3'], ['Gira con clics o patina', 'n4'], ['Gira pero sale poco material', 'n5']]),
    n3: Q('¿La consola informa extrusión en frío o que no hay herramienta seleccionada?', [['Sí', 'a2'], ['No', 'tec1']]),
    a2: F('accion', 'El firmware impide extruir por debajo de la temperatura mínima o sin herramienta activa. Seleccione T0 o T1 y espere a la temperatura.', ['#/guia/diagnosticar-extrusion'], ['M302']),
    tec1: F('tecnico', 'El motor del extrusor no responde: posible cable, motor o controlador. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-extrusores']),
    n4: Q('¿El filamento está mordido o aplastado por los engranajes?', [['Sí', 'a3'], ['No', 'a4']]),
    a3: F('accion', 'Retire el filamento, corte la parte dañada y limpie los engranajes. Ajuste el tensor: apretar por completo y aflojar 1 a 2 vueltas (rígido) o 3 a 4 (flexible).', ['#/guia/limpiar-extrusores', '#/guia/retirar-filamento']),
    a4: F('accion', 'Probable obstrucción en la boquilla o el heatbreak. Haga una extracción en frío (cold pull). Si se repite, cambie la boquilla apretándola en caliente (al menos 270 °C). Con guantes térmicos.', ['#/guia/limpiar-boquillas', '#/guia/cambiar-boquilla', '#/cap/mant-hotends']),
    n5: Q('En el laminador, ¿el diámetro es 1.75 mm y la velocidad adecuada (máx. 50 mm/s con boquilla de 0.8 mm)?', [['No', 'a5'], ['Sí', 'a6']]),
    a5: F('accion', 'Corrija el perfil: Cura usa 2.85 mm por defecto. Use el perfil Meter_V4 de Modix y reduzca la velocidad.', ['#/cap/laminado']),
    a6: F('accion', 'Revise: filamento húmedo (séquelo), carrete trabado o enredado, curvas cerradas en el PTFE, temperatura (+5 °C) y, con PLA, abra la tapa para evitar calor en el disipador.', ['#/cap/materiales', '#/guia/diagnosticar-extrusion'])
  });

  D('extrusor-ruido', 'El extrusor hace ruido o clics', 'Extrusión', ['clic', 'ruido extrusor', 'salta', 'patina', 'chasquido'], {
    n1: Q('¿Qué tipo de ruido es?', [['Clics periódicos al imprimir', 'n2'], ['Chirrido o zumbido continuo del motor', 'n5']]),
    n2: Q('¿Ocurre sobre todo en la primera capa?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'La boquilla está demasiado cerca de la cama. Revise el Z-offset.', ['#/guia/z-offset', '#/cap/calibracion'], ['G31']),
    n3: Q('¿La temperatura es la recomendada para el material?', [['No', 'a2'], ['Sí', 'n4']]),
    a2: F('accion', 'Ajuste la temperatura (Modix sugiere probar +5 °C ante subextrusión).', ['#/cap/materiales']),
    n4: Q('¿Imprime rápido o con mucho caudal (boquilla de 0.8 mm a más de 50 mm/s)?', [['Sí', 'a3'], ['No', 'a4']]),
    a3: F('accion', 'Reduzca velocidad o caudal en el laminador.', ['#/cap/laminado']),
    a4: F('accion', 'Revise el tensor, limpie los engranajes y descarte una obstrucción parcial siguiendo la guía de extrusión.', ['#/guia/diagnosticar-extrusion', '#/diagnostico/no-sale-filamento']),
    n5: Q('¿El motor se calienta mucho o hace ruido sin extruir?', [['Sí', 'tec1'], ['No', 'a5']]),
    tec1: F('tecnico', 'Posible falla del motor o del controlador. Técnico, con el equipo apagado.', ['#/cap/mant-extrusores']),
    a5: F('accion', 'Con el equipo apagado, compruebe que el prisionero del engranaje esté apretado sobre la cara plana del eje del motor.', ['#/cap/mant-extrusores', '#/guia/limpiar-extrusores'])
  });

  D('sensor-filamento', 'El sensor de filamento falla', 'Extrusión', ['sensor de filamento', 'detector de atascos', 'clog', 'falso atasco', 'M591'], {
    n1: Q('¿Qué ocurre?', [['Pausa por atasco aunque el filamento avanza', 'n2'], ['No detecta un atasco o fin de filamento real', 'n4'], ['Mensaje de error del sensor', 'tec3']]),
    n2: Q('¿El filamento pasa por la rueda del detector sin patinar y sin polvo?', [['No', 'a1'], ['Sí', 'n3']]),
    a1: F('accion', 'Con la impresión detenida, limpie el detector y compruebe el recorrido del filamento.', ['#/guia/diagnosticar-sensor-filamento', '#/cap/mant-sensores']),
    n3: Q('¿Ocurre con material flexible o con caudal muy bajo?', [['Sí', 'a2'], ['No', 'n5']]),
    a2: F('accion', 'La sensibilidad del sensor la ajusta un técnico (M591). No desactive ni puentee el sensor.', ['#/cap/mant-sensores'], ['M591']),
    n5: Q('¿Hay subextrusión real (poco material en la pieza)?', [['Sí', 'a3'], ['No', 'tec1']]),
    a3: F('accion', 'El sensor actúa correctamente. Siga el diagnóstico de subextrusión.', ['#/diagnostico/no-sale-filamento']),
    tec1: F('tecnico', 'Posible falla del sensor o de su cable. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-sensores']),
    n4: Q('Al consultar M591 D0 y M591 D1, ¿aparece el sensor habilitado?', [['No', 'tec2'], ['Sí', 'a4']]),
    tec2: F('tecnico', 'Sensor deshabilitado en la configuración. Un técnico lo habilita y registra el cambio. Nunca imprima con el sensor puenteado.', ['#/cap/mant-sensores'], ['M591']),
    a4: F('accion', 'Compruebe que el filamento pase realmente por el detector antes del PTFE.', ['#/guia/cargar-t0', '#/guia/cargar-t1']),
    tec3: F('tecnico', 'Anote el mensaje. Un técnico revisa el sensor y su conexión (Clog E0 / Clog E1) con el equipo apagado.' + NOCON, ['#/cap/mant-sensores', '#/cap/resolucion'], ['M591'])
  });

  /* ========================= MOVIMIENTO Y EJES ========================= */
  D('no-homing', 'No hace homing', 'Movimiento y ejes', ['homing', 'G28', 'origen', 'no llega a cero'], {
    n1: Q('¿Qué eje falla al hacer homing?', [['X', 'n2'], ['Y o U (cabezales)', 'n2'], ['Z (cama)', 'n5'], ['Todos', 'a6']]),
    n2: Q('¿Se mueve el motor de ese eje?', [['No', 'a1'], ['Sí, pero no se detiene y golpea el extremo', 'stop1'], ['Sí, pero se detiene antes de llegar', 'n3']]),
    a1: F('accion', 'Siga el diagnóstico «Los ejes no se mueven».', ['#/diagnostico/ejes-no-mueven']),
    stop1: F('stop', 'Pulse de inmediato el paro de emergencia. El final de carrera no se detecta y el eje puede dañarse. No repita el homing; avise a un técnico y siga el diagnóstico de finales de carrera.', ['#/diagnostico/final-carrera', '#/cap/finales']),
    n3: Q('Con el eje en reposo lejos del final, ¿M119 o Endstop Monitor muestran el final de carrera activado?', [['Sí', 'a2'], ['No', 'a3']]),
    a2: F('accion', 'El sensor indica activado sin estarlo: polvo, filamento u objeto en la ranura del sensor óptico. Límpielo con el equipo apagado.', ['#/diagnostico/final-carrera', '#/guia/verificar-finales'], ['M119']),
    a3: F('accion', 'Revise obstáculos en el recorrido (cables, filamento, piezas). Si no hay, avise a un técnico.', ['#/cap/finales']),
    n5: Q('¿La cama estaba al menos 10 mm por debajo del BLTouch y la punta se desplegó?', [['La punta no se desplegó', 'a4'], ['Se desplegó, pero la cama no se detuvo al tocar', 'stop2'], ['Sí, pero se detuvo con «Halted»', 'a5']]),
    a4: F('accion', 'Siga el diagnóstico «El BLTouch no se despliega».', ['#/diagnostico/bltouch-no-despliega']),
    stop2: F('stop', 'Apague inmediatamente la impresora (indicación de Modix). Riesgo de choque de la cama contra el cabezal. Avise a un técnico.', ['#/cap/bltouch', '#/cap/seguridad']),
    a5: F('accion', 'Actuó el detector de choque. Siga el diagnóstico de «Halted».', ['#/diagnostico/halted', '#/diagnostico/detector-choque']),
    a6: F('accion', 'Si ningún eje hace homing, revise si el firmware está en «Halted» o si hay un paro activo.', ['#/diagnostico/halted', '#/guia/recuperar-paro'], ['M119'])
  });

  D('ejes-no-mueven', 'Los ejes no se mueven', 'Movimiento y ejes', ['no se mueve', 'motor', 'eje bloqueado', 'zumba'], {
    n1: Q('¿No se mueve ningún eje o solo uno?', [['Ninguno', 'n2'], ['Solo uno', 'n4']]),
    n2: Q('¿Aparece un mensaje de ejes sin homing («insufficient axes homed»)?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'Haga homing de todos los ejes. No use la macro «Allow unhomed moves (!)»: Modix la marca como peligrosa.', ['#/cap/finales'], ['M114']),
    n3: Q('¿El estado es «Halted» o hay un paro de emergencia activo?', [['Sí', 'a2'], ['No', 'tec1']]),
    a2: F('accion', 'Siga la guía de recuperación tras un paro.', ['#/guia/recuperar-paro'], ['M999']),
    tec1: F('tecnico', 'Posible falla de alimentación de motores (fusible rojo) o de los controladores. Un técnico revisa el informe M122 y la electrónica con el equipo desconectado.', ['#/cap/mant-electronica'], ['M122']),
    n4: Q('¿El motor zumba o vibra sin girar?', [['Sí', 'n5'], ['No hace nada', 'tec2']]),
    n5: Q('¿Algo bloquea el eje (pieza, objeto, correa trabada)?', [['Sí', 'a3'], ['No', 'tec3']]),
    a3: F('accion', 'Apague la impresora y retire el obstáculo. Mueva el eje a mano solo muy lentamente: los motores generan corriente de retorno hacia la electrónica.', ['#/cap/finales']),
    tec2: F('tecnico', 'Posible cable del motor o controlador. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-electronica']),
    tec3: F('tecnico', 'Posible acoplamiento, polea o motor. Técnico, con el equipo apagado.', ['#/cap/mant-correas', '#/cap/mant-husillos'])
  });

  D('ejes-mal', 'Los ejes se mueven de forma incorrecta', 'Movimiento y ejes', ['dirección contraria', 'distancia', 'tirones', 'eje mal'], {
    n1: Q('¿Qué observa?', [['Se mueve en dirección contraria', 'n2'], ['Recorre una distancia distinta a la ordenada', 'n3'], ['Se mueve a tirones o con ruido', 'n4']]),
    n2: Q('¿Se modificó recientemente config.g o el firmware?', [['Sí', 'tec1'], ['No', 'tec2']]),
    tec1: F('tecnico', 'Un técnico restaura la configuración desde el respaldo y registra el cambio.', ['#/guia/respaldo', '#/cap/archivos']),
    tec2: F('tecnico', 'Posible cableado del motor. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-electronica']),
    n3: Q('Con el equipo apagado, ¿están firmes la polea del motor (prisionero sobre la cara plana del eje) y la correa?', [['No o no sé', 'a1'], ['Sí', 'tec3']]),
    a1: F('accion', 'Revise poleas y correas con el equipo apagado.', ['#/guia/revisar-correas', '#/cap/mant-correas']),
    tec3: F('tecnico', 'Un técnico revisa los pasos por milímetro en la configuración (solo lectura salvo autorización).', ['#/cap/archivos'], ['M503']),
    n4: Q('¿Se lubricaron guías y husillos en los últimos 3 meses?', [['No', 'a2'], ['Sí', 'n5']]),
    a2: F('accion', 'Limpie y lubrique guías y husillos con Mobil Vactra Oil No. 2 SLC.', ['#/guia/limpiar-guias', '#/guia/lubricar-husillos']),
    n5: Q('¿Las correas del eje X tienen tensión pareja?', [['No', 'a3'], ['Sí', 'tec4']]),
    a3: F('accion', 'Iguale la tensión de las correas según la guía.', ['#/guia/revisar-correas']),
    tec4: F('tecnico', 'Posible daño en guías, rodamientos o motor. Avise a un técnico.', ['#/cap/mant-guias'])
  });

  /* ======================= SENSORES Y CALIBRACIÓN ======================= */
  D('final-carrera', 'Final de carrera no detecta', 'Sensores y calibración', ['final de carrera', 'endstop', 'M119', 'óptico', 'Endstop Monitor'], {
    n1: Q('¿Qué final de carrera sospecha?', [['X (X-F-S o X-B-S)', 'n2'], ['Y o U (Y-S o Y-1-S, en el cabezal)', 'n2'], ['Z (BLTouch)', 'a1']]),
    a1: F('accion', 'En Z el final de carrera es el BLTouch. Siga su diagnóstico.', ['#/diagnostico/bltouch-falla']),
    n2: Q('Con los ejes detenidos lejos del final, ¿M119 o Endstop Monitor lo muestran activado?', [['Sí', 'n3'], ['No', 'n4']]),
    n3: Q('¿Hay polvo, filamento u objetos en la ranura del sensor óptico?', [['Sí', 'a2'], ['No', 'tec1']]),
    a2: F('accion', 'Con el equipo apagado, retire la suciedad con aire o pincel suave. Vuelva a comprobar.', ['#/guia/verificar-finales'], ['M119']),
    tec1: F('tecnico', 'Sensor o cable defectuoso. Técnico, con el equipo apagado.' + NOCON, ['#/cap/finales', '#/cap/mant-sensores']),
    n4: Q('Con los ejes detenidos, ¿cambia el estado en M119 al interponer una hoja de papel en la ranura del sensor?', [['Sí', 'a3'], ['No', 'tec2']]),
    a3: F('accion', 'El sensor funciona. Revise que la lengüeta del eje entre en la ranura al llegar al extremo (alineación mecánica).', ['#/cap/finales'], ['M119']),
    tec2: F('tecnico', 'El sensor no responde. Técnico, con el equipo apagado.' + NOCON, ['#/cap/finales'])
  });

  D('bltouch-falla', 'El BLTouch falla o da lecturas erróneas', 'Sensores y calibración', ['BLTouch', 'sonda', 'LED parpadea', 'mapa de alturas', 'probe'], {
    n1: Q('¿Qué hace el LED del BLTouch al encender?', [['Rojo fijo tras la autoprueba', 'n2'], ['Parpadea', 'n4'], ['No enciende o no hace autoprueba', 'tec1']]),
    n2: Q('Durante el sondeo, ¿se detiene la cama al tocar la punta?', [['No', 'stop1'], ['Sí', 'n3']]),
    stop1: F('stop', 'Apague inmediatamente la impresora (indicación de Modix): riesgo de choque. Avise a un técnico.', ['#/cap/bltouch', '#/cap/seguridad']),
    n3: Q('¿Las lecturas del mapa varían mucho entre repeticiones?', [['Sí', 'a1'], ['No', 'a2']]),
    a1: F('accion', 'Limpie la punta y repita la calibración de altura del soporte con la macro «Probe Calibration».', ['#/guia/calibrar-bltouch', '#/cap/bltouch'], ['G31']),
    a2: F('accion', 'El sensor funciona. El mensaje «heightmap.csv not found» es normal en la primera calibración.', ['#/guia/bed-leveling']),
    n4: Q('¿El parpadeo apareció tras un choque o al empujar la punta?', [['Sí', 'a3'], ['No', 'n5']]),
    a3: F('accion', 'Libere la alarma con la macro «BLTouch self-test» o reiniciando el equipo. No fuerce la punta con la mano.', ['#/cap/bltouch']),
    n5: Q('¿Persiste tras apagar y encender?', [['Sí', 'tec2'], ['No', 'ok1']]),
    tec2: F('tecnico', 'Posible cableado (parpadeo azul/rojo). Revisión por técnico con el equipo apagado.' + NOCON, ['#/cap/mant-sensores']),
    ok1: F('ok', 'Resuelto. Anótelo en la bitácora.', ['#/bitacora']),
    tec1: F('tecnico', 'Sin alimentación o señal en el BLTouch. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-sensores'])
  });

  D('bltouch-no-despliega', 'El BLTouch no se despliega', 'Sensores y calibración', ['BLTouch', 'no baja', 'punta', 'despliegue'], {
    n1: Q('Al encender, ¿hace el BLTouch su autoprueba (baja y sube la punta)?', [['No', 'n2'], ['Sí', 'n4']]),
    n2: Q('¿Se enciende su LED?', [['No', 'tec1'], ['Sí', 'n3']]),
    tec1: F('tecnico', 'El BLTouch no recibe alimentación. Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-sensores']),
    n3: Q('¿Hay suciedad o filamento en la punta o en su orificio?', [['Sí', 'a1'], ['No', 'tec2']]),
    a1: F('accion', 'Con el equipo apagado y el cabezal frío, limpie la punta con cuidado.', ['#/cap/mant-sensores']),
    tec2: F('tecnico', 'Posible punta dañada o falla del sensor. Técnico.', ['#/cap/bltouch']),
    n4: Q('Al ejecutar la macro «BLTouch self-test», ¿baja la punta?', [['No', 'tec3'], ['Sí', 'n5']]),
    tec3: F('tecnico', 'Falla en la señal de control (SRV). Técnico, con el equipo apagado.' + NOCON, ['#/cap/mant-sensores']),
    n5: Q('¿Falla solo durante el homing Z o el mapa de alturas?', [['Sí', 'a2'], ['No', 'ok1']]),
    a2: F('accion', 'Compruebe que la cama esté al menos 10 mm por debajo del BLTouch (macro «Move bed down 50mm»). Si persiste, un técnico revisa las macros de despliegue.', ['#/cap/bltouch'], ['M119']),
    ok1: F('ok', 'Funciona. Anótelo en la bitácora.', ['#/bitacora'])
  });

  D('cama-no-nivela', 'La cama no queda nivelada', 'Sensores y calibración', ['nivel', 'tilt', 'inclinación', 'mapa de alturas', 'primera capa'], {
    n1: Q('¿Cuánto difieren las esquinas en el mapa de alturas?', [['Más de 5 mm', 'tec1'], ['Entre 2 y 5 mm', 'n2'], ['Menos de 2 mm, pero la primera capa es irregular', 'n3']]),
    tec1: F('tecnico', 'Modix advierte que más de 5 mm puede dañar el cabezal. Un técnico corrige con la impresora apagada girando la polea grande inferior (no la rosca del husillo).', ['#/guia/bed-tilt', '#/cap/calibracion']),
    n2: Q('¿Ejecutó la calibración de inclinación con la cama caliente, hasta 10 ciclos y desde una sola interfaz (pantalla o DWC)?', [['No', 'a1'], ['Sí', 'tec2']]),
    a1: F('accion', 'Ejecute la calibración de inclinación según la guía.', ['#/guia/bed-tilt']),
    tec2: F('tecnico', 'No converge. Un técnico revisa husillos y la mecánica de la cama.', ['#/cap/mant-husillos']),
    n3: Q('¿El desnivel está en las uniones entre placas?', [['Sí', 'tec3'], ['No', 'n4']]),
    tec3: F('tecnico', 'Ajuste de las uniones entre placas (tornillos M3 en los perfiles). Técnico, con la cama fría y el equipo apagado.', ['#/cap/cama']),
    n4: Q('¿El inicio del G-code carga el mapa de alturas?', [['No o no sé', 'a2'], ['Sí', 'n5']]),
    a2: F('accion', 'Use el perfil Meter_V4 de Modix, que carga el mapa al inicio.', ['#/cap/laminado', '#/guia/bed-leveling']),
    n5: Q('¿Calibró el Z-offset después del mapa?', [['No', 'a3'], ['Sí', 'a4']]),
    a3: F('accion', 'Calibre el Z-offset.', ['#/guia/z-offset'], ['G31']),
    a4: F('accion', 'Limpie el PEI con alcohol isopropílico (cama fría) y verifique la consigna de la cama (+5 °C).', ['#/guia/limpiar-cama', '#/cap/cama'])
  });

  D('detector-choque', 'El detector de choque se activa', 'Sensores y calibración', ['detector de choque', 'crash', 'Halted', 'LED encendido'], {
    n1: Q('¿Qué ocurre?', [['Detuvo la máquina («Halted») al imprimir', 'n2'], ['El LED está encendido en reposo', 'n4'], ['No actuó ante un choque real', 'tec1']]),
    n2: Q('¿Hubo un choque real (pieza despegada, plástico acumulado, boquilla golpeando)?', [['Sí', 'n3'], ['No', 'n4']]),
    n3: Q('¿Hay daños visibles en el cabezal, la boquilla o la pieza?', [['Sí', 'tec2'], ['No', 'a1']]),
    tec2: F('tecnico', 'Un técnico inspecciona el cabezal antes de volver a imprimir.', ['#/cap/mant-hotends']),
    a1: F('accion', 'Retire la causa del choque (pieza despegada, deformación) y revise el Z-offset y la adherencia. Recupere según la guía.', ['#/guia/recuperar-paro', '#/guia/z-offset']),
    n4: Q('¿Se movió el hotend o se apretó la boquilla recientemente?', [['Sí', 'a2'], ['No', 'n5']]),
    a2: F('accion', 'Recalibre el detector con la macro «Z-Crash Calibration» (requiere calibraciones previas de sonda, inclinación y Z-offset).', ['#/cap/mant-sensores']),
    n5: Q('¿Están al día las calibraciones de sonda, inclinación y Z-offset?', [['No', 'a3'], ['Sí', 'tec3']]),
    a3: F('accion', 'Complete las calibraciones y luego la del detector de choque.', ['#/guia/calibrar-bltouch', '#/guia/bed-tilt', '#/guia/z-offset']),
    tec3: F('tecnico', 'Posible falla del sensor. Técnico. Nunca desactive ni desconecte el detector de choque.', ['#/cap/mant-sensores'], ['M581']),
    tec1: F('tecnico', 'El detector no actuó: un técnico revisa su calibración y configuración antes de volver a imprimir. No imprima sin él.', ['#/cap/mant-sensores'], ['M581'])
  });

  /* ================================ IDEX ================================ */
  D('idex-falla', 'Problemas del sistema IDEX', 'IDEX', ['IDEX', 'secundario', 'T1', 'eje U', 'dos cabezales'], {
    n1: Q('¿Qué problema presenta?', [['El cabezal secundario no se mueve', 'n2'], ['Las piezas de ambos cabezales no coinciden en X/Y', 'a1'], ['Boquillas a distinta altura', 'a2'], ['Los cabezales chocaron', 'stop1']]),
    a1: F('accion', 'Calibre los desfases XY con las macros X_Calibration e Y_Calibration (cada triángulo = 0.1 mm).', ['#/guia/idex-xy', '#/cap/idex']),
    a2: F('accion', 'Siga el diagnóstico «Boquilla secundaria más alta o más baja».', ['#/diagnostico/boquilla-mas-alta']),
    stop1: F('stop', 'Pulse el paro de emergencia. No toque los cabezales calientes. Un técnico revisa daños en boquillas, sensores y cables antes de volver a imprimir.', ['#/cap/seguridad', '#/guia/recuperar-paro']),
    n2: Q('¿DWC muestra el eje U y la herramienta T1?', [['No', 'tec1'], ['Sí', 'n3']]),
    tec1: F('tecnico', 'La configuración no reconoce el secundario. Un técnico revisa la configuración desde el respaldo.', ['#/cap/archivos']),
    n3: Q('¿Se hizo homing del eje U?', [['No', 'a3'], ['Sí', 'n4']]),
    a3: F('accion', 'Haga homing de todos los ejes y siga el diagnóstico de homing si falla.', ['#/diagnostico/no-homing'], ['M119']),
    n4: Q('¿El secundario queda estacionado y no se activa al seleccionar T1?', [['Sí', 'a4'], ['No', 'tec2']]),
    a4: F('accion', 'Siga el diagnóstico «El cabezal secundario no se estaciona».', ['#/diagnostico/secundario-no-estaciona']),
    tec2: F('tecnico', 'Posible falla de motor o controlador del eje U. Técnico.', ['#/cap/idex'], ['M122'])
  });

  D('boquilla-mas-alta', 'Boquilla secundaria más alta o más baja', 'IDEX', ['Z-offset', 'secundario', 'altura', 'Dual Auto-Z', 'puck'], {
    n1: Q('¿Ejecutó «IDEX Dual Auto-Z» (o la calibración con la herramienta IDEX) después del último cambio de boquilla o hotend?', [['No', 'a1'], ['Sí', 'n2']]),
    a1: F('accion', 'Ejecute la calibración automática dual.', ['#/guia/idex-auto-dual', '#/cap/idex']),
    n2: Q('¿La cama estaba fría y las boquillas limpias, sin filamento en la punta?', [['No', 'a2'], ['Sí', 'n3']]),
    a2: F('accion', 'Repita la calibración con la cama apagada y a temperatura ambiente, y las boquillas limpias.', ['#/guia/idex-auto-dual', '#/guia/limpiar-boquillas']),
    n3: Q('¿Ambas boquillas son de latón (no rubí ni recubiertas)?', [['No', 'a3'], ['Sí', 'n4']]),
    a3: F('accion', 'El contacto eléctrico no funciona con esas boquillas. Use la calibración manual con apoyo de un técnico.', ['#/guia/z-offset', '#/cap/calibracion']),
    n4: Q('¿El Z-offset del secundario (G10 P1 Z) está entre −1 y +1 mm?', [['No', 'n5'], ['Sí', 'a4']]),
    a4: F('accion', 'Haga una impresión de prueba y ajuste fino con babystepping; anote el ajuste en la bitácora.', ['#/cap/calibracion', '#/bitacora'], ['M290']),
    n5: Q('¿La boquilla secundaria sobresale o se ve floja o mal asentada?', [['Sí', 'tec1'], ['No', 'tec2']]),
    tec1: F('tecnico', 'Un técnico reajusta el hotend y después recalibra el detector de choque y el Z-offset.', ['#/cap/mant-hotends']),
    tec2: F('tecnico', 'No edite el valor a mano (Modix). Un técnico revisa la herramienta de calibración y los conectores ZC0/ZC1, con el equipo apagado.' + NOCON, ['#/cap/idex', '#/verificar'])
  });

  D('secundario-no-estaciona', 'El cabezal secundario no se estaciona', 'IDEX', ['estacionar', 'park', 'secundario', 'U', 'Y-1-S'], {
    n1: Q('¿Qué hace el secundario?', [['Queda quieto en medio de la cama', 'n2'], ['Choca contra el extremo', 'stop1'], ['Se estaciona en otra posición', 'n4']]),
    stop1: F('stop', 'Pulse el paro de emergencia. Final de carrera no detectado. Avise a un técnico.', ['#/diagnostico/final-carrera', '#/cap/seguridad']),
    n2: Q('¿Hizo homing de todos los ejes, incluido U, tras encender?', [['No', 'a1'], ['Sí', 'n3']]),
    a1: F('accion', 'Haga homing de todos los ejes.', ['#/cap/idex']),
    n3: Q('¿El final de carrera Y-1-S cambia de estado en M119 o Endstop Monitor?', [['No', 'a2'], ['Sí', 'tec1']]),
    a2: F('accion', 'Siga el diagnóstico de finales de carrera.', ['#/diagnostico/final-carrera'], ['M119']),
    tec1: F('tecnico', 'Un técnico revisa las macros de cambio de herramienta.', ['#/cap/archivos']),
    n4: Q('¿Se modificaron config_probe_offset_U.g o las macros de herramienta?', [['Sí', 'tec2'], ['No', 'a3']]),
    tec2: F('tecnico', 'Un técnico restaura los archivos desde el respaldo.', ['#/guia/respaldo']),
    a3: F('accion', 'Con el equipo apagado, revise obstáculos y cables en la cadena portacables del secundario.', ['#/cap/idex'])
  });

  /* ======================== ERRORES DEL FIRMWARE ======================== */
  D('pausa-sin-motivo', 'La impresión se pausa sin motivo', 'Errores del firmware', ['pausa', 'se detiene', 'pausó sola'], {
    n1: Q('¿Aparece un mensaje al pausar?', [['Sí, de filamento o atasco', 'a1'], ['Sí, de calentador', 'a2'], ['No hay mensaje', 'n2']]),
    a1: F('accion', 'Siga el diagnóstico del sensor de filamento.', ['#/diagnostico/sensor-filamento']),
    a2: F('accion', 'Siga el diagnóstico de temperatura inestable.', ['#/diagnostico/temp-inestable']),
    n2: Q('¿El G-code incluye pausas programadas (cambio de color o M226/M25)?', [['Sí', 'a3'], ['No', 'n3']]),
    a3: F('accion', 'La pausa es intencional. Revise el laminado.', ['#/cap/laminado']),
    n3: Q('¿Hubo un corte de energía?', [['Sí', 'a4'], ['No', 'n4']]),
    a4: F('accion', 'Use la macro «Power out recovery» solo con presencia del operador y la cama a la temperatura original.', ['#/guia/recuperar-paro']),
    n4: Q('¿Alguien pudo pausar desde DWC u otra sesión?', [['Sí', 'a5'], ['No', 'tec1']]),
    a5: F('accion', 'Coordine el acceso: una sola persona a cargo de la impresión.', ['#/cap/monitoreo']),
    tec1: F('tecnico', 'Un técnico revisa el informe M122.', ['#/cap/resolucion'], ['M122'])
  });

  D('error-movimiento', 'Error de movimiento o fuera de límites', 'Errores del firmware', ['fuera de límites', 'outside machine limits', 'insufficient axes homed', 'driver'], {
    n1: Q('¿Qué mensaje aparece?', [['«Insufficient axes homed»', 'a1'], ['Movimiento fuera de los límites', 'n2'], ['Temperatura alta o error de controlador de motor', 'n4'], ['Otro', 'a5']]),
    a1: F('accion', 'Haga homing de todos los ejes antes de mover o imprimir.', ['#/cap/finales'], ['M114']),
    n2: Q('¿El modelo cabe y está dentro de la cama en el laminador (perfil Meter_V4)?', [['No', 'a2'], ['Sí', 'n3']]),
    a2: F('accion', 'Reubique o escale el modelo.', ['#/cap/laminado']),
    n3: Q('¿Usa el perfil y el modo IDEX correctos (copia o espejo con el ancho permitido)?', [['No', 'a3'], ['Sí', 'tec1']]),
    a3: F('accion', 'Corrija el perfil o el modo IDEX.', ['#/cap/modos-idex']),
    tec1: F('tecnico', 'Un técnico revisa los límites de la configuración.', ['#/cap/archivos'], ['M503']),
    n4: Q('¿El ventilador y el filtro de la caja electrónica están limpios y funcionando?', [['No', 'a4'], ['Sí', 'tec2']]),
    a4: F('accion', 'Con el equipo apagado, limpie el filtro de la caja.', ['#/cap/mant-electronica']),
    tec2: F('tecnico', 'Revisar correas demasiado tensas y cables. Técnico.', ['#/cap/mant-correas'], ['M122']),
    a5: F('accion', 'Anote el mensaje exacto y consulte la tabla de errores.', ['#/cap/resolucion'])
  });

  D('halted', 'Estado «Halted» (paro de emergencia)', 'Errores del firmware', ['Halted', 'paro', 'emergencia', 'M112', 'M999'], {
    n1: Q('¿Hay humo, olor a quemado, fuego o el cabezal está clavado en la pieza?', [['Sí', 'stop1'], ['No', 'n2']]),
    stop1: F('stop', STOP_HUMO + ' Apague también los interruptores de la cama.', ['#/cap/seguridad']),
    n2: Q('¿Está encendido el LED del detector de choque?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'Siga el diagnóstico del detector de choque y la guía de recuperación. No desconecte el detector.', ['#/diagnostico/detector-choque', '#/guia/recuperar-paro']),
    n3: Q('¿Se pulsó un botón de paro (pantalla, hongo o plano)?', [['Sí', 'n4'], ['No', 'n5']]),
    n4: Q('¿Está liberado el botón de hongo?', [['No', 'a2'], ['Sí', 'a3']]),
    a2: F('accion', 'Gire el hongo para liberarlo y siga la guía.', ['#/guia/recuperar-paro']),
    a3: F('accion', 'Reinicie con M999 o el botón de reinicio, haga homing y revise antes de volver a imprimir. Recuerde que la cama tiene control propio: verifique sus interruptores.', ['#/guia/recuperar-paro'], ['M999']),
    n5: Q('¿La consola registra una falla de calentador antes del paro?', [['Sí', 'a4'], ['No', 'tec1']]),
    a4: F('accion', 'Siga el diagnóstico de temperatura inestable.', ['#/diagnostico/temp-inestable']),
    tec1: F('tecnico', 'Un técnico analiza el informe M122 antes de reanudar.', ['#/cap/resolucion'], ['M122'])
  });

  /* ============================== CALIDAD ============================== */
  D('vibraciones', 'Vibraciones o ruido en la impresión', 'Calidad', ['vibración', 'ghosting', 'ruido', 'ondas'], {
    n1: Q('¿Cuándo aparecen las vibraciones?', [['Solo en movimientos rápidos', 'n2'], ['También en movimientos lentos', 'n4']]),
    n2: Q('¿La velocidad supera 100 mm/s o se cambiaron las aceleraciones del perfil de Modix?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'Vuelva a los valores del perfil Meter_V4.', ['#/cap/laminado']),
    n3: Q('¿Las ruedas están bloqueadas y el equipo nivelado sobre piso firme?', [['No', 'a2'], ['Sí', 'n4']]),
    a2: F('accion', 'Bloquee y nivele las ruedas.', ['#/cap/mant-estructura']),
    n4: Q('¿Está pendiente la revisión trimestral de tornillos y prisioneros?', [['Sí o no sé', 'a3'], ['No', 'n5']]),
    a3: F('accion', 'Haga la revisión trimestral con el equipo apagado.', ['#/guia/mant-trimestral']),
    n5: Q('¿Guías y husillos están lubricados y sin ruido de rozamiento?', [['No', 'a4'], ['Sí', 'n6']]),
    a4: F('accion', 'Limpie y lubrique.', ['#/guia/limpiar-guias', '#/guia/lubricar-husillos']),
    n6: Q('¿Las correas X tienen tensión pareja?', [['No', 'a5'], ['Sí', 'tec1']]),
    a5: F('accion', 'Ajuste las correas.', ['#/guia/revisar-correas']),
    tec1: F('tecnico', 'Posible desgaste de guías o rodamientos. Técnico.', ['#/cap/mant-guias'])
  });

  D('capas-desplazadas', 'Capas desplazadas', 'Calidad', ['layer shift', 'capas desplazadas', 'escalón', 'desfase'], {
    n1: Q('¿En qué eje se desplazan las capas?', [['X', 'n2'], ['Y', 'n2'], ['Ambos o al azar', 'n5']]),
    n2: Q('¿El cabezal choca con la pieza (deformación o plástico acumulado)?', [['Sí', 'a1'], ['No', 'n3']]),
    a1: F('accion', 'Mejore la adherencia y revise el Z-offset y la temperatura de la cama.', ['#/cap/calidad', '#/guia/z-offset']),
    n3: Q('¿Aparece «Warning: high temperature on driver»?', [['Sí', 'a2'], ['No', 'n4']]),
    a2: F('accion', 'Limpie el filtro de la caja electrónica y verifique su ventilador; revise que las correas no estén demasiado tensas.', ['#/cap/mant-electronica', '#/guia/revisar-correas'], ['M122']),
    n4: Q('Con el equipo apagado, ¿están firmes las poleas (prisionero sobre la cara plana) y las correas?', [['No o no sé', 'a3'], ['Sí', 'tec1']]),
    a3: F('accion', 'Revise y ajuste poleas y correas.', ['#/guia/revisar-correas']),
    n5: Q('¿La velocidad supera 100 mm/s o se modificaron las aceleraciones?', [['Sí', 'a4'], ['No', 'n6']]),
    a4: F('accion', 'Use el perfil Meter_V4 de Modix.', ['#/cap/laminado']),
    n6: Q('¿Guías limpias y lubricadas?', [['No', 'a5'], ['Sí', 'tec1']]),
    a5: F('accion', 'Limpie y lubrique guías.', ['#/guia/limpiar-guias']),
    tec1: F('tecnico', 'Un técnico revisa motores, controladores y guías.', ['#/cap/mant-correas'], ['M122'])
  });
})();
