/* Inventario de imágenes del manual.
   Para sustituir una imagen basta con cambiar el archivo de origen (src) o colocar
   un archivo con el mismo nombre en 02_Prototipo_Navegable/assets/images/<carpeta>/.
   Tipos: oficial (UltiMaker), foto (licencia libre), captura (Cura), esquema (elaboración propia). */
'use strict';
const R = require('./refs');

// Rutas relativas a la carpeta raíz del proyecto (Ultimaker_S5_Manual). Los originales están en 03_Recursos_Visuales.
const SRC = {
  man: '03_Recursos_Visuales/Fotografias/Oficiales_UltiMaker_manual_2018/',   // imágenes extraídas del manual oficial de 2018
  web: '03_Recursos_Visuales/Fotografias/Oficiales_UltiMaker_web/',          // imágenes oficiales de ultimaker.com
  fig: '03_Recursos_Visuales/Fotografias/Licencia_libre/',                    // fotos con licencia libre (recortadas y rotuladas)
  cura: '03_Recursos_Visuales/Capturas_Cura/',                                 // capturas propias de UltiMaker Cura 5.1.0
  esq: '03_Recursos_Visuales/Diagramas/',                                      // esquemas de elaboración propia
};
// Carpeta de origen de una figura del contenido según el prefijo del archivo
const figSrc = (file) => (/^cura_/.test(file) ? SRC.cura : /^esq_/.test(file) ? SRC.esq : SRC.fig) + file;
const MAN_CREDIT = (p) => `© UltiMaker. «Manual de instalación y uso de la Ultimaker S5» (ES, v1.8, 2018), p. ${p}.`;
const WEB_CREDIT = '© UltiMaker. Imagen de la página oficial del producto (ultimaker.com).';
const WEB_URL = 'https://ultimaker.com/3d-printers/s-series/ultimaker-s5/';

// [clave, archivo de origen, pie de foto, página del manual]
const MANUAL = [
  ['um.frontal', 'p10_006.jpeg', 'UltiMaker S5: vista frontal del producto.', 10],
  ['um.trasera', 'p10_007.jpeg', 'UltiMaker S5: vista posterior con el soporte de bobina doble y los tubos guía.', 10],
  ['um.desembalaje_1', 'p13_008.jpeg', 'Desembalaje: levantar la sección superior de la caja sujetándola por las asas.', 13],
  ['um.desembalaje_2', 'p13_009.jpeg', 'Desembalaje: retirar la sección de espuma superior.', 13],
  ['um.desembalaje_3', 'p13_010.jpeg', 'Desembalaje: deslizar el sellado central de la parte inferior de las puertas y retirar los sellados.', 13],
  ['um.desembalaje_4', 'p13_011.jpeg', 'Desembalaje: pinzas de seguridad de plástico de la sección inferior de la caja.', 13],
  ['um.contenido_caja', 'p14_012.jpeg', 'Contenido de la caja de accesorios de la UltiMaker S5 (según el manual de 2018).', 14],
  ['um.cable_nfc', 'p15_013.jpeg', 'Conexión del cable NFC del soporte de bobina en la toma NFC del panel posterior.', 15],
  ['um.soporte_bobina', 'p15_014.jpeg', 'Montaje del soporte de bobina en el panel posterior.', 15],
  ['um.tubo_cabezal_1', 'p15_015.jpeg', 'Inserción del tubo guía (Bowden) en el cabezal de impresión.', 15],
  ['um.tubo_cabezal_2', 'p15_016.jpeg', 'Tubo guía insertado en el cabezal: se asegura con la abrazadera del collarín.', 15],
  ['um.clip_collarin', 'p15_017.jpeg', 'Abrazadera (clip) del collarín de acoplamiento del tubo guía.', 15],
  ['um.clip_colocar', 'p15_018.jpeg', 'Colocación de la abrazadera en el collarín del cabezal.', 15],
  ['um.puertas', 'p16_019.jpeg', 'Apertura de las puertas de vidrio.', 16],
  ['um.abrazadera_delantera', 'p16_020.jpeg', 'Abrazadera delantera de la placa de impresión.', 16],
  ['um.cable_alimentacion', 'p16_021.jpeg', 'Conexión del cable de alimentación en la toma del panel posterior.', 16],
  ['um.placa_colocar', 'p16_022.jpeg', 'Colocación de la placa de vidrio: se desliza hasta encajar en las abrazaderas traseras.', 16],
  ['um.placa_cerrar', 'p16_023.jpeg', 'Cierre de las abrazaderas delanteras de la placa de vidrio.', 16],
  ['um.pegamento', 'p18_024.jpeg', 'Aplicación de una capa fina de pegamento en la placa de vidrio.', 18],
  ['um.printcore_1', 'p19_025.jpeg', 'Soporte del ventilador del cabezal abierto para acceder a las ranuras de los print cores.', 19],
  ['um.printcore_2', 'p19_026.jpeg', 'Inserción de un print core en su ranura del cabezal.', 19],
  ['um.bobina_1', 'p20_027.jpeg', 'Carga de material: soporte de bobina y guía de material en la parte posterior.', 20],
  ['um.bobina_2', 'p20_028.jpeg', 'Colocación de una bobina en el soporte de bobina.', 20],
  ['um.bobina_3', 'p21_029.jpeg', 'Carga de material: colocación de la bobina en el soporte.', 21],
  ['um.bobina_4', 'p21_030.jpeg', 'Colocación de la segunda bobina en el soporte doble.', 21],
  ['um.bobina_5', 'p21_031.jpeg', 'Bobina de material UltiMaker con el soporte de bobina.', 21],
  ['um.filamento_alimentador', 'p21_032.jpeg', 'Introducción del filamento en el alimentador por la parte inferior.', 21],
  ['um.ethernet', 'p22_033.jpeg', 'Conexión del cable Ethernet en el panel posterior.', 22],
  ['um.usb', 'p31_039.jpeg', 'Inserción de una memoria USB en el puerto frontal.', 31],
  ['um.retirar_pieza', 'p32_040.jpeg', 'Retirada de la pieza de la placa de vidrio con una espátula.', 32],
  ['um.pva_agua_1', 'p33_041.jpeg', 'Disolución del soporte de PVA en agua.', 33],
  ['um.pva_agua_2', 'p33_042.jpeg', 'Pieza con soporte de PVA tras la disolución en agua.', 33],
  ['um.breakaway_1', 'p34_043.jpeg', 'Retirada del soporte Breakaway con alicates (con guantes).', 34],
  ['um.breakaway_2', 'p34_044.jpeg', 'Retirada del soporte Breakaway: separar el soporte de la pieza.', 34],
  ['um.nivelacion_1', 'p36_045.jpeg', 'Cabezal sobre la placa durante la calibración de la nivelación.', 36],
  ['um.nivelacion_2', 'p36_046.jpeg', 'Rueda de ajuste bajo la placa de impresión (nivelación manual).', 36],
  ['um.tarjeta_calibracion', 'p37_047.jpeg', 'Tarjeta de calibración entre la tobera y la placa (nivelación manual).', 37],
  ['um.nivelacion_3', 'p37_048.jpeg', 'Ajuste de la rueda de la placa durante la nivelación manual.', 37],
  ['um.elevacion_1', 'p38_049.jpeg', 'Cabezal de impresión: acceso al interruptor de elevación del print core 2.', 38],
  ['um.elevacion_2', 'p38_050.jpeg', 'Accionamiento del interruptor de elevación en el lateral del cabezal.', 38],
  ['um.xy_hoja', 'p38_051.jpeg', 'Calibración XY: la placa con la impresión de calibración.', 38],
  ['um.xy_lectura', 'p38_052.jpeg', 'Calibración XY: lectura de la hoja de calibración.', 38],
  ['um.bolsa_material_1', 'p41_053.jpeg', 'Almacenamiento: bobina dentro de una bolsa resellable.', 41],
  ['um.bolsa_material_2', 'p41_054.jpeg', 'Almacenamiento: cierre de la bolsa con el desecante.', 41],
  ['um.vidrio_abrir', 'p43_055.jpeg', 'Apertura de las abrazaderas delanteras para retirar el vidrio.', 43],
  ['um.vidrio_retirar', 'p43_056.jpeg', 'Retirada de la placa de vidrio deslizándola hacia delante.', 43],
  ['um.vidrio_lavar', 'p43_057.jpeg', 'Lavado de la placa de vidrio con agua y una esponja.', 43],
  ['um.vidrio_secar', 'p43_058.jpeg', 'Secado de la placa de vidrio con un paño de microfibra.', 43],
  ['um.toberas_limpiar', 'p44_059.jpeg', 'Limpieza del exterior de las toberas con pinzas.', 44],
  ['um.puertas_limpiar', 'p44_060.jpeg', 'Limpieza de las puertas de vidrio con un paño.', 44],
  ['um.pantalla_limpiar', 'p44_061.jpeg', 'Limpieza del frontal y la pantalla táctil con un paño.', 44],
  ['um.tubo_retirar_cabezal', 'p45_062.jpeg', 'Retirada del tubo guía: presionar el collarín y tirar del tubo.', 45],
  ['um.tubo_limpiar', 'p45_063.jpeg', 'Limpieza del tubo guía empujando un trozo de esponja con filamento.', 45],
  ['um.interior_limpiar', 'p46_064.jpeg', 'Limpieza del interior de la impresora con un paño de microfibra.', 46],
  ['um.aceite_xy', 'p47_065.jpeg', 'Lubricación de los ejes X/Y con una gota de aceite.', 47],
  ['um.aceite_z', 'p47_066.jpeg', 'Lubricación de los ejes Z con una gota de aceite.', 47],
  ['um.holgura_ejes', 'p48_067.jpeg', 'Comprobación de holgura: intentar mover el eje adelante y atrás con firmeza.', 48],
  ['um.correa_tornillos', 'p49_068.jpeg', 'Tensado de correas cortas: aflojar los tornillos del motor.', 49],
  ['um.correa_motor', 'p49_069.jpeg', 'Tensado de correas cortas: presionar el motor hacia abajo y apretar los tornillos.', 49],
  ['um.ventilador_frontal', 'p50_070.jpeg', 'Soporte del ventilador abierto: retirada de hilos del ventilador frontal con pinzas.', 50],
  ['um.cubierta_1', 'p51_071.jpeg', 'Cubierta de tobera: abrir el soporte del ventilador del cabezal.', 51],
  ['um.cubierta_2', 'p51_072.jpeg', 'Cubierta de tobera: retirar la cubierta del soporte del ventilador.', 51],
  ['um.cubierta_3', 'p51_073.jpeg', 'Cubierta de tobera: revisar ambos lados de la cubierta.', 51],
  ['um.cubierta_4', 'p52_074.jpeg', 'Cubierta de tobera: colocar la cubierta nueva en el soporte.', 52],
  ['um.cubierta_5', 'p52_075.jpeg', 'Cubierta de tobera: encajar las pestañas de la cubierta.', 52],
  ['um.cubierta_6', 'p52_076.jpeg', 'Cubierta de tobera: comprobar el ajuste alrededor de las toberas.', 52],
  ['um.cubierta_7', 'p52_077.jpeg', 'Cubierta de tobera: cerrar el soporte del ventilador.', 52],
  ['um.husillo_grasa', 'p53_078.jpeg', 'Engrase del husillo del eje Z.', 53],
  ['um.alimentador_tornillos', 'p54_079.jpeg', 'Limpieza del alimentador: retirar los tornillos de la carcasa.', 54],
  ['um.alimentador_abierto', 'p54_080.jpeg', 'Limpieza del alimentador: carcasa abierta, rueda moleteada visible.', 54],
  ['um.alimentador_cepillo', 'p54_081.jpeg', 'Limpieza del alimentador: retirar partículas con un pincel pequeño.', 54],
  ['um.pull_1', 'p55_082.jpeg', 'Limpieza del print core: retirar la abrazadera del collarín en el cabezal.', 55],
  ['um.pull_2', 'p55_083.jpeg', 'Limpieza del print core: sacar el tubo guía del cabezal.', 55],
  ['um.pull_3', 'p56_084.jpeg', 'Limpieza del print core: introducir el filamento de limpieza por la parte superior del cabezal.', 56],
  ['um.pull_4', 'p56_085.jpeg', 'Limpieza del print core: sujetar el filamento con alicates.', 56],
  ['um.pull_resultados', 'p56_086.jpeg', 'Puntas de filamento tras sucesivos tirones: de sucias a limpias.', 56],
  ['um.pull_5', 'p57_087.jpeg', 'Limpieza del print core: tirar del filamento con un movimiento rápido.', 57],
  ['um.pull_6', 'p57_088.jpeg', 'Limpieza del print core: retirar el filamento extraído.', 57],
  ['um.pull_sucio', 'p57_089.jpeg', 'Punta de filamento con material carbonizado: repetir el tirón.', 57],
  ['um.pull_medio', 'p57_090.jpeg', 'Punta de filamento con restos: repetir el tirón.', 57],
  ['um.pull_limpio', 'p57_091.jpeg', 'Punta de filamento limpia: el print core está limpio.', 57],
  ['um.pull_7', 'p57_092.jpeg', 'Volver a insertar el tubo guía en el cabezal.', 57],
  ['um.pull_8', 'p57_093.jpeg', 'Asegurar el tubo guía con la abrazadera.', 57],
  ['um.engranaje_1', 'p58_094.jpeg', 'Engrase del engranaje: retirar los tornillos del alimentador.', 58],
  ['um.engranaje_2', 'p58_095.jpeg', 'Engrase del engranaje: alimentador separado del panel, engranaje visible.', 58],
  ['um.engranaje_3', 'p58_096.jpeg', 'Engrase del engranaje: aplicar una pequeña cantidad de grasa.', 58],
  ['um.engranaje_4', 'p58_097.jpeg', 'Engrase del engranaje: volver a montar el alimentador y asegurar el tubo.', 58],
  ['um.collarines', 'p60_098.jpeg', 'Collarines de acoplamiento de los tubos guía.', 60],
  ['um.panel_trasero', 'p61_099.jpeg', 'Panel posterior: ventilador del sistema, toma Ethernet y toma de alimentación.', 61],
  ['um.bisagras', 'p62_100.jpeg', 'Lubricación de las bisagras de las puertas.', 62],
  ['um.contactos_core', 'p65_101.jpeg', 'Limpieza de los contactos de un print core con un bastoncillo y alcohol.', 65],
  ['um.def_infraextrusion', 'p66_102.jpeg', 'Ejemplo de infraextrusión: capas finas, huecos y puntos.', 66],
  ['um.def_deformacion', 'p67_103.jpeg', 'Ejemplo de deformación: esquina levantada de la placa.', 67],
];

// Fotos con licencia libre ya recortadas y rotuladas en el manual anterior
const LIBRES = [
  ['lib.frontal_anotada', SRC.fig + 'foto_frontal_anotada.jpg', 'foto', 'Vista frontal de una UltiMaker S5 con sus componentes principales.', R.CR.fmn, R.URL.fmn],
  ['lib.cabezal', SRC.fig + 'foto_cabezal.jpg', 'foto', 'Cabezal de impresión de una S5 durante una impresión.', R.CR.usaf, R.URL.usaf2],
  ['lib.airmanager', SRC.fig + 'foto_airmanager.jpg', 'foto', 'UltiMaker S5 con Air Manager instalado.', R.CR.miribel, R.URL.miribel],
  ['lib.probundle', SRC.fig + 'foto_probundle.jpg', 'foto', 'UltiMaker S5 Pro Bundle: S5 sobre Material Station, con Air Manager.', R.CR.usaf, R.URL.usaf1],
];

const WEB = [
  ['web.producto', SRC.web + 'S5-hero-image.png', 'UltiMaker S5: imagen oficial del producto.'],
  ['web.laboratorio', SRC.web + 'S5-Video-module.png', 'UltiMaker S5 en un entorno de trabajo (imagen oficial).'],
];

function all() {
  const out = {};
  MANUAL.forEach(([k, f, cap, p]) => { out[k] = { k, src: SRC.man + f, out: 'oficial/manual_' + f.replace(/\.jpeg$/, '.jpg'), cap, tipo: 'oficial', credito: MAN_CREDIT(p), url: R.MANUAL }; });
  LIBRES.forEach(([k, src, tipo, cap, cr, url]) => { out[k] = { k, src, out: 'fotos/' + src.split('/').pop(), cap, tipo, credito: cr, url }; });
  WEB.forEach(([k, src, cap]) => { out[k] = { k, src, out: 'oficial/' + src.split('/').pop(), cap, tipo: 'oficial', credito: WEB_CREDIT, url: WEB_URL }; });
  return out;
}

module.exports = { all, SRC, figSrc };
