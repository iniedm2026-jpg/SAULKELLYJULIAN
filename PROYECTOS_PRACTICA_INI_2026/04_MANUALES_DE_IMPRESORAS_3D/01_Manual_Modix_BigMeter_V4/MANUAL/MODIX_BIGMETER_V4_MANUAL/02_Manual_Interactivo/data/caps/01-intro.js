/* Capítulo 1 · Introducción, objetivo y alcance.
   Fuentes: especificaciones Generación 4 de Modix (modix3d.com/tech-specs, copia archivada del 03-10-2023),
   página Generation 4 de Modix, guías V4 del área de clientes de Modix (support.modix3d.com).
   Los usos propuestos para la ACP se identifican con {ACP}. */
MDX.cap({
  id: 'intro',
  n: 1,
  t: 'Introducción, objetivo y alcance',
  icon: 'book',
  resumen: 'Qué es la Modix BIG-Meter V4, para qué se utiliza, qué configuración tiene el equipo de la ACP (IDEX con controlador Duet 2 WiFi y Duex 5), cómo está organizado este manual y qué puede hacer cada nivel de personal.',
  aut: 'OPERADOR',
  portada: 'W:BIG-Meter-V4_web.jpg',
  secs: [
    {
      id: 'que-es', t: '¿Qué es la Modix BIG-Meter V4?', aut: 'OPERADOR', b: [
        ['p', 'La **Modix BIG-Meter V4** es una impresora 3D de gran formato que fabrica piezas depositando capas de plástico fundido (tecnología FFF, «Fused Filament Fabrication», también llamada FDM). Su volumen de impresión de fábrica es de aproximadamente **1010 × 1010 × 1010 mm**, es decir, cerca de un metro cúbico, lo que permite imprimir en una sola pieza objetos que en una impresora de escritorio tendrían que dividirse en muchas partes. {MODIX}'],
        ['fig', 'W:BIG-Meter-V4_web.jpg', 'Modix BIG-Meter V4 con cerramiento, pantalla abatible y portacarretes lateral (imagen oficial de Modix).'],
        ['p', 'El fabricante es **Modix Modular Technologies Ltd.** (Israel). La «V4» corresponde a la **Generación 4** de sus impresoras, que comparten un mismo núcleo de diseño: perfiles de aluminio de 40 × 40 mm, guías lineales HIWIN, controlador Duet 2 WiFi con placa de expansión Duex 5, cabezal Griffin y rutinas de calibración automáticas. {MODIX}'],
        ['dl', [
          ['Modelo', 'BIG-Meter, Generación 4 (V4).'],
          ['Configuración del equipo de la ACP', 'IDEX: dos cabezales de impresión con movimiento independiente (T0 y T1). Ver [Sistema IDEX](#/cap/idex).'],
          ['Controlador', 'Placa Duet 2 WiFi con RepRapFirmware y placa de expansión Duex 5. Ver [Especificaciones](#/cap/especificaciones/electronica).'],
          ['Interfaces', 'Pantalla táctil Duet3D PanelDue 7i (7 pulgadas) y Duet Web Control (DWC) desde un navegador en la red local.'],
          ['Filamento', '1,75 mm de diámetro, de cualquier fabricante («open filament»). {MODIX}'],
        ]],
        ['av', 'info', 'Este manual trata **solo la Generación 4**. La BIG-Meter de la generación siguiente (otra familia de controladores Duet3D, cabezales con bus CAN y otra pantalla) y otros modelos de Modix (BIG-60, BIG-120X, BIG-120Z, BIG-180X) tienen datos distintos y no deben usarse como referencia para este equipo.', 'No confundir generaciones'],
      ]
    },
    {
      id: 'para-que-sirve', t: 'Para qué sirve: aplicaciones industriales', aut: 'OPERADOR', b: [
        ['p', 'Según Modix, la Generación 4 está orientada a imprimir piezas grandes con mayor velocidad y fiabilidad, a reducir el posprocesado y a fabricar modelos con geometrías internas gracias al sistema IDEX y a los soportes solubles. {MODIX}'],
        ['tabla', ['Aplicación', 'Ejemplo de uso', 'Por qué conviene esta impresora'], [
          ['Prototipado de gran formato', 'Carcasas, cubiertas, conductos y piezas de ensayo a escala real.', 'Una sola impresión de hasta ~1 m por lado evita uniones y pegados.'],
          ['Maquetas de ingeniería', 'Maquetas a escala de estructuras, terrenos o equipos para presentaciones técnicas.', 'Volumen amplio y posibilidad de imprimir por secciones grandes.'],
          ['Utillaje y plantillas', 'Escantillones, guías de marcado, soportes y plantillas de taller.', 'Piezas planas o largas en un solo trabajo.'],
          ['Moldes y modelos', 'Modelos para moldes de fibra, contramoldes y formas de colado.', 'Superficies continuas sin divisiones.'],
          ['Geometrías complejas', 'Piezas con cavidades internas o voladizos con soporte soluble o separable.', 'El cabezal T1 imprime el material de soporte. Ver [Modos IDEX](#/cap/modos-idex).'],
          ['Repuestos no críticos', 'Tapas, protectores y adaptadores de uso general.', 'Material y diseño propios; validar resistencia antes de usar.'],
        ], 'Aplicaciones típicas (los ejemplos concretos para la ACP son propuestas)'],
        ['av', 'precaucion', 'Una pieza impresa en 3D **no sustituye** a un repuesto certificado en aplicaciones estructurales, eléctricas, de presión o de seguridad sin una evaluación de ingeniería. {ACP}', 'Uso de las piezas impresas'],
        ['figs', [
          ['W:IMG_20221030_122351.jpg', 'Retiro de una pieza de gran formato de la BIG-Meter (imagen oficial de Modix).'],
          ['W:IMG_20221030_123658.jpg', 'BIG-Meter en operación: el operador consulta la pantalla abatible (imagen oficial de Modix).'],
        ]],
      ]
    },
    {
      id: 'configuracion-acp', t: 'Configuración del equipo instalado en la ACP', aut: 'OPERADOR', b: [
        ['p', 'La BIG-Meter V4 se vende con varias opciones. Esta tabla resume lo que la documentación de Modix indica como **incluido de fábrica** en la BIG-Meter y lo que debe confirmarse en el equipo de la División de Ingeniería.'],
        ['tabla', ['Elemento', 'Según Modix (BIG-Meter Gen4)', 'Equipo de la ACP'], [
          ['Cerramiento (paneles, puertas y tapa)', 'Incluido {MODIX}', 'Instalado {VERIFICAR}'],
          ['Guías HIWIN en el eje Z', 'Incluidas {MODIX}', '{VERIFICAR}'],
          ['Placa de expansión Duex', 'Incluida {MODIX}', 'Duex 5 {VERIFICAR}'],
          ['Pantalla abatible y botón de emergencia', 'Incluidos {MODIX}', '{VERIFICAR}'],
          ['Ruedas (casters)', 'Incluidas {MODIX}', '{VERIFICAR}'],
          ['IDEX (segundo cabezal)', 'Opcional {OPC}', 'Instalado: T0 adelante y T1 atrás (confirmado por el usuario).'],
          ['Herramienta de calibración IDEX', 'Accesorio de Modix {OPC}', '{VERIFICAR}'],
          ['Unidad de distribución (PDU)', 'Incluida en la BIG-Meter {MODIX}', '{VERIFICAR}'],
          ['Filtro de aire activo (MAAF)', 'Opcional {OPC}', '{VERIFICAR}'],
          ['Cama magnética', 'Opcional {OPC}', '{VERIFICAR}'],
        ], 'Equipamiento de fábrica frente a equipo instalado'],
        ['p', 'Los datos propios del equipo (versión de firmware, boquillas instaladas, laminador, número de serie, etc.) se reúnen en [Datos por verificar](#/verificar). Mientras no se confirmen en el equipo, el manual los presenta con la etiqueta {VERIFICAR}.'],
        ['pendiente', 'Vista frontal completa de la BIG-Meter V4 de la ACP en su ubicación, con puertas cerradas, pantalla y portacarretes visibles.'],
        ['pendiente', 'Etiqueta de lote y número de serie (calcomanía de la caja electrónica) del equipo de la ACP.'],
      ]
    },
    {
      id: 'objetivo', t: 'Objetivo del manual', aut: 'OPERADOR', b: [
        ['p', 'Este manual tiene como objetivo que el personal de la División de Ingeniería pueda **operar, calibrar, mantener y diagnosticar** la BIG-Meter V4 de forma segura y repetible, aunque no tenga experiencia previa con impresoras de gran formato.'],
        ['ul', [
          'Explicar el funcionamiento del equipo y la función de cada componente.',
          'Describir paso a paso los procedimientos de uso diario, calibración y mantenimiento preventivo.',
          'Ayudar a identificar fallas mediante árboles de diagnóstico y tablas de síntomas.',
          'Separar con claridad lo que puede hacer un operador de lo que corresponde a un técnico autorizado.',
          'Indicar el origen de cada dato (Modix, Duet3D, fabricante del componente o propuesta de la ACP).',
        ]],
      ]
    },
    {
      id: 'alcance', t: 'Alcance: qué incluye y qué no incluye', aut: 'OPERADOR', b: [
        ['tabla', ['Incluye', 'No incluye'], [
          ['Operación de la BIG-Meter V4 IDEX con controlador Duet 2 WiFi y Duex 5.', 'Otros modelos de Modix ni la Generación 3 o 5.'],
          ['Encendido, apagado, pantalla táctil, Duet Web Control y red local.', 'Configuración de la red institucional, cortafuegos o acceso remoto desde internet.'],
          ['Calibraciones documentadas por Modix (BLTouch, inclinación, compensación, Z offset, IDEX).', 'Modificaciones de hardware o de firmware no documentadas por Modix.'],
          ['Mantenimiento preventivo y correctivo de primer nivel.', 'Reparación de placas electrónicas o de la fuente de alimentación.'],
          ['Diagnóstico seguro y criterios para escalar al técnico autorizado.', 'Trabajo eléctrico interno con el equipo energizado.'],
          ['Laminado y preparación de trabajos con los perfiles oficiales.', 'Diseño de piezas o validación estructural de piezas impresas.'],
        ], 'Alcance del manual'],
        ['av', 'nota', 'Los módulos interactivos de este manual (simulación de Duet Web Control, mapa de alturas, animaciones IDEX, calendario, bitácora) son **educativos y de consulta**. El manual no se conecta con la impresora, no envía comandos y no cambia ninguna configuración. {SIM}'],
      ]
    },
    {
      id: 'niveles', t: 'Personal y niveles de autorización', aut: 'OPERADOR', b: [
        ['p', 'Modix indica que la impresora está destinada a **profesionales con conocimientos básicos de electrónica, mecánica e informática**, y que no debe ser utilizada por personas que no conozcan las instrucciones de operación y seguridad. {MODIX} Para aplicar este principio en la ACP se proponen dos niveles: {ACP}'],
        ['tabla', ['Nivel', 'Perfil', 'Tareas típicas'], [
          ['**OPERADOR**', 'Personal capacitado con este manual para el uso diario.', 'Encender y apagar, cargar filamento, limpiar la cama, ejecutar macros de uso diario, iniciar y supervisar impresiones, inspecciones visuales, registro en la bitácora.'],
          ['**TÉCNICO AUTORIZADO** {TEC}', 'Personal designado por la División con formación en electromecánica y en RepRapFirmware.', 'Abrir la caja eléctrica (sin tensión), ajustar correas y poleas, cambiar boquillas y sensores, editar archivos del sistema, actualizar firmware, configurar la red con TI.'],
        ], 'Niveles de autorización propuestos'],
        ['av', 'info', 'Cada sección, guía y comando del manual indica el nivel requerido. Si una tarea está marcada {TEC}, el operador debe detenerse y avisar al técnico autorizado.', 'Cómo se indica el nivel'],
        ['p', 'La matriz completa de tareas se encuentra en [Seguridad › Operador y técnico autorizado](#/cap/seguridad/operador-tecnico).'],
      ]
    },
    {
      id: 'como-usar', t: 'Cómo usar este manual', aut: 'OPERADOR', b: [
        ['ul', [
          '**Menú lateral:** capítulos agrupados por partes y módulos interactivos (componentes, diagnóstico, comandos, calendario, bitácora).',
          '**Buscador (Ctrl + K):** encuentra palabras en español o inglés, con o sin acentos, por ejemplo «BLTouch», «ZC0», «M552» o «no sale filamento».',
          '**Asistente:** responde preguntas con el contenido verificado del manual e indica cuando no encuentra información.',
          '**Guías paso a paso:** procedimientos con una imagen por paso, lectura en voz alta y lista de comprobación final.',
          '**Diagnóstico:** preguntas y respuestas que conducen a la causa probable y al procedimiento seguro.',
          '**Marcadores e historial:** se guardan solo en este navegador.',
        ]],
        ['p', 'Las primeras guías recomendadas para una persona nueva son las siguientes:'],
        ['guia', 'encender'],
        ['guia', 'cargar-t0'],
        ['guia', 'primera-impresion'],
        ['guia', 'apagar'],
      ]
    },
    {
      id: 'convenciones', t: 'Convenciones, etiquetas y avisos', aut: 'OPERADOR', b: [
        ['h', 'Etiquetas de origen de la información'],
        ['tabla', ['Etiqueta', 'Significado'], [
          ['{MODIX}', 'Dato o procedimiento oficial de Modix (guías V4 del área de clientes o especificaciones Gen4).'],
          ['{DUET}', 'Dato oficial de Duet3D (documentación de RepRapFirmware, Duet Web Control o PanelDue).'],
          ['{COMP}', 'Dato oficial del fabricante del componente (HIWIN, Bondtech, BLTouch, Mobil, etc.).'],
          ['{ACP}', 'Recomendación propuesta por la ACP. **No es una política institucional aprobada** ni un requisito del fabricante.'],
          ['{OPC}', 'Accesorio u opción que puede no estar instalado.'],
          ['{VERIFICAR}', 'Dato que debe comprobarse físicamente en el equipo de la ACP.'],
          ['{TEC}', 'Tarea reservada al técnico autorizado.'],
          ['{SIM}', 'Simulación educativa: no se conecta con la impresora.'],
          ['{ILUS}', 'Ilustración propia del manual, no es una fotografía ni un plano oficial.'],
        ], 'Etiquetas de origen'],
        ['h', 'Niveles de aviso'],
        ['av', 'peligro', 'Riesgo de lesión grave, choque eléctrico o incendio. Detenerse y seguir exactamente las instrucciones.', 'PELIGRO'],
        ['av', 'advertencia', 'Riesgo de lesión o de daño importante al equipo.', 'ADVERTENCIA'],
        ['av', 'precaucion', 'Riesgo de daño menor, de pieza defectuosa o de pérdida de calibración.', 'PRECAUCIÓN'],
        ['av', 'info', 'Información técnica útil para comprender el procedimiento.', 'INFORMACIÓN'],
        ['av', 'ok', 'Resultado correcto o criterio de aceptación.', 'CORRECTO'],
        ['av', 'opcional', 'Accesorio opcional o paso que depende de un accesorio.', 'OPCIONAL'],
        ['h', 'Nomenclatura de ejes y cabezales'],
        ['dl', [
          ['X', 'Desplazamiento de la viga (pórtico) de izquierda a derecha; la mueven dos motores, delantero y trasero.'],
          ['Y', 'Desplazamiento del cabezal **T0** (primario) a lo largo de la viga, de adelante hacia atrás.'],
          ['U', 'Desplazamiento del cabezal **T1** (secundario) sobre la misma viga. {VERIFICAR} letra exacta del eje en config.g.'],
          ['Z', 'Desplazamiento vertical de la cama, accionada por cuatro motores y cuatro husillos de bolas.'],
          ['T0 / T1', 'Herramienta 0 (cabezal primario, trabaja hacia el frente) y herramienta 1 (cabezal secundario, trabaja hacia atrás).'],
          ['E0 / E1', 'Motores de los extrusores del cabezal primario y secundario.'],
        ]],
        ['ilus', 'a-ejes-idex', 'Disposición de los ejes de la BIG-Meter V4 IDEX vista desde arriba. {ILUS}'],
      ]
    },
    {
      id: 'glosario', t: 'Glosario básico', aut: 'OPERADOR', b: [
        ['dl', [
          ['Babystepping', 'Ajuste fino de la altura Z durante la impresión, normalmente en la primera capa.'],
          ['Bed Tilt (inclinación)', 'Calibración que iguala la altura de las cuatro esquinas de la cama moviendo cada motor Z por separado. No es lo mismo que la compensación de la cama.'],
          ['Bed Leveling / compensación (mapa de alturas)', 'Medición de la cama en muchos puntos; el firmware corrige la altura durante la impresión con el archivo heightmap.csv.'],
          ['BLTouch', 'Sensor de contacto con un pin retráctil que mide la altura de la cama.'],
          ['Detector de atascos (clog detector)', 'Codificador por el que pasa el filamento; detecta atascos, nudos, fin de filamento o subextrusión. No es el detector de choque.'],
          ['Detector de choque (crash detector)', 'Sensor inductivo que detiene la máquina si el cabezal choca con la cama.'],
          ['DWC', 'Duet Web Control: interfaz del controlador en un navegador.'],
          ['Duex 5', 'Placa de expansión con cinco controladores de motor adicionales, conectada a la Duet 2 WiFi.'],
          ['G-code', 'Lenguaje de órdenes que interpreta el firmware (por ejemplo, `G28` para la referencia de ejes).'],
          ['Halted', 'Estado de parada de emergencia del controlador; requiere reinicio.'],
          ['Home / referencia de ejes', 'Movimiento automático que lleva cada eje a su final de carrera para conocer su posición. En la V4 la referencia X-Y está en la esquina delantera izquierda.'],
          ['IDEX', 'Independent Dual Extruder: dos cabezales que se mueven de forma independiente.'],
          ['PEI', 'Lámina de polieterimida pegada sobre las placas de aluminio; es la superficie de impresión.'],
          ['PID', 'Ajuste del control de temperatura de un calentador.'],
          ['RRF', 'RepRapFirmware, el firmware del controlador Duet.'],
          ['Z offset', 'Distancia entre la punta de la boquilla y el punto de disparo del sensor; no es la nivelación de la cama.'],
        ]],
      ]
    },
    {
      id: 'documento', t: 'Estado del documento y fuentes', aut: 'OPERADOR', b: [
        ['av', 'nota', 'Material de consulta y capacitación **de uso interno** de la División de Ingeniería. No constituye una publicación oficialmente aprobada por la Autoridad del Canal de Panamá ni por Modix Modular Technologies. Las imágenes y procedimientos de Modix y Duet3D pertenecen a sus autores y se utilizan con fines internos de capacitación.', 'Identificación del documento'],
        ['p', 'Prioridad de fuentes utilizada: 1) documentación oficial de la BIG-Meter V4; 2) documentación del kit IDEX; 3) macros y archivos oficiales de Modix; 4) documentación de Duet3D y RepRapFirmware de la versión soportada; 5) fabricantes de componentes; 6) videos oficiales; 7) manual Modix anterior de la ACP (revisado); 8) otras fuentes técnicas identificadas. Las discrepancias encontradas se registran en el capítulo correspondiente y en [Datos por verificar](#/verificar).'],
        ['p', 'Las referencias completas, con URL y fecha de consulta, se encuentran en [Referencias](#/referencias).'],
        ['video', 'aGBRLB6vkn8'],
        ['video', 'QiwWEXLTzk4'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'Tech Specs Generation 4 (copia archivada del 03-10-2023)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4' },
    { cat: 'Modix', t: 'Generation 4', a: 'Modix Modular Technologies', u: 'https://www.modix3d.com/generation4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-v4/', v: 'Gen4' },
    { cat: 'Modix', t: 'Centro de soporte Modix (área de clientes)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/', v: 'Gen4' },
    { cat: 'Videos', t: 'Modix BIG-Meter V4 overview', a: 'Modix', u: 'https://www.youtube.com/watch?v=aGBRLB6vkn8', v: 'Gen4' },
  ],
});
