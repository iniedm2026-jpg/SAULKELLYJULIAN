/* Galería de defectos de impresión — Modix BIG-Meter V4 (IDEX, Duet 2 WiFi + Duex 5, cabezales Griffin).
   Fuentes principales: guías de solución de problemas del área de clientes de Modix (layer shift, clog/under extrusion,
   pre-printing checklist, test print, IDEX user guides) y documentación de Duet3D. Lo que no proviene de Modix se
   marca {ACP} (recomendación general propuesta) o {VERIFICAR}.
   Imagen real (`img`) solo cuando existe una fotografía o captura oficial del defecto; en los demás casos se usa la
   ilustración educativa (`ilus`). `figs` reúne imágenes oficiales relacionadas con la comprobación (no del defecto).
   Campos: ver _herramientas/FORMATO_DATOS.md (MDX.defecto). */
(function () {
  'use strict';
  var F = {
    shift: { t: 'Troubleshoot: Layer Shift (Modix)', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/' },
    clog: { t: 'Troubleshoot: Clog/Under Extrusion (Modix)', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    pre: { t: 'V4 – Pre-printing checklist (Modix)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    test: { t: 'V4 – Test Print & Bed Compensation Test (Modix)', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/' },
    pla: { t: 'PETG + PLA As Support Material (Modix)', u: 'https://www.support.modix3d.com/petg-pla-support/' },
    sol: { t: 'PETG + Water-Soluble Support (Modix)', u: 'https://www.support.modix3d.com/idex_petg_soluble/' },
    gen: { t: 'General Troubleshooting (Modix)', u: 'https://www.support.modix3d.com/general-troubleshooting/' },
    slicer: { t: 'V4 – Slicer setup (Modix)', u: 'https://www.support.modix3d.com/v4-slicer-setup/' },
    xy: { t: 'IDEX – XY Calibration (Modix)', u: 'https://www.support.modix3d.com/idex-xy-calibration/' },
    specs: { t: 'Tech Specs Generation 4 (Modix, copia archivada 03-10-2023)', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/' },
    m290: { t: 'M290: Baby stepping (Duet3D)', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m290-baby-stepping' }
  };

  MDX.defecto({
    id: 'warping', t: 'Deformación por contracción (warping)', en: 'Warping',
    ilus: 'c-warping',
    desc: 'Las esquinas o los extremos de la pieza se levantan y se separan de la cama porque el material se contrae al enfriarse. En la BIG-Meter V4 el riesgo aumenta con piezas largas, materiales técnicos (ABS, ASA, nailon) y corrientes de aire.',
    sint: ['Esquinas despegadas o base curvada.', 'La primera capa se separa durante la impresión.', 'Grietas cerca de la base en piezas altas.', 'La boquilla roza los bordes levantados.'],
    causas: ['Superficie PEI con grasa: las manos reducen mucho la adhesión {MODIX}.', 'Cama sin calentar lo suficiente o sin tiempo de estabilización {MODIX}.', 'Material de alta contracción impreso con puertas o tapa abiertas.', 'Primera capa demasiado alta {MODIX}.', 'Ventilador de capa encendido desde la primera capa {MODIX}.', 'Esquinas vivas en piezas largas {ACP}.'],
    comprobar: ['Comparar en DWC la temperatura real de la cama con la objetivo.', 'Revisar la primera capa con los ejemplos «Too low / Too high / OK / Perfect» del capítulo 18.', 'Confirmar en la vista previa que el ventilador de capa se activa a partir de la segunda capa.', 'Verificar si hubo corrientes de aire (aire acondicionado, puertas abiertas).'],
    sol1: ['Limpiar el PEI con toalla de papel y alcohol isopropílico de 90 % o más, con la cama a temperatura ambiente {MODIX}.', 'Precalentar la cama y dejar que la temperatura se estabilice antes de iniciar {MODIX}.', 'Agregar borde (brim) en el laminador {MODIX}.', 'Con ABS o ASA, mantener cerradas las puertas y la tapa durante la impresión {ACP}.'],
    sol2: ['Si persiste, raspar ligeramente el PEI con una almohadilla Scotch-Brite 3M 7445 (grano 1200–1500) o lana de acero 000/0000, sin lija, y volver a limpiar con IPA {MODIX}.', 'Con PETG sobre PEI liso, aplicar pegamento en barra o Magigoo para evitar que se adhiera de forma permanente {MODIX}.', 'Redondear esquinas en el diseño o reorientar la pieza {ACP}.', 'En impresiones IDEX con soporte de PLA, asegurar zonas donde el PETG toque directamente la cama {MODIX}.'],
    prev: ['No tocar la superficie de impresión con los dedos.', 'No usar acetona sobre el PEI: lo degrada y lo vuelve quebradizo {MODIX}.', 'Usar la lista «Antes de imprimir».', 'Mantener el filamento seco.'],
    aut: 'OPERADOR',
    rel: ['#/cap/cama', '#/cap/primera-impresion/primera-capa', '#/cap/materiales', '#/guia/limpiar-cama', '#/defectos?d=gran-formato'],
    videos: [],
    fuente: [F.pre, F.pla]
  });

  MDX.defecto({
    id: 'stringing', t: 'Hilos entre partes de la pieza (stringing)', en: 'Stringing / oozing',
    ilus: 'c-stringing',
    desc: 'Quedan hilos finos de plástico entre zonas separadas de la pieza porque la boquilla gotea durante los desplazamientos.',
    sint: ['Telarañas entre columnas o detalles.', 'Pequeñas gotas en la superficie al inicio de una línea.', 'Más hilos al imprimir PETG.'],
    causas: ['Filamento húmedo.', 'Temperatura de impresión alta para el material.', 'Retracción desactivada, insuficiente o demasiado lenta.', 'Desplazamientos largos sobre zonas abiertas.'],
    comprobar: ['Secar una muestra del filamento y repetir una pieza pequeña.', 'Revisar en el perfil la retracción configurada: Modix usa 0,4 mm para la mayoría de los materiales con el cabezal Griffin y boquilla de 0,4/0,6 mm, y 1,2 mm para PETG en su perfil IDEX {MODIX}.', 'Comprobar la temperatura frente a la recomendada por el fabricante del filamento.'],
    sol1: ['Secar el filamento.', 'Bajar la temperatura en pasos de 5 °C sin salir del rango del fabricante {ACP}.', 'Usar el perfil oficial de Modix sin modificar la retracción.'],
    sol2: ['Ajustar la retracción en pasos pequeños (0,1–0,2 mm) y probar {ACP}.', 'Velocidad de retracción de 40 mm/s; si el engranaje muerde el filamento, bajar a 20 mm/s {MODIX}.', 'En IDEX, aplicar temperatura de espera a la boquilla estacionada (por ejemplo `G10 P0 R150 S240` en el G-code del filamento) para evitar que gotee {MODIX}.'],
    prev: ['Almacenar el filamento sellado con desecante.', 'No modificar la retracción sin registrar el cambio.'],
    aut: 'OPERADOR',
    rel: ['#/cap/laminado/temperaturas-retraccion', '#/cap/materiales', '#/defectos?d=humedad'],
    videos: [],
    fuente: [F.pla]
  });

  MDX.defecto({
    id: 'subextrusion', t: 'Subextrusión', en: 'Under-extrusion',
    ilus: 'c-subextrusion',
    desc: 'La boquilla entrega menos plástico del necesario: líneas delgadas, huecos entre líneas y capas incompletas. Puede ser el inicio de un atasco.',
    sint: ['Líneas delgadas o interrumpidas.', 'Huecos en las capas superiores.', 'Paredes porosas o débiles.', 'Chasquidos del extrusor o filamento mordido.', 'Pausa iniciada por el detector de atascos del cabezal {VERIFICAR}.'],
    causas: ['Temperatura baja para el material o el diámetro de boquilla {MODIX}.', 'Diámetro de boquilla o de filamento mal configurado en el laminador; Cura puede traer 2,85 mm por defecto y la Modix usa 1,75 mm {MODIX}.', 'Primera capa demasiado baja {MODIX}.', 'Tubo PTFE con curvas cerradas {MODIX}.', 'PLA dentro del cerramiento cerrado: el calor lo ablanda antes de la boquilla {MODIX}.', 'Velocidad excesiva con boquillas grandes: con 0,8 mm, como máximo 50 mm/s {MODIX}.', 'Nudos, humedad o polvo en el filamento {MODIX}.', 'Prisionero del engranaje flojo, filamento descentrado o tensión del extrusor incorrecta {MODIX}.', 'Boquilla o heat-break doblados por un golpe, apriete en caliente deficiente o interior carbonizado {MODIX}.'],
    comprobar: ['Confirmar el diámetro de boquilla instalado (puntos de la boquilla Volcano) y el configurado en el laminador.', 'Extruir manualmente 100 mm a 5 mm/s con el cabezal seleccionado y observar si sale de forma continua {MODIX}.', 'Revisar el engranaje de tracción por restos de filamento.', 'Revisar el recorrido del PTFE.'],
    sol1: ['Subir unos 5 °C la temperatura y observar {MODIX}.', 'Con boquillas mayores, subir unos 10 °C por cada 0,2 mm adicionales de diámetro {MODIX}.', 'Corregir el diámetro de filamento (1,75 mm) y de boquilla en el laminador.', 'Con PLA, imprimir con la tapa superior abierta {MODIX}.', 'Reducir la velocidad con boquillas de 0,6–0,8 mm.'],
    sol2: ['Limpiar el engranaje con cepillo de latón {MODIX}.', 'Reencaminar el PTFE y verificar que entre hasta el fondo del extrusor {MODIX}.', 'Si sigue, tratarlo como atasco: ver «Atascos».'],
    prev: ['Secar el filamento.', 'Usar los perfiles oficiales y verificar el diámetro de boquilla.', 'Evitar mantener el hotend caliente con plástico dentro sin imprimir {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/diagnostico/no-sale-filamento', '#/guia/diagnosticar-extrusion', '#/cap/mant-extrusores', '#/cap/mant-hotends', '#/defectos?d=atascos'],
    videos: [],
    fuente: [F.clog, F.pre]
  });

  MDX.defecto({
    id: 'sobreextrusion', t: 'Sobreextrusión', en: 'Over-extrusion',
    ilus: 'c-sobreextrusion',
    desc: 'Sale más material del necesario: paredes abultadas, rebabas, gotas y medidas mayores a las del diseño.',
    sint: ['Superficie con gotas o rebabas.', 'Capas superiores con crestas.', 'Medidas exteriores mayores a las del diseño.', 'La boquilla arrastra material sobrante.'],
    causas: ['Multiplicador de flujo o extrusión alto en el perfil.', 'Diámetro de filamento declarado menor al real.', 'Primera capa demasiado cercana: aplasta y ensancha {MODIX}.', 'Calibración de pasos del extrusor modificada {VERIFICAR}.'],
    comprobar: ['Medir el filamento con calibrador en varios puntos.', 'Imprimir el cubo de prueba de 30 × 30 mm de Modix y medir {MODIX}.', 'Revisar el flujo (extrusion multiplier) del perfil activo.'],
    sol1: ['Restaurar el perfil oficial de Modix.', 'Reducir el flujo en pasos de 2–5 % y volver a medir {ACP}.'],
    sol2: ['Calibración de extrusión y de flujo (capítulo 12). Los pasos por milímetro del extrusor se cambian solo en la configuración y por un técnico autorizado {TEC}.'],
    prev: ['Registrar en la bitácora cualquier cambio de perfil.'],
    aut: 'MIXTO',
    rel: ['#/cap/calibracion', '#/defectos?d=dimensional', '#/defectos?d=elephant-foot'],
    videos: [],
    fuente: [F.test, F.pre]
  });

  MDX.defecto({
    id: 'primera-capa', t: 'Primera capa defectuosa', en: 'Bad first layer',
    ilus: 'c-primera-capa',
    img: 'C69', imgPie: 'Ejemplos de Modix de la prueba de compensación: boquilla demasiado baja (Too Low), demasiado alta (Too High), aceptable (OK) y perfecta (Perfect).',
    desc: 'La primera capa determina la adhesión y la exactitud de toda la pieza. En una cama de gran formato, una zona mal compensada basta para que la impresión falle.',
    sint: ['Demasiado baja: crestas en la superficie, ondulaciones o material raspado por la boquilla; la base sale más ancha (pata de elefante) {MODIX}.', 'Demasiado alta: líneas separadas, paredes que no se unen con el relleno y poca adhesión {MODIX}.', 'Correcta: superficie plana, sin crestas, y el perímetro unido al interior {MODIX}.', 'Defecto solo en ciertas zonas de la cama.'],
    causas: ['Z offset (distancia boquilla–sonda) incorrecto.', 'Compensación de la cama desactualizada o hecha a otra temperatura.', 'Unión desnivelada entre las tres placas de la cama de la BIG-Meter.', 'Superficie sucia.', 'BLTouch dañado o con lecturas inconsistentes.'],
    comprobar: ['Imprimir la prueba de validación de malla de Modix para la METER: las líneas deben quedar lo bastante planas para adherirse y lo bastante altas para despegarse con facilidad {MODIX}.', 'Ver el mapa de alturas en DWC (Height Map).', 'Observar la primera capa de lado mientras se imprime.'],
    sol1: ['Corregir durante la primera capa con babystepping: la pantalla mueve 0,02 mm por pulsación y DWC 0,05 mm; Modix aconseja usar la pantalla {MODIX}.', 'Limpiar la cama con IPA {MODIX}.'],
    sol2: ['Repetir Z offset, Bed Tilt y compensación de la cama (Bed Leveling) en ese orden.', 'Revisar las uniones entre placas.'],
    prev: ['Presenciar siempre la referencia de ejes y la primera capa {MODIX}.', 'El babystepping no se conserva al reiniciar el equipo: si se usó, corregir de forma permanente el Z offset {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/cap/primera-impresion/primera-capa', '#/guia/z-offset', '#/guia/bed-tilt', '#/guia/bed-leveling', '#/cap/cama', '#/diagnostico/cama-no-nivela'],
    videos: ['E3G-AXtD7oE', 'FvxEbLTQXgs'],
    figs: [['C101', 'Boquilla demasiado baja: crestas en la superficie (Modix).'], ['C102', 'Boquilla demasiado alta: las líneas no se unen (Modix).'], ['C103', 'Altura correcta: superficie plana y perímetro unido (Modix).']],
    fuente: [F.test, F.pre, F.m290]
  });

  MDX.defecto({
    id: 'separacion-capas', t: 'Separación entre capas (delaminación)', en: 'Layer separation / delamination',
    ilus: 'c-separacion-capas',
    desc: 'Las capas no se fusionan bien y la pieza se abre horizontalmente durante la impresión o al aplicarle carga.',
    sint: ['Grieta horizontal a lo largo de una capa.', 'La pieza se parte con poca fuerza entre capas.', 'En IDEX: el PLA de soporte se separa del PETG.'],
    causas: ['Temperatura de boquilla baja.', 'Ventilador de capa excesivo para el material (ABS y ASA se imprimen normalmente sin ventilador) {MODIX}.', 'Cerramiento abierto o corrientes de aire con materiales técnicos.', 'Subextrusión o filamento húmedo.', 'Altura de capa excesiva para el diámetro de boquilla {ACP}.', 'En IDEX: diferencia grande de temperatura entre materiales {MODIX}.'],
    comprobar: ['Revisar temperatura y ventilador en el perfil del filamento.', 'Comprobar si coincide con un cambio de herramienta o de velocidad.'],
    sol1: ['Subir 5 °C la temperatura de la boquilla {MODIX}.', 'Reducir o apagar el ventilador de capa según el material.', 'Cerrar puertas y tapa con ABS o ASA {ACP}.'],
    sol2: ['Con PETG y soporte de PLA, subir la temperatura del PLA para acercarla a la del PETG {MODIX}.', 'Reducir la altura de capa (no mayor al 75 % del diámetro de boquilla) {ACP}.'],
    prev: ['Secar el filamento.', 'Usar el perfil de material correcto.'],
    aut: 'OPERADOR',
    rel: ['#/cap/laminado/temperaturas-retraccion', '#/cap/materiales', '#/defectos?d=debiles'],
    videos: [],
    fuente: [F.pla, F.clog]
  });

  MDX.defecto({
    id: 'desplazamiento', t: 'Desplazamiento de capas (layer shift)', en: 'Layer shift',
    ilus: 'c-desplazamiento',
    desc: 'A partir de cierta altura, la pieza continúa corrida en X o en Y. Indica que un motor perdió pasos o que una polea o correa deslizó.',
    sint: ['Escalón horizontal en la pieza.', 'Ruido de golpe o salto del cabezal.', 'Mensaje «Warning: high temperature on driver…» en la consola {MODIX}.'],
    causas: ['Controladores de X (driver 0) o Y (driver 1) sobrecalentados: ventilador de la caja electrónica detenido, mal ubicado o tapado por cables {MODIX}.', 'Correas demasiado tensas o con tensión distinta entre las dos correas de X {MODIX}.', 'Prisionero de polea flojo o no apoyado en la cara plana del eje del motor {MODIX}.', 'Velocidad mayor a 100 mm/s o aceleración impuesta por el laminador {MODIX}.', 'Ducto del ventilador de capa que choca con la pieza; modelo antiguo de base plana {MODIX}.', 'Tubo PTFE corto o enganchado {MODIX}.', 'STL de baja calidad (círculos facetados que provocan cambios bruscos) {MODIX}.', 'Guías sucias, sin lubricar, con tornillos que sobresalen o carro dañado {MODIX}.'],
    comprobar: ['Leer la consola de DWC o de la pantalla en busca de avisos de temperatura de drivers {MODIX}.', 'Con el equipo apagado, mover despacio el cabezal en X y en Y y notar cambios de fricción {MODIX}.', 'Verificar el apriete de prisioneros de poleas y la tensión de correas.', 'Revisar en el laminador que la aceleración máxima esté en cero / «Ignore» {MODIX}.'],
    sol1: ['Reducir la velocidad (impresión y desplazamiento hasta 100 mm/s) {MODIX}.', 'Activar Z-hop de 1 mm con boquillas mayores a 0,4 mm {MODIX}.', 'Exportar el STL en alta calidad {MODIX}.', 'Verificar que el PTFE permita todo el recorrido {MODIX}.'],
    sol2: ['Ajustar la tensión de correas según la guía de Modix (X: flecha de 30–45 mm con 500 g; ambas X iguales) {MODIX}.', 'Apretar los dos prisioneros de la polea; uno sobre la cara plana. Se puede usar fijador azul {MODIX}.', 'Limpiar y lubricar las guías con el aceite suministrado {MODIX}.', 'Revisión de ventilación y cableado de la caja electrónica: solo técnico autorizado, con el equipo apagado y desconectado {TEC}.'],
    prev: ['Mantenimiento trimestral de correas, poleas y guías.', 'No sobrescribir aceleraciones desde el laminador.'],
    aut: 'MIXTO',
    rel: ['#/diagnostico/capas-desplazadas', '#/cap/mant-correas', '#/cap/mant-guias', '#/cap/mant-electronica', '#/guia/revisar-correas'],
    videos: [],
    figs: [['C144', 'Prisionero de la polea apoyado en la cara plana del eje del motor (Modix).'], ['C140', 'Tornillo de guía al ras (correcto) y sobresaliente (incorrecto) (Modix).'], ['C142', 'Ducto del ventilador de capa sobre la punta de la boquilla sin tocar la pieza (Modix).'], ['C141', 'STL exportado en alta y en baja calidad (Modix).']],
    fuente: [F.shift]
  });

  MDX.defecto({
    id: 'z-banding', t: 'Bandas en el eje Z (Z-banding)', en: 'Z-banding / Z wobble',
    ilus: 'c-z-banding',
    desc: 'Aparecen bandas u ondas horizontales repetidas a intervalos regulares en la superficie lateral. En la BIG-Meter suelen relacionarse con el sistema Z: cuatro husillos de bolas, poleas, correa y rodamientos.',
    sint: ['Bandas a distancia constante en altura.', 'Movimiento irregular o ruido al subir o bajar la cama.'],
    causas: ['Husillos de bolas sucios o sin lubricar.', 'Prisioneros flojos en poleas de motores, poleas de husillos o rodamientos {MODIX}.', 'Rodamiento inferior (pillow block) desalineado que flexiona el husillo {MODIX}.', 'Tensiones en soportes del eje Z o de la cama {MODIX}.', 'Oscilación periódica de la temperatura de la cama {VERIFICAR}.'],
    comprobar: ['Medir la distancia entre bandas y compararla con el paso de los husillos (4 mm según especificación Gen4).', 'Con el equipo apagado, revisar prisioneros y alineación de los rodamientos {TEC}.', 'Observar en DWC si la temperatura de la cama oscila.'],
    sol1: ['Limpiar y lubricar los husillos según el capítulo 25.'],
    sol2: ['Apretar prisioneros y corregir la alineación del rodamiento inferior {TEC}.', 'Verificar que la tuerca de bolas se mueva con suavidad; Modix advierte no retirar las tuercas de los husillos {TEC}.'],
    prev: ['Plan de lubricación de husillos y control del polvo y la humedad.'],
    aut: 'MIXTO',
    rel: ['#/cap/mant-husillos', '#/guia/lubricar-husillos', '#/diagnostico/vibraciones'],
    videos: [],
    fuente: [F.gen, F.specs]
  });

  MDX.defecto({
    id: 'ghosting', t: 'Ecos o rizado (ghosting / ringing)', en: 'Ghosting / ringing',
    ilus: 'c-ghosting',
    desc: 'Después de esquinas, letras o agujeros aparecen repeticiones decrecientes del relieve. Son vibraciones del cabezal o del pórtico tras un cambio brusco de dirección.',
    sint: ['Marcas onduladas a la derecha o izquierda de cada esquina.', 'Más visibles en paredes exteriores rápidas.'],
    causas: ['Velocidad alta en perímetros exteriores {MODIX}.', 'Aceleración modificada desde el laminador {MODIX}.', 'Correas flojas o tornillería floja.', 'Equipo sin apoyo firme o ruedas sin nivelar {ACP}.'],
    comprobar: ['Revisar la velocidad del perímetro exterior en la vista previa.', 'Comprobar tensión de correas y apriete de tornillería.'],
    sol1: ['Reducir la velocidad del perímetro exterior: Modix indica imprimirlo despacio para buena calidad superficial {MODIX}.', 'Usar los límites de máquina del firmware (no anularlos en el laminador) {MODIX}.'],
    sol2: ['Tensar correas y revisar poleas (capítulo 26).', 'Nivelar y bloquear el apoyo del equipo (capítulo 29).'],
    prev: ['Mantenimiento de correas y estructura.'],
    aut: 'MIXTO',
    rel: ['#/defectos?d=vibraciones', '#/cap/mant-correas', '#/cap/mant-estructura'],
    videos: [],
    fuente: [F.pla, F.shift]
  });

  MDX.defecto({
    id: 'elephant-foot', t: 'Pata de elefante', en: 'Elephant foot',
    ilus: 'c-elephant-foot',
    desc: 'Las primeras capas sobresalen del contorno de la pieza. Modix lo describe como señal de boquilla demasiado cercana a la cama.',
    sint: ['Base más ancha que el resto de la pieza.', 'Encajes que no entran en la base.'],
    causas: ['Boquilla demasiado baja en la primera capa {MODIX}.', 'Cama muy caliente para el material {ACP}.', 'Sobreextrusión en las primeras capas.'],
    comprobar: ['Medir la base y la parte superior con calibrador.', 'Revisar los signos de boquilla baja en la primera capa {MODIX}.'],
    sol1: ['Subir la boquilla con babystepping durante la primera capa {MODIX}.', 'Usar la opción de compensación de pata de elefante del laminador {MODIX}.'],
    sol2: ['Repetir el Z offset.', 'Reducir la temperatura de la cama dentro del rango del fabricante {ACP}.'],
    prev: ['Validar la primera capa en cada cambio de material.'],
    aut: 'OPERADOR',
    rel: ['#/defectos?d=primera-capa', '#/guia/z-offset'],
    videos: [],
    fuente: [F.pre]
  });

  MDX.defecto({
    id: 'grietas', t: 'Grietas en paredes', en: 'Cracking',
    ilus: 'c-grietas',
    desc: 'Aparecen grietas verticales u oblicuas, sobre todo en piezas altas de ABS o ASA, por contracción y enfriamiento desigual.',
    sint: ['Grietas que crecen durante la impresión.', 'Ruido de chasquido al enfriarse la pieza.'],
    causas: ['Corrientes de aire o cerramiento abierto.', 'Ventilador de capa alto para el material.', 'Temperatura de boquilla baja.', 'Paredes delgadas en piezas grandes.'],
    comprobar: ['Revisar si el cerramiento estuvo cerrado.', 'Revisar el ventilador del perfil de material.'],
    sol1: ['Cerrar puertas y tapa con ABS o ASA {ACP}.', 'Imprimir ABS sin ventilador de capa; usar un valor bajo (por ejemplo 15 %) solo en puentes si hace falta {MODIX}.'],
    sol2: ['Subir 5 °C la temperatura y aumentar perímetros {ACP}.', 'Evitar retirar la pieza hasta que la cama esté fría.'],
    prev: ['Para materiales distintos de PLA, Modix recomienda filtro de aire (accesorio MAAF) {OPC}.'],
    aut: 'OPERADOR',
    rel: ['#/cap/materiales', '#/defectos?d=warping', '#/cap/monitoreo/seguridad'],
    videos: [],
    fuente: [F.pla, F.specs]
  });

  MDX.defecto({
    id: 'burbujas', t: 'Burbujas y poros', en: 'Bubbles / blisters',
    ilus: 'c-burbujas',
    desc: 'La superficie presenta poros, cráteres o burbujas. Normalmente es vapor de agua del filamento húmedo o material degradado por exceso de temperatura.',
    sint: ['Chasquidos o pequeños estallidos al extruir.', 'Vapor visible en la boquilla.', 'Superficie con cráteres.'],
    causas: ['Filamento húmedo {MODIX}.', 'Temperatura demasiado alta o material detenido mucho tiempo en la boquilla caliente {MODIX}.'],
    comprobar: ['Escuchar la extrusión manual: los chasquidos indican humedad.', 'Repetir con filamento seco.'],
    sol1: ['Secar el filamento en secadora o horno según el fabricante {MODIX}.'],
    sol2: ['Bajar la temperatura dentro del rango del fabricante.', 'Purgar el material degradado antes de imprimir.'],
    prev: ['En el clima húmedo de Panamá, guardar los carretes sellados con desecante y secar antes de impresiones largas {ACP}.'],
    aut: 'OPERADOR',
    rel: ['#/defectos?d=humedad', '#/cap/materiales'],
    videos: ['hQOsCKa2WhE'],
    fuente: [F.clog, F.sol]
  });

  MDX.defecto({
    id: 'rugosas', t: 'Superficies rugosas o irregulares', en: 'Rough surface',
    ilus: 'c-rugosas',
    img: 'C139', imgPie: 'Ejemplo de Modix: la misma pieza laminada con Cura 4.1 (izquierda) y con Cura 5.3 (derecha); la segunda muestra irregularidades.',
    desc: 'La superficie sale áspera, opaca o con marcas. Puede venir del material, de la temperatura, de la velocidad o del archivo y del laminador.',
    sint: ['Textura áspera o con relieve irregular.', 'Zonas opacas y otras brillantes.', 'Marcas en curvas.'],
    causas: ['Filamento húmedo.', 'Temperatura o velocidad inadecuadas para el perímetro exterior.', 'STL de baja calidad con facetas visibles {MODIX}.', 'Problemas de una versión del laminador: Modix reportó resultados deficientes con Cura 5.3 en algunos usuarios {MODIX}.', 'Boquilla desgastada por materiales abrasivos.'],
    comprobar: ['Comparar con una pieza laminada con el perfil oficial.', 'Revisar el archivo en la vista previa.', 'Inspeccionar la boquilla.'],
    sol1: ['Secar el filamento.', 'Imprimir despacio el perímetro exterior {MODIX}.', 'Exportar el STL en alta calidad {MODIX}.'],
    sol2: ['Con Cura 5.3, Modix sugiere probar el tipo de G-code «Marlin» en los ajustes de la máquina; validar primero con una pieza pequeña {MODIX} {VERIFICAR}.', 'Cambiar la boquilla si está desgastada (capítulo 23).'],
    prev: ['Usar boquilla templada con materiales abrasivos.'],
    aut: 'OPERADOR',
    rel: ['#/cap/laminador/cura', '#/cap/laminado/importar', '#/cap/mant-hotends'],
    videos: [],
    figs: [['C141', 'Archivo STL de alta calidad (superficie lisa) y de baja calidad (triángulos visibles) (Modix).']],
    fuente: [F.slicer, F.shift]
  });

  MDX.defecto({
    id: 'spaghetti', t: 'Spaghetti (extrusión en el aire)', en: 'Spaghetti',
    ilus: 'c-spaghetti',
    desc: 'La pieza se despegó, se desplazó o perdió soporte y la boquilla sigue extruyendo filamento en el aire, que forma una maraña.',
    sint: ['Maraña de filamento sobre la cama o alrededor del cabezal.', 'Pieza movida o caída.'],
    causas: ['Falta de adhesión o warping.', 'Golpe del cabezal contra la pieza.', 'Soportes fallidos.', 'Desplazamiento de capas.'],
    comprobar: ['Identificar en qué altura comenzó.', 'Revisar si hubo colisiones o ruidos previos.'],
    sol1: ['Cancelar la impresión desde la pantalla o DWC.', 'Esperar a que boquillas y cama se enfríen antes de retirar el material; usar guantes térmicos si se interviene en caliente.', 'No tirar del filamento enredado en el cabezal caliente.'],
    sol2: ['Tras una falla, revisar si el BLTouch se dañó, si el cabezal se mueve libremente y si el equipo hace la referencia de X, Y y Z por separado {MODIX}.', 'Si hay plástico envolviendo el bloque calefactor, limpieza por técnico autorizado {TEC}.'],
    prev: ['Supervisar la primera capa y revisar periódicamente la impresión.', 'Usar borde o soportes cuando corresponda.'],
    aut: 'MIXTO',
    rel: ['#/cap/monitoreo/cancelar', '#/defectos?d=warping', '#/defectos?d=colision'],
    videos: [],
    fuente: [F.pre]
  });

  MDX.defecto({
    id: 'soportes', t: 'Soportes defectuosos', en: 'Support failures',
    ilus: 'c-soportes',
    desc: 'Los soportes no se generan donde hacen falta, se caen, no sostienen el voladizo o son muy difíciles de retirar.',
    sint: ['Voladizos caídos o con hilos colgando.', 'Soportes despegados de la cama.', 'Superficie inferior áspera o soportes fundidos con la pieza.'],
    causas: ['Soportes no activados en el laminador; Modix muestra un caso detectado en la vista previa {MODIX}.', 'Distancia de contacto, densidad o capas de interfaz inadecuadas.', 'En IDEX: falta de torre de purga o materiales que no se adhieren entre sí {MODIX}.'],
    comprobar: ['Revisar la vista previa: soportes en todas las zonas necesarias y extrusor asignado correcto {MODIX}.'],
    sol1: ['Activar «Generate support» y soportes automáticos {MODIX}.', 'Distancia de contacto Z de 0–0,1 mm para superficie inferior lisa con otro material; separación XY de 1–2 mm {MODIX}.', '3 capas de interfaz con patrón rectilíneo y espaciado 0 {MODIX}.'],
    sol2: ['En IDEX, imprimir el soporte con T0 y solo la interfaz con T1 para reducir material de soporte {MODIX}.', 'Usar torre de purga (wipe tower) y su escudo (wipe shield) {MODIX}.', 'Agregar columnas de refuerzo en piezas apoyadas casi solo sobre soporte {MODIX}.'],
    prev: ['Revisar siempre la vista previa antes de exportar.'],
    aut: 'OPERADOR',
    rel: ['#/cap/laminado/soportes', '#/cap/modos-idex', '#/cap/laminado/vista-previa'],
    videos: ['h2e1hb-3KlQ'],
    figs: [['C112', 'Vista previa sin soportes en un modelo que los necesita (Modix).'], ['C113', 'El mismo modelo con soportes y costura Z hacia atrás (Modix).']],
    fuente: [F.pre, F.pla, F.sol]
  });

  MDX.defecto({
    id: 'atascos', t: 'Atascos (boquilla obstruida)', en: 'Clogged nozzle',
    ilus: 'c-atascos',
    img: 'C147', imgPie: 'Boquilla con material obstruyendo el orificio (imagen de la guía de atascos de Modix).',
    desc: 'El filamento deja de salir total o parcialmente. El cabezal Griffin tiene detector de atascos que vigila el avance del filamento {MODIX}.',
    sint: ['No sale filamento o sale de forma intermitente.', 'Chasquidos del extrusor, filamento mordido.', 'Pausa por el detector de atascos {VERIFICAR}.', 'Plástico saliendo por encima del bloque calefactor {MODIX}.'],
    causas: ['Calor que sube por el heat-break (heat creep): PLA en cerramiento cerrado o ventilador del disipador detenido {MODIX}.', 'Hotend caliente mucho tiempo sin imprimir: el material se carboniza {MODIX}.', 'Cambios frecuentes de material con temperaturas distintas {MODIX}.', 'Polvo o partículas en el filamento {MODIX}.', 'Apriete en caliente de la boquilla incompleto {MODIX}.', 'Boquilla o heat-break doblados por un golpe {MODIX}.'],
    comprobar: ['Verificar que el ventilador del disipador gire (se enciende por encima de unos 45 °C) {MODIX}.', 'Ver si sale plástico por la parte superior del bloque {MODIX}.', 'Probar extrusión manual del cabezal seleccionado.'],
    sol1: ['Calentar por encima de la temperatura de impresión (la del material de mayor temperatura usado) y empujar PLA a mano hasta que salga continuo {MODIX}.', 'Extracción en frío (cold pull): introducir filamento, dejar enfriar y retirarlo de un tirón {MODIX}.'],
    sol2: ['Desarmar el hotend, fundir el plástico con pistola de aire caliente o reemplazar la pieza, y repetir el apriete en caliente {MODIX} {TEC}.'],
    prev: ['No dejar el hotend caliente con material sin imprimir.', 'Abrir la tapa con PLA {MODIX}.', 'Filtro de polvo (un trozo de espuma) en el filamento antes del extrusor {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/diagnostico/no-sale-filamento', '#/guia/limpiar-boquillas', '#/guia/cambiar-boquilla', '#/guia/diagnosticar-extrusion', '#/cap/mant-hotends'],
    videos: ['MGt8cnVIKW8'],
    figs: [['C109', 'Ventilador del disipador girando (Modix).'], ['C108', 'Engranaje de tracción del extrusor: revisar si tiene filamento entre los dientes (Modix).']],
    fuente: [F.clog, F.pre]
  });

  MDX.defecto({
    id: 'debiles', t: 'Impresiones débiles', en: 'Weak parts',
    ilus: 'c-debiles',
    desc: 'La pieza se rompe con poca carga, normalmente entre capas o por paredes y relleno insuficientes.',
    sint: ['Rotura limpia entre capas.', 'Paredes que ceden al apretar.', 'Superficie superior hundida.'],
    causas: ['Pocas paredes o pocas capas superiores e inferiores {MODIX}.', 'Densidad de relleno baja {MODIX}.', 'Mala fusión entre capas (temperatura baja, ventilador alto, humedad).', 'Capas orientadas perpendiculares a la carga {ACP}.'],
    comprobar: ['Revisar perímetros, capas sólidas y relleno en el perfil.', 'Analizar la superficie de rotura.'],
    sol1: ['Más paredes y más capas superiores e inferiores mejoran la resistencia {MODIX}.', 'Aumentar el porcentaje de relleno {MODIX}.'],
    sol2: ['Reorientar la pieza para que las capas no trabajen a tracción {ACP}.', 'Corregir temperatura y ventilación del material.'],
    prev: ['Definir con el solicitante el uso de la pieza antes de laminar {ACP}.'],
    aut: 'OPERADOR',
    rel: ['#/cap/laminado/paredes-relleno', '#/defectos?d=separacion-capas'],
    videos: [],
    fuente: [F.pla]
  });

  MDX.defecto({
    id: 'humedad', t: 'Defectos por humedad del filamento', en: 'Wet filament',
    ilus: 'c-humedad',
    desc: 'Todo filamento absorbe humedad. Un filamento húmedo se quiebra con facilidad, produce burbujas e hilos y aumenta los atascos {MODIX}. En Panamá la humedad ambiente es alta casi todo el año {ACP}.',
    sint: ['Chasquidos y vapor al extruir.', 'Hilos y superficie opaca o porosa.', 'Filamento quebradizo en el carrete.', 'Atascos frecuentes.'],
    causas: ['Carretes guardados abiertos.', 'Materiales higroscópicos (nailon, PVA, solubles) sin secar antes de imprimir {MODIX}.', 'Impresiones de varios días con el carrete expuesto.'],
    comprobar: ['Doblar el filamento: si se quiebra con facilidad, puede estar húmedo.', 'Comparar con una muestra recién secada.'],
    sol1: ['Secar en horno o secadora dedicada {MODIX}.', 'Material soluble de Modix: 4–5 horas a 40 °C o en secador activo con sílice {MODIX}.'],
    sol2: ['Durante la impresión, mantener los solubles en una cámara sellada {MODIX}.', 'Secadora de filamento (accesorio Modix) {OPC}.'],
    prev: ['Guardar los carretes en bolsa o caja sellada al vacío, con sílice {MODIX}.', 'Registrar la fecha de apertura y de secado de cada carrete {ACP}.'],
    aut: 'OPERADOR',
    rel: ['#/cap/materiales', '#/defectos?d=burbujas', '#/defectos?d=stringing'],
    videos: ['hQOsCKa2WhE'],
    fuente: [F.clog, F.sol]
  });

  MDX.defecto({
    id: 'dimensional', t: 'Defectos dimensionales', en: 'Dimensional inaccuracy',
    ilus: 'c-dimensional',
    desc: 'Las medidas de la pieza no coinciden con las del diseño dentro de la tolerancia requerida.',
    sint: ['Agujeros más pequeños.', 'Medidas exteriores mayores o menores.', 'Ensambles que no encajan.'],
    causas: ['Contracción propia del material.', 'Sobre o subextrusión.', 'Pata de elefante.', 'Escala o unidades incorrectas al importar (milímetros y pulgadas) {ACP}.', 'Correas o poleas con holgura.'],
    comprobar: ['Imprimir el cubo de prueba de 30 × 30 mm de Modix y medir con calibrador {MODIX}.', 'Verificar la escala en el laminador.'],
    sol1: ['Corregir la escala o las unidades del modelo.', 'Ajustar el flujo (capítulo 12).'],
    sol2: ['Aplicar compensación de contracción o de agujeros en el laminador {ACP}.', 'Revisar correas y poleas (capítulo 26).'],
    prev: ['Registrar medidas de referencia por material {ACP}.'],
    aut: 'MIXTO',
    rel: ['#/cap/calibracion', '#/cap/laminado/posicionar', '#/defectos?d=sobreextrusion'],
    videos: [],
    fuente: [F.test]
  });

  MDX.defecto({
    id: 'desalineacion-idex', t: 'Desalineación entre cabezales IDEX', en: 'IDEX tool misalignment',
    ilus: 'c-desalineacion-idex',
    img: 'C66', imgPie: 'Patrón de la calibración XY de IDEX: líneas del cabezal secundario (arriba) y primario (abajo) para medir el desfase (Modix).',
    desc: 'Lo impreso por T1 (cabezal secundario) queda desplazado en X o Y respecto de lo impreso por T0, o a distinta altura.',
    sint: ['Escalón entre el material principal y el de soporte.', 'Soportes que no apoyan bajo la pieza.', 'Interfaces que no coinciden con el contorno.'],
    causas: ['Offsets XY de las herramientas no calibrados o desactualizados.', 'Cambio de boquilla, apriete o desmontaje del hotend sin recalibrar.', 'Diferencia de altura (Z) entre boquillas.', 'Correas de Y y U con tensión distinta.'],
    comprobar: ['Imprimir el patrón de calibración XY de IDEX y leer el desfase {MODIX}.', 'Verificar los offsets con la herramienta de calibración IDEX o la calibración Auto Dual.'],
    sol1: ['Repetir la calibración XY de IDEX con el diámetro de boquilla y la temperatura configurados en las macros {MODIX}.', 'Repetir la calibración Z entre herramientas.'],
    sol2: ['Revisar el montaje del hotend y la tensión de correas {TEC}.'],
    prev: ['Recalibrar después de cada cambio de boquilla o mantenimiento del cabezal {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/cap/idex', '#/guia/idex-xy', '#/guia/idex-auto-dual', '#/diagnostico/idex-falla', '#/diagnostico/boquilla-mas-alta'],
    videos: ['30cQ06O37m0'],
    fuente: [F.xy]
  });

  MDX.defecto({
    id: 'marcas-boquilla', t: 'Marcas de una boquilla sobre la pieza', en: 'Idle nozzle marks / oozing',
    ilus: 'c-marcas-boquilla',
    desc: 'La boquilla que no está imprimiendo gotea o roza la pieza y deja rayas, gotas de otro material o marcas.',
    sint: ['Gotas del material de soporte sobre la pieza.', 'Rayas en la superficie superior.', 'Ruido de roce en los desplazamientos.'],
    causas: ['Boquilla en espera a temperatura alta: el material gotea y se degrada {MODIX}.', 'Z-hop insuficiente: Modix indica 0,5–1 mm como necesario para evitar colisiones en desplazamientos {MODIX}.', 'Una boquilla más baja que la otra.', 'Sin torre de purga {MODIX}.'],
    comprobar: ['Revisar la temperatura de espera en el G-code del filamento.', 'Comparar la altura de las boquillas con la calibración Z entre herramientas.'],
    sol1: ['Configurar temperatura de espera (comando `G10` con R) para la boquilla estacionada {MODIX}.', 'Activar Lift Z de 0,5–1 mm {MODIX}.', 'Activar la torre de purga {MODIX}.'],
    sol2: ['Recalibrar la altura entre boquillas (Auto Dual).'],
    prev: ['Retracción en el cambio de herramienta, sobre todo con materiales solubles {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/cap/modos-idex', '#/diagnostico/boquilla-mas-alta', '#/cap/laminado/temperaturas-retraccion'],
    videos: [],
    fuente: [F.pla, F.sol]
  });

  MDX.defecto({
    id: 'colision', t: 'Colisiones con la impresión', en: 'Print collisions',
    ilus: 'c-colision',
    desc: 'El cabezal golpea la pieza en un desplazamiento o los dos cabezales se acercan demasiado. Puede despegar la pieza, doblar la boquilla o dañar el equipo.',
    sint: ['Golpes audibles.', 'Pieza movida o despegada.', 'Desplazamiento de capas posterior.', 'Estado «Halted» si actúa el detector de choque {MODIX}.'],
    causas: ['Bordes levantados por warping.', 'Z-hop ausente o insuficiente {MODIX}.', 'Ducto del ventilador de capa bajo o de diseño antiguo {MODIX}.', 'Objetos fuera de las franjas permitidas para IDEX: los cabezales pueden chocar entre sí; Modix advierte que ese daño no está cubierto por la garantía {MODIX}.'],
    comprobar: ['Revisar la ubicación de los objetos frente a las franjas IDEX (capítulo 16).', 'Inspeccionar la boquilla y el heat-break después del golpe.'],
    sol1: ['Si los golpes se repiten, cancelar la impresión.', 'Activar Z-hop y revisar el ducto del ventilador {MODIX}.'],
    sol2: ['Después de un choque: revisar BLTouch, libre movimiento del cabezal y referencia de cada eje por separado {MODIX}.', 'Boquilla o heat-break doblados: reemplazo por técnico {TEC}.'],
    prev: ['Respetar las franjas de colocación en IDEX.', 'El detector de choque reduce las consecuencias de un choque en Z, pero no lo evita {MODIX}.'],
    aut: 'MIXTO',
    rel: ['#/diagnostico/detector-choque', '#/cap/laminador/idex-colocacion', '#/cap/modos-idex', '#/defectos?d=warping'],
    videos: [],
    figs: [['C143', 'Ducto del ventilador de capa de diseño nuevo, con base inclinada (Modix).']],
    fuente: [F.shift, F.pla, F.pre]
  });

  MDX.defecto({
    id: 'vibraciones', t: 'Fallos por vibraciones', en: 'Vibration-related defects',
    ilus: 'c-vibraciones',
    desc: 'Las vibraciones de la estructura, del piso o de componentes flojos se transmiten a la pieza: ondas, pérdida de precisión y, en casos graves, desplazamiento de capas.',
    sint: ['Ruido o vibración visible del bastidor.', 'Ondas en las paredes.', 'Cambios de calidad según la zona de la cama.'],
    causas: ['Equipo sobre piso irregular o ruedas sin nivelar.', 'Tornillería de estructura floja.', 'Correas flojas, poleas o carros dañados.', 'Velocidad o aceleración excesivas.'],
    comprobar: ['Revisar apoyo y nivelación del equipo.', 'Revisar tornillería accesible y correas.', 'Reducir velocidad y comparar.'],
    sol1: ['Reducir la velocidad a los valores del perfil oficial (hasta 100 mm/s) {MODIX}.', 'Nivelar y bloquear el apoyo del equipo.'],
    sol2: ['Revisión de estructura, correas, poleas y carros (capítulos 24, 26 y 29) {TEC}.'],
    prev: ['Inspección de estructura después de cada traslado.'],
    aut: 'MIXTO',
    rel: ['#/diagnostico/vibraciones', '#/cap/mant-estructura', '#/cap/mant-correas', '#/defectos?d=ghosting'],
    videos: ['k1thvRw37s4'],
    fuente: [F.shift]
  });

  MDX.defecto({
    id: 'gran-formato', t: 'Errores propios de piezas de gran formato', en: 'Large-format print issues',
    ilus: 'c-gran-formato',
    desc: 'Con piezas que ocupan gran parte del volumen (hasta 1010 × 1010 × 1010 mm según la especificación Gen4) se combinan riesgos: contracción en grandes longitudes, uniones entre placas de la cama, varios días de impresión, consumo elevado de filamento y cortes de energía.',
    sint: ['Deformación en extremos largos.', 'Defectos alineados con las uniones de las placas de la cama.', 'Impresión detenida por falta de material o corte eléctrico.'],
    causas: ['Gradientes de temperatura en piezas grandes.', 'Compensación de cama insuficiente en zonas extremas.', 'Filamento insuficiente o con nudos.', 'Humedad acumulada durante días.', 'Tiempos de cambio de herramienta no considerados: cada cambio en IDEX toma unos 30 s {MODIX}.'],
    comprobar: ['Revisar el mapa de alturas completo.', 'Calcular consumo y tiempo en el laminador y con la simulación de DWC.', 'Confirmar el carrete disponible y su peso.'],
    sol1: ['Dividir la pieza en partes si el diseño lo permite {ACP}.', 'Usar borde y cerrar el cerramiento según el material.', 'Asegurar filamento suficiente; el IDEX puede usarse como cambiador automático de filamento si ambos cabezales tienen el mismo material {MODIX} {VERIFICAR}.'],
    sol2: ['Ante un corte eléctrico, usar la macro Power out recovery estando presente, con la cama a su temperatura original {MODIX}.'],
    prev: ['Planificar la supervisión de impresiones largas (capítulo 19).', 'Secar el filamento antes de iniciar.'],
    aut: 'MIXTO',
    rel: ['#/cap/monitoreo/largas', '#/cap/cama', '#/cap/laminado/tiempo', '#/defectos?d=warping'],
    videos: ['JILVWyzOBjU'],
    fuente: [F.specs, F.pla]
  });
})();
