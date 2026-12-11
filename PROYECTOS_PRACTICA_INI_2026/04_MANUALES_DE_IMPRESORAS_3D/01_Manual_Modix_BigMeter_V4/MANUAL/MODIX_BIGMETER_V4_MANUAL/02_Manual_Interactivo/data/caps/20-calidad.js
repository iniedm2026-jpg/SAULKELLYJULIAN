/* Capítulo 20 · Calidad y defectos de impresión.
   Fuentes: V4 – Pre-printing checklist, V4 – Test Print & Bed Compensation Test, Troubleshoot: Layer Shift,
   Troubleshoot: Clog/Under Extrusion, IDEX – XY Calibration, V4 – Slicer setup (Modix). El método de diagnóstico
   por variables y el registro de calidad son propuestas de la ACP ({ACP}). */
MDX.cap({
  id: 'calidad',
  n: 20,
  t: 'Calidad y defectos de impresión',
  icon: 'target',
  resumen: 'Método para diagnosticar la calidad de una impresión en la BIG-Meter V4, galería interactiva de 24 defectos con causas, comprobaciones y soluciones, tabla rápida de síntomas y particularidades de IDEX y del gran formato.',
  aut: 'MIXTO',
  portada: 'C69',
  secs: [
    {
      id: 'metodo', t: 'Método de diagnóstico de calidad', aut: 'OPERADOR',
      b: [
        ['p', 'Un defecto de calidad casi nunca se resuelve cambiando varios ajustes a la vez. El método siguiente permite encontrar la causa con el menor número de pruebas y sin desperdiciar material {ACP}.'],
        ['ilus', 'c-flujo-laminado', 'El defecto puede originarse en cualquier etapa del flujo: modelo, laminado, preparación del equipo o impresión.'],
        ['pasos', [
          { t: 'Observar antes de retirar', d: 'Con la pieza aún en la cama, anotar en qué capa o altura aparece el defecto, en qué zona de la cama, con qué cabezal (T0 o T1) y si afecta a toda la pieza o solo a una parte.' },
          { t: 'Identificar el defecto', d: 'Comparar con la galería de este capítulo y con los ejemplos oficiales de primera capa del capítulo 18.' },
          { t: 'Clasificar el origen probable', d: 'Material, laminador, preparación del equipo, mecánica o entorno (ver la tabla de orígenes).' },
          { t: 'Comprobar de lo simple a lo complejo', d: 'Primero lo que el operador puede revisar sin herramientas (filamento, cama, vista previa, temperaturas); después lo mecánico, que corresponde al técnico.' },
          { t: 'Cambiar una sola variable', d: 'Modificar un único ajuste por prueba y anotar su valor anterior y nuevo.' },
          { t: 'Validar con una prueba pequeña', d: 'Imprimir solo la zona afectada o una pieza reducida antes de repetir el trabajo completo, como recomienda Modix antes de trabajos largos {MODIX}.' },
          { t: 'Registrar el resultado', d: 'Anotar en la bitácora el defecto, la causa encontrada y el ajuste que lo resolvió.' }
        ]],
        ['av', 'info', 'Regla práctica {ACP}: si el defecto aparece **siempre en el mismo lugar de la máquina** (misma altura, misma zona de la cama) aunque cambie la pieza, la causa suele ser mecánica o de calibración; si cambia con el archivo o con los ajustes, la causa suele estar en el laminado o en el material.'],
        ['av', 'advertencia', 'Las revisiones mecánicas (poleas, correas, guías, husillos, hotend) se hacen con el equipo apagado y desconectado, y las realiza el personal técnico {TEC}.']
      ]
    },
    {
      id: 'galeria', t: 'Galería interactiva de defectos', aut: 'OPERADOR',
      b: [
        ['p', 'Cada ficha incluye descripción, síntomas, causas probables, comprobaciones, solución básica, solución avanzada, prevención, nivel de autorización, enlaces relacionados y videos oficiales cuando existen. Las fichas con fotografía oficial de Modix la muestran; las demás usan una ilustración educativa propia.'],
        ['mod', 'defectos']
      ]
    },
    {
      id: 'tabla-rapida', t: 'Tabla rápida de síntomas', aut: 'OPERADOR',
      b: [
        ['tabla', ['Lo que se observa', 'Defecto probable', 'Primera comprobación'], [
          ['Esquinas levantadas, base curvada', '[Warping](#/defectos?d=warping)', 'Limpieza de la cama con IPA y temperatura real de la cama'],
          ['Hilos finos entre partes', '[Stringing](#/defectos?d=stringing)', 'Retracción y humedad del filamento'],
          ['Paredes delgadas, huecos, capas incompletas', '[Subextrusión](#/defectos?d=subextrusion)', 'Engranaje del extrusor, carrete y boquilla'],
          ['Exceso de material, cotas mayores', '[Sobreextrusión](#/defectos?d=sobreextrusion)', 'Diámetro de filamento (1,75 mm) y flujo en el laminador'],
          ['Primera capa con crestas o líneas separadas', '[Primera capa](#/defectos?d=primera-capa)', 'Babystepping y prueba de compensación'],
          ['Capas que se separan con la mano', '[Delaminación](#/defectos?d=separacion-capas)', 'Temperatura de boquilla, ventilador y corrientes de aire'],
          ['La pieza «salta» en X o Y a partir de una capa', '[Desplazamiento de capas](#/defectos?d=desplazamiento)', 'Velocidad, obstáculos y poleas (técnico)'],
          ['Bandas horizontales repetidas', '[Z-banding](#/defectos?d=z-banding)', 'Husillos y altura de capa (técnico)'],
          ['Ondas junto a esquinas y textos', '[Ghosting](#/defectos?d=ghosting)', 'Velocidad y aceleración'],
          ['Base más ancha que el resto', '[Pata de elefante](#/defectos?d=elephant-foot)', 'Distancia de la primera capa'],
          ['Grietas en las paredes', '[Grietas](#/defectos?d=grietas)', 'Material, recinto cerrado y corrientes de aire'],
          ['Burbujas, chasquidos, poros', '[Burbujas](#/defectos?d=burbujas) o [humedad](#/defectos?d=humedad)', 'Secado del filamento'],
          ['Superficie áspera o facetada', '[Superficies rugosas](#/defectos?d=rugosas)', 'Calidad del STL y versión del laminador'],
          ['Nido de filamento en el aire', '[Spaghetti](#/defectos?d=spaghetti)', 'Cancelar y revisar adhesión y soportes'],
          ['Voladizos caídos o soportes difíciles de quitar', '[Soportes](#/defectos?d=soportes)', 'Vista previa de soportes'],
          ['No sale material o sale con intermitencia', '[Atascos](#/defectos?d=atascos)', 'Guía de atascos de Modix'],
          ['La pieza se rompe con poca carga', '[Piezas débiles](#/defectos?d=debiles)', 'Paredes, relleno y orientación'],
          ['Medidas fuera de tolerancia', '[Dimensional](#/defectos?d=dimensional)', 'Contracción del material y flujo'],
          ['Los dos colores o materiales no coinciden', '[Desalineación IDEX](#/defectos?d=desalineacion-idex)', 'Calibración XY de IDEX'],
          ['Marcas o gotas del cabezal en espera', '[Marcas de boquilla](#/defectos?d=marcas-boquilla)', 'Temperatura de espera, torre y escudo de purga'],
          ['El cabezal golpea la pieza o la cama', '[Colisión](#/defectos?d=colision)', 'Paro de emergencia y revisión técnica'],
          ['Ruidos y marcas periódicas', '[Vibraciones](#/defectos?d=vibraciones)', 'Superficie de apoyo y velocidad'],
          ['Fallos que solo aparecen en piezas grandes', '[Gran formato](#/defectos?d=gran-formato)', 'Entorno, tiempo y contracción']
        ], 'Del síntoma a la ficha del defecto'],
        ['p', 'Si el problema no es de calidad sino de funcionamiento del equipo (no calienta, no hace la referencia, error de comunicación), se usa el [diagnóstico interactivo](#/diagnostico).']
      ]
    },
    {
      id: 'origen', t: 'Orígenes de los defectos', aut: 'OPERADOR',
      b: [
        ['tabla', ['Origen', 'Ejemplos', 'Quién corrige'], [
          ['Material', 'Filamento húmedo, diámetro incorrecto, nudos, material equivocado', 'Operador'],
          ['Laminador', 'Temperaturas, retracción, soportes, velocidad, costura Z, cabezal asignado', 'Operador con perfil aprobado {ACP}'],
          ['Preparación del equipo', 'Cama sucia, primera capa, BLTouch, ventilador de capa mal orientado, PTFE enredado', 'Operador'],
          ['Mecánica y calibración', 'Poleas flojas, correas, guías, husillos, compensación de cama, desfase IDEX', 'Técnico {TEC}'],
          ['Entorno', 'Corrientes de aire, temperatura y humedad del recinto, vibraciones del piso', 'Responsable del laboratorio {ACP}']
        ], 'Clasificación del origen'],
        ['p', 'Las comprobaciones previas de Modix (cama limpia, ajustes del material, cama precalentada, extrusor, PTFE, filamento, vista previa del G-code) eliminan la mayoría de los defectos antes de imprimir {MODIX}. Ver [capítulo 18](#/cap/primera-impresion/antes) y las [listas de verificación](#/checklists).']
      ]
    },
    {
      id: 'imagenes', t: 'Fotografías oficiales e ilustraciones', aut: 'OPERADOR',
      b: [
        ['p', 'Solo se usa como fotografía de un defecto una imagen oficial de Modix que muestre ese defecto. Cuatro fichas tienen fotografía oficial; las veinte restantes usan una ilustración educativa propia, que muestra la idea general y no reproduce un caso real {ILUS}.'],
        ['figs', [
          ['C69', 'Primera capa: ejemplos oficiales de altura incorrecta, aceptable y perfecta (Modix).'],
          ['C147', 'Atasco: boquilla obstruida (Modix).'],
          ['C66', 'Desalineación IDEX: patrón de calibración XY (Modix).'],
          ['C139', 'Superficie irregular por versión del laminador (Modix).']
        ]],
        ['ilus', 'c-desplazamiento', 'Ejemplo de ilustración educativa: desplazamiento de capas.'],
        ['pendiente', 'Pieza real de la ACP con warping en esquinas de una pieza larga, junto a la misma pieza corregida.'],
        ['pendiente', 'Pieza real de la ACP con desplazamiento de capas, con indicación de la capa donde comenzó.'],
        ['pendiente', 'Pieza real de la ACP con stringing antes y después de ajustar la retracción.'],
        ['pendiente', 'Pieza IDEX de la ACP con torre y escudo de purga, mostrando la calidad del cambio de cabezal.']
      ]
    },
    {
      id: 'idex', t: 'Calidad en impresiones IDEX', aut: 'MIXTO',
      b: [
        ['ul', [
          'Desfase entre cabezales en X o Y: se corrige con la calibración XY de IDEX y su patrón de líneas {MODIX}.',
          'Diferencia de altura entre boquillas: es un problema mecánico distinto del desfase XY; se diagnostica por separado.',
          'Goteo del cabezal en espera: usar temperatura de espera, torre de purga y escudo de purga, con el escudo primero en la lista de objetos {MODIX}.',
          'Cada cambio de herramienta tarda unos 30 s; muchos cambios por capa alargan el trabajo y aumentan el riesgo de marcas {MODIX}.',
          'Respetar los márgenes de colocación de cada modo (T0, T1, ambos) para evitar que un cabezal no alcance la pieza o choque {MODIX}.'
        ]],
        ['guia', 'idex-xy'],
        ['diag', 'boquilla-mas-alta'],
        ['p', 'Detalles de colocación en el laminador: [capítulo 16](#/cap/laminador/idex-colocacion). Modos de impresión: [capítulo 14](#/cap/modos-idex).']
      ]
    },
    {
      id: 'gran-formato', t: 'Calidad en gran formato', aut: 'OPERADOR',
      b: [
        ['p', 'En piezas que ocupan gran parte de la cama de 1 m, los efectos de la contracción, el enfriamiento y el tiempo se acumulan. Una falla a las 30 horas pierde todo el material y el tiempo anterior.'],
        ['ul', [
          'Probar primero una sección representativa (esquina, voladizo o zona fina) antes del trabajo completo {MODIX} {ACP}.',
          'Usar borde (brim) en piezas largas y en materiales de alta contracción {ACP}.',
          'Abrir o cerrar puertas y tapa según el material ([capítulo 9](#/cap/materiales)); con PLA, Modix indica mantenerlas abiertas {MODIX}.',
          'Evitar corrientes de aire del aire acondicionado sobre la cama {ACP}.',
          'Verificar el filamento disponible y su secado antes de iniciar {MODIX}.',
          'Preferir boquillas mayores y capas más altas en piezas funcionales para reducir el tiempo ([capítulo 17](#/cap/laminado/reducir-tiempo)).'
        ]],
        ['ilus', 'c-gran-formato', 'Efectos acumulados en piezas de gran formato.'],
        ['p', 'Ver la ficha [Errores propios de piezas de gran formato](#/defectos?d=gran-formato) y las [impresiones de larga duración](#/cap/monitoreo/largas).']
      ]
    },
    {
      id: 'despues-falla', t: 'Después de una impresión fallida', aut: 'OPERADOR',
      b: [
        ['check', 'cal-despues-falla', [
          '¿Hubo daños? Revisar la lámina PEI en busca de marcas o desgaste {MODIX}.',
          'Si la pieza se despegó o hubo desplazamiento de capas: revisar si el BLTouch se dañó {MODIX}.',
          'Comprobar que el cabezal se mueve con normalidad {MODIX}.',
          'Verificar que los ejes X, Y y Z hacen la referencia uno por uno {MODIX}.',
          'Desplazamiento de capas: seguir la guía de desplazamiento de capas {MODIX}.',
          'Atasco o subextrusión: seguir la guía de atascos y subextrusión {MODIX}.',
          'Registrar la falla y la causa en la bitácora {ACP}.'
        ]],
        ['diag', 'capas-desplazadas'],
        ['guia', 'diagnosticar-extrusion']
      ]
    },
    {
      id: 'registro', t: 'Registro de calidad', aut: 'OPERADOR',
      b: [
        ['p', 'Llevar un registro de los defectos y sus soluciones permite construir, con el tiempo, perfiles de laminado aprobados para cada material y boquilla del equipo de la ACP {ACP}.'],
        ['dl', [
          ['Datos del trabajo', 'Archivo, laminador y versión, material y lote, boquilla, modo IDEX.'],
          ['Defecto', 'Nombre según la galería, capa o altura, zona de la cama, cabezal.'],
          ['Causa y corrección', 'Variable cambiada, valor anterior y nuevo, resultado de la prueba.'],
          ['Evidencia', 'Fotografía de la pieza con escala y fecha.']
        ]],
        ['p', 'El registro se hace en la [bitácora](#/bitacora) del manual.'],
        ['pendiente', 'Plantilla de registro de calidad aprobada por la División (formato institucional).']
      ]
    }
  ],
  fuentes: [
    { cat: 'Modix', t: 'V4 – Pre-printing checklist', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-pre-printing-checklist/', v: 'V4' },
    { cat: 'Modix', t: 'V4 – Test Print & Bed Compensation Test', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-test-print-bed-compensation-test/', v: 'V4' },
    { cat: 'Modix', t: 'Troubleshoot: Layer Shift', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-layer-shift/' },
    { cat: 'Modix', t: 'Troubleshoot: Clog/Under Extrusion', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/troubleshoot-clog-under-extrusion-2/' },
    { cat: 'Modix', t: 'IDEX – XY Calibration', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex-xy-calibration/' },
    { cat: 'Modix', t: 'V4 – Slicer setup', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-slicer-setup/', v: 'V4' }
  ]
});
