/* Capítulo 16 · Instalación y configuración del laminador.
   Fuentes: V4 – Slicer setup, Downloads, IDEX User Guides, PETG + PLA As Support Material y PETG + Water-Soluble Support
   (área de clientes de Modix, consultadas el 03-12-2026); DWC Manual (Duet3D). */
MDX.cap({
  id: 'laminador',
  n: 16,
  t: 'Instalación y configuración del laminador',
  icon: 'layers',
  resumen: 'Laminadores compatibles con la BIG-Meter V4 según Modix (Cura, PrusaSlicer, Simplify3D y OrcaSlicer), perfiles oficiales, parámetros de la máquina y de los cabezales IDEX, G-code de inicio y fin, y envío de archivos a Duet Web Control.',
  aut: 'MIXTO',
  portada: 'C117',
  secs: [
    {
      id: 'compatibles', t: 'Laminadores compatibles y perfiles oficiales', aut: 'OPERADOR',
      b: [
        ['p', 'El laminador (slicer) convierte el modelo 3D en G-code: la lista de movimientos, temperaturas y extrusiones que ejecuta el controlador Duet. Modix publica guías y perfiles para cuatro laminadores en su página de descargas {MODIX}. Los perfiles se descargan desde el área de clientes, que requiere el usuario de la institución.'],
        ['tabla', ['Laminador', 'Perfil oficial para la BIG-Meter', 'Costo', 'Uso con IDEX', 'Observaciones'], [
          ['UltiMaker Cura', 'Integrado desde Cura 5.3 («Modix V4 BIG-Meter» en la lista de impresoras). Modix ofrece además un paquete «CURA V4 Profiles» {MODIX}.', 'Gratuito {MODIX}', 'No documentado por Modix {VERIFICAR}', 'Modix recibió reportes de resultados deficientes con Cura 5.3 en algunos usuarios (ver «Configuración en Cura»).'],
          ['PrusaSlicer', '«Meter_V4 single 0.4 PLA detailed» y «BigMeter_V4 single 0.4 PLA fast» (un cabezal) {MODIX}.', 'Gratuito {MODIX}', 'Sí. Los perfiles IDEX están en las guías de usuario IDEX: «Meter_0.4_PLA+PETG», «Meter_0.8_PLA+PETG» y «soluble_PETG 0.4_METER_IDEX» {MODIX}.', 'Es el laminador que Modix usa en todas sus guías de impresión IDEX.'],
          ['Simplify3D', '«Modix Big-Meter S3D» (archivo .fff) {MODIX}.', 'De pago: Modix indica USD 199 por usuario {MODIX}', 'Admite 1 o 2 extrusores en la configuración {MODIX}', 'El enlace del perfil apunta a la carpeta de la generación 3: confirmar su vigencia para la V4 IDEX {VERIFICAR}.'],
          ['OrcaSlicer', '«Orca BigMeter» (perfiles actualizados el 9 de abril de 2026 según la página de descargas) e instrucciones de importación en PDF {MODIX}.', 'Gratuito', 'No documentado en las guías IDEX {VERIFICAR}', 'Seguir el PDF de importación de Modix.']
        ], 'Laminadores con perfil oficial de Modix'],
        ['av', 'info', 'Modix también ofrece perfiles para otros modelos (BIG-60, BIG-120X, BIG-120Z, BIG-180X, BIG-40, Everest). Solo deben usarse los perfiles **BIG-Meter** y, entre ellos, los marcados **V4**.', 'Perfil correcto'],
        ['av', 'precaucion', 'Laminador y versión utilizados en la ACP: {VERIFICAR}. Mientras no se confirme, se recomienda usar PrusaSlicer con los perfiles V4 de Modix porque es el único con perfiles IDEX documentados {ACP}.', 'Pendiente institucional'],
        ['figs', [['C120', 'Logotipo de UltiMaker Cura (página de configuración de laminadores de Modix).'], ['C137', 'Logotipo de PrusaSlicer.'], ['C138', 'Logotipo de Simplify3D.']]],
        ['video', 'UtQmxm-joH0']
      ]
    },
    {
      id: 'eleccion', t: 'Criterios para elegir el laminador', aut: 'OPERADOR',
      b: [
        ['ul', [
          '**Prioridad 1:** el laminador que la institución ya usa y tiene licenciado o aprobado {VERIFICAR}.',
          '**Impresión con dos cabezales (IDEX):** PrusaSlicer, porque Modix publica sus perfiles y explica sus ajustes para PETG con soporte de PLA y con soporte soluble {MODIX}.',
          '**Un solo cabezal:** Cura (integrado desde 5.3), PrusaSlicer u OrcaSlicer con el perfil BIG-Meter V4.',
          '**Simplify3D:** solo si existe licencia institucional y se confirma la vigencia del perfil para la V4 {VERIFICAR}.',
          'Un mismo trabajo se lamina siempre con el mismo laminador y versión; si se cambia de versión, se repite una prueba pequeña antes de una pieza grande {ACP}.'
        ]]
      ]
    },
    {
      id: 'descarga', t: 'Descarga e instalación', aut: 'OPERADOR',
      b: [
        ['p', 'Los programas se obtienen únicamente de sus sitios oficiales y la instalación en equipos institucionales se realiza conforme a las políticas de tecnología de la ACP {ACP}.'],
        ['tabla', ['Programa', 'Sitio oficial'], [
          ['UltiMaker Cura', '[ultimaker.com/software/ultimaker-cura](https://ultimaker.com/software/ultimaker-cura)'],
          ['PrusaSlicer', '[prusa3d.com/prusaslicer](https://www.prusa3d.com/prusaslicer/)'],
          ['OrcaSlicer', '[orcaslicer.com](https://www.orcaslicer.com/)'],
          ['Simplify3D', '[simplify3d.com](https://www.simplify3d.com/) (licencia de pago)']
        ], 'Descarga de laminadores'],
        ['p', 'Los perfiles de la BIG-Meter V4 se descargan desde [Downloads](https://www.support.modix3d.com/downloads/) y [V4 – Slicer setup](https://www.support.modix3d.com/v4-slicer-setup/) del área de clientes de Modix {MODIX}. Se recomienda guardar una copia de los perfiles descargados, con su fecha, en la carpeta técnica del equipo {ACP}.'],
        ['av', 'nota', 'Cura: Modix recomienda descargar la versión más reciente porque sus impresoras están integradas desde la 5.3. Esa recomendación se refiere al laminador, no al firmware de la impresora; el firmware se mantiene en la versión soportada por Modix (capítulo 34).']
      ]
    },
    {
      id: 'cura', t: 'Configuración en UltiMaker Cura', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Abrir el asistente', d: 'Al abrir Cura por primera vez aparece un asistente de configuración; pulsar «Get started». Si Cura ya estaba configurado, la impresora se agrega desde la esquina superior izquierda {MODIX}.', img: 'C114' },
          { t: 'Agregar una impresora', d: 'Usar la opción para agregar una impresora nueva.', img: 'C115' },
          { t: 'Elegir «Non UltiMaker printer»', d: 'Seleccionar «Add a non-UltiMaker printer» {MODIX}.', img: 'C116' },
          { t: 'Seleccionar el modelo', d: 'Bajar hasta el grupo **Modix** y elegir **Modix V4 BIG-Meter**. No elegir los modelos V3 {MODIX}.', img: 'C117' },
          { t: 'Revisar la máquina', d: 'En los ajustes de la máquina, comprobar que el diámetro de filamento sea **1,75 mm** (Cura puede traer 2,85 mm por defecto) y que el diámetro de boquilla coincida con el instalado {MODIX}.' }
        ]],
        ['av', 'advertencia', 'Modix recibió reportes de que Cura 5.3 no funciona bien para algunos usuarios y sugiere probar el tipo de G-code («G-code flavor») **Marlin** en los ajustes de la máquina. Antes de adoptar ese cambio, debe validarse con una pieza pequeña y con autorización técnica {MODIX} {VERIFICAR}.', 'Cura 5.3'],
        ['fig', 'C139', 'Ejemplo de Modix: la misma pieza laminada con Cura 4.1 y con Cura 5.3.'],
        ['av', 'precaucion', 'Si se instala el hotend **Super Volcano**, la altura máxima del eje Z en el laminador debe reducirse 30 mm {MODIX}. Cabezal instalado en la ACP: {VERIFICAR}.']
      ]
    },
    {
      id: 'prusaslicer', t: 'Configuración en PrusaSlicer', aut: 'OPERADOR',
      b: [
        ['pasos', [
          { t: 'Descargar el paquete de configuración', d: 'Para un cabezal: «Meter_V4 single 0.4 PLA detailed» o «BigMeter_V4 single 0.4 PLA fast». Para IDEX: el perfil correspondiente de las guías IDEX de Modix (por ejemplo «Meter_0.4_PLA+PETG») {MODIX}.', img: 'C121' },
          { t: 'Importar el paquete', d: 'Menú **File › Import › Import Config Bundle** (en las guías IDEX: Edit › Import › Import Config) {MODIX}.', img: 'C122' },
          { t: 'Seleccionar el archivo', d: 'Elegir el archivo descargado y abrirlo.', img: 'C123' },
          { t: 'Elegir la impresora Modix', d: 'Seleccionar la impresora Modix agregada en la lista de impresoras {MODIX}.', img: 'C124' },
          { t: 'Activar el modo experto', d: 'Activar «Expert Mode» (esquina superior derecha) para ver todos los ajustes avanzados {MODIX}.' }
        ]],
        ['h', 'Ajustes del perfil que no deben cambiarse sin justificación'],
        ['tabla', ['Pestaña', 'Ajuste', 'Valor o criterio de Modix'], [
          ['Printer › General', 'Volumen, número de extrusores, tipo de G-code', 'Según el modelo; 2 extrusores en IDEX; G-code flavor **RepRap** {MODIX}'],
          ['Printer › Machine limits', 'Aceleraciones', 'Siempre **Ignore**: las aceleraciones están en la configuración del equipo y no deben controlarse desde el laminador; hacerlo puede dañar la máquina y no lo cubre la garantía {MODIX}'],
          ['Printer › Extruder 1 y 2', 'Diámetro de boquilla', 'Debe coincidir con la boquilla física instalada {MODIX}'],
          ['Printer › Extruder 1 y 2', 'Retracción', '0,4 mm sirve para la mayoría de los materiales con el cabezal Griffin y boquilla de 0,4/0,6 mm; con boquillas mayores, menos retracción y a veces longitud extra al reiniciar {MODIX}'],
          ['Printer › Extruder 1 y 2', 'Lift Z (Z-hop)', '0,5–1 mm es **necesario** para evitar choques de la boquilla con la pieza en los desplazamientos {MODIX}'],
          ['Printer › Extruder 1 y 2', 'Velocidad de retracción', '40 mm/s; si el engranaje muerde el filamento, 20 mm/s {MODIX}'],
          ['Filament', 'Diámetro', '1,75 mm. Modix no admite filamento de 2,85 mm {MODIX}'],
          ['Filament › Advanced', 'Max volumetric speed', 'Con materiales solubles, 3,5 mm³/s para no saturar la boquilla en la torre de purga {MODIX}'],
          ['Filament › Overrides', 'Retracción por material', 'Ejemplo del perfil IDEX: 1,2 mm para PETG {MODIX}']
        ], 'PrusaSlicer: ajustes clave según Modix'],
        ['av', 'peligro', 'No modificar las aceleraciones ni activar la sección «acceleration and jerk» del laminador. Una aceleración que una impresora de gran formato no puede realizar provoca desplazamiento de capas y puede dañar la máquina {MODIX}.', 'Aceleraciones']
      ]
    },
    {
      id: 'simplify3d', t: 'Configuración en Simplify3D', aut: 'OPERADOR',
      b: [
        ['p', 'Usar solo si la institución cuenta con licencia y se confirma que el perfil corresponde a la V4 {VERIFICAR}.'],
        ['pasos', [
          { t: 'Asistente de configuración', d: 'En el asistente inicial, bajar hasta el final, elegir **Other** y pulsar Next {MODIX}.', img: 'C126' },
          { t: 'Datos de la máquina', d: 'Machine type: Cartesian. Firmware: RepRap. Baud rate: 57600. Build volume de la BIG-Meter: 1010 × 1010 × 1010 mm. Diámetro de boquilla: el instalado (Modix suministra 0,4, 0,6 y 0,8 mm). Diámetro de filamento: 1,75 mm. Extrusores: 1 o 2 {MODIX}.', img: 'C127' },
          { t: 'Importar el perfil FFF', d: 'Menú **File › Import FFF profile** y abrir el archivo .fff descargado {MODIX}.', img: 'C129' },
          { t: 'Seleccionar el archivo', d: 'Elegir el perfil de la BIG-Meter.', img: 'C130' },
          { t: 'Confirmar la importación', d: 'El programa confirma que el perfil se importó.', img: 'C131' },
          { t: 'Agregar un proceso', d: 'Con el modelo en la cama, pulsar **Add** en la esquina inferior izquierda y elegir el perfil de laminado; aceptar con OK {MODIX}.', img: 'C132' },
          { t: 'Preparar y exportar', d: 'Pulsar «Prepare for print!», revisar la vista previa y usar «Save Toolpaths to Disk» para exportar el G-code; luego subirlo con Duet Web Control {MODIX}.', img: 'C136' }
        ]]
      ]
    },
    {
      id: 'orca', t: 'Configuración en OrcaSlicer', aut: 'OPERADOR',
      b: [
        ['p', 'Modix publica el perfil «Orca BigMeter» y un documento PDF con las instrucciones de importación (Orca Profile import instructions) en su página de descargas {MODIX}. Los pasos exactos de importación y la versión de OrcaSlicer compatible deben tomarse de ese documento {VERIFICAR}.'],
        ['ul', [
          'Comprobar después de importar: volumen de impresión, diámetro de boquilla, filamento de 1,75 mm y tipo de G-code RepRap.',
          'Confirmar que los límites de máquina no impongan aceleraciones (criterio de Modix para todos los laminadores) {MODIX}.',
          'Hacer una impresión de prueba antes de usarlo en producción {ACP}.'
        ]]
      ]
    },
    {
      id: 'parametros-maquina', t: 'Dimensiones, cabezales y boquillas', aut: 'OPERADOR',
      b: [
        ['tabla', ['Parámetro', 'Valor', 'Fuente'], [
          ['Volumen de impresión (un cabezal)', '1010 × 1010 × 1010 mm', 'Especificación Gen4 y guía de Simplify3D {MODIX}'],
          ['Eje Y en el perfil IDEX de PrusaSlicer', '1050 mm', 'Guías IDEX {MODIX}'],
          ['Recorrido útil en Y con un cabezal', '970 mm', 'Guías IDEX {MODIX}'],
          ['Recorrido útil en Y con los dos cabezales', '925 mm', 'Guías IDEX {MODIX}'],
          ['Diámetro de filamento', '1,75 mm (no se admite 2,85 mm)', '{MODIX}'],
          ['Boquillas suministradas', '0,4, 0,6 y 0,8 mm (tipo Volcano)', '{MODIX}'],
          ['Boquillas instaladas en la ACP', 'T0: ___ · T1: ___', '{VERIFICAR}'],
          ['Herramientas', 'T0: cabezal primario (delantero, eje Y) · T1: cabezal secundario (trasero, eje U)', 'Configuración IDEX confirmada en el equipo'],
          ['Super Volcano', 'Reducir la altura Z máxima 30 mm', '{MODIX}']
        ], 'Parámetros de la máquina para el laminador'],
        ['p', 'Las boquillas Volcano se identifican por puntos grabados. Modix remite a la tabla de E3D: no confundirlas con las boquillas V6 estándar, que usan otra numeración {MODIX}.'],
        ['fig', 'C145', 'Tabla de identificación de boquillas Volcano por número de puntos: 0 = 0,60 mm; 1 = 0,80 mm; 2 = 1,00 mm; 3 = 1,20 mm; 4 = 0,40 mm.'],
        ['av', 'info', 'Si la discrepancia entre 1010 mm (volumen) y 1050 mm (eje Y del perfil IDEX) genera dudas, se debe usar sin cambios el valor del perfil oficial importado: el perfil IDEX ya incluye las zonas de estacionamiento de los cabezales.']
      ]
    },
    {
      id: 'idex-colocacion', t: 'Perfiles IDEX y colocación de objetos', aut: 'OPERADOR',
      b: [
        ['p', 'En IDEX, mientras un cabezal imprime, el otro permanece estacionado fuera del área de impresión. Por eso el recorrido útil en Y depende del cabezal o de la combinación usada. Modix indica márgenes mínimos respecto del frente y del fondo de la cama; fuera de ellos **los cabezales pueden chocar entre sí** y el daño no lo cubre la garantía {MODIX}.'],
        ['tabla', ['Modo', 'Distancia mínima al frente', 'Distancia mínima al fondo', 'Y útil (BIG-Meter)'], [
          ['Solo T0 (primario)', '25 mm', '55 mm', '970 mm'],
          ['Solo T1 (secundario)', '80 mm', '0 mm', '970 mm'],
          ['T0 + T1 en la misma pieza', '75 mm', '50 mm', '925 mm']
        ], 'Márgenes de colocación en Y (Modix, perfil con Y = 1050 mm)'],
        ['ilus', 'c-colocacion-idex', 'Franjas utilizables del eje Y según el cabezal. Los márgenes suman 125 mm (dos cabezales) u 80 mm (un cabezal) sobre los 1050 mm del perfil.'],
        ['h', 'Torre de purga y escudo'],
        ['ul', [
          'En cada cambio de herramienta queda material viejo en la boquilla. La **torre de purga** (wipe tower) lo extruye antes de imprimir la pieza; suele ubicarse a la izquierda del objeto para que el cabezal no gotee sobre la pieza {MODIX}.',
          'Modix usa además un **escudo de la torre** (Wipe Shield, archivo STL de Modix) alrededor de la torre para que no se caiga: se escala en XY a la medida de la torre y se corta a la altura de la última capa impresa con el cabezal secundario {MODIX}.',
          'El escudo debe quedar **primero** en la lista de objetos para que se imprima primero {MODIX}.',
          'Ancho de torre de 50 mm suele bastar para una torre mínima estable con escudo {MODIX}.',
          'Cada cambio de herramienta toma unos 30 s: el tiempo estimado por el laminador no los incluye. Ejemplo de Modix: 63 cambios agregan al menos 30 minutos {MODIX}.'
        ]],
        ['p', 'Los modos de impresión disponibles y sus animaciones se explican en el [capítulo 14](#/cap/modos-idex).'],
        ['video', 'h2e1hb-3KlQ']
      ]
    },
    {
      id: 'gcode-inicio-fin', t: 'G-code de inicio y fin', aut: 'TECNICO',
      b: [
        ['p', 'Los perfiles de Modix incluyen secuencias de inicio y fin. Su contenido se describe aquí solo para comprenderlo; **no** se entrega un script listo para copiar porque debe coincidir con las macros y la configuración reales del equipo {TEC}.'],
        ['dl', [
          ['Inicio (perfil IDEX de PrusaSlicer)', 'Hace la referencia de todos los ejes, selecciona el cabezal primario y levanta la boquilla 5 mm antes de imprimir {MODIX}.'],
          ['Fin (perfil IDEX de PrusaSlicer)', 'Retrae 50 mm el filamento del cabezal secundario, hace la referencia de los ejes y apaga calentadores y ventiladores {MODIX}.'],
          ['G-code por filamento', 'Comandos específicos de cada material. Modix usa `G10` para fijar la temperatura de espera y de impresión de cada herramienta {MODIX}.']
        ]],
        ['code', 'G10 P0 R150 S240   ; ejemplo publicado por Modix\n; P = herramienta (0 = primario, 1 = secundario)\n; R = temperatura de espera (cabezal estacionado)\n; S = temperatura de impresión', 'Ejemplo educativo de Modix (no ejecutar fuera del perfil)'],
        ['av', 'advertencia', 'No copiar secuencias de inicio de otras impresoras ni de internet. Un G-code de inicio incorrecto puede mover la cama contra la boquilla, calentar el cabezal equivocado o anular protecciones {ACP}.'],
        ['p', 'Los comandos usados por las secuencias se explican en la [biblioteca de comandos](#/comandos).']
      ]
    },
    {
      id: 'exportar', t: 'Exportación y envío a Duet Web Control', aut: 'OPERADOR',
      b: [
        ['p', 'El archivo se exporta como .gcode y se sube a la tarjeta SD de la impresora desde Duet Web Control (DWC) {DUET}.'],
        ['pasos', [
          { t: 'Subir y comenzar', d: 'El botón **Upload & Start** de la barra superior sube el archivo y la impresora empieza a calentar e imprimir enseguida {MODIX}. Usarlo solo si se está frente al equipo.', img: 'C70' },
          { t: 'Subir sin comenzar (recomendado)', d: 'En **Jobs**, usar «Upload G-Code File(s)». El archivo queda en la lista y se inicia después, con un clic, cuando el operador está presente {MODIX} {ACP}.', img: 'C71' },
          { t: 'Simular (opcional)', d: 'En Jobs, clic derecho › **Simulate**: ejecuta el archivo sin calentar ni mover ejes y calcula el tiempo con más precisión {DUET}.' }
        ]],
        ['av', 'precaucion', 'Duet3D recomienda no subir archivos durante una impresión, para no interferir con la lectura de la tarjeta SD ni corromper el archivo subido {DUET}.'],
        ['av', 'info', 'Algunos laminadores pueden enviar archivos directamente al Duet. En la ACP se recomienda la subida manual por DWC dentro de la red institucional autorizada, sin exponer la impresora a internet {ACP}.'],
        ['guia', 'acceder-dwc']
      ]
    },
    {
      id: 'verificacion', t: 'Verificación del perfil antes del primer uso', aut: 'OPERADOR',
      b: [
        ['check', 'lam-verificacion-perfil', [
          'Perfil BIG-Meter **V4** (no V3 ni otros modelos).',
          'Diámetro de filamento 1,75 mm.',
          'Diámetro de boquilla de T0 y T1 igual al instalado.',
          'Tipo de G-code RepRap (salvo indicación de Modix para Cura 5.3).',
          'Límites de máquina en «Ignore» / sin aceleraciones impuestas.',
          'Z-hop (Lift Z) de 0,5–1 mm.',
          'En IDEX: torre de purga activada y objetos dentro de las franjas de colocación.',
          'Copia del perfil guardada con fecha y versión del laminador.'
        ]],
        ['guia', 'preparar-modelo']
      ]
    }
  ],
  fuentes: [
    { cat: 'Laminadores', t: 'V4 – Slicer setup', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-slicer-setup/', v: 'Gen4' },
    { cat: 'Modix', t: 'Downloads (perfiles, firmware y modelos)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/downloads/', v: 'Gen4 / consultado 03-12-2026' },
    { cat: 'IDEX', t: 'IDEX User Guides', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex-user-guides/', v: 'Gen4 IDEX' },
    { cat: 'IDEX', t: 'PETG + PLA As Support Material', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/petg-pla-support/', v: 'Gen4 IDEX' },
    { cat: 'IDEX', t: 'PETG + Water-Soluble Support', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/idex_petg_soluble/', v: 'Gen4 IDEX' },
    { cat: 'Laminadores', t: 'UltiMaker Cura', a: 'UltiMaker', u: 'https://ultimaker.com/software/ultimaker-cura' },
    { cat: 'Laminadores', t: 'PrusaSlicer', a: 'Prusa Research', u: 'https://www.prusa3d.com/prusaslicer/' },
    { cat: 'Laminadores', t: 'Base de conocimiento de PrusaSlicer', a: 'Prusa Research', u: 'https://help.prusa3d.com/category/prusaslicer_204' },
    { cat: 'Laminadores', t: 'OrcaSlicer', a: 'Proyecto OrcaSlicer', u: 'https://www.orcaslicer.com/' },
    { cat: 'Laminadores', t: 'Simplify3D', a: 'Simplify3D', u: 'https://www.simplify3d.com/' },
    { cat: 'Duet', t: 'Duet Web Control Manual (Jobs, Simulate)', a: 'Duet3D', u: 'https://docs.duet3d.com/en/User_manual/Reference/Duet_Web_Control_Manual' },
    { cat: 'Mecánica', t: 'Volcano Nozzle Information', a: 'E3D', u: 'https://e3d-online.zendesk.com/hc/en-us/articles/360016029317-Volcano-Nozzle-Information-' },
    { cat: 'Modix', t: 'Tech Specs – Generation 4 (copia archivada)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4, 03-10-2023' }
  ]
});
