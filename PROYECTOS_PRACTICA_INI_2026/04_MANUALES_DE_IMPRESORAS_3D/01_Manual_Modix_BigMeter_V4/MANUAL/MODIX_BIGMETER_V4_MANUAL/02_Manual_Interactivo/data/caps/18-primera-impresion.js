/* Capítulo 18 · Primera impresión.
   Fuentes: V4 – Pre-printing checklist, V4 – Test Print & Bed Compensation Test, General Troubleshooting, General Macros
   Guide, Safety Guidelines (Modix); DWC Manual y M290 (Duet3D); Tech Specs Gen4 archivadas. */
MDX.cap({
  id: 'primera-impresion',
  n: 18,
  t: 'Primera impresión',
  icon: 'play',
  resumen: 'Guía completa desde la preparación hasta el retiro de la pieza: impresiones de prueba oficiales de Modix, listas de verificación por etapa, cómo reconocer una primera capa correcta, ajuste con babystepping, cuándo pausar, cancelar o detener, y qué revisar antes de apagar.',
  aut: 'OPERADOR',
  portada: 'C69',
  secs: [
    {
      id: 'objetivo', t: 'Objetivo y pruebas oficiales de Modix', aut: 'OPERADOR',
      b: [
        ['p', 'La primera impresión confirma que la calibración es correcta y que el operador domina el flujo completo. Modix propone dos pruebas después de calibrar: un **cubo de 30 × 30 mm** y una **impresión de validación de malla** (líneas y círculos repartidos por toda la cama) {MODIX}.'],
        ['tabla', ['Prueba', 'Para qué sirve', 'Archivo'], [
          ['Cubo de prueba (primario)', 'Primera indicación de que todo funciona antes de la validación de malla', '«Modix Cube Test»: carpeta con un G-code por diámetro de boquilla {MODIX}'],
          ['Cubo de prueba (secundario)', 'Lo mismo para el cabezal T1', '«Cube Secondary» {MODIX}'],
          ['Validación de malla METER', 'Confirmación visual de que la cama queda plana en toda su superficie', '«Bed_Compensation_METER» {MODIX}']
        ], 'Impresiones de prueba de la guía V4 de Modix'],
        ['ul', [
          'Los G-code de prueba están configurados para **PLA**, el material más fácil y que mejor muestra los resultados {MODIX}.',
          'Elegir el archivo del diámetro de boquilla instalado; el diámetro está en el nombre del archivo {MODIX}.',
          'Con PLA y cerramiento, mantener **puertas y tapa abiertas**: si la temperatura interior supera el punto de ablandamiento del PLA puede atascarse {MODIX}.',
          'Resultado esperado de la validación: líneas lo bastante planas para adherirse y lo bastante altas para despegarse con facilidad {MODIX}.'
        ]],
        ['figs', [['C67', 'Cubo de prueba de 30 × 30 mm en el laminador (Modix).'], ['C68', 'Impresión de validación de malla sobre la cama de una impresora Modix.']]],
        ['av', 'info', 'Los archivos se descargan desde la guía «V4 – Test Print & Bed Compensation Test» del área de clientes de Modix. Antes de usarlos, confirmar el nombre del archivo correspondiente a la boquilla instalada {VERIFICAR}.'],
        ['guia', 'primera-impresion']
      ]
    },
    {
      id: 'antes', t: 'Antes de imprimir', aut: 'OPERADOR',
      b: [
        ['p', 'Lista basada en la lista previa a la impresión de Modix {MODIX}, con agregados ACP marcados {ACP}.'],
        ['check', 'pi-antes', [
          'Limpiar la cama con toalla de papel y alcohol isopropílico de 90 % o más, **antes** de calentarla {MODIX}.',
          'Hacer los ajustes del material: temperatura de boquilla y cama, cerramiento abierto o cerrado, adhesivo si corresponde, ventilador de capa {MODIX}.',
          'Precalentar la cama y dar tiempo a que la temperatura se estabilice {MODIX}.',
          'Engranaje del extrusor sin restos de filamento; limpiar con cepillo de latón si es necesario {MODIX}.',
          'Ventiladores del disipador girando (arrancan por encima de unos 45 °C de boquilla) {MODIX}.',
          'Boquilla sin restos de filamento adheridos; sin plástico saliendo por encima del bloque calefactor {MODIX}.',
          'BLTouch: la punta sobresale un poco en reposo y el LED rojo está encendido; si no se ve la punta, está dañado {MODIX}.',
          'Ventilador de capa bien colocado: dirigido a la boquilla y por encima de su punta {MODIX}.',
          'Tubos PTFE sin enredos {MODIX}.',
          'Filamento correcto cargado, suficiente y sin nudos {MODIX}.',
          'G-code revisado en la vista previa {MODIX}.',
          'Para un trabajo largo, se hizo antes una impresión pequeña de prueba {MODIX}.',
          'Zona de impresión libre de objetos y herramientas; nadie trabajando dentro del equipo {ACP}.',
          'Extintor accesible y detector de humo operativo en el recinto {MODIX} {ACP}.'
        ]],
        ['figs', [['C107', 'Boquilla limpia, punta del BLTouch en su lugar y ventilador de capa sobre la punta de la boquilla (Modix).'], ['C108', 'Engranaje de tracción: revisar que no tenga filamento entre los dientes (Modix).'], ['C109', 'Ventilador del disipador girando (Modix).'], ['C110', 'Revisión del carrete: material correcto, cantidad suficiente y sin nudos (Modix).']]],
        ['av', 'peligro', 'El alcohol isopropílico es inflamable y se evapora rápido: no aplicarlo con la cama caliente ni derramarlo hacia el calentador, los motores o los cables del eje Z. En caso de contacto con los ojos, enjuagar con agua por al menos 15 minutos y buscar atención médica {MODIX}.', 'Limpieza con IPA'],
        ['guia', 'limpiar-cama']
      ]
    },
    {
      id: 'cargar-archivo', t: 'Cargar e iniciar el archivo', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Cargar el filamento', d: 'Cargar el filamento en el cabezal que se va a usar (ver [capítulo 10](#/cap/filamento)).' },
          { t: 'Subir el G-code', d: 'En Duet Web Control, **Jobs › Upload G-Code File(s)**, o **Upload & Start** para subir e iniciar de inmediato {MODIX}.', img: 'C70' },
          { t: 'Iniciar desde la lista', d: 'En Jobs, hacer clic sobre el archivo y confirmar. La impresora calienta y comienza {MODIX}.', img: 'C71' },
          { t: 'Desde la pantalla táctil', d: 'También puede iniciarse desde la lista de archivos de la pantalla; la interfaz es similar a la web {MODIX}. Recorrido exacto de menús en la pantalla instalada: {VERIFICAR}.' }
        ]],
        ['guia', 'cargar-t0'],
        ['guia', 'cargar-t1']
      ]
    },
    {
      id: 'referencia', t: 'Referencia de ejes (homing) presencial', aut: 'OPERADOR',
      b: [
        ['av', 'advertencia', 'Estar **siempre presente** durante la referencia de ejes para comprobar que funciona correctamente. Modix no recomienda iniciar la impresión ni la referencia de forma remota {MODIX}.', 'Presencia obligatoria'],
        ['p', 'Secuencia esperada en el eje Y según Modix: la cama baja 5 mm, el cabezal va al final de carrera de Y y lo toca dos veces, y la cama vuelve a subir 5 mm {MODIX}. Si un eje no se detiene en su final de carrera, sigue empujando o se mueve en sentido contrario, se detiene el equipo y se consulta el [capítulo 30](#/cap/finales).'],
        ['diag', 'no-homing']
      ]
    },
    {
      id: 'primera-capa', t: 'Durante la primera capa', aut: 'OPERADOR',
      b: [
        ['p', 'La primera capa debe observarse completa. Señales descritas por Modix {MODIX}:'],
        ['tabla', ['Estado', 'Señales'], [
          ['Boquilla demasiado baja', 'Crestas en la superficie, efecto ondulado o material raspado; de lado se ve la boquilla casi tocando la cama o enterrándose; las primeras capas salen más anchas (pata de elefante).'],
          ['Boquilla demasiado alta', 'Huecos entre líneas, paredes que no se unen al interior, poca adhesión; a veces una base más pequeña.'],
          ['Altura correcta', 'Superficie plana, sin crestas, y el perímetro unido con el interior.']
        ], 'Reconocer la primera capa'],
        ['fig', 'C69', 'Comparación de Modix: demasiado baja, demasiado alta, aceptable y perfecta.'],
        ['figs', [['C101', 'Demasiado baja: crestas visibles (Modix).'], ['C102', 'Demasiado alta: líneas separadas (Modix).'], ['C103', 'Correcta: superficie plana (Modix).']]],
        ['ilus', 'c-primera-capa', 'Corte transversal de la línea depositada según la altura de la boquilla.'],
        ['h', 'Ajuste fino con babystepping'],
        ['p', 'Mientras se imprime la primera capa se puede subir o bajar la boquilla en pasos pequeños. En la pantalla, botón **Baby step** de la pestaña de estado; en DWC, panel **Z Babystepping** de la página Status {MODIX}.'],
        ['figs', [['C104', 'Pantalla de estado con el botón «Baby step» (Modix).'], ['C105', 'Ventana de babystepping en la pantalla: pasos de 0,02 mm (Modix).'], ['C106', 'Babystepping en la página Status de DWC: pasos de 0,05 mm (Modix).']]],
        ['ul', [
          'La pantalla mueve 0,02 mm por pulsación y DWC 0,05 mm; Modix aconseja usar la pantalla porque el paso web es más grueso {MODIX}.',
          'Valores positivos suben el cabezal (alejan la boquilla) y negativos lo bajan {DUET}.',
          'El ajuste de babystepping **no se conserva** al reiniciar el equipo {MODIX}. Si se necesitó un ajuste notable, corregir el Z offset ([capítulo 11](#/cap/bltouch)).'
        ]],
        ['ilus', 'c-babystep', 'Sentido del babystepping.'],
        ['check', 'pi-primera-capa', [
          'Referencia de ejes presenciada y correcta.',
          'La falda o el borde se adhieren en todo su recorrido.',
          'Las líneas quedan planas y unidas, sin crestas ni huecos.',
          'No hay zonas de la cama con defecto distinto (si las hay, revisar compensación).',
          'El ventilador de capa no se activa en la primera capa.',
          'No hay ruidos anormales ni roces.'
        ]],
        ['guia', 'z-offset']
      ]
    },
    {
      id: 'durante', t: 'Durante la impresión', aut: 'OPERADOR',
      b: [
        ['check', 'pi-durante', [
          'Temperaturas estables en boquilla y cama.',
          'Sin avisos en la consola (por ejemplo, temperatura alta en drivers).',
          'La pieza sigue adherida; sin esquinas levantadas.',
          'Sin hilos acumulándose ni material enredado en el cabezal.',
          'En IDEX: la boquilla en espera no gotea sobre la pieza y la torre de purga se mantiene estable.',
          'Filamento avanzando sin nudos ni enredos.',
          'Revisiones periódicas registradas según el turno {ACP}.'
        ]],
        ['p', 'El seguimiento detallado se explica en el [capítulo 19](#/cap/monitoreo).']
      ]
    },
    {
      id: 'cancelar', t: 'Cuándo pausar, cancelar o detener', aut: 'OPERADOR',
      b: [
        ['p', 'Pausar, cancelar y detener de emergencia **no son lo mismo**. Elegir la acción según la situación:'],
        ['tabla', ['Situación', 'Acción', 'Cómo'], [
          ['Cambio de filamento, revisión breve', '**Pausar** y luego reanudar', 'Pantalla o DWC (Pause). La macro Filament change pausa, lleva el cabezal al frente izquierdo y descarga el filamento {MODIX}.'],
          ['Pieza despegada, spaghetti, desplazamiento de capas, primera capa irrecuperable, material equivocado', '**Cancelar** la impresión', 'Pausar y luego cancelar desde la pantalla o DWC; se ejecuta la macro de cancelación del equipo {DUET}.'],
          ['Choque, ruido de golpe, humo, olor a quemado, chispas, riesgo para personas', '**Paro de emergencia**', 'STOP en la pantalla o «Emergency Stop» en DWC, o el botón de emergencia del frente; si hay fuego o humo, desconectar la alimentación si es seguro hacerlo {MODIX}.']
        ], 'Pausa, cancelación y paro de emergencia'],
        ['av', 'peligro', 'Si hay fuego, humo denso o riesgo eléctrico, la prioridad es la seguridad de las personas: activar el paro de emergencia, desconectar si es seguro, avisar y aplicar el procedimiento de emergencia del edificio. Ver [capítulo 2](#/cap/seguridad).', 'Emergencia'],
        ['av', 'precaucion', 'Tras un paro de emergencia el controlador se reinicia y pierde la referencia de los ejes. Seguir la guía de recuperación antes de volver a imprimir.'],
        ['guia', 'recuperar-paro']
      ]
    },
    {
      id: 'finalizar', t: 'Al finalizar: retirar la pieza', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Esperar el enfriamiento', d: 'La lámina PEI suelta la pieza cuando la cama se enfría a temperatura ambiente {MODIX}. No forzar la pieza con la cama caliente.' },
          { t: 'Retirar con cuidado', d: 'Usar guantes y, si es necesario, una espátula plástica en ángulo bajo, sin rayar el PEI; las rayas aparecen después en la cara inferior de las piezas {MODIX}. Las piezas grandes se retiran entre dos personas {ACP}.', img: 'W:IMG_20221030_122351.jpg' },
          { t: 'Inspeccionar la lámina PEI', d: 'Después de retirar la pieza, revisar la lámina en busca de daños o desgaste {MODIX}.' },
          { t: 'Si hubo una falla', d: 'Revisar posibles daños: si el BLTouch se dañó, si el cabezal se mueve libremente y si el equipo puede hacer la referencia de X, Y y Z uno por uno {MODIX}. Ante desplazamiento de capas o atasco, ir a las guías correspondientes.' }
        ]],
        ['av', 'opcional', 'La cama magnética removible de Modix (lámina de acero flexible con PEI) permite retirar las piezas doblando la lámina, sin esperar ni usar espátula {MODIX} {OPC}. Superficie instalada en la ACP: {VERIFICAR}.'],
        ['check', 'pi-al-finalizar', [
          'Pieza retirada con la cama fría.',
          'Restos de filamento retirados de la cama y del área de impresión.',
          'Lámina PEI sin rayas, burbujas ni zonas levantadas.',
          'Boquillas sin plástico adherido.',
          'Resultado registrado en la bitácora (pieza, material, tiempo, incidencias) {ACP}.'
        ]]
      ]
    },
    {
      id: 'apagar', t: 'Antes de apagar', aut: 'OPERADOR',
      b: [
        ['check', 'pi-antes-de-apagar', [
          'No hay trabajo en curso ni en pausa.',
          'Calentadores de boquillas y cama apagados.',
          'Ambas boquillas por debajo de 50 °C antes de cortar la energía, para que el ventilador del disipador siga enfriando mientras tanto {ACP}.',
          'Filamentos higroscópicos retirados y guardados sellados {ACP}.',
          'Puertas cerradas y área limpia.'
        ]],
        ['p', 'La secuencia de apagado del equipo se describe en el [capítulo 5](#/cap/encendido).'],
        ['guia', 'apagar']
      ]
    },
    {
      id: 'registro', t: 'Registro de la primera impresión', aut: 'OPERADOR',
      b: [
        ['p', 'Registrar en la [bitácora](#/bitacora) la fecha, el operador, el archivo, el material, las boquillas, el resultado de la primera capa y cualquier ajuste de babystepping aplicado {ACP}.'],
        ['pendiente', 'Fotografía de la primera impresión de prueba (cubo y validación de malla) realizada en la BIG-Meter V4 de la ACP, sobre su cama, para usar como referencia institucional.']
      ]
    }
  ],
  fuentes: [
    { cat: 'Modix', t: 'V4 – Test Print & Bed Compensation Test', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/', v: 'Gen4' },
    { cat: 'Modix', t: 'V4 – Pre-printing checklist', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'Gen4' },
    { cat: 'Modix', t: 'General Troubleshooting (secuencia de referencia del eje Y)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/general-troubleshooting/' },
    { cat: 'Modix', t: 'V4 – General Macros Guide (Filament change)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-general-macros-guide/', v: 'Gen4' },
    { cat: 'Modix', t: 'Safety Guidelines', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-guidelines/' },
    { cat: 'Modix', t: 'Tech Specs – Generation 4 (PEI y cama magnética)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4, 03-10-2023' },
    { cat: 'RepRapFirmware', t: 'M290: Baby stepping', a: 'Duet3D', u: 'https://docs.duet3d.com/User_manual/Reference/Gcodes#m290-baby-stepping', v: 'RRF 3.x' },
    { cat: 'Duet', t: 'Duet Web Control Manual (Status, Job Control)', a: 'Duet3D', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' }
  ]
});
