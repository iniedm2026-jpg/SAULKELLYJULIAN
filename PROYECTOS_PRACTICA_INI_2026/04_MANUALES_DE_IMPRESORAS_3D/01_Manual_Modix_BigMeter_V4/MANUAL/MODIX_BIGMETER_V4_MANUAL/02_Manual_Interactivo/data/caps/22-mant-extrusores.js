/* Capítulo 22 · Mantenimiento de extrusores.
   Fuentes: Modix «Griffin Primary Printhead», «V4 – Hotend tightening & Filament Loading», «V4 – Pre-printing checklist»,
   «Troubleshoot: Clog/Under Extrusion», «Print Head Parts Sourcing», «PTFE & Spool shelf». */
MDX.cap({
  id: 'mant-extrusores',
  n: 22,
  t: 'Mantenimiento de extrusores',
  icon: 'tool',
  resumen: 'Limpieza, inspección y ajuste de los extrusores Bondtech de los cabezales Griffin (T0 y T1): engranajes, tensor, recorrido del filamento, tubos PTFE y detector de atasco.',
  aut: 'MIXTO',
  portada: 'E235',
  secs: [
    { id: 'identificacion', t: 'El extrusor de los cabezales Griffin', aut: 'OPERADOR', b: [
      ['p', 'Cada cabezal Griffin de la BIG-Meter V4 lleva un extrusor **Bondtech BMG-M espejado** (Custom Bondtech MIRRORED BMG-M) accionado por un motor paso a paso de 40 mm {MODIX}. Es un extrusor de **tracción doble**: dos engranajes dentados giran sincronizados y aprietan el filamento por ambos lados. Con IDEX hay dos extrusores: **E0** en el cabezal primario (T0, eje Y, adelante) y **E1** en el secundario (T1, eje U, atrás).'],
      ['figs', [['E235', 'Extrusor Bondtech espejado (BMG-M) del cabezal Griffin.'], ['E264', 'Conjunto del cabezal Griffin con extrusor, disipador y ventiladores.']]],
      ['dl', [
        ['Engranajes de tracción', 'Muerden el filamento y lo empujan hacia el hotend.'],
        ['Tensor (thumbscrew)', 'Tornillo moleteado con resorte que fija la presión de la palanca sobre el filamento.'],
        ['Palanca (lever)', 'Se presiona para abrir el paso y cargar o retirar filamento.'],
        ['Engranaje del motor', 'Engranaje fijado con un prisionero al eje del motor.'],
        ['Detector de atasco (clog detector)', 'Rueda codificadora antes del extrusor que comprueba que el filamento avance.'],
      ]],
      ['pendiente', 'Vista frontal del cabezal T0 y del cabezal T1 de la impresora de la ACP, con el extrusor, la palanca y el tensor señalados.'],
    ] },
    { id: 'precauciones', t: 'Precauciones', aut: 'OPERADOR', b: [
      ['av', 'advertencia', 'Modix indica que **el extrusor no está cubierto por la garantía**. Un apriete excesivo del tensor daña la tuerca interior y la palanca; si se dañan, el extrusor ya no puede arrastrar el filamento {MODIX}.'],
      ['ul', [
        'Trabajar con el hotend frío salvo que el procedimiento indique lo contrario (descarga de filamento).',
        'Seleccionar la herramienta correcta antes de extruir: E0/T0 o E1/T1. Si ninguna está seleccionada, el firmware devuelve un error {MODIX}.',
        'Para extruir a mano usar **100 mm a 5 mm/s**; Modix advierte que 15 mm/s o más no funciona correctamente {MODIX}.',
        'No desmontar el extrusor del cabezal sin la guía de montaje de Modix a la vista {TEC}.',
      ]],
      ['figs', [['C14', 'Menú de extrusión en la pantalla: cantidad y velocidad.'], ['C16', 'Control del extrusor en Duet Web Control.']]],
    ] },
    { id: 'limpieza-exterior', t: 'Limpieza exterior y residuos de filamento', aut: 'OPERADOR', b: [
      ['pasos', [
        { t: 'Estacionar y enfriar', d: 'Ejecutar «Move head to the front» y esperar a que la boquilla baje de 50 °C.', img: 'C86' },
        { t: 'Retirar residuos sueltos', d: 'Con un pincel seco o un paño sin pelusa, retirar hilos, polvo y virutas de filamento del cuerpo del extrusor, la ventana del tensor y la entrada del PTFE.' },
        { t: 'Revisar la entrada del filamento', d: 'Comprobar que no haya fragmentos de filamento en la entrada superior ni en el racor neumático.' },
        { t: 'Revisar el disipador', d: 'Las aletas del disipador y la rejilla del ventilador deben estar libres de hilos o pelusa.', img: 'C109' },
      ]],
      ['av', 'precaucion', 'No usar aire comprimido directamente sobre el extrusor: introduce el polvo en los engranajes y en el detector de atasco {ACP}.'],
    ] },
    { id: 'engranajes', t: 'Limpieza de los engranajes de tracción', aut: 'OPERADOR', b: [
      ['p', 'Si los dientes del engranaje se llenan de filamento, pierden agarre y la extrusión se vuelve irregular. Modix indica limpiarlos con un **cepillo de latón** como parte de la revisión previa a la impresión {MODIX}.'],
      ['fig', 'C108', 'Engranaje de tracción con restos de filamento entre los dientes.'],
      ['pasos', [
        { t: 'Retirar el filamento', d: 'Descargar el filamento del cabezal (capítulo 10). El hotend debe enfriarse después.' },
        { t: 'Abrir la palanca', d: 'Presionar la palanca del extrusor para separar los engranajes.', img: 'C21' },
        { t: 'Cepillar los dientes', d: 'Con un cepillo de latón, cepillar los dientes visibles. Girar el engranaje con la mano y muy despacio para exponer el resto de los dientes.' },
        { t: 'Retirar las virutas', d: 'Recoger las virutas con un pincel o una pinza; no deben caer hacia el hotend.' },
        { t: 'Cargar y probar', d: 'Volver a cargar filamento y extruir 100 mm a 5 mm/s. El hilo debe salir continuo y sin chasquidos.' },
      ]],
      ['guia', 'limpiar-extrusores'],
    ] },
    { id: 'desgaste', t: 'Revisión de desgaste', aut: 'TECNICO', b: [
      ['tabla', ['Elemento', 'Señal de desgaste', 'Acción'], [
        ['Dientes de los engranajes', 'Dientes redondeados o brillantes; el filamento resbala aunque esté limpio', 'Reemplazo del engranaje o del eje (repuestos Bondtech) {TEC}'],
        ['Rodamiento del extrusor', 'Ruido, juego o giro áspero', 'Reemplazo {TEC}'],
        ['Palanca y tuerca del tensor', 'Grietas, rosca dañada, el tensor no fija la presión', 'Reemplazo del conjunto del tensor {TEC}'],
        ['Cuerpo del extrusor', 'Fisuras cerca de los tornillos', 'Reemplazo {TEC}'],
        ['Racor neumático', 'El PTFE se sale o tiene juego', 'Reemplazo del racor'],
      ], 'Inspección de desgaste del extrusor'],
      ['p', 'Modix publica una lista de proveedores de piezas del cabezal: Bondtech (conjunto del tensor, engranaje del motor, eje, conjunto del eje principal), Slice Engineering (heatbreak, calentador de 50 W) y E3D (boquillas Volcano) {MODIX}.'],
    ] },
    { id: 'tension', t: 'Tensión del tensor (thumbscrew)', aut: 'OPERADOR', b: [
      ['p', 'El tensor solo debe apretarse hasta que el filamento **no resbale** cuando el extrusor tira de él o cuando se tira a mano; como máximo **0,4 N·m** {MODIX}.'],
      ['fig', 'E239', 'No sobreapretar el tensor del extrusor (Do not over-tighten the thumbscrew tensioner).'],
      ['pasos', [
        { t: 'Cargar el filamento', d: 'Modix recomienda hacer el ajuste con el filamento cargado.' },
        { t: 'Apretar hasta el tope', d: 'Girar el tensor a mano hasta el final, sin herramienta.' },
        { t: 'Aflojar según el material', d: 'Filamentos rígidos (PLA, PETG, ABS…): aflojar **1 a 2 vueltas completas**. Filamentos flexibles (TPU): aflojar **3 a 4 vueltas**. Es la recomendación de Bondtech publicada por Modix.' },
        { t: 'Comprobar', d: 'Extruir 100 mm a 5 mm/s y observar el filamento: no debe resbalar ni quedar aplastado.' },
      ]],
      ['av', 'advertencia', 'Un tensor demasiado apretado aplasta el filamento, aumenta la fricción y puede dañar el rodamiento; uno demasiado flojo hace que el engranaje patine y «muerda» el filamento.'],
    ] },
    { id: 'filamento-triturado', t: 'Filamento triturado o mordido', aut: 'OPERADOR', b: [
      ['p', 'Un filamento con una muesca profunda o convertido en polvo junto al engranaje indica que el extrusor empuja pero el filamento no avanza.'],
      ['tabla', ['Causa posible', 'Comprobación', 'Corrección'], [
        ['Boquilla parcialmente obstruida', 'Extruir a mano 100 mm a 5 mm/s: el hilo sale fino o a tirones', '[Desatasco](#/cap/mant-hotends/obstrucciones)'],
        ['Temperatura demasiado baja para el material', 'Comparar con la ficha del fabricante del filamento', 'Subir unos 5 °C, según Modix {MODIX}'],
        ['Primera capa demasiado baja', 'La primera capa se ve aplastada o transparente', 'Ajustar el Z offset / babystepping'],
        ['Tensor mal ajustado', 'Ver la sección anterior', 'Reajustar'],
        ['PLA ablandado por el calor del cerramiento cerrado', 'Atascos después de varias horas con la tapa cerrada', 'Imprimir PLA con la tapa superior abierta {MODIX}'],
        ['Filamento húmedo o de mala calidad', 'Chasquidos o burbujas en la boquilla; filamento quebradizo', 'Secar el filamento (capítulo 9)'],
      ], 'Filamento triturado: causas y correcciones'],
      ['diag', 'extrusor-ruido'],
    ] },
    { id: 'recorrido', t: 'Limpieza del recorrido del filamento', aut: 'OPERADOR', b: [
      ['p', 'El filamento recorre: carrete → tubo PTFE → detector de atasco → extrusor → hotend. Cada punto de fricción se suma; en una máquina de gran formato los tubos son largos.'],
      ['pasos', [
        { t: 'Portacarretes', d: 'Verificar que el carrete gira libre, que el filamento no se cae del portacarretes y que no hay nudos.' },
        { t: 'Tubo PTFE y carrete retráctil', d: 'Revisar que el tubo no tenga curvas cerradas ni puntos aplastados y que el carrete retráctil lo recoja sin tirones. Modix indica que las curvas muy cerradas «rompen» el tubo y crean fricción adicional {MODIX}.', img: 'E553' },
        { t: 'Filtro de polvo', d: 'Opcional: Modix sugiere un pequeño trozo de espuma en el filamento antes del extrusor como filtro de polvo {MODIX}.' },
        { t: 'Detector de atasco', d: 'Comprobar que el filamento pasa recto por el detector y que su rueda gira al extruir.', img: 'C23' },
      ]],
    ] },
    { id: 'ptfe', t: 'Revisión de los tubos PTFE', aut: 'OPERADOR', b: [
      ['p', 'La guía de PTFE de la BIG-Meter V4 lista **dos tubos PTFE de 4 mm de diámetro exterior, 3 mm interior y 3000 mm de largo** (uno por cabezal), un racor neumático PG-4-6 y dos carretes retráctiles montados en el perfil central de la tapa superior. En el lado del extrusor, el tubo se inserta en el racor neumático {MODIX}.'],
      ['av', 'nota', 'Discrepancia documental: la guía de apriete del hotend dice que el tubo de 4 mm es adecuado solo para la Big-60 y la 120Z y que el de 6 mm va al racor neumático; las imágenes de Modix muestran ambos diámetros. Confirmar el diámetro instalado en cada cabezal de la ACP {VERIFICAR}.'],
      ['figs', [['C22', 'Cabezales con tubo de 4 mm y de 6 mm (imagen de Modix).'], ['E554', 'Detector de atasco con tubo de 6 mm arriba y de 4 mm abajo.']]],
      ['ul', [
        'Longitud correcta: el tubo no debe estirarse con el cabezal en una esquina ni colgar por debajo de la correa Y con el cabezal en el centro {MODIX}.',
        'Corte recto y limpio en los extremos; un corte inclinado deja un escalón donde se engancha el filamento.',
        'El tubo debe entrar **hasta el fondo**: si el filamento no queda centrado en el engranaje, Modix sugiere rebajar ligeramente el tubo con una cuchilla {MODIX}.',
        'Comprobar que el tubo no limite el recorrido completo del cabezal: con la impresora apagada, mover el cabezal lentamente por toda la cama y verificar que el tubo sea suficientemente largo y no se enganche en los soportes {MODIX}.',
        'Reemplazar el tubo si está aplastado, rayado por dentro o deformado por calor.',
      ]],
      ['av', 'precaucion', 'Mover el cabezal a mano siempre con lentitud: los motores girados sin alimentación generan corriente hacia la electrónica {MODIX}.'],
    ] },
    { id: 'motor-engranaje', t: 'Engranaje del motor y prisionero', aut: 'TECNICO', b: [
      ['p', 'El engranaje del motor se monta con el lado del prisionero hacia el extremo del eje, **a 1,5 mm** del cuerpo del extrusor, y el prisionero se aprieta **sobre la cara plana del eje** {MODIX}. Un prisionero flojo provoca subextrusión intermitente {MODIX}.'],
      ['ilus', 'd-polea-prisionero', 'El prisionero siempre apoya sobre la cara plana del eje en «D» (mismo principio en engranajes y poleas).'],
      ['ul', [
        'Revisión trimestral junto con la alineación de los engranajes del extrusor {MODIX}.',
        'Si el prisionero se afloja de nuevo, aplicar una gota de fijador de roscas azul {MODIX}.',
        'Tarea de técnico: requiere desmontar el motor del extrusor {TEC}.',
      ]],
    ] },
    { id: 'atascos', t: 'Atascos en el extrusor', aut: 'OPERADOR', b: [
      ['p', 'Un atasco puede estar en el extrusor (filamento enredado o partido en los engranajes) o en el hotend (boquilla o heatbreak). El detector de atasco pausa la impresión cuando el filamento deja de avanzar; el aviso no indica dónde está la obstrucción.'],
      ['pasos', [
        { t: 'Pausar y no cancelar de inmediato', d: 'Si la impresión se pausó, dejar el cabezal estacionado y conservar la temperatura para poder retirar el filamento.' },
        { t: 'Retirar el filamento', d: 'Abrir la palanca y tirar del filamento hacia arriba. Si sale con la punta deformada, el problema está en el hotend.' },
        { t: 'Si el filamento está partido dentro', d: 'Con el hotend caliente, empujar el resto con un tramo nuevo de filamento. Si no avanza, aplicar el desatasco del capítulo 23.' },
        { t: 'Revisar engranajes', d: 'Con el hotend frío, limpiar los engranajes (sección «Limpieza de los engranajes de tracción»).' },
      ]],
      ['diag', 'no-sale-filamento'],
      ['guia', 'diagnosticar-extrusion'],
    ] },
    { id: 'conexiones', t: 'Inspección de conexiones', aut: 'OPERADOR', b: [
      ['p', 'Inspección **visual** con el equipo apagado: cable del motor del extrusor, cable del detector de atasco y cables del cabezal dentro de la cadena portacables.'],
      ['ul', [
        'Aislamiento sin cortes ni aplastamientos donde el cable sale de la cadena.',
        'Conectores bien asentados (sin tocarlos ni desconectarlos).',
        'Cables sujetos con bridas sin tensión en los extremos.',
      ]],
      ['av', 'peligro', 'No conectar ni desconectar conectores con la electrónica energizada. Si un conector parece flojo, apagar, aislar de la red y avisar al técnico {TEC}.'],
      ['p', 'Modix pide verificar que los motores E0 y E1 estén conectados al puerto correcto de la placa {MODIX}; es una comprobación interna de técnico.'],
    ] },
    { id: 'videos', t: 'Videos de referencia', aut: 'OPERADOR', b: [
      ['p', 'Videos de Modix sobre el montaje del extrusor del cabezal Griffin. Sirven para identificar piezas; el montaje es tarea de técnico.'],
      ['video', 'PihUQl9cdy4'],
      ['video', 'ow_JhP1BL_8'],
      ['video', 'MsEGbUEdXCE'],
    ] },
  ],
  fuentes: [
    { cat: 'Ensamblaje', t: 'Griffin Primary Printhead', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/griffin-printhead-p-idex/', v: 'V4 IDEX' },
    { cat: 'Modix', t: 'V4 – Hotend tightening & Filament Loading', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-hotend-tightening-filament-loading/', v: 'V4' },
    { cat: 'Modix', t: 'V4 – Pre-printing checklist', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'V4' },
    { cat: 'Mantenimiento', t: 'Troubleshoot: Clog/Under Extrusion', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/', v: 'Todas' },
    { cat: 'Mantenimiento', t: 'Print Head Parts Sourcing', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/sourcing/', v: 'Griffin' },
    { cat: 'Ensamblaje', t: 'PTFE & Spool shelf (BIG-Meter V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-ptfe-spool-shelf-meter/', v: 'V4' },
    { cat: 'Mecánica', t: 'Bondtech – resellers y repuestos', a: 'Bondtech', u: 'https://www.bondtech.se/resellers/', v: 'BMG' },
  ],
});
