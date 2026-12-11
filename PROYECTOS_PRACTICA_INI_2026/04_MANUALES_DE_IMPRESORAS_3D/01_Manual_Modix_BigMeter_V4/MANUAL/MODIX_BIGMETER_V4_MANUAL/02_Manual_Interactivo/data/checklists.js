/* Listas de verificación del manual (módulo #/checklists).
   Base: «V4 – Pre-printing checklist» de Modix (pre-print, as the print starts, post-printing) y
   «V4 – Test Print & Bed Compensation Test», «V4 – General Macros Guide», «Safety Guidelines» (Modix).
   Los ítems que son criterio propio de la ACP (no provienen de Modix) terminan en «(criterio ACP)».
   Los ítems sin confirmar en el equipo terminan en «(por verificar)».
   Texto plano: el widget de listas escapa el HTML, por eso no se usan etiquetas {…} ni negritas.
   Los ids 'antes-imprimir' y 'despues-imprimir' los usa el calendario de mantenimiento (widgets.js). */
(function () {
  'use strict';
  var PRE = { t: 'V4 – Pre-printing checklist (Modix)', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/' };
  var TEST = { t: 'V4 – Test Print & Bed Compensation Test (Modix)', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/' };
  var SEG = { t: 'Safety Guidelines (Modix)', u: 'https://www.support.modix3d.com/safety-guidelines/' };
  var MAC = { t: 'V4 – General Macros Guide (Modix)', u: 'https://www.support.modix3d.com/v4-general-macros-guide/' };

  MDX.checklist({
    id: 'antes-imprimir', t: 'Antes de imprimir', grupo: 'Impresión',
    items: [
      'Lámina PEI limpia con alcohol isopropílico (IPA) al 90 % o más, a temperatura ambiente y antes de calentar la cama.',
      'Sin derrames de IPA hacia el calentador de la cama, los motores ni los cables del eje Z.',
      'Ajustes del material revisados: temperatura de boquilla y de cama, recinto abierto o cerrado, adhesivo y ventilador de capa.',
      'Cama precalentada, con tiempo suficiente para que la temperatura se estabilice.',
      'Engranaje de tracción del extrusor sin filamento entre los dientes.',
      'Ventilador del disipador girando (arranca cuando la boquilla supera unos 45 °C).',
      'Boquilla sin restos de filamento y sin material saliendo por encima del bloque calefactor.',
      'BLTouch: punta ligeramente visible en reposo y LED rojo encendido.',
      'Ventilador de capa orientado hacia la boquilla, por encima de la punta.',
      'Tubos PTFE sin enredos.',
      'Filamento correcto cargado en cada cabezal usado, suficiente para el trabajo y sin nudos.',
      'Vista previa del G-code revisada: malla sin errores, soportes donde se necesitan, cabezal asignado, velocidades y retracciones.',
      'Prueba pequeña realizada antes de un trabajo largo.',
      'Área de impresión libre de objetos y herramientas.',
      'Detector de humo operativo y extintor accesible en el recinto (criterio ACP).',
      'Trabajo anotado en la bitácora: archivo, material, boquilla y responsable (criterio ACP).'
    ],
    fuente: [PRE, SEG]
  });

  MDX.checklist({
    id: 'primera-capa', t: 'Durante la primera capa', grupo: 'Impresión',
    items: [
      'Operador presente durante la referencia de ejes (no iniciarla de forma remota).',
      'Referencia de Y normal: la cama baja 5 mm, el cabezal toca dos veces el final de carrera de Y y la cama vuelve a subir.',
      'El BLTouch despliega y retrae la punta en cada punto de medición.',
      'Superficie de la primera capa plana, sin crestas ni marcas de arrastre (boquilla no demasiado baja).',
      'Líneas unidas entre sí y perímetro conectado con el relleno (boquilla no demasiado alta).',
      'Base sin ensanchamiento (pata de elefante).',
      'Primera capa adherida en toda la superficie, incluidas las esquinas.',
      'Ajuste fino con babystepping preferentemente desde la pantalla (pasos de 0,02 mm; en DWC son de 0,05 mm).',
      'Valor de babystepping anotado: no se conserva al reiniciar el equipo.',
      'Si la primera capa no se puede corregir, cancelar y corregir la causa antes de reintentar (criterio ACP).'
    ],
    fuente: [PRE, TEST]
  });

  MDX.checklist({
    id: 'durante-impresion', t: 'Durante la impresión', grupo: 'Impresión',
    items: [
      'La impresora no queda sin supervisión mientras funciona.',
      'Revisiones periódicas según el turno asignado (criterio ACP).',
      'Temperaturas estables en la pantalla o en DWC, sin mensajes de error de calentamiento.',
      'Carrete girando libremente, sin nudos y con filamento suficiente.',
      'Sin spaghetti, desplazamiento de capas ni piezas despegadas.',
      'Sin ruidos anormales, humo ni olor a quemado.',
      'En IDEX: torre y escudo de purga imprimiéndose correctamente (criterio ACP).',
      'Nadie dentro del área de movimiento del cabezal y de la cama.',
      'Pausas, cambios de filamento y ajustes anotados en la bitácora (criterio ACP).'
    ],
    fuente: [SEG, PRE, MAC]
  });

  MDX.checklist({
    id: 'despues-imprimir', t: 'Al finalizar la impresión', grupo: 'Impresión',
    items: [
      'Cama enfriada a temperatura ambiente antes de retirar la pieza.',
      'Pieza retirada sin herramientas que rayen el PEI (criterio ACP).',
      'Lámina PEI inspeccionada en busca de daños o desgaste.',
      'Si hubo falla: BLTouch revisado por daños.',
      'Si hubo falla: el cabezal se mueve con normalidad.',
      'Si hubo falla: los ejes X, Y y Z hacen la referencia uno por uno.',
      'Restos de filamento y purgas retirados de la cama y de la zona de las boquillas, en frío.',
      'Resultado registrado en la bitácora: correcto o defecto y causa (criterio ACP).'
    ],
    fuente: [PRE]
  });

  MDX.checklist({
    id: 'antes-apagar', t: 'Antes de apagar', grupo: 'Impresión',
    items: [
      'Ningún trabajo en ejecución ni en pausa.',
      'Boquillas enfriadas hasta que el ventilador del disipador se detenga antes de cortar la energía (criterio ACP).',
      'Cama libre de piezas, restos y herramientas.',
      'Filamentos higroscópicos retirados y guardados en recipiente seco (criterio ACP).',
      'Horas de uso anotadas en la bitácora (criterio ACP).',
      'Apagado con el interruptor principal según la guía de apagado, no solo deshabilitando motores.'
    ],
    fuente: [SEG]
  });

  MDX.checklist({
    id: 'operacion-diaria', t: 'Operación diaria', grupo: 'Operación',
    items: [
      'Inspección visual con el equipo apagado: cables, tubos PTFE, correas y bastidor sin daños visibles (criterio ACP).',
      'Nada guardado dentro de la impresora.',
      'Área alrededor del equipo despejada y recinto ventilado (criterio ACP).',
      'Detector de humo y extintor verificados (criterio ACP).',
      'Lámina PEI limpia y sin daños.',
      'Boquillas y engranajes de los extrusores limpios.',
      'Filamentos almacenados secos y etiquetados (criterio ACP).',
      'Tareas de mantenimiento pendientes revisadas en el calendario (criterio ACP).',
      'Tras encender: pantalla sin mensajes de error y temperaturas coherentes con el ambiente (criterio ACP).',
      'Horas de uso y novedades anotadas en la bitácora (criterio ACP).'
    ],
    fuente: [SEG, PRE]
  });

  MDX.checklist({
    id: 'despues-traslado', t: 'Después de un traslado', grupo: 'Traslado',
    items: [
      'El traslado se hizo con el equipo apagado y desconectado de la toma (criterio ACP).',
      'Equipo sobre una superficie nivelada, estable y adecuada para su peso (criterio ACP, por verificar).',
      'Inspección visual con el equipo apagado: bastidor, tornillos, correas, husillos y cables sin golpes ni piezas sueltas (criterio ACP).',
      'Ningún objeto bajo la cama ni en el recorrido de los ejes (criterio ACP).',
      'Finales de carrera verificados según la guía correspondiente (criterio ACP).',
      'Equipo encendido: pantalla y DWC responden (criterio ACP).',
      'Referencia de ejes presenciada, eje por eje.',
      'Bed Tilt y compensación de cama (mapa de alturas) repetidos (criterio ACP).',
      'Z offset comprobado (criterio ACP).',
      'En IDEX: calibración XY comprobada (criterio ACP).',
      'Impresiones de prueba oficiales realizadas y aprobadas (cubo y prueba de compensación de cama).',
      'Traslado y resultados registrados en la bitácora (criterio ACP).'
    ],
    fuente: [TEST]
  });
})();
