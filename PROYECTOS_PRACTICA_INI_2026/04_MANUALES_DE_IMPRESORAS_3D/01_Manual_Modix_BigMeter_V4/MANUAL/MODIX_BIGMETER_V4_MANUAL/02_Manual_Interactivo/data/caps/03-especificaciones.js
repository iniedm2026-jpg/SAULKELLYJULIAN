/* Capítulo 3 · Especificaciones y componentes.
   Fuente principal: Tech Specs Generation 4 (modix3d.com/tech-specs, copia archivada del 03-10-2023).
   Complementos: guías V4 de ensamblaje (cableado, cama, sensores), Bed Heater Configuration (V4), Downloads,
   Begin Firmware update process, Duet 2 WiFi Hardware Overview y PanelDue (docs.duet3d.com).
   Se separa «fábrica» (documentación Modix) de «equipo instalado en la ACP» ({VERIFICAR}). */
MDX.cap({
  id: 'especificaciones',
  n: 3,
  t: 'Especificaciones y componentes',
  icon: 'sliders',
  resumen: 'Especificaciones de fábrica de la BIG-Meter Generación 4 (volumen, movimiento, cabezal Griffin, electrónica Duet 2 WiFi + Duex 5, cama, alimentación, sensores y software), comparadas con los datos que deben verificarse en el equipo de la ACP, y discrepancias encontradas en la documentación.',
  aut: 'OPERADOR',
  portada: 'W:Printer-BIG-Meter-V4.jpg',
  secs: [
    {
      id: 'resumen', t: 'Resumen de especificaciones de fábrica', aut: 'OPERADOR', b: [
        ['p', 'Valores publicados por Modix para la **BIG-Meter de Generación 4** en su página de especificaciones técnicas (copia archivada del 3 de octubre de 2023). {MODIX}'],
        ['tabla', ['Característica', 'Valor de fábrica (BIG-Meter Gen4)'], [
          ['Tecnología', 'FFF (Fused Filament Fabrication)'],
          ['Volumen de impresión (X × Y × Z)', '**1010 × 1010 × 1010 mm** (≈ 39,7 × 39,7 × 39,7 in) en configuración de un cabezal'],
          ['Dimensiones de la máquina (An × Fo × Al)', '1739 × 1424 × 1808 mm (≈ 68,4 × 56 × 71,1 in)'],
          ['Peso de envío', '200 kg (≈ 440 lb)'],
          ['Entrega', 'Kit para autoensamblaje con guía en línea, videos y modelos 3D'],
          ['Cerramiento', 'Incluido: paneles compuestos de aluminio negros de 3 mm'],
          ['Chasis', 'Perfiles de aluminio con ranura en T de 40 × 40 mm; escuadras de aluminio cortadas por láser con pintura en polvo'],
          ['Guías del eje Z', 'Guías HIWIN incluidas'],
          ['Placa de expansión Duex', 'Incluida'],
          ['Pantalla abatible y botón de emergencia', 'Incluidos'],
          ['Ruedas', 'Incluidas'],
          ['IDEX', 'Opcional'],
          ['Filamento', '1,75 mm, de cualquier fabricante («open filament»)'],
        ], 'Especificaciones generales'],
        ['ilus', 'a-dimensiones', 'Volumen de impresión de fábrica frente al tamaño exterior de la máquina. {ILUS}'],
        ['p', 'El explorador interactivo permite ubicar cada componente sobre imágenes del equipo:'],
        ['mod', 'componentes'],
      ]
    },
    {
      id: 'fabrica-acp', t: 'Fábrica frente a equipo instalado en la ACP', aut: 'OPERADOR', b: [
        ['p', 'Una impresora Modix es modular y puede haberse actualizado desde su compra. Los datos de la columna derecha deben comprobarse físicamente y registrarse en [Datos por verificar](#/verificar).'],
        ['tabla', ['Dato', 'Fábrica (Modix)', 'Equipo de la ACP'], [
          ['Configuración de cabezales', 'Un cabezal; IDEX opcional', 'IDEX: T0 adelante (primario), T1 atrás (secundario)'],
          ['Número de serie y lote', 'Calcomanía en el lateral de la caja electrónica (formato LOTE-MODELO-NÚMERO)', '{VERIFICAR}'],
          ['Versión de RepRapFirmware', 'Soportada por Modix: 3.5.3', '{VERIFICAR} con `M115`'],
          ['Versión de configuración (config.g)', 'Indicada en la cabecera de config.g', '{VERIFICAR}'],
          ['Firmware de la PanelDue 7i', 'Actualización publicada por Modix en Descargas', '{VERIFICAR} en Setup'],
          ['Boquillas instaladas (T0 / T1)', 'Latón, compatibles con boquillas E3D Volcano; las velocidades y perfiles de referencia usan 0,4 mm', '{VERIFICAR} diámetro y material'],
          ['Superficie de impresión', 'PEI adherida a placas de aluminio; cama magnética opcional', '{VERIFICAR}'],
          ['Calentador de la cama', 'Ver discrepancia en [Cama](#/cap/especificaciones/cama)', '{VERIFICAR} número de zonas e interruptores'],
          ['PDU', 'Incluida en la BIG-Meter', '{VERIFICAR} modelo y tipo de enchufe'],
          ['Herramienta de calibración IDEX', 'Accesorio', '{VERIFICAR}'],
          ['Filtro de aire MAAF', 'Opcional', '{VERIFICAR}'],
          ['Laminador utilizado', 'Perfiles oficiales para Cura, PrusaSlicer, Simplify3D y Orca', '{VERIFICAR}'],
        ], 'Datos por confirmar'],
        ['pendiente', 'Calcomanía de número de serie y lote en el lateral de la caja electrónica del equipo de la ACP.'],
        ['pendiente', 'Respuesta de `M115` en la consola (versión de firmware instalada).'],
      ]
    },
    {
      id: 'volumen-idex', t: 'Volumen de impresión en los modos IDEX', aut: 'OPERADOR', b: [
        ['p', 'El volumen de 1010 × 1010 × 1010 mm es el valor general publicado para la BIG-Meter. En una configuración IDEX, el cabezal que no imprime debe estacionarse fuera del área de impresión, y en los modos de copia o espejo cada cabezal trabaja solo en una parte de la cama.'],
        ['av', 'precaucion', 'Las fuentes de Modix consultadas **no publican** el volumen útil de la BIG-Meter V4 para cada modo IDEX (dos materiales, copia, espejo). No se debe asumir el volumen completo en esos modos. {VERIFICAR} Los límites reales deben tomarse de la configuración (`config.g` y macros IDEX) o consultarse a Modix.', 'Dato no documentado'],
        ['p', 'Los modos de impresión y sus restricciones se explican en [Modos de impresión IDEX](#/cap/modos-idex).'],
        ['fig', 'W:Modix_IDEX.jpg', 'Sistema IDEX de Modix: dos cabezales independientes en el mismo pórtico (imagen del sitio de Modix).'],
      ]
    },
    {
      id: 'movimiento', t: 'Sistema de movimiento', aut: 'OPERADOR', b: [
        ['tabla', ['Elemento', 'Especificación de fábrica'], [
          ['Guías lineales', 'HIWIN MGW9H'],
          ['Eje Z', 'Cuatro husillos de bolas de 12 mm de diámetro y 4 mm de paso, uno por esquina'],
          ['Correas', 'Gates GT2 de 9 mm de ancho, reforzadas con fibra de vidrio'],
          ['Motores X y Z', 'NEMA-23'],
          ['Motores Y (cabezales)', 'NEMA-17'],
          ['Precisión mecánica de posición', 'X: 10 µm; Y: 10 µm; Z: 0,5 µm'],
          ['Velocidad (boquilla de 0,4 mm)', 'Hasta 100 mm/s calidad normal; hasta 250 mm/s borrador o relleno no funcional; hasta 350 mm/s desplazamiento'],
        ], 'Movimiento (Tech Specs Gen4)'],
        ['p', 'En la BIG-Meter IDEX hay **diez motores**, identificados por la etiqueta de su cable en la caja electrónica: {MODIX}'],
        ['tabla', ['Etiqueta', 'Motor'], [
          ['X-F-M / X-B-M', 'Motores delantero y trasero del eje X (mueven la viga)'],
          ['Y-M', 'Motor inferior del eje Y: cabezal primario (T0)'],
          ['Y-1-M', 'Motor superior del eje Y: cabezal secundario (T1), solo con IDEX'],
          ['Z-F-L / Z-F-R / Z-B-L / Z-B-R', 'Motores Z delantero izquierdo, delantero derecho, trasero izquierdo y trasero derecho'],
          ['E0 / E1', 'Extrusores del cabezal primario y del secundario'],
        ], 'Motores y etiquetas'],
        ['figs', [
          ['E436', 'Vista general del sistema de movimiento de la BIG-Meter V4 (modelo de la guía de ensamblaje).'],
          ['E425', 'Guía lineal HIWIN.'],
          ['E397', 'Husillo de bolas del eje Z.'],
        ]],
        ['p', 'Más detalle en [Guías lineales](#/cap/mant-guias), [Husillos de bolas](#/cap/mant-husillos) y [Correas y poleas](#/cap/mant-correas).'],
      ]
    },
    {
      id: 'cabezal', t: 'Cabezal de impresión Griffin', aut: 'OPERADOR', b: [
        ['p', 'El cabezal Griffin es el de serie en la Generación 4. Combina un extrusor fabricado por Bondtech (basado en el modelo BMG) con un hotend diseñado por Modix. {MODIX}'],
        ['dl', [
          ['Extrusor', 'Doble engranaje de arrastre (dual drive) que sujeta el filamento por ambos lados.'],
          ['Bloque calefactor', 'Cobre niquelado, para mejor transferencia de calor y mayores temperaturas; montado rígidamente por tres caras.'],
          ['Heatbreak', 'Bimetálico de Slice Engineering, con eje en forma de D que facilita el cambio del conjunto completo.'],
          ['Sensor de temperatura', 'PT-1000.'],
          ['Temperatura', 'Componentes clasificados para 500 °C; verificado hasta 340 °C. Por encima de 300 °C, cambiar la boquilla de latón por una de alta temperatura.'],
          ['Boquillas', 'Compatibles con la gama de boquillas E3D Volcano.'],
          ['Z offset automático', 'Un sensor dedicado permite que el BLTouch y la boquilla toquen la superficie de forma consecutiva para guardar la distancia entre ambos.'],
          ['Super Volcano', 'Accesorio opcional de alto caudal con calentador de 80 W y soporte CNC. {OPC}'],
        ]],
        ['figs', [
          ['E257', 'Cabezal Griffin primario de la V4 (guía de ensamblaje).'],
          ['E259', 'Conjunto de los dos cabezales Griffin en configuración IDEX.'],
          ['E207', 'Sensor BLTouch.'],
        ]],
        ['guia', 'cambiar-boquilla'],
        ['p', 'Mantenimiento: [Extrusores](#/cap/mant-extrusores) y [Hotends y boquillas](#/cap/mant-hotends).'],
      ]
    },
    {
      id: 'electronica', t: 'Electrónica y controlador', aut: 'OPERADOR', b: [
        ['tabla', ['Elemento', 'Especificación'], [
          ['Controlador', 'Duet 2 WiFi (fabricado en el Reino Unido), procesador de 32 bits {MODIX}'],
          ['Red', 'Módulo WiFi dedicado con antena externa; solo redes de **2,4 GHz** con cifrado WPA2 {DUET}'],
          ['Controladores de motor', 'TMC2660 silenciosos, hasta 256 micropasos; 2,8 A por controlador, limitados por software a 2,4 A {MODIX}'],
          ['Expansión', 'Duex 5: hasta 5 controladores de motor adicionales (un controlador dedicado por motor en X y Z) {MODIX}'],
          ['Almacenamiento', 'Tarjeta microSD de alta velocidad en la Duet {MODIX}'],
          ['Pantalla', 'Duet3D PanelDue 7i: táctil de 7 pulgadas, 800 × 480 píxeles, conectada con el cable de 4 hilos (el cable de 10 hilos no se usa en la BIG-Meter) {DUET} {MODIX}'],
          ['Fuente para la electrónica', 'Meanwell de 24 V y 280 W, con protección contra cortocircuito, sobrecarga, sobretensión y sobretemperatura {MODIX}'],
        ], 'Electrónica (Tech Specs Gen4)'],
        ['h', 'Fusibles de la Duet 2 WiFi'],
        ['tabla', ['Color', 'Valor', 'Protege', 'Uso en Modix'], [
          ['Verde', '1 A (Modix indica 1 o 3 A)', 'Salidas de ventiladores (ventilador de capa, disipadores, tira LED)', 'En uso'],
          ['Rojo', '7,5 A', 'Calentadores de los hotends y motores', 'En uso'],
          ['Azul', '15 A', 'Salida de la cama de la Duet', 'No se usa por defecto: la cama es de CA'],
        ], 'Fusibles (Duet3D y Modix)'],
        ['av', 'peligro', 'La revisión y el cambio de fusibles se hacen **solo con el equipo desconectado** y los realiza el técnico autorizado. {TEC}'],
        ['figs', [
          ['E103', 'LED amarillo, rojo y azul de la Duet al encender (imagen de Modix).'],
          ['E39', 'Ubicación de los fusibles en la Duet 2 WiFi (imagen de Modix).'],
          ['E54', 'Esquema de cableado de la caja electrónica V4.'],
        ]],
        ['pendiente', 'Interior de la caja electrónica del equipo de la ACP (fotografía tomada por el técnico con el equipo desconectado).'],
      ]
    },
    {
      id: 'cama', t: 'Cama de impresión y calentador', aut: 'OPERADOR', b: [
        ['tabla', ['Elemento', 'Especificación'], [
          ['Placa', 'Aluminio fundido y fresado Alcoa Mic6 de 6,35 mm, fabricado en EE. UU. {MODIX}'],
          ['Superficie', 'Lámina PEI con adhesivo 3M de alta temperatura {MODIX}'],
          ['Calentador', 'Silicona de corriente alterna, con controlador PID Autonics independiente de la Duet {MODIX}'],
          ['Ajuste recomendado', 'Fijar en el controlador 5 °C más que la temperatura deseada (el sensor está bajo la placa gruesa); con cama magnética, 3–5 °C adicionales {MODIX}'],
          ['Cama magnética', 'Opcional: lámina magnética adherida y placa de acero flexible con PEI liso y texturizado {OPC}'],
        ], 'Cama'],
        ['h', 'Datos discrepantes'],
        ['tabla', ['Dato', 'Especificaciones Gen4 (general)', 'Guía de configuración del calentador', 'Equipo de la ACP'], [
          ['Potencia y zonas', '1370 W (1200 W en 110 V), **dos zonas**: interior de 200 × 200 mm y exterior', '«La BIG-METER tiene un calentador de 1000 W de **una sola zona** (3 en total)»', '{VERIFICAR}'],
          ['Temperatura máxima', '**110 °C** con cerramiento', 'No superar **120 °C**; ajustar el límite H-SU del controlador a 120', '{VERIFICAR}'],
          ['Alimentación', 'Fuente de CA dedicada de 15 A', 'Entrada de CA dedicada de 15 A o más', '{VERIFICAR}'],
        ], 'Cama: discrepancias en la documentación de Modix'],
        ['av', 'info', 'La guía de la PDU muestra en la BIG-Meter tres cables «Bed Heater 1, 2 y 3», lo que concuerda con tres calentadores de 1000 W. Mientras no se verifique, el manual usa como límite operativo el valor más conservador: **110 °C**. {ACP}', 'Criterio adoptado'],
        ['figs', [
          ['E159', 'Controlador de temperatura Autonics TCN4S con los interruptores de las zonas (imagen de Modix de un calentador de dos zonas).'],
          ['E160', 'Zonas central y exterior de un calentador de dos zonas (no corresponde necesariamente a la BIG-Meter).'],
          ['E313', 'Calentador de cama de la BIG-Meter (guía de ensamblaje).'],
        ]],
        ['pendiente', 'Controlador(es) Autonics e interruptores de la cama del equipo de la ACP, con la temperatura mostrada.'],
        ['p', 'Uso y mantenimiento de la superficie en [Superficie de impresión y cama caliente](#/cap/cama).'],
      ]
    },
    {
      id: 'alimentacion', t: 'Alimentación eléctrica', aut: 'TECNICO', b: [
        ['tabla', ['Dato', 'Valor de fábrica'], [
          ['Tensión', 'Admite 110 V y 230 V {MODIX}'],
          ['Conexión de la BIG-Meter', '208–240 V, 32 A {MODIX}'],
          ['Enchufe de la PDU', 'NEMA L6-30P, 30 A (Norteamérica); IEC 309 32 A azul 2P+T (UE/AU/RU) {MODIX}'],
          ['PDU', 'Tripp Lite (PDUH30HV en Norteamérica; PDUH32HV en UE/AU/RU) {MODIX}'],
          ['Cables de alimentación', 'Cinco en la BIG-Meter: fuente de alimentación, puesta a tierra y calentadores de cama 1, 2 y 3 {MODIX}'],
          ['Consumo en vacío de la fuente', 'Menos de 0,5 W {MODIX}'],
          ['SAI (UPS) opcional', 'Para la fuente de la electrónica: tipo básico para computadoras de 390 W {MODIX}'],
        ], 'Alimentación (Tech Specs Gen4 y Power Supply V4)'],
        ['av', 'advertencia', 'Panamá utiliza normas eléctricas de tipo norteamericano, pero el tipo de toma, la tensión y el circuito asignados a la impresora en la ACP deben confirmarse con el área eléctrica antes de cualquier reubicación. {VERIFICAR}'],
        ['p', 'Conexión y encendido en [Encendido y apagado](#/cap/encendido).'],
      ]
    },
    {
      id: 'sensores', t: 'Sensores', aut: 'OPERADOR', b: [
        ['tabla', ['Sensor', 'Función', 'Conexión (caja electrónica)'], [
          ['BLTouch (uno por cabezal)', 'Mide la altura de la cama para inclinación, compensación y Z offset.', 'LVL + SRV'],
          ['Detector de atascos (clog detector)', 'Codificador sensible que detecta atascos, nudos en la bobina, fin de filamento y subextrusión; pausa la impresión.', 'CLOG primario / CLOG secundario (IDEX)'],
          ['Detector de choque (crash detector)', 'Sensor inductivo que detiene la máquina si el cabezal choca con la cama.', 'CD (puerto Z-stop) y CD_24V'],
          ['Herramienta de Z offset automático («puck»)', 'Superficie de contacto para medir la diferencia entre BLTouch y boquilla (ZC0 y ZC1).', 'Endstop E2 de la Duex'],
          ['Finales de carrera X', 'Referencia de la viga, delante y detrás.', 'X-F-S / X-B-S'],
          ['Finales de carrera Y', 'Referencia de cada cabezal; ópticos en el kit IDEX.', 'Y-S / Y-1-S'],
        ], 'Sensores de la BIG-Meter V4 IDEX'],
        ['av', 'info', 'El detector de atascos y el detector de choque son sensores diferentes: el primero vigila el filamento y **pausa**; el segundo vigila un choque físico y provoca un **paro de emergencia**.', 'No confundir'],
        ['figs', [
          ['E5', 'Vista general de los sensores en la BIG-Meter V4 (guía de ensamblaje).'],
          ['E3', 'Detector de atascos (imagen de la guía; modelo BIG-60 V4).'],
          ['E4', 'Detector de choque (imagen de la guía; modelo BIG-60 V4).'],
          ['E1', 'Herramienta de Z offset automático.'],
        ]],
        ['diag', 'sensor-filamento'],
        ['diag', 'bltouch-falla'],
        ['p', 'Mantenimiento en [Sensores](#/cap/mant-sensores).'],
      ]
    },
    {
      id: 'software', t: 'Firmware y software', aut: 'OPERADOR', b: [
        ['dl', [
          ['Firmware', 'RepRapFirmware (código abierto) en la Duet 2 WiFi. {MODIX}'],
          ['Versión soportada', '**3.5.3**. Modix recomienda expresamente **no actualizar a 3.6.x**, porque sus nuevas funciones pueden causar problemas con los archivos de configuración actuales. {MODIX}'],
          ['Pantalla', 'Firmware de la PanelDue 7i publicado por Modix en Descargas. {MODIX}'],
          ['Complemento de DWC', '«Endstop Monitor 3.5», publicado por Modix. {MODIX}'],
          ['Laminadores con guía oficial', 'Cura, PrusaSlicer, Simplify3D y Orca; perfiles de la BIG-Meter en Descargas. {MODIX}'],
        ]],
        ['av', 'advertencia', 'Duet3D indica que RepRapFirmware 3.7 deja de admitir las placas Duet 2. No actualizar el firmware fuera del procedimiento de Modix. Ver [Firmware y actualizaciones](#/cap/firmware). {TEC}'],
        ['cmd', 'M115', 'Consultar la versión de firmware instalada.'],
      ]
    },
    {
      id: 'discrepancias', t: 'Discrepancias y datos por verificar', aut: 'OPERADOR', b: [
        ['tabla', ['Tema', 'Discrepancia o vacío', 'Criterio del manual'], [
          ['Temperatura máxima de la cama', '110 °C (especificaciones) frente a 120 °C (configuración del calentador).', 'Usar 110 °C hasta verificar. {VERIFICAR}'],
          ['Calentador de la cama', '1370 W de dos zonas (general) frente a 3 × 1000 W de una zona (nota del Meter).', 'Verificar número de controladores, interruptores y cables. {VERIFICAR}'],
          ['Volumen en modos IDEX', 'No publicado para la BIG-Meter V4.', 'No asumir el volumen completo. {VERIFICAR}'],
          ['Efecto del paro de emergencia sobre la cama de CA', 'No documentado.', 'Considerar que la cama puede seguir caliente. {VERIFICAR}'],
          ['Versión de la guía de puesta en marcha', 'La guía cita RRF 3.4.5 «Config A»; Descargas indica 3.5.3 como versión soportada.', 'Usar 3.5.3 y los archivos de configuración correspondientes. {VERIFICAR}'],
          ['Página actual de la BIG-Meter en modix3d.com', 'Describe la generación siguiente (otra electrónica y otra pantalla).', 'No usar como fuente para este equipo.'],
        ], 'Discrepancias registradas'],
        ['p', 'Todas se incluyen en [Datos por verificar](#/verificar) con el procedimiento para comprobarlas.'],
      ]
    },
    {
      id: 'accesorios', t: 'Accesorios y opciones de Modix', aut: 'OPERADOR', b: [
        ['p', 'Accesorios ofrecidos por Modix para la Generación 4. Su presencia en el equipo de la ACP debe verificarse. {OPC}'],
        ['figs', [
          ['W:idex_calibration_tool.jpg', 'Herramienta de calibración IDEX.'],
          ['W:magnetic-bed.jpg', 'Cama magnética removible.'],
          ['W:Modix_Air_Filter.jpg', 'Filtro de aire activo (MAAF).'],
          ['W:spool-shelf.jpg', 'Estante para bobinas.'],
          ['W:filament-dryer.jpg', 'Secador de filamento.'],
          ['W:hardened-nozzles.jpg', 'Boquillas endurecidas para filamentos abrasivos.'],
        ]],
        ['tabla', ['Accesorio', 'Para qué sirve'], [
          ['Herramienta de calibración IDEX', 'Calibración automática de los desplazamientos entre T0 y T1. Ver [Sistema IDEX](#/cap/idex).'],
          ['Cama magnética', 'Retirar piezas doblando la placa de acero; cara lisa y cara texturizada.'],
          ['Filtro de aire MAAF', 'Filtra partículas y gases del cerramiento.'],
          ['Estante de bobinas de 8 kg', 'Montaje de bobinas grandes.'],
          ['Super Volcano', 'Mayor caudal para piezas voluminosas.'],
          ['Kits de mantenimiento básico y avanzado', 'Repuestos de consumo. Ver [Herramientas y repuestos](#/cap/herramientas).'],
        ], 'Accesorios'],
      ]
    },
  ],
  fuentes: [
    { cat: 'Modix', t: 'Tech Specs Generation 4 (copia archivada del 03-10-2023)', a: 'Modix Modular Technologies', u: 'https://web.archive.org/web/20231003171231/https://www.modix3d.com/tech-specs/', v: 'Gen4' },
    { cat: 'Modix', t: 'Bed Heater Configuration (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/bed-heater-configuration-v4/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Electronic Box wiring IDEX', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/electronic-box-wiring-idex/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Power Supply & Cable Management (V4)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/power-supply-v4/', v: 'Gen4' },
    { cat: 'Ensamblaje', t: 'Sensors (V4 Meter)', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/sensors-v4-meter/', v: 'Gen4' },
    { cat: 'Modix', t: 'Downloads', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/downloads/', v: 'Gen4' },
    { cat: 'Modix', t: 'Begin Firmware update process', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/begin-firmware-update-process/', v: 'RRF 3.5.3' },
    { cat: 'Laminadores', t: 'V4 Slicer setup', a: 'Modix Modular Technologies', u: 'https://www.support.modix3d.com/v4-slicer-setup/', v: 'Gen4' },
    { cat: 'Duet', t: 'Duet 2 WiFi/Ethernet Hardware Overview', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Duet_2_family/Duet_2_WiFi_Ethernet_Hardware_Overview', v: 'Duet 2' },
    { cat: 'Duet', t: 'Duet3D PanelDue', a: 'Duet3D', u: 'https://docs.duet3d.com/Duet3D_hardware/Accessories/PanelDue', v: 'PanelDue 7i' },
  ],
});
