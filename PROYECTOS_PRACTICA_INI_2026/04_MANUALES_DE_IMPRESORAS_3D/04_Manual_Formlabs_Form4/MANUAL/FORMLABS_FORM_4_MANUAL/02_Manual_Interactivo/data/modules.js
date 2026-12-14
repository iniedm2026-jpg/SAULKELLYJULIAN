/* =====================================================================
   Datos de módulos: partes del manual, ficha técnica oficial, checklists
   y referencias. Etiquetas: [oficial] [SDS] [TDS] [ACP] [opcional]
   [verificar] [tecnico]. Las listas de verificación reúnen indicaciones
   oficiales de Formlabs (capítulos 2, 11, 15, 17, 18 y 19) y se marcan
   [ACP] cuando la redacción o el agrupamiento son propuesta interna.
   ===================================================================== */
var FL4 = window.FL4 = window.FL4 || {};

FL4.parts = [
  { id: 'pp', titulo: 'Primeros pasos', caps: [1, 2, 3, 4, 5, 6, 7, 8] },
  { id: 'op', titulo: 'Operación', caps: [9, 10, 11, 12, 13, 14, 15, 16] },
  { id: 'pos', titulo: 'Posprocesamiento', caps: [17, 18, 19, 20, 21, 22] },
  { id: 'mant', titulo: 'Mantenimiento', caps: [23, 24, 25, 26, 27, 28, 29, 30] },
  { id: 'sop', titulo: 'Diagnóstico y soporte', caps: [31, 32, 33, 34, 35] }
];

/* Ficha técnica: valores publicados por Formlabs en la página oficial de especificaciones. */
FL4.specs = {
  fecha: 'diciembre de 2026',
  fuente: 'https://formlabs.com/3d-printers/resin/tech-specs/',
  nota: 'Valores anunciados por el fabricante; el desempeño real depende del material, la geometría y la configuración. [oficial]',
  grupos: [
    { t: 'Tecnología', filas: [
      ['Tecnología', 'Estereolitografía enmascarada (MSLA) [oficial]'],
      ['Motor de impresión', 'Low Force Display™ (LFD) [oficial]'],
      ['Componentes clave', 'Unidad de retroiluminación (Backlight Unit), Light Processing Unit 4 (LPU 4), Release Texture, tanque de película flexible, sistemas de control inteligente y manejo automático de resina [oficial]'],
      ['Fuente de luz', '60 LED de longitud de onda uniforme con matriz de lentes plano-convexas y refrigeración por aire integrada; 405 nm; 16 mW/cm² en el plano de curado; píxel de 50 µm [oficial]'],
      ['Sensor de fuerza', 'Sensor de fuerza del eje Z: optimiza la calidad y la velocidad según la geometría y el material [oficial]'],
      ['Soportes', 'Generación automática; retiro con poco esfuerzo (light-touch) [oficial]']
    ] },
    { t: 'Impresión', filas: [
      ['Volumen de impresión (an × pr × al)', '20,0 × 12,5 × 21,0 cm (5,3 L) [oficial]'],
      ['Área de impresión', '250 cm² [oficial]'],
      ['Longitud máxima de pieza', '27,3 cm [oficial]'],
      ['Resolución XY', '50 µm, con antialiasing preajustado para resolución subpíxel [oficial]'],
      ['Grosor de capa', '25–200 µm (depende del material) [oficial]'],
      ['Velocidad', 'Hasta 100 mm/h como máximo; 45 mm/h de media con resinas de uso general; 30–40 mm/h típico con materiales funcionales [oficial]'],
      ['Tolerancias dimensionales típicas (XY)', '1–30 mm: ±0,15 % (mín. ±0,02 mm); 31–80 mm: ±0,2 % (mín. ±0,06 mm); 81–150 mm: ±0,3 % (mín. ±0,15 mm) [oficial]'],
      ['Fiabilidad', '99 %, medida por un laboratorio externo independiente [oficial]'],
      ['Materiales', '23 materiales Formlabs, o de terceros mediante Open Material Mode (el catálogo de la tienda puede listar más; ver capítulo 9) [oficial]'],
      ['Materiales biocompatibles', 'No (disponibles en la Form 4B) [oficial]']
    ] },
    { t: 'Resina y tanque', filas: [
      ['Cartuchos', '1 cartucho, tipo Resin Cartridge V2 [oficial]'],
      ['Calentamiento de resina', 'Por conducción de alta velocidad con medición de temperatura por infrarrojos; calienta la resina a 25–45 °C según el material [oficial]'],
      ['Vida útil estimada del tanque', 'Más de 75 000 capas con cualquier material Formlabs (p. ej., unas 190 impresiones de un modelo de 39 mm de altura media a 100 µm). Es una estimación del fabricante, no una vida útil garantizada [oficial]']
    ] },
    { t: 'Sensores y control', filas: [
      ['Sensores', 'Calentamiento con sensor infrarrojo, nivel de resina por ultrasonido, sensor de fuerza del eje Z, celda de carga del cartucho, sensor de nivelación de la impresora y cámara [oficial]'],
      ['Cámara', 'Integrada, 2592 × 1944 (5 MP); monitoreo remoto, historial y timelapses; puede desactivarse, cubrirse o retirarse [oficial]'],
      ['Pantalla', 'Táctil interactiva de 7" (1280 × 800). Idiomas: inglés, alemán, francés, español, italiano, japonés y chino simplificado [oficial]'],
      ['Alertas', 'En pantalla, SMS o correo vía Dashboard, altavoz y notificaciones de Form Mobile App [oficial]']
    ] },
    { t: 'Equipo e instalación', filas: [
      ['Dimensiones de la impresora (an × pr × al)', '39,8 × 36,7 × 55,4 cm [oficial]'],
      ['Espacio mínimo de acceso (an × pr × al)', '40,7 × 47,8 × 84,4 cm [oficial]'],
      ['Peso', '18,3 kg [oficial]'],
      ['Entorno de funcionamiento', '18–28 °C [oficial]'],
      ['Alimentación', '100–240 V CA, 4,8 A, 50/60 Hz, 480 W [oficial]'],
      ['Conectividad', 'Wi-Fi (2,4 y 5 GHz; IEEE 802.11 b/g/n/ac; WPA/WPA2), Ethernet (1000 Mbit) y USB-C 2.0. La conexión institucional debe definirla Tecnología de la Información [verificar]']
    ] },
    { t: 'Software', filas: [
      ['Programas', 'PreForm, Dashboard y Form Mobile App [oficial]'],
      ['Requisitos de PreForm', 'Windows 10 de 64 bits o posterior (ARM no compatible) o macOS 13 o posterior; OpenGL 2.1; 4 GB de RAM (8 GB recomendados) [oficial]'],
      ['Archivos de PreForm', 'STL, OBJ, 3MF, otros formatos de malla y formatos CAD nativos; salida en archivo FORM [oficial]'],
      ['Dashboard', 'Gestión de impresiones e impresoras en la nube; su uso institucional requiere autorización [ACP]']
    ] }
  ]
};

/* Checklists de operación (se guardan en este navegador). */
FL4.checklists = {
  'antes-imprimir': {
    t: 'Antes de imprimir',
    nota: 'Reúne indicaciones oficiales de las secciones 2.3, 11.5, 15.1, 15.2 y 15.3. Agrupamiento propuesto por la ACP.',
    items: [
      'Temperatura del área entre 18 y 28 °C y ventilación adecuada [oficial]',
      'Guantes de nitrilo o neopreno (no de látex) y gafas de seguridad puestos; SDS del material a mano [SDS]',
      'Agua y jabón disponibles para la piel; no comer, beber ni fumar en el área [oficial]',
      'Tanque inspeccionado con la espátula de plástico: sin resina curada ni residuos, bandas de desgaste limpias y parte inferior limpia [oficial]',
      'Labio del tanque, por donde se desliza el mezclador, limpio [oficial]',
      'Mezclador sin daños ni residuos y con el brazo completamente asentado [oficial]',
      'Plataforma limpia y seca, bien sujeta con su pestillo [oficial]',
      'Cartucho agitado, sin fugas, dentro de su vida útil, insertado a ras y con la tapa de ventilación abierta [oficial]',
      'Cartucho, tanque y trabajo de PreForm del mismo material y versión [oficial]',
      'Estado de la impresora «Ready» tras confirmar tanque y plataforma en la pantalla [oficial]',
      'Primera impresión de un usuario nuevo supervisada por un operador capacitado [ACP]'
    ]
  },
  'despues-imprimir': {
    t: 'Después de imprimir',
    nota: 'Reúne indicaciones oficiales de las secciones 15.7 y 15.9. Agrupamiento propuesto por la ACP.',
    items: [
      'Plataforma retirada con guantes, levantando su pestillo [oficial]',
      'Si el trabajo supera 19,0 cm de altura, retirar también el tanque para sacar la pieza [oficial]',
      'Piezas separadas en el soporte de retiro, con la herramienta orientada lejos del cuerpo (o flexionando la Flex sin apuntarla a la cara) [oficial]',
      'Resina derramada limpiada en la impresora; tanque manejado con cuidado [oficial]',
      'Plataforma limpia: IPA y toallas para resina líquida, espátula para la curada [oficial]',
      'Tanque inspeccionado antes de la siguiente impresión o antes de guardarlo [oficial]',
      'Si no se va a imprimir de nuevo: tapa de ventilación cerrada y cartucho retirado de la impresora [oficial]',
      'Guantes y toallas con resina desechados según el procedimiento institucional de residuos [ACP]',
      'Impresión registrada en la bitácora (fecha, usuario, material y versión, tanque, resultado e incidencias) [ACP]'
    ]
  },
  'lavado-curado': {
    t: 'Lavado, secado y curado',
    nota: 'Reúne indicaciones oficiales de los capítulos 17, 18 y 19. Los tiempos y temperaturas se toman siempre de la tabla oficial del material.',
    items: [
      'Tiempo de lavado tomado de la tabla oficial del material (los preajustes de la Form Wash no son tiempos por material) [oficial]',
      'Form Wash con la tapa exterior cerrada cuando no se usa [oficial]',
      'Lavado registrado con «# Washes» para estimar el cambio de solvente [oficial]',
      'Piezas completamente secas antes del poscurado; la Form Cure no ventila el solvente [oficial]',
      'Ninguna resina sin curar, parcialmente curada o solvente sobre la plataforma giratoria de la Form Cure [oficial]',
      'Tiempo y temperatura de curado tomados de la tabla oficial del material y del modelo de Form Cure [oficial]',
      'Modelo de Form Wash y Form Cure instalado confirmado en el equipo [verificar]',
      'Solvente usado y residuos gestionados según el procedimiento institucional; nunca por el desagüe [ACP]'
    ]
  },
  seguridad: {
    t: 'Seguridad química y del área',
    nota: 'Reúne indicaciones de las SDS y de las secciones 2.x del manual. Las medidas institucionales son propuestas ACP pendientes de aprobación.',
    items: [
      'SDS de cada resina y solvente disponibles en el área [SDS]',
      'Ventilación adecuada; evitar respirar nieblas, vapores o aerosoles [SDS]',
      'IPA y TPM manipulados en un área bien ventilada, lejos de chispas y fuentes de ignición [oficial]',
      'Área separada de equipos que generen polvo o chispas [oficial]',
      'Contacto con la piel: lavar con agua y jabón abundantes; nunca con IPA ni solventes [SDS]',
      'Contacto con los ojos: enjuagar con agua durante varios minutos y buscar atención médica [SDS]',
      'Material de contención de derrames disponible (toallas absorbentes, bolsas, guantes) [ACP]',
      'Evaluación de la ventilación del local solicitada a Seguridad y Ambiente [ACP]',
      'Procedimiento institucional de residuos confirmado para resina, solvente, guantes y piezas [verificar]'
    ]
  }
};

/* Las referencias (FL4.referencias) se generan en data/referencias.js a partir de las fuentes citadas. */
