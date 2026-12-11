/* Plan de mantenimiento y listas de comprobación.
   origen: 'oficial' (calendario de UltiMaker o artículo citado), 'manual' (manual de 2018), 'lab' (recomendación del laboratorio).
   Tiempo y dificultad: estimaciones orientativas del laboratorio. */
'use strict';
const { KB } = require('./lib');
const R = require('./refs');
const SCHED = KB('1667410987947');

const frecuencias = [
  { id: 'impresion', t: 'Antes / después de cada impresión', dias: 0 },
  { id: 'semanal', t: 'Semanal', dias: 7 },
  { id: 'mensual', t: 'Mensual (o cuando sea necesario)', dias: 30 },
  { id: 'trimestral', t: 'Trimestral (o 300–400 h)', dias: 91, h: 300 },
  { id: 'semestral', t: 'Semestral (o 700–800 h)', dias: 182, h: 700 },
  { id: 'anual', t: 'Anual (o 1.500 h)', dias: 365, h: 1500 },
  { id: 'horas', t: 'Por horas de impresión', dias: 0 },
  { id: 'condicion', t: 'Por condición', dias: 0 },
];

const A = (id, f, act, comp, herr, tiempo, dif, resp, proc, origen, fuente, extra) => Object.assign({ id, f, act, comp, herr, tiempo, dif, resp, proc, origen, fuente }, extra || {});

const actividades = [
  A('pre', 'impresion', 'Lista de comprobación antes de imprimir', 'General', 'Ninguna', '2 min', 'Baja', 'Operador', '13.1', 'lab', R.MANUAL),
  A('post', 'impresion', 'Retirar la pieza, volver a colocar el vidrio, cerrar abrazaderas y guardar materiales sensibles', 'General', 'Espátula, bolsas con desecante', '5 min', 'Baja', 'Operador', '13.5', 'lab', R.MANUAL),
  A('purga', 'impresion', 'Con Material Station: retirar los hilos de purga después de cada impresión (o al menos una vez por semana)', 'Material Station / interior', 'Pinzas', '2 min', 'Baja', 'Operador', '15.13', 'oficial', KB('1667417573978')),
  A('insp', 'semanal', 'Inspección visual: interior limpio, clips de los tubos colocados, cubierta de tobera entera, bobinas que giran libres', 'General', 'Linterna', '5 min', 'Baja', 'Operador', '15.1', 'lab', SCHED),
  A('humedad', 'semanal', 'Comprobar la humedad del almacenamiento de materiales y el estado del desecante', 'Materiales', 'Higrómetro', '2 min', 'Baja', 'Operador', '14.6', 'lab', KB('1667410781492')),
  A('M1', 'mensual', 'Limpiar la placa de vidrio y revisar las abrazaderas', 'Placa de vidrio', 'Agua tibia, esponja no abrasiva, paño', '15 min', 'Baja', 'Operador', '15.2', 'oficial', SCHED),
  A('M2', 'mensual', 'Limpiar el exterior de las toberas', 'Print cores', 'Pinzas, guantes térmicos', '10 min', 'Baja', 'Operador', '10.5', 'oficial', SCHED),
  A('M5l', 'mensual', 'Limpiar los tubos Bowden', 'Tubos Bowden', 'Esponja o papel, trozo de filamento', '15 min', 'Media', 'Operador', '9.3', 'oficial', SCHED),
  A('M14', 'mensual', 'Limpiar el interior, el suelo bajo la placa, puertas y pantalla', 'Exterior / interior', 'Paño de microfibra, aspiradora de mano', '15 min', 'Baja', 'Operador', '15.1', 'oficial', SCHED),
  A('M10xy', 'mensual', 'Una gota de aceite en los ejes X/Y (marco y ejes del cabezal)', 'Ejes X/Y', 'Aceite UltiMaker, paño', '10 min', 'Baja', 'Operador', '15.7', 'oficial', SCHED),
  A('M13', 'trimestral', 'Comprobar y tensar las correas cortas', 'Correas / motores X e Y', 'Destornillador hexagonal 2 mm', '20 min', 'Media', 'Técnico', '15.9', 'oficial', SCHED),
  A('M8', 'trimestral', 'Comprobar y limpiar el ventilador frontal del cabezal', 'Ventilador frontal', 'Pinzas', '10 min', 'Media', 'Operador', '15.4', 'oficial', SCHED, { nota: 'En revisiones posteriores (ventilador invertido) puede ser menos necesario.' }),
  A('M9', 'trimestral', 'Revisar la cubierta de tobera (y sustituirla si está dañada)', 'Cubierta de tobera', 'Cubierta de repuesto', '10–15 min', 'Media', 'Operador', '15.3', 'oficial', SCHED),
  A('M11', 'trimestral', 'Limpiar y engrasar el husillo del eje Z', 'Husillo Z', 'Grasa UltiMaker, paño', '15 min', 'Baja', 'Operador', '15.8', 'oficial', SCHED),
  A('M6', 'trimestral', 'Abrir y limpiar los alimentadores', 'Alimentadores', 'Destornillador hexagonal 2 mm, pincel', '30 min', 'Media', 'Técnico', '8.3', 'lab', KB('1667418055377'), { nota: 'El calendario oficial indica 6 meses o 700–800 h; el artículo de limpieza y el manual de 2018 indican 3 meses. El laboratorio adopta 3 meses.' }),
  A('M12', 'semestral', 'Comprobar la holgura de los ejes X/Y y ajustar poleas', 'Ejes X/Y / poleas', 'Destornillador hexagonal 2 mm', '20 min', 'Media', 'Técnico', '15.7', 'oficial', SCHED),
  A('M10z', 'semestral', 'Una gota de aceite en los ejes Z si se notan secos', 'Ejes Z', 'Aceite UltiMaker', '5 min', 'Baja', 'Operador', '15.8', 'oficial', SCHED),
  A('M7', 'anual', 'Limpiar y engrasar el engranaje de los alimentadores', 'Alimentadores', 'Destornillador hexagonal 2 mm, grasa UltiMaker', '40 min', 'Alta', 'Técnico', '8.4', 'oficial', SCHED),
  A('M5r', 'anual', 'Revisar los tubos Bowden y sustituirlos si están dañados', 'Tubos Bowden', 'Tubos de repuesto (si hacen falta)', '20 min', 'Media', 'Técnico', '9.2', 'oficial', SCHED),
  A('M15', 'anual', 'Cambiar el filtro del Air Manager (cada 1.500 h)', 'Air Manager', 'Filtro nuevo, bolsa resellable', '10 min', 'Baja', 'Operador', '15.13', 'oficial', SCHED, { solo: 'Air Manager' }),
  A('M17v', 'anual', 'Limpiar los ventiladores del sistema (parte trasera)', 'Ventiladores del sistema', 'Aire (soplador)', '10 min', 'Baja', 'Operador', '15.4', 'manual', KB('1667338538024')),
  A('M17b', 'anual', 'Lubricar las bisagras de las puertas', 'Puertas', 'Aceite UltiMaker', '5 min', 'Baja', 'Operador', '15.4', 'manual', R.MANUAL),
  A('elec', 'anual', 'Inspección eléctrica visual (cables, tomas, conectores)', 'Sistema eléctrico', 'Linterna', '10 min', 'Baja', 'Técnico', '15.11', 'lab', R.MANUAL),
  A('fw', 'semestral', 'Revisar la versión de firmware y de Cura; exportar copia del registro', 'Software', 'Memoria USB', '15 min', 'Baja', 'Técnico', '21.5', 'lab', KB('1667337928766')),
  A('BB', 'horas', 'Limpieza interior del print core BB (hot/cold pull)', 'Print core BB', 'Filamento de limpieza, alicates, guantes térmicos', '20 min', 'Media', 'Operador', '10.6', 'oficial', KB('1667337928445'), { h: 400 }),
  A('CC', 'horas', 'Limpieza interior del print core CC (hot/cold pull)', 'Print core CC', 'Filamento de limpieza, alicates, guantes térmicos', '20 min', 'Media', 'Operador', '10.6', 'oficial', KB('1667337928445'), { h: 100, nota: 'Con CC 0.4 y compuestos de fibra larga: después de cada impresión.' }),
  A('AAcond', 'condicion', 'Limpieza interior del print core AA al cambiar a un material de temperatura muy distinta o color contrastado', 'Print core AA', 'Filamento de limpieza', '20 min', 'Media', 'Operador', '10.6', 'oficial', KB('1667337928445')),
  A('mordido', 'condicion', 'Tras un episodio de filamento mordido: limpiar alimentador, tubo Bowden y print core', 'Extrusión', 'Ver procedimientos', '60 min', 'Media', 'Técnico', '8.5', 'oficial', KB('1667411553831')),
  A('xy', 'condicion', 'Calibración XY al instalar un print core nuevo o cuando los materiales no queden alineados', 'Calibración', 'Hoja de calibración XY', '30 min', 'Media', 'Operador', '11.4', 'oficial', KB('1667411154180')),
  A('lift', 'condicion', 'Calibrar el interruptor de elevación tras reparaciones, recuperación de firmware o transporte', 'Cabezal', 'Ninguna', '10 min', 'Media', 'Técnico', '11.5', 'oficial', KB('000002889')),
  A('nivel', 'condicion', 'Nivelación manual tras errores de nivelación activa', 'Placa', 'Tarjeta de calibración', '15 min', 'Media', 'Operador', '11.2', 'oficial', KB('1667411152950')),
  A('secado', 'condicion', 'Secar el material ante hilos, burbujas o chasquidos', 'Materiales', 'Secador de filamento', 'Según material', 'Baja', 'Operador', '14.6', 'oficial', KB('1667412438817')),
];

const checklists = [
  { id: 'antes', t: 'Antes de imprimir', icon: 'checkSq', items: [
    'Placa de vidrio limpia y con adhesivo si el material lo pide.',
    'Abrazaderas delanteras cerradas; vidrio sin inclinar.',
    'Dos print cores instalados; toberas sin restos.',
    'Materiales y print cores de la impresora iguales a los elegidos en Cura.',
    'Bobinas que giran libres, sin cruces; palanca del alimentador abajo.',
    'Clips colocados en los tubos Bowden (alimentador y cabezal).',
    'Nada debajo de la placa ni dentro de la impresora.',
    'Puertas cerradas.',
    'Archivo segmentado para la UltiMaker S5, revisado en la vista previa.',
  ] },
  { id: 'durante', t: 'Durante la impresión', icon: 'eye', items: [
    'No tocar la impresora ni la mesa durante la nivelación activa.',
    'Primera capa uniforme y pegada en toda la superficie.',
    'Sin chasquidos en los alimentadores ni filamento mordido.',
    'Bobinas girando libres; sin hilos enredados en el cabezal.',
    'Soportes y voladizos imprimiéndose bien.',
    'Sin humo, olor a quemado ni ruidos extraños.',
  ] },
  { id: 'despues', t: 'Después de imprimir', icon: 'check', items: [
    'Esperar a que la placa se enfríe antes de retirar la pieza.',
    'Retirar la pieza (con el vidrio fuera si hace falta espátula).',
    'Volver a colocar el vidrio y cerrar las abrazaderas.',
    'Confirmar en la pantalla que se ha retirado la impresión.',
    'Retirar restos de purga e hilos del interior.',
    'Guardar PVA, Nylon y TPU en bolsa con desecante.',
    'Anotar incidencias y material usado en el registro.',
  ] },
  { id: 'preventivo', t: 'Mantenimiento preventivo mensual', icon: 'wrench', items: [
    'Impresora apagada o desactivada en Digital Factory; fría (30 min).',
    'Placa de vidrio lavada y abrazaderas revisadas (M1).',
    'Exterior de las toberas limpio (M2).',
    'Tubos Bowden limpios y con clips (M5).',
    'Interior, suelo bajo la placa, puertas y pantalla limpios (M14).',
    'Una gota de aceite en los ejes X/Y; cabezal movido para repartirlo (M10).',
    'Actividad anotada en el registro.',
  ] },
  { id: 'cambio-filamento', t: 'Cambio de filamento', icon: 'spool', items: [
    'Material nuevo seco y compatible con el print core instalado.',
    'Si la temperatura es muy distinta o el color contrasta: descargar primero y valorar limpiar el print core.',
    'Configuración → material del extrusor → Cambiar.',
    'Bobina colocada en el sentido correcto (material 2 más cerca del panel trasero).',
    'Filamento introducido por debajo del alimentador hasta que lo agarre.',
    'Material detectado por NFC o seleccionado a mano.',
    'Flujo confirmado: hilo continuo, uniforme y del color nuevo.',
  ] },
  { id: 'limpieza-alimentador', t: 'Limpieza del alimentador', icon: 'gear', items: [
    'Material descargado; impresora apagada.',
    'Tensión del alimentador reducida y tubo Bowden retirado del alimentador.',
    'Tornillos de la carcasa retirados con el destornillador hexagonal de 2 mm.',
    'Partículas retiradas de la rueda moleteada con un pincel (sin lubricar).',
    'Carcasa montada y tornillos apretados sin forzar.',
    'Tubo Bowden insertado hasta el fondo y clip colocado.',
    'Tensión devuelta al centro del indicador.',
    'Prueba de carga con flujo constante.',
  ] },
  { id: 'limpieza-printcore', t: 'Limpieza del print core', icon: 'nozzle', items: [
    'Guantes térmicos, gafas y alicates preparados.',
    'Filamento de limpieza (o PLA) a mano; alicates de corte.',
    'Procedimiento guiado iniciado desde el menú de mantenimiento.',
    'Tubo Bowden retirado del cabezal cuando lo pida la pantalla.',
    'Hot pull repetido hasta que no salga material carbonizado.',
    'Cold pull hasta que la punta salga limpia.',
    'Tubo Bowden insertado y clip colocado.',
    'Material cargado y flujo confirmado.',
  ] },
];

module.exports = { frecuencias, actividades, checklists };
