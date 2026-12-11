/* Parte V (Mantenimiento) y Parte VI (Calidad y diagnóstico): capítulos 15 a 21 */
'use strict';
const E = require('./estructura');
const R = require('./refs');
const { O, OB, P_, H3seg, sec } = E;
const { P, H3, small, bullets, steps, dataTable, callout, pending, proc, KB, gal, ref, mod, cards } = E.L;
const MAN = (p) => `[Manual 2018, p. ${p}](${R.MANUAL})`;
const old64 = (i) => E.OLD['6.4'].blocks[i];
const enlace = (t, n, s) => callout('info', 'Procedimiento completo en otro capítulo', [`${t}: ver **${ref(s)}** (capítulo ${n}). Aquí solo se resume para el plan de mantenimiento.`]);

module.exports = () => [
  /* ====================================================== 15 */
  {
    n: 15, id: 'preventivo', icon: 'wrench', nivel: 'Intermedio', portada: 'um.aceite_xy',
    titulo: 'Mantenimiento preventivo',
    resumen: 'Procedimientos de limpieza, lubricación y revisión por componente, con la tabla de lubricantes.',
    secs: [
      sec('Exterior, interior, puertas y pantalla',
        P_('M14'), gal(['um.puertas_limpiar', 'um.pantalla_limpiar', 'um.interior_limpiar'])),
      sec('Placa de vidrio y abrazaderas',
        P_('M1'), gal(['um.vidrio_abrir', 'um.vidrio_retirar', 'um.vidrio_lavar', 'um.vidrio_secar'], { cols: 4 })),
      sec('Cabezal: toberas y cubierta de tobera',
        enlace('Limpieza exterior de las toberas (M2) y limpieza interior de los print cores (M3)', 10, '10.5'),
        P_('M9'),
        gal(['um.cubierta_1', 'um.cubierta_2', 'um.cubierta_3', 'um.cubierta_4', 'um.cubierta_5', 'um.cubierta_6', 'um.cubierta_7'], { cols: 4 })),
      sec('Ventiladores',
        P_('M8'), gal(['um.ventilador_frontal']),
        H3('Ventiladores del sistema y bisagras de las puertas (M17)'),
        H3seg('6.4', 'M17'), gal(['um.panel_trasero', 'um.bisagras'])),
      sec('Alimentadores',
        enlace('Limpieza del alimentador (M6) y engrase del engranaje (M7)', 8, '8.3'),
        bullets([
          '**Limpieza (M6):** cada 3 meses o 300–400 h (intervalo del laboratorio; el calendario oficial indica 6 meses o 700–800 h) y siempre después de que el alimentador muerda el filamento.',
          '**Engrase del engranaje (M7):** cada año o 1.500 h de impresión.',
          '**Tensión:** indicador en el centro (8.2).',
        ])),
      sec('Sistema Bowden',
        enlace('Limpieza, revisión y sustitución de los tubos (M5)', 9, '9.3'),
        bullets([
          '**Limpieza:** cada mes (manual de 2018) y tras cualquier episodio de filamento mordido.',
          '**Revisión:** al menos una vez al año; sustituir si están dañados (9.2 y 9.4).',
        ])),
      sec('Ejes X/Y',
        P_('M10'), P_('M12'),
        gal(['um.aceite_xy', 'um.holgura_ejes'])),
      sec('Eje Z y husillo',
        P(`El **husillo** (tornillo trapezoidal) sube y baja la placa; los dos **ejes Z** lisos la guían. Un husillo seco o sucio provoca caídas de la placa, movimiento Z impreciso y **líneas gruesas periódicas** en la pieza; también puede intervenir en el ER32 ([Maintenance schedule](${KB('1667410987947')}) · [ER32](${KB('1667338550360')})).`),
        dataTable(['Elemento', 'Lubricante', 'Frecuencia oficial', 'Síntomas si falta'], [
          ['Husillo Z', '**Grasa** (la de la caja de accesorios)', 'Cada 3 meses o 300–400 h: limpiar y volver a engrasar', 'Caídas de la placa, Z impreciso, líneas gruesas'],
          ['Ejes Z lisos', '**Aceite** (una gota)', 'Cada 6 meses o 700–800 h, si se notan secos', 'Z impreciso, líneas gruesas'],
        ], [1800, 2600, 2800, 2160], { title: 'Lubricación del eje Z', size: 16, firstColBold: true }),
        P_('M11'),
        gal(['um.husillo_grasa', 'um.aceite_z']),
        callout('warn', 'Precaución', ['No ponga grasa en los ejes lisos ni aceite en el husillo. Mantenga las manos fuera del recorrido de la placa mientras la mueve desde la pantalla.'])),
      sec('Correas y poleas',
        P_('M13'), gal(['um.correa_tornillos', 'um.correa_motor']),
        callout('info', 'Poleas', [`Si el cabezal salta pasos aunque las correas estén tensas, compruebe que todas las poleas de los ejes y de los motores X e Y están fijas (procedimiento M12 de ${ref('15.7')}; [Print cores not switching correctly](${KB('000002889')})).`])),
      O('7.2', { title: 'Sensores' }),
      sec('Sistema eléctrico (solo inspección visual)',
        callout('danger', 'Peligro', ['La impresora funciona con tensión de red. **Solo personal especializado** puede retirar la cubierta inferior. El operador se limita a la inspección visual con la impresora **apagada y desenchufada**.']),
        dataTable(['Elemento', 'Qué observar', 'Si hay un problema'], [
          ['Cable de alimentación y enchufe', 'Aislamiento sin cortes ni aplastamientos; enchufe sin marcas de calor.', 'No use la impresora; sustituya el cable por uno equivalente.'],
          ['Toma de pared', 'Toma con conexión a tierra, sin regletas encadenadas.', 'Avise a mantenimiento eléctrico de la instalación.'],
          ['Toma de alimentación e interruptor traseros', 'Sin holgura ni restos de filamento.', 'Retire los restos con el equipo desenchufado; si hay holgura, servicio técnico.'],
          ['Cable NFC del soporte de bobina', 'Conectado en la toma NFC, sujeto detrás de las abrazaderas de cable.', 'Vuelva a conectarlo; si la bobina no se detecta, capítulo 7.'],
          ['Cable Ethernet (si se usa)', 'Conector entero, sin tensiones.', 'Sustituya el cable.'],
          ['Cable del cabezal', 'Sin roces ni dobleces; sujetacables del tubo 2 repartidos.', 'Errores ER34/ER37: capítulo 20.'],
          ['Ventiladores del sistema (traseros)', 'Rejilla libre de polvo y filamento.', 'Limpieza anual (M17, 15.4).'],
        ], [2600, 3600, 3160], { title: 'Inspección eléctrica visual', size: 16, firstColBold: true }),
        small(`Fuente de las restricciones: ${MAN(8)} y [S series – Firmware recovery](${KB('1877434822572')}) (la electrónica inferior exige precauciones ESD; en la S5 R1 la fuente de alimentación interna está abierta).`)),
      sec('Tabla de lubricantes',
        P('Use solo los lubricantes suministrados por UltiMaker (o sus repuestos oficiales). La regla es sencilla: **aceite en lo que desliza, grasa en lo que rosca o engrana, nada en lo que agarra, transmite por fricción o mide**.'),
        dataTable(['Componente', 'Lubricante', 'Cantidad y frecuencia', 'Fuente'], [
          ['Ejes lisos X e Y (marco y ejes del cabezal)', '**Aceite**', 'Una gota pequeña; cada mes o cuando estén secos', `[Lubricate the S series axles](${KB('1667417632040')})`],
          ['Ejes lisos Z', '**Aceite**', 'Una gota si se notan secos; cada 6 meses', `[Lubricate the S series axles](${KB('1667417632040')})`],
          ['Bisagras de las puertas', '**Aceite**', 'Una gotita en el orificio superior de cada bisagra; cada año', MAN(62)],
          ['Husillo Z', '**Grasa**', 'Limpiar y aplicar una pequeña cantidad; cada 3 meses', `[Lubricate the lead screw](${KB('1667418049689')})`],
          ['Engranaje del alimentador', '**Grasa**', 'Limpiar y aplicar una pequeña cantidad; cada año', `[Lubricate the feeder gear](${KB('1667418060460')})`],
          ['Correas y poleas', '**Nada**', '—', 'Transmiten por fricción y dientes'],
          ['Rueda moleteada y cojinete del alimentador', '**Nada**', 'Deben quedar secos', `[Clean the S series feeders](${KB('1667418055377')})`],
          ['Placa de vidrio', '**Nada** (solo el adhesivo del material)', '—', `[Glue type](${KB('1667410987951')})`],
          ['Sensores (capacitivo, flujo, finales de carrera), contactos de print cores', '**Nada**', 'Contactos: solo alcohol isopropílico', MAN(65)],
          ['Tubos Bowden', '**Nada**', 'Limpieza en seco con esponja o papel', MAN(45)],
        ], [2900, 1700, 2900, 1860], { title: 'Qué lubricar y con qué', size: 15, firstColBold: true }),
        OB('6.3', (b) => false),
        callout('warn', 'Precaución', ['No use otros aceites ni grasas: pueden dañar el recubrimiento de los ejes. Nunca ponga grasa en los ejes lisos. Limpie el exceso de lubricante con un paño.'])),
      sec('Accesorios opcionales',
        P_('M15'),
        H3('Material Station (M16)'),
        H3seg('6.4', 'M16')),
    ],
  },

  /* ====================================================== 16 */
  {
    n: 16, id: 'calendario', icon: 'calendar', nivel: 'Todos', portada: 'um.husillo_grasa',
    titulo: 'Calendario de mantenimiento',
    resumen: 'Frecuencias oficiales y recomendaciones del laboratorio, con el calendario interactivo para registrar fechas y estados.',
    secs: [
      sec('Frecuencias oficiales y del laboratorio',
        P(`El calendario oficial de UltiMaker se basa en **1.500 horas de impresión al año**; con un uso más intenso se recomienda un mantenimiento más frecuente ([S series – Maintenance schedule](${KB('1667410987947')})). La tabla distingue las frecuencias **oficiales** de las **recomendaciones del laboratorio**. Los tiempos y la dificultad son estimaciones orientativas del laboratorio.`),
        mod('plan-mantenimiento', { print: true })),
      sec('Intervalo de limpieza de los alimentadores',
        H3seg('6.2', 'Intervalo de limpieza')),
      sec('Calendario interactivo',
        P('En el manual interactivo, el calendario muestra cada actividad con su última y su próxima fecha, el estado (**pendiente, completada, próxima o vencida**), el responsable, las notas y el historial. Permite filtrar por frecuencia, componente y estado.'),
        mod('calendario'),
        callout('info', 'Dónde se guardan los datos', [
          'El calendario y el registro se guardan en el **almacenamiento local del navegador** (localStorage) del ordenador donde se usan. **No se sincronizan** entre ordenadores ni entre navegadores.',
          'Para compartirlos o hacer una copia de seguridad, use **Exportar** (JSON o CSV) y, en el otro equipo, **Importar**. Borrar los datos del navegador elimina el historial.',
        ])),
      sec('Mantenimiento en UltiMaker Digital Factory',
        P(`La vista de impresora de **Digital Factory** incluye también el calendario de mantenimiento oficial: permite marcar tareas como hechas y avisa cuando vencen ([Maintenance schedule](${KB('1667410987947')})). Si el laboratorio lo usa, mantenga ambos registros coherentes o elija uno como principal.`)),
    ],
  },

  /* ====================================================== 17 */
  {
    n: 17, id: 'correctivo', icon: 'hand', nivel: 'Avanzado', portada: 'um.engranaje_2',
    titulo: 'Mantenimiento correctivo',
    resumen: 'Catálogo de averías con síntomas, causas, comprobaciones, procedimiento, prueba final y quién debe intervenir.',
    secs: [
      sec('Cómo usar este capítulo',
        P('Cada problema indica quién puede resolverlo:'),
        dataTable(['Nivel', 'Quién', 'Alcance'], [
          ['**Operador**', 'Personal formado en el uso de la impresora.', 'Limpiezas, cambios de material y print core, calibraciones guiadas, ajustes en Cura.'],
          ['**Técnico**', 'Personal técnico del laboratorio con formación específica.', 'Desmontaje de alimentadores para engrase, sustitución de tubos, cubiertas, ajuste de poleas y correas, recuperación de firmware (con precauciones ESD).'],
          ['**Servicio técnico**', 'Distribuidor o soporte de UltiMaker.', 'Electrónica, cubierta inferior, motores, cabezal interno, fuente de alimentación.'],
        ], [1800, 3200, 4360], { firstColBold: true }),
        P('Antes de empezar: bloquee la impresora para mantenimiento (capítulo 4), registre el síntoma y los códigos de error, y siga las comprobaciones en el orden indicado: de la más sencilla a la más compleja.')),
      sec('Catálogo de problemas',
        mod('correctivo', { print: true })),
      O('7.7', { title: 'Contactar con soporte' }),
    ],
  },

  /* ====================================================== 18 */
  {
    n: 18, id: 'calidad', icon: 'eye', nivel: 'Intermedio', portada: 'um.def_deformacion',
    titulo: 'Calidad de impresión',
    resumen: 'Biblioteca de defectos con síntomas, causas, soluciones y prevención; método para diagnosticar una pieza defectuosa.',
    secs: [
      sec('Método de diagnóstico',
        steps([
          'Identifique el defecto en la biblioteca (por aspecto y por la zona de la pieza donde aparece).',
          'Descarte primero lo sencillo: material húmedo, vidrio sucio, perfil de Cura incorrecto, print core equivocado.',
          'Compare con una pieza impresa con el **perfil oficial** del material y del print core.',
          'Cambie **una sola cosa** cada vez y vuelva a imprimir una pieza de prueba pequeña.',
          'Anote el defecto, la causa y la solución en el registro (capítulo 25).',
        ]),
        OB('7.4', (b) => b.t === 'fig'),
        gal(['um.def_infraextrusion', 'um.def_deformacion'])),
      sec('Biblioteca de defectos',
        P('En el manual interactivo, las tarjetas se filtran por categoría (adherencia, extrusión, superficie, dimensiones, soporte, doble extrusión) y por texto.'),
        mod('defectos', { print: true }),
        OB('7.4', (b) => b.t === 'pend')),
    ],
  },

  /* ====================================================== 19 */
  {
    n: 19, id: 'diagnostico', icon: 'pulse', nivel: 'Todos', portada: 'um.tarjeta_calibracion',
    titulo: 'Diagnóstico interactivo',
    resumen: 'Árboles de decisión para extrusión, alimentadores, nivelación, print cores, calidad, movimiento, sensores, temperatura, conectividad y doble extrusión.',
    secs: [
      sec('Cómo usar el asistente',
        P('El asistente hace preguntas de sí/no o de opción múltiple y lleva a una conclusión con la acción y el apartado del manual que la desarrolla. Funciona sin conexión y **no se conecta a la impresora**: las respuestas las da el operador observando el equipo.'),
        callout('info', 'En el PDF', ['Los árboles se reproducen como listas numeradas: siga la pregunta y vaya al paso indicado por su respuesta.'])),
      sec('Árboles de decisión',
        mod('diagnostico', { print: true })),
    ],
  },

  /* ====================================================== 20 */
  {
    n: 20, id: 'errores', icon: 'alert', nivel: 'Intermedio', portada: 'um.pantalla_limpiar',
    titulo: 'Códigos de error',
    resumen: 'Códigos oficiales ER de la S5: mensaje, causa, comprobaciones, solución, gravedad y cuándo acudir a soporte.',
    secs: [
      sec('Cómo leer un código de error',
        P(`Cuando la S5 detecta un fallo, la pantalla muestra un mensaje con un código **ERxx** y la dirección «ultimaker.com/ERxx», que lleva al artículo de soporte correspondiente (${MAN(64)}). Anote el código exacto, la hora y lo que estaba haciendo la impresora antes de reiniciar.`),
        bullets([
          'Los códigos **ER60–ER70** solo aparecen con **Material Station**.',
          'Si el error se repite, guarde los registros de la impresora en una memoria USB antes de contactar con soporte (capítulo 17).',
          'Este manual solo recoge **códigos oficiales** publicados por UltiMaker para la S5.',
        ])),
      sec('Lista de códigos',
        mod('errores', { print: true })),
      sec('ER32 en detalle: eje Z', H3seg('7.3', 'ER32')),
      sec('ER33 en detalle: ejes X/Y', H3seg('7.3', 'ER33')),
      sec('Errores de nivelación activa', H3seg('7.3', 'Errores de nivelación')),
      sec('Temperatura, comunicación con el cabezal y detección de material', H3seg('7.3', 'Temperatura')),
    ],
  },

  /* ====================================================== 21 */
  {
    n: 21, id: 'conectividad', icon: 'wifi', nivel: 'Intermedio', portada: 'um.ethernet',
    titulo: 'Conectividad y actualizaciones',
    resumen: 'USB, red y Digital Factory, cámara, versiones de Cura y firmware, actualización y recuperación del firmware.',
    secs: [
      O('5.11', { title: 'Enviar trabajos: USB, red y Digital Factory', after: gal(['um.ethernet', 'um.usb']) }),
      sec('Configuración de red avanzada',
        P(`Por defecto la impresora obtiene una dirección por **DHCP**. Desde la pantalla no se pueden configurar opciones avanzadas; para una **IP estática**, redes **WPA2 Enterprise / 802.1x** o para configurar varias impresoras, UltiMaker ofrece la **configuración de red por USB** con un archivo de texto llamado exactamente **ultimaker_network.config** (disponible en la serie S desde el firmware 6.1) ([Network configuration and static IP](${KB('1667412437653')})).`),
        steps([
          'Solicite a Tecnología de la Información los datos de red autorizados (SSID, IP, máscara, puerta de enlace, DNS o certificados).',
          'Descargue la plantilla del artículo oficial, complétela y guárdela como **ultimaker_network.config** en la raíz de una memoria USB (compruebe que no termina en .txt).',
          'Desconecte la impresora del Wi-Fi o de Ethernet.',
          'Inserte la memoria; en el menú de red elija **Setup network via USB** e importe. La configuración aparece en unos 30 segundos.',
          'Si la IP estática no se asigna, vuelva a activar la conexión manualmente.',
        ]),
        callout('warn', 'Precaución', ['No conecte la impresora a la red institucional sin la autorización de Tecnología de la Información. El archivo de configuración puede contener contraseñas: borre la memoria USB después de usarla.'])),
      sec('Cámara y supervisión remota',
        P(`La ficha técnica oficial incluye **cámara en directo** para supervisar la impresión desde el ordenador o una aplicación (${MAN(11)}). Con la impresora en red, la imagen se consulta desde Cura (pestaña **Supervisar**) o desde Digital Factory.`),
        callout('info', 'Pendiente de verificar', ['Compruebe en el equipo del laboratorio desde dónde se ve la cámara con la versión de firmware y de Cura instaladas, y anótelo en la ficha del equipo.'])),
      O('5.13', { title: 'Versiones de Cura y del firmware' }),
      sec('Versiones de firmware vigentes',
        dataTable(['Revisión', 'Canal Latest', 'Canal Stable', 'Observaciones'], [
          ['S5 R1 (2018 – principios de 2020)', '9.0.3 (29-07-2025)', '9.0.2 (20-02-2025)', 'Fin de vida: no recibirá más actualizaciones.'],
          ['S5 R2 (desde marzo de 2020)', '9.0.5 (09-07-2026)', '9.0.3 (29-07-2025)', '—'],
        ], [2700, 2100, 2100, 2460], { title: 'Firmware publicado para la S5 (consulta: 3 de diciembre de 2026)', size: 16, firstColBold: true }),
        bullets([
          `Por USB, el archivo de firmware tiene extensión **.swu** y va en la raíz de la memoria; se instala en **Preferencias → Mantenimiento → Actualizar firmware** ([Update the firmware](${KB('1667337928766')})).`,
          'Desde firmware muy antiguo (5.1.x o anterior) hay que instalar antes una versión intermedia (5.1.94), según el artículo oficial.',
          '**Nunca** retire la memoria USB, apague la impresora ni corte la red durante la actualización.',
        ]),
        small('Las versiones cambian con el tiempo: compruebe siempre el artículo oficial antes de actualizar.')),
      sec('Recuperación del firmware',
        P(`Si la impresora no arranca (pantalla detenida en el logotipo), primero **reinicie**: apague, desconecte el cable al menos **10 segundos** y vuelva a encender. Si sigue bloqueada, UltiMaker describe una **recuperación completa** con una tarjeta micro SD y una imagen de recuperación ([S series – Firmware recovery](${KB('1877434822572')})).`),
        callout('danger', 'Peligro: tarea del técnico o del servicio técnico', [
          'La recuperación exige **tumbar la impresora y abrir la cubierta inferior** para acceder a la electrónica, con precauciones **ESD** (pulsera antiestática).',
          'En la **S5 R1** la fuente de alimentación interna está abierta: UltiMaker pide **contactar con soporte antes** para conocer las precauciones adicionales.',
          'Compruebe la normativa local: en algunos países solo personal certificado puede retirar la cubierta inferior.',
        ]),
        bullets([
          'Material necesario según el artículo: destornillador hexagonal de 2 mm, equipo ESD, tarjeta micro SD de 1–32 GB (se borra), ordenador con lector y la imagen de recuperación de la serie S estándar (S3, S5, S7).',
          'Después de una recuperación, calibre el interruptor de elevación (capítulo 11).',
        ])),
      sec('Lo que no debe hacerse',
        callout('warn', 'Precaución', [
          'No instale firmware modificado ni de otros modelos: los archivos de la R1 y la R2 no son intercambiables y las imágenes de recuperación de la S6/S8 no sirven para la S5.',
          'No use guías de firmware o placas de otras marcas o modelos: no aplican a la S5.',
        ])),
    ],
  },
];
