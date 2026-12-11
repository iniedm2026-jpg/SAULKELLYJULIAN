/* Capítulo 28 · Mantenimiento de la electrónica.
   Fuentes: Modix «Electronic box wiring – IDEX», «Electronic box assembly – IDEX», «Power supply (V4)»,
   «General Troubleshooting», «Troubleshoot – Layer shift», «Bed heater configuration (V4)», «Safety (V4)»;
   Duet3D «Duet 2 WiFi/Ethernet Hardware Overview». Propuestas propias marcadas {ACP}. */
MDX.cap({
  id: 'mant-electronica',
  n: 28,
  t: 'Mantenimiento de la electrónica',
  icon: 'cpu',
  resumen: 'Qué puede inspeccionar el operador desde el exterior y qué corresponde al técnico dentro de la caja electrónica: ventilador y filtro de la caja, ventiladores del cabezal, cableado, cadenas portacables, fusibles de la placa Duet, controlador de la cama y alimentación.',
  aut: 'MIXTO',
  portada: 'E37',
  secs: [
    { id: 'alcance', t: 'Alcance: operador y técnico', aut: 'OPERADOR', b: [
      ['ilus', 'd-niveles-electrico', 'Inspección exterior (operador) y trabajo interior (técnico).'],
      ['tabla', ['Tarea', 'Operador', 'Técnico {TEC}'], [
        ['Inspección visual exterior de caja, cables y cadenas', 'Sí', 'Sí'],
        ['Comprobar que los ventiladores giran', 'Sí', 'Sí'],
        ['Limpiar rejillas exteriores con la impresora apagada', 'Sí', 'Sí'],
        ['Abrir la caja electrónica', 'No', 'Sí'],
        ['Limpiar el filtro de la caja', 'No', 'Sí'],
        ['Revisar conectores y reemplazar fusibles', 'No', 'Sí'],
        ['Intervenir el controlador de la cama', 'No', 'Sí'],
      ], 'Distribución de tareas'],
      ['av', 'peligro', 'La caja lleva la advertencia «This equipment is powered by multiple sources»: el equipo tiene **varias fuentes de alimentación**. Apagar el interruptor no basta para trabajar dentro: hay que aislarlo de la red {MODIX}.'],
    ] },
    { id: 'aislamiento', t: 'Apagado y aislamiento eléctrico', aut: 'TECNICO', b: [
      ['pasos', [
        { t: 'Terminar o cancelar la impresión', d: 'Esperar a que hotends y cama se enfríen.' },
        { t: 'Apagar', d: 'Seguir la guía de apagado.' },
        { t: 'Aislar de la red', d: 'Desconectar los **cinco** cables de alimentación de la Meter, o la clavija de la PDU si la instalación la tiene {MODIX}. Punto de desconexión de la instalación de la ACP: {VERIFICAR}.' },
        { t: 'Señalizar', d: 'Colocar un aviso de «equipo en mantenimiento» en la impresora y en las clavijas, según el procedimiento de bloqueo de la ACP {ACP}.' },
        { t: 'Esperar', d: 'Esperar unos minutos antes de abrir la caja {ACP}.' },
      ]],
      ['guia', 'apagar'],
    ] },
    { id: 'caja', t: 'Inspección exterior de la caja electrónica', aut: 'OPERADOR', b: [
      ['check', 'electronica-exterior', [
        'Rejillas de ventilación libres; nada apoyado contra la caja.',
        'Sin acumulación visible de polvo en la entrada del filtro.',
        'Ventilador de la caja girando con la impresora encendida.',
        'Tapa de la caja cerrada y con sus tornillos.',
        'Cables de entrada sin tensión, cortes ni aislamiento dañado.',
        'Sin olor a quemado ni ruidos anormales.',
      ]],
      ['fig', 'E38', 'Tapa de la caja electrónica con su ventilador y tornillos.'],
      ['pendiente', 'Fotografía de la caja electrónica de la impresora de la ACP con su ubicación en el chasis.'],
    ] },
    { id: 'ventilador-filtro', t: 'Ventilador y filtro de la caja', aut: 'TECNICO', b: [
      ['p', 'El ventilador de la tapa de la caja se conecta al conector del interruptor principal y se orienta hacia el lado del interruptor, sobre los controladores de los motores, para enfriarlos {MODIX}. Con el tiempo el **filtro de aire se tapa** y puede provocar sobrecalentamiento; Modix indica retirar la tapa y limpiarlo periódicamente {MODIX}.'],
      ['figs', [['E37', 'Filtro de aire de la caja electrónica.'], ['E42', 'Ventilador de la caja.']]],
      ['pasos', [
        { t: 'Aislar el equipo', d: 'Aplicar el procedimiento de aislamiento eléctrico.' },
        { t: 'Retirar la tapa', d: 'Retirar los tornillos de la tapa y separarla con cuidado: el ventilador sigue unido por su cable.' },
        { t: 'Limpiar el filtro', d: 'Retirar el polvo del filtro. Método y repuesto del filtro: {VERIFICAR}. No usar líquidos dentro de la caja {ACP}.' },
        { t: 'Revisar el ventilador', d: 'Aspas íntegras y giro libre a mano. Si hace ruido o tiene aspas dañadas, reemplazarlo {MODIX}.' },
        { t: 'Cerrar', d: 'Volver a conectar el cable del ventilador si se desconectó, orientarlo sobre los controladores y cerrar la tapa {MODIX}.' },
        { t: 'Verificar', d: 'Reconectar a la red, encender y comprobar que el ventilador gira.' },
      ]],
      ['fig', 'E43', 'Conexión del ventilador de la caja.'],
      ['p', 'Frecuencia: Modix no fija intervalo («de vez en cuando»). Propuesta: revisión visual semanal desde fuera y limpieza mensual del filtro, o antes si el ambiente tiene polvo {ACP}.'],
    ] },
    { id: 'sobrecalentamiento', t: 'Sobrecalentamiento de controladores', aut: 'MIXTO', b: [
      ['p', 'Si aparece el aviso **«Warning: high temperature on driver #»**, revisar el ventilador de la caja {MODIX}. El sobrecalentamiento de los controladores puede causar desplazamiento de capas.'],
      ['ol', [
        'Pausar o terminar la impresión de forma segura.',
        'Comprobar desde fuera que el ventilador de la caja gira.',
        'Comprobar que las rejillas no están obstruidas y que la temperatura del local es normal.',
        'Si el aviso se repite, el técnico limpia el filtro y revisa el ventilador.',
      ]],
      ['cmd', 'M122', 'Informe de diagnóstico de la placa (uso del técnico).'],
      ['diag', 'capas-desplazadas'],
    ] },
    { id: 'ventiladores-cabezal', t: 'Ventiladores de los cabezales', aut: 'OPERADOR', b: [
      ['tabla', ['Ventilador', 'Función', 'Comportamiento esperado'], [
        ['Disipador (40 mm)', 'Enfría la zona fría del hotend', 'Arranca solo cuando el hotend supera unos 45 °C (40 °C según la página de diagnóstico {VERIFICAR}) {MODIX}'],
        ['Capa (blower)', 'Enfría el material impreso', 'Controlado por el laminador'],
      ], 'Ventiladores del cabezal'],
      ['fig', 'E47', 'Puertos de ventiladores.'],
      ['ul', [
        'Si el ventilador hace ruido, revisar que todas sus aspas estén intactas; si están dañadas se reemplaza {MODIX}.',
        'Si ningún ventilador del cabezal funciona, el técnico revisa el fusible de ventiladores {MODIX}.',
        'Retirar pelusa y restos de filamento de las rejillas con un pincel, con el cabezal frío y la impresora apagada {ACP}.',
      ]],
      ['av', 'advertencia', 'Nunca imprimir con el ventilador del disipador detenido: el filamento se ablanda en la zona fría y provoca atascos.'],
    ] },
    { id: 'cableado', t: 'Inspección del cableado', aut: 'MIXTO', b: [
      ['ul', [
        'Cables de calentadores y sensores sin cortes ni aislamiento dañado; si están dañados se reemplazan {MODIX}.',
        'Cables sin roce contra perfiles, aristas o piezas móviles.',
        'Cables del cabezal sin tensión en los extremos del recorrido.',
        'Los cables negros sin marcar dentro de la caja conectan a tierra el blindaje de los cables A, B y C; no se retiran {MODIX} {TEC}.',
      ]],
      ['fig', 'E40', 'Ubicación de los pines de tierra del blindaje en la placa (técnico).'],
      ['av', 'precaucion', 'El operador inspecciona sin tocar conectores. Cualquier daño se reporta y la impresora no se usa hasta la revisión del técnico.'],
    ] },
    { id: 'cadenas', t: 'Cadenas portacables', aut: 'MIXTO', b: [
      ['figs', [['E174', 'Cadena portacables.'], ['E194', 'Cadenas portacables del IDEX.'], ['E195', 'Cadenas portacables del IDEX (detalle).']]],
      ['tabla', ['Cadena', 'Tipo', 'Contenido'], [
        ['Eje X', 'Ancha', 'Todos los cables excepto los de los motores Z; incluye los cables de motor Y-M y Y-1-M'],
        ['Y primaria', 'Estrecha, 65 eslabones', 'Cables P_A, P_B y P_C'],
        ['Y secundaria (IDEX)', 'Estrecha, 60 eslabones', 'Cables S_A y S_B'],
      ], 'Cadenas portacables {MODIX}'],
      ['check', 'cadenas-inspeccion', [
        'Eslabones sin roturas ni abiertos (solo se cierra el último eslabón de cada extremo por diseño) {MODIX}.',
        'Los cables no bloquean el movimiento ni sobresalen de la cadena {MODIX}.',
        'Los soportes de los extremos están firmes.',
        'La cadena no roza con el cabezal, el PTFE ni otros cables en todo el recorrido.',
      ]],
      ['p', 'Abrir eslabones para reordenar cables es tarea del técnico, con la impresora aislada {TEC}.'],
      ['video', 'xMroCi-5jQk'],
    ] },
    { id: 'conectores', t: 'Conectores (técnico)', aut: 'TECNICO', b: [
      ['av', 'peligro', 'Ningún conector se conecta ni se desconecta con la electrónica energizada.'],
      ['ul', [
        'Conectores firmes y completamente insertados.',
        'Puertos de motores en la placa sin señales de quemadura; si se sospecha, retirar el conector y revisar los pines {MODIX}.',
        'Conector del termistor en la orientación correcta: aunque es de una sola posición, se han visto casos invertidos {MODIX}.',
        'Etiquetas de cables legibles.',
      ]],
      ['fig', 'E52', 'Conexión de calentadores y termistores.'],
    ] },
    { id: 'fusibles', t: 'Fusibles de la placa Duet', aut: 'TECNICO', b: [
      ['fig', 'E39', 'Fusibles de la placa Duet.'],
      ['p', 'La placa Duet tiene tres fusibles de cuchilla mini, de los que se consiguen en tiendas de repuestos automotrices. Si solo deja de funcionar una parte de la máquina, se revisan primero {MODIX}.'],
      ['tabla', ['Color', 'Protege', 'Capacidad'], [
        ['Verde', 'Salidas de ventiladores (capa, disipador, luces)', '1 A según Duet3D {DUET}; la guía de diagnóstico de Modix menciona «3A (pink)» {VERIFICAR}'],
        ['Rojo', 'Calentadores de los hotends y motores', '7,5 A {DUET}'],
        ['Azul', 'Salida de cama de la placa (no usada por Modix)', '15 A {DUET} {MODIX}'],
      ], 'Fusibles'],
      ['ul', [
        'Reemplazar siempre por un fusible de la **misma capacidad**; nunca por uno mayor ni por un puente.',
        'Un fusible que se funde de nuevo indica una falla: no seguir reemplazándolo; investigar la causa.',
      ]],
    ] },
    { id: 'cama-electrica', t: 'Calentador y controlador de la cama', aut: 'TECNICO', b: [
      ['p', 'La cama de la Meter usa tres calentadores de una zona de 1000 W gobernados por un controlador de temperatura independiente, que viene configurado de fábrica y cuya configuración no se recomienda cambiar; el sensor está bajo la placa, por eso Modix indica fijar la consigna 5 °C por encima de lo deseado {MODIX}.'],
      ['ul', [
        'No sobrepasar **120 °C** {MODIX}.',
        'La caja del controlador tiene tornillos plásticos: no forzarlos {MODIX}.',
        'Riesgo eléctrico: solo el técnico abre la caja del controlador, con el equipo aislado {MODIX} {TEC}.',
      ]],
      ['diag', 'cama-no-calienta'],
    ] },
    { id: 'alimentacion', t: 'Alimentación', aut: 'OPERADOR', b: [
      ['ul', [
        'La Meter tiene **cinco cables de alimentación**. Cada uno va a un tomacorriente con protección de **15 A o más**, o a la PDU si la instalación la tiene {MODIX}.',
        '**No conectar todos los cables a una regleta** {MODIX}.',
        'Tomacorrientes con conexión a tierra {MODIX}.',
        'Revisar que los cables no estén aplastados, pisados ni con el aislamiento dañado.',
      ]],
      ['p', 'Al encender, en la placa Duet deben encenderse los LED amarillo, rojo y azul {MODIX}.'],
      ['diag', 'no-enciende'],
    ] },
    { id: 'servicio', t: 'Cuándo detener y escalar', aut: 'OPERADOR', b: [
      ['ul', [
        'Olor a quemado, humo o chispas: detener, apagar y aislar de inmediato.',
        'Un fusible fundido o un ventilador de la caja detenido.',
        'Avisos repetidos de temperatura de controladores.',
        'Cables o conectores dañados.',
      ]],
      ['p', 'Registrar el evento en la bitácora y comunicarlo al técnico responsable. El soporte del fabricante se contacta a través del técnico {ACP}.'],
      ['mod', 'bitacora'],
    ] },
  ],
  fuentes: [
    { cat: 'Ensamblaje', t: 'Electronic box wiring – IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/', v: 'V4 IDEX' },
    { cat: 'Ensamblaje', t: 'Electronic box assembly – IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/electronic-box-assembly-idex/', v: 'V4 IDEX' },
    { cat: 'Ensamblaje', t: 'Power supply (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/power-supply-v4/', v: 'V4' },
    { cat: 'Ensamblaje', t: 'Bed heater configuration (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/bed-heater-configuration-v4/', v: 'V4' },
    { cat: 'Modix', t: 'General Troubleshooting', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/general-troubleshooting/', v: 'Todas' },
    { cat: 'Modix', t: 'Troubleshoot – Layer shift', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/', v: 'Todas' },
    { cat: 'Seguridad', t: 'Safety (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/safety-v4/', v: 'V4' },
    { cat: 'Duet3D', t: 'Duet 2 WiFi/Ethernet Hardware Overview', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Duet_2_family/Duet_2_WiFi_Ethernet_Hardware_Overview', v: 'Duet 2' },
  ],
});
