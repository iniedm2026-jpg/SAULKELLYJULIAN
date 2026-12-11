/* Parte VII (Accesorios y gestión) y Parte VIII (Recursos): capítulos 22 a 28 */
'use strict';
const E = require('./estructura');
const R = require('./refs');
const { O, OB, sec } = E;
const { P, H3, small, bullets, dataTable, callout, KB, gal, ref, mod } = E.L;
const MAN = (p) => `[Manual 2018, p. ${p}](${R.MANUAL})`;

// Formulario en blanco (filas vacías) para imprimir
const form = (head, n, w, title) => dataTable(head, Array.from({ length: n }, () => head.map(() => ' ')), w, { title, size: 15, zebra: false });

module.exports = () => [
  /* ====================================================== 22 */
  {
    n: 22, id: 'accesorios', icon: 'tag', nivel: 'Intermedio', portada: 'lib.probundle',
    titulo: 'Accesorios',
    resumen: 'Air Manager, Material Station y catálogo de accesorios, repuestos y consumibles compatibles con la S5, con prioridad de compra.',
    secs: [
      O('1.6', { title: 'Air Manager y Material Station' }),
      sec('Catálogo de accesorios',
        P('Catálogo de productos reales compatibles con la UltiMaker S5. Cada ficha indica el fabricante, la referencia, la compatibilidad, la dificultad de instalación, el precio verificado (con moneda, fecha y fuente) y si es un producto original de UltiMaker o de terceros. Cuando no se encontró un precio público verificable, se indica «Precio no publicado» y debe pedirse cotización al distribuidor.'),
        mod('accesorios', { print: true }),
        callout('info', 'Precios y disponibilidad', ['Los precios cambian y varían según el país y el distribuidor; se muestran solo como referencia, con la fecha de consulta. Para la compra institucional, solicite cotización al distribuidor autorizado de UltiMaker en Panamá o en la región.'])),
      sec('Prioridades de compra',
        P('Propuesta del laboratorio para ordenar las compras, a partir del catálogo:'),
        dataTable(['Prioridad', 'Qué incluye', 'Cuándo comprar'], [
          ['**Esencial para mantenimiento**', 'Consumibles de los procedimientos preventivos: lubricantes, cubiertas de tobera, filamento de limpieza, pegamento.', 'Mantener siempre existencias.'],
          ['**Repuesto de emergencia**', 'Piezas cuya falta detiene la impresora: print core AA 0.4 y BB 0.4 de repuesto, tubos Bowden, clips.', 'Tener al menos una unidad.'],
          ['**Recomendado**', 'Mejoran la fiabilidad: secador de filamento, placa de vidrio de repuesto.', 'Según el uso.'],
          ['**Mejora opcional**', 'Amplían capacidades: Air Manager, Material Station, print cores de otros diámetros.', 'Cuando lo justifiquen los proyectos.'],
          ['**Especializado**', 'Para materiales abrasivos o aplicaciones concretas: print cores CC.', 'Solo si se imprimen compuestos.'],
        ], [2600, 4600, 2160], { firstColBold: true })),
    ],
  },

  /* ====================================================== 23 */
  {
    n: 23, id: 'herramientas', icon: 'clipboard', nivel: 'Básico', portada: 'um.contenido_caja',
    titulo: 'Herramientas y consumibles',
    resumen: 'Herramientas de mantenimiento, consumibles y lista de compra del kit del laboratorio.',
    secs: [
      O('6.3', { title: 'Herramientas y consumibles de mantenimiento' }),
      sec('Kit del laboratorio: lista de compra',
        P('Lista propuesta por el laboratorio. La columna «Origen» indica si viene en la caja de la impresora (según el manual de 2018) o hay que adquirirlo.'),
        dataTable(['Artículo', 'Cantidad sugerida', 'Uso', 'Origen'], [
          ['Destornillador hexagonal de 2 mm', '1 (+1 de repuesto)', 'Alimentadores, motores, poleas, tensión', 'Incluido en la caja'],
          ['Aceite para ejes (UltiMaker)', '1', 'Ejes X/Y/Z y bisagras', 'Incluido; repuesto oficial'],
          ['Grasa (UltiMaker)', '1', 'Husillo Z y engranaje del alimentador', 'Incluida; repuesto oficial'],
          ['Barra de pegamento', '2–3', 'Adherencia en el vidrio', 'Incluida; consumible'],
          ['Cubiertas de tobera', '3 o más', 'Sustitución (M9)', '3 incluidas; repuesto oficial'],
          ['Filamento de limpieza UltiMaker', '1 paquete', 'Hot/cold pull (M3)', 'Comprar'],
          ['Pinzas de punta fina', '1', 'Toberas, ventilador frontal, restos', 'Comprar'],
          ['Alicates de punta y alicates de corte', '1 de cada', 'Tirones de limpieza, filamento roto', 'Comprar'],
          ['Espátula de plástico o metálica fina', '1', 'Retirar piezas con el vidrio fuera de la impresora', 'Comprar'],
          ['Pincel pequeño', '1', 'Limpieza de alimentadores (M6)', 'Comprar'],
          ['Paños de microfibra', '4', 'Vidrio, puertas, pantalla, interior', 'Comprar'],
          ['Esponja no abrasiva y detergente suave', '1', 'Lavado del vidrio (M1)', 'Comprar'],
          ['Alcohol isopropílico y bastoncillos de algodón', '1 / 1 paquete', 'Contactos de los print cores', 'Comprar'],
          ['Guantes térmicos', '1 par', 'Tareas con print cores calientes', 'Comprar'],
          ['Guantes de nitrilo y gafas de seguridad', '1 caja / 2', 'Lubricación, posprocesado', 'Comprar'],
          ['Bolsas resellables y desecante', '10 / 1 paquete', 'Almacenamiento de PVA, Nylon, TPU', 'Comprar'],
          ['Higrómetro digital', '1', 'Control de humedad del almacenamiento', 'Comprar (recomendación del laboratorio)'],
          ['Memoria USB', '1 (+1)', 'Trabajos, firmware, registros', 'Incluida una'],
          ['Pulsera antiestática (ESD)', '1', 'Solo técnico: tareas cerca de la electrónica', 'Comprar'],
        ], [3000, 1600, 3000, 1760], { title: 'Kit de herramientas y consumibles del laboratorio', size: 15, firstColBold: true }),
        small(`Contenido de la caja: ${MAN(14)}. Los repuestos oficiales y sus referencias están en el catálogo del capítulo 22.`)),
    ],
  },

  /* ====================================================== 24 */
  {
    n: 24, id: 'buenas-practicas', icon: 'star', nivel: 'Todos', portada: 'um.placa_cerrar',
    titulo: 'Buenas prácticas',
    resumen: 'Hábitos de operación que evitan averías y los errores más comunes de los operadores.',
    secs: [
      sec('Buenas prácticas de operación',
        bullets([
          '**Antes de imprimir**, recorra la lista de comprobación (capítulo 13): vidrio limpio y abrazaderas cerradas, nada bajo la placa, materiales y print cores iguales en la impresora y en Cura.',
          '**Use los perfiles oficiales** de Cura con la combinación exacta de material y print core; cambie ajustes de uno en uno.',
          '**Guarde los materiales** sensibles a la humedad en bolsa con desecante; seque antes de culpar a los ajustes.',
          '**Mantenga las puertas cerradas** durante la impresión y no abra la impresora durante la nivelación activa.',
          '**Retire el vidrio** sin levantarlo ni inclinarlo mientras esté en las abrazaderas traseras.',
          '**Cumpla el calendario** de mantenimiento y anótelo en el registro: el historial ayuda a diagnosticar.',
          '**No improvise reparaciones**: si un procedimiento no está en la documentación oficial, consulte al técnico o al servicio técnico.',
          '**Mantenga el firmware y Cura actualizados** de forma controlada (capítulo 21) y anote las versiones.',
        ])),
      sec('Errores comunes del operador',
        dataTable(['Error', 'Consecuencia', 'Cómo evitarlo'], [
          ['Levantar o inclinar el vidrio dentro de las abrazaderas traseras', 'Abrazaderas dobladas; el cabezal no alcanza la bahía de conmutación; print core 2 que no baja.', 'Abrir las abrazaderas delanteras y deslizar el vidrio en horizontal.'],
          ['Dejar piezas, herramientas o hilos de purga bajo la placa', 'ER32 (eje Z atascado).', 'Revisar el interior antes de cada impresión; no guardar objetos dentro.'],
          ['Imprimir compuestos abrasivos con print core AA o BB', 'Tobera desgastada e inservible.', 'Solo print core CC para materiales con fibra o carga.'],
          ['Combinar en Cura un material o print core distinto del instalado', 'Aviso de configuración distinta; impresión fallida.', 'Sincronizar la configuración desde la impresora o cambiarla antes de segmentar.'],
          ['Dejar el PVA o el Nylon al aire', 'Filamento húmedo: hilos, burbujas, atascos, PVA pulverizado.', 'Bolsa resellable con desecante; secado según el capítulo 14.'],
          ['Tocar la impresora o la mesa durante la nivelación activa', 'Errores de nivelación.', 'Esperar a que termine.'],
          ['Aplicar grasa a los ejes lisos o aceite al husillo; lubricar la rueda moleteada', 'Ejes dañados; filamento que patina.', 'Tabla de lubricantes (15.12).'],
          ['Retirar la memoria USB o apagar durante una actualización de firmware', 'Impresora que no arranca; puede requerir recuperación.', 'Esperar a que la impresora se reinicie sola.'],
          ['Retirar un print core activo o con la impresora imprimiendo', 'Errores de temperatura; daños en contactos.', 'Usar siempre el procedimiento guiado.'],
          ['Desactivar los sensores de flujo como solución permanente', 'Sin detección de fin de filamento ni de subextrusión; el alimentador puede morder el filamento.', 'Corregir la causa (capítulo 8).'],
          ['Mezclar tipos de alimentador', 'Funcionamiento desigual entre extrusores.', 'Sustituir los dos si no hay repuesto del mismo tipo.'],
          ['Hacer mantenimiento con la impresora disponible en Digital Factory', 'Un trabajo remoto puede arrancar durante la tarea.', 'Apagar o desactivar en Digital Factory (capítulo 4).'],
        ], [3000, 3200, 3160], { title: 'Errores comunes y cómo evitarlos', size: 15 })),
      sec('Organización del laboratorio',
        bullets([
          'Asigne un **responsable** de la impresora y un suplente; ambos deben conocer los capítulos 4, 13 y 15.',
          'Etiquete las bolsas de material con la **fecha de apertura** y el último secado.',
          'Guarde los print cores sin usar en su funda, identificados por tipo y diámetro.',
          'Coloque cerca de la impresora la **Guía rápida** y el plan de emergencia.',
          'Revise cada mes el estado del calendario (capítulo 16) y exporte una copia de seguridad del registro.',
        ]),
        small('Recomendaciones del laboratorio.')),
    ],
  },

  /* ====================================================== 25 */
  {
    n: 25, id: 'registro', icon: 'list', nivel: 'Todos', portada: 'um.contenido_caja',
    titulo: 'Registros',
    resumen: 'Ficha del equipo, registro de mantenimiento, ficha de fallo y registro interactivo con exportación.',
    secs: [
      sec('Ficha del equipo',
        dataTable(['Dato', 'Valor'], [
          ['Equipo / identificador interno', ' '], ['Modelo', 'UltiMaker S5'], ['Número de serie', ' '], ['Revisión (R1 / R2)', ' '],
          ['Tipo de alimentador (moleteado grueso / fino)', ' '], ['Versión de firmware y fecha', ' '], ['Versión de Cura en uso', ' '],
          ['Accesorios instalados (Air Manager, Material Station)', ' '], ['Fecha de instalación', ' '], ['Ubicación', ' '], ['Responsable / suplente', ' '],
        ], [4200, 5160], { title: 'Ficha del equipo', zebra: false, firstColBold: true })),
      sec('Registro de mantenimiento',
        P('Imprima esta página o use el registro interactivo. Anote las horas de impresión que muestra **Acerca de esta impresora**.'),
        form(['Fecha', 'Equipo', 'N.º serie', 'Horas', 'Responsable', 'Tipo', 'Componente', 'Actividad', 'Repuesto', 'Observaciones', 'Estado', 'Próximo', 'Firma'], 12,
          [650, 600, 650, 500, 800, 600, 750, 1000, 700, 1050, 600, 650, 610], 'Registro de mantenimiento')),
      O('7.6', { title: 'Ficha y registro de fallos' }),
      sec('Registro interactivo',
        P('En el manual interactivo, el registro permite **añadir, editar y borrar** entradas (con confirmación), **buscar** y **filtrar** por tipo, componente y estado, ver las **próximas** tareas, **exportar** a CSV y JSON, **importar** una copia y abrir una **versión imprimible**.'),
        mod('registro'),
        callout('info', 'Dónde se guardan los datos', ['Los datos se guardan en el navegador del ordenador donde se usa el manual (localStorage) y **no se sincronizan** entre ordenadores. Exporte una copia JSON con regularidad y guárdela en la carpeta compartida del laboratorio.'])),
    ],
  },

  /* ====================================================== 26 */
  {
    n: 26, id: 'videos', icon: 'video', nivel: 'Todos', portada: 'web.laboratorio',
    titulo: 'Biblioteca de vídeos',
    resumen: 'Vídeos oficiales de UltiMaker y vídeos complementarios verificados, por capítulo.',
    secs: [
      sec('Biblioteca',
        P('Vídeos verificados para la UltiMaker S5 o la serie S. Requieren conexión a Internet. Si un vídeo complementario contradice este manual o la documentación oficial, siga la documentación oficial.'),
        mod('videos', { print: true })),
    ],
  },

  /* ====================================================== 27 */
  {
    n: 27, id: 'glosario', icon: 'hash', nivel: 'Todos', portada: 'um.printcore_1',
    titulo: 'Glosario',
    resumen: 'Términos técnicos usados en el manual, con su equivalente en inglés.',
    secs: [sec('Términos', mod('glosario', { print: true }))],
  },

  /* ====================================================== 28 */
  {
    n: 28, id: 'referencias', icon: 'link', nivel: 'Todos', portada: 'um.trasera',
    titulo: 'Referencias',
    resumen: 'Documentación oficial, artículos de soporte, software, fuentes de imágenes y créditos, con fecha de consulta.',
    secs: [
      sec('Documentación y artículos', mod('referencias', { print: true })),
      sec('Créditos de las imágenes', mod('creditos', { print: true })),
    ],
  },
];
