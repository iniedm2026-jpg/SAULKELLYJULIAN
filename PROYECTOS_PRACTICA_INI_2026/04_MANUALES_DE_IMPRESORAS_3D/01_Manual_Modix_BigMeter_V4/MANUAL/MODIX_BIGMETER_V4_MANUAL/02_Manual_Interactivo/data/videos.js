/* =====================================================================
   Videoteca — Manual interactivo Modix BIG-Meter V4.
   Solo identificadores de YouTube verificados (embebidos en las páginas del área de clientes de Modix
   o encontrados en búsquedas y comprobados; ver _herramientas/fuentes_imagenes/videos_meta.tsv).
   No se descargan ni redistribuyen videos: se enlazan o se reproducen bajo demanda (requiere internet).
   «pag» = página oficial donde Modix publica el video (consultada el 2026-12-03).
   Descartados por pertenecer a otra generación o modelo: los 16 videos de la página «Primary Printhead»
   (cabezal Titan Aero de la generación 3: E8HYgVySkQ0, UFCnWvwkGqU, FFyf3yHAGnk, 4me8UZMPP_Q, 5wH9eTaexA4,
   8a8L2j8KFTg, c-HMJdcfp4M, v6oua7KDmcE, uKf30QU0lws, OqGB3Zj73ys, -9ua-6eURbA, r55C_AIyEvA, Gx4cYDhILm4,
   C8PNd4_LN98, Q5nAMtMj580, tGIuRWVCyg8) y i-8LJyFpuJQ («60 v4 1 12», pantalla de la BIG-60).
   ===================================================================== */
(function () {
  'use strict';
  var S = 'https://www.support.modix3d.com/';
  var MS = 'Modix Support', ML = 'Modix Large Scale 3D Printers.', M3 = 'Modix 3D Printers';
  var GEN = 'Video promocional publicado en la página actual del BIG-Meter (generación 5). El principio de funcionamiento es el mismo, pero el hardware mostrado puede no coincidir con la V4: úselo solo como referencia conceptual. ';
  var TER = 'Video de terceros. La generación del equipo mostrado no está confirmada: compare con su V4 antes de seguir cualquier paso. ';
  var V = [
    // ---------- Ensamblaje: chasis ----------
    ['tT2qBtcwypk', 'Chasis, paso 1.1: clip metálico', 'Step 1.1 - Chassis Assembly - Metal clip', MS, 8, 'Ensamblaje', 'Colocación del clip metálico en las uniones del chasis de perfiles de aluminio.', ['ensamblaje'], 'chassis-assembly-v4-meter/'],
    ['Ml_RyDnSYsY', 'Chasis, paso 1.2: perfiles deslizantes', 'Step 1.2 - Chassis Assembly - Sliding Profiles', MS, 4, 'Ensamblaje', 'Cómo se deslizan los perfiles sobre las tuercas en T durante el armado del chasis.', ['ensamblaje'], 'chassis-assembly-v4-meter/'],
    ['VqvFehMFmeY', 'Chasis, paso 1.3: primer marco', 'Step 1.3 - Chassis Assembly - First Frame', MS, 11, 'Ensamblaje', 'Armado del primer marco rectangular del chasis.', ['ensamblaje'], 'chassis-assembly-v4-meter/'],
    ['RlRWS7HyLko', 'Chasis, paso 1.4: unión de los dos marcos', 'Step1.4 - Chassis Assembly - Connecting two frames', MS, 30, 'Ensamblaje', 'Unión de los dos marcos laterales con los perfiles transversales. Requiere dos personas.', ['ensamblaje'], 'chassis-assembly-v4-meter/'],
    ['qD-PyFN2mcE', 'Chasis, paso 1.5: cierre del chasis', 'Step 1.5 - Chassis Assembly - Completing', MS, 19, 'Ensamblaje', 'Montaje de los perfiles restantes para completar la estructura.', ['ensamblaje'], 'chassis-assembly-v4-meter/'],
    ['k1thvRw37s4', 'Chasis, paso 1.10: nivelación de las ruedas', '1.10 - Chassis Assembly - Leveling casters', MS, 22, 'Ensamblaje', 'Ajuste de las ruedas niveladoras para apoyar el equipo de forma estable. Útil también al reubicar la impresora.', ['ensamblaje', 'mant-estructura'], 'chassis-assembly-v4-meter/'],
    // ---------- Ensamblaje: sistema de movimiento ----------
    ['QbaA4bolhDs', 'Cómo colocar una tuerca en T en el perfil', 'How to place t nut', ML, 21, 'Ensamblaje', 'Inserción de tuercas en T (T-nut) en la ranura de los perfiles 4040/2020. Técnica que se repite en todo el ensamblaje.', ['ensamblaje', 'herramientas'], 'motion-system-assembly-v4-meter/'],
    ['dXCIdYgar6I', 'Movimiento, paso 2.3: alineación de las guías X', 'Step 2.3 - Motion - X rails Alignment', MS, 52, 'Ensamblaje', 'Alineación de las guías lineales del eje X: deben quedar centradas en sus perfiles y paralelas entre sí.', ['ensamblaje', 'mant-guias'], 'motion-system-assembly-v4-meter/'],
    ['O3jvDIS3RAM', 'Movimiento: montaje de la guía del eje Z', 'Mp1s2 3 Z rail', MS, 108, 'Ensamblaje', 'Montaje de una guía lineal del eje Z en el perfil vertical (sistema de movimiento de la BIG-Meter).', ['ensamblaje', 'mant-guias'], 'motion-system-assembly-v4-meter/'],
    // ---------- Ensamblaje: correas ----------
    ['Z6tnppDVCVI', 'Correa del eje X: inserción', 'Step 6 - X axis belt insertion', MS, 31, 'Ensamblaje', 'Paso de la correa GT2 del eje X por poleas y soportes.', ['ensamblaje', 'mant-correas'], 'timing-belts-idex/'],
    ['tJQn9rdYV0Q', 'Correa del eje X: enrollado en la polea', 'Step 6 - X axis belt wrapping', MS, 52, 'Ensamblaje', 'Enrollado de la correa X alrededor de la polea del motor.', ['ensamblaje', 'mant-correas'], 'timing-belts-idex/'],
    ['ndlWaHU_Pz0', 'Correa del eje X: cierre', 'Step 6 - X axis belt closing', MS, 15, 'Ensamblaje', 'Cierre y fijación del extremo de la correa X.', ['ensamblaje', 'mant-correas'], 'timing-belts-idex/'],
    ['n99np9Io7nY', 'Correa del eje Y en la configuración IDEX', 'Y belt idex', MS, 134, 'Ensamblaje', 'Instalación de la correa Y de un cabezal en la viga de la configuración IDEX.', ['ensamblaje', 'mant-correas', 'idex'], 'timing-belts-idex/'],
    // ---------- Ensamblaje: eje Y / IDEX ----------
    ['fDkSu_Vm99w', 'Bloque de guía del cabezal primario (IDEX)', 'Idex rail block', MS, 78, 'IDEX', 'Montaje del cabezal primario sobre el bloque de la guía lineal del eje Y en la configuración IDEX. No permita que el bloque se salga del riel.', ['ensamblaje', 'idex', 'mant-guias'], 'y-axis-assembly-idex/'],
    ['txR8g3U5jxo', 'Bloque de guía del cabezal secundario (IDEX)', 'idex rail block 2ndary', MS, 34, 'IDEX', 'Montaje del cabezal secundario (eje U) sobre su bloque de guía.', ['ensamblaje', 'idex', 'mant-guias'], 'y-axis-assembly-idex/'],
    // ---------- Cabezal Griffin ----------
    ['UOIPxPfsLOw', 'Hotend Griffin 1: cartucho calefactor', 'Griffin hotend 1', MS, 55, 'Cabezal y extrusor', 'Paso 1 del hotend Griffin: inserción del cartucho calefactor en el bloque y fijación con dos tornillos M2.5. El cartucho no debe moverse.', ['ensamblaje', 'mant-hotends'], 'griffin-printhead-p-idex/'],
    ['JRXUdmXM9II', 'Hotend Griffin 2: sensor PT1000', 'Griffin hotend 2', MS, 31, 'Cabezal y extrusor', 'Paso 2: inserción del sensor de temperatura PT1000 y apriete suave de su prisionero (no aplicar fuerza sobre el sensor).', ['ensamblaje', 'mant-hotends'], 'griffin-printhead-p-idex/'],
    ['b-Ux3XhzJKM', 'Hotend Griffin 3: boquilla y heatbreak', 'Griffin hotend 3', MS, 80, 'Cabezal y extrusor', 'Paso 3: montaje de la boquilla Volcano y del heatbreak en el bloque, con la llave de 7 mm. Deben quedar las holguras indicadas por Modix.', ['ensamblaje', 'mant-hotends'], 'griffin-printhead-p-idex/'],
    ['zf73A-kNMzU', 'Hotend Griffin 4: separadores y arandelas cerámicas', 'Griffin hotend 4', MS, 45, 'Cabezal y extrusor', 'Paso 4: separadores laterales con arandelas cerámicas; apretar solo con los dedos para no romperlas.', ['ensamblaje', 'mant-hotends'], 'griffin-printhead-p-idex/'],
    ['PihUQl9cdy4', 'Extrusor Griffin, video 1 de 7', 'Griffin extruder 1', MS, 34, 'Cabezal y extrusor', 'Primer video de la sección de ensamblaje del extrusor (según el orden de la página, paso 5: engranaje del motor con el prisionero sobre la cara plana del eje).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    ['MsEGbUEdXCE', 'Extrusor Griffin, video 2 de 7', 'Griffin extruder UG 1', MS, 29, 'Cabezal y extrusor', 'Segundo video del ensamblaje del extrusor (según el orden de la página, paso 6: soporte del hotend).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    ['ow_JhP1BL_8', 'Extrusor Griffin, video 3 de 7', 'Griffin extruder 3', MS, 42, 'Cabezal y extrusor', 'Tercer video del ensamblaje del extrusor (según el orden de la página, paso 7: adaptador inferior del extrusor).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    ['QNbE0xaY7Yc', 'Extrusor Griffin, video 4 de 7', 'Griffin extruder UG 4', MS, 43, 'Cabezal y extrusor', 'Cuarto video del ensamblaje del extrusor (según el orden de la página, paso 8: extrusor sobre el motor y el soporte).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    ['x_UDFC7itm8', 'Extrusor Griffin, video 5 de 7', 'Griffin extruder UG 5', MS, 87, 'Cabezal y extrusor', 'Quinto video (según el orden de la página, paso 9: inserción del hotend en el adaptador y del cable de horquilla del Z-offset automático).', ['ensamblaje', 'mant-extrusores', 'idex'], 'griffin-printhead-p-idex/'],
    ['pZwpyWry5kw', 'Extrusor Griffin, video 6 de 7', 'Griffin extruder UG 7', MS, 110, 'Cabezal y extrusor', 'Sexto video del ensamblaje del extrusor (según el orden de la página, paso 10: ventilador de capa y su adaptador).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    ['OcQDZ1csd3Y', 'Extrusor Griffin, video 7 de 7', 'Griffin extruder UG 6', MS, 83, 'Cabezal y extrusor', 'Último video del ensamblaje del extrusor (según el orden de la página, paso 11: ventilador del disipador).', ['ensamblaje', 'mant-extrusores'], 'griffin-printhead-p-idex/'],
    // ---------- Cama y PEI ----------
    ['1huB3JxKXEg', 'Instalación de la lámina PEI (BIG-Meter)', 'Mp1s7 PEI', MS, 223, 'Cama y PEI', 'Aplicación de la lámina PEI adhesiva sobre las placas de aluminio de la BIG-Meter.', ['cama', 'ensamblaje'], 'meter-pei-sheet-v4/'],
    ['3k9phVgUm1k', 'Aplicación del PEI entre dos personas', '2 Person PEI applying', MS, 22, 'Cama y PEI', 'Técnica de aplicación de la lámina PEI con dos personas para evitar burbujas.', ['cama'], 'meter-pei-sheet-v4/'],
    ['W7NqoHOq3Pw', 'Calentador de la cama (BIG-Meter)', 'Mp1s8 bed heater', MS, 156, 'Cama y PEI', 'Montaje del calentador de la cama en la BIG-Meter. Trabajo eléctrico: solo personal técnico autorizado.', ['cama', 'ensamblaje'], 'bed-heater-assembly-v4-meter/'],
    ['xeUyUVEMAdE', 'Placas de la cama (BIG-Meter)', 'Mp1s9 bed plates', MS, 39, 'Cama y PEI', 'Colocación de las placas de aluminio de la cama sobre su marco.', ['cama', 'ensamblaje'], 'meter-bed-assembly-v4/'],
    // ---------- Cerramiento y electrónica ----------
    ['DW7Y0a1pWyE', 'Paneles decorativos', 'Deco Panel Assembly', MS, 20, 'Ensamblaje', 'Montaje de los paneles decorativos del cerramiento.', ['ensamblaje', 'mant-estructura'], 'decorative-panels-v4-meter/'],
    ['xMroCi-5jQk', 'Apertura de un eslabón de la cadena portacables', 'Step 10 - Drag chain opening', MS, 4, 'Ensamblaje', 'Cómo abrir un eslabón de la cadena portacables para pasar o revisar cables (con el equipo apagado).', ['ensamblaje', 'mant-electronica'], 'electronic-box-assembly-idex/'],
    ['-r6oDPEUSdc', 'Botón de paro de emergencia (V4)', 'stop button V4', MS, 61, 'Seguridad', 'Montaje del botón de paro de emergencia en el panel de la pantalla abatible de la V4.', ['seguridad', 'pantalla', 'ensamblaje'], 'touchscreen-v4-meter/'],
    // ---------- Calibración ----------
    ['x6orQg2ouds', 'Calibración de la sonda BLTouch', 'probe', MS, 40, 'BLTouch', 'Ajuste de la altura del soporte del BLTouch con la plantilla de calibración durante la macro «Probe Calibration».', ['bltouch', 'calibracion'], 'v4-bltouch-probe-calibration/'],
    ['vAHIBeBDXGY', 'Z-offset automático (puck), parte 1', 'auto z offset1', MS, 9, 'Z offset', 'Fragmento de la calibración automática del Z-offset con el puck (cabezal único).', ['calibracion', 'idex'], 'v4-automatic-z-offset-calibration/'],
    ['_Hax09wwa0Y', 'Z-offset automático (puck), parte 2', 'auto z offset2', MS, 7, 'Z offset', 'La cama sube hasta que la boquilla toca el puck y se cierra el circuito eléctrico.', ['calibracion', 'idex'], 'v4-automatic-z-offset-calibration/'],
    ['b2bXwe-c9ec', 'Z-offset automático (puck), parte 3', 'auto z offset3', MS, 16, 'Z offset', 'El BLTouch sondea el puck para calcular el Z-offset.', ['calibracion', 'idex'], 'v4-automatic-z-offset-calibration/'],
    ['E3G-AXtD7oE', 'Calibración manual del Z-offset', 'Zoffset', MS, 38, 'Z offset', 'Calibración manual del Z-offset con papel o galga bajo la boquilla.', ['calibracion'], 'v4-manual-z-offset-calibration/'],
    ['30cQ06O37m0', 'Z-offset automático dual (IDEX)', 'Dual auto Z offset V4', MS, 43, 'IDEX', 'Macro «IDEX Dual Auto-Z»: ambas boquillas tocan el puck y luego el BLTouch lo sondea. Con la cama fría y las boquillas limpias.', ['idex', 'calibracion'], 'dual-automatic-z-offset-calibration-idex/'],
    // ---------- IDEX: materiales de soporte ----------
    ['FlAu04tiadU', 'IDEX: geometrías complejas con soporte soluble', 'Modix IDEX Technology: Complex Geometries with Soluble Support Filament', ML, 93, 'IDEX', 'Presentación de Modix sobre la impresión con soporte soluble en el cabezal secundario.', ['modos-idex', 'materiales'], 'idex_petg_soluble/'],
    ['FlfcSxJIrI4', 'Solución de filamento soluble de Modix', 'Modix Advanced Soluble Filament Solution', ML, 126, 'IDEX', 'Presentación del filamento soluble de Modix y su disolución en agua.', ['modos-idex', 'materiales'], 'idex_petg_soluble/'],
    // ---------- Mantenimiento ----------
    ['MGt8cnVIKW8', 'Cómo destapar una boquilla con «cold pull»', '3D Printing 101: How To Fix a Clogged Nozzle Using a Cold Pull!', '3D Printing Nerd', 760, 'Mantenimiento', 'Video de terceros que Modix enlaza en su guía de atascos. Explica la extracción en frío (cold pull). Aplique las temperaturas del material y del hotend instalados.', ['mant-hotends', 'resolucion'], 'troubleshoot-clog-under-extrusion-2/'],
    // ---------- Presentaciones y operación general ----------
    ['aGBRLB6vkn8', 'Presentación de la BIG-Meter V4', 'Modix BIG-Meter V4 overview', M3, 175, 'Operación general', 'Recorrido general por la BIG-Meter de la generación 4.', ['intro', 'especificaciones'], null],
    ['tL-UI_hIJhU', 'Presentación de la BIG-Meter V4 (distribuidor)', 'Modix BIG-Meter V4 Overview', 'Top 3D Shop', 130, 'Operación general', 'Video de un distribuidor con un recorrido por la BIG-Meter V4.', ['intro'], null],
    ['QiwWEXLTzk4', 'Presentación de la BIG-Meter V4 en español (distribuidor)', 'Modix BIG-Meter V4 (español)', 'Top 3D Shop', 141, 'Operación general', 'Versión en español de la presentación del distribuidor.', ['intro'], null],
    ['kvlsMzNAWvA', 'BIG-Meter en funcionamiento (julio de 2022)', 'BIG Meter July 2022', M3, 41, 'Operación general', 'Fragmento de la BIG-Meter imprimiendo, publicado por Modix en 2022 (época de la generación 4).', ['intro'], null],
    ['J19gkeygw34', 'Ensamblaje de una Modix en tres días', 'Assembly in 3 days', M3, 109, 'Ensamblaje', 'Resumen acelerado del ensamblaje completo de una impresora Modix.', ['ensamblaje'], null],
    ['FSOS7eu8OGQ', 'Cómo se ensambla una Modix', 'How a Modix is assembled', M3, 129, 'Ensamblaje', 'Resumen del proceso de ensamblaje de una impresora Modix.', ['ensamblaje'], null],
    ['-uEB-YGAekU', 'Sistema IDEX de Modix', 'Modix IDEX', M3, 60, 'IDEX', GEN + 'Muestra el principio de los dos cabezales independientes.', ['idex', 'modos-idex'], null],
    ['h2e1hb-3KlQ', 'IDEX con soporte soluble', 'IDEX soluble support', M3, 89, 'IDEX', 'Impresión de piezas con soporte soluble usando el cabezal secundario.', ['modos-idex'], null],
    ['JILVWyzOBjU', 'IDEX como cambiador automático de filamento', 'IDEX filament changer', M3, 57, 'IDEX', 'Uso de los dos cabezales con el mismo material para continuar la impresión cuando se agota un carrete (función descrita en las especificaciones de la generación 4).', ['modos-idex', 'filamento'], null],
    ['hQOsCKa2WhE', 'Secador de filamento (accesorio)', 'Filament dryer', M3, 36, 'Accesorios', GEN + 'Accesorio opcional para secar filamento.', ['materiales'], null],
    ['f6Gksx6Rkrc', 'Cama magnética con PEI (accesorio)', 'Magnetic PEI', M3, 54, 'Accesorios', GEN + 'Accesorio opcional de cama magnética; la V4 de fábrica usa PEI adhesivo.', ['cama'], null],
    ['Qx_5xkBC9IM', 'BIG-Meter: operación general (universidad)', 'Modix Big Meter General Operations', 'SWOSU', 398, 'Operación general', TER + 'Recorrido de operación básica de una BIG-Meter por una universidad.', ['primera-impresion', 'pantalla'], null],
    ['UtQmxm-joH0', 'BIG-Meter: laminado (universidad)', 'Modix Big Meter Slicing', 'SWOSU', 355, 'Laminado', TER + 'Preparación de un modelo en el laminador para la BIG-Meter.', ['laminado'], null],
    ['FvxEbLTQXgs', 'BIG-Meter: Z-offset manual (universidad)', 'Modix Big Meter Manual Z-offset', 'SWOSU', 369, 'Z offset', TER + 'Ajuste manual del Z-offset. El procedimiento oficial de la V4 usa la macro «Z-offset Calibration».', ['calibracion'], null],
    ['lFIaPTnpnHQ', 'BIG-Meter: cambio de boquilla (universidad)', 'Modix Big Meter Nozzle changeout', 'SWOSU', 171, 'Mantenimiento', TER + 'Cambio de boquilla. En la V4 la boquilla se aprieta en caliente (al menos 270 °C, unos 2 N·m, según Modix).', ['mant-hotends'], null],
    ['9Sur36cmxBs', 'BLTouch: funcionamiento (fabricante)', 'BLTouch', 'ANTCLABS', 215, 'BLTouch', 'Video del fabricante del sensor BLTouch sobre su funcionamiento.', ['bltouch', 'mant-sensores'], null],
    ['MdE9qHayHPE', 'BLTouch: autoprueba y liberación de alarma (fabricante)', 'BLTouch self-test and alarm release', 'ANTCLABS', 98, 'BLTouch', 'Autoprueba del BLTouch y liberación del estado de alarma (LED parpadeante), según el fabricante.', ['bltouch', 'mant-sensores', 'resolucion'], null]
  ];
  var LANG = { 'QiwWEXLTzk4': 'es' };
  function dur(s) { var m = Math.floor(s / 60), r = s % 60; return m + ':' + (r < 10 ? '0' : '') + r; }
  V.forEach(function (v) {
    MDX.video({
      id: v[0], t: v[1], orig: v[2], canal: v[3], dur: dur(v[4]), seg: v[4], lang: LANG[v[0]] || 'en', cat: v[5], desc: v[6], caps: v[7],
      oficial: /Modix/.test(v[3]), pag: v[8] ? S + v[8] : null,
      url: 'https://www.youtube.com/watch?v=' + v[0]
    });
  });
  MDX.videoCats = ['Ensamblaje', 'IDEX', 'Calibración', 'BLTouch', 'Z offset', 'Cama y PEI', 'Cabezal y extrusor', 'Mantenimiento', 'Seguridad', 'Laminado', 'Operación general', 'Accesorios'];
})();
