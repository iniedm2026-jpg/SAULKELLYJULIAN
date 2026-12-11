/* Capítulo 14 · Modos de impresión IDEX.
   Solo se presentan como disponibles los modos documentados por Modix para la V4 (generación 4).
   Fuentes: IDEX User Guides, V4 IDEX – PETG + PLA as Support, V4 IDEX – PETG + Water Soluble support,
   especificaciones Gen4 (copia archivada). */
MDX.cap({
  id: 'modos-idex',
  n: 14,
  t: 'Modos de impresión IDEX',
  icon: 'layers',
  resumen: 'Modos de impresión con IDEX documentados por Modix para la V4: un solo cabezal, soporte de PLA para PETG, soporte soluble, dos materiales y cambiador automático de filamento; márgenes para evitar choques entre cabezales y perfiles del laminador.',
  aut: 'MIXTO',
  portada: 'C152',
  secs: [
    { id: 'resumen', t: 'Modos disponibles en la BIG-Meter V4', aut: 'OPERADOR', b: [
      ['p', 'La documentación de Modix para la generación 4 se centra en usar el cabezal secundario para **soporte** y como **cambiador de filamento** {MODIX}. Esta tabla resume qué está documentado y qué no.'],
      ['tabla', ['Modo', 'Estado en la V4', 'Fuente'], [
        ['Solo cabezal principal (T0)', 'Disponible', '{MODIX}'],
        ['Solo cabezal secundario (T1)', 'Disponible, con márgenes propios', '{MODIX}'],
        ['PETG con soporte de PLA', '**Disponible y documentado** (perfil de Modix)', '{MODIX}'],
        ['PETG con soporte soluble', '**Disponible y documentado** (perfiles de Modix)', '{MODIX}'],
        ['Dos materiales o colores en la misma pieza', 'Técnicamente posible con el mismo flujo de cambio de herramienta; sin perfil específico de Modix', '{VERIFICAR}'],
        ['Cambiador automático de filamento', 'Documentado en las especificaciones Gen4 y en las macros generales', '{MODIX}'],
        ['Duplicación (dos piezas iguales a la vez)', '**No documentado para la V4. No se considera disponible.**', '{VERIFICAR}'],
        ['Espejo (dos piezas simétricas a la vez)', '**No documentado para la V4. No se considera disponible.**', '{VERIFICAR}'],
      ], 'Estado de los modos IDEX'],
      ['av', 'advertencia', 'No intentar imprimir en modo duplicación o espejo con configuraciones o perfiles tomados de otras máquinas: los cabezales pueden chocar. Ver [Duplicación y espejo](#/cap/modos-idex/duplicacion-espejo).'],
    ] },
    { id: 'animacion', t: 'Cómo se mueven los cabezales en cada modo', aut: 'OPERADOR', b: [
      ['p', 'La animación muestra, de forma simplificada, qué cabezal imprime y cuál queda estacionado en cada modo documentado {SIM}.'],
      ['mod', 'idex-modos'],
      ['ilus', 'b-volumen-idex', 'Zonas de trabajo y de estacionamiento a lo largo del eje Y (esquema, no a escala).'],
    ] },
    { id: 'principal', t: 'Imprimir solo con el cabezal principal (T0)', aut: 'OPERADOR', b: [
      ['p', 'Es el modo normal para piezas de un solo material. T1 queda estacionado en el extremo trasero y sin calentar. Es el modo usado en todas las pruebas de calibración con un solo cabezal {MODIX}.'],
      ['ul', [
        'Recorrido útil en Y: 970 mm en la Big Meter {MODIX}.',
        'Márgenes de colocación de Modix (ejemplo de 650 mm): 25 mm delante y 55 mm detrás {MODIX}.',
        'Si T1 tiene filamento cargado, conviene que esté frío para que no gotee {ACP}.',
      ]],
    ] },
    { id: 'secundario', t: 'Imprimir solo con el cabezal secundario (T1)', aut: 'OPERADOR', b: [
      ['p', 'Útil si T0 está en mantenimiento o tiene cargado otro material. T0 queda estacionado en el extremo delantero {MODIX}.'],
      ['ul', [
        'Márgenes de colocación de Modix (ejemplo de 650 mm): **80 mm delante** y 0 mm detrás {MODIX}.',
        'El Z offset de T1 depende de la calibración relativa a T0: confirmar que esté calibrado antes de imprimir {MODIX}.',
        'En el laminador, asignar todas las piezas al extrusor 2.',
      ]],
    ] },
    { id: 'soporte', t: 'PETG con soporte de PLA', aut: 'OPERADOR', b: [
      ['p', 'Modix documenta para la V4 la combinación **PETG (T0) + PLA (T1)**: el PLA forma las capas de interfaz del soporte. Como el PLA y el PETG se adhieren poco entre sí, no hace falta dejar separación de aire y la cara inferior de la pieza sale lisa {MODIX}.'],
      ['tabla', ['Parámetro', 'Valor de ejemplo de Modix'], [
        ['T0 – PETG', '240 °C'],
        ['T1 – PLA', '200 °C'],
        ['Cama', '70 °C'],
        ['Perfil de PrusaSlicer', '`Meter_0.4_PLA+PETG`'],
        ['Temperatura de espera de T0 (PETG)', '`G10 P0 R150 S240`'],
      ], 'PETG + PLA (Modix)'],
      ['av', 'advertencia', 'El PETG puede quedar pegado de forma permanente al PEI liso. Usar PEI con recubrimiento en polvo o un separador (barra adhesiva o Magigoo) {MODIX}.'],
      ['fig', 'C152', 'Pieza de PETG con soporte de PLA impresa con IDEX.'],
    ] },
    { id: 'soluble', t: 'PETG con soporte soluble en agua', aut: 'MIXTO', b: [
      ['p', 'Con soporte soluble se pueden imprimir geometrías internas que no se podrían liberar a mano. Modix documenta la combinación **PETG (T0) + Modix Advanced Support (T1)** {MODIX}.'],
      ['tabla', ['Parámetro', 'Valor de Modix'], [
        ['Perfiles de PrusaSlicer', '`soluble_PETG 0.4_METER_IDEX` y `dense_soluble_PETG 0.4_METER_IDEX`'],
        ['T1 – soporte soluble', '220 °C'],
        ['Temperatura de espera de T1', '`G10 P1 R50 S220`'],
        ['Velocidad volumétrica máxima del soluble', '3,5 mm³/s'],
        ['Velocidad del soporte', '50 mm/s como máximo'],
        ['Distancia de contacto Z', '0 mm (con soluble)'],
      ], 'PETG + soporte soluble (Modix)'],
      ['ul', [
        'Guardar el soluble sellado con gel de sílice y **secarlo aunque el rollo sea nuevo** (4–5 h a 40 °C) {MODIX}.',
        'Enfriar la boquilla del soluble cuando está estacionada para que no se degrade {MODIX}.',
      ]],
      ['fig', 'C153', 'Pieza de PETG con soporte soluble impresa con IDEX.'],
      ['h', 'Disolución del soporte'],
      ['av', 'precaucion', 'Usar **guantes, protección ocular y protección respiratoria** al preparar y manipular la solución {MODIX}. Seguir además las normas de seguridad química y de disposición de residuos de la ACP {ACP}.', 'Equipo de protección personal'],
      ['pasos', [
        { t: 'Retirar el soporte accesible', d: 'Quitar a mano la mayor parte del soporte que se pueda alcanzar, para acortar el tiempo de disolución {MODIX}.' },
        { t: 'Preparar la solución', d: 'Proporciones de Modix: **4 L de agua por cada 100 g de agente disolvente**, y 100 g de agente por cada 100 g de soporte {MODIX}. El producto exacto debe confirmarse con el proveedor {VERIFICAR}.' },
        { t: 'Temperatura del agua', d: 'Agua tibia, siempre **por debajo de la temperatura de transición vítrea** del material de la pieza (para PETG, 50 °C como máximo) para que no se deforme {MODIX}.' },
        { t: 'Sumergir y agitar', d: 'Sumergir la pieza y agitar periódicamente. El proceso tarda entre 2 y 10 horas según el tamaño {MODIX}.' },
        { t: 'Piezas grandes', d: 'Si la pieza no cabe en un recipiente, cubrir las zonas de soporte con toallas empapadas en la solución {MODIX}.' },
        { t: 'Enjuagar', d: 'Enjuagar la pieza con agua limpia y dejar secar {MODIX}.' },
      ]],
      ['video', 'FlAu04tiadU'],
      ['video', 'FlfcSxJIrI4'],
      ['video', 'h2e1hb-3KlQ'],
    ] },
    { id: 'dos-materiales', t: 'Cambio de herramienta, torre de purga y tiempos', aut: 'OPERADOR', b: [
      ['p', 'En cualquier trabajo con los dos cabezales, la impresora alterna T0 y T1. En cada cambio el cabezal que entra se calienta, purga y vuelve a la pieza; el que sale se estaciona y baja a su temperatura de espera {MODIX} {DUET}.'],
      ['ul', [
        '**Torre de purga a la izquierda** de la cama, y un escudo de limpieza (wipe shield) cuyo modelo STL proporciona Modix {MODIX}.',
        '**Tiempo:** cada cambio tarda unos 30 s; 63 cambios suman al menos 30 minutos a la estimación del laminador {MODIX}.',
        '**Temperaturas de espera** con `G10 P# R# S#` en el G-code inicial de cada filamento {MODIX}.',
        'Minimizar los cambios: usar el segundo material solo en las capas de interfaz cuando sea posible {MODIX}.',
      ]],
      ['p', 'Para dos colores o dos materiales en una misma pieza (sin función de soporte), Modix no publica un perfil específico para la V4. Se puede partir del perfil PETG + PLA ajustando la asignación de extrusores, con pruebas previas {VERIFICAR}.'],
    ] },
    { id: 'cambiador', t: 'Cambiador automático de filamento', aut: 'OPERADOR', b: [
      ['p', 'Con el **mismo filamento en ambos cabezales**, la impresora puede pasar automáticamente al otro cabezal cuando detecta que se agotó el rollo, sin pausar ni abrir el cerramiento. Así se mantiene la temperatura de la cámara y se pueden hacer trabajos largos sin atención continua {MODIX}.'],
      ['ul', [
        'Activación: macro **Enable continuous filament change** de las macros generales {MODIX}.',
        'Requisitos: ambos detectores de atascos funcionando, Z y XY de ambos cabezales calibrados, y el mismo material y temperatura en los dos {MODIX} {ACP}.',
        'Antes de confiarle un trabajo largo, probar el cambio con un rollo casi vacío {ACP} {VERIFICAR}.',
      ]],
      ['video', 'JILVWyzOBjU'],
    ] },
    { id: 'duplicacion-espejo', t: 'Duplicación y espejo', aut: 'OPERADOR', b: [
      ['av', 'advertencia', 'Los modos **duplicación** (dos piezas iguales a la vez) y **espejo** (dos piezas simétricas a la vez) **no están documentados por Modix para la BIG-Meter V4**. No se consideran disponibles en el equipo de la ACP.', 'Función no disponible'],
      ['p', 'Estos modos aparecen en la página actual del producto de Modix, que corresponde a una generación posterior a la V4. Las especificaciones archivadas de la generación 4 y las guías IDEX de la V4 solo describen soporte, soporte soluble y cambiador de filamento {MODIX}.'],
      ['p', 'Que estos modos funcionen depende de la configuración del firmware, de las macros y de los perfiles del laminador. Modix no publica esa configuración para la V4, por lo que su disponibilidad en el equipo de la ACP queda {VERIFICAR}.'],
      ['ul', [
        'No instalar configuraciones ni macros de duplicación o espejo de otras máquinas.',
        'Si en el futuro se requiere, consultar a Modix y registrar la respuesta en [Datos por verificar](#/verificar).',
      ]],
    ] },
    { id: 'colisiones', t: 'Cómo evitar choques entre cabezales', aut: 'OPERADOR', b: [
      ['p', 'Los dos cabezales comparten la guía del eje Y. Si una pieza o la torre de purga quedan en una zona a la que el cabezal estacionado no puede retirarse, **los cabezales pueden chocar**. Modix advierte que ese daño no lo cubre la garantía {MODIX}.'],
      ['tabla', ['Imprimiendo con', 'Margen delantero', 'Margen trasero'], [
        ['Ambos cabezales', '75 mm', '50 mm'],
        ['Solo el principal (T0)', '25 mm', '55 mm'],
        ['Solo el secundario (T1)', '80 mm', '0 mm'],
      ], 'Márgenes de colocación de Modix (dibujos de 650 mm; «mismos principios» para la Meter)'],
      ['ul', [
        'Volumen útil en Y de la Big Meter: 925 mm con dos cabezales y 970 mm con uno {MODIX}.',
        'En el laminador, el tamaño de cama Y de la Meter es 1050 mm {MODIX}.',
        '**Límites de la máquina** (Machine limits) en PrusaSlicer: siempre en **Ignore**, para que el laminador no altere las aceleraciones {MODIX}.',
        '**Elevación de Z al retraer** (Lift Z) de 0,5–1 mm: necesaria para que la boquilla no arrastre la pieza {MODIX}.',
        'Supervisar los primeros cambios de herramienta de cada trabajo nuevo {ACP}.',
      ]],
      ['diag', 'secundario-no-estaciona'],
    ] },
    { id: 'perfiles', t: 'Perfiles del laminador para IDEX', aut: 'MIXTO', b: [
      ['p', 'Modix distribuye perfiles de PrusaSlicer para IDEX en la Meter. Se importan en PrusaSlicer con la opción **Import Config** del menú de importación (la guía de Modix la indica como Edit › Import › Import Config) {MODIX}.'],
      ['tabla', ['Perfil', 'Uso'], [
        ['`Meter_0.4_PLA+PETG`', 'PETG con soporte de PLA'],
        ['`soluble_PETG 0.4_METER_IDEX`', 'PETG con soporte soluble'],
        ['`dense_soluble_PETG 0.4_METER_IDEX`', 'PETG con soporte soluble denso'],
      ], 'Perfiles IDEX de Modix'],
      ['dl', [
        ['G-code inicial', 'Referencia de ejes, selección del cabezal principal y elevación de 5 mm {MODIX}.'],
        ['G-code final', 'Retracción de 50 mm en el secundario, referencia de ejes y apagado de los calentadores {MODIX}.'],
        ['Soporte', 'Distancia de contacto Z 0 mm con soluble (0–0,1 mm en otros casos); 3 capas de interfaz; separación XY de 1–2 mm; soporte asignado al extrusor 2 (T1) {MODIX}.'],
        ['Filamento', 'Solo 1,75 mm; Modix no soporta 2,85 mm {MODIX}.'],
      ]],
      ['p', 'Instalación y uso del laminador: [Instalación y configuración del laminador](#/cap/laminador).'],
    ] },
  ],
  fuentes: [
    { cat: 'IDEX', t: 'IDEX User Guides', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex-user-guides/', v: 'V4' },
    { cat: 'IDEX', t: 'V4 IDEX – PETG + PLA as Support', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/petg-pla-support/', v: 'V4' },
    { cat: 'IDEX', t: 'V4 IDEX – PETG + Water Soluble support', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex_petg_soluble/', v: 'V4' },
    { cat: 'Modix', t: 'V4 General Macros Guide', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'V4' },
    { cat: 'Modix', t: 'Tech Specs – Generation 4 (copia archivada del 03/10/2023)', a: 'Modix Modular Technologies / Internet Archive', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4' },
    { cat: 'RepRapFirmware', t: 'G-code dictionary: G10, T', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes', v: 'RRF 3.x' },
  ],
});
