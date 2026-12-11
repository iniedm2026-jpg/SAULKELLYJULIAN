/* Capítulo 17 · Laminado de modelos 3D (guía desde cero).
   Fuentes: V4 – Pre-printing checklist, Troubleshoot: Layer Shift, Troubleshoot: Clog/Under Extrusion, PETG + PLA As Support
   Material, PETG + Water-Soluble Support (Modix); Tech Specs Gen4 archivadas; DWC Manual (Duet3D).
   Los valores sin respaldo del fabricante se marcan {ACP} como recomendación general propuesta. */
MDX.cap({
  id: 'laminado',
  n: 17,
  t: 'Laminado de modelos 3D',
  icon: 'cube',
  resumen: 'Guía desde cero para preparar una pieza en el laminador: importar, orientar, escalar, elegir material y boquilla, definir capa, paredes, relleno, soportes, adhesión, temperaturas, velocidades y retracción, revisar la vista previa, estimar tiempo y consumo, exportar y transferir a la BIG-Meter V4.',
  aut: 'OPERADOR',
  portada: 'C113',
  secs: [
    {
      id: 'antes', t: 'Antes de empezar', aut: 'OPERADOR',
      b: [
        ['p', 'Este capítulo usa como referencia PrusaSlicer con los perfiles V4 de Modix, porque es el laminador de las guías IDEX oficiales. Los conceptos son los mismos en Cura, OrcaSlicer y Simplify3D; cambian los nombres de los menús.'],
        ['ilus', 'c-flujo-laminado', 'Flujo de trabajo: modelo → laminador con perfil Modix → vista previa → envío a DWC → impresión supervisada.'],
        ['check', 'lam-requisitos', [
          'Laminador instalado con el perfil BIG-Meter V4 ([capítulo 16](#/cap/laminador)).',
          'Diámetro de boquilla de T0 y T1 conocido.',
          'Material y fabricante del filamento conocidos, con su hoja técnica.',
          'Para IDEX: calibraciones completas (apriete del hotend y carga de filamento, BLTouch, Z offset, Tilt, compensación de cama y XY) {MODIX}.',
          'Requisitos de la pieza definidos: uso, tolerancias, resistencia y acabado {ACP}.'
        ]],
        ['guia', 'preparar-modelo'],
        ['p', 'Video de apoyo (de terceros, no oficial de Modix): laminado para una BIG-Meter.'],
        ['video', 'UtQmxm-joH0']
      ]
    },
    {
      id: 'abrir-seleccionar', t: 'Abrir el laminador, seleccionar la impresora y el modo', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Seleccionar la impresora', d: 'En el selector de impresora, elegir el perfil **BIG-Meter V4** importado. En Cura aparece como «Modix V4 BIG-Meter» {MODIX}.', img: 'C124' },
          { t: 'Seleccionar el perfil de impresión', d: 'En PrusaSlicer hay tres selectores: **Print settings** (laminado), **Filament** (material) y **Printer** (máquina). Ejemplo del perfil IDEX de Modix: «IDEX full support», «Modix PETG support / PLA support» y la impresora correspondiente {MODIX}.' },
          { t: 'Definir el modo de impresión', d: 'Un solo cabezal (T0 o T1) o dos cabezales (material principal y soporte). El modo condiciona el área útil de la cama ([capítulo 16](#/cap/laminador/idex-colocacion)) y los modos disponibles se describen en el [capítulo 14](#/cap/modos-idex).' }
        ]],
        ['av', 'info', 'Activar el modo experto (Expert Mode) para ver todos los ajustes. Al pasar el ratón sobre un ajuste, PrusaSlicer muestra su explicación {MODIX}.']
      ]
    },
    {
      id: 'importar', t: 'Importar el modelo (STL, 3MF u otros)', aut: 'OPERADOR',
      b: [
        ['p', 'Formatos habituales: **STL** (solo geometría) y **3MF** (geometría y, según el programa, unidades, colores y ajustes). Ambos se abren con arrastrar y soltar o con el menú de importación del laminador.'],
        ['ul', [
          'Exportar el STL desde el CAD en **alta calidad**: con baja resolución los triángulos se ven en la pieza y los círculos se vuelven polígonos, lo que genera cambios bruscos de velocidad {MODIX}.',
          'Revisar las unidades: un modelo diseñado en pulgadas aparece 25,4 veces más pequeño {ACP}.',
          'Si el laminador advierte errores de malla, repararlos antes de laminar; algunos archivos con errores no se pueden imprimir {MODIX}.'
        ]],
        ['fig', 'C141', 'Archivo STL de alta calidad (superficie lisa) frente a uno de baja calidad (triángulos visibles).']
      ]
    },
    {
      id: 'posicionar', t: 'Posicionar, escalar, rotar y orientar', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Apoyar la cara correcta', d: 'Rotar la pieza para que su cara más plana y amplia quede sobre la cama (herramienta «Place on face»). Mejora la adhesión y reduce soportes {ACP}.' },
          { t: 'Orientar según la carga', d: 'Las piezas FFF son más débiles entre capas. Orientar para que las cargas principales no separen las capas {ACP}.' },
          { t: 'Escalar', d: 'Usar escala uniforme. Comprobar las dimensiones finales en el panel del objeto y compararlas con el plano.' },
          { t: 'Ubicar en la cama', d: 'Con un cabezal, respetar las franjas de Y; con IDEX, ubicar el objeto entre 75 mm del frente y 50 mm del fondo {MODIX}. Dejar espacio para la torre de purga a la izquierda del objeto {MODIX}.' },
          { t: 'Costura Z (seam)', d: 'Ubicar el inicio de cada capa en la cara menos visible. En el ejemplo de Modix, la costura alineada a la «esquina más aguda» quedaba al frente y se movió atrás {MODIX}.', img: 'C111' }
        ]],
        ['av', 'precaucion', 'Las piezas que ocupan casi toda la cama concentran riesgos de deformación y de uniones entre placas. Revisar el [capítulo 15](#/cap/cama) antes de laminar piezas de gran formato.']
      ]
    },
    {
      id: 'material-boquilla', t: 'Seleccionar material y boquilla', aut: 'OPERADOR',
      b: [
        ['ul', [
          'Elegir el perfil de filamento del material real. El diámetro debe ser **1,75 mm**; Modix no admite 2,85 mm {MODIX}.',
          'El diámetro de boquilla del perfil debe coincidir con la boquilla física instalada en cada cabezal {MODIX}.',
          'Para materiales abrasivos (con fibra de carbono o vidrio) se requiere boquilla templada; ver [capítulo 9](#/cap/materiales).',
          'Con boquilla de latón, no superar 300 °C: para más temperatura, Modix indica cambiar a una boquilla apta {MODIX}.'
        ]],
        ['fig', 'C145', 'Identificación de boquillas Volcano por puntos (tabla publicada por Modix).'],
        ['p', 'Las fichas de cada material (temperaturas, secado, adhesión) están en el [selector de materiales](#/materiales).']
      ]
    },
    {
      id: 'capa', t: 'Altura de capa', aut: 'OPERADOR',
      b: [
        ['p', 'La altura de capa define el acabado y el tiempo: capas más gruesas imprimen más rápido pero marcan más el escalonado. Una primera capa más gruesa que el resto puede mejorar la adhesión {MODIX}.'],
        ['tabla', ['Boquilla', 'Detalle', 'General', 'Rápido'], [
          ['0,4 mm', '0,12–0,16 mm', '0,20 mm', '0,28 mm'],
          ['0,6 mm', '0,20 mm', '0,30 mm', '0,40 mm'],
          ['0,8 mm', '0,30 mm', '0,40 mm', '0,60 mm']
        ], 'Alturas de capa orientativas {ACP} (no superar el 75 % del diámetro de boquilla)'],
        ['av', 'nota', 'Los valores de la tabla son una referencia general propuesta, no datos del fabricante. Los perfiles oficiales de Modix tienen prioridad.']
      ]
    },
    {
      id: 'paredes-relleno', t: 'Paredes, capas sólidas y relleno', aut: 'OPERADOR',
      b: [
        ['dl', [
          ['Paredes (perímetros, vertical shells)', 'Más paredes mejoran la resistencia de la pieza {MODIX}.'],
          ['Capas superiores e inferiores (horizontal shells)', 'Más capas sólidas mejoran la resistencia y cierran mejor la superficie superior {MODIX}.'],
          ['Densidad de relleno', 'Un porcentaje mayor mejora la resistencia y aumenta tiempo y material {MODIX}.'],
          ['Patrón de relleno', 'Cada patrón tiene características distintas. **Rectilinear** es el más rápido y funciona bien en la mayoría de las piezas {MODIX}.']
        ]],
        ['tabla', ['Uso de la pieza', 'Paredes', 'Sólidas sup./inf.', 'Relleno'], [
          ['Maqueta o prototipo visual', '2', '3 / 3', '10–15 %'],
          ['Pieza funcional ligera', '3', '4 / 4', '20–30 %'],
          ['Pieza funcional con carga', '4–6', '5 / 5', '40–60 %']
        ], 'Valores orientativos {ACP}']
      ]
    },
    {
      id: 'soportes', t: 'Soportes', aut: 'OPERADOR',
      b: [
        ['p', 'Los soportes sostienen voladizos y puentes. Ajustes de Modix para PrusaSlicer {MODIX}:'],
        ['tabla', ['Ajuste', 'Valor o criterio'], [
          ['Support material', 'Activar «Generate support» y «Auto-generated supports»'],
          ['Style', '«Snug» sigue la forma del objeto; funciona mejor con material soluble'],
          ['Contact Z distance', '0–0,1 mm para una superficie inferior lisa (con material de soporte distinto)'],
          ['Pattern', 'Rectilinear: estructura estable y fácil de retirar; Rectilinear grid si se necesita más rigidez'],
          ['Pattern spacing', '1–3 mm para piezas con muchos detalles; 10 mm para geometrías simples'],
          ['Interface layers', '3 capas'],
          ['Interface pattern / spacing', 'Rectilinear; espaciado 0 (capa sólida)'],
          ['XY separation', '1–2 mm']
        ], 'Soportes: ajustes según Modix'],
        ['h', 'Soportes con IDEX'],
        ['ul', [
          'En **Multiple extruders**, el valor 2 asigna el soporte o su interfaz al cabezal secundario; el valor 1, al primario {MODIX}.',
          'Imprimir la estructura del soporte con el primario y solo la interfaz con el secundario reduce mucho el material de soporte {MODIX}.',
          'Con PETG y soporte de PLA, debe haber zonas donde el PETG toque la cama; si casi toda la pieza apoya en soporte, se pueden agregar columnas de refuerzo en el modelo {MODIX}.'
        ]],
        ['figs', [['C112', 'Vista previa: el modelo necesita soportes y no se activaron (Modix).'], ['C113', 'El mismo modelo con soportes y la costura Z movida atrás (Modix).']]],
        ['video', 'FlAu04tiadU']
      ]
    },
    {
      id: 'adhesion', t: 'Adhesión a la cama', aut: 'OPERADOR',
      b: [
        ['dl', [
          ['Falda (skirt)', 'Líneas alrededor del objeto, a cierta distancia. Purga material viejo antes de empezar y permite comprobar a simple vista la nivelación {MODIX}.'],
          ['Borde (brim)', 'Líneas unidas al contorno del objeto que aumentan la superficie de adhesión {MODIX}.'],
          ['Primera capa', 'Más lenta que el resto para lograr adhesión y exactitud {MODIX}; con temperatura igual o algo mayor {MODIX}.']
        ]],
        ['av', 'precaucion', 'PETG sobre la cara lisa del PEI puede adherirse de forma permanente; en ese caso Modix aconseja pegamento en barra o Magigoo. La cara texturizada (recubrimiento en polvo) facilita el retiro {MODIX}.'],
        ['p', 'Superficie instalada en la ACP y su preparación: [capítulo 15](#/cap/cama).']
      ]
    },
    {
      id: 'temperaturas-retraccion', t: 'Temperaturas, ventilador y retracción', aut: 'OPERADOR',
      b: [
        ['ul', [
          'Temperatura de boquilla: la del fabricante del filamento para boquilla de 0,4 mm. Si hay subextrusión o atascos frecuentes, subir unos 5 °C {MODIX}.',
          'Con boquillas mayores, subir unos 10 °C por cada 0,2 mm adicionales de diámetro {MODIX}.',
          'Ventilador de capa: la primera capa siempre sin ventilador; para PLA y PETG se enciende a partir de la segunda capa como mínimo {MODIX}.',
          'ABS se imprime normalmente sin ventilador; puede ayudar un 15 % solo en puentes {MODIX}.',
          'Retracción: 0,4 mm para la mayoría de los materiales con el cabezal Griffin y boquillas de 0,4/0,6 mm; velocidad 40 mm/s (20 mm/s si el engranaje muerde el filamento) {MODIX}.',
          'Boquillas grandes: menos retracción y, a veces, longitud extra al reanudar (Extra length on start / Deretraction extra length). Ejemplo de Modix: PLA con 0,8 mm, 0,4 mm de retracción + 0,4 mm extra {MODIX}.',
          'Lift Z (Z-hop) de 0,5–1 mm en desplazamientos; 1 mm con boquillas mayores a 0,4 mm o con Super Volcano {MODIX}.'
        ]],
        ['h', 'IDEX: temperatura de espera'],
        ['p', 'La boquilla estacionada se enfría a una temperatura de espera para que el material no se degrade ni gotee. Modix lo hace con `G10` en el G-code del filamento (P = herramienta, R = espera, S = impresión) {MODIX}. Con materiales solubles es además necesaria una retracción en el cambio de herramienta {MODIX}.']
      ]
    },
    {
      id: 'velocidades', t: 'Velocidades', aut: 'OPERADOR',
      b: [
        ['tabla', ['Elemento', 'Criterio de Modix'], [
          ['Perímetros internos, relleno, relleno sólido, soporte', 'Pueden ir rápido para reducir tiempo'],
          ['Perímetro exterior, perímetros pequeños, capa superior, interfaz de soporte, relleno de huecos', 'Lento, para buena calidad superficial y menos vibración'],
          ['Puentes', 'Más lento, para que no se descuelguen'],
          ['Primera capa', 'Lenta, para adhesión y exactitud'],
          ['Desplazamientos', 'Rápidos para reducir tiempo y goteo']
        ], 'Velocidad por elemento (guía IDEX de Modix)'],
        ['av', 'advertencia', 'Modix recomienda **hasta 100 mm/s** tanto para impresión como para desplazamiento para evitar desplazamiento de capas, y menos según la geometría o el material {MODIX}. La especificación Gen4 menciona hasta 250 mm/s en borrador y 350 mm/s en desplazamiento con boquilla de 0,4 mm; ante la diferencia, este manual adopta el criterio conservador de 100 mm/s {ACP}.', 'Límite de velocidad'],
        ['ul', [
          'Boquilla de 0,4 mm: aproximadamente 10–100 mm/s {MODIX}.',
          'Boquilla de 0,8 mm: extruye al menos cuatro veces más plástico; velocidad máxima de unos 50 mm/s {MODIX}.',
          'Nunca imponer aceleraciones desde el laminador (Machine limits en «Ignore») {MODIX}.'
        ]]
      ]
    },
    {
      id: 'vista-previa', t: 'Laminar y revisar la vista previa', aut: 'OPERADOR',
      b: [
        ['p', 'Después de laminar (Slice), la vista previa muestra cada capa y el tipo de línea. Modix recomienda revisarla siempre antes de imprimir {MODIX}:'],
        ['check', 'lam-vista-previa', [
          'No hay errores de malla que dejen la pieza incompleta.',
          'No hay huecos en zonas que deberían ser sólidas o sin soporte.',
          'Los soportes están donde se necesitan.',
          'Cada elemento usa el extrusor correcto (T0/T1).',
          'Las velocidades son las esperadas (vista «movement speed»).',
          'Las retracciones están en las zonas deseadas.',
          'La costura Z está en la cara menos visible.',
          'En IDEX: torre de purga y escudo presentes, escudo primero en la lista.'
        ]],
        ['fig', 'C113', 'Vista previa corregida: soportes activos y costura Z en la parte trasera (Modix).']
      ]
    },
    {
      id: 'tiempo', t: 'Tiempo de impresión y consumo de material', aut: 'OPERADOR',
      b: [
        ['ul', [
          'El laminador estima tiempo, longitud y peso del filamento. Introducir densidad y costo del filamento permite estimar el consumo y el costo {MODIX}.',
          'En IDEX, sumar unos 30 s por cada cambio de herramienta, que el laminador no incluye {MODIX}.',
          'DWC puede **simular** el archivo sin calentar ni mover ejes y obtener un tiempo más exacto {DUET}.',
          'Comparar el peso estimado con el filamento disponible en el carrete y verificar que no haya nudos {MODIX}.'
        ]],
        ['av', 'info', 'Antes de un trabajo largo, Modix recomienda enviar primero una impresión pequeña de prueba {MODIX}.']
      ]
    },
    {
      id: 'exportar-transferir', t: 'Exportar el G-code y transferirlo a la impresora', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Exportar', d: 'Exportar como .gcode con un nombre descriptivo: pieza, material, boquilla y fecha, sin caracteres especiales (ej. `soporte_PETG_04_2026-12-03.gcode`) {ACP}.' },
          { t: 'Abrir DWC', d: 'Desde una computadora de la red autorizada, abrir Duet Web Control ([capítulo 7](#/cap/dwc)).' },
          { t: 'Subir el archivo', d: 'En **Jobs › Upload G-Code File(s)**, o arrastrando el archivo al botón. El archivo aparece en la lista con su información si el laminador la incluye en el encabezado {DUET}.', img: 'C71' },
          { t: 'Iniciar estando presente', d: 'Hacer clic en el archivo para iniciarlo cuando el operador esté frente al equipo. «Upload & Start» sube e inicia de inmediato {MODIX}.', img: 'C70' }
        ]],
        ['av', 'precaucion', 'No subir archivos mientras otra impresión está en curso {DUET}.']
      ]
    },
    {
      id: 'verificar', t: 'Verificar antes de ejecutar', aut: 'OPERADOR',
      b: [
        ['check', 'lam-antes-de-ejecutar', [
          'El archivo corresponde a la pieza, al material y a la boquilla instalados.',
          'El filamento cargado coincide con el del archivo (T0 y T1).',
          'El tiempo y el material disponibles alcanzan.',
          'Se completó la lista «Antes de imprimir» del [capítulo 18](#/cap/primera-impresion/antes).',
          'El operador estará presente durante la referencia de ejes y la primera capa {MODIX}.'
        ]]
      ]
    },
    {
      id: 'reducir-tiempo', t: 'Reducir el tiempo sin comprometer la calidad', aut: 'OPERADOR',
      b: [
        ['p', 'En gran formato, una pieza puede tardar días. Estas medidas reducen el tiempo; deben aplicarse según la función de la pieza {ACP}:'],
        ['tabla', ['Medida', 'Efecto', 'Precaución'], [
          ['Orientar para reducir soportes y altura', 'Menos capas y menos soporte', 'Considerar la dirección de las cargas'],
          ['Boquilla de mayor diámetro (0,6 u 0,8 mm)', 'Menos capas y líneas más anchas: piezas mucho más rápidas aunque se imprima más lento {MODIX}', 'Menos detalle; recalibrar IDEX al cambiar boquilla'],
          ['Capa más alta en zonas sin detalle', 'Menos capas', 'No superar el 75 % del diámetro de boquilla'],
          ['Patrón rectilinear y relleno moderado', 'Rectilinear es el patrón más rápido {MODIX}', 'Mantener el relleno que exija la carga'],
          ['Menos paredes en piezas no estructurales', 'Menos recorrido', 'Mantener 2 paredes como mínimo'],
          ['Soporte con espaciado amplio (10 mm) en geometrías simples', 'Menos material y tiempo {MODIX}', 'Detalles pequeños requieren 1–3 mm'],
          ['En IDEX, solo la interfaz con el segundo material', 'Menos material de soporte y menos cambios {MODIX}', 'Cada cambio cuesta unos 30 s'],
          ['Desplazamientos rápidos', 'Reduce tiempo y goteo {MODIX}', 'Respetar el límite de 100 mm/s del manual']
        ], 'Estrategias para reducir el tiempo de impresión'],
        ['av', 'peligro', 'No reducir el tiempo aumentando aceleraciones o superando los límites de velocidad: provoca desplazamiento de capas y puede dañar la máquina {MODIX}.']
      ]
    }
  ],
  fuentes: [
    { cat: 'Modix', t: 'V4 – Pre-printing checklist (Inspect G-code)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'Gen4' },
    { cat: 'Modix', t: 'Troubleshoot: Layer Shift (STL, Z-hop, velocidad, aceleración)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/' },
    { cat: 'Modix', t: 'Troubleshoot: Clog/Under Extrusion (temperaturas y velocidad por boquilla)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { cat: 'IDEX', t: 'PETG + PLA As Support Material (ajustes de PrusaSlicer)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/petg-pla-support/', v: 'Gen4 IDEX' },
    { cat: 'IDEX', t: 'PETG + Water-Soluble Support', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex_petg_soluble/', v: 'Gen4 IDEX' },
    { cat: 'Modix', t: 'Tech Specs – Generation 4 (velocidades, boquillas)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4, 03-10-2023' },
    { cat: 'Duet', t: 'Duet Web Control Manual (Jobs, Upload, Simulate)', a: 'Duet3D', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' },
    { cat: 'Laminadores', t: 'Base de conocimiento de PrusaSlicer', a: 'Prusa Research', u: 'https://help.prusa3d.com/category/prusaslicer_204' },
    { cat: 'Videos', t: 'Modix Big Meter Slicing (video de terceros)', a: 'SWOSU', u: 'https://www.youtube.com/watch?v=UtQmxm-joH0' }
  ]
});
