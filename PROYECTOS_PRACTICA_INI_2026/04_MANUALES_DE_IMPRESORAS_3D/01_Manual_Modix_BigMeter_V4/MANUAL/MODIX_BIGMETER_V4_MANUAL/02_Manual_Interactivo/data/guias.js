/* =====================================================================
   Guías interactivas paso a paso — Modix BIG-Meter V4 (IDEX, Duet 2 WiFi + Duex 5).
   Contenido redactado a partir de los procedimientos oficiales de Modix para la
   generación 4 (support.modix3d.com, área de clientes, consultados el 2026-12-03)
   y de la documentación pública de Duet3D. Las imágenes se citan por clave
   (C# / E# / W:) y se resuelven con _herramientas/construir_imagenes.mjs.
   Imágenes © Modix Modular Technologies, uso interno de capacitación.
   Formato: _herramientas/FORMATO_DATOS.md
   ===================================================================== */
(function (MDX) {
  'use strict';


/* ---------- 1. Encender ---------- */
MDX.guia({
  id: 'encender',
  t: 'Encender la impresora',
  cap: 'encendido',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Poner en marcha la BIG-Meter V4 de forma segura y comprobar que el controlador, la pantalla táctil y el BLTouch arrancan correctamente antes de cualquier movimiento.',
  portada: 'W:IMG_20221030_120855.jpg',
  herr: ['No se requieren herramientas'],
  epp: ['Calzado cerrado; ropa sin partes sueltas cerca de las zonas de movimiento'],
  av: [
    ['peligro', 'Cada cable de alimentación debe conectarse a un tomacorriente con conexión a tierra y protegido con un fusible de 15 A o más. No se deben usar regletas ni multitomas. {MODIX}'],
    ['advertencia', 'La persona debe estar presente durante la referencia de ejes (homing). Modix no recomienda iniciar el homing ni una impresión de forma remota. {MODIX}'],
    ['info', 'No está documentado para el equipo de la ACP si la cama caliente (controlada por un regulador Autonics de corriente alterna) tiene un interruptor propio ni el orden en que se habilita. No se debe suponer un orden distinto al aprobado por el técnico. {VERIFICAR}']
  ],
  cond: [
    'Área de impresión despejada: sin herramientas, piezas ni restos de filamento sobre la cama.',
    'Puertas, tapa y paneles sin objetos apoyados; nadie trabajando dentro del equipo.',
    'Cables de alimentación en buen estado y conectados según la instalación aprobada.'
  ],
  pasos: [
    { t: 'Revisar las zonas de riesgo señalizadas', d: 'Identifique en el equipo las etiquetas de superficie caliente, atrapamiento y riesgo eléctrico. Retire cualquier objeto del interior y verifique que nada bloquee el recorrido de la viga X, de los cabezales ni de la cama.', img: 'E138' },
    { t: 'Comprobar la conexión eléctrica', d: 'La BIG-Meter utiliza cinco cables de alimentación (fuente de alimentación, tierra y calentadores de la cama). Cada uno debe ir a un tomacorriente independiente con fusible de 15 A o más. {MODIX} Si el equipo tiene unidad de distribución (PDU), esta se conecta a una toma NEMA L6-30P en Norteamérica o IEC 309 de 32 A en otras regiones. La configuración instalada en la ACP es {VERIFICAR}.', img: 'E109', av: ['peligro', 'Nunca conecte todos los cables a una misma regleta.'] },
    { t: 'Accionar el interruptor de encendido', d: 'Coloque el interruptor de encendido en la posición **I**. La generación 4 incorpora además un interruptor frontal junto a la pantalla abatible. {MODIX} La ubicación exacta del interruptor principal en el equipo de la ACP es {VERIFICAR}.', img: 'E111' },
    { t: 'Prueba de encendido del controlador (solo técnico)', d: 'Durante la puesta en marcha, Modix indica que la placa Duet muestra un LED amarillo, uno rojo y uno azul en la parte superior derecha. {MODIX} Esta comprobación la realiza el técnico; la caja eléctrica no se abre durante la operación normal. {TEC}', img: 'E103' },
    { t: 'Verificar la pantalla táctil', d: 'La pantalla PanelDue 7i se enciende, muestra la pantalla de arranque de Duet3D y luego la pantalla principal con las temperaturas y la posición de los ejes. {MODIX}', img: 'E108' },
    { t: 'Verificar el BLTouch y la iluminación del cabezal', d: 'Al arrancar, el BLTouch despliega y retrae su pin para autocomprobarse y luego queda con el **LED rojo fijo**. El LED del cabezal también se enciende. Un LED rojo intermitente indica un estado de error: no continúe y consulte la guía [Calibrar el BLTouch](#/guia/calibrar-bltouch). {MODIX}', img: 'E134' },
    { t: 'Revisar temperaturas y mensajes', d: 'En la pantalla o en Duet Web Control compruebe que T0, T1 y la cama muestran la temperatura ambiente y que no hay mensajes de error. Una lectura de 2000 °C indica un termistor desconectado: no caliente y avise al técnico. {MODIX}', img: 'C84' },
    { t: 'Conectarse desde la computadora (opcional)', d: 'Si se va a trabajar desde Duet Web Control, abra el navegador en la computadora autorizada y siga la guía [Acceder a Duet Web Control](#/guia/acceder-dwc). Modix recomienda realizar las calibraciones desde la interfaz web, porque algunos mensajes solo aparecen allí. {MODIX}', img: 'C76' },
    { t: 'Preparar la cama si se va a imprimir', d: 'Encienda la calefacción de la cama a la temperatura del material y deje que se estabilice; para calibrar, Modix recomienda unos 30 minutos de calentamiento para que la temperatura sea uniforme. {MODIX} En la Meter la cama es de corriente alterna y la regula un controlador Autonics; el modo de habilitarla en la ACP es {VERIFICAR}.', img: 'E158' },
    { t: 'Ejecutar la referencia de ejes con presencia', d: 'Ejecute la referencia de todos los ejes (Home All) desde la pantalla o DWC y observe el recorrido completo. En la V4 el origen está en la esquina **delantera izquierda**. Si algo bloquea el movimiento, pulse STOP en la pantalla o corte la energía y, tras el reinicio, retire la obstrucción. {MODIX}', img: 'C11' }
  ],
  check: [
    'La pantalla muestra la pantalla principal sin mensajes de error.',
    'El BLTouch tiene el pin retraído y el LED rojo fijo.',
    'Las temperaturas de T0, T1 y la cama son coherentes con la temperatura ambiente.',
    'El homing terminó sin choques, golpes ni ruidos anormales.',
    'Ningún cable ni tubo PTFE obstruye el movimiento de los cabezales.'
  ],
  rel: ['apagar', 'acceder-dwc', 'primera-impresion', 'recuperar-paro'],
  fuente: [
    { t: 'Modix — Power Supply & Cable Management (Power On Test)', u: 'https://www.support.modix3d.com/power-supply-v4/' },
    { t: 'Modix — Safety Guidelines', u: 'https://www.support.modix3d.com/safety-guidelines/' },
    { t: 'Modix — V4 Pre-printing checklist', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    { t: 'Modix — V4 Printer commissioning', u: 'https://www.support.modix3d.com/v4-printer-comissioning/' },
    { t: 'Modix — Tech specs generación 4 (copia archivada, 03-10-2023)', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/' }
  ]
});

/* ---------- 2. Apagar ---------- */
MDX.guia({
  id: 'apagar',
  t: 'Apagar la impresora',
  cap: 'encendido',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado (depende del enfriamiento de los hotends)',
  obj: 'Detener la BIG-Meter V4 al final de la jornada o antes de un mantenimiento, sin dañar los hotends y dejando el equipo en condición segura.',
  portada: 'E111',
  herr: ['Guantes térmicos para retirar la pieza si la cama sigue caliente'],
  epp: ['Guantes térmicos'],
  av: [
    ['advertencia', 'No corte la energía con los hotends calientes: el ventilador del disipador deja de girar y el calor sube por el heatbreak. Se propone esperar a que ambas boquillas estén por debajo de 50 °C. {ACP}'],
    ['peligro', 'Etiqueta de seguridad del equipo: «Energía almacenada. Espere 1 minuto antes de desconectar el enchufe». {MODIX}'],
    ['info', 'Deshabilitar los motores (`M18` / `M84`) no es apagar la impresora: la electrónica sigue energizada. No está documentado si la cama se sostiene sin par en los motores Z. {VERIFICAR}']
  ],
  cond: [
    'La impresión terminó o fue cancelada.',
    'Nadie está manipulando el interior del equipo.'
  ],
  pasos: [
    { t: 'Confirmar que no hay un trabajo en curso', d: 'En la pantalla o en Duet Web Control verifique que el estado es inactivo (Idle). Si hay una impresión, espere a que termine o cancélela desde la interfaz.', img: 'C71' },
    { t: 'Apagar los calentadores', d: 'Apague T0, T1 y la cama. En DWC, al hacer clic sobre el estado de un calentador, este alterna entre apagado, activo y en espera. {MODIX}', img: 'C78' },
    { t: 'Retirar la pieza', d: 'Retire la pieza según el material, con guantes térmicos si la cama sigue caliente, y revise la lámina PEI en busca de daños. {MODIX}', img: 'W:IMG_20221030_122351.jpg' },
    { t: 'Estacionar el cabezal al frente (opcional)', d: 'La macro **Move to the front** estaciona el cabezal en la parte delantera izquierda; es útil para inspeccionarlo al final de la jornada. {MODIX}', img: 'C80' },
    { t: 'Esperar el enfriamiento de los hotends', d: 'Observe la temperatura de T0 y T1 en la pantalla o en la gráfica de DWC y espere a que ambas bajen de 50 °C antes de cortar la energía. {ACP}', img: 'C35' },
    { t: 'Apagar el interruptor', d: 'Coloque el interruptor de encendido en la posición **O**.', img: 'E111' },
    { t: 'Desconectar solo cuando corresponda', d: 'Para mantenimiento, traslados o inactividad prolongada, espere al menos 1 minuto después de apagar y desconecte los cables de la toma o de la PDU. {MODIX}', img: 'E153' },
    { t: 'Registrar la jornada', d: 'Anote en la [bitácora](#/bitacora) las horas de uso y cualquier anomalía observada.' }
  ],
  check: [
    'No hay trabajos en curso ni calentadores encendidos.',
    'T0 y T1 por debajo de 50 °C antes de cortar la energía.',
    'Interruptor en posición O.',
    'Pieza retirada y lámina PEI revisada.',
    'Bitácora actualizada.'
  ],
  rel: ['encender', 'limpiar-cama', 'recuperar-paro'],
  fuente: [
    { t: 'Modix — Safety Guidelines', u: 'https://www.support.modix3d.com/safety-guidelines/' },
    { t: 'Modix — V4 General Macros Guide', u: 'https://www.support.modix3d.com/v4-general-macros-guide/' },
    { t: 'Modix — Warning symbols', u: 'https://www.support.modix3d.com/warning-symbols/' },
    { t: 'Modix — V4 Pre-printing checklist (after printing)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' }
  ]
});

/* ---------- 3. Cargar T0 ---------- */
MDX.guia({
  id: 'cargar-t0',
  t: 'Cargar filamento en el cabezal principal (T0)',
  cap: 'filamento',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Introducir el filamento en el cabezal principal (T0, delantero, eje Y) hasta que salga de forma continua por la boquilla.',
  portada: 'C23',
  herr: ['Alicate de corte para filamento', 'Pinzas para retirar la purga', 'Filamento de 1,75 mm seco'],
  epp: ['Guantes térmicos para trabajar cerca de la boquilla caliente'],
  av: [
    ['precaucion', 'La boquilla alcanza la temperatura de impresión. No la toque ni retire la purga con los dedos.'],
    ['advertencia', 'No apriete en exceso el tornillo tensor del extrusor (máximo 0,4 N·m): puede dañar la tuerca interior y la palanca, y el extrusor no está cubierto por la garantía. {MODIX}'],
    ['info', 'Seleccione la herramienta antes de extruir: si ninguna está seleccionada, la impresora mostrará un error. {MODIX}']
  ],
  cond: [
    'Impresora encendida y sin trabajos en curso.',
    'Portacarretes con un recorrido libre del filamento hasta el detector de atascos.',
    'Temperatura de impresión del material conocida (ficha del fabricante).'
  ],
  pasos: [
    { t: 'Preparar el carrete', d: 'Coloque el carrete de modo que el filamento salga sin cruces ni nudos y compruebe que es el material correcto y que alcanza para el trabajo. Corte la punta en bisel. {MODIX}', img: 'C110' },
    { t: 'Pasar el filamento por el detector de atascos', d: 'Introduzca el filamento por el detector de atascos (sensor de filamento) del cabezal principal y empújelo por el tubo PTFE hasta que llegue al extrusor. {MODIX}', img: 'E3' },
    { t: 'Verificar el tubo PTFE en el soporte', d: 'El tubo PTFE de 6 mm debe quedar insertado en el conector neumático del soporte del extrusor. {MODIX}', img: 'C22' },
    { t: 'Insertar el filamento en el extrusor', d: 'Mueva la palanca del extrusor Bondtech e introduzca el filamento entre los engranajes hasta notar resistencia.', img: 'C23' },
    { t: 'Ajustar la tensión del extrusor', d: 'Bondtech recomienda apretar el tornillo tensor hasta el tope y luego aflojarlo **1 a 2 vueltas** para filamentos rígidos o **3 a 4 vueltas** para flexibles. Basta con que el filamento no patine al tirar de él. {COMP}', img: 'C20' },
    { t: 'Calentar la boquilla de T0', d: 'Ajuste la temperatura activa de T0 a la temperatura de impresión del material y espere a que la alcance.', img: 'C81' },
    { t: 'Seleccionar la herramienta T0', d: 'En DWC, en la ventana **Extruder Control**, haga clic en **E0 Primary**: queda con fondo celeste cuando está seleccionada. En la pantalla táctil, pulse la herramienta 0 hasta que quede resaltada en rojo. {MODIX}', img: 'C16' },
    { t: 'Extruir', d: 'Elija **100 mm** a **5 mm/s** y pulse **Extrude**. No use 15 mm/s o más: no funcionará correctamente. {MODIX}', img: 'C14' },
    { t: 'Comprobar la salida del filamento', d: 'A los pocos segundos el filamento sale por la boquilla. Si no sale, extruya más y compruebe que los engranajes arrastran el filamento. {MODIX}', img: 'C34' },
    { t: 'Retirar la purga', d: 'Retire el filamento purgado con pinzas, sin tocar la boquilla ni el BLTouch, y deje la cama libre de restos.' }
  ],
  check: [
    'El filamento sale de forma continua y con diámetro uniforme.',
    'El tubo PTFE está asentado en el conector neumático.',
    'El tensor no está sobreapretado y el filamento no patina.',
    'No quedan restos de purga sobre la cama ni en la boquilla.'
  ],
  rel: ['cargar-t1', 'retirar-filamento', 'diagnosticar-extrusion', 'diagnosticar-sensor-filamento'],
  fuente: [
    { t: 'Modix — V4 Hotend tightening & Filament Loading', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' },
    { t: 'Modix — PTFE, Spool Shelf and Clog Detector (Meter)', u: 'https://www.support.modix3d.com/v4-ptfe-spool-shelf-meter/' }
  ]
});

/* ---------- 4. Cargar T1 ---------- */
MDX.guia({
  id: 'cargar-t1',
  t: 'Cargar filamento en el cabezal secundario (T1)',
  cap: 'filamento',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Introducir el filamento en el cabezal secundario (T1, trasero, eje U) hasta que salga de forma continua por la boquilla.',
  portada: 'C21',
  herr: ['Alicate de corte para filamento', 'Pinzas para retirar la purga', 'Filamento de 1,75 mm seco'],
  epp: ['Guantes térmicos para trabajar cerca de la boquilla caliente'],
  av: [
    ['precaucion', 'La boquilla alcanza la temperatura de impresión. No la toque ni retire la purga con los dedos.'],
    ['advertencia', 'No apriete en exceso el tornillo tensor (máximo 0,4 N·m). {MODIX}'],
    ['info', 'T1 es el cabezal secundario: en la interfaz aparece como **E1 Secondary** o herramienta 1. Asegúrese de cargar el detector de atascos del cabezal secundario, no el del principal. {MODIX}']
  ],
  cond: [
    'Impresora encendida y sin trabajos en curso.',
    'Carrete del secundario colocado con recorrido libre.',
    'Temperatura de impresión del material conocida.'
  ],
  pasos: [
    { t: 'Preparar el carrete del secundario', d: 'Coloque el carrete destinado a T1, sin nudos ni cruces, y corte la punta en bisel.', img: 'C110' },
    { t: 'Pasar el filamento por el detector secundario', d: 'Introduzca el filamento por el detector de atascos del cabezal secundario y empújelo por su tubo PTFE hasta el extrusor de T1. {MODIX}', img: 'E5' },
    { t: 'Verificar el tubo PTFE', d: 'Confirme que el tubo PTFE de 6 mm está asentado en el conector neumático del soporte del extrusor secundario. {MODIX}', img: 'C22' },
    { t: 'Insertar el filamento en el extrusor', d: 'Mueva la palanca e introduzca el filamento entre los engranajes del extrusor de T1.', img: 'C23' },
    { t: 'Ajustar la tensión', d: 'Apriete el tensor hasta el tope y aflójelo 1 a 2 vueltas (rígidos) o 3 a 4 vueltas (flexibles). {COMP}', img: 'C21' },
    { t: 'Calentar la boquilla de T1', d: 'Ajuste la temperatura activa de T1 a la del material y espere a que la alcance.', img: 'C81' },
    { t: 'Seleccionar la herramienta T1', d: 'En DWC haga clic en **E1 Secondary** (fondo celeste = seleccionada). En la pantalla, pulse la herramienta 1 hasta que quede resaltada en rojo. {MODIX}', img: 'C15' },
    { t: 'Extruir', d: 'Elija **100 mm** a **5 mm/s** y pulse **Extrude**. {MODIX}', img: 'C16' },
    { t: 'Comprobar la salida', d: 'Verifique que el filamento sale de forma continua por la boquilla de T1; si no sale, compruebe que los engranajes lo arrastran. {MODIX}', img: 'C34' },
    { t: 'Retirar la purga', d: 'Retire el filamento purgado con pinzas y deje la boquilla limpia.' }
  ],
  check: [
    'El filamento sale de forma continua por la boquilla de T1.',
    'El material de T1 corresponde al asignado en el laminador.',
    'No quedan restos de purga en la boquilla ni en la cama.'
  ],
  rel: ['cargar-t0', 'retirar-filamento', 'idex-auto-dual', 'diagnosticar-extrusion'],
  fuente: [
    { t: 'Modix — V4 Hotend tightening & Filament Loading', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' },
    { t: 'Modix — Electronic Box wiring IDEX (identificación E0/E1)', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' }
  ]
});

/* ---------- 5. Retirar filamento ---------- */
MDX.guia({
  id: 'retirar-filamento',
  t: 'Retirar el filamento',
  cap: 'filamento',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Descargar el filamento de un cabezal (T0 o T1) para cambiar de material o de color, o antes de un mantenimiento.',
  portada: 'C15',
  herr: ['Alicate de corte', 'Bolsa o caja hermética con desecante para guardar el carrete'],
  epp: ['Guantes térmicos'],
  av: [
    ['precaucion', 'Retire el filamento con la boquilla a temperatura de impresión del material cargado: tirar con la boquilla fría puede romper el filamento dentro del hotend.'],
    ['info', 'Durante una impresión, el cambio de filamento se hace con la macro **Filament change**, que pausa el trabajo, lleva el cabezal al frente izquierdo y descarga el filamento. {MODIX}']
  ],
  cond: ['Impresora encendida, sin trabajo en curso (o en pausa mediante la macro Filament change).'],
  pasos: [
    { t: 'Calentar la boquilla', d: 'Ajuste la temperatura activa del cabezal correspondiente a la temperatura de impresión del material cargado.', img: 'C81' },
    { t: 'Seleccionar la herramienta', d: 'Seleccione **E0 Primary** (T0) o **E1 Secondary** (T1) en DWC o en la pantalla táctil. {MODIX}', img: 'C16' },
    { t: 'Extruir unos milímetros', d: 'Extruya una pequeña cantidad para ablandar la punta del filamento dentro del hotend.', img: 'C14' },
    { t: 'Retraer o extraer', d: 'Use el botón **Retract** de la ventana de extrusión o, con la palanca abierta, tire del filamento con un movimiento firme y continuo.', img: 'C15' },
    { t: 'Abrir la palanca y sacar el filamento', d: 'Abra la palanca del extrusor y saque el filamento por el tubo PTFE y el detector de atascos.', img: 'C23' },
    { t: 'Cortar y asegurar el extremo', d: 'Corte la punta deformada y sujete el extremo del filamento en el carrete para que no se desenrolle.', img: 'C110' },
    { t: 'Guardar el carrete', d: 'Guarde el carrete en una bolsa sellada o caja hermética: todos los filamentos absorben humedad, y un filamento húmedo se rompe con facilidad y tiende a obstruir la boquilla. {MODIX}' }
  ],
  check: [
    'El extrusor y el tubo PTFE quedan sin filamento.',
    'La boquilla no gotea material.',
    'El carrete quedó guardado y protegido de la humedad.'
  ],
  rel: ['cargar-t0', 'cargar-t1', 'limpiar-boquillas'],
  fuente: [
    { t: 'Modix — V4 General Macros Guide (Filament change)', u: 'https://www.support.modix3d.com/v4-general-macros-guide/' },
    { t: 'Modix — Troubleshoot: Clog/Under Extrusion (filamento húmedo)', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { t: 'Modix — V4 Hotend tightening & Filament Loading', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' }
  ]
});

/* ---------- 6. Limpiar la cama ---------- */
MDX.guia({
  id: 'limpiar-cama',
  t: 'Limpiar la superficie de impresión (PEI)',
  cap: 'cama',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Desengrasar la lámina PEI de las tres placas de la cama para asegurar la adhesión de la primera capa.',
  portada: 'C4',
  herr: ['Toallas de papel', 'Alcohol isopropílico (IPA) de 90 % o más', 'Opcional: esponja abrasiva 3M 7445 o lana de acero 000/0000'],
  epp: ['Guantes de nitrilo', 'Gafas de seguridad'],
  av: [
    ['peligro', 'El IPA es inflamable y se evapora rápidamente. No lo aplique con la superficie caliente. {MODIX}'],
    ['advertencia', 'Evite que el IPA escurra por el borde de la cama hacia el calentador, los motores Z o los cables del eje Z. {MODIX}'],
    ['precaucion', 'El PETG puede adherirse de forma permanente a la PEI y dañarla. {MODIX}'],
    ['info', 'En caso de contacto con los ojos, enjuague con agua al menos 15 minutos y llame a un médico. {MODIX}']
  ],
  cond: ['Cama a temperatura ambiente.', 'Sin trabajo en curso; cabezales estacionados lejos de la zona a limpiar.'],
  pasos: [
    { t: 'Esperar a que la cama esté fría', d: 'La limpieza con IPA funciona mejor a temperatura ambiente; con la cama caliente el alcohol se evapora antes de desengrasar. {MODIX}' },
    { t: 'Preparar el material', d: 'Use toallas de papel y alcohol isopropílico de 90 % o más. Póngase guantes. {MODIX}', img: 'E309' },
    { t: 'Humedecer la toalla, no la cama', d: 'Aplique el IPA sobre la toalla y no directamente sobre la cama, para que no escurra hacia el calentador ni los cables.', img: 'C4' },
    { t: 'Limpiar placa por placa', d: 'La cama de la Meter está formada por tres placas de aluminio con lámina PEI. Limpie cada placa completa y las zonas cercanas a las juntas, sin enganchar los bordes de la lámina.', img: 'C68' },
    { t: 'Usar una alternativa si no hay IPA', d: 'Puede usar limpiavidrios, alcohol desnaturalizado o agua tibia con un poco de jabón para platos aplicados en una toalla; desengrasan menos que el IPA. **No use acetona**: daña la PEI y la vuelve quebradiza. {MODIX}', img: 'E310' },
    { t: 'Mejorar la adhesión si el problema persiste', d: 'Lije la superficie muy suavemente con una esponja 3M 7445 (grano 1200–1500) o lana de acero 000/0000, sin presionar. No use papel de lija. Después vuelva a limpiar con IPA. {MODIX}' },
    { t: 'Inspeccionar la lámina PEI', d: 'Revise rayones profundos, burbujas, bordes despegados o zonas dañadas. Modix recomienda reemplazar la PEI solo si el daño es severo o si la limpieza ya no recupera la adhesión. {MODIX}', img: 'E308' }
  ],
  check: [
    'Las tres placas quedan limpias, sin huellas ni grasa.',
    'No escurrió alcohol hacia el calentador, los motores ni los cables.',
    'Se registró en la bitácora cualquier daño visible de la PEI.'
  ],
  rel: ['primera-impresion', 'bed-leveling', 'apagar'],
  fuente: [
    { t: 'Modix — Maintenance (Print surface)', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'Modix — V4 Pre-printing checklist (Clean the bed)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' }
  ]
});

/* ---------- 7. Limpiar las boquillas ---------- */
MDX.guia({
  id: 'limpiar-boquillas',
  t: 'Limpiar las boquillas',
  cap: 'mant-hotends',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Retirar los restos de filamento de la punta de las boquillas de T0 y T1, detectar fugas y despejar obstrucciones simples.',
  portada: 'C188',
  herr: ['Cepillo de latón para boquillas', 'Pinzas', 'Filamento PLA para empujar o extracción en frío'],
  epp: ['Guantes térmicos', 'Gafas de seguridad'],
  av: [
    ['peligro', 'La boquilla y el bloque calefactor están a temperatura de impresión. Use guantes térmicos y no acerque la mano a la boquilla de la otra herramienta.'],
    ['advertencia', 'No golpee la boquilla ni el BLTouch con el cepillo: un heatbreak doblado aumenta la fricción y provoca subextrusión. {MODIX}'],
    ['info', 'Si se usa la macro **Allow cold extrusion** (extrusión por debajo de 160 °C) para la limpieza, se recomienda reiniciar la impresora al terminar para restablecer la protección. {ACP}']
  ],
  cond: ['Impresora encendida, sin trabajo en curso.', 'Cabezal estacionado al frente con la macro Move to the front.'],
  pasos: [
    { t: 'Calentar la boquilla', d: 'Caliente el cabezal a la temperatura de impresión del material cargado.', img: 'C78' },
    { t: 'Cepillar la punta', d: 'Con guantes térmicos, cepille la punta de la boquilla con el cepillo de latón hasta retirar todo el plástico adherido. {MODIX}', img: 'C188' },
    { t: 'Comprobar que no quedan restos', d: 'Una gota de filamento en la punta altera las calibraciones de Z y de la herramienta IDEX y puede hacer que la boquilla dañe la cama. {MODIX}', img: 'C169' },
    { t: 'Buscar fugas sobre el bloque calefactor', d: 'Si sale plástico por encima del bloque o por la rosca de la boquilla, la boquilla no sella contra el heatbreak: debe limpiarse el hotend y repetirse el apriete en caliente. {MODIX} {TEC}', img: 'C24' },
    { t: 'Revisar la funda de silicona', d: 'Compruebe que la funda de silicona del bloque calefactor está completa y bien colocada; retire el plástico acumulado sobre ella.', img: 'E226' },
    { t: 'Despejar una obstrucción empujando', d: 'Caliente el hotend por encima de la temperatura de impresión (la del material de mayor temperatura usado recientemente) y empuje PLA a mano por el extrusor hasta que salga de forma continua. {MODIX}', img: 'C147' },
    { t: 'Extracción en frío (cold pull)', d: 'Si la obstrucción persiste, Modix remite al procedimiento de extracción en frío: introducir filamento en caliente, dejar enfriar el hotend y tirar del filamento con rapidez para arrastrar las partículas. Las temperaturas dependen del material; siga el video de referencia citado por Modix. {MODIX} {COMP}', img: 'C93' },
    { t: 'Escalar si no se resuelve', d: 'Si la boquilla sigue obstruida, el técnico debe desarmar el hotend o cambiar la boquilla. Vea [Cambiar una boquilla](#/guia/cambiar-boquilla). {TEC}' },
    { t: 'Repetir en el otro cabezal', d: 'Repita la limpieza en T1 (o en T0) seleccionando la otra herramienta.' }
  ],
  check: [
    'Ambas boquillas sin plástico en la punta.',
    'Sin fugas por encima del bloque calefactor.',
    'Fundas de silicona en buen estado.',
    'El filamento sale de forma continua al extruir 100 mm a 5 mm/s.'
  ],
  rel: ['cambiar-boquilla', 'diagnosticar-extrusion', 'idex-auto-dual'],
  fuente: [
    { t: 'Modix — Troubleshoot: Clog/Under Extrusion (How to open a clog)', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { t: 'Modix — V4 Pre-printing checklist (Extruder check)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    { t: 'Modix — IDEX calibration tool – Calibration (limpieza de boquillas)', u: 'https://www.support.modix3d.com/idex-calibration-tool-calibration/' },
    { t: 'Video citado por Modix: Cold Pull (3D Printing Nerd)', u: 'https://www.youtube.com/watch?v=MGt8cnVIKW8' }
  ]
});

/* ---------- 8. Limpiar los extrusores ---------- */
MDX.guia({
  id: 'limpiar-extrusores',
  t: 'Limpiar e inspeccionar los extrusores',
  cap: 'mant-extrusores',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Mantener limpios los engranajes de arrastre de los extrusores Bondtech de T0 y T1, verificar la tensión y el recorrido del filamento.',
  portada: 'C108',
  herr: ['Cepillo de latón', 'Linterna', 'Llaves Allen (solo técnico, para los prisioneros)'],
  epp: ['Guantes de nitrilo'],
  av: [
    ['advertencia', 'Realice la limpieza con el equipo apagado y el hotend frío. Abrir el extrusor y revisar los prisioneros corresponde al técnico. {TEC}'],
    ['advertencia', 'No apriete en exceso el tornillo tensor: daña la tuerca y la palanca; el extrusor no está cubierto por la garantía. {MODIX}']
  ],
  cond: ['Filamento retirado del cabezal a revisar.', 'Impresora apagada y hotends por debajo de 50 °C.'],
  pasos: [
    { t: 'Retirar el filamento', d: 'Descargue el filamento del cabezal siguiendo [Retirar el filamento](#/guia/retirar-filamento).', img: 'C23' },
    { t: 'Apagar el equipo', d: 'Apague la impresora y espere a que los hotends se enfríen.', img: 'E111' },
    { t: 'Inspeccionar el engranaje de arrastre', d: 'Si los dientes del engranaje tienen filamento incrustado, límpielos con un cepillo de latón. {MODIX}', img: 'C108' },
    { t: 'Verificar la tensión', d: 'La tuerca pequeña del tornillo tensor debe quedar en el centro de la ventana transparente del extrusor (excepto con filamento flexible). {MODIX}', img: 'C151' },
    { t: 'No sobreapretar el tensor', d: 'Apriete solo hasta que el filamento no patine (como máximo 0,4 N·m). {MODIX}', img: 'E239' },
    { t: 'Revisar la entrada del PTFE', d: 'El tubo PTFE debe entrar hasta el fondo para que el filamento quede centrado sobre el engranaje. {MODIX}', img: 'C150' },
    { t: 'Revisar el recorrido del PTFE', d: 'Compruebe que los tubos PTFE no están enredados, doblados ni con ángulos cerrados que aumenten la fricción. {MODIX}', img: 'C98' },
    { t: 'Prisionero del engranaje (técnico)', d: 'El prisionero del engranaje debe apretarse sobre la cara plana del eje del motor. Requiere abrir el extrusor. {MODIX} {TEC}', img: 'C149' },
    { t: 'Alineación de los engranajes (técnico)', d: 'Modix indica verificar cada tres meses que los engranajes del extrusor estén alineados, según el manual de ensamblaje del cabezal. {MODIX} {TEC}', img: 'E235' },
    { t: 'Comprobar el ventilador del disipador', d: 'Al volver a encender y calentar, el ventilador del disipador debe girar; con la placa Duex se activa por encima de unos 45 °C. {MODIX}', img: 'C109' }
  ],
  check: [
    'Engranajes sin restos de filamento.',
    'Tuerca del tensor en el centro de la ventana.',
    'PTFE insertado hasta el fondo y sin dobleces.',
    'Ventilador del disipador funcionando.'
  ],
  rel: ['retirar-filamento', 'cargar-t0', 'diagnosticar-extrusion', 'mant-trimestral'],
  fuente: [
    { t: 'Modix — V4 Pre-printing checklist (Extruder check)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    { t: 'Modix — Troubleshoot: Clog/Under Extrusion (Extruder related issues)', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { t: 'Modix — V4 Hotend tightening & Filament Loading (tensor)', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' },
    { t: 'Modix — Maintenance (Mechanical check)', u: 'https://www.support.modix3d.com/maintenance/' }
  ]
});

/* ---------- 9. Husillos de bolas del eje Z ---------- */
MDX.guia({
  id: 'lubricar-husillos',
  t: 'Limpiar y lubricar los husillos de bolas del eje Z',
  cap: 'mant-husillos',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Limpiar y lubricar los cuatro husillos de bolas TBI SFU1204 que suben y bajan la cama, y revisar sus rodamientos y poleas.',
  portada: 'C8',
  herr: ['Aceite Mobil Vactra Oil No. 2 SLC (suministrado por Modix)', 'Paños sin pelusa', 'Linterna', 'Hoja de seguridad (MSDS) del aceite'],
  epp: ['Guantes de nitrilo', 'Gafas de seguridad'],
  av: [
    ['advertencia', 'No retire la tuerca del husillo ni deje que se salga: se pierden las bolas y el husillo queda inutilizado. {MODIX}'],
    ['advertencia', 'No gire el husillo con la mano sobre la zona roscada. Si hay que girarlo manualmente, se hace con el equipo apagado y desde la polea grande inferior. {MODIX}'],
    ['precaucion', 'Mantenga las manos fuera de la cama y de los husillos mientras el eje Z se mueve.'],
    ['info', 'Frecuencia de Modix: cada tres meses, o antes si hay ruido de rozamiento, problemas de nivelación de la cama o corrosión visible. {MODIX} Por la humedad y el polvo del clima de Panamá se propone además una inspección visual mensual. {ACP}'],
    ['nota', 'Tarea para un operador capacitado en mantenimiento. Lea la hoja de seguridad (MSDS) del aceite antes de usarlo. {MODIX}']
  ],
  cond: ['Sin trabajo en curso y con la cama fría.', 'Ejes referenciados (homing) para poder mover Z desde la interfaz.', 'Material de limpieza y aceite a mano.'],
  pasos: [
    { t: 'Identificar los cuatro husillos', d: 'La Meter tiene cuatro husillos de bolas TBI SFU1204 (12 mm de diámetro, paso 4 mm), uno en cada esquina, accionados por los motores **Z-F-L** (delantero izquierdo), **Z-B-L** (trasero izquierdo), **Z-B-R** (trasero derecho) y **Z-F-R** (delantero derecho). {MODIX}', img: 'E45' },
    { t: 'Distinguir husillo y guía lineal', d: 'El husillo es el tornillo con tuerca de bolas que convierte el giro del motor en movimiento vertical. No lo confunda con las guías lineales HIWIN (rieles con patines), que tienen su propia [guía de mantenimiento](#/guia/limpiar-guias).', img: 'E397' },
    { t: 'Inspeccionar', d: 'Con linterna, busque aceite viejo oscurecido, polvo pegado o puntos de corrosión, y escuche si hay ruido de rozamiento al mover Z. Cualquiera de estos signos indica que hay que limpiar y lubricar. {MODIX}', img: 'C36' },
    { t: 'Limpiar el husillo', d: 'Con un paño sin pelusa, retire el aceite viejo, la suciedad y el polvo a lo largo de todo el husillo accesible. {MODIX} No use solventes agresivos ni dirija aire comprimido hacia la tuerca. {ACP}' },
    { t: 'Aplicar el aceite', d: 'Aplique unas gotas de Mobil Vactra Oil No. 2 SLC en la interfaz entre la tuerca y el husillo. {MODIX}', img: 'C8' },
    { t: 'Distribuir el aceite', d: 'Mueva el eje Z por todo su recorrido, hacia arriba y hacia abajo, desde la pantalla o desde DWC para repartir el aceite a lo largo del husillo. {MODIX}', img: 'C79' },
    { t: 'Retirar el exceso', d: 'Limpie el exceso de aceite en la parte superior e inferior del husillo para que no atrape polvo ni gotee sobre la cama. {MODIX}' },
    { t: 'Revisar rodamientos y poleas', d: 'Verifique que los prisioneros de los rodamientos (pillow bearings) y de la polea de 40 dientes de cada husillo están apretados, y que el rodamiento inferior está alineado y no queda inclinado, porque puede doblar el husillo. {MODIX}', img: 'E401' },
    { t: 'Repetir en las cuatro esquinas', d: 'Realice la limpieza y la lubricación en los cuatro husillos, aunque solo uno presente síntomas.' },
    { t: 'Comprobar el resultado', d: 'Si había problemas de nivelación, ejecute [la inclinación de cama](#/guia/bed-tilt) y [la compensación de la cama](#/guia/bed-leveling) y revise el mapa de alturas.', img: 'C41' },
    { t: 'Registrar', d: 'Anote la fecha, el lubricante usado y lo observado en la [bitácora](#/bitacora); el [calendario](#/calendario) calcula la próxima fecha.' }
  ],
  check: [
    'Los cuatro husillos quedaron limpios y con una película fina de aceite.',
    'Sin exceso de aceite en los extremos.',
    'El eje Z se mueve sin ruidos ni tirones en todo su recorrido.',
    'Prisioneros de rodamientos y poleas apretados.',
    'Registro hecho en la bitácora.'
  ],
  rel: ['limpiar-guias', 'mant-trimestral', 'bed-tilt', 'bed-leveling'],
  fuente: [
    { t: 'Modix — Maintenance (Ballscrews)', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'Modix — V4 Automatic Tilt Calibration (giro manual por la polea)', u: 'https://www.support.modix3d.com/v4-automatic-tilt-calibration/' },
    { t: 'Modix — Pulley and belt checks (Z axis motion pulleys)', u: 'https://www.support.modix3d.com/pulley-and-belt-checks/' },
    { t: 'Modix — Electronic Box wiring IDEX (nombres de los motores Z)', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' }
  ]
});

/* ---------- 10. Guías lineales ---------- */
MDX.guia({
  id: 'limpiar-guias',
  t: 'Limpiar y lubricar las guías lineales',
  cap: 'mant-guias',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Limpiar y lubricar las guías lineales HIWIN MGW9H de los ejes X, Y/U y Z, y detectar desgaste o resistencia al movimiento.',
  portada: 'C6',
  herr: ['Aceite Mobil Vactra Oil No. 2 SLC', 'Paños sin pelusa', 'Linterna'],
  epp: ['Guantes de nitrilo', 'Gafas de seguridad'],
  av: [
    ['advertencia', 'No deje que un patín (bloque) salga del riel: las bolas se pierden. {MODIX}'],
    ['advertencia', 'Mover los ejes a mano hace que los motores funcionen como generadores y devuelvan corriente a la electrónica. Si debe moverlos manualmente, hágalo con el equipo apagado y muy despacio. {MODIX}'],
    ['info', 'Modix indica tener instaladas las protecciones del riel antes del mantenimiento; su identificación en el equipo de la ACP es {VERIFICAR}.']
  ],
  cond: ['Sin trabajo en curso; cama y hotends fríos.', 'MSDS del aceite leída.'],
  pasos: [
    { t: 'Identificar las guías', d: 'Las guías lineales son rieles HIWIN MGW9H con patines de bolas recirculantes: rieles X sobre los que se desplaza la viga, el riel Y/U de la viga por el que se mueven los cabezales T0 y T1, y los rieles Z. El número exacto de rieles Z del equipo es {VERIFICAR}. {MODIX}', img: 'E364' },
    { t: 'Identificar cuándo lubricar', d: 'Lubrique si hay ruido de rozamiento, si pasaron tres meses desde la última lubricación, si se repiten desplazamientos de capa o si hay puntos de corrosión. {MODIX}', img: 'C140' },
    { t: 'Asegurar el patín', d: 'Antes de limpiar, verifique que el patín no pueda salir del riel por ninguno de sus extremos. Durante el ensamblaje se usan topes como el de la imagen. {MODIX}', img: 'E363' },
    { t: 'Limpiar el riel', d: 'Retire del riel el aceite viejo, la suciedad y el polvo con un paño sin pelusa. {MODIX}' },
    { t: 'Aplicar el aceite', d: 'Aplique unas gotas de aceite a lo largo del riel. {MODIX}', img: 'C6' },
    { t: 'Mover el patín', d: 'Mueva el patín hacia adelante y hacia atrás sobre el riel aceitado para distribuir el lubricante. Si lo hace a mano, con el equipo apagado y despacio. {MODIX}' },
    { t: 'Retirar el exceso', d: 'Limpie el aceite sobrante para que no acumule polvo. {MODIX}' },
    { t: 'Revisar los tornillos del riel', d: 'Compruebe que los tornillos que fijan el riel al perfil están apretados; un riel flojo puede causar desplazamientos de capa. {MODIX}', img: 'C140' },
    { t: 'Comprobar el movimiento', d: 'Al mover el eje, el patín debe desplazarse sin puntos duros, ruidos ni holgura perceptible. Si hay resistencia o juego, informe al técnico. {TEC}' },
    { t: 'Registrar', d: 'Anote la tarea en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Rieles limpios, con una película fina de aceite y sin exceso.',
    'Patines deslizan sin ruido ni puntos duros.',
    'Tornillos de los rieles apretados.',
    'Registro hecho en la bitácora.'
  ],
  rel: ['lubricar-husillos', 'revisar-correas', 'mant-trimestral'],
  fuente: [
    { t: 'Modix — Maintenance (Linear rails)', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'Modix — Timing belts IDEX (aviso sobre mover ejes sin energía)', u: 'https://www.support.modix3d.com/timing-belts-idex/' },
    { t: 'Modix — Troubleshoot: Layer shift', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/' }
  ]
});

/* ---------- 11. Correas y poleas ---------- */
MDX.guia({
  id: 'revisar-correas',
  t: 'Revisar correas y poleas',
  cap: 'mant-correas',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Comprobar el estado y la tensión de las correas GT2 de 9 mm de los ejes X e Y/U, y el apriete de las poleas de los motores y de los husillos.',
  portada: 'E323',
  herr: ['Llaves Allen', '≈500 g de peso (por ejemplo, 50 tuercas en T M5 de perfil 4040 en una bolsa)', 'Gancho en S (suministrado)', 'Regla', 'Fijador de roscas azul (opcional)'],
  epp: ['Guantes de trabajo'],
  av: [
    ['advertencia', 'No tense las correas en exceso: puede doblar el eje del motor. El cabezal debe poder moverse con facilidad a mano. {MODIX}'],
    ['advertencia', 'Mover los ejes a mano genera corriente hacia la electrónica: hágalo con el equipo apagado y despacio. {MODIX}']
  ],
  cond: ['Impresora apagada y fría.', 'Acceso a los motores X, Y y Z.'],
  pasos: [
    { t: 'Inspeccionar las correas', d: 'Revise toda la longitud de cada correa: dientes completos, sin grietas, deshilachado, cortes ni brillo por rozamiento. Las correas son GT2 de 9 mm reforzadas con fibra de vidrio: 2 de 4 m en X y 1 de 4 m por cabezal en Y. {MODIX}', img: 'E325' },
    { t: 'Verificar que la correa no roce', d: 'Mueva lentamente el eje hasta sus extremos (adelante, atrás, izquierda y derecha) y compruebe que la correa no toca las poleas ni otros componentes. Los extremos cortados deben dejar unos milímetros para sujetarlos con pinzas. {MODIX}', img: 'E166' },
    { t: 'Poleas de los motores X', d: 'Las dos poleas de 20 dientes deben estar apretadas y uno de sus prisioneros debe asentar sobre la **cara plana** del eje. Si no es así, gire la polea hasta la cara plana y apriete; puede usar una gota de fijador azul. {MODIX}', img: 'E168' },
    { t: 'Polea del motor Y', d: 'La polea del motor Y va montada al revés que la de X; si está mal orientada, la correa roza otros componentes. Uno de los prisioneros debe apoyar en la cara plana. {MODIX}', img: 'E170' },
    { t: 'Poleas y rodamientos de Z', d: 'En la Meter las poleas de los motores Z llevan los prisioneros hacia arriba. Verifique además los prisioneros de los rodamientos y de la polea de 40 dientes de cada husillo. {MODIX}', img: 'E172' },
    { t: 'Preparar la medición de tensión X', d: 'Ponga unos 500 g en una bolsa (50 tuercas en T M5 de 4040 o un peso similar) y cuélguela con el gancho de la correa X, con la viga en el centro de la impresora. {MODIX}', img: 'E322' },
    { t: 'Medir la flecha de las correas X', d: 'Mida la distancia de la correa al perfil o soporte: entre **30 y 45 mm** es correcto, y debe ser similar en las dos correas X. Una diferencia grande afecta la precisión en Y durante las aceleraciones. {MODIX}', img: 'E323' },
    { t: 'Comprobar la correa Y de cada cabezal', d: 'La correa Y debe estar tensa, sin pandeo, pero permitiendo mover el cabezal con facilidad. En IDEX hay dos correas Y: la inferior para el cabezal principal y la superior para el secundario. {MODIX}', img: 'E338' },
    { t: 'Ajustar la tensión X (técnico)', d: 'La tensión X se ajusta con el tornillo M4 que atraviesa el perfil 4040 Z hacia los soportes del tensor X. Iguale ambas correas. {MODIX} {TEC}', img: 'E330' },
    { t: 'Ajustar la tensión Y (técnico)', d: 'Apriete el perno M4 del soporte del motor Y empujando el motor en sus ranuras; al lograr la tensión, apriete los 4 tornillos M3 del soporte y afloje el M5 que se apretó, para no doblar el soporte. {MODIX} {TEC}' },
    { t: 'Verificar después del ajuste', d: 'Mueva el cabezal lentamente a mano, haga el homing y una impresión de prueba. Si se ajustó Y o U, repita la [calibración XY de IDEX](#/guia/idex-xy) o la [calibración con la herramienta IDEX](#/guia/idex-auto-dual). {ACP}' }
  ],
  check: [
    'Correas sin daños y sin roces en los extremos del recorrido.',
    'Flecha X entre 30 y 45 mm con 500 g, similar en ambas correas.',
    'Correas Y sin pandeo y sin exceso de tensión.',
    'Prisioneros de poleas sobre la cara plana y apretados.',
    'Homing e impresión de prueba correctos.'
  ],
  rel: ['limpiar-guias', 'mant-trimestral', 'idex-xy'],
  fuente: [
    { t: 'Modix — Pulley and belt checks', u: 'https://www.support.modix3d.com/pulley-and-belt-checks/' },
    { t: 'Modix — Timing belts IDEX', u: 'https://www.support.modix3d.com/timing-belts-idex/' },
    { t: 'Modix — Maintenance (Mechanical check)', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'Video Modix Support: correa Y en IDEX', u: 'https://www.youtube.com/watch?v=n99np9Io7nY' }
  ]
});

/* ---------- 12. Calibrar BLTouch ---------- */
MDX.guia({
  id: 'calibrar-bltouch',
  t: 'Calibrar la altura del BLTouch',
  cap: 'bltouch',
  nivel: 'Avanzado',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Ajustar la altura del soporte del BLTouch con la plantilla de calibración para que el sensor detecte la cama antes de que la boquilla la toque.',
  portada: 'C28',
  herr: ['Plantilla de calibración (multiherramienta Modix o plantilla del BLTouch)', 'Llave Allen para los tornillos del soporte', 'Hoja de papel doblada'],
  epp: ['Gafas de seguridad'],
  av: [
    ['peligro', 'Durante esta calibración algunas protecciones están desactivadas: si ordena subir la cama 25 mm, subirá 25 mm aunque solo necesitara 0,2 mm. Si pulsa un botón equivocado, apague la impresora de inmediato y reinicie el proceso. {MODIX}'],
    ['advertencia', 'Mantenga la mano sobre el botón de paro: STOP arriba a la izquierda en la pantalla o el paro de emergencia arriba a la derecha en DWC. Si el BLTouch se activa y la cama no se detiene, pulse el paro de emergencia y consulte con soporte. {MODIX}'],
    ['info', 'Al hacer la calibración por primera vez puede aparecer varias veces «Error: M375: Height map file heightmap.csv not found». No es un problema: el archivo se crea en la compensación de cama. {MODIX}']
  ],
  cond: ['BLTouch con el pin retraído y LED rojo fijo en reposo.', 'Placas de la cama posicionadas de modo que el BLTouch no quede fuera de ellas.', 'Una sola interfaz (pantalla o DWC) durante todo el proceso.'],
  pasos: [
    { t: 'Comprobar el BLTouch', d: 'En reposo el pin debe estar retraído y el LED rojo fijo. Si el pin está desplegado y el LED apagado, reinicie y verifique que el pin sube y baja al arrancar. Un LED azul o rojo intermitente puede indicar un problema de cableado. {MODIX}', img: 'C107' },
    { t: 'Ejecutar la macro Probe Calibration', d: 'En Macros › Commissioning, haga clic en **Probe Calibration** y confirme. {MODIX}', img: 'C31' },
    { t: 'Bajar el soporte del sensor', d: 'Aparece «Probe deployed. Verify it is lower than the nozzle». Afloje los tornillos del soporte, deslícelo hasta abajo, apriételos ligeramente y pulse OK para que la boquilla no choque durante el homing. {MODIX}', img: 'C32' },
    { t: 'Observar el homing', d: 'La impresora referencia X, Y y luego Z. Verifique que el pin del BLTouch está desplegado y que la cama se detiene cuando el pin la toca. {MODIX}' },
    { t: 'Colocar la plantilla', d: 'Aparece «Place the jig beneath the probe and adjust the Z height until the nozzle almost touches the bed». Afloje los tornillos del soporte del BLTouch. {MODIX}', img: 'C27' },
    { t: 'Ubicar la plantilla bajo el sensor', d: 'Coloque la plantilla bajo el sensor con el pin dentro del agujero de calibración. El destornillador de la imagen señala el agujero. {MODIX}', img: 'C25' },
    { t: 'Subir la cama en pasos pequeños', d: 'Use los botones de movimiento con valores negativos para reducir la distancia, en pasos de 0,5 mm. Al tocar la plantilla, el sensor debe levantar suavemente el soporte. {MODIX}', img: 'C28' },
    { t: 'Detenerse a ~0,2 mm', d: 'Deténgase cuando la boquilla casi toque la cama: unos 0,2 mm, el espesor de una hoja de papel doblada. Pulse OK. {MODIX}', img: 'C30' },
    { t: 'Apretar el soporte', d: 'Apriete los tornillos del soporte del sensor y compruebe que queda vertical y recto. Pulse OK. {MODIX}', img: 'E243' },
    { t: 'Verificar el lado izquierdo', d: 'La boquilla se desplaza al lado izquierdo: compruebe que la boquilla y el BLTouch quedan sobre las placas de la cama; si no, ajuste la posición de las placas. {MODIX}', img: 'C11' },
    { t: 'Verificar el lado derecho', d: 'La boquilla se desplaza al lado derecho: haga la misma comprobación. La calibración del BLTouch queda completa. {MODIX}', img: 'C12' },
    { t: 'Continuar con el Z offset', d: 'Cada vez que cambia la posición del BLTouch hay que repetir la calibración del Z offset. Continúe con [Ajustar el Z offset](#/guia/z-offset) o con la [calibración IDEX](#/guia/idex-auto-dual). {MODIX}' }
  ],
  check: [
    'Con el pin desplegado, el BLTouch queda por debajo de la boquilla.',
    'Con el pin retraído, el BLTouch queda por encima de la boquilla.',
    'Soporte apretado, vertical y recto.',
    'Boquilla y BLTouch sobre las placas en los extremos izquierdo y derecho.'
  ],
  rel: ['z-offset', 'bed-tilt', 'idex-auto-dual', 'verificar-finales'],
  fuente: [
    { t: 'Modix — V4 BLTouch Probe Calibration', u: 'https://www.support.modix3d.com/v4-bltouch-probe-calibration/' },
    { t: 'Modix — V4 Printer commissioning (comprobaciones del BLTouch)', u: 'https://www.support.modix3d.com/v4-printer-comissioning/' },
    { t: 'Video Modix Support: probe', u: 'https://www.youtube.com/watch?v=x6orQg2ouds' },
    { t: 'Duet3D — BLTouch troubleshooting', u: 'https://docs.duet3d.com/User_manual/Troubleshooting/BLTouch_troubleshooting' }
  ]
});

/* ---------- 13. Bed Tilt ---------- */
MDX.guia({
  id: 'bed-tilt',
  t: 'Calibrar la inclinación de la cama (Bed Tilt)',
  cap: 'calibracion',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado (hasta 10 ciclos de sondeo)',
  obj: 'Nivelar mecánicamente la cama ajustando los cuatro motores Z de forma automática con la macro de Modix (Automatic Tilt Calibration).',
  portada: 'C36',
  herr: ['Ninguna (la corrección manual previa corresponde al técnico)'],
  epp: ['Guantes térmicos si se trabaja con la cama caliente'],
  av: [
    ['advertencia', 'Si es la primera vez o la cama está muy inclinada, compruebe antes que las cuatro esquinas están a menos de 1 mm entre sí. Con más de 5 mm de diferencia se puede dañar el cabezal. {MODIX}'],
    ['advertencia', 'Si el cabezal parece que va a chocar con la cama por una inclinación severa, apague la impresora de inmediato. {MODIX}'],
    ['info', 'Bed Tilt (inclinación) no es lo mismo que Bed Leveling o compensación: la inclinación corrige la cama moviendo los motores Z; la compensación mide el mapa de alturas y lo corrige durante la impresión. Esta guía va antes de [la compensación](#/guia/bed-leveling).']
  ],
  cond: ['BLTouch calibrado y Z offset ajustado.', 'Una sola interfaz (pantalla o DWC) de principio a fin: no comparten los ajustes. {MODIX}'],
  pasos: [
    { t: 'Comprobar las esquinas', d: 'Mida o compare la altura de las cuatro esquinas: deben estar a menos de 1 mm entre sí antes de la primera calibración automática. {MODIX}' },
    { t: 'Corrección manual previa (técnico)', d: 'Si hace falta corregir, apague la impresora y gire el husillo desde la **polea grande inferior**. Nunca gire el husillo con la mano sobre la zona roscada. {MODIX} {TEC}', img: 'C36' },
    { t: 'Verificar las placas de la cama', d: 'El BLTouch debe quedar sobre las placas de aluminio durante todo el proceso; si una placa está desplazada, el sensor puede quedar fuera de la cama. {MODIX}', img: 'C12' },
    { t: 'Calentar la cama', d: 'Caliente la cama a la temperatura de impresión para que la calibración refleje la forma de la cama caliente. {MODIX}' },
    { t: 'Abrir la macro', d: 'Vaya a **Macros › Calibration Macros › tilt calibration**. {MODIX}', img: 'C39' },
    { t: 'Confirmar el inicio', d: 'Aparece «Do you want to run Tilt Calibration?». Pulse **YES**. {MODIX}', img: 'C37' },
    { t: 'Seguir los ciclos', d: 'La impresora hace el homing y ejecuta hasta 10 ciclos. En cada ciclo informa cuánto se ajustaron las esquinas. Cuando quedan dentro de la tolerancia, la calibración termina. {MODIX}', img: 'C38' },
    { t: 'Si no termina en 10 ciclos', d: 'Puede reiniciar el proceso, pero antes investigue la causa (placas desplazadas, BLTouch, husillos). Si no la encuentra, consulte con el técnico o con soporte de Modix. {MODIX} {TEC}' },
    { t: 'Continuar con la compensación', d: 'Continúe con [la compensación de la cama](#/guia/bed-leveling).' }
  ],
  check: [
    'La macro terminó dentro de los 10 ciclos.',
    'El BLTouch no salió de las placas durante el sondeo.',
    'No hubo contacto de la boquilla con la cama.'
  ],
  rel: ['bed-leveling', 'calibrar-bltouch', 'lubricar-husillos'],
  fuente: [
    { t: 'Modix — V4 Automatic Tilt Calibration', u: 'https://www.support.modix3d.com/v4-automatic-tilt-calibration/' },
    { t: 'Duet3D — Bed levelling using multiple independent Z motors', u: 'https://docs.duet3d.com/User_manual/Connecting_hardware/Z_probe_auto_levelling' }
  ]
});

/* ---------- 14. Bed Leveling / compensación ---------- */
MDX.guia({
  id: 'bed-leveling',
  t: 'Realizar la compensación de la cama (Bed Leveling)',
  cap: 'calibracion',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: '≈30 min de calentamiento + 10 a 30 min de sondeo (Modix)',
  obj: 'Crear el mapa de alturas (heightmap.csv) de la cama con la macro Bed Compensation de Modix para que el firmware compense las pequeñas diferencias de altura durante las primeras capas.',
  portada: 'C42',
  herr: ['Ninguna (el ajuste de las juntas entre placas corresponde al técnico)'],
  epp: ['Guantes térmicos'],
  av: [
    ['advertencia', 'Realice la calibración completa desde una sola interfaz (pantalla o DWC): no comparten los ajustes. {MODIX}'],
    ['info', 'Repita la compensación para temperaturas de impresión distintas: el aluminio cambia de forma con la temperatura. {MODIX}']
  ],
  cond: ['Inclinación de la cama calibrada ([Bed Tilt](#/guia/bed-tilt)).', 'Placas limpias y sin objetos sobre la cama.'],
  pasos: [
    { t: 'Calentar la cama', d: 'Caliente la cama a la temperatura de impresión y deje unos **30 minutos** para que el calor sea uniforme. Para la primera calibración Modix sugiere 65 °C (PLA). {MODIX}', img: 'E158' },
    { t: 'Abrir la macro Bed Compensation', d: 'En la pestaña de macros, carpeta de calibración, haga clic en **Bed Compensation**. {MODIX}', img: 'C47' },
    { t: 'Confirmar', d: 'Aparece «Do you want to run Bed Compensation?». Pulse **YES** y luego OK. {MODIX}', img: 'C50' },
    { t: 'Esperar el sondeo', d: 'La impresora sondea la cama durante 10 a 30 minutos según el modelo. No toque la cama ni los ejes. {MODIX}', img: 'C49' },
    { t: 'Fin del sondeo', d: 'Al terminar, la impresora hace el homing sin mostrar mensaje. El mapa queda guardado en heightmap.csv y activado automáticamente. {MODIX}', img: 'C51' },
    { t: 'Revisar el mapa de alturas', d: 'En la pestaña **Height Map** pase el ratón sobre los puntos para ver su altura. El origen del gráfico es la esquina delantera izquierda real. Una diferencia total de unos 0,4 mm es un buen valor. {MODIX}', img: 'C42' },
    { t: 'Si la diferencia es grande', d: 'Si la diferencia entre las cuatro esquinas supera 2 mm, repita la [inclinación de la cama](#/guia/bed-tilt) (varias veces si hace falta) y vuelva a hacer la compensación. {MODIX}', img: 'C48' },
    { t: 'Revisar las juntas entre placas (técnico)', d: 'La cama de la Meter está formada por varias placas. Si el mapa muestra un hundimiento parejo en una junta, se levantan las placas con tornillos M3 de 25 mm en los perfiles roscados 2020/2040 bajo la junta, sin apretar de más para no crear una loma. La junta debe quedar plana al tacto. {MODIX} {TEC}', img: 'C45' },
    { t: 'Validar con la impresión de prueba', d: 'Imprima el patrón de validación de compensación de Modix para la METER: las líneas deben adherirse a la cama y despegarse con facilidad. Vea [Ejecutar la primera impresión](#/guia/primera-impresion). {MODIX}', img: 'C68' }
  ],
  check: [
    'heightmap.csv generado y visible en la pestaña Height Map.',
    'Diferencia entre esquinas menor de 2 mm.',
    'Juntas entre placas sin escalones.',
    'Patrón de validación adherido de forma uniforme.'
  ],
  rel: ['bed-tilt', 'z-offset', 'primera-impresion', 'limpiar-cama'],
  fuente: [
    { t: 'Modix — V4 Auto Bed Compensation', u: 'https://www.support.modix3d.com/v4-auto-bed-compensation/' },
    { t: 'Modix — V4 Test Print & Bed Compensation Test', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/' },
    { t: 'Duet3D — Mesh bed compensation', u: 'https://docs.duet3d.com/User_manual/Connecting_hardware/Z_probe_mesh_bed' }
  ]
});

/* ---------- 15. Z offset ---------- */
MDX.guia({
  id: 'z-offset',
  t: 'Ajustar el Z offset (método manual)',
  cap: 'calibracion',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Definir la altura de impresión de la boquilla principal respecto al BLTouch con la macro Z-offset Calibration de Modix y una hoja de papel o una galga.',
  portada: 'C154',
  herr: ['Hoja de papel doblada o galga de espesores (por ejemplo, 0,25 mm)', 'Cepillo de latón'],
  epp: ['Guantes térmicos'],
  av: [
    ['peligro', 'Un valor negativo significa que el pin desplegado queda más alto que la boquilla: la boquilla chocará contra la cama. Vuelva a [calibrar el BLTouch](#/guia/calibrar-bltouch). {MODIX}'],
    ['info', 'Repita el Z offset si cambia la temperatura de impresión en más de 15 °C o si se cambia la boquilla o la posición del BLTouch. {MODIX}'],
    ['nota', 'Para el cabezal secundario y el desfase entre T0 y T1 se usa la [calibración IDEX](#/guia/idex-auto-dual). Modix también ofrece calibraciones automáticas de Z offset con el puck (macro Primary Auto-Z, cama apagada). {MODIX}']
  ],
  cond: ['BLTouch verificado: al encender despliega y retrae el pin y queda con LED rojo fijo. {MODIX}', 'Una sola interfaz durante todo el proceso.'],
  pasos: [
    { t: 'Verificar el BLTouch', d: 'Apague y encienda la impresora y observe que el BLTouch despliega y retrae el pin. LED rojo fijo = normal; rojo intermitente = error: revise antes de continuar. {MODIX}', img: 'E207' },
    { t: 'Calentar y limpiar la boquilla', d: 'Modix recomienda hacer la calibración con la boquilla a temperatura de impresión. Limpie cualquier resto de filamento: una gota en la punta da una medida errónea. {MODIX}', img: 'C169' },
    { t: 'Indicar el espesor de la galga (opcional)', d: 'Clic derecho sobre la macro **Z-offset Calibration** › editar. Cambie `var probing_tool = 0.000` por el espesor usado, por ejemplo `var probing_tool = 0.25`, y guarde. {MODIX}', img: 'C159' },
    { t: 'Ejecutar la macro', d: 'Haga clic en **Z-offset Calibration** (carpeta de calibración) y responda **YES** a «Do you want to run Z-offset Calibration?». {MODIX}', img: 'C158' },
    { t: 'Colocar el papel o la galga', d: 'El cabezal se mueve al frente izquierdo y pide colocar una hoja bajo la boquilla y subir la cama hasta notar una ligera fricción. {MODIX}', img: 'C154' },
    { t: 'Subir la cama en pasos pequeños', d: 'Use los botones de movimiento en pasos pequeños hasta que la boquilla roce el papel o la galga. {MODIX}', img: 'C155' },
    { t: 'Con galga de espesores', d: 'Con galga, la fricción debe sentirse igual al deslizarla bajo la boquilla. {MODIX}', img: 'C157' },
    { t: 'Retirar y confirmar', d: 'Retire el papel o la galga y pulse OK. El cabezal se desplaza un poco para que el BLTouch sondee en el mismo punto. {MODIX}' },
    { t: 'Leer el resultado', d: 'En la consola aparece el valor guardado (se suma el espesor de la galga). Valores esperados: **entre 1 y 3 mm**. Fuera de ese rango, algo salió mal: vuelva a la calibración del BLTouch. {MODIX}', img: 'C161' },
    { t: 'Repetir la primera vez', d: 'Si es la primera calibración, repítala varias veces: los valores deben quedar dentro de 0,2 mm entre sí. {MODIX}' },
    { t: 'Verificar el archivo', d: 'En **System › config_probe.g**, el valor de `G31 ... Z` debe coincidir con el de la consola; si no coincide, repita la calibración. {MODIX}', img: 'C162' },
    { t: 'Ajuste fino (técnico)', d: 'Regla de Modix: subir la boquilla = restar; bajar la boquilla = sumar. Para acercarla 0,1 mm, Z2.694 pasa a Z2.794. Guarde y vuelva a hacer el homing. Haga antes un [respaldo](#/guia/respaldo). {MODIX} {TEC}' }
  ],
  check: [
    'Valor de Z offset entre 1 y 3 mm.',
    'Valor en config_probe.g igual al de la consola.',
    'Repeticiones dentro de 0,2 mm.',
    'Primera capa correcta en la impresión de prueba.'
  ],
  rel: ['calibrar-bltouch', 'idex-auto-dual', 'primera-impresion', 'respaldo'],
  fuente: [
    { t: 'Modix — V4 Manual Z-Offset Calibration', u: 'https://www.support.modix3d.com/v4-manual-z-offset-calibration/' },
    { t: 'Modix — V4 Automatic Z-Offset Calibration', u: 'https://www.support.modix3d.com/v4-automatic-z-offset-calibration/' },
    { t: 'Modix — V4 Z-Offset (selección de método)', u: 'https://www.support.modix3d.com/v4-z-offset/' },
    { t: 'Video Modix Support: Z offset', u: 'https://www.youtube.com/watch?v=E3G-AXtD7oE' }
  ]
});

/* ---------- 16. PID ---------- */
MDX.guia({
  id: 'pid-hotend',
  t: 'Ajustar el PID de los hotends',
  cap: 'calibracion',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: '≈10 min por hotend (Modix)',
  obj: 'Determinar los parámetros de control de temperatura de T0 (E0) y T1 (E1) con las macros PID de Modix para evitar oscilaciones y fallos de calentamiento.',
  portada: 'C86',
  herr: ['Ninguna'],
  epp: ['Guantes térmicos'],
  av: [
    ['peligro', 'No deje la impresora sin supervisión durante el ajuste: algunas protecciones de calentamiento quedan desactivadas para completar el proceso. {MODIX}'],
    ['info', 'Al terminar, el firmware puede sugerir copiar parámetros en config.g. Modix indica ignorar ese mensaje: los valores se guardan automáticamente. {MODIX}']
  ],
  cond: [
    'Estado «listo para imprimir»: filamento cargado, cama a temperatura de impresión (50–100 °C), tapa y puertas como durante la impresión. {MODIX}',
    'Ventilador de capa con la velocidad habitual de impresión (ver paso opcional).'
  ],
  pasos: [
    { t: 'Decidir si hace falta', d: 'Repita el PID cuando cambie la temperatura de impresión en 30 °C o más, si aparecen errores de calentamiento lento o tras cambiar el calentador o el bloque. {MODIX}' },
    { t: 'Ajustar el ventilador en la macro (opcional)', d: 'La macro usa el ventilador al 100 %. Para usar la velocidad habitual, edite la macro PID y cambie el valor F de la última línea (F1 = 100 %, F0.35 = 35 %), por ejemplo `M303 H0 T0 P0 S240 F0.35`. {MODIX}', img: 'C97' },
    { t: 'Abrir la carpeta PID', d: 'En las macros, abra la carpeta de ajuste PID (Heaters PID autotune). {MODIX}', img: 'C86' },
    { t: 'Elegir cabezal y temperatura', d: 'Elija la macro de E0 (principal) o E1 (secundario) con la temperatura más cercana a la del material, redondeando hacia arriba: para imprimir a 230 °C use la de 240 °C. Las macros cubren de 220 a 270 °C. {MODIX}', img: 'C89' },
    { t: 'Ejecutar y supervisar', d: 'El proceso calienta y enfría el hotend varias veces durante unos 10 minutos. Permanezca junto al equipo. {MODIX}', cmd: 'M303' },
    { t: 'Observar la gráfica', d: 'La curva de temperatura debe ser suave. Picos o bordes dentados pueden indicar un problema del sensor de temperatura: avise al técnico. {MODIX}', img: 'C35' },
    { t: 'Confirmar el resultado', d: 'En la consola aparece «Auto tune heater 0 completed» (o el calentador correspondiente). Los valores PID se guardan automáticamente. {MODIX}', img: 'C88' },
    { t: 'Verificar los valores', d: 'En los archivos del sistema, compare PID_tune_E0.g o PID_tune_E1.g con los valores de `M307` mostrados en la consola. {MODIX}', img: 'C96' },
    { t: 'Repetir con el otro cabezal', d: 'Ejecute la macro correspondiente al otro hotend.' }
  ],
  check: [
    'Mensaje «Auto tune heater … completed» para cada hotend ajustado.',
    'Valores de PID_tune_E0.g / PID_tune_E1.g iguales a los de M307 en la consola.',
    'Temperatura estable durante la siguiente impresión.'
  ],
  rel: ['primera-impresion', 'cambiar-boquilla'],
  fuente: [
    { t: 'Modix — V4 Primary Hotend test and PID tune', u: 'https://www.support.modix3d.com/v4-primary-hotend-test-and-pid-tune/' },
    { t: 'Modix — V4 General Macros Guide (PID Autotune macros)', u: 'https://www.support.modix3d.com/v4-general-macros-guide/' },
    { t: 'Duet3D — M303 Run heater tuning', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m303-run-heater-tuning' },
    { t: 'Duet3D — Heater tuning', u: 'https://docs.duet3d.com/User_manual/Connecting_hardware/Heaters_tuning' }
  ]
});

/* ---------- 17. Instalar la herramienta de calibración IDEX ---------- */
MDX.guia({
  id: 'instalar-herramienta-idex',
  t: 'Instalar y configurar la herramienta de calibración IDEX',
  cap: 'idex',
  nivel: 'Avanzado',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Montar la herramienta de calibración IDEX (base y soporte en la cama), conectarla a la entrada E2_STOP de la Duex 5 con el equipo apagado y ejecutar la macro de configuración inicial 02_ Setup.',
  portada: 'W:idex_calibration_tool.jpg',
  herr: ['Herramienta de calibración IDEX (cubo, base, soporte de cama y cables P1–P4)', '2 tuercas en T M5 4040 y 2 o 4 tuercas en T M5 2020', 'Tornillos M5 de perfil bajo de 12 mm y 8 mm', 'Llaves Allen', 'Regla', 'Cepillo de latón'],
  epp: ['Gafas de seguridad', 'Guantes de trabajo'],
  av: [
    ['peligro', 'Apague la impresora y desconéctela de la toma antes de conectar o desconectar cualquier cable. Espere al menos 1 minuto: la fuente conserva energía almacenada. Nunca conecte ni desconecte sensores con la electrónica energizada. {ACP}'],
    ['advertencia', 'La cama debe estar apagada y a temperatura ambiente: una cama caliente puede dañar la herramienta y da resultados inexactos. {MODIX}'],
    ['advertencia', 'No coloque la herramienta sobre la cama antes de que lo pida la macro: el cabezal puede chocar con ella durante el homing. {MODIX}'],
    ['info', 'En la impresora de la ACP la herramienta ya está conectada a **E2_STOP** de la Duex 5. Esta guía sirve para reinstalarla tras un desmontaje o para verificar la instalación. {ACP}']
  ],
  cond: ['Respaldo reciente de /sys y /macros ([Hacer respaldo](#/guia/respaldo)).', 'BLTouch calibrado.', 'Cama fría.'],
  pasos: [
    { t: 'Bajar la cama', d: 'Con el equipo encendido, baje la cama con la macro **Move bed down 50 mm** para tener espacio de trabajo. {MODIX}', img: 'C87' },
    { t: 'Apagar y desconectar', d: 'Apague con el interruptor frontal, desconecte el cable de alimentación y espere al menos 1 minuto antes de tocar la electrónica. {MODIX} {ACP}', img: 'E153' },
    { t: 'Montar la base', d: 'Con 2 tornillos M5×12 de perfil bajo y 2 tuercas en T M5 4040, fije la base en la parte inferior del perfil 4040 izquierdo, hacia el frente de la máquina. La posición exacta no es crítica, siempre que el cable llegue a la cama. Retirar el panel izquierdo facilita el montaje. {MODIX}', img: 'C183' },
    { t: 'Dejar espacio al detector de choque', d: 'Compruebe que la base no interfiere con el detector de choque del eje Z. {MODIX}', img: 'E4' },
    { t: 'Montar el soporte en la cama', d: 'Fije el soporte en el lado izquierdo del perfil de aluminio de la cama, a **120 mm** del borde delantero, con las puntas hacia la izquierda, hacia fuera de la cama. {MODIX}', img: 'C177' },
    { t: 'Conectar a la Duex 5 (equipo apagado)', d: 'Retire el cable de la herramienta de Z offset anterior (puck) y conecte en ese mismo puerto el cable **P-4**. En el equipo de la ACP el puerto es **E2_STOP** de la Duex 5. {MODIX} {ACP} {TEC}', img: 'C178' },
    { t: 'Conectar la base y el cubo', d: 'Conecte el otro extremo de P4 al conector P3 de la base, y P1 con P2 para unir la base con la herramienta. {MODIX}', img: 'C182' },
    { t: 'Acoplar la herramienta', d: 'Acople la herramienta a la base con los imanes. El cable no debe sobresalir: podría engancharse en una pieza o en la boquilla. {MODIX}', img: 'C187' },
    { t: 'Cerrar y encender', d: 'Vuelva a colocar los paneles, conecte la alimentación y encienda. Siga [Encender la impresora](#/guia/encender). {ACP}' },
    { t: 'Renombrar las macros del puck', d: 'En Macros, renombre `02_Primary Auto-z` a `puck_Primary Auto-z` y `06_IDEX Dual Auto-z` a `puck_IDEX Dual Auto-z`. Esas macros usan el puck y no funcionan con la herramienta. {MODIX}', img: 'C176' },
    { t: 'Cargar las macros de la herramienta', d: 'Suba las macros de la herramienta IDEX a la carpeta de macros. Modix indica que hay macros actualizadas disponibles a través de su soporte técnico. {MODIX}', img: 'C184' },
    { t: 'Ejecutar 02_ Setup', d: 'Con la cama fría y la herramienta acoplada en la base, ejecute la macro de configuración (**02_ Setup IDEX Auto Calibration**). La impresora hace el homing; después coloque la herramienta en la cama cuando lo pida. {MODIX}' },
    { t: 'Centrar la boquilla sobre el cubo', d: 'Mueva X e Y desde la pantalla o DWC hasta que la boquilla quede centrada sobre el cubo. Quitar el calcetín de silicona ayuda a ver la boquilla. Pulse OK. Si tiene dudas, cancele la macro y empiece de nuevo. {MODIX}', img: 'C179' },
    { t: 'Acoplar y verificar el archivo', d: 'Devuelva la herramienta a su base. En **System** debe existir `idex_auto_variables.g` con la posición XY calibrada; sin ese archivo, repita la configuración. {MODIX}', img: 'C185' },
    { t: 'Continuar con la calibración', d: 'Continúe con [Calibración Auto Dual IDEX](#/guia/idex-auto-dual).' }
  ],
  check: [
    'Base y soporte firmes; el cable no sobresale.',
    'Cable P-4 en E2_STOP, conectado con el equipo apagado.',
    'Macros del puck renombradas.',
    'idex_auto_variables.g presente en System.',
    'Bitácora actualizada.'
  ],
  rel: ['idex-auto-dual', 'respaldo', 'calibrar-bltouch', 'encender'],
  fuente: [
    { t: 'Modix — IDEX calibration tool – Setup', u: 'https://www.support.modix3d.com/idex-calibration-tool-setup/' },
    { t: 'Modix — Electronic Box wiring IDEX', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' },
    { t: 'Modix — Power Supply V4 (energía almacenada)', u: 'https://www.support.modix3d.com/power-supply-v4/' }
  ]
});

/* ---------- 18. Calibración Auto Dual IDEX ---------- */
MDX.guia({
  id: 'idex-auto-dual',
  t: 'Calibración Auto Dual IDEX (herramienta de calibración)',
  cap: 'idex',
  nivel: 'Avanzado',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Medir con la herramienta de calibración IDEX el Z offset de T0 y los desfases X, Y y Z de T1 respecto a T0 con la macro 01_ Run IDEX Auto Calibration.',
  portada: 'C180',
  herr: ['Herramienta de calibración IDEX instalada', 'Cepillo de latón'],
  epp: ['Guantes térmicos'],
  av: [
    ['peligro', 'Un Z offset primario negativo significa que el pin del BLTouch queda más alto que la boquilla y provocaría un choque inmediato del cabezal: vuelva a [calibrar el BLTouch](#/guia/calibrar-bltouch). {MODIX}'],
    ['advertencia', 'La cama debe estar apagada y a temperatura ambiente; con la cama caliente la medición no es precisa. {MODIX}'],
    ['advertencia', 'La herramienta toca la punta de la boquilla por cinco lados: cualquier resto de filamento falsea la medición y puede hacer que la boquilla dañe la cama. {MODIX}'],
    ['info', 'Repita esta calibración después de cambiar una boquilla, mover el BLTouch o ajustar cualquier hotend. {MODIX}'],
    ['nota', 'Método alternativo: macro **IDEX Dual Auto-Z** con el puck de Z offset. No se usa con la herramienta instalada (macros renombradas a puck_…). {MODIX} El estado de las entradas ZC0/ZC1 tras instalar la herramienta es {VERIFICAR}.']
  ],
  cond: ['[Herramienta instalada](#/guia/instalar-herramienta-idex) y `idex_auto_variables.g` presente.', 'BLTouch calibrado; inclinación y compensación de cama hechas.', 'Cama apagada y fría; filamento cargado en T0 y T1.'],
  pasos: [
    { t: 'Verificar el archivo de posición', d: 'En **System**, compruebe que existe `idex_auto_variables.g`. Sin él, la calibración no termina correctamente: haga primero la configuración 02_ Setup. {MODIX}', img: 'C185' },
    { t: 'Si hay goteo de filamento', d: 'Si las boquillas gotean, descargue el filamento de los dos hotends, déjelos 10 minutos o más a temperatura de impresión, límpielos y luego continúe. {MODIX}', img: 'C169' },
    { t: 'Ejecutar la macro', d: 'Inicie **01_ Run IDEX Auto Calibration**. Aparece «Starting the IDEX tool calibration»: OK para empezar, CANCEL para abortar. {MODIX}', img: 'C190' },
    { t: 'Homing sin la herramienta en la cama', d: 'La impresora referencia todos los ejes. La herramienta debe seguir en su base. {MODIX}', img: 'C187' },
    { t: 'Limpiar T0', d: 'El cabezal principal se mueve a una posición segura (X=300) y se precalienta. Aparece «The Primary nozzle has been pre-heated. Clean it from any plastic debris». Limpie la punta con el cepillo de latón. {MODIX}', img: 'C188' },
    { t: 'Colocar la herramienta', d: 'Aparece «Place the tool on the bed». Coloque la herramienta en su soporte y apriete el tornillo de mano. {MODIX}', img: 'C186' },
    { t: 'Verificar la posición XY de T0', d: 'Pulse OK para comprobar la posición XY. Si hace falta, ajústela un poco; ya debería estar correcta desde la configuración. {MODIX}', img: 'C180' },
    { t: 'Limpiar T1', d: 'La macro cambia al cabezal secundario y repite el paso de limpieza. Limpie la punta con el cepillo de latón. {MODIX}', img: 'C189' },
    { t: 'Centrar T1 y sondear', d: 'T1 se coloca sobre el cubo. Si hace falta, centre X e Y desde la pantalla o DWC y pulse OK para iniciar el sondeo. {MODIX}', img: 'C181' },
    { t: 'Comprobar los valores guardados', d: 'En **System**, compare los valores de la consola con `G31 Z#.##` en `config_probe.g` (primario) y `G10 P1 Z#.##` en `config_probe_secondary.g` (secundario). Si difieren, **no los edite**: repita la calibración. {MODIX}', img: 'C173' },
    { t: 'Interpretar los resultados', d: 'Z offset primario: **1 a 3 mm**. Z del secundario respecto al primario: **−1 a +1 mm**. Fuera de esos rangos, repita el proceso; si persiste, revise el montaje. {MODIX}', img: 'C174' },
    { t: 'Acoplar la herramienta', d: 'Retire la herramienta de la cama y acóplela en su base con los imanes. {MODIX}', img: 'C182' },
    { t: 'Verificar con impresión (opcional)', d: 'Puede comprobar la alineación XY con el patrón de [Calibración XY de IDEX](#/guia/idex-xy). {MODIX}', img: 'C66' }
  ],
  check: [
    'Boquillas limpias antes del sondeo.',
    'Z primario entre 1 y 3 mm; Z secundario entre −1 y +1 mm.',
    'Valores de la consola iguales a los de config_probe.g y config_probe_secondary.g.',
    'Herramienta acoplada en la base al terminar.',
    'Bitácora actualizada.'
  ],
  rel: ['instalar-herramienta-idex', 'idex-xy', 'calibrar-bltouch', 'z-offset', 'cambiar-boquilla'],
  fuente: [
    { t: 'Modix — IDEX calibration tool – Calibration', u: 'https://www.support.modix3d.com/idex-calibration-tool-calibration/' },
    { t: 'Modix — Dual Automatic Z-Offset Calibration – IDEX (método puck)', u: 'https://www.support.modix3d.com/dual-automatic-z-offset-calibration-idex/' },
    { t: 'Video Modix Support: dual auto Z', u: 'https://www.youtube.com/watch?v=30cQ06O37m0' }
  ]
});

/* ---------- 19. Calibración XY de IDEX ---------- */
MDX.guia({
  id: 'idex-xy',
  t: 'Calibración XY de IDEX con patrón impreso',
  cap: 'idex',
  nivel: 'Avanzado',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Alinear las coordenadas X e Y de T0 y T1 imprimiendo el patrón de triángulos de Modix y corrigiendo los archivos de desfase X y U.',
  portada: 'C58',
  herr: ['Lupa o cuentahílos (opcional)'],
  epp: ['Guantes térmicos'],
  av: [
    ['advertencia', 'Haga un [respaldo](#/guia/respaldo) antes de editar los archivos de configuración. {ACP}'],
    ['info', 'Con la herramienta de calibración IDEX, los desfases XY se miden automáticamente ([Calibración Auto Dual](#/guia/idex-auto-dual)). Este patrón sirve para verificar o ajustar a mano. {MODIX}'],
    ['nota', 'Como T0 y T1 se mueven en Y, el eje del cabezal secundario (trasero) se llama **U**. {MODIX}']
  ],
  cond: [
    'Hechos: apriete del hotend y carga de filamento, calibración del BLTouch, Z offset, inclinación y compensación de cama. {MODIX}',
    'Filamento cargado en los dos cabezales y cama a temperatura de impresión. {MODIX}',
    'Boquillas sin filamento pegado.'
  ],
  pasos: [
    { t: 'Ajustar el tamaño de boquilla', d: 'Macros › Calibration macros › clic derecho en **Y_Calibration** y **X_Calibration** › Edit. Las dos primeras líneas son `var nozzle_size_p = 0.4;` (primario) y `var nozzle_size_s = 0.4;` (secundario). Cámbielas si usa otras boquillas y guarde. {MODIX}', img: 'C62' },
    { t: 'Ajustar las temperaturas', d: 'En las mismas macros, las líneas 24–27 (`M104`/`M109` para T0 y T1) están a 200 °C por defecto. Póngalas según el material de cada cabezal y guarde. {MODIX}' },
    { t: 'Empezar por el eje Y', d: 'La primera vez empiece con **Y_Calibration**; luego haga **X_Calibration**. Haga clic en la macro y confirme con YES. {MODIX}', img: 'C63' },
    { t: 'Confirmar filamento y cama', d: 'Aparece «Verify filament is loaded, bed is heated». Pulse OK. La consola muestra los tamaños de boquilla y las temperaturas configurados: compruébelos. {MODIX}', img: 'C57' },
    { t: 'Imprimir el patrón', d: 'Se imprimen dos filas de triángulos enfrentados: primero con T0 y luego con T1. El triángulo central de la fila de T1 es la referencia. {MODIX}', img: 'C58' },
    { t: 'Buscar los triángulos alineados', d: 'Busque el par de triángulos cuyas puntas están perfectamente alineadas (colineales) y cuente cuántos hay desde el centro. Cada triángulo = **0,1 mm**. {MODIX}', img: 'C59' },
    { t: 'Determinar el signo', d: 'Eje X: a la derecha del centro = negativo; a la izquierda = positivo. Eje U: arriba del centro = negativo; abajo = positivo. Al terminar, la consola recuerda «Left = -X, Right = +X» o «Back = -U, Front = +U». {MODIX}', img: 'C61' },
    { t: 'Corregir U (eje Y)', d: 'En System, edite `config_probe_offset_U.g` haciendo un cambio relativo al valor actual del parámetro **U**. Ejemplo de Modix: restar 0,5 mm a `M208 S0 U679.3` da `M208 S0 U678.8`. No modifique el parámetro S. {MODIX} {TEC}' },
    { t: 'Corregir X', d: 'Edite `config_probe_offset_X.g`. Ejemplo de Modix: restar 0,5 mm a `G10 P1 X-0.8` da `G10 P1 X-1.3`. {MODIX} {TEC}', img: 'C65' },
    { t: 'Fuera de rango', d: 'Si los triángulos más próximos quedan fuera del patrón, sume o reste 1 mm según la dirección y repita la calibración. {MODIX}' },
    { t: 'Repetir hasta alinear', d: 'Repita la impresión del eje corregido hasta que los triángulos centrales queden alineados. {MODIX}', img: 'C66' }
  ],
  check: [
    'Triángulos centrales colineales en X y en Y.',
    'Solo se editó el parámetro U o X en los archivos de desfase.',
    'Respaldo previo hecho y cambio anotado en la bitácora.'
  ],
  rel: ['idex-auto-dual', 'respaldo', 'revisar-correas'],
  fuente: [
    { t: 'Modix — IDEX XY Calibration', u: 'https://www.support.modix3d.com/idex-xy-calibration/' },
    { t: 'Modix — IDEX user guides', u: 'https://www.support.modix3d.com/idex-user-guides/' }
  ]
});

/* ---------- 20. Verificar finales de carrera ---------- */
MDX.guia({
  id: 'verificar-finales',
  t: 'Verificar finales de carrera y sensores de referencia',
  cap: 'finales',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Comprobar que los finales de carrera ópticos de X, Y y U, el BLTouch (Z) y el detector de choque informan correctamente su estado antes de hacer el homing.',
  portada: 'E233',
  herr: ['Tarjeta delgada no metálica (para interrumpir la ranura del sensor óptico)', 'Pieza metálica pequeña (para la prueba del detector de choque)'],
  epp: ['Ninguno'],
  av: [
    ['advertencia', 'No toque ni mueva cables ni conectores con la electrónica energizada. Las revisiones de cableado las hace el técnico con el equipo apagado. {ACP}'],
    ['advertencia', 'Durante el homing, mantenga la mano cerca del botón STOP. Si un cabezal sigue empujando contra el final de carrera, pulse STOP de inmediato. {MODIX}']
  ],
  cond: ['Impresora encendida y en reposo.', 'Sin objetos en el recorrido de los ejes.'],
  pasos: [
    { t: 'Identificar los sensores', d: 'Ópticos: **X-F-S**, **X-B-S**, **Y-S** (T0) e **Y-1-S** (T1). Z se referencia con el BLTouch. El detector de choque va en la entrada de Z-stop. {MODIX}', img: 'E61' },
    { t: 'Consultar el estado', d: 'Envíe `M119` desde la consola: muestra el estado de cada final de carrera (no activado / activado). {DUET}', img: 'C72', cmd: 'M119' },
    { t: 'Monitor de finales (opcional)', d: 'En DWC puede usar el complemento **Endstops Monitor**, que muestra el estado en tiempo real. {MODIX}', img: 'C168' },
    { t: 'Probar cada sensor óptico', d: 'Interrumpa la ranura del sensor con una tarjeta delgada no metálica, sin tocar el cable, y compruebe que el estado cambia a activado en `M119` o en el monitor. {ACP}', img: 'C164' },
    { t: 'Revisar el sensor óptico', d: 'El sensor debe estar firme, con la ranura limpia y el cable sin tensión ni roces. Si está doblado o suelto, avise al técnico. {ACP}', img: 'E244' },
    { t: 'Probar el BLTouch', d: 'Use la macro de autoprueba del BLTouch o observe que al encender despliega y retrae el pin y queda con LED rojo fijo. {MODIX}', img: 'C85' },
    { t: 'Observar el homing de Y', d: 'Secuencia normal: la cama baja 5 mm, el cabezal toca el final de carrera dos veces y la cama sube 5 mm. Si el cabezal sigue empujando: STOP, revise obstrucciones o un sensor doblado y avise al técnico. {MODIX}', img: 'C79' },
    { t: 'Probar el detector de choque (técnico)', d: 'Active el detector con una pieza metálica: la pantalla debe mostrar «Halted» arriba a la derecha. Reinicie la impresora para borrar el estado. {MODIX} {TEC}', img: 'C55' },
    { t: 'Registrar', d: 'Anote los resultados en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Cada sensor óptico cambia de estado al interrumpirlo.',
    'BLTouch despliega y retrae; LED rojo fijo en reposo.',
    'Homing completo sin golpes repetidos.',
    'Detector de choque lleva al estado Halted (prueba del técnico).'
  ],
  rel: ['calibrar-bltouch', 'recuperar-paro', 'encender'],
  fuente: [
    { t: 'Modix — Electronic Box wiring IDEX (nombres de los finales)', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' },
    { t: 'Modix — Crash Detector calibration', u: 'https://www.support.modix3d.com/crash-detector-calibration/' },
    { t: 'Modix — General troubleshooting', u: 'https://www.support.modix3d.com/general-troubleshooting/' },
    { t: 'Duet3D — M119 Get Endstop Status', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m119-get-endstop-status' }
  ]
});

/* ---------- 21. Conectar WiFi ---------- */
MDX.guia({
  id: 'conectar-wifi',
  t: 'Conectar la impresora a la red WiFi autorizada',
  cap: 'red',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Registrar la red WiFi autorizada por TI en la Duet 2 WiFi y activar el módulo para acceder a Duet Web Control.',
  portada: 'E41',
  herr: ['Datos de red entregados por TI (nombre y contraseña)'],
  epp: ['Ninguno'],
  av: [
    ['peligro', 'Conecte la impresora solo a la red autorizada por TI. No cree puntos de acceso ni redes desde la impresora o un teléfono, no abra puertos y no exponga la impresora a internet. {ACP}'],
    ['advertencia', 'No escriba nombres de red, contraseñas ni la dirección IP en este manual, en fotos ni en la bitácora pública. La IP asignada se registra solo en el registro de TI. {ACP}'],
    ['info', 'El nombre de red y la contraseña distinguen mayúsculas y minúsculas. En el teclado de la pantalla la tecla de mayúsculas está activada por defecto. Evite caracteres especiales en el nombre de red. {MODIX}']
  ],
  cond: ['Autorización de TI y datos de la red.', 'Impresora encendida con la pantalla táctil operativa.'],
  pasos: [
    { t: 'Abrir la consola', d: 'En la pantalla táctil, abra la pestaña **Console** para escribir comandos. {MODIX}', img: 'E41' },
    { t: 'Poner el módulo en reposo', d: 'Envíe `M552 S0`. {MODIX}', cmd: 'M552 S0' },
    { t: 'Registrar la red', d: 'Envíe `M587 S"NombreDeRed" P"ContraseñaDeRed"` sustituyendo los datos de TI. Las comillas se escriben con la tecla de mayúsculas. {MODIX}' },
    { t: 'Verificar el registro', d: 'Envíe `M587`: lista las redes guardadas sin mostrar contraseñas. Compruebe que el nombre coincide exactamente. {MODIX}', cmd: 'M587' },
    { t: 'Corregir un nombre mal escrito', d: 'Si el nombre no coincide, bórrelo con `M588 S"NombreDeRed"`, verifique con `M587` y vuelva a registrarlo. {MODIX} {DUET}' },
    { t: 'Activar el módulo', d: 'Envíe `M552 S1`. El LED azul de WiFi parpadea y luego queda fijo. La consola muestra «WiFi module is connected to access point…» con la IP, o «no known networks found» si los datos no son correctos. {MODIX} {DUET}', cmd: 'M552 S1' },
    { t: 'Probar Duet Web Control', d: 'En un equipo de la red autorizada, escriba la IP en el navegador. Siga [Acceder a Duet Web Control](#/guia/acceder-dwc). {DUET}', img: 'C84' },
    { t: 'Revisar la señal', d: 'Envíe `M122` y busque el valor RSSI: −30 a −50 bueno; −50 a −60 aceptable; −60 a −70 marginal; peor que −70 débil. {MODIX}', cmd: 'M122' },
    { t: 'Si la conexión es inestable', d: 'Use la macro de reinicio de WiFi (solo desde la pantalla) o, como técnico, `M997 S1` para reinstalar el firmware del módulo (≈1 min) y después `M552 S1`. En DWC (Machine-Specific), «Maximum number of AJAX retries» debe ser al menos 8. {MODIX} {TEC}', img: 'C91' },
    { t: 'Registrar', d: 'Anote la fecha y el resultado en la bitácora, sin datos de red. La IP solo en el registro de TI. {ACP}' }
  ],
  check: [
    'Red autorizada registrada (M587) y módulo conectado (M552 S1).',
    'DWC accesible desde la red autorizada.',
    'RSSI en rango aceptable.',
    'Ningún dato de red escrito fuera del registro de TI.'
  ],
  rel: ['acceder-dwc', 'respaldo'],
  fuente: [
    { t: 'Modix — WiFi troubleshooting', u: 'https://www.support.modix3d.com/wifi-troubleshooting/' },
    { t: 'Duet3D — Getting connected to your Duet', u: 'https://docs.duet3d.com/en/How_to_guides/Getting_connected/Getting_connected_to_your_Duet' },
    { t: 'Duet3D — M552', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m552-set-ip-address-enabledisable-network-interface' },
    { t: 'Duet3D — M587', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m587-add-wifi-host-network-to-remembered-list-or-list-remembered-networks' },
    { t: 'Duet3D — M588', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m588-forget-wifi-host-network' }
  ]
});

/* ---------- 22. Acceder a DWC ---------- */
MDX.guia({
  id: 'acceder-dwc',
  t: 'Acceder a Duet Web Control',
  cap: 'dwc',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Abrir Duet Web Control desde un equipo de la red autorizada y reconocer sus zonas principales: estado, paro de emergencia, temperaturas, movimiento, consola, macros, archivos y mapa de alturas.',
  portada: 'C84',
  herr: ['Computadora en la red autorizada con navegador actualizado'],
  epp: ['Ninguno'],
  av: [
    ['advertencia', 'Use DWC solo desde la red interna autorizada. No exponga la impresora a internet ni abra puertos. {ACP}'],
    ['info', 'Haga cada calibración completa desde una sola interfaz (pantalla o DWC). Algunos mensajes solo aparecen en DWC. {MODIX}']
  ],
  cond: ['Impresora encendida y conectada a la red ([Conectar WiFi](#/guia/conectar-wifi)).'],
  pasos: [
    { t: 'Obtener la IP', d: 'En la consola de la pantalla, envíe `M552`: muestra el estado de la red y la IP asignada. {DUET}', cmd: 'M552' },
    { t: 'Abrir el navegador', d: 'Escriba la IP en la barra de direcciones del navegador. Se abre el **Dashboard**. {DUET}', img: 'C84' },
    { t: 'Barra superior', d: 'Muestra el estado de la máquina y el botón de **paro de emergencia** (arriba a la derecha). {MODIX}', img: 'C76' },
    { t: 'Temperaturas', d: 'Panel de calentadores: T0 (principal), T1 (secundario) y cama, con valores activos y en espera. {MODIX}', img: 'C78' },
    { t: 'Movimiento', d: 'Botones de homing y de movimiento de ejes. Use pasos pequeños cerca de la cama. {MODIX}', img: 'C79' },
    { t: 'Consola', d: 'Envíe comandos de consulta y lea los mensajes del firmware. {MODIX}', img: 'C72' },
    { t: 'Macros', d: 'Macros de Modix para calibración, mantenimiento y utilidades. {MODIX}', img: 'C80' },
    { t: 'Trabajos', d: 'Suba archivos G-code y empiece la impresión con **Upload & Start**. {MODIX}', img: 'C70' },
    { t: 'Archivos del sistema', d: 'En **System** están config.g y los archivos de calibración. No los edite sin respaldo ni autorización. {MODIX} {ACP}', img: 'C83' },
    { t: 'Mapa de alturas', d: 'En **Height Map** se ve el resultado de la compensación de la cama. {MODIX}', img: 'C73' }
  ],
  check: [
    'DWC abre desde la red autorizada.',
    'Paro de emergencia localizado.',
    'Temperaturas, consola y macros identificadas.'
  ],
  rel: ['conectar-wifi', 'respaldo', 'primera-impresion', 'bed-leveling'],
  fuente: [
    { t: 'Modix — V4 Duet Web Interface Introduction', u: 'https://www.support.modix3d.com/v4-duet-web-interface-introduction/' },
    { t: 'Duet3D — Duet Web Control Manual', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' },
    { t: 'Duet3D — Getting connected to your Duet', u: 'https://docs.duet3d.com/en/How_to_guides/Getting_connected/Getting_connected_to_your_Duet' }
  ]
});

/* ---------- 23. Respaldo ---------- */
MDX.guia({
  id: 'respaldo',
  t: 'Respaldar la configuración (/sys y /macros)',
  cap: 'archivos',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Descargar una copia de las carpetas /sys y /macros de la tarjeta SD de la Duet antes de cualquier cambio de configuración o firmware.',
  portada: 'C83',
  herr: ['Computadora en la red autorizada con acceso a DWC', 'Almacenamiento institucional autorizado'],
  epp: ['Ninguno'],
  av: [
    ['advertencia', 'Haga un respaldo antes de editar config.g, los archivos de calibración o las macros, y antes de actualizar el firmware. {ACP}'],
    ['advertencia', 'Los archivos de configuración pueden contener datos de red. Revíselos y guárdelos solo en almacenamiento institucional autorizado; no los publique ni los envíe por canales externos. {ACP}'],
    ['info', 'DWC no descarga carpetas completas: se seleccionan los archivos y se usa «Download as ZIP». {DUET}']
  ],
  cond: ['Sin impresión en curso.', 'DWC accesible.'],
  pasos: [
    { t: 'Anotar la versión', d: 'Envíe `M115` en la consola y anote la versión de firmware. {DUET}', img: 'C72', cmd: 'M115' },
    { t: 'Anotar la versión de configuración', d: 'Abra **System › config.g** y anote la versión indicada en el encabezado del archivo. {MODIX}', img: 'C83' },
    { t: 'Seleccionar los archivos de /sys', d: 'En **System**, seleccione todos los archivos con la casilla de selección. {DUET}', img: 'C185' },
    { t: 'Descargar como ZIP', d: 'Clic derecho sobre la selección › **Download as ZIP**. {DUET}' },
    { t: 'Respaldar /macros', d: 'En **Macros**, repita la selección y la descarga en cada carpeta, porque las carpetas no se descargan completas. {DUET}', img: 'C184' },
    { t: 'Nombrar el respaldo', d: 'Use un nombre con equipo, fecha y motivo, por ejemplo `BigMeterV4_sys_AAAA-MM-DD_motivo.zip`. {ACP}' },
    { t: 'Verificar el contenido', d: 'Abra cada ZIP y compruebe que contiene config.g, los archivos config_probe… y las macros. {ACP}' },
    { t: 'Guardar y registrar', d: 'Guarde los ZIP en el almacenamiento institucional autorizado y anote el respaldo en la [bitácora](#/bitacora). {ACP}' }
  ],
  check: [
    'Versión de firmware y de configuración anotadas.',
    'ZIP de /sys y de cada carpeta de /macros descargados y verificados.',
    'Copia guardada en almacenamiento institucional.',
    'Respaldo registrado en la bitácora.'
  ],
  rel: ['acceder-dwc', 'z-offset', 'idex-xy', 'instalar-herramienta-idex'],
  fuente: [
    { t: 'Duet3D — SD card', u: 'https://docs.duet3d.com/User_manual/RepRapFirmware/SD_card' },
    { t: 'Duet3D — Duet Web Control Manual', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' },
    { t: 'Duet3D — M115', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m115-get-firmware-version-and-capabilities' },
    { t: 'Modix — V4 Duet Web Interface Introduction', u: 'https://www.support.modix3d.com/v4-duet-web-interface-introduction/' }
  ]
});

/* ---------- 24. Sensor de filamento / detector de atasco ---------- */
MDX.guia({
  id: 'diagnosticar-sensor-filamento',
  t: 'Diagnosticar el sensor de filamento (detector de atasco)',
  cap: 'mant-sensores',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Encontrar la causa de pausas o falsas alarmas del detector de atasco (clog detector) de T0 o T1, revisando el recorrido del filamento y consultando la configuración del firmware.',
  portada: 'E3',
  herr: ['Linterna', 'Tijeras o alicates de corte'],
  epp: ['Guantes de nitrilo'],
  av: [
    ['peligro', 'No conecte ni desconecte el sensor con la electrónica energizada. Cualquier revisión de conectores o cableado la hace el técnico con el equipo apagado y desconectado. {ACP}'],
    ['advertencia', 'No anule ni puentee el sensor para seguir imprimiendo. {ACP}'],
    ['info', 'Según Duet, el monitoreo del filamento solo está activo al imprimir desde la tarjeta SD. El modelo exacto del sensor instalado y sus parámetros en config.g son {VERIFICAR}. {DUET}']
  ],
  cond: ['Impresión pausada o detenida.', 'Saber qué cabezal provocó la alarma (T0 o T1).'],
  pasos: [
    { t: 'Ubicar el detector', d: 'Cada cabezal tiene su detector en el recorrido del filamento, antes del extrusor: primario para T0 y secundario para T1. {MODIX}', img: 'E5' },
    { t: 'Comprobar el carrete', d: 'Verifique que queda filamento, que el carrete gira libre y que no hay vueltas cruzadas. {MODIX}', img: 'C110' },
    { t: 'Buscar nudos', d: 'Un nudo en el carrete frena el filamento y puede disparar el detector. {MODIX}', img: 'C148' },
    { t: 'Revisar el tubo PTFE', d: 'El PTFE debe atravesar el detector y llegar hasta el extrusor sin dobleces ni tramos sueltos. {MODIX}', img: 'C98' },
    { t: 'Revisar el extrusor', d: 'Si el engranaje está lleno de virutas o la tensión es incorrecta, el filamento no avanza y el detector lo interpreta como atasco. Vea [Limpiar los extrusores](#/guia/limpiar-extrusores). {MODIX}', img: 'C108' },
    { t: 'Consultar la configuración', d: 'Envíe `M591 D0` (T0) o `M591 D1` (T1): la consola muestra el tipo de sensor, si está activado y su estado. {DUET}', img: 'C72', cmd: 'M591 D0' },
    { t: 'Comprobar si hay atasco real', d: 'Si el filamento no avanza aunque el recorrido está libre, siga [Diagnosticar fallas de extrusión](#/guia/diagnosticar-extrusion).' },
    { t: 'Escalar al técnico', d: 'Si el detector se activa sin causa, el técnico revisa con el equipo apagado el cable y su conector. Según Modix, de los cuatro conductores solo se conectan los dos de color. {MODIX} {TEC}', img: 'E61' },
    { t: 'Reanudar y registrar', d: 'Resuelta la causa, reanude o reinicie el trabajo y anote el evento en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Recorrido del filamento libre de nudos y dobleces.',
    'Extrusor limpio y con tensión correcta.',
    'M591 muestra el sensor configurado.',
    'Evento registrado en la bitácora.'
  ],
  rel: ['diagnosticar-extrusion', 'limpiar-extrusores', 'cargar-t0', 'cargar-t1'],
  fuente: [
    { t: 'Modix — Sensors V4 Meter', u: 'https://www.support.modix3d.com/sensors-v4-meter/' },
    { t: 'Modix — Electronic Box wiring IDEX', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' },
    { t: 'Duet3D — Filament monitors', u: 'https://docs.duet3d.com/User_manual/Connecting_hardware/Sensors_filament' },
    { t: 'Duet3D — M591', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m591-configure-filament-sensing' }
  ]
});

/* ---------- 25. Preparar el modelo en el laminador ---------- */
MDX.guia({
  id: 'preparar-modelo',
  t: 'Preparar un modelo en el laminador',
  cap: 'laminado',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Configurar el perfil de la BIG-Meter V4 en el laminador, revisar la vista previa y generar el G-code listo para subir a Duet Web Control.',
  portada: 'C117',
  herr: ['Computadora con laminador (Cura, PrusaSlicer, Simplify3D u otro con perfil Modix)', 'Modelo 3D en STL, 3MF u OBJ'],
  epp: ['Ninguno'],
  av: [
    ['info', 'El laminador estándar de la ACP es {VERIFICAR}. Cura incluye perfiles Modix desde la versión 5.3; PrusaSlicer usa el paquete de configuración de Modix. {MODIX}'],
    ['advertencia', 'Con boquilla de 0,8 mm, no supere 50 mm/s. {MODIX}']
  ],
  cond: ['Material y boquillas instaladas conocidos.', 'Modelo revisado y con escala correcta.'],
  pasos: [
    { t: 'Abrir el laminador', d: 'En Cura, al iniciar por primera vez se abre el asistente de bienvenida. {MODIX}', img: 'C114' },
    { t: 'Agregar la impresora', d: 'Elija agregar una impresora no UltiMaker sin conexión de red. {MODIX}', img: 'C116' },
    { t: 'Seleccionar Modix', d: 'En la lista de fabricantes, elija **Modix** y el modelo BIG-Meter V4. {MODIX}', img: 'C117' },
    { t: 'PrusaSlicer (alternativa)', d: 'Importe el paquete de configuración de Modix (File › Import › Import Config Bundle). Hay perfiles Meter_V4 para un extrusor; los perfiles IDEX están en las guías de usuario IDEX. {MODIX}', img: 'C121' },
    { t: 'Comprobar los parámetros básicos', d: 'Volumen 1010 × 1010 × 1010 mm; filamento de 1,75 mm; boquilla según la instalada (0,4, 0,6 u 0,8 mm). La tabla de Modix relaciona la boquilla Volcano con su caudal. {MODIX}', img: 'C145' },
    { t: 'Asignar el cabezal', d: 'En trabajos de un solo cabezal use T0 (principal, delantero). T1 es el secundario (trasero, eje U). {MODIX}' },
    { t: 'Revisar la vista previa: soportes', d: 'Compruebe que los voladizos tienen soporte. {MODIX}', img: 'C111' },
    { t: 'Revisar la vista previa: primera capa', d: 'La primera capa debe cubrir bien la base sin huecos. {MODIX}', img: 'C112' },
    { t: 'Revisar la vista previa: costura', d: 'Ubique la costura (seam) en una zona poco visible. {MODIX}', img: 'C113' },
    { t: 'Exportar el G-code', d: 'Genere y guarde el archivo con un nombre descriptivo (pieza, material, boquilla). En Simplify3D: **Save Toolpaths to Disk**. {MODIX}', img: 'C136' },
    { t: 'Subir a la impresora', d: 'En DWC use **Upload & Start** o súbalo a la lista de trabajos. Continúe con [Ejecutar la primera impresión](#/guia/primera-impresion). {MODIX}', img: 'C70' }
  ],
  check: [
    'Perfil de la BIG-Meter V4 seleccionado.',
    'Boquilla, material y cabezal correctos.',
    'Vista previa revisada (soportes, primera capa, costura).',
    'G-code exportado con nombre descriptivo.'
  ],
  rel: ['primera-impresion', 'acceder-dwc'],
  fuente: [
    { t: 'Modix — V4 Slicer setup', u: 'https://www.support.modix3d.com/v4-slicer-setup/' },
    { t: 'Modix — V4 Pre-printing checklist', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    { t: 'Video SWOSU: laminado', u: 'https://www.youtube.com/watch?v=UtQmxm-joH0' }
  ]
});

/* ---------- 26. Primera impresión ---------- */
MDX.guia({
  id: 'primera-impresion',
  t: 'Ejecutar la primera impresión de prueba',
  cap: 'primera-impresion',
  nivel: 'Básico',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Imprimir el cubo de prueba de Modix con supervisión, ajustar la primera capa con babystepping y retirar la pieza de forma segura.',
  portada: 'C67',
  herr: ['Espátula de plástico', 'Alcohol isopropílico y paño sin pelusa', 'G-code del cubo de prueba de Modix para la boquilla instalada'],
  epp: ['Guantes térmicos'],
  av: [
    ['advertencia', 'Permanezca junto a la impresora durante el homing y la primera capa, con la mano cerca de STOP. {MODIX}'],
    ['precaucion', 'La cama y las boquillas están calientes. Use guantes térmicos para retirar la pieza. {ACP}'],
    ['info', 'El babystepping no se guarda: si la primera capa siempre necesita corrección, ajuste el [Z offset](#/guia/z-offset). {MODIX}']
  ],
  cond: ['Calibraciones hechas: BLTouch, Z offset, inclinación y compensación de cama.', 'Filamento cargado en el cabezal que se va a usar.'],
  pasos: [
    { t: 'Limpiar la cama', d: 'Limpie la PEI con alcohol isopropílico y un paño sin pelusa. Vea [Limpiar la cama](#/guia/limpiar-cama). {MODIX}', img: 'C4' },
    { t: 'Revisar el carrete', d: 'Compruebe que el carrete gira libre y que hay filamento suficiente para el trabajo. {MODIX}', img: 'C110' },
    { t: 'Revisar el ventilador del hotend', d: 'Al calentar, el ventilador del disipador debe girar. {MODIX}', img: 'C109' },
    { t: 'Revisar el cabezal', d: 'El BLTouch y el ducto del ventilador deben estar en su posición y sin restos de filamento en la boquilla. {MODIX}', img: 'C107' },
    { t: 'Subir el cubo de prueba', d: 'En DWC, **Upload & Start** con el G-code del cubo para la boquilla instalada. {MODIX}', img: 'C70' },
    { t: 'Supervisar el homing', d: 'Observe el homing de los ejes y el sondeo con la mano cerca de STOP. {MODIX}', img: 'C71' },
    { t: 'Evaluar la primera capa', d: 'Compare con las muestras de Modix: líneas aplastadas uniformemente, sin huecos y sin rayar la cama. {MODIX}', img: 'C69' },
    { t: 'Corregir con babystepping', d: 'En la pantalla, pasos de 0,02 mm; en DWC, 0,05 mm. Negativo acerca la boquilla; positivo la aleja. {MODIX}', img: 'C105' },
    { t: 'Cuándo cancelar', d: 'Cancele si la boquilla raya la cama, si el filamento no se adhiere o si hay ruidos anómalos, y revise la causa antes de reintentar. {ACP}' },
    { t: 'Validar la compensación (Meter)', d: 'En la BIG-Meter, imprima también el patrón de validación de la compensación de cama: las líneas deben adherirse en toda la superficie. {MODIX}', img: 'C68' },
    { t: 'Retirar la pieza', d: 'Deje enfriar la cama y retire la pieza con cuidado; revise que la PEI no quedó dañada. {MODIX}', img: 'W:IMG_20221030_122351.jpg' },
    { t: 'Registrar', d: 'Anote el resultado, material y ajustes en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Homing y sondeo completos sin choques.',
    'Primera capa uniforme.',
    'Cubo con dimensiones y superficies correctas.',
    'PEI sin daños tras retirar la pieza.',
    'Resultado registrado.'
  ],
  rel: ['preparar-modelo', 'z-offset', 'bed-leveling', 'limpiar-cama'],
  fuente: [
    { t: 'Modix — V4 Test Print & Bed Compensation Test', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/' },
    { t: 'Modix — V4 Pre-printing checklist', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' },
    { t: 'Modix — V4 Manual Z-Offset Calibration (babystepping)', u: 'https://www.support.modix3d.com/v4-manual-z-offset-calibration/' }
  ]
});

/* ---------- 27. Cambiar boquilla ---------- */
MDX.guia({
  id: 'cambiar-boquilla',
  t: 'Cambiar una boquilla (Volcano)',
  cap: 'mant-hotends',
  nivel: 'Avanzado',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Sustituir una boquilla desgastada u obstruida del hotend de T0 o T1 y apretarla en caliente según el procedimiento de Modix y E3D.',
  portada: 'W:brass-nozzles.jpg',
  herr: ['Boquilla nueva del diámetro requerido', 'Llave fija de 7 mm', 'Llave para sujetar el bloque calefactor', 'Llave dinamométrica (≈2 N·m, si se dispone)', 'Cepillo de latón'],
  epp: ['Guantes térmicos', 'Gafas de seguridad'],
  av: [
    ['peligro', 'El bloque y la boquilla superan los 250 °C. Use guantes térmicos y no toque el cartucho calefactor ni el termistor. {MODIX}'],
    ['advertencia', 'Sujete siempre el bloque calefactor con una llave al aflojar o apretar la boquilla: si gira, puede doblar el heatbreak o dañar los cables. {MODIX}'],
    ['advertencia', 'Las boquillas de latón no deben usarse por encima de 300 °C. Las de rubí o con recubrimiento no funcionan con el puck de Z offset. {MODIX}'],
    ['opcional', 'Boquillas endurecidas para materiales abrasivos. {OPC}']
  ],
  cond: ['Filamento retirado del cabezal ([Retirar filamento](#/guia/retirar-filamento)).', 'Cama fría y sin trabajo en curso.'],
  pasos: [
    { t: 'Decidir el cambio', d: 'Cambie la boquilla cada 3 a 6 meses de uso, o antes si está desgastada, si hay enroscado del filamento o atascos repetidos. {MODIX}', img: 'W:brass-nozzles.jpg' },
    { t: 'Identificar la boquilla', d: 'Las boquillas Volcano llevan puntos que indican su diámetro. {MODIX}', img: 'E211' },
    { t: 'Retirar el calcetín', d: 'Quite el calcetín de silicona del bloque. {MODIX}', img: 'E226' },
    { t: 'Calentar el hotend', d: 'Caliente el hotend según la guía de E3D antes de aflojar la boquilla. {COMP}' },
    { t: 'Aflojar la boquilla', d: 'Sujete el bloque con una llave y desenrosque la boquilla con la llave de 7 mm. {MODIX}', img: 'E260' },
    { t: 'Colocar la nueva boquilla', d: 'Enrósquela a mano y deje un pequeño espacio entre la boquilla y el bloque. {MODIX}', img: 'C17' },
    { t: 'Apretar en caliente', d: 'Caliente a 270 °C o más sin filamento (o 15 °C por encima de la temperatura de impresión) y apriete con ≈2 N·m sujetando el bloque. {MODIX}', img: 'C18' },
    { t: 'Comprobar el sellado', d: 'La boquilla debe sellar contra el heatbreak dentro del bloque, sin fugas. {MODIX}', img: 'C24' },
    { t: 'Recolocar el calcetín', d: 'Vuelva a colocar el calcetín de silicona y cargue el filamento. {MODIX}', img: 'C19' },
    { t: 'Recalibrar', d: 'Repita la [calibración Auto Dual IDEX](#/guia/idex-auto-dual) o el [Z offset](#/guia/z-offset), y la calibración del detector de choque si aplica. {MODIX}' },
    { t: 'Registrar', d: 'Anote la boquilla instalada, su diámetro y la fecha en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Boquilla correcta, apretada en caliente y sin fugas.',
    'Calcetín de silicona colocado.',
    'Z offset / calibración IDEX repetidos.',
    'Cambio registrado.'
  ],
  rel: ['limpiar-boquillas', 'idex-auto-dual', 'z-offset', 'retirar-filamento'],
  fuente: [
    { t: 'Modix — V4 Hotend tightening & filament loading', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' },
    { t: 'Modix — Maintenance', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'E3D — V6 Nozzle Changing Guide', u: 'https://e3d-online.zendesk.com/hc/en-us/articles/4404490445457-V6-Nozzle-Changing-Guide-' },
    { t: 'Video SWOSU: cambio de boquilla', u: 'https://www.youtube.com/watch?v=lFIaPTnpnHQ' }
  ]
});

/* ---------- 28. Mantenimiento trimestral ---------- */
MDX.guia({
  id: 'mant-trimestral',
  t: 'Mantenimiento trimestral',
  cap: 'mant-plan',
  nivel: 'Intermedio',
  aut: 'TECNICO',
  tiempo: 'No indicado',
  obj: 'Ejecutar la revisión mecánica y la lubricación que Modix recomienda cada tres meses y dejar la impresora verificada y registrada.',
  portada: 'W:advanced-maintenance-kit.jpg',
  herr: ['Llaves Allen', 'Aceite Mobil Vactra Oil No. 2 SLC', 'Paños sin pelusa', 'Cepillo de latón', '≈500 g de peso con gancho', 'Alcohol isopropílico'],
  epp: ['Guantes de nitrilo', 'Gafas de seguridad'],
  av: [
    ['peligro', 'Las tareas de electrónica y filtros se hacen con el equipo apagado y desconectado, esperando al menos 1 minuto. {MODIX} {ACP}'],
    ['info', 'Por el clima húmedo y caluroso de Panamá, se propone inspección visual mensual además de esta revisión trimestral. {ACP}']
  ],
  cond: ['Sin trabajo en curso; impresora fría.', 'Respaldo de configuración reciente.'],
  pasos: [
    { t: 'Tornillos y prisioneros', d: 'Revise el apriete de los prisioneros de poleas de motores X, Y y Z. {MODIX}', img: 'C1' },
    { t: 'Poleas y rodamientos de Z', d: 'Compruebe los prisioneros de las poleas de Z y de los rodamientos. {MODIX}', img: 'C144' },
    { t: 'Cabezales', d: 'Compruebe que los engranajes del extrusor, el hotend y el soporte del cabezal están firmes. {MODIX}', img: 'E247' },
    { t: 'Guías lineales', d: 'Limpie y lubrique. Vea [Limpiar y lubricar las guías](#/guia/limpiar-guias). {MODIX}', img: 'C6' },
    { t: 'Husillos', d: 'Limpie y lubrique los cuatro husillos. Vea [Lubricar husillos](#/guia/lubricar-husillos). {MODIX}', img: 'C8' },
    { t: 'Correas', d: 'Revise estado y tensión. Vea [Revisar correas](#/guia/revisar-correas). {MODIX}', img: 'E323' },
    { t: 'Boquillas', d: 'Revise desgaste y limpieza; cambie si corresponde. Vea [Cambiar boquilla](#/guia/cambiar-boquilla). {MODIX}', img: 'C147' },
    { t: 'Superficie PEI', d: 'Limpie y revise que no haya rayas profundas ni burbujas. {MODIX}', img: 'E308' },
    { t: 'Filtro y ventilador de la caja electrónica', d: 'Con el equipo apagado y desconectado, limpie el filtro del ventilador de la caja electrónica. {MODIX} {TEC}', img: 'E38' },
    { t: 'Ventiladores de los cabezales', d: 'Al calentar, compruebe que los ventiladores giran sin ruido. {MODIX}', img: 'C109' },
    { t: 'Cadenas portacables', d: 'Revise que las cadenas no rozan ni tienen eslabones abiertos. {ACP}', img: 'E174' },
    { t: 'Prueba funcional', d: 'Haga la compensación de cama y revise el mapa de alturas; luego una impresión de prueba. {MODIX}', img: 'C41' },
    { t: 'Registrar', d: 'Anote todo en la [bitácora](#/bitacora); el [calendario](#/calendario) programa la siguiente revisión.' }
  ],
  check: [
    'Tornillos y prisioneros revisados.',
    'Guías y husillos lubricados.',
    'Correas con la tensión correcta.',
    'Filtro de la caja electrónica limpio.',
    'Prueba funcional correcta y registrada.'
  ],
  rel: ['lubricar-husillos', 'limpiar-guias', 'revisar-correas', 'cambiar-boquilla', 'respaldo'],
  fuente: [
    { t: 'Modix — Maintenance', u: 'https://www.support.modix3d.com/maintenance/' },
    { t: 'Modix — Pulley and belt checks', u: 'https://www.support.modix3d.com/pulley-and-belt-checks/' },
    { t: 'Modix — Electronic Box wiring IDEX', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/' }
  ]
});

/* ---------- 29. Recuperar tras un paro ---------- */
MDX.guia({
  id: 'recuperar-paro',
  t: 'Recuperar la impresora después de un paro de emergencia',
  cap: 'seguridad',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Dejar la impresora en estado seguro después de pulsar el paro de emergencia o de un estado «Halted», identificar la causa y volver a operar.',
  portada: 'W:IMG_20221030_120855.jpg',
  herr: ['Linterna'],
  epp: ['Guantes térmicos'],
  av: [
    ['peligro', 'Si hay humo, fuego o riesgo eléctrico, pulse el paro, desconecte la alimentación si es seguro hacerlo, aleje a las personas y siga el protocolo de emergencias de la ACP. {ACP}'],
    ['advertencia', 'Según Modix, el botón de paro hace un reinicio por software que detiene movimientos y calentadores. No sustituye el aislamiento eléctrico para trabajos internos. Si también corta la cama de CA es {VERIFICAR}. {MODIX}'],
    ['info', 'Pausar detiene el trabajo y permite reanudar. Cancelar termina el trabajo. El paro de emergencia detiene todo y obliga a reiniciar. {DUET}']
  ],
  cond: ['Zona de trabajo segura.', 'Persona responsable informada.'],
  pasos: [
    { t: 'Identificar el paro usado', d: 'El paro puede venir del botón plano (ES), del botón tipo hongo (ES-1, en pantalla inclinable), del STOP de la pantalla, del paro de DWC o del detector de choque. {MODIX}', img: 'E20' },
    { t: 'Asegurar la zona', d: 'No meta las manos en el área de impresión hasta confirmar que los ejes están detenidos y los calentadores apagados. {ACP}' },
    { t: 'Ver el estado', d: 'La pantalla muestra «Halted» arriba a la derecha. {MODIX}', img: 'C55' },
    { t: 'Detector de choque', d: 'Si el LED del detector de choque está encendido, la impresora seguirá en Halted. Avise al técnico; no desconecte el detector. {MODIX} {TEC}', img: 'C54' },
    { t: 'Comprobar temperaturas', d: 'Compruebe en la pantalla o en el controlador de la cama que los calentadores bajan. {ACP}', img: 'E158' },
    { t: 'Liberar el botón de hongo', d: 'Si se usó el botón tipo hongo, el procedimiento para liberarlo es {VERIFICAR}.' },
    { t: 'Reiniciar', d: 'Reinicie la impresora desde la pantalla o con `M999`. {DUET}', cmd: 'M999' },
    { t: 'Inspeccionar', d: 'Revise el cabezal, el BLTouch, la boquilla y la pieza antes de mover ejes. {ACP}', img: 'C107' },
    { t: 'Referenciar con cuidado', d: 'Haga el homing eje por eje con la mano cerca de STOP. {ACP}', img: 'C11' },
    { t: 'Reanudar un trabajo', d: 'La macro **Power out recovery** sirve para reanudar después de un corte de energía. Su uso después de un paro de emergencia es {VERIFICAR}. {MODIX}', img: 'C90' },
    { t: 'Registrar', d: 'Anote causa, hora y acciones en la [bitácora](#/bitacora).' }
  ],
  check: [
    'Causa del paro identificada.',
    'Calentadores apagados y temperaturas bajando.',
    'Detector de choque sin LED encendido.',
    'Homing correcto tras el reinicio.',
    'Evento registrado.'
  ],
  rel: ['encender', 'apagar', 'verificar-finales'],
  fuente: [
    { t: 'Modix — Touchscreen V4 Meter (botones de paro)', u: 'https://www.support.modix3d.com/touchscreen-v4-meter/' },
    { t: 'Modix — Crash Detector calibration', u: 'https://www.support.modix3d.com/crash-detector-calibration/' },
    { t: 'Modix — V4 General Macros Guide', u: 'https://www.support.modix3d.com/v4-general-macros-guide/' },
    { t: 'Modix — Safety guidelines', u: 'https://www.support.modix3d.com/safety-guidelines/' },
    { t: 'Modix — Especificaciones Gen4 (Emergency Reset Button)', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/' },
    { t: 'Duet3D — M999', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m999-restart' },
    { t: 'Duet3D — M112', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m112-emergency-stop' }
  ]
});

/* ---------- 30. Diagnosticar extrusión ---------- */
MDX.guia({
  id: 'diagnosticar-extrusion',
  t: 'Diagnosticar fallas de extrusión (atasco o subextrusión)',
  cap: 'resolucion',
  nivel: 'Intermedio',
  aut: 'OPERADOR',
  tiempo: 'No indicado',
  obj: 'Encontrar la causa de un atasco o de una subextrusión en T0 o T1 siguiendo la guía de Modix, de lo más simple a lo más complejo.',
  portada: 'C147',
  herr: ['Cepillo de latón', 'Alicates de corte', 'Calibre (vernier)'],
  epp: ['Guantes térmicos', 'Gafas de seguridad'],
  av: [
    ['peligro', 'El hotend está a más de 200 °C. Use guantes térmicos. {MODIX}'],
    ['advertencia', 'Si hace falta desmontar el hotend, es tarea del técnico. {TEC}']
  ],
  cond: ['Impresión detenida o pausada.', 'Saber qué cabezal falla.'],
  pasos: [
    { t: 'Identificar el síntoma', d: 'Líneas finas o ausentes, capas con huecos o el filamento que no sale. {MODIX}', img: 'C147' },
    { t: 'Temperatura y diámetro', d: 'Con boquilla de 0,4 mm, use la temperatura del fabricante; si hay subextrusión, súbala unos 5 °C. Compruebe el diámetro del filamento (1,75 mm). {MODIX}', img: 'C145' },
    { t: 'Primera capa demasiado baja', d: 'Si la boquilla aplasta demasiado la primera capa, puede atascarse. Suba con babystepping. {MODIX}', img: 'C106' },
    { t: 'Tubo PTFE', d: 'El PTFE debe llegar hasta el extrusor sin tramos sueltos. {MODIX}', img: 'C98' },
    { t: 'PLA en cámara cerrada', d: 'Con PLA, abra la tapa: el calor acumulado puede ablandarlo antes de tiempo. {MODIX}' },
    { t: 'Velocidad con boquilla de 0,8 mm', d: 'No supere 50 mm/s. {MODIX}' },
    { t: 'Filamento', d: 'Busque nudos o filamento húmedo y quebradizo. {MODIX}', img: 'C148' },
    { t: 'Extrusor', d: 'Revise la tensión y limpie el engranaje. {MODIX}', img: 'C151' },
    { t: 'Heatbreak doblado', d: 'Un heatbreak doblado provoca atascos; avise al técnico. {MODIX} {TEC}', img: 'C146' },
    { t: 'Apriete del hotend', d: 'Fugas entre boquilla y bloque indican un apriete en caliente incorrecto. {MODIX}', img: 'C24' },
    { t: 'Destapar', d: 'Empuje el filamento manualmente o haga una extracción en frío (cold pull). Vea [Limpiar boquillas](#/guia/limpiar-boquillas). {MODIX}' },
    { t: 'Probar la extrusión', d: 'Extruya 100 mm y compruebe que el filamento sale continuo y recto. {MODIX}', img: 'C34' }
  ],
  check: [
    'Causa identificada.',
    'Extrusión continua en la prueba de 100 mm.',
    'Evento registrado en la bitácora.'
  ],
  rel: ['limpiar-boquillas', 'limpiar-extrusores', 'cambiar-boquilla', 'diagnosticar-sensor-filamento'],
  fuente: [
    { t: 'Modix — Troubleshoot: Clog / Under extrusion', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { t: 'Modix — V4 Hotend tightening & filament loading', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/' },
    { t: 'Video 3D Printing Nerd: cold pull (citado por Modix)', u: 'https://www.youtube.com/watch?v=MGt8cnVIKW8' }
  ]
});
})(window.MDX);
