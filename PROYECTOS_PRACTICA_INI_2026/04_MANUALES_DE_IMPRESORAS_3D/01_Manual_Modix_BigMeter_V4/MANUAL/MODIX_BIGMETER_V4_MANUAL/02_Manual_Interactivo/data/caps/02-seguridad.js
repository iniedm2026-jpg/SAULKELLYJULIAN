/* Capítulo 2 · Seguridad.
   Fuentes: Safety (V4), Safety and Warning Symbols, Touchscreen (V4 Meter), Power Supply (V4), Bed Heater Configuration (V4),
   V4 Printer commissioning, Crash Detector Calibration (support.modix3d.com); Tech Specs Gen4 (copia archivada);
   docs.duet3d.com (M112, M999, M25, M24, M0, M581, Duet 2 WiFi Hardware Overview).
   Las recomendaciones propias se marcan {ACP}; lo que debe comprobarse en el equipo, {VERIFICAR}. */
MDX.cap({
  id: 'seguridad',
  n: 2,
  t: 'Seguridad',
  icon: 'shield',
  resumen: 'Peligros de la BIG-Meter V4, señalización, diferencia entre pausa, cancelación, paro de emergencia y aislamiento eléctrico, uso de los botones de paro, recuperación del estado «Halted» y reparto de tareas entre operador y técnico autorizado.',
  aut: 'MIXTO',
  portada: 'E155',
  secs: [
    {
      id: 'principios', t: 'Principios generales y uso previsto', aut: 'OPERADOR', b: [
        ['p', 'Modix indica que sus guías de seguridad y las instrucciones del manual de ensamblaje protegen al usuario durante el montaje, la operación y el mantenimiento de las impresoras de la familia BIG, y que **si no se siguen, la seguridad del operador puede verse comprometida**. {MODIX}'],
        ['dl', [
          ['Uso previsto', 'Imprimir objetos 3D con material fabricado para FFF (Fused Filament Fabrication) del diámetro especificado (1,75 mm). {MODIX}'],
          ['Personal', 'Profesionales con conocimientos básicos de electrónica, mecánica e informática. No debe usarla personal que no conozca las instrucciones de operación y seguridad. {MODIX}'],
          ['Modificaciones', 'Cualquier modificación de las especificaciones de la impresora se hace bajo el propio riesgo y anula la garantía. {MODIX}'],
          ['Primeros auxilios', 'Debe haber un botiquín accesible y el operador debe saber utilizarlo. {MODIX}'],
        ]],
        ['ul', [
          '**No dejar la impresora sin supervisión** mientras está en funcionamiento. {MODIX}',
          'El local debe contar con **detección de humo y llama** en funcionamiento. {MODIX}',
          'No apoyarse ni subirse a la cama, al bastidor ni a la tapa superior del cerramiento. {MODIX}',
          'No guardar objetos dentro de la impresora. {MODIX}',
          'Todo mantenimiento debe hacerse según las guías e instrucciones del fabricante. {MODIX}',
        ]],
        ['av', 'info', 'La supervisión continua exigida por Modix debe compatibilizarse con impresiones de muchas horas. La forma de cumplirla (rondas, cámara local, turnos) debe definirla la División; este manual solo la propone. {ACP}', 'Impresiones largas'],
      ]
    },
    {
      id: 'senalizacion', t: 'Peligros y señalización del equipo', aut: 'OPERADOR', b: [
        ['p', 'Modix entrega un juego de calcomanías de seguridad cuya colocación es **obligatoria** para que todos los operadores conozcan los peligros. {MODIX}'],
        ['tabla', ['Señal', 'Ubicación indicada por Modix', 'Qué significa'], [
          ['Superficie caliente', 'Panel frontal', 'Cabezales y cama alcanzan temperaturas que producen quemaduras.'],
          ['Peligro de alta temperatura', 'Panel frontal', 'Zona de trabajo con calentadores activos.'],
          ['Peligro de correa en movimiento', 'Panel frontal y puntos de los ejes X, Y y Z (cerca de motores y poleas)', 'Riesgo de atrapamiento de dedos, cabello o ropa.'],
          ['Peligro eléctrico', 'Caja de control del calentador de la cama (ya instalada)', 'Tensión de red (CA) en el interior.'],
          ['Energía almacenada', 'Alrededor del cable de la fuente de alimentación', 'Esperar **1 minuto** antes de desconectar el enchufe.'],
          ['Encendido / apagado', 'Caja electrónica y caja de control de la cama', 'Posiciones I / O de los interruptores.'],
          ['Paro de emergencia', 'Panel de la pantalla (LCD)', '«Detiene todos los movimientos y calentadores» (texto de la calcomanía).'],
          ['Placa de identificación', 'Sobre la caja eléctrica', 'Número de serie, lote y fecha de ensamblaje.'],
        ], 'Calcomanías de seguridad (Modix, Safety and Warning Symbols)'],
        ['p', 'La calcomanía «equipo alimentado por varias fuentes» solo se entrega para BIG-60, 120X, 120Z y BIG-40. En la BIG-Meter las conexiones se identifican con **etiquetas de color** (2 azules, 2 blancas, 2 negras y 2 rojas) colocadas en ambos extremos de cada cable y en la unidad de distribución (PDU). {MODIX}'],
        ['figs', [
          ['E138', 'Mapa de peligros de Modix (la imagen muestra una BIG-180X; los peligros son similares en toda la gama).'],
          ['E143', 'Calcomanías de peligro en el panel frontal (imagen de Modix).'],
          ['E153', 'Calcomanía «Energía almacenada: esperar 1 minuto antes de desconectar el enchufe».'],
          ['E152', 'Etiquetas de color en las conexiones de la PDU (imagen de Modix).'],
          ['E140', 'Calcomanía de peligro eléctrico en la caja de control del calentador de la cama.'],
        ]],
        ['pendiente', 'Calcomanías de seguridad instaladas en la BIG-Meter V4 de la ACP (frente, PDU, caja eléctrica y caja de control de la cama).'],
        ['av', 'precaucion', 'Si falta o está ilegible alguna calcomanía en el equipo de la ACP, registrarlo en la bitácora y reponerla antes de seguir operando. {ACP}'],
      ]
    },
    {
      id: 'detener', t: 'Pausa, cancelación, paro de emergencia y aislamiento eléctrico', aut: 'OPERADOR', b: [
        ['p', 'Detener la impresora puede significar cuatro cosas muy distintas. Confundirlas es un error frecuente: una **pausa** conserva el trabajo, un **paro de emergencia** lo pierde y **ninguna de las dos deja el equipo sin tensión**.'],
        ['ilus', 'a-detener-niveles', 'Cuatro niveles para detener la BIG-Meter V4, de menor a mayor alcance. {ILUS}'],
        ['tabla', ['Acción', 'Cómo se hace', 'Qué ocurre', 'Se puede continuar', 'Quién'], [
          ['**Pausa**', 'Botón «Pause» en la pantalla o «Pause Print» en DWC (`M25`). También la provoca el sensor de filamento.', 'El firmware detiene el trabajo en la posición actual y ejecuta `pause.g`. El comportamiento de los calentadores durante la pausa depende de ese archivo. {VERIFICAR}', 'Sí: «Resume» (`M24`, ejecuta `resume.g`).', 'Operador'],
          ['**Cancelación**', 'Primero pausar; luego «Cancel» en la pantalla o en DWC.', 'El trabajo termina y se ejecuta `cancel.g` (o `stop.g` si no existe). Si no existe ninguno, se apagan todos los calentadores. {DUET}', 'No: el trabajo se pierde.', 'Operador'],
          ['**Paro de emergencia**', 'Botón STOP de la pantalla, «Emergency Stop» de DWC, botón físico de paro o disparo del detector de choque (`M112`).', 'Los movimientos terminan de inmediato y la Duet se apaga: motores y calentadores controlados por la Duet quedan desactivados. **La fuente de alimentación sigue encendida.** {DUET}', 'No. Hay que reiniciar (`M999`, botón de reinicio o apagar y encender) y volver a referenciar los ejes.', 'Operador'],
          ['**Aislamiento eléctrico**', 'Apagar los interruptores y desconectar la alimentación (enchufe principal de la PDU o los cables de cada toma).', 'El equipo queda sin tensión de red. La fuente puede conservar energía: esperar 1 minuto. {MODIX}', 'Requiere puesta en marcha completa.', 'Técnico autorizado (para intervenir); operador solo en emergencia {ACP}'],
        ], 'Cuatro formas de detener el equipo'],
        ['av', 'advertencia', 'El paro de emergencia de la Duet **no** desconecta la fuente de 24 V. Además, en la BIG-Meter la cama se calienta con corriente alterna gobernada por un controlador Autonics independiente; el fusible de la Duet para la cama no se usa en las impresoras Modix. Si el paro de emergencia corta o no la cama de CA en el equipo de la ACP debe comprobarse. {VERIFICAR} Mientras no se compruebe, considerar que **la cama puede seguir caliente o calentándose** después de un paro.', 'Lo que el paro de emergencia no hace'],
        ['cmd', 'M25', 'Pausa del trabajo en curso desde la pantalla, DWC o una macro.'],
        ['cmd', 'M24', 'Reanuda un trabajo en pausa (ejecuta resume.g).'],
        ['cmd', 'M112', 'Paro de emergencia: es lo que envía el botón STOP de la pantalla.'],
        ['cmd', 'M999', 'Reinicia el firmware después de un paro de emergencia.'],
        ['p', 'La cancelación desde la consola se hace con `M0` **solo cuando el trabajo ya está en pausa**; si no lo está, el firmware responde «Pause the print before attempting to cancel it» y no hace nada. {DUET}'],
      ]
    },
    {
      id: 'botones', t: 'Botones de paro: STOP en pantalla, botón plano y botón de hongo', aut: 'OPERADOR', b: [
        ['p', 'La BIG-Meter V4 incluye de serie la pantalla abatible, el botón de emergencia y el interruptor frontal de encendido. {MODIX} Según la guía de ensamblaje del Meter, el conjunto de pantalla lleva **dos pulsadores de paro** con su propio cable: uno **plano** (entrada ES) y uno **de hongo** (entrada ES-1, solo en máquinas con pantalla abatible). {MODIX}'],
        ['tabla', ['Elemento', 'Dónde está', 'Qué hace según la documentación', 'Comprobar en el equipo de la ACP'], [
          ['**STOP en la pantalla**', 'Esquina superior izquierda de la PanelDue 7i.', 'Envía `M112` (paro de emergencia) y la Duet lo atiende sin esperar los comandos anteriores. {DUET}', 'Funcionamiento y posición en la versión instalada de la pantalla. {VERIFICAR}'],
          ['**«Emergency Stop» en DWC**', 'Barra superior de Duet Web Control.', '«Detiene todas las operaciones de inmediato» (anotación de Modix). {MODIX}', '—'],
          ['**Botón plano (ES)**', 'Panel frontal de la pantalla.', 'Entrada de paro conectada a la caja electrónica. {MODIX}', 'Ubicación real y acción configurada en `config.g`. {VERIFICAR}'],
          ['**Botón de hongo (ES-1)**', 'Cubierta del botón, junto al interruptor frontal; rotulado «RESET – PUSH».', 'Modix lo describe como «botón de reinicio de emergencia (reinicio por software)» que permite detener las impresiones de inmediato. {MODIX}', 'Si deja el controlador en «Halted» o lo reinicia; si corta la cama de CA. {VERIFICAR}'],
          ['**Interruptor frontal**', 'En la misma cubierta (interruptor basculante I/O).', 'Encendido y apagado de fácil acceso. {MODIX}', 'Qué circuitos corta exactamente. {VERIFICAR}'],
        ], 'Dispositivos de paro y encendido'],
        ['ilus', 'a-cadena-paro', 'Origen y efectos del paro de emergencia: lo documentado y lo que falta verificar. {ILUS}'],
        ['figs', [
          ['E155', 'Botón STOP en la esquina superior izquierda de la PanelDue (imagen de Modix tomada en una BIG-40; la interfaz es la misma).'],
          ['E18', 'Pulsador de paro plano (modelo 3D de la guía de ensamblaje).'],
          ['E30', 'Botón de hongo «RESET – PUSH» en su cubierta, con el interruptor basculante a la izquierda (modelo 3D de Modix).'],
          ['E32', 'Pantalla abatible con la cubierta del botón y el interruptor (fotografía de Modix).'],
        ]],
        ['av', 'peligro', 'Ante un choque, atrapamiento, humo o ruido anormal: **pulsar de inmediato cualquier botón de paro**. Si la situación continúa (humo, olor a quemado, la cama sigue calentando), cortar la alimentación con el interruptor y desconectar el equipo, como indica Modix: «En caso de emergencia, pulse el botón “Stop” de la pantalla o desenchufe la impresora». {MODIX}', 'Regla de actuación'],
        ['p', 'La guía de puesta en marcha de Modix también indica que, si algo bloquea el movimiento durante la referencia de ejes, se pulse el botón de paro de la pantalla **o se accione el interruptor principal** para detener el movimiento. {MODIX}'],
        ['video', '-r6oDPEUSdc'],
        ['pendiente', 'Botón plano, botón de hongo e interruptor frontal en el equipo de la ACP, con su rotulación.'],
        ['check', 'seg-prueba-botones', [
          'Con la impresora en reposo y sin trabajo, el técnico autorizado pulsa el STOP de la pantalla y confirma el estado «Halted». {TEC}',
          'Se repite con el botón plano y con el botón de hongo; se anota qué ocurre en cada caso.',
          'Se comprueba si el controlador Autonics de la cama sigue calentando después de cada paro.',
          'Se recupera el equipo con `M999` y se vuelve a referenciar.',
          'Se registra el resultado y la fecha en la bitácora y en [Datos por verificar](#/verificar).',
        ]],
      ]
    },
    {
      id: 'halted', t: 'Después de un paro: estado «Halted» y recuperación', aut: 'OPERADOR', b: [
        ['p', 'Tras un paro de emergencia, la pantalla muestra **«Halted»** en la esquina superior derecha. En ese estado el controlador no acepta trabajos hasta que se reinicia. {MODIX} {DUET}'],
        ['fig', 'C55', 'Pantalla en estado «Halted» tras el disparo del detector de choque (imagen de Modix; la pantalla corresponde a otra impresora de la gama con la misma interfaz).'],
        ['pasos', [
          { t: 'Identificar la causa', d: 'Observar sin tocar las zonas calientes: ¿choque del cabezal, obstrucción, cable enganchado, humo? Si hay riesgo eléctrico o de incendio, aplicar [Qué hacer en una emergencia](#/cap/seguridad/emergencias).', av: ['advertencia', 'No reiniciar mientras la causa siga presente.'] },
          { t: 'Revisar el detector de choque', d: 'Si el LED del detector de choque está encendido, el detector mantendrá el estado «Halted». Modix indica separar ligeramente la cama del sensor hasta que el LED se apague. Para mover la cama debe estar el equipo recuperado: pedir apoyo al técnico.', img: 'C54' },
          { t: 'Reiniciar el controlador', d: 'Enviar `M999` desde la consola, usar la función de reinicio de la pantalla o apagar y encender el equipo. {DUET}' },
          { t: 'Referenciar los ejes', d: 'Después de un paro el firmware no conoce la posición: ejecutar la referencia de ejes (Home All) antes de cualquier movimiento.' },
          { t: 'Inspeccionar y registrar', d: 'Revisar la boquilla, el BLTouch y la superficie de impresión. Registrar el evento en la bitácora.' },
        ]],
        ['av', 'precaucion', 'Modix menciona también desconectar temporalmente el detector de choque de la placa. En este manual esa opción **no se aplica con la electrónica energizada**; solo el técnico autorizado puede hacerlo con el equipo aislado. {TEC}', 'Desconexión del detector'],
        ['guia', 'recuperar-paro'],
        ['diag', 'halted'],
        ['diag', 'detector-choque'],
        ['cmd', 'M581', 'El detector de choque usa el disparador 0 (paro de emergencia): línea `M581 P2 T0 S0 R0` en config.g.'],
      ]
    },
    {
      id: 'electrica', t: 'Seguridad eléctrica', aut: 'TECNICO', b: [
        ['p', 'La BIG-Meter tiene una demanda de corriente elevada: Modix indica que la BIG-Meter y la BIG-180X requieren conexión de **208–240 V, 32 A** y que la PDU se incluye de serie por ese motivo. {MODIX}'],
        ['tabla', ['Requisito', 'Según Modix', 'Equipo de la ACP'], [
          ['Toma de tierra', 'No conectar a una toma sin puesta a tierra.', 'Comprobar con el área eléctrica. {VERIFICAR}'],
          ['Regletas y derivaciones', 'No usar regletas ni ladrones; cada cable a su propia toma.', '—'],
          ['Capacidad de cada toma', 'Cada cable de alimentación a una toma con protección de **15 A o más**.', '{VERIFICAR}'],
          ['Cama caliente', 'Entrada de CA dedicada e independiente de 15 A o más.', '{VERIFICAR}'],
          ['PDU', 'Tripp Lite; enchufe NEMA L6-30P (Norteamérica) o IEC 309 32 A azul (UE/AU/RU).', 'Modelo, enchufe y circuito asignado. {VERIFICAR}'],
          ['Accesibilidad', 'Las tomas deben estar cerca de la impresora y ser fácilmente accesibles.', '{VERIFICAR}'],
          ['Cables', 'Usar solo los cables y conectores suministrados con la impresora.', '—'],
          ['Materiales cercanos', 'Cables y tomas lejos de material inflamable (cortinas, etc.).', '—'],
        ], 'Instalación eléctrica'],
        ['av', 'peligro', 'No abrir la caja de control sin desconectarla antes de la red eléctrica. {MODIX} Esperar 1 minuto después de desconectar (energía almacenada en la fuente). Ningún conector o sensor se conecta o desconecta con la electrónica energizada. {TEC}', 'Caja eléctrica'],
        ['figs', [
          ['E112', 'Conexiones de la BIG-Meter en la PDU: calentadores de cama 1, 2 y 3, puesta a tierra y fuente de alimentación (imagen de Modix).'],
          ['E109', 'Modix prohíbe conectar los cables de la impresora a una regleta.'],
        ]],
        ['p', 'Los procedimientos de conexión se detallan en [Encendido y apagado › Alimentación](#/cap/encendido/alimentacion) y la identificación de los fusibles de la Duet en [Especificaciones › Electrónica](#/cap/especificaciones/electronica).'],
      ]
    },
    {
      id: 'termica', t: 'Riesgos térmicos y de incendio', aut: 'OPERADOR', b: [
        ['p', 'El conjunto del cabezal y la cama alcanzan temperaturas altas: no tocarlos en caliente y dejar enfriar el equipo antes de manipularlo. Al mantener equipo caliente, usar guantes. {MODIX}'],
        ['tabla', ['Zona', 'Temperatura de referencia', 'Fuente'], [
          ['Boquillas (hotend Griffin)', 'Componentes del hotend clasificados para 500 °C, verificados con impresión hasta 340 °C. La boquilla de latón debe cambiarse por una de alta temperatura por encima de 300 °C.', '{MODIX}'],
          ['Cama caliente', 'Máximo 110 °C con cerramiento (especificaciones Gen4). La guía de configuración del calentador indica no superar 120 °C porque el adhesivo del calentador puede dañarse.', '{MODIX} (discrepancia registrada en el cap. 3)'],
          ['Disipador del cabezal', 'El ventilador del disipador funciona por termostato al superar unos 45 °C.', '{MODIX}'],
        ], 'Superficies calientes'],
        ['ul', [
          'Mantener el local con detección de humo y llama operativa. {MODIX}',
          'Mantener extintor adecuado para equipos eléctricos cerca del área, según la normativa de seguridad de la instalación. {ACP}',
          'No dejar rollos de filamento, papel, trapos con alcohol isopropílico ni otros materiales inflamables sobre o dentro de la impresora. {ACP}',
          'Si la cama o una boquilla superan la temperatura indicada o aparece un error de calentador, detener el trabajo y avisar al técnico. Ver [diagnóstico de temperatura inestable](#/diagnostico/temp-inestable).',
        ]],
        ['av', 'advertencia', 'Tras apagar la impresora, la cama de aluminio de 6,35 mm conserva calor durante bastante tiempo. Comprobar la temperatura en la pantalla o en el controlador de la cama antes de retirar piezas o limpiar. {ACP}'],
      ]
    },
    {
      id: 'mecanica', t: 'Riesgos mecánicos', aut: 'OPERADOR', b: [
        ['p', 'Durante el movimiento de cualquier eje, mantener personas y objetos alejados y evitar golpear los ejes en movimiento; mantener la cabeza y cualquier parte del cuerpo lejos del cabezal. {MODIX}'],
        ['tabla', ['Peligro', 'Dónde', 'Medida'], [
          ['Atrapamiento por correas y poleas', 'Ejes X e Y y transmisión Z (debajo de la cama).', 'No introducir las manos con los motores activos; cabello recogido y sin prendas sueltas. {ACP}'],
          ['Aplastamiento por la cama', 'Entre la cama y el pórtico, y debajo de la cama.', 'La cama sube y baja con cuatro husillos: no apoyar manos ni herramientas en su recorrido.'],
          ['Golpe del pórtico o del cabezal', 'Todo el volumen de impresión.', 'Puertas cerradas durante la impresión; abrirlas solo con el equipo en pausa o detenido. {ACP}'],
          ['Tapa superior', 'Tapa abatible con bisagras neumáticas.', 'Abrirla por completo y comprobar que queda sujeta antes de trabajar debajo. {ACP}'],
          ['Movimientos sin referencia', 'Macro «Allow unhomed moves».', 'Modix advierte que en ese estado la impresora obedece cualquier orden, incluso subir la cama a través de la boquilla. Uso solo por el técnico. {TEC}'],
          ['Bordes cortantes', 'Paneles del cerramiento.', 'Usar guantes al manipular paneles. {MODIX}'],
        ], 'Peligros mecánicos'],
        ['av', 'advertencia', 'Deshabilitar los motores (por ejemplo, para mover el cabezal a mano) **no es apagar** la impresora: los calentadores pueden seguir activos y cualquier orden puede volver a energizar los motores.'],
      ]
    },
    {
      id: 'emisiones', t: 'Emisiones, ventilación y materiales', aut: 'OPERADOR', b: [
        ['p', 'Modix indica que las partículas submicrónicas y los gases liberados al fundir el plástico suponen un riesgo para la salud, recomienda instalar un filtro de aire y lo considera **imprescindible** si se imprime con materiales distintos del PLA (PETG, ABS, etc.). {MODIX}'],
        ['ul', [
          'Filtro activo de Modix (MAAF), si está instalado: prefiltro, filtro HEPA y filtro de carbón activo; el HEPA/carbón dura de 6 a 12 meses y el prefiltro de 3 a 6 meses en uso diario. {OPC}',
          'Al terminar, Modix sugiere poner el filtro a velocidad máxima unos minutos antes de abrir las puertas. {MODIX}',
          'Para filamento soluble, consultar la ficha de datos de seguridad de Modix antes del primer uso. {MODIX}',
          'La ventilación del local debe evaluarla Seguridad Ocupacional de la ACP. {ACP}',
        ]],
        ['fig', 'W:Modix_Air_Filter.jpg', 'Filtro de aire activo de Modix (accesorio opcional).'],
        ['p', 'Las propiedades y precauciones de cada material se describen en [Filamentos y materiales](#/cap/materiales).'],
      ]
    },
    {
      id: 'operador-tecnico', t: 'Tareas del operador y del técnico autorizado', aut: 'MIXTO', b: [
        ['p', 'La siguiente matriz es una **propuesta de la ACP** basada en el nivel de riesgo de cada tarea. {ACP} Cuando una guía o comando indique {TEC}, el operador debe detenerse y avisar.'],
        ['tabla', ['Tarea', 'Operador', 'Técnico autorizado'], [
          ['Encender y apagar con la secuencia del manual', 'Sí', 'Sí'],
          ['Pausar, cancelar y usar el paro de emergencia', 'Sí', 'Sí'],
          ['Cargar y retirar filamento, preparar la cama, limpiar la superficie PEI', 'Sí', 'Sí'],
          ['Ejecutar macros de uso diario (LED, mover cabezal al frente, precalentar, cambio de filamento)', 'Sí', 'Sí'],
          ['Iniciar, supervisar y retirar impresiones; babystepping en la primera capa', 'Sí', 'Sí'],
          ['Inspección visual y limpieza externa', 'Sí', 'Sí'],
          ['Calibraciones automáticas (inclinación, compensación, Z offset, IDEX)', 'Con capacitación {ACP}', 'Sí'],
          ['Macros «Allow unhomed moves» y «Allow cold extrusion»', 'No', 'Sí {TEC}'],
          ['Editar `config.g` u otros archivos del sistema', 'No', 'Sí {TEC}'],
          ['Configurar la red WiFi (con autorización de TI)', 'No', 'Sí {TEC}'],
          ['Actualizar firmware de la Duet, del módulo WiFi o de la pantalla', 'No', 'Sí {TEC}'],
          ['Cambiar boquillas, ajustar correas, poleas o sensores', 'No', 'Sí {TEC}'],
          ['Abrir la caja electrónica o la caja de la cama (siempre sin tensión)', 'No', 'Sí {TEC}'],
          ['Configurar el controlador Autonics de la cama', 'No', 'Sí {TEC}'],
          ['Aislamiento eléctrico para intervención', 'Solo en emergencia', 'Sí {TEC}'],
        ], 'Matriz de tareas propuesta'],
      ]
    },
    {
      id: 'emergencias', t: 'Qué hacer en una emergencia', aut: 'OPERADOR', b: [
        ['p', 'Las acciones siguientes combinan las instrucciones de Modix con recomendaciones generales de la ACP. Los números de emergencia y el plan de respuesta de la instalación tienen prioridad. {ACP}'],
        ['tabla', ['Situación', 'Acción inmediata', 'Después'], [
          ['Choque del cabezal contra la pieza o la cama', 'Pulsar STOP o un botón de paro.', 'Ver [recuperación del estado «Halted»](#/cap/seguridad/halted); inspeccionar boquilla y BLTouch.'],
          ['Atrapamiento de mano, cabello o prenda', 'Pulsar el botón de paro más cercano.', 'Si persiste el riesgo, apagar con el interruptor. Atender a la persona y reportar.'],
          ['Humo u olor a quemado', 'Pulsar paro; apagar el interruptor y desconectar la alimentación si es seguro. {MODIX}', 'No volver a encender. Avisar al técnico y a Seguridad.'],
          ['Llama', 'Activar la alarma y seguir el plan de emergencia de la instalación. Cortar la alimentación solo si es seguro.', 'Usar el extintor únicamente con la capacitación correspondiente. {ACP}'],
          ['Cable dañado, chispa o descarga', 'No tocar el equipo. Cortar la alimentación desde la protección del circuito si es posible.', 'Intervención exclusiva del técnico autorizado. {TEC}'],
          ['Pérdida de energía durante una impresión', 'No forzar ningún movimiento.', 'Usar la macro «Power out recovery» según [Encendido › Corte de energía](#/cap/encendido/corte-energia).'],
        ], 'Respuesta a emergencias'],
        ['diag', 'no-enciende'],
        ['guia', 'apagar'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'Safety (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety and Warning Symbols', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/warning-symbols/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety Guidelines', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-guidelines/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Touchscreen (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/touchscreen-v4-meter/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Electronic Box wiring IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Power Supply & Cable Management (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/power-supply-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Bed Heater Configuration (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/bed-heater-configuration-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Crash Detector Calibration', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/crash-detector-calibration/', v: 'Gen4' },
    { cat: 'Modix', t: 'Tech Specs Generation 4 (copia archivada del 03-10-2023)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4' },
    { cat: 'RepRapFirmware', t: 'G-code reference: M112, M999, M25, M24, M0, M581', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes', v: 'RRF 3.x' },
    { cat: 'Duet', t: 'Duet 2 WiFi/Ethernet Hardware Overview', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Duet_2_family/Duet_2_WiFi_Ethernet_Hardware_Overview', v: 'Duet 2' },
    { cat: 'Videos', t: 'stop button V4', a: 'Modix Support', u: 'https://www.youtube.com/watch?v=-r6oDPEUSdc', v: 'Gen4' },
  ],
});
