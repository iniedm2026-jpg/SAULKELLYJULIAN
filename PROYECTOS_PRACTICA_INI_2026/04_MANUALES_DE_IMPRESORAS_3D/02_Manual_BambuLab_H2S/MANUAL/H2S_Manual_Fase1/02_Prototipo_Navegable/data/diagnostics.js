/* Asistente de diagnóstico (cap. 23).
   Nodos: { q, op:[{t, go}] } pregunta · { tipo:'stop'|'ok'|'escalar'|'accion', txt, go? } resultado.
   Regla de seguridad: toda condición de humo, olor a quemado, daño eléctrico o llama
   termina en un nodo «stop» que ordena detenerse y escalar. Estado «borrador»: se validará en Fase 2. */
var H2S = window.H2S = window.H2S || {};

H2S.diagCats = [
  { id: 'energia', t: 'Energía y pantalla', icon: 'power' },
  { id: 'red', t: 'Red y software', icon: 'wifi' },
  { id: 'filamento', t: 'Filamento y AMS', icon: 'spool' },
  { id: 'extrusion', t: 'Extrusión y temperatura', icon: 'thermo' },
  { id: 'movimiento', t: 'Calibración y movimiento', icon: 'move' },
  { id: 'aire', t: 'Ventilación y cámaras', icon: 'wind' },
  { id: 'hms', t: 'HMS y paradas', icon: 'alert' }
];

const SEGURIDAD = { q: '¿Hay humo, olor a quemado, chispas, llamas, cables dañados o líquido derramado sobre el equipo?', op: [{ t: 'Sí', go: 'stop' }, { t: 'No', go: 'n1' }] };
const STOP = { tipo: 'stop', txt: 'Detenga el uso inmediatamente. Si es seguro hacerlo, apague con el interruptor y desconecte el cable; no abra la impresora. Aléjese si hay llama o humo denso y siga el plan de emergencia del edificio. Informe al responsable del equipo y registre el incidente.' };

H2S.diagTrees = [
  {
    id: 'no-enciende', titulo: 'La impresora no enciende', categoria: 'energia', estado: 'borrador', cap: '23.2',
    sintomas: ['pantalla negra', 'sin luces', 'no arranca', 'no prende'],
    nodos: {
      inicio: SEGURIDAD, stop: STOP,
      n1: { q: '¿El cable está firmemente conectado a la impresora y al tomacorriente, y el interruptor posterior está en ON?', op: [{ t: 'Sí', go: 'n2' }, { t: 'No / no estoy seguro', go: 'a1' }] },
      a1: { tipo: 'accion', txt: 'Conecte el cable en ambos extremos y coloque el interruptor posterior en ON.', go: 'r1' },
      r1: { q: '¿La impresora enciende ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n2' }] },
      n2: { q: '¿La llave de seguridad (safety key) está insertada en la parte posterior? Sin ella la impresora no enciende (oficial).', op: [{ t: 'Sí', go: 'n3' }, { t: 'No', go: 'a2' }] },
      a2: { tipo: 'accion', txt: 'Solicite la llave al responsable del equipo e insértela en su ranura posterior.', go: 'r2' },
      r2: { q: '¿La impresora enciende ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n3' }] },
      n3: { q: '¿Está conectada mediante extensión o regleta?', op: [{ t: 'Sí', go: 'a3' }, { t: 'No', go: 'n4' }] },
      a3: { tipo: 'accion', txt: 'Conéctela directamente a un tomacorriente con puesta a tierra, según la política institucional.', go: 'r3' },
      r3: { q: '¿La impresora enciende ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n4' }] },
      n4: { q: '¿El tomacorriente tiene energía? (verifíquelo con el personal de mantenimiento eléctrico; no manipule tableros)', op: [{ t: 'No tiene energía', go: 'e1' }, { t: 'Sí tiene energía', go: 'e2' }] },
      e1: { tipo: 'escalar', txt: 'Falla del suministro: reporte a mantenimiento eléctrico de las instalaciones. No mueva la impresora a otra toma sin autorización.' },
      e2: { tipo: 'escalar', txt: 'Posible falla interna. No abra paneles ni la fuente de alimentación. Contacte al técnico autorizado o a soporte de Bambu Lab con el número de serie y una descripción de lo verificado.' },
      ok: { tipo: 'ok', txt: 'Problema resuelto. Verifique en la pantalla que no haya mensajes HMS pendientes antes de imprimir.' }
    }
  },
  {
    id: 'no-extruye', titulo: 'La boquilla no extruye', categoria: 'extrusion', estado: 'borrador', cap: '23.5',
    sintomas: ['no sale filamento', 'no imprime', 'atasco', 'obstruida', 'clog'],
    nodos: {
      inicio: SEGURIDAD, stop: STOP,
      n1: { q: '¿Aparece un mensaje HMS o un error en la pantalla?', op: [{ t: 'Sí', go: 'a1' }, { t: 'No', go: 'n2' }] },
      a1: { tipo: 'accion', txt: 'Anote el código completo y consulte la guía oficial desde el QR o en wiki.bambulab.com/en/hms/home (ver «Aparecen códigos HMS»). Siga la guía solo si su nivel de autorización lo permite.', go: 'n2' },
      n2: { q: '¿La boquilla alcanza la temperatura configurada en la pantalla?', op: [{ t: 'Sí', go: 'n3' }, { t: 'No', go: 'e1' }] },
      e1: { tipo: 'escalar', txt: 'La boquilla no calienta: no desmonte el hotend en caliente. Registre las temperaturas observadas y escale al técnico autorizado (árbol «La boquilla no calienta»).' },
      n3: { q: '¿Hay filamento cargado y la pantalla muestra el material correcto?', op: [{ t: 'Sí', go: 'n4' }, { t: 'No', go: 'a3' }] },
      a3: { tipo: 'accion', txt: 'Cargue el filamento siguiendo el capítulo 9 y configure el material correcto.', go: 'r3' },
      r3: { q: '¿Extruye ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n4' }] },
      n4: { q: '¿El filamento está enredado en la bobina o se nota resistencia en el tubo, el buffer o el AMS?', op: [{ t: 'Sí', go: 'a4' }, { t: 'No', go: 'n5' }] },
      a4: { tipo: 'accion', txt: 'Descargue el filamento, desenrede la bobina y vuelva a cargar. Si el filamento está roto dentro de un tubo, siga el árbol «El filamento se rompe dentro de un tubo».', go: 'r4' },
      r4: { q: '¿Extruye ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n5' }] },
      n5: { q: '¿Se imprimió material abrasivo o se superó el intervalo oficial de cold pull (5 bobinas, o 2 con fibra de carbono)?', op: [{ t: 'Sí / no se sabe', go: 'a5' }, { t: 'No', go: 'e2' }] },
      a5: { tipo: 'accion', txt: 'Un operador capacitado ejecuta Settings › Toolbox › Nozzle Cold Pull Maintenance siguiendo la guía en pantalla.', go: 'r5' },
      r5: { q: '¿Extruye ahora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'e2' }] },
      e2: { tipo: 'escalar', txt: 'Obstrucción persistente: el técnico autorizado sigue la guía oficial de obstrucciones (clogging) o cambia el hotend (capítulo 18).' },
      ok: { tipo: 'ok', txt: 'Problema resuelto. Haga una impresión de prueba corta y registre lo ocurrido.' }
    }
  },
  {
    id: 'studio-no-detecta', titulo: 'Bambu Studio no detecta la impresora', categoria: 'red', estado: 'borrador', cap: '23.3',
    sintomas: ['no aparece', 'offline', 'desconectada', 'no conecta studio'],
    nodos: {
      inicio: { q: '¿La impresora está encendida y Settings › Wi-Fi muestra una red conectada?', op: [{ t: 'Sí', go: 'n2' }, { t: 'No', go: 'e1' }] },
      e1: { tipo: 'escalar', txt: 'La impresora no está en la red. Siga el árbol «No se conecta a la red» y solicite apoyo a TI. No cambie la configuración de la red institucional.' },
      n2: { q: '¿La impresora está en modo LAN Only (Settings › Settings › LAN Only)?', op: [{ t: 'Sí', go: 'a2' }, { t: 'No', go: 'a3' }] },
      a2: { tipo: 'accion', txt: 'En Bambu Studio, vincule la impresora por LAN con su Access Code (o IP + Access Code si están en otra VLAN autorizada).', go: 'r2' },
      a3: { tipo: 'accion', txt: 'Verifique que Bambu Studio haya iniciado sesión con la misma cuenta a la que está vinculada la impresora.', go: 'r2' },
      r2: { q: '¿Aparece ahora la impresora en Device?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'n3' }] },
      n3: { q: '¿La computadora y la impresora están en la misma red o en segmentos autorizados para comunicarse?', op: [{ t: 'No / no se sabe', go: 'e2' }, { t: 'Sí', go: 'n4' }] },
      e2: { tipo: 'escalar', txt: 'Consulte a TI. No abra puertos, no desactive el firewall y no use redes no autorizadas.' },
      n4: { q: '¿Bambu Studio está actualizado a una versión compatible con el firmware de la impresora?', op: [{ t: 'No / no se sabe', go: 'a4' }, { t: 'Sí', go: 'e3' }] },
      a4: { tipo: 'accion', txt: 'Solicite a TI la actualización de Bambu Studio desde la fuente oficial y vuelva a intentarlo.', go: 'r4' },
      r4: { q: '¿Aparece ahora la impresora?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'e3' }] },
      e3: { tipo: 'escalar', txt: 'Mientras se resuelve, imprima con memoria USB (capítulo 7.9). Escale a TI y a soporte de Bambu Lab con la versión de Bambu Studio y del firmware.' },
      ok: { tipo: 'ok', txt: 'Conexión restablecida. Verifique el nombre institucional de la impresora en la lista de dispositivos.' }
    }
  },
  {
    id: 'hms', titulo: 'Aparecen códigos HMS', categoria: 'hms', estado: 'borrador', cap: '23.9',
    sintomas: ['código de error', 'mensaje', 'assistant', 'alerta'],
    nodos: {
      inicio: SEGURIDAD, stop: STOP,
      n1: { q: '¿Qué color o nivel tiene el mensaje?', op: [{ t: 'Rojo (Error): la impresión se detuvo', go: 'n2' }, { t: 'Amarillo (Warning): la impresión se pausó', go: 'n2' }, { t: 'Azul (Notification): solo aviso', go: 'a3' }] },
      n2: { tipo: 'accion', txt: 'Anote el código completo de 4 bloques (p. ej., 0C00_0300_0002_001C) y tome una fotografía de la pantalla. Escanee el QR o consulte wiki.bambulab.com/en/hms/home desde un equipo autorizado con internet.', go: 'n4' },
      a3: { tipo: 'ok', txt: 'Lea el aviso y actúe según la guía oficial si corresponde. No requiere detener el trabajo.' },
      n4: { q: '¿La guía oficial indica una acción sencilla de usuario (por ejemplo, limpiar, cerrar la puerta, recargar el filamento)?', op: [{ t: 'Sí', go: 'a5' }, { t: 'No: requiere desmontaje o reemplazo', go: 'e1' }] },
      a5: { tipo: 'accion', txt: 'Ejecute la acción solo si está dentro de su nivel de autorización (capítulo 2.13). Luego reanude o reinicie la impresión.', go: 'r5' },
      r5: { q: '¿El mensaje desapareció y el equipo opera con normalidad?', op: [{ t: 'Sí', go: 'ok' }, { t: 'No', go: 'e1' }] },
      e1: { tipo: 'escalar', txt: 'Escale al técnico autorizado con el código, la fotografía, la versión de firmware y, si se solicita, el registro exportado (Settings › Settings › Export Log to External Storage).' },
      ok: { tipo: 'ok', txt: 'Registre el código y la solución aplicada en el historial del equipo.' }
    }
  }
];

/* Casos previstos (árboles a desarrollar en Fase 2 con documentación oficial) */
H2S.diagPending = [
  ['La pantalla no responde', 'energia'], ['No se conecta a la red', 'red'], ['No carga filamento', 'filamento'],
  ['No descarga filamento', 'filamento'], ['El AMS presenta errores', 'filamento'], ['El filamento se rompe dentro de un tubo', 'filamento'],
  ['La boquilla no calienta', 'extrusion'], ['La cama no calienta', 'extrusion'], ['La cámara no alcanza la temperatura', 'extrusion'],
  ['La impresora no calibra', 'movimiento'], ['La nivelación falla', 'movimiento'], ['El cabezal no se mueve correctamente', 'movimiento'],
  ['El eje Z presenta movimientos anormales', 'movimiento'], ['Se escuchan ruidos extraños', 'movimiento'], ['Los ventiladores no funcionan', 'aire'],
  ['La cámara no muestra imagen', 'aire'], ['El sistema de purga se obstruye', 'aire'], ['La impresión se detiene inesperadamente', 'hms']
];

/* Módulos HMS (primer par de dígitos). Interpretación orientativa: confirmar siempre en la guía oficial. */
H2S.hmsModules = { '03': 'MC (placa de control de movimiento)', '05': 'AP (procesador principal)', '07': 'AMS', '08': 'TH (cabezal)', '0C': 'XCAM (cámaras / visión)', '18': 'AMS HT' };
H2S.hmsLevels = { '0001': ['Error', 'red', 'Detiene la impresión'], '0002': ['Warning', 'amber', 'Pausa la impresión'], '0003': ['Notification', 'blue', 'Solo aviso'] };
