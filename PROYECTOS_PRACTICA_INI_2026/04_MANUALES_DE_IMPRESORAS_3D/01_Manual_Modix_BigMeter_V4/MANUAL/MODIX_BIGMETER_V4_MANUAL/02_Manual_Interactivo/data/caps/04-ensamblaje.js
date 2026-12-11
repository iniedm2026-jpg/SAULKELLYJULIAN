/* Capítulo 4 · Ensamblaje e instalación.
   Fuente: guía de ensamblaje V4 del área de clientes de Modix (Shipping & Unpacking, Chassis, Motion system, Z-Axis brackets,
   X-Motor brackets, Y-Axis IDEX, Timing belts IDEX, Pulley and belt checks, Bed, PEI, Bed heater, Griffin printheads,
   Electronic box, LCD, Sensors, Printheads wiring, Electronic box wiring, Power supply, Side panels, Lid, Pivot lid, Doors,
   PTFE & spool shelf). El equipo de la ACP ya está ensamblado: el capítulo sirve para identificar piezas y entender el montaje.
   Todo trabajo eléctrico es {TEC}. */
MDX.cap({
  id: 'ensamblaje',
  n: 4,
  t: 'Ensamblaje e instalación',
  icon: 'wrench',
  resumen: 'Cómo está construida la BIG-Meter V4 según la guía de ensamblaje de Modix: cajas y desembalaje, chasis, guías y ejes, cama, cabezales, caja electrónica, pantalla, cerramiento y comprobaciones mecánicas. Sirve para identificar piezas en reparaciones y para un eventual reensamblaje o traslado.',
  aut: 'MIXTO',
  portada: 'E467',
  secs: [
    {
      id: 'alcance', t: 'Para qué sirve este capítulo', aut: 'OPERADOR', b: [
        ['p', 'La BIG-Meter V4 se entrega como **kit de autoensamblaje**. Modix publica una guía en línea paso a paso con fotografías, videos y modelos 3D. {MODIX} El equipo de la ACP ya está ensamblado, por lo que este capítulo se usa para:'],
        ['ul', [
          'Identificar piezas, tornillería y etiquetas de cables antes de una reparación o al pedir repuestos.',
          'Entender cómo están montados los ejes, la cama y los cabezales para diagnosticar fallas mecánicas.',
          'Planificar un desmontaje parcial, un traslado o un reensamblaje con el procedimiento de Modix.',
        ]],
        ['av', 'peligro', 'Todos los pasos de cableado, conexión eléctrica y configuración del controlador de la cama son tareas del **técnico autorizado** y se hacen con el equipo **desconectado de la red**. {TEC}', 'Trabajo eléctrico'],
        ['av', 'info', 'Modix indica que el ensamblaje debe hacerse según su guía, **por al menos dos personas**, en un lugar limpio y sin obstáculos; no se deben apoyar perfiles contra la pared y, si se usa una escalera, debe estar clasificada para el peso del operador y es recomendable que otra persona supervise. {MODIX}', 'Seguridad durante el montaje'],
        ['video', 'FSOS7eu8OGQ'],
      ]
    },
    {
      id: 'recepcion', t: 'Recepción, cajas y desembalaje', aut: 'OPERADOR', b: [
        ['p', 'Cada caja lleva una etiqueta con un código **MODELO-TIPO**. El tipo indica su contenido y en qué etapa se usa: {MODIX}'],
        ['tabla', ['Tipo', 'Contenido'], [
          ['MAIN', 'Componentes mecánicos, tornillería, componentes eléctricos, cables, motores y herramientas. Incluye la bolsa de repuestos (SPARE).'],
          ['MOTION', 'Placas de la cama, lámina PEI, husillos de bolas y guías.'],
          ['PRF', 'Perfiles de aluminio del bastidor, husillos y guías largos.'],
          ['ENC1', 'Componentes para montar el cerramiento.'],
          ['ENC2', 'Paneles del cerramiento (caja de madera).'],
          ['MTL', 'Escuadras metálicas.'],
          ['BED', 'Calentador de silicona de la cama; la etiqueta indica la tensión requerida.'],
        ], 'Tipos de caja'],
        ['ol', [
          'Elegir el local definitivo antes de empezar: **una vez montado el bastidor puede ser imposible trasladar la impresora entre salas**. {MODIX}',
          'Abrir las cajas de una en una y ordenar los componentes delante de su caja.',
          'Mantener las piezas en sus bolsas: las etiquetas se citan en la guía.',
          'Comprobar el contenido con la lista de empaque (disponible en Descargas, con dimensiones y peso de cada caja).',
          'Si falta algo, revisar la bolsa SPARE de la caja MAIN antes de contactar a Modix.',
        ]],
        ['av', 'advertencia', 'Las cajas pueden ser muy pesadas: manipular las cajas pesadas o largas **entre dos personas**, levantar sin movimientos bruscos, mantener la postura correcta y despejar el camino antes de moverlas. {MODIX}'],
        ['figs', [
          ['E164', 'Formato de la etiqueta de las cajas: SKU (MODELO-TIPO), descripción y código de barras.'],
          ['E163', 'Manipulación de cajas pesadas entre dos personas.'],
          ['E442', 'Calcomanía de lote en las cajas.'],
        ]],
      ]
    },
    {
      id: 'estructura-guia', t: 'Estructura de la guía de ensamblaje de Modix', aut: 'OPERADOR', b: [
        ['tabla', ['Parte y paso', 'Contenido', 'Nivel'], [
          ['1.1 Chasis', 'Bastidor de perfiles 4040, escuadras y ruedas.', 'Mecánico'],
          ['1.2 Sistema de movimiento', 'Guías HIWIN de los ejes X, Y y Z.', 'Mecánico'],
          ['1.3 Soportes del eje Z', 'Soportes superior, intermedio e inferior, rodamientos, poleas, correas cerradas y motores Z.', 'Mecánico'],
          ['1.4 Soportes de motores X y poleas tensoras', 'Motores delantero y trasero del eje X.', 'Mecánico'],
          ['1.5 Eje Y (IDEX)', 'Bloques de guía de los dos cabezales y motores Y.', 'Mecánico'],
          ['1.6 Correas', 'Correas GT2 de los ejes X e Y.', 'Mecánico'],
          ['1.7 Lámina PEI', 'Aplicación de la PEI sobre las placas.', 'Mecánico'],
          ['1.8–1.9 Calentador y cama', 'Calentadores, placas y bastidor de la cama.', 'Mecánico'],
          ['1.10 Cadenas portacables', 'Cadenas portacables de los cables de los cabezales.', 'Mecánico'],
          ['1.11 Caja electrónica y paneles decorativos', 'Montaje de la caja (IDEX) y paneles frontales.', 'Mecánico'],
          ['1.12 Pantalla táctil', 'PanelDue 7i, brazo abatible, botones de paro e interruptor frontal.', 'Mecánico'],
          ['1.14 Sensores', 'Detector de atascos, detector de choque y herramienta de Z offset.', 'Mecánico'],
          ['2.1 Cableado de cabezales', 'Cables de los cabezales primario y secundario.', 'Eléctrico {TEC}'],
          ['2.2 Cableado de la caja electrónica', 'Motores, finales de carrera, sensores, pantalla y antena.', 'Eléctrico {TEC}'],
          ['2.3 Fuente de alimentación', 'Conexión de cables, PDU, prueba de encendido y gestión de cables.', 'Eléctrico {TEC}'],
          ['2.4 Símbolos de seguridad', 'Colocación obligatoria de calcomanías.', 'Operador'],
          ['2.5 Configuración del calentador de la cama', 'Controlador Autonics (preconfigurado de fábrica).', 'Eléctrico {TEC}'],
          ['3.1–3.4 Cerramiento', 'Paneles laterales, tapa, tapa abatible y puertas.', 'Mecánico'],
          ['3.5 PTFE, estante de bobinas y detector de atascos', 'Tubos guía del filamento y soportes de bobinas.', 'Mecánico'],
        ], 'Partes de la guía (la numeración sigue a Modix)'],
        ['p', 'Algunas páginas de Modix comparten el mismo número de paso; la tabla usa el número que figura en cada página.'],
        ['p', 'Al terminar el ensamblaje, Modix continúa con la puesta en marcha y las calibraciones: ver [Calibración inicial y BLTouch](#/cap/bltouch).'],
      ]
    },
    {
      id: 'chasis', t: 'Chasis y ruedas', aut: 'OPERADOR', b: [
        ['p', 'El bastidor de la BIG-Meter se construye con perfiles de aluminio 4040 identificados con una etiqueta SKU. Modix recomienda ordenarlos por longitud y retirar la película protectora antes de empezar. {MODIX}'],
        ['tabla', ['Perfil', 'Cantidad y longitud'], [
          ['Eje Z (verticales) 4040', '4 × 1390 mm'],
          ['Eje X superior 4040', '2 × 1270 mm'],
          ['Eje X inferior 4040', '2 × 1190 mm'],
          ['Eje Y 4040', '5 × 1210 mm'],
          ['Soporte inferior 4040', '2 × 575 mm'],
          ['Cadena portacables 2040', '1 × 1126 mm'],
        ], 'Perfiles del chasis (BIG-Meter V4)'],
        ['p', 'A partir del lote 35, la mayor parte de la tornillería viene en una caja FASTENERS dentro de la caja principal. El lote se lee en la calcomanía de la caja MAIN. {MODIX}'],
        ['figs', [
          ['E467', 'Chasis de la BIG-Meter V4 (paso 1.1 de la guía de Modix).'],
          ['E455', 'Rueda (caster) del chasis.'],
        ]],
        ['video', 'tT2qBtcwypk'],
        ['video', 'k1thvRw37s4'],
      ]
    },
    {
      id: 'movimiento', t: 'Sistema de movimiento: guías y ejes', aut: 'MIXTO', b: [
        ['tabla', ['Componente', 'Cantidad (BIG-Meter)'], [
          ['Guías HIWIN del eje X', '2 × 1100 mm'],
          ['Guía HIWIN del eje Y', '1 × 1118 mm (bloques pequeños en máquinas IDEX)'],
          ['Guías HIWIN del eje Z', '4 × 1100 mm'],
          ['Husillos de bolas Z', '4'],
          ['Motores Z', '4 × NEMA 23 de 56 mm, con correa cerrada GT2 y polea en cada husillo'],
          ['Rodamientos de soporte (pillow bearing)', '12'],
          ['Correas GT2 de 9 mm, eje X', '2 × 4 m'],
          ['Correas GT2 de 9 mm, eje Y', '1 × 4 m por cabezal (2 en IDEX)'],
          ['Pinzas de correa', '8 en IDEX con dos cabezales'],
        ], 'Componentes de movimiento'],
        ['av', 'advertencia', '**No retirar nunca la tuerca de un husillo de bolas.** Modix advierte que dañaría el conjunto y que ese daño no está cubierto por la garantía; tampoco debe intentarse volver a montarla. {MODIX}', 'Husillos de bolas'],
        ['av', 'advertencia', 'Los topes de los extremos de las guías evitan que el bloque se salga. Si un bloque se sale de su guía, pierde bolas y el daño no está cubierto por la garantía. Al desmontar, colocar topes o cinta en los extremos. {MODIX}', 'Bloques de guía'],
        ['figs', [
          ['E436', 'Guías del sistema de movimiento de la BIG-Meter V4.'],
          ['E420', 'Soportes y transmisión del eje Z (paso 1.3).'],
          ['E369', 'Eje Y con los dos cabezales IDEX (paso 1.5).'],
          ['E337', 'Correas de los ejes X e Y en la configuración IDEX (paso 1.6).'],
        ]],
        ['video', 'dXCIdYgar6I'],
        ['video', 'n99np9Io7nY'],
        ['p', 'Ajustes y mantenimiento en [Guías lineales](#/cap/mant-guias), [Husillos de bolas](#/cap/mant-husillos) y [Correas y poleas](#/cap/mant-correas).'],
      ]
    },
    {
      id: 'cama', t: 'Cama: placas, PEI y calentadores', aut: 'MIXTO', b: [
        ['p', 'La cama de la BIG-Meter está formada por **tres placas de aluminio Alcoa Mic6 de 1070 × 350 mm**, cada una con su calentador y la lámina PEI ya aplicada, montadas sobre un bastidor de perfiles 2060 y 2020. {MODIX}'],
        ['ul', [
          'Los calentadores deben medir **1028 × 328 mm o menos**; si son mayores hay que contactar a Modix. {MODIX}',
          'Algunos calentadores traen dos capas de adhesivo: se retira el protector con el logotipo de 3M y se adhiere la capa correcta; adherir la otra provoca que la cama se despegue al calentarse. {MODIX}',
          'El bastidor lleva un cable de puesta a tierra (rojo o verde). {MODIX}',
          'Los perfiles 2020 roscados tienen la rosca en un solo lado, que debe quedar hacia arriba. {MODIX}',
          'Antes de montar la cama, los soportes intermedios Z se nivelan a la misma altura girando los husillos a mano. {MODIX}',
        ]],
        ['figs', [
          ['E295', 'Cama de la BIG-Meter V4 montada (paso 1.8).'],
          ['E320', 'Calentador con dos capas de adhesivo: identificar la capa correcta.'],
          ['E270', 'Cable de puesta a tierra del bastidor de la cama.'],
        ]],
        ['video', 'xeUyUVEMAdE'],
        ['video', 'W7NqoHOq3Pw'],
        ['p', 'Sustitución y cuidado de la PEI en [Superficie de impresión y cama caliente](#/cap/cama).'],
      ]
    },
    {
      id: 'cabezales', t: 'Cabezales Griffin primario y secundario', aut: 'TECNICO', b: [
        ['p', 'El cabezal Griffin estándar es el de serie en todos los kits V4. Modix recomienda empezar con el Griffin estándar y boquilla de 0,4 mm, por ser la configuración más parecida a las impresoras de escritorio. {MODIX}'],
        ['tabla', ['Combinación IDEX', 'Permitida'], [
          ['2 × Griffin estándar', 'Sí'],
          ['Griffin Ultra + Griffin estándar', 'Sí'],
          ['2 × Griffin High-Flow', 'Sí'],
          ['Griffin High-Flow + Griffin Ultra o estándar', 'No'],
        ], 'Combinaciones de cabezales en IDEX (Modix)'],
        ['figs', [
          ['E257', 'Cabezal Griffin primario V4.'],
          ['E259', 'Cabezales primario y secundario en IDEX.'],
          ['E243', 'BLTouch del cabezal IDEX.'],
        ]],
        ['video', 'E8HYgVySkQ0'],
        ['pendiente', 'Cabezales T0 y T1 del equipo de la ACP vistos de frente, con el BLTouch de cada uno.'],
      ]
    },
    {
      id: 'electronica', t: 'Caja electrónica, cableado y sensores', aut: 'TECNICO', b: [
        ['av', 'peligro', 'Abrir la caja electrónica solo con todos los cables de alimentación desconectados y tras esperar 1 minuto. No conectar ni desconectar conectores con la electrónica energizada. {TEC}'],
        ['p', 'Cada cable de la caja electrónica lleva una etiqueta junto a su conector. Las principales son: {MODIX}'],
        ['tabla', ['Grupo', 'Etiquetas'], [
          ['Motores', 'X-F-M, X-B-M, Y-M, Y-1-M (IDEX), Z-F-L, Z-F-R, Z-B-L, Z-B-R, E0, E1'],
          ['Finales de carrera', 'X-F-S, X-B-S, Y-S, Y-1-S (IDEX)'],
          ['BLTouch', 'LVL + SRV'],
          ['Detector de choque', 'CD (puerto Z-stop) y CD_24V'],
          ['Herramienta de Z offset', 'Conector blanco en el endstop E2 de la Duex; ramales ZC0 y ZC1 (IDEX)'],
          ['Botones de paro', 'ES (botón plano) y ES-1 (botón de hongo, solo con pantalla abatible)'],
          ['Detector de atascos', 'CLOG primario y CLOG secundario (IDEX)'],
          ['Pantalla', 'Cable de 4 hilos a la PanelDue (el de 10 hilos no es compatible con la BIG-Meter)'],
        ], 'Etiquetas de cables'],
        ['ul', [
          'En la BIG-Meter la antena WiFi se monta en el recorte lateral de la caja electrónica con un adaptador impreso en 3D. {MODIX}',
          'El ventilador de la tapa de la caja se conecta al conector del interruptor principal y se orienta hacia los controladores de motor. {MODIX}',
          'El filtro de aire de la caja puede obstruirse y causar sobrecalentamiento: Modix indica limpiarlo periódicamente. {MODIX}',
        ]],
        ['figs', [
          ['E202', 'Caja electrónica principal y caja de extensión IDEX.'],
          ['E54', 'Esquema de cableado de la caja electrónica V4.'],
          ['E65', 'Antena WiFi en la configuración IDEX.'],
          ['E37', 'Filtro de aire en la caja electrónica.'],
        ]],
        ['p', 'Mantenimiento en [Ventiladores y electrónica](#/cap/mant-electronica).'],
      ]
    },
    {
      id: 'pantalla-cerramiento', t: 'Pantalla, botones de paro y cerramiento', aut: 'OPERADOR', b: [
        ['p', 'El paso 1.12 monta la PanelDue 7i sobre un brazo articulado en el lado izquierdo del bastidor, el botón de paro plano, el botón de hongo y el interruptor frontal en su cubierta. {MODIX} Su función se explica en [Seguridad › Botones de paro](#/cap/seguridad/botones).'],
        ['tabla', ['Parte del cerramiento', 'Detalle de Modix'], [
          ['3.1 Paneles laterales', 'Paneles compuestos de aluminio negros de 3 mm; incluye el conducto del filtro de aire (si existe).'],
          ['3.2 Tapa', 'Tapa superior con tira LED del cerramiento.'],
          ['3.3 Tapa abatible', 'Bisagras con amortiguadores neumáticos.'],
          ['3.4 Puertas', 'Cierres magnéticos, juntas y manijas.'],
          ['3.5 PTFE y estante de bobinas', 'Tubos PTFE de guía del filamento, soporte de bobinas y detector de atascos.'],
        ], 'Cerramiento'],
        ['figs', [
          ['E27', 'Pantalla y botón de paro en la BIG-Meter V4 (paso 1.12).'],
          ['E577', 'Paneles laterales de la BIG-Meter V4 (paso 3.1).'],
          ['E546', 'Tapa abatible (paso 3.3).'],
          ['E557', 'Tubos PTFE y estante de bobinas de la BIG-Meter.'],
        ]],
        ['video', 'DW7Y0a1pWyE'],
        ['p', 'Cuidado de paneles, puertas y bisagras en [Estructura y paneles](#/cap/mant-estructura).'],
      ]
    },
    {
      id: 'comprobaciones', t: 'Comprobaciones mecánicas antes de cerrar el equipo', aut: 'TECNICO', b: [
        ['p', 'Modix pide verificar estos puntos antes de que queden inaccesibles, porque si no están bien apretados darán problemas más adelante. Son también la base de cualquier revisión tras una reparación. {MODIX}'],
        ['check', 'ens-poleas-correas', [
          'Se retiraron los topes de transporte de las guías X e Y y los bloques no pueden salirse al deslizarlos.',
          'Los extremos de las correas están recortados dejando unos milímetros para sujetarlos con alicates.',
          'Las correas no rozan las poleas en ninguno de los extremos de X e Y.',
          'Las poleas de 20 dientes de los motores X están apretadas, con un prisionero sobre la cara plana del eje.',
          'La polea del motor Y está montada en sentido opuesto a la del motor X, con un prisionero sobre la cara plana.',
          'En la BIG-Meter, las poleas de los motores Z tienen los prisioneros hacia arriba y están apretadas.',
          'Están apretados los prisioneros de los rodamientos y de las poleas de los husillos Z.',
          'Se aplicó fijador de roscas azul a los prisioneros si estaba disponible.',
        ]],
        ['figs', [
          ['E172', 'Alineación de poleas (guía Pulley and belt checks).'],
          ['E170', 'Polea de 20 dientes del motor Y.'],
        ]],
        ['guia', 'revisar-correas'],
        ['guia', 'verificar-finales'],
      ]
    },
    {
      id: 'repuestos', t: 'Identificación de piezas para reparaciones', aut: 'TECNICO', b: [
        ['p', 'Para pedir un repuesto conviene indicar el modelo (BIG-Meter V4), el lote del número de serie, la configuración (IDEX) y el nombre de la pieza tal como aparece en la guía de Modix. {ACP}'],
        ['tabla', ['Pieza', 'Dónde se describe', 'Dato útil'], [
          ['Guía o bloque HIWIN', 'Paso 1.2', 'Longitud de la guía y tamaño del bloque (pequeño en IDEX).'],
          ['Husillo de bolas Z', 'Paso 1.3', 'No separar la tuerca del husillo.'],
          ['Correa X o Y', 'Paso 1.6', 'GT2 de 9 mm; 4 m por correa en la BIG-Meter.'],
          ['Polea de motor', 'Pulley and belt checks', '20 dientes; prisionero sobre la cara plana.'],
          ['Placa de cama o PEI', 'Pasos 1.7–1.9', '1070 × 350 mm, Mic6 de 6,35 mm.'],
          ['Calentador de cama', 'Pasos 1.8 y 2.5', 'Tensión indicada en la etiqueta de la caja BED.'],
          ['Cabezal, boquilla, heatbreak, termistor PT1000, calentador', 'Guías Griffin primario y secundario', 'Tipo de Griffin instalado (estándar, HF o Ultra).'],
          ['BLTouch', 'Guías Griffin', 'Uno por cabezal.'],
          ['Sensores (atascos, choque, Z offset)', 'Paso 1.14', 'Conexión en la caja electrónica.'],
          ['Fusibles de la Duet', 'Electronic Box wiring', 'Minifusibles de cuchilla de automóvil. {TEC}'],
        ], 'Piezas y referencias'],
        ['p', 'Inventario y repuestos recomendados en [Herramientas y repuestos](#/cap/herramientas).'],
        ['mod', 'herramientas'],
      ]
    },
    {
      id: 'traslado', t: 'Traslado o reubicación del equipo', aut: 'TECNICO', b: [
        ['p', 'La documentación consultada no incluye un procedimiento de traslado de la BIG-Meter armada. Modix advierte que, una vez montado el bastidor, puede ser imposible trasladarla entre salas. {MODIX} Las siguientes recomendaciones son propuestas de la ACP: {ACP}'],
        ['ol', [
          'Medir puertas, pasillos y ascensores frente a las dimensiones exteriores (1739 × 1424 × 1808 mm).',
          'Apagar, desconectar todos los cables de alimentación y esperar a que la cama y las boquillas estén frías.',
          'Retirar las bobinas, bajar la cama a una posición segura y fijar los cabezales para que no se desplacen.',
          'Mover sobre las ruedas incluidas con al menos dos personas, evitando golpes y rampas pronunciadas.',
          'En el nuevo lugar, nivelar las ruedas y repetir las comprobaciones mecánicas y las calibraciones (inclinación, compensación, Z offset, IDEX).',
          'Confirmar con el área eléctrica las tomas y el circuito antes de conectar.',
        ]],
        ['av', 'precaucion', 'Después de un traslado se debe repetir la calibración completa antes de imprimir. Ver [Calibración general](#/cap/calibracion).'],
        ['diag', 'vibraciones'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Ensamblaje', t: 'Shipping & Unpacking (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/shipping-unpacking-v4/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Chassis Assembly (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/chassis-assembly-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Motion system Assembly (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/motion-system-assembly-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Z-Axis Bracket Assembly (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/z-axis-bracket-assembly-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Timing belts – IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/timing-belts-idex/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Pulley and belt checks', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/pulley-and-belt-checks/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Bed Assembly (Meter V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/meter-bed-assembly-v4/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Bed heater assembly (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/bed-heater-assembly-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Griffin Primary / Secondary Printhead', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/griffin-printhead-p-idex/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Electronic Box wiring IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Touchscreen (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/touchscreen-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Side Panels / Lid / Pivot Lid / Doors (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/side-panels-v4-meter/', v: 'Gen4' },
    { cat: 'Videos', t: 'How a Modix is assembled', a: 'Modix 3D Printers', u: 'https://www.youtube.com/watch?v=FSOS7eu8OGQ', v: '—' },
  ],
});
