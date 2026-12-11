/* =====================================================================
   Visor de componentes — Manual interactivo Modix BIG-Meter V4.
   Cuatro vistas con imágenes oficiales de Modix (generación 4). Las coordenadas x/y (en % de la
   imagen) son PROVISIONALES: el visor permite ajustarlas y guardarlas localmente.
   Donde la ubicación no está documentada se indica {VERIFICAR}.
   ===================================================================== */
(function () {
  'use strict';
  MDX.vistasComp = [
    { id: 'exterior', t: 'Exterior del equipo', img: 'W:BIG-Meter-V4_web.jpg', desc: 'Render oficial de la BIG-Meter V4 publicado por Modix: cerramiento, pantalla abatible, paros y controladores de la cama.' },
    { id: 'cabezal', t: 'Cabezal Griffin', img: 'C18', desc: 'Cabezal Griffin de la V4 montado en la viga (foto de Modix del apriete en caliente).' },
    { id: 'electronica', t: 'Electrónica', img: 'E61', desc: 'Duet 2 WiFi (arriba) y Duex 5 (abajo) con las etiquetas de los conectores, según la guía de finales de carrera de la V4.' },
    { id: 'ejez', t: 'Estructura, cama y ejes', img: 'E585', desc: 'Render del chasis de la Meter V4: cama, husillos Z, guías, motores y correas.' }
  ];
  function c(id, vista, x, y, img, n, en, ubic, fn, prec, mant, prob, rel, fuente) {
    MDX.comp({ id: id, n: n, en: en, vista: vista, x: x, y: y, img: img || null, ubic: ubic, fn: fn, prec: prec, mant: mant, prob: prob, rel: rel, fuente: fuente || 'MODIX' });
  }
  var ELEC = 'Nunca conectar ni desconectar cables o sensores con la electrónica energizada. ';

  /* ============================ EXTERIOR ============================ */
  c('estructura', 'exterior', 93, 9, 'E469', 'Estructura de perfiles de aluminio', 'Aluminium frame',
    'Chasis completo de perfiles 4040 y 2020 que forma el cubo del equipo.',
    'Soporta todos los ejes y mantiene la geometría de la máquina.',
    'Equipo de unos 200 kg (envío): no empujar sin liberar las ruedas; moverlo entre dos o más personas.',
    'Revisar tornillos y tuercas en T cada 3 meses.',
    'Tornillos flojos causan vibraciones y desplazamientos de capa.',
    ['#/cap/mant-estructura', '#/cap/ensamblaje', '#/guia/mant-trimestral']);
  c('puertas', 'exterior', 70, 45, 'E484', 'Puertas frontales del cerramiento', 'Enclosure doors',
    'Frente del cerramiento, con manijas.',
    'Mantienen la temperatura interna y protegen al operador de partes móviles y calientes.',
    'Mantenerlas cerradas durante la impresión; abrir solo con el equipo en pausa o detenido.',
    'Limpiar los paneles con paño suave; revisar bisagras.',
    'Con PLA en cerramiento cerrado puede haber atascos por calor: Modix sugiere abrir la tapa.',
    ['#/cap/mant-estructura', '#/cap/seguridad']);
  c('tapa', 'exterior', 62, 12, 'E529', 'Tapa superior', 'Top lid',
    'Parte superior del cerramiento, con amortiguadores de gas.',
    'Cierra el volumen de impresión por arriba y permite el acceso a la viga.',
    'Abrir y cerrar con ambas manos; no apoyar objetos.',
    'Revisar los amortiguadores de gas.',
    'Amortiguador debilitado: la tapa no se mantiene abierta.',
    ['#/cap/mant-estructura']);
  c('pantalla', 'exterior', 36, 26, 'E6', 'Pantalla táctil PanelDue 7i', 'PanelDue 7i touchscreen',
    'Panel abatible en la esquina superior izquierda del frente.',
    'Control local: archivos, macros, temperaturas, movimientos y botón de paro.',
    'No apretar en exceso los tornillos del soporte (la pantalla puede dejar de responder al tacto).',
    'Limpiar con paño seco.',
    'Pantalla en blanco o sin respuesta: ver diagnóstico de pantalla.',
    ['#/cap/pantalla', '#/diagnostico/pantalla']);
  c('paro-hongo', 'exterior', 43.5, 20.5, 'E18', 'Botón de paro de emergencia (hongo)', 'Emergency stop (mushroom)',
    'Junto a la pantalla abatible (máquinas con pantalla abatible).',
    'Conectado a la entrada ES-1 de la Duet: detiene la impresión (paro por software).',
    'Usarlo ante cualquier peligro. Después de un paro, verificar también los interruptores de la cama {VERIFICAR}.',
    'Probarlo según el plan de mantenimiento.',
    'Tras usarlo el firmware queda en estado «Halted»: ver guía de recuperación.',
    ['#/cap/seguridad', '#/guia/recuperar-paro', '#/diagnostico/halted']);
  c('boton-plano', 'exterior', 44.5, 27.5, 'E12', 'Botón de paro plano', 'Flat stop button',
    'Botón rojo plano junto a la pantalla.',
    'Conectado a la entrada ES de la Duet; la especificación Gen4 lo describe como botón de reinicio de emergencia por software.',
    'No sustituye la desconexión eléctrica en caso de humo o llama.',
    'Verificar que no quede trabado.',
    'Botón trabado: el equipo no arranca o queda detenido.',
    ['#/cap/seguridad', '#/guia/recuperar-paro']);
  c('detector-atascos', 'exterior', 36, 18, 'E3', 'Detector de atascos (sensor de filamento)', 'Clog detector',
    'Sobre el cerramiento, en la entrada de filamento de cada cabezal (soporte rojo con rueda negra).',
    'Encoder que mide el avance del filamento; pausa la impresión si no se mueve (entradas Clog E0 y Clog E1).',
    'No desactivarlo ni puentearlo.',
    'Limpiar polvo y restos de filamento.',
    'Pausas sin motivo o falsos atascos: ver diagnóstico del sensor de filamento.',
    ['#/cap/mant-sensores', '#/guia/diagnosticar-sensor-filamento', '#/diagnostico/sensor-filamento']);
  c('porta-carretes', 'exterior', 15, 58, 'E551', 'Porta carretes', 'Spool holder',
    'Lateral izquierdo del equipo.',
    'Sostiene los carretes de T0 y T1 para que el filamento entre sin tensión.',
    'No sobrecargar.',
    'Comprobar que el carrete gire libre.',
    'Carrete trabado o filamento enredado: subextrusión.',
    ['#/cap/filamento', '#/guia/cargar-t0']);
  c('controladores-cama', 'exterior', 49.5, 84.5, 'E156', 'Controladores de temperatura de la cama (Autonics)', 'Bed temperature controllers',
    'Frente inferior del equipo: tres controladores, uno por calentador {VERIFICAR}.',
    'Regulan cada zona de la cama de forma independiente de la Duet.',
    'Alimentados con tensión de red. No modificar parámetros: solo técnico autorizado.',
    'Verificar que la temperatura mostrada sea estable.',
    'Una zona no calienta o muestra error: ver diagnóstico de la cama.',
    ['#/cap/cama', '#/diagnostico/cama-no-calienta']);
  c('interruptores-cama', 'exterior', 85, 84.5, 'E111', 'Interruptores de la cama', 'Bed heater switches',
    'Junto a cada controlador Autonics.',
    'Encienden o apagan cada calentador de la cama.',
    'Apagarlos al terminar y después de un paro de emergencia. Circuito con tensión de red.',
    'Comprobar que no tengan holgura.',
    'Interruptor apagado: la zona correspondiente no calienta.',
    ['#/cap/cama', '#/cap/encendido']);
  c('caja-electronica', 'exterior', 21.5, 31, 'E37', 'Caja electrónica y su filtro', 'Electronics box',
    'Lateral izquierdo superior, con rejillas de ventilación.',
    'Aloja la Duet, la Duex, la fuente y su ventilador.',
    'No abrirla sin apagar y desconectar todas las alimentaciones; esperar 1 minuto (energía almacenada). Solo técnico.',
    'Limpiar el filtro de aire de la caja: si se obstruye, la electrónica se sobrecalienta.',
    'Aviso «high temperature on driver»: revisar ventilación de la caja.',
    ['#/cap/mant-electronica', '#/diagnostico/capas-desplazadas']);
  c('ruedas', 'exterior', 40, 97, 'E455', 'Ruedas niveladoras', 'Casters',
    'Cuatro esquinas inferiores.',
    'Permiten mover el equipo y nivelarlo.',
    'Bloquear y nivelar antes de imprimir. Traslado solo entre varias personas.',
    'Revisar nivelación tras mover el equipo.',
    'Equipo desnivelado: vibraciones.',
    ['#/cap/ensamblaje', '#/cap/mant-estructura']);
  c('superficie-pei', 'exterior', 86, 78, 'E308', 'Superficie de impresión PEI', 'PEI build surface',
    'Sobre las tres placas de aluminio de la cama.',
    'Da adherencia a la primera capa.',
    'Superficie caliente. Limpiar solo con la cama fría.',
    'Alcohol isopropílico de 90 % o más; nunca acetona.',
    'Falta de adherencia, PETG pegado en exceso.',
    ['#/cap/cama', '#/guia/limpiar-cama']);
  c('cabezales', 'exterior', 64, 30, 'C22', 'Cabezales independientes (IDEX)', 'Independent printheads',
    'En la viga superior, visibles a través del cerramiento.',
    'Dos cabezales Griffin que imprimen por separado, en copia, espejo o con soporte soluble.',
    'Partes calientes y en movimiento. No acercar las manos durante la impresión.',
    'Limpieza de boquillas y revisión del extrusor según plan.',
    'Boquilla secundaria más alta, colisiones, mala alineación: ver diagnósticos IDEX.',
    ['#/cap/idex', '#/cap/modos-idex', '#/diagnostico/idex-falla']);
  c('filtro-aire', 'exterior', 78, 8, 'W:Modix_Air_Filter.jpg', 'Filtro de aire (accesorio)', 'Air filter',
    'Montado en el cerramiento si se instaló (posición provisional) {VERIFICAR}.',
    'Filtra las emisiones del volumen de impresión.',
    'Accesorio opcional {OPC}.',
    'Cambio de filtro según el fabricante.',
    'Filtro saturado: menor caudal.',
    ['#/cap/mant-electronica'], 'OPC');
  c('pdu', 'exterior', 30, 92, 'E133', 'PDU (regleta de distribución)', 'Power distribution unit',
    'Parte inferior o trasera, si está instalada (posición provisional) {VERIFICAR}.',
    'Concentra las tomas de alimentación de la Meter.',
    'Tensión de red. Solo técnico. No sustituir por regletas comunes.',
    'Inspección visual del cable y la clavija.',
    'Calentamiento u olor a quemado: detener y avisar.',
    ['#/cap/seguridad', '#/diagnostico/no-enciende'], 'OPC');
  c('residuos', 'exterior', 75, 72, null, 'Recolección de residuos de purga', 'Purge waste collection',
    'No documentado por Modix para la V4 {VERIFICAR}.',
    'Recoger los restos de purga del cabezal inactivo en impresión IDEX.',
    'Retirar residuos solo con el equipo detenido.',
    'Vaciar después de cada trabajo largo.',
    'Restos sobre la cama pueden provocar choques.',
    ['#/cap/modos-idex'], 'ACP');

  /* ============================ CABEZAL ============================ */
  c('extrusor', 'cabezal', 50, 22, 'E235', 'Extrusor Bondtech BMG-M', 'Bondtech extruder',
    'Parte superior del cabezal, sobre el motor del extrusor.',
    'Empuja el filamento con doble engranaje hacia el hotend.',
    'El extrusor no está cubierto por la garantía de Modix.',
    'Limpiar los engranajes; revisar el prisionero del engranaje del motor.',
    'Ruidos, clics o filamento mordido: ver diagnóstico de extrusor.',
    ['#/cap/mant-extrusores', '#/guia/limpiar-extrusores', '#/diagnostico/extrusor-ruido']);
  c('tensor', 'cabezal', 73, 19, 'E239', 'Tornillo tensor del extrusor', 'Extruder tension screw',
    'Lateral del extrusor (posición provisional).',
    'Ajusta la presión de los engranajes sobre el filamento.',
    'Par máximo 0.4 N·m.',
    'Rígido: apretar y aflojar 1 a 2 vueltas; flexible: 3 a 4 vueltas.',
    'Demasiado suelto: patina; demasiado apretado: aplasta el filamento.',
    ['#/cap/mant-extrusores', '#/guia/diagnosticar-extrusion']);
  c('ventilador-disipador', 'cabezal', 52, 40, 'E205', 'Ventilador del disipador', 'Heatsink fan',
    'Frente del cabezal, sobre el disipador del heatbreak.',
    'Enfría el heatbreak para que el filamento no se ablande antes de tiempo. Arranca por encima de 40–45 °C.',
    'Debe girar siempre que el hotend esté caliente.',
    'Limpiar polvo con el equipo apagado.',
    'Si no gira: atascos por calor. Ver diagnóstico de extrusión.',
    ['#/cap/mant-electronica', '#/diagnostico/no-sale-filamento']);
  c('hotend', 'cabezal', 54, 61, 'E221', 'Hotend (bloque calefactor, calentador y PT1000)', 'Hotend',
    'Debajo del disipador.',
    'Funde el filamento: calentador de 50 W, sensor PT1000 y heatbreak Copperhead.',
    'Hasta 300 °C: no tocar. Cambios de calentador o sensor: técnico.',
    'Revisar fugas de plástico y funda de silicona.',
    'Falla de calentador o temperatura inestable: ver diagnósticos de temperatura.',
    ['#/cap/mant-hotends', '#/diagnostico/boquilla-no-calienta', '#/diagnostico/temp-inestable']);
  c('boquilla', 'cabezal', 55, 70, 'E211', 'Boquilla Volcano', 'Volcano nozzle',
    'Extremo inferior del hotend.',
    'Deposita el material fundido. Diámetros de fábrica 0.4, 0.6 y 0.8 mm.',
    'Se aprieta en caliente (al menos 270 °C, unos 2 N·m, llave de 7 mm). Usar guantes térmicos.',
    'Cambiar cada 3 a 6 meses; limpiar la punta antes de calibrar.',
    'Atasco, goteo, boquilla secundaria más alta.',
    ['#/cap/mant-hotends', '#/guia/cambiar-boquilla', '#/guia/limpiar-boquillas']);
  c('bltouch', 'cabezal', 76, 53, 'E207', 'Sensor BLTouch', 'BLTouch probe',
    'Lateral del cabezal primario.',
    'Mide la altura de la cama para el mapa de alturas y el Z-offset.',
    'Si la cama no se detiene al tocar la punta, apagar inmediatamente.',
    'Limpiar la punta; repetir la calibración tras cambios en el cabezal.',
    'LED parpadeando, no despliega o lecturas falsas: ver diagnósticos BLTouch.',
    ['#/cap/bltouch', '#/guia/calibrar-bltouch', '#/diagnostico/bltouch-falla']);
  c('guia-y', 'cabezal', 18, 14, 'E364', 'Guía lineal del eje Y (viga)', 'Y linear rail',
    'Sobre la viga, a lo largo del recorrido del cabezal.',
    'Guía el cabezal en el eje Y (U en el secundario).',
    'No retirar los topes: si un bloque se sale del riel no lo cubre la garantía.',
    'Limpiar y aceitar cada 3 meses (Mobil Vactra Oil No. 2 SLC).',
    'Ruido o rozamiento: desplazamientos de capa.',
    ['#/cap/mant-guias', '#/guia/limpiar-guias']);
  c('ventilador-capa', 'cabezal', 38, 50, 'E246', 'Ventilador de capa', 'Part cooling blower',
    'Lateral del hotend (posición provisional).',
    'Enfría el plástico depositado; lo controla el G-code (suele estar apagado en la primera capa).',
    'Su conducto no debe enfriar el bloque calefactor.',
    'Limpiar el conducto.',
    'No gira: mala calidad en voladizos.',
    ['#/cap/mant-electronica', '#/cap/calidad']);
  c('ptfe', 'cabezal', 46, 8, 'E550', 'Tubo PTFE', 'PTFE tube',
    'Desde el detector de atascos hasta la entrada del extrusor.',
    'Conduce el filamento sin rozamiento.',
    'Evitar curvas cerradas.',
    'Revisar desgaste y longitud.',
    'Curvas cerradas: subextrusión.',
    ['#/cap/filamento', '#/diagnostico/no-sale-filamento']);
  c('final-optico-y', 'cabezal', 30, 30, 'E233', 'Final de carrera óptico Y', 'Optical endstop Y',
    'En el cabezal (Y-S en el primario, Y-1-S en el secundario) (posición provisional).',
    'Define el origen del eje Y.',
    ELEC + 'Revisiones de cableado solo con el equipo apagado.',
    'Limpiar polvo de la ranura óptica con el equipo apagado.',
    'No hace homing o choca contra el extremo: ver diagnóstico de finales de carrera.',
    ['#/cap/finales', '#/guia/verificar-finales', '#/diagnostico/final-carrera']);
  c('cadena', 'cabezal', 8, 4, 'E174', 'Cadena portacables', 'Drag chain',
    'Recorre la viga y los laterales.',
    'Protege y guía los cables móviles.',
    'Abrir eslabones solo con el equipo apagado.',
    'Revisar cables rozados.',
    'Cables rotos dentro de la cadena: lecturas intermitentes.',
    ['#/cap/mant-electronica', '#/diagnostico/perdida-comunicacion']);
  c('conector-zc0', 'cabezal', 68, 35, 'C22', 'Conector de horquilla del Z-offset (ZC0 / ZC1)', 'Z-offset fork connector',
    'ZC0: extremo del cable IGUS gris del primario; ZC1: caja lateral pequeña del secundario (posición provisional).',
    'Cierra el circuito con el puck para medir el Z-offset.',
    ELEC + 'Su estado tras instalar la herramienta IDEX está POR VERIFICAR EN EL EQUIPO.',
    'Inspección visual.',
    'La calibración automática no detecta el contacto.',
    ['#/cap/idex', '#/verificar']);
  c('detector-choque', 'cabezal', 64, 30, 'C54', 'Detector de choque', 'Crash detector',
    'En el cabezal primario, con su LED indicador (posición provisional).',
    'Sensor inductivo que detiene la máquina si el cabezal choca (estado «Halted»).',
    'No desactivarlo ni desconectarlo. Recalibrarlo tras cambiar la posición del hotend.',
    'Comprobar que el LED esté apagado en reposo.',
    'Paros por choque sin motivo: ver diagnóstico.',
    ['#/cap/mant-sensores', '#/diagnostico/detector-choque', '#/diagnostico/halted']);

  /* ============================ ELECTRÓNICA ============================ */
  c('duet', 'electronica', 30, 33, 'E103', 'Placa Duet 2 WiFi', 'Duet 2 WiFi board',
    'Dentro de la caja electrónica, arriba.',
    'Controla motores, calentadores del hotend, sensores, red y pantalla.',
    'Solo técnico, con el equipo apagado y desconectado.',
    'Inspección visual de LED y conectores durante el mantenimiento eléctrico.',
    'No responde, se reinicia o pierde la red: ver diagnósticos.',
    ['#/cap/mant-electronica', '#/diagnostico/duet-no-responde']);
  c('duex', 'electronica', 30, 75, 'E46', 'Placa de expansión Duex 5', 'Duex 5 expansion board',
    'Debajo de la Duet.',
    'Agrega controladores de motor y entradas: X-F-S, X-B-S, Y-S, Y-1-S, Z-Offset Tool y SRV.',
    'Solo técnico, con el equipo apagado y desconectado.',
    'Revisar conectores flojos.',
    'Un eje o un final de carrera de la Duex no responde.',
    ['#/cap/mant-electronica', '#/diagnostico/ejes-no-mueven']);
  c('entradas-sensores', 'electronica', 47, 19, 'E61', 'Entradas de sensores de la Duet', 'Duet sensor inputs',
    'Borde superior de la Duet: Clog E0, ES-1, ES, detector de choque, Clog E1 y LVL.',
    'Reciben las señales de paros, detectores de atascos, detector de choque y BLTouch.',
    ELEC,
    'Ninguno sin técnico.',
    'Sensor sin señal.',
    ['#/cap/finales', '#/cap/mant-sensores']);
  c('entrada-zoffset', 'electronica', 48, 62, 'C178', 'Entrada de la herramienta de Z-offset', 'Z-offset tool input',
    'Duex 5, conector marcado «Z-Offset Tool» (el mismo que usa el puck).',
    'Recibe la señal del puck o de la herramienta de calibración IDEX.',
    ELEC + 'Instalación de la herramienta según la guía y con el equipo apagado.',
    'Ninguno.',
    'La calibración automática no detecta contacto.',
    ['#/cap/idex', '#/guia/instalar-herramienta-idex']);
  c('antena', 'electronica', 5, 35, 'E36', 'Antena WiFi', 'WiFi antenna',
    'Módulo WiFi de la Duet, hacia el exterior de la caja.',
    'Conexión con la red autorizada por TI.',
    'No exponer el equipo a internet ni crear redes no autorizadas.',
    'Verificar que no esté tapada por objetos metálicos.',
    'Señal débil: ver diagnóstico WiFi.',
    ['#/cap/red', '#/diagnostico/wifi']);
  c('fuente', 'electronica', 93, 50, 'E115', 'Fuente de alimentación 24 V', 'Power supply',
    'Montada en las ranuras traseras derechas de la caja (posición provisional).',
    'Convierte la tensión de red en 24 V para la electrónica.',
    'Tensión de red y energía almacenada: esperar 1 minuto tras desconectar. Solo técnico.',
    'Verificar que su ventilación no esté obstruida.',
    'El equipo no enciende: ver diagnóstico.',
    ['#/cap/mant-electronica', '#/diagnostico/no-enciende']);
  c('fusibles', 'electronica', 18, 20, 'E34', 'Fusibles de la electrónica', 'Blade fuses',
    'En las placas, fusibles de cuchilla mini (posición provisional).',
    'Protegen ventiladores (verde), calentadores del hotend y motores (rojo) y la salida de cama (azul, sin uso por defecto).',
    'Revisión y reemplazo solo por técnico, con el equipo desconectado.',
    'Ninguno.',
    'Ventiladores o calentadores sin respuesta.',
    ['#/cap/mant-electronica']);
  c('ventilador-caja', 'electronica', 75, 10, 'E37', 'Ventilador y filtro de la caja', 'Electronics fan and filter',
    'En la tapa de la caja electrónica, orientado sobre los controladores (posición provisional).',
    'Enfría los controladores de motor.',
    'Limpiar el filtro con el equipo apagado.',
    'Limpieza del filtro según plan.',
    'Sobrecalentamiento de controladores: desplazamientos de capa.',
    ['#/cap/mant-electronica', '#/diagnostico/capas-desplazadas']);

  /* ============================ ESTRUCTURA Y EJES ============================ */
  c('cama-placas', 'ejez', 45, 22, 'E313', 'Cama: placas Mic6 y calentadores', 'Bed plates and heaters',
    'Tres placas de aluminio Mic6 de 6.35 mm sobre el marco de la cama, con un calentador cada una {VERIFICAR}.',
    'Base plana y caliente de impresión.',
    'Superficie caliente; calentadores con tensión de red.',
    'Revisar el nivel entre placas.',
    'Diferencias de altura en las uniones: ver calibración.',
    ['#/cap/cama', '#/guia/bed-tilt', '#/diagnostico/cama-no-nivela']);
  c('husillo-z', 'ejez', 56.5, 62, 'C8', 'Husillo de bolas del eje Z', 'Z ball screw',
    'Cuatro husillos verticales, uno por esquina.',
    'Suben y bajan la cama.',
    'No sacar la tuerca de bolas del husillo. No poner las manos bajo la cama.',
    'Limpiar y aceitar cada 3 meses (Mobil Vactra Oil No. 2 SLC).',
    'Ruido o cama desnivelada.',
    ['#/cap/mant-husillos', '#/guia/lubricar-husillos']);
  c('guia-z', 'ejez', 53.5, 40, 'C6', 'Guía lineal del eje Z', 'Z linear rail',
    'En los perfiles verticales.',
    'Guía el movimiento vertical de la cama.',
    'No retirar los topes de los bloques.',
    'Limpiar y aceitar cada 3 meses.',
    'Rozamiento: capas irregulares.',
    ['#/cap/mant-guias', '#/guia/limpiar-guias']);
  c('motor-x', 'ejez', 53, 6, 'E210', 'Motores del eje X', 'X axis motors',
    'Parte superior trasera.',
    'Mueven la viga de adelante hacia atrás (eje X).',
    'Mover los ejes a mano solo lentamente y con el equipo apagado (los motores generan corriente de retorno).',
    'Revisar el prisionero de la polea sobre la cara plana del eje.',
    'Pérdida de pasos o desplazamientos de capa.',
    ['#/cap/finales', '#/diagnostico/ejes-no-mueven']);
  c('correas', 'ejez', 30, 10, 'E396', 'Correas de transmisión', 'Timing belts',
    'A lo largo de los perfiles superiores (X) y de la viga (Y).',
    'Transmiten el movimiento de los motores.',
    'No tensar en exceso: sobrecalienta los controladores.',
    'Revisar tensión pareja y dientes.',
    'Desplazamientos de capa o vibraciones.',
    ['#/cap/mant-correas', '#/guia/revisar-correas']);
  c('poleas', 'ejez', 56, 8, 'C1', 'Poleas y tensores', 'Pulleys and idlers',
    'Junto a los motores y en los extremos de los perfiles.',
    'Guían las correas.',
    'Revisar con el equipo apagado.',
    'Comprobar el prisionero sobre la cara plana del eje.',
    'Polea floja: desplazamientos de capa.',
    ['#/cap/mant-correas', '#/diagnostico/capas-desplazadas']);
  c('motor-z', 'ejez', 56.5, 80, 'E378', 'Motores del eje Z', 'Z axis motors',
    'Parte inferior, bajo cada husillo (posición provisional).',
    'Mueven los husillos de la cama.',
    'No girar a mano con el equipo encendido.',
    'Ninguno específico.',
    'Cama inclinada tras un fallo: ver calibración de inclinación.',
    ['#/cap/mant-husillos', '#/guia/bed-tilt']);
  c('guias-x', 'ejez', 75, 10, 'E364', 'Guías lineales del eje X', 'X linear rails',
    'Sobre los perfiles laterales superiores.',
    'Guían la viga del eje X.',
    'No retirar los topes.',
    'Limpiar y aceitar cada 3 meses.',
    'Ruido o desplazamientos.',
    ['#/cap/mant-guias']);
  c('herramienta-idex', 'ejez', 12, 45, 'C186', 'Herramienta de calibración IDEX', 'IDEX calibration tool',
    'Base en el perfil 4040 izquierdo hacia el frente; soporte a 120 mm del borde delantero de la cama (posición provisional).',
    'Calibra automáticamente el Z-offset de ambos cabezales.',
    'Con la cama fría y las boquillas limpias. ' + ELEC,
    'Mantener limpia la superficie de contacto.',
    'La calibración falla: ver diagnóstico IDEX.',
    ['#/cap/idex', '#/guia/idex-auto-dual', '#/diagnostico/boquilla-mas-alta']);
  c('puck', 'ejez', 38, 20, 'E2', 'Puck de Z-offset', 'Z-offset puck',
    'Se coloca sobre la cama solo durante la calibración (posición provisional).',
    'Mide el Z-offset por contacto eléctrico entre boquilla y puck.',
    'No funciona con boquillas de rubí o recubiertas ni con filamento en la punta. Cama fría.',
    'Guardarlo limpio.',
    'No detecta contacto: limpiar la boquilla.',
    ['#/cap/calibracion', '#/guia/z-offset']);
})();
