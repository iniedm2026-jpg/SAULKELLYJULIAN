/* Capítulo 24 · Mantenimiento de guías lineales.
   Fuentes: Modix «Maintenance», «Troubleshoot: Layer Shift», «Pulley and belt checks», «Y-axis assembly – IDEX»,
   «Motion system assembly (BIG-Meter V4)», especificaciones Gen4 archivadas; Mobil (ficha del aceite); HIWIN (catálogo). */
MDX.cap({
  id: 'mant-guias',
  n: 24,
  t: 'Mantenimiento de guías lineales',
  icon: 'rail',
  resumen: 'Guías HIWIN MGW9H de los ejes X, Y y U y guías del eje Z: identificación, limpieza, lubricación con Mobil Vactra Oil No. 2 SLC cada tres meses, inspección de desgaste, ruidos y resistencia al movimiento.',
  aut: 'MIXTO',
  portada: 'C6',
  secs: [
    { id: 'identificacion', t: 'Identificación de las guías de cada eje', aut: 'OPERADOR', b: [
      ['p', 'Las guías lineales de los modelos BIG de Modix son **HIWIN MGW9H** {MODIX}. Una guía lineal consta de un **riel** fijo atornillado al perfil y de un **carro** (bloque) con bolas que recirculan. La guía **sostiene y dirige** el movimiento; no lo produce: el movimiento lo producen las correas (X, Y, U) o los husillos de bolas (Z).'],
      ['tabla', ['Eje', 'Qué mueve', 'Guías', 'Accionamiento'], [
        ['X', 'La viga (pórtico) de izquierda a derecha', 'Dos rieles paralelos, delantero y trasero, sobre los perfiles superiores', 'Dos motores y dos correas GT2'],
        ['Y', 'Cabezal primario T0, en la mitad delantera de la viga', 'Riel de la viga', 'Correa Y inferior (motor Y-M)'],
        ['U', 'Cabezal secundario T1, en la mitad trasera de la viga', 'El mismo riel de la viga, con un segundo carro', 'Correa Y superior (motor Y-1-M)'],
        ['Z', 'La cama, de arriba abajo', 'Guías verticales en las cuatro esquinas, unidas al soporte medio de la cama', 'Cuatro husillos de bolas'],
      ], 'Guías y accionamientos de la BIG-Meter V4 IDEX'],
      ['p', 'En las máquinas IDEX y en las de un cabezal a partir del lote 35, el riel Y lleva el **carro más corto**; las anteriores usan el carro grande, igual al del eje X {MODIX}. Modelo de las guías del eje Z: HIWIN según las especificaciones Gen4; referencia exacta {VERIFICAR}.'],
      ['figs', [['C6', 'Lubricación de un riel HIWIN (imagen de Modix).'], ['E364', 'Carro (bloque) de guía lineal con sus sellos laterales.'], ['W:Z-Rails-upgrade-scaled.jpg', 'Esquina del eje Z: husillo de bolas y guía lineal vertical (imagen comercial de Modix).']]],
      ['pendiente', 'Fotografía de cada riel de la impresora de la ACP (X delantero, X trasero, viga Y/U y una guía Z) con su etiqueta HIWIN visible.'],
    ] },
    { id: 'diferencias', t: 'Guía lineal, husillo de bolas y varilla roscada', aut: 'OPERADOR', b: [
      ['ilus', 'd-husillo-guia-varilla', 'Guía lineal (dirige), husillo de bolas (mueve el eje Z) y varilla roscada (no se usa en el eje Z de la V4).'],
      ['p', 'No deben confundirse: las guías y los husillos usan el mismo aceite, pero su procedimiento de limpieza, sus síntomas de falla y sus riesgos son distintos. Los husillos se tratan en el [capítulo 25](#/cap/mant-husillos).'],
    ] },
    { id: 'precauciones', t: 'Precauciones antes de intervenir', aut: 'OPERADOR', b: [
      ['av', 'advertencia', '**El carro no debe salirse del riel.** Si sale, se pierden las bolas internas y la guía queda inutilizable. Antes del mantenimiento, comprobar que los topes del riel estén colocados {MODIX}.'],
      ['ul', [
        'Equipo apagado para limpiar y mover ejes a mano; mover siempre **despacio** (los motores actúan como dinamo) {MODIX}.',
        'Si un carro debe retirarse por reparación, Modix usa cinta para sujetarlo y una plantilla de alineación para volver a insertarlo: es tarea de técnico {TEC}.',
        'Leer la hoja de seguridad (MSDS) del aceite antes de usarlo {MODIX}. Guantes de nitrilo.',
        'Evitar que el aceite gotee sobre la lámina PEI: reduce la adherencia.',
      ]],
      ['fig', 'E363', 'Carro sujeto con cinta para que no se salga del riel durante el montaje.'],
      ['video', 'fDkSu_Vm99w'],
    ] },
    { id: 'lubricante', t: 'Lubricante compatible', aut: 'OPERADOR', b: [
      ['p', 'Modix suministra con el equipo el aceite recomendado por el fabricante: **Mobil Vactra™ Oil No. 2 SLC** {MODIX}.'],
      ['dl', [
        ['Tipo', 'Aceite para guías de deslizamiento y guías lineales de máquinas herramienta {COMP}.'],
        ['Grado de viscosidad', 'ISO VG 68 según la ficha técnica de Mobil {COMP}.'],
        ['Compatibilidad con la guía', 'HIWIN recomienda para lubricación con aceite una viscosidad aproximada de 30 a 150 cSt; un ISO VG 68 está dentro de ese rango {COMP}.'],
        ['Hoja de seguridad', 'Leerla antes del primer uso y conservarla junto al envase {MODIX}.'],
      ]],
      ['av', 'precaucion', 'No sustituir el aceite por grasas con sólidos, aerosoles multiuso, aceites de cocina ni disolventes. La justificación está en el [capítulo 25](#/cap/mant-husillos/lubricante). Cualquier sustituto debe ser aprobado por el técnico responsable {ACP}.'],
      ['p', 'Lubricante autorizado en la ACP y existencias: {VERIFICAR}.'],
    ] },
    { id: 'frecuencia', t: 'Cuándo lubricar', aut: 'OPERADOR', b: [
      ['p', 'Modix indica lubricar las guías cuando ocurra cualquiera de estas condiciones {MODIX}:'],
      ['ul', [
        'Ruido de rozamiento (chirrido o «arenoso») en las guías.',
        '**Tres meses** desde la última lubricación.',
        'Desplazamientos de capa que se repiten.',
        'Puntos de corrosión visibles.',
      ]],
      ['av', 'nota', 'Propuesta para Panamá {ACP}: inspección mensual de corrosión; en locales sin climatización permanente o cercanos al mar, lubricar cada dos meses. Por uso: cada 500 h de impresión o 3 meses, lo que ocurra primero.'],
    ] },
    { id: 'limpieza', t: 'Limpieza del riel', aut: 'OPERADOR', b: [
      ['pasos', [
        { t: 'Preparar', d: 'Cama fría, equipo apagado. Comprobar los topes de los rieles. Proteger la lámina PEI con papel.' },
        { t: 'Retirar el aceite viejo y la suciedad', d: 'Con un paño sin pelusa, limpiar el riel a lo largo, por arriba y por los costados, retirando aceite viejo, polvo y restos de plástico {MODIX}.' },
        { t: 'Mover el carro', d: 'Desplazar lentamente el carro para limpiar la zona que cubría.' },
        { t: 'Revisar los tornillos del riel', d: 'Ninguna cabeza de tornillo debe sobresalir de la superficie del riel: produce cambios de fricción al pasar el carro {MODIX}.', img: 'C140' },
      ]],
      ['av', 'precaucion', 'No rociar disolventes ni aire comprimido hacia los sellos del carro: arrastran la suciedad hacia el interior {ACP}.'],
    ] },
    { id: 'lubricacion', t: 'Lubricación paso a paso', aut: 'OPERADOR', b: [
      ['ilus', 'd-lubricacion-guia', 'Unas gotas a lo largo del riel y recorrido completo del carro.'],
      ['pasos', [
        { t: 'Verificar los topes', d: 'Los topes del riel deben estar instalados antes del mantenimiento {MODIX}.' },
        { t: 'Limpiar el riel', d: 'Según la sección anterior.' },
        { t: 'Aplicar unas gotas', d: 'Aplicar **unas pocas gotas** de aceite repartidas a lo largo del riel {MODIX}.', img: 'C6' },
        { t: 'Repartir', d: 'Mover el carro de un extremo a otro sobre la zona aceitada, lentamente, varias veces {MODIX}.' },
        { t: 'Retirar el exceso', d: 'Limpiar el aceite sobrante con un paño {MODIX}.' },
        { t: 'Repetir en cada riel', d: 'X delantero, X trasero y viga Y/U (ambos carros). Registrar la fecha en el calendario.' },
      ]],
      ['guia', 'limpiar-guias'],
    ] },
    { id: 'exceso', t: 'Eliminación del exceso de aceite', aut: 'OPERADOR', b: [
      ['p', 'El aceite sobrante no mejora la lubricación: atrae polvo, gotea hacia la cama y puede llegar a la lámina PEI. Tras repartirlo, el riel debe verse con una película fina y uniforme, sin gotas.'],
      ['ul', [
        'Pasar un paño limpio a lo largo del riel después del recorrido.',
        'Limpiar los extremos donde se acumula el aceite empujado por los sellos del carro.',
        'Si cayó aceite sobre la lámina PEI, limpiarla con IPA en frío antes de imprimir {MODIX}.',
      ]],
    ] },
    { id: 'inspeccion', t: 'Inspección de desgaste y corrosión', aut: 'OPERADOR', b: [
      ['tabla', ['Observación', 'Interpretación', 'Acción'], [
        ['Manchas marrones o puntos en el riel', 'Corrosión inicial', 'Limpiar y lubricar de inmediato {MODIX}; aumentar la frecuencia {ACP}'],
        ['Sellos del carro rotos o deformados', 'Entrada de polvo', 'Avisar al técnico'],
        ['Marcas brillantes o rayas en la pista', 'Desgaste o partícula atrapada', 'Avisar al técnico'],
        ['Juego del carro al empujarlo de lado', 'Desgaste del carro', 'Reemplazo por técnico {TEC}'],
      ], 'Inspección visual de guías'],
    ] },
    { id: 'ruidos', t: 'Ruidos y resistencia al movimiento', aut: 'MIXTO', b: [
      ['p', 'Prueba recomendada por Modix: con la impresora **apagada**, mover lentamente el cabezal a lo largo del riel X o Y y notar si la fricción cambia en algún punto {MODIX}.'],
      ['tabla', ['Síntoma', 'Causa probable', 'Acción'], [
        ['Fricción que cambia en un punto fijo', 'Cabeza de tornillo del riel sobresaliente', 'Técnico revisa el tornillo {TEC}'],
        ['Movimiento áspero en todo el recorrido', 'Polvo o plástico; falta de aceite', 'Limpiar y lubricar'],
        ['Resistencia que persiste tras lubricar', 'Correa demasiado tensa, rieles X no paralelos o carro dañado', 'Técnico: retirar las correas y deslizar solo el carro; si persiste, el carro está dañado {MODIX}'],
        ['Desplazamientos de capa recurrentes', 'Guías secas, correas o poleas', 'Lubricar; ver capítulo 26'],
      ], 'Diagnóstico de guías'],
      ['diag', 'capas-desplazadas'],
    ] },
    { id: 'alineacion', t: 'Alineación de los rieles', aut: 'TECNICO', b: [
      ['p', 'Modix indica, en su guía de desplazamiento de capas, verificar que el riel Y esté centrado en su perfil, que los rieles X estén centrados en sus perfiles y **completamente paralelos** entre sí, y que la viga esté alineada (perpendicular a los rieles X) {MODIX}. Estas comprobaciones siguen las guías de ensamblaje del sistema de movimiento y requieren técnico {TEC}.'],
      ['video', 'dXCIdYgar6I'],
      ['p', 'Después de cualquier realineación: referencia de ejes, calibración XY de IDEX y pieza de prueba.'],
    ] },
    { id: 'registro', t: 'Registro y frecuencia en el calendario', aut: 'OPERADOR', b: [
      ['p', 'La lubricación de guías figura en el calendario como actividad trimestral {MODIX}, con la inspección mensual de corrosión como actividad propuesta {ACP}. Al completarla, marcar la fecha y anotar observaciones (ruidos, manchas, cantidad de aceite).'],
      ['mod', 'calendario'],
    ] },
  ],
  fuentes: [
    { cat: 'Mantenimiento', t: 'Maintenance', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/maintenance/', v: 'Modelos BIG' },
    { cat: 'Mantenimiento', t: 'Troubleshoot: Layer Shift', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/', v: 'Todas' },
    { cat: 'Ensamblaje', t: 'Y-axis assembly – IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/y-axis-assembly-idex/', v: 'V4 IDEX' },
    { cat: 'Ensamblaje', t: 'Motion system assembly (BIG-Meter V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/motion-system-assembly-v4-meter/', v: 'V4' },
    { cat: 'Ensamblaje', t: 'Pulley and belt checks', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/pulley-and-belt-checks/', v: 'Todas' },
    { cat: 'Mecánica', t: 'Mobil Vactra™ Oil No. 2 SLC – ficha técnica', a: 'ExxonMobil', u: 'https://www.mobil.com/en-cn/industrial/pds/ap-xx-mobil-vactra-oil-no-2-slc', v: '—' },
    { cat: 'Mecánica', t: 'Linear Guideway – catálogo técnico', a: 'HIWIN', u: 'https://hiwin.com/wp-content/uploads/Linear_Guideway-E.pdf', v: 'Serie MG' },
  ],
});
