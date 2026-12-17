# Inventario de recursos

Manual Formlabs Form 3+ · versión 1.0 · Autoridad del Canal de Panamá · División de Ingeniería

## Contenido

- Capítulos: 41
- Imágenes oficiales registradas: 432 · fotografías pendientes del laboratorio: 83
- Vídeos: 43 · referencias: 358

## Datos estructurados (02_Prototipo_Navegable/data)

| Archivo | Contenido | Elementos |
|---|---|---|
| `materials.json` | Materiales compatibles | 25 |
| `postprocessing.json` | Lavado, secado y curado por material | 60 |
| `resin_tanks.json` | Versiones y vida útil de tanques | 3 |
| `errors.json` | Códigos de error y mensajes | 59 |
| `defects.json` | Biblioteca de defectos | 38 |
| `diagnostics.json` | Árboles de diagnóstico | 16 |
| `maintenance.json` | Programa de mantenimiento | 67 |
| `accessories.json` | Catálogo de accesorios | 72 |
| `kit.json` | Kit del laboratorio | 49 |
| `components.json` | Mapa de componentes | 27 |
| `videos.json` | Biblioteca de vídeos | 43 |
| `glossary.json` | Glosario | 160 |
| `references.json` | Referencias | 358 |
| `photos.json` | Registro de imágenes | 515 |
| `chapters.json` | Capítulos (contenido HTML) | 41 |

Los mismos datos se incluyen en `data/datos.js` para abrir el manual con doble clic (sin servidor).
Se generan desde `_herramientas/fuente/` con `compilar.py`: no edite `data/` a mano.

## Imágenes oficiales por carpeta (03_Recursos_Visuales)

### Accesorios (43)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `cat-build-platform-2-esquema` | Esquema de la Build Platform 2 con sus componentes rotulados: superficie de impresión, varilla de alineación, palanca de liberación y cuerpo con canal de alineación. | Generación Form 3 (Build Platform 2) |  | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `cat-build-platform-form3` | Plataforma de impresión de la Form 3, negra, con asa. | Generación Form 3 |  | https://formlabs.com/products/form-3-build-platform/ |
| `cat-build-platform-handle` | Asa de repuesto de la plataforma de impresión. | Form 2 y generación Form 3 |  | https://formlabs.com/products/form-2-3-3-plus-build-platform-handle/ |
| `cat-cartridge-dispense-arm` | Brazo dispensador del cartucho (repuesto). | Generación Form 3 y Form 3L |  | https://formlabs.com/products/form-3-3l-cartridge-dispense-arm/ |
| `cat-cartridge-spring-fingers` | Kit de dedos de resorte del cartucho: placa con contactos en su soporte, llaves hexagonales y tornillos. | Generación Form 3 y Form 3L |  | https://formlabs.com/products/form-3-3l-cartridge-spring-fingers-replacement-kit/ |
| `cat-dispense-arm-spring` | Resorte del brazo dispensador del cartucho (repuesto). | Generación Form 3 y Form 3L |  | https://formlabs.com/products/form-3-3l-dispense-arm-spring/ |
| `cat-display-assembly` | Conjunto de la pantalla táctil frontal (repuesto). | Generación Form 3 |  | https://formlabs.com/products/form-3-display-assembly/ |
| `cat-fc2-led-modules` | Módulos LED de repuesto de la Form Cure. | Form Cure (2.ª gen.) |  | https://formlabs.com/products/form-cure-v2-replacement-led-modules/ |
| `cat-fc2-turntable` | Plato giratorio de vidrio de la Form Cure. | Form Cure (2.ª gen.) | 22 | https://formlabs.com/products/form-cure-v2-glass-turntable/ |
| `cat-finish-kit-form3` | Ilustración del Finish Kit de la generación Form 3 con sus componentes numerados. | Generación Form 3 |  | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `cat-finish-kit-form3-b` | Finish Kit de la generación Form 3: estación de enjuague con dos cubetas, soporte para la plataforma y herramientas de acabado. | Generación Form 3 |  | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `cat-finishing-tools` | Caja de Finishing Tools de Formlabs con herramientas de acabado (herramientas rotativas, alicates, alfombrilla, paño y pulverizador). | Genérico (Form 2, generación Form 3 y Form 4) |  | https://formlabs.com/products/finishing-tools/ |
| `cat-form-auto` | Form Auto en vista lateral: brazo de extracción a la izquierda y cubeta con cesta a la derecha. | Form Auto (versión no identificable en la imagen) |  |  |
| `cat-form-cure-1gen-esquema` | Diagrama de componentes de la Form Cure, con referencias 1–7. | Form Cure (1.ª gen.) |  | https://formlabs.com/support/Form-Cure-Overview-and-Set-Up/ |
| `cat-form-cure-2gen` | Form Cure en funcionamiento, vista frontal con la luz violeta encendida y la pantalla en cuenta atrás. | Form Cure (2.ª gen.) |  | https://formlabs.com/products/form-cure/ |
| `cat-form-cure-l-2gen` | Form Cure L en funcionamiento, vista frontal; la pantalla muestra un ciclo de Grey V5. | Form Cure L (2.ª gen.) |  | https://formlabs.com/products/form-cure-l-v2/ |
| `cat-form-studio-wash-cure` | Form Studio Wash+Cure, vista de producto. | Form Studio Wash+Cure |  | https://formlabs.com/products/form-studio-wash-cure/ |
| `cat-form-wash-1gen-esquema` | Diagrama de componentes de la Form Wash, con referencias 1–11. | Form Wash (1.ª gen.) |  | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `cat-form-wash-1gen-herramientas` | Herramientas incluidas con la Form Wash, numeradas 1–6: alicates de corte, herramienta para retirar piezas, hidrómetro, espátula, pinzas y bomba de sifón. | Form Wash (1.ª gen.) |  | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `cat-form-wash-2gen` | Form Wash, vista frontal con piezas en la cesta. | Form Wash (2.ª gen.) |  | https://formlabs.com/products/form-wash/ |
| `cat-form-wash-l-2gen` | Form Wash L, vista de producto. | Form Wash L (2.ª gen.) |  | https://formlabs.com/products/form-wash-l-2nd-generation/ |
| `cat-fw2-impeller` | Impulsor de repuesto de la Form Wash. | Form Wash (2.ª gen.) |  | https://formlabs.com/products/form-wash-v2-impeller/ |
| `cat-fw2-lift-plate` | Placa del elevador de acero inoxidable de la Form Wash, con su tornillería. | Form Wash (2.ª gen.) |  | https://formlabs.com/products/form-wash-v2-lift-plate/ |
| `cat-fw2-mount-arms` | Brazos de montaje de la plataforma para la Form Wash. | Form Wash (2.ª gen.) |  | https://formlabs.com/products/form-wash-v2-build-platform-mount-arms/ |
| `cat-fw2-outer-lid` | Tapa exterior y placa de bisagra de la Form Wash, con tornillos. | Form Wash (2.ª gen.) |  | https://formlabs.com/products/form-wash-v2-outer-lid/ |
| `cat-hidrometro-form-wash` | Dibujo de los componentes del hidrómetro de la Form Wash, con referencias A–F. | Form Wash (1.ª y 2.ª gen.) |  | https://formlabs.com/support/Measuring-IPAs-Resin-Concentration/ |
| `cat-leveling-feet` | Cuatro pies niveladores de goma. | Form 2, generación Form 3 y Form 4 |  | https://formlabs.com/products/form-2-3-4-leveling-feet/ |
| `cat-limit-switch` | Placa del interruptor óptico de fin de carrera (PCA-000073). | Generación Form 3 |  | https://formlabs.com/products/form-3-limit-switch/ |
| `cat-limpieza-ventana-materiales` | Limpieza en seco de la ventana óptica de una Form 3 con un PEC*PAD. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `cat-lpu-kit` | Unidad de procesamiento de luz (LPU) de repuesto, con su cable plano. | Generación Form 3 |  | https://formlabs.com/products/form-3-light-processing-unit-replacement-kit/ |
| `cat-resin-pump-componentes` | Componentes del Resin Pump numerados 1–7: bomba, tubo, tapón con pajita, etiqueta, envase de 5 L de Grey Resin V4, bridas y clip. | Generación Form 3 |  | https://formlabs.com/support/Printing-with-the-Resin-Pumping-System/ |
| `cat-resin-pump-form3` | Resin Pump (bomba de resina) con su tubo. | Generación Form 3 |  | https://formlabs.com/products/resin-pump/ |
| `cat-resin-pump-kit` | Resin Pump Maintenance Kit: tubos de repuesto y un sobre pequeño. | Generación Form 3 (Resin Pump) |  | https://formlabs.com/products/resin-pump-maintenance-kit/ |
| `cat-resin-tank-v21` | Tanque de resina Form 3 V2.1, vista de producto. | Generación Form 3 |  | https://formlabs.com/products/form-3-resin-tank/ |
| `cat-resin-tank-v21-etiqueta` | Tanque de resina Form 3 V2.1 con la marca de versión «V2.1» señalada en el lateral. | Generación Form 3 |  | https://formlabs.com/support/Understanding-the-different-types-of-resin-tanks-Form-3/ |
| `cat-resin-washing-solution` | Bidón de 5 L de Formlabs Resin Washing Solution. | Form Wash (2.ª gen.) y Form Wash L |  | https://formlabs.com/products/resin-washing-solution/ |
| `cat-resin-washing-solution-uso` | Guía de uso de la Formlabs Resin Washing Solution: lavado, remojo en agua de 30–60 s, secado (aire comprimido, ventilador o al aire) y curado. | Form Wash y Form Cure (2.ª gen.) | 21 | https://formlabs.com/support/Formlabs-Resin-Washing-Solution/ |
| `cat-roller-holder` | Portarrodillos (conjunto de la ventana óptica) de repuesto. | Generación Form 3 |  | https://formlabs.com/products/form-3-roller-holder-optical-window-assembly-replacement-kit/ |
| `cat-solvent-pump` | Solvent Pump (bomba de solvente) de Formlabs con su tubo flexible. | Form Wash | 21 | https://formlabs.com/products/solvent-pump/ |
| `cat-stainless-build-platform` | Plataforma de impresión de acero inoxidable. | Form 2 y generación Form 3 |  | https://formlabs.com/products/stainless-steel-build-platform-v2/ |
| `cat-tank-tool` | Herramienta del tanque montada. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `cat-tank-tool-separada` | Herramienta del tanque separada en sus dos piezas. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `cat-x-axis-cleaning-kit` | Form 3 X-Axis Cleaning Kit: aplicador de grasa y dos herramientas de limpieza de rosca. | Generación Form 3 |  | https://formlabs.com/products/form-3-x-axis-cleaning-kit/ |

### Capturas_PreForm (38)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `sw-capas-25-50-100` | Comparación de una carcasa impresa en resina gris con capas de 25, 50 y 100 µm: a mayor espesor de capa, líneas de capa más visibles en las superficies curvas. La fuente no indica la impresora. | Genérico (pieza impresa) | 18 | https://formlabs.com/support/Adjusting-layer-thickness/ |
| `sw-dash-estadisticas` | Página Statistics de Dashboard (2020): consumo de resina por material filtrado por impresora y por rango de fechas. | Vista genérica de Dashboard | 18, 32 | https://formlabs.com/support/Managing-Materials-with-Dashboard/ |
| `sw-dash-form3` | Computadora con la página Prints de Dashboard entre impresoras de la generación Form 3 (Form 3L a la izquierda y Form 3 a la derecha). | Generación Form 3 | 32 | https://formlabs.com/support/Dashboard-Overview-and-Setup/ |
| `sw-dash-impresoras` | Página Overview de Dashboard de una cuenta nueva: menú lateral (Timeline, Prints, Printers, Materials, Statistics) y botón + Add Printer junto al dibujo de una impresora de la generación Form 3. | Vista genérica de Dashboard | 32 | https://formlabs.com/support/Adding-and-removing-printers-on-Dashboard/ |
| `sw-dash-linea-tiempo-form3plus` | Dashboard, vista Timeline (Línea de tiempo): trabajos completados y en curso de varias impresoras, entre ellas dos Form 3+, con el tiempo restante de cada impresión. | Form 3+ | 32 | https://formlabs.com/software/preform/ |
| `sw-dash-lista-impresiones` | Página Prints de Dashboard (enero de 2023): pestañas Active Prints y Print History, filtros por grupo, tipo de impresora, material, estado y usuario, y botón Export Data. | Vista genérica de Dashboard | 32 | https://formlabs.com/support/Tracking-Print-Progress-with-Dashboard/ |
| `sw-dash-materiales` | Página Materials de Dashboard: material en inventario por tipo de resina, número de tanques, total de resina y porcentaje de impresiones exitosas. | Vista genérica de Dashboard | 32 | https://formlabs.com/support/Managing-Materials-with-Dashboard/ |
| `sw-defecto-ventosa-reventon` | Pieza impresa en forma de cuenco con un reventón por efecto ventosa (cupping blowout): la pared delgada se rompió hacia adentro durante la separación de capas. | Genérico (impresión SLA invertida) | 17 | https://formlabs.com/support/Cupping-Blowout/ |
| `sw-dis-alambre-vertical` | Esquema de alambres verticales de diámetro creciente: 0.2 mm hasta 7 mm de altura y 1.5 mm hasta 30 mm de altura. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-angulo-voladizo` | Esquema del ángulo mínimo de un voladizo sin soporte: 10° respecto a la horizontal. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-drenaje` | Esquema de cavidades con orificios de drenaje: diámetro mínimo recomendado 2.5 mm. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-grabado` | Esquema de detalle grabado (ranura o texto hundido): mínimo 0.15 mm de ancho y de profundidad. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-holgura` | Esquema de holgura entre dos engranajes impresos juntos: separación mínima 0.5 mm para que no se fusionen. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-orificio` | Esquema de orificios de diámetro creciente en un bloque: diámetro mínimo 0.5 mm en X, Y y Z. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-pared-no-soportada` | Esquema de pared no soportada (unida por menos de dos lados): espesor mínimo recomendado 0.2 mm. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-pared-soportada` | Esquema de pared soportada (unida a otras paredes por dos o más lados): espesor mínimo recomendado 0.2 mm. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-puente-max` | Esquema de puente horizontal entre dos apoyos: luz máxima recomendada 29 mm para una viga de 5 mm de ancho y 3 mm de espesor. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-relieve` | Esquema de detalle en relieve (texto o nervio saliente): mínimo 0.1 mm de ancho y de alto. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-dis-voladizo-max` | Esquema de voladizo horizontal sin soporte: longitud máxima recomendada 5.0 mm. | Generación Form 3 | 17 | https://formlabs.com/support/Design-specifications-for-3D-models-form-3/ |
| `sw-f3-actualizar-firmware` | Pantalla FIRMWARE UPDATE de la Form 3 con el mensaje «Press 'Install' to start the update process» y los botones Cancel e Install. | Generación Form 3 | 32 | https://formlabs.com/support/Updating-firmware-SLA/ |
| `sw-f3-inicio-automatico` | Pantalla de una Form 3 con la cuenta regresiva «NEXT PRINT STARTS IN» y el botón Cancel antes de que arranque automáticamente un trabajo enviado de forma remota. | Generación Form 3 | 19, 32 | https://formlabs.com/support/Starting-a-remote-print/ |
| `sw-f3-listo-para-imprimir` | Pantalla de una Form 3 en estado READY TO PRINT: cartucho Grey V4 (menos de 1000 mL), plataforma presente y Tank V2.1 Grey V4 a 31.0 °C. | Generación Form 3 | 19, 32 | https://formlabs.com/support/Starting-a-remote-print/ |
| `sw-f3-plataforma-insertada` | Aviso «Build Platform Inserted» en una Form 3: pregunta si la plataforma está lista para la siguiente impresión, con las opciones «No, it's dirty» y «Yes, it's ready». | Generación Form 3 | 19 | https://formlabs.com/support/Starting-a-remote-print/ |
| `sw-f3-puertos-traseros` | Parte trasera de una Form 3: 1 puerto USB y 2 puerto Ethernet (RJ-45), junto a la etiqueta con el nombre de serie. | Generación Form 3 | 32 | https://formlabs.com/support/Connecting-Formlabs-SLA-printers/ |
| `sw-f3-retirar-piezas` | Pantalla de una Form 3 en estado IDLE tras una impresión: la plataforma aparece en rojo con el mensaje «Remove parts» (Retire las piezas). | Generación Form 3 | 19 | https://formlabs.com/support/Starting-a-remote-print/ |
| `sw-pf-abrir-form-proyecto` | Cuadro «Open Project or Add Builds» al abrir un archivo FORM en PreForm 3.62 o posterior: Open Project reemplaza el proyecto actual; Add Builds añade sus construcciones al proyecto abierto. | Vista genérica de PreForm | 16 | https://formlabs.com/support/Opening-a-model-in-PreForm/ |
| `sw-pf-confirmar-plataforma` | Ventana «Print Now?» de PreForm 3.29.0: pide confirmar que la plataforma está limpia y bloqueada, que la tapa de ventilación del cartucho está abierta y que el tanque no tiene partículas curadas antes de «Confirm and Print Now». | Vista genérica de PreForm (Form 3 y posteriores) | 16, 19 | https://formlabs.com/support/Sending-a-print-job-from-PreForm-to-a-printer/ |
| `sw-pf-estructura-soporte` | Busto soportado en PreForm 3.0 con las tres partes de la estructura numeradas: 1 puntos de contacto (touchpoints), 2 andamiaje de pilares (scaffolding) y 3 raft o base. | Vista genérica de PreForm | 16, 17 | https://formlabs.com/global/support/How-supports-work-in-SLA-printing/ |
| `sw-pf-importar-ensamblaje` | Cuadro «File contains multiple models» al importar un ensamblaje en PreForm 3.52: la casilla Separate models (Separar modelos) divide el archivo en piezas independientes. | Vista genérica de PreForm | 16 | https://formlabs.com/support/Opening-a-model-in-PreForm/ |
| `sw-pf-layout-espaciado` | Panel Layout (Distribución) de PreForm: Model Spacing, Overlap Rafts, Lock Rotation, Optimize for Build Platform 2, Layout All, Duplicate Count, Array Models y Mirror Models, con la ayuda de Model Spacing desplegada. | Vista genérica de PreForm | 16, 18 | https://formlabs.com/support/Automatic-layout-settings-for-SLA-printing/ |
| `sw-pf-layout-rafts-solapados` | Plataforma llena de piezas pequeñas con los rafts solapados (Overlap Rafts), distribución recomendada por Formlabs para piezas pequeñas en plataformas de superficie flexible. | Vista genérica de PreForm | 16, 18 | https://formlabs.com/support/Automatic-layout-settings-for-SLA-printing/ |
| `sw-pf-orificio-drenaje` | Busto hueco visto desde abajo en PreForm: un orificio de drenaje en la base permite que entre aire y salga la resina de la cavidad. | Vista genérica de PreForm | 17 | https://formlabs.com/support/Design-Models-for-Printability/ |
| `sw-pf-resumen-sla` | Panel Summary (Resumen) de PreForm para un trabajo SLA: Total Print Time, Volume (modelos, soportes y raft), Total Print Cost, Touchpoints y Layers. En la captura los valores están en cero. | Vista genérica de PreForm | 16, 18 | https://formlabs.com/global/support/Understanding-the-Summary-panel-in-PreForm/ |
| `sw-pf-seleccionar-impresora` | Ventana Print (Imprimir) de PreForm 3.22: impresora en estado IDLE con cartucho y tanque Grey V4, campo Job Name (Nombre del trabajo) y botones Add to Queue (Añadir a la cola) y Print Now (Imprimir ahora). | Generación Form 3 | 16, 19 | https://formlabs.com/support/Selecting-a-printer-in-PreForm/ |
| `sw-pf-soportes-colores` | Herramienta Supports de PreForm 3.52.0: puntos de contacto coloreados por tipo (Minima, Overhangs, Stabilization, Reinforcements) y ajustes Touchpoint Size, Density, Angle, Tooth Length Min y Allow Internal Supports. | Vista genérica de PreForm | 16 | https://formlabs.com/support/software/advanced-support-structure-settings/ |
| `sw-pf-varios-modelos` | Pulverizador dividido en tres piezas (botella, gatillo y cabezal) colocadas en la misma plataforma de PreForm para no exceder el volumen de impresión. | Vista genérica de PreForm | 16, 17 | https://formlabs.com/support/Design-Models-for-Printability/ |
| `sw-pf-voladizos` | Busto soportado en PreForm 3.0 con un voladizo (el cuello de la camisa) señalado en un círculo: zona que necesita soportes propios. | Vista genérica de PreForm | 16, 17 | https://formlabs.com/global/support/How-supports-work-in-SLA-printing/ |
| `sw-software-preform` | PreForm en una computadora portátil: panel Supports (Soportes) a la izquierda con Auto-Generate All, panel Job Info (Información del trabajo) a la derecha con tiempo, capas, volumen e indicadores de imprimibilidad. Interfaz de una versión anterior de PreForm 3. | Vista genérica de PreForm | 15, 16 | https://formlabs.com/software/ |

### Form_Cure (5)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `pos-form-cure-1gen-componentes` | Componentes de Form Cure (1.ª gen.): 1 cubierta de doble pared; 2 calentador; 3 leds de 405 nm; 4 plataforma giratoria; 5 pantalla; 6 perilla; 7 fuente de alimentación. | Form Cure (1.ª gen.) | 22 | https://formlabs.com/support/Form-Cure-Overview-and-Set-Up/ |
| `pos-form-cure-1gen-controles` | Pantalla y perilla de Form Cure (1.ª gen.): Start, tiempo y temperatura; gire para cambiar el valor y pulse para seleccionar. | Form Cure (1.ª gen.) | 22 | https://formlabs.com/support/Using-Form-Cure/ |
| `pos-form-cure-1gen-cubierta` | Apertura de Form Cure (1.ª gen.): la cubierta se levanta verticalmente con ambas manos para acceder a la plataforma giratoria. | Form Cure (1.ª gen.) | 22 | https://formlabs.com/support/Form-Cure-Overview-and-Set-Up/ |
| `pos-form-cure-2gen` | Form Cure (2.ª generación) en funcionamiento: cámara iluminada, plataforma giratoria de vidrio con piezas, pantalla con el tiempo restante y perilla. | Form Cure (2.ª gen.) | 22 | https://formlabs.com/products/form-cure/ |
| `pos-form-cure-2gen-componentes` | Componentes de Form Cure (2.ª gen.): 1 puerta de doble pared con ventana naranja; 2 calentadores; 3 leds de 405 nm; 4 plataforma giratoria de vidrio; 5 pantalla; 6 perilla. | Form Cure (2.ª gen.) | 22 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Cure-2nd-Generation/ |

### Form_Wash (17)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `pos-form-wash-1gen-accesorios` | Accesorios de Form Wash (1.ª gen.) en su embalaje: herramienta para retirar piezas, espátula, hidrómetro, alicates de corte, pinzas y cable de alimentación. | Form Wash (1.ª gen.) | 21, 20 | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `pos-form-wash-1gen-bomba-sifon` | Bomba de sifón manual incluida con Form Wash (1.ª gen.): A pera de bombeo; B tubo rígido y manguera para trasvasar solvente entre la cubeta y el recipiente de almacenamiento. | Form Wash (1.ª gen.) | 21, 4 | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `pos-form-wash-1gen-cesta` | Piezas retiradas de la plataforma, colocadas en la cesta de Form Wash para el lavado sin plataforma. | Form Wash (1.ª gen.) | 21 | https://formlabs.com/support/Using-Form-Wash/ |
| `pos-form-wash-1gen-componentes` | Componentes de Form Wash (1.ª gen.): 1 soporte de la plataforma; 2 cesta; 3 soporte de la cesta; 4 tapa externa; 5 tapa interna; 6 cubeta de lavado; 7 pantalla; 8 perilla; 9 almacén de herramientas; 10 fuente de alimentación; 11 solvente (no incluido). | Form Wash (1.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `pos-form-wash-1gen-controles` | Pantalla y perilla de Form Wash: gire la perilla para recorrer el menú (Start, tiempo, Sleep) y púlsela para seleccionar. | Form Wash (1.ª gen.) | 21 | https://formlabs.com/support/Using-Form-Wash/ |
| `pos-form-wash-1gen-llenado` | Llenado de la cubeta de Form Wash (1.ª gen.); el detalle circular muestra las marcas de nivel mínimo y máximo entre las que debe quedar el solvente. | Form Wash (1.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |
| `pos-form-wash-1gen-tapa-interna` | Retirada o colocación de la tapa interna de la cubeta de Form Wash con guantes de nitrilo durante el cambio de solvente. | Form Wash (1.ª gen.) | 21 | https://formlabs.com/support/Replacing-IPA/ |
| `pos-form-wash-2gen` | Form Wash (2.ª generación), vista frontal: cubeta traslúcida, cesta con piezas elevadas sobre el solvente, pantalla y perilla de control. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/products/form-wash/ |
| `pos-form-wash-2gen-componentes` | Componentes de Form Wash (2.ª gen.): 1 elevador; 2 brazos de soporte de la plataforma; 3 cesta; 4 rotor (impulsor magnético); 5 pantalla; 6 perilla; 7 tapa externa; 8 tapa interna; 9 cubeta de lavado; 10 hidrómetro; 11 fuente de alimentación. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `pos-form-wash-2gen-instalar-brazos` | Instalación de un brazo de soporte en Form Wash (2.ª gen.): introduzca las pestañas en las ranuras elegidas y deslice el brazo hacia abajo para bloquearlo. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `pos-form-wash-2gen-niveles-llenado` | Llenado de la cubeta de Form Wash (2.ª gen.) con las marcas de 7 L, 10 L y 14 L, que corresponden a las posiciones inferior, intermedia y superior de los brazos. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `pos-form-wash-2gen-ranuras-brazos` | Ranuras del elevador de Form Wash (2.ª gen.): las interiores (Form 2/3) reciben las plataformas de la generación Form 3, incluida la Form 3+; las exteriores son para Form 4. Par 1 (superior): piezas de hasta 185 mm; par 2: hasta 120 mm; par 3 (inferior): hasta 70 mm. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `pos-form-wash-2gen-tapa-interna-correcta` | Form Wash (2.ª gen.): conjunto de tapa interna correctamente asentado por debajo de las pestañas de la base de la tapa externa (flechas). | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Replacing-IPA/ |
| `pos-form-wash-2gen-tapa-interna-incorrecta` | Form Wash (2.ª gen.): tapa interna mal asentada, apoyada sobre las pestañas de la tapa externa (flechas); en esta posición el elevador se atasca y no baja. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Replacing-IPA/ |
| `pos-form-wash-hidrometro-calibrar` | Calibración del hidrómetro en IPA nuevo: deslice la junta tórica hasta alinearla con las aletas cortas del flotador mientras flota en el solvente. | Form Wash (2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `pos-form-wash-hidrometro-ipa-usado` | Hidrómetro flotando en IPA usado: al aumentar la resina disuelta, el flotador sube y la junta tórica queda por encima de su posición de calibración. | Form Wash (1.ª y 2.ª gen.) | 21 | https://formlabs.com/support/Measuring-IPAs-Resin-Concentration/ |
| `pos-form-wash-hidrometro-partes` | Partes del hidrómetro de Form Wash: A junta tórica; B flotador; C asa; D aletas largas; E aletas cortas; F peso. | Form Wash (1.ª y 2.ª gen.) | 21 | https://formlabs.com/support/Receiving-and-Setting-Up-Form-Wash/ |

### Fotografias/Cartucho (21)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-cartucho-cubierta-valvula` | Cara inferior de un cartucho de resina, invertido, mientras una mano retira la cubierta protectora blanca de la válvula. | Generación Form 3 |  | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-cartucho-instalado` | Cartucho de resina insertado en la abertura posterior de la impresora, con la parte superior a ras de la carcasa trasera; se ven el mango, la tapa de ventilación y la etiqueta del material. | Generación Form 3 | 3 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-cartucho-ventilacion` | Dedo con guante que presiona la tapa de ventilación del cartucho instalado para abrirla antes de imprimir. | Generación Form 3 |  | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-gl-brazo-dispensador` | Brazo dispensador del cartucho, en la base del alojamiento del cartucho dentro de la torre Z, con el cartucho retirado (glosario oficial). Imagen del glosario oficial de Formlabs con piezas retiradas: sirve solo para identificar el componente; ese desmontaje es tarea del servicio especializado y el operador no debe realizarlo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-cartucho` | Render del cartucho de resina: cuerpo de 1 L con mango superior y tapa de ventilación. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-chip-cartucho` | Render de la cara inferior del cartucho con el chip de identificación (EEPROM) marcado con un círculo rojo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-contactos-cartucho` | Contactos de detección (spring fingers) que leen el chip del cartucho, junto al brazo dispensador en el alojamiento del cartucho. Imagen del glosario oficial de Formlabs con piezas retiradas: sirve solo para identificar el componente; ese desmontaje es tarea del servicio especializado y el operador no debe realizarlo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-tapa-ventilacion` | Render del cartucho con la tapa de ventilación resaltada en azul. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-valvula-mordida` | Render de la cara inferior del cartucho con la válvula de mordida marcada con un círculo rojo; junto al escalón se ve el chip. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-abrir-ventilacion` | Apertura de la tapa de ventilación del cartucho presionándola, tras insertarlo. | Generación Form 3 | 7 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-cartucho-brazo-dispensador` | Brazo dispensador de la impresora, que aprieta la válvula de mordida para dejar caer resina al tanque. | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-chip` | Parte inferior de un cartucho: chip de identificación con sus dos contactos plateados (círculo) junto a la válvula. | Generación Form 3 | 7 | https://formlabs.com/support/Resin-cartridge-maintenance-and-storage/ |
| `res-cartucho-chip-glosario` | Ubicación del chip de identificación (EEPROM) en la falda inferior del cartucho (círculo rojo). | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-contactos` | Contactos de resorte de la impresora que leen el chip del cartucho, en el alojamiento del cartucho. | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-cubierta-valvula` | Retirada de la cubierta protectora de la válvula tirando de la lengüeta; se guarda para volver a tapar la válvula. | Generación Form 3 | 7 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-cartucho-glosario` | Cartucho de resina de la generación Form 3 (render del glosario oficial). | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-instalado` | Cartucho instalado en la parte trasera de la impresora, con la parte superior al nivel de la carcasa. | Generación Form 3 | 7, 11 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-cartucho-lote-aaaammdd` | Etiqueta de la falda del cartucho: material «Grey v4», lote L-20210524 (fecha de fabricación) y vencimiento E-20230524. | Generación Form 3 | 7, 11 | https://formlabs.com/support/Resin-Care/ |
| `res-cartucho-lote-etiqueta` | Etiqueta alternativa del cartucho: tipo y lote a la izquierda; fechas de vencimiento y fabricación (AAAA-MM) a la derecha. | Generación Form 3 | 7, 11 | https://formlabs.com/support/Resin-Care/ |
| `res-cartucho-tapa-ventilacion` | Tapa de ventilación (vent cap) del cartucho, resaltada en azul. | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-cartucho-valvula` | Válvula de mordida (bite valve) de goma en la parte inferior del cartucho (círculo rojo). | Generación Form 3 | 7 | https://formlabs.com/support/Product-glossary-Form-3/ |

### Fotografias/Componentes (23)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-conexion-alimentacion` | Panel posterior con el conector de alimentación (extremo derecho visto desde atrás) señalado con un icono de encendido; se ven la etiqueta de nombre de serie y la etiqueta de modelo «Form 3». | Form 3 | 3, 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-disco-nivelacion-girar` | Ilustración: mano que gira el disco de nivelación alrededor de un pie de la impresora; las flechas azules indican el sentido de giro. | Impresoras SLA de Formlabs (ilustración genérica) | 3, 5 | https://formlabs.com/support/Leveling-Formlabs-SLA-printers/ |
| `eq-gl-alojamiento-lpu` | Bastidor de aluminio de la LPU en reposo a la derecha de la cavidad, con su ventilador y el cable plano; a la izquierda, el husillo del eje X (tanque retirado). | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-carcasas` | Impresora con la cubierta naranja abierta: carcasa frontal con la pantalla táctil, carcasa lateral metálica, torre Z, plataforma con piezas y tanque. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-husillo-x` | Cavidad bajo el tanque con la LPU retirada: husillo del eje X, guía lineal y cable plano de la LPU. Imagen del glosario oficial de Formlabs con piezas retiradas: sirve solo para identificar el componente; ese desmontaje es tarea del servicio especializado y el operador no debe realizarlo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-husillo-z` | Husillo del eje Z en la abertura frontal de la torre; abajo a la izquierda, la rejilla de salida del ventilador calefactor. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-imanes-bloqueo` | Torre Z con la cubierta abierta; los círculos rojos señalan los imanes del interbloqueo en la cubierta. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-lpu` | Light Processing Unit (LPU) fuera de la impresora: módulo de aluminio con la tapa superior blanca. Imagen del glosario oficial de Formlabs con piezas retiradas: sirve solo para identificar el componente; ese desmontaje es tarea del servicio especializado y el operador no debe realizarlo. | Generación Form 3 | 2, 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-pies-niveladores` | Esquina posterior de la impresora, del lado de los puertos, con un pie nivelador; se ven también los puertos Ethernet y USB y las etiquetas posteriores. | Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-placa-fin-carrera` | Render de la parte superior de la torre Z con la placa de fin de carrera resaltada en azul (componente interno). | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-soporte-rodillos` | Vista superior de la cavidad sin tanque: bastidor de la LPU con el soporte de rodillos y la ventana óptica en el centro; detrás, el husillo del eje X y, arriba a la izquierda, los contactos del tanque. | Generación Form 3 | 3, 24 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-torre-z` | Torre Z con el husillo Z, el carril y la palanca de cierre de la plataforma; delante, el tanque de resina asentado (cubierta abierta). | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-ventana-optica` | Vista superior del bastidor de la LPU con la ventana óptica, entre los rodillos, marcada con un óvalo rojo. | Generación Form 3 | 2, 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-ventilador-calefactor` | Rejilla de salida del ventilador calefactor en la base de la torre Z, junto al husillo Z. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-lpu-alojamiento-mantenimiento` | Impresora con la cubierta abierta y sin tanque; el bastidor de la LPU está en la posición de mantenimiento, en el centro de la cavidad. | Generación Form 3 | 3 | https://formlabs.com/support/Replacing-the-Form-3-Light-Processing-Unit/ |
| `eq-lpu-render-form3plus` | Render de la Light Processing Unit (LPU) con la trayectoria del haz láser en violeta. | Form 3+ | 1, 3 | https://formlabs.com/blog/form-3-form-2-3d-printer-comparison/ |
| `eq-pasador-envio-aflojar` | Mano con guante que afloja los tornillos de mano del pasador de envío azul que sujeta el bastidor de la LPU (cubierta abierta, sin tanque). | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-pasador-envio-retirar` | Mano con guante que retira el pasador de envío azul del bastidor de la LPU. | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-pasador-envio-setup` | Ilustración de la guía rápida: ubicación (A) del pasador de envío en el bastidor de la LPU, con detalle ampliado. | Generación Form 3 | 5 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-pasador-envio-ubicacion` | Pasador de envío azul montado en el bastidor de la LPU, visto con la cubierta abierta y sin tanque. | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-pasador-tornillos-setup` | Ilustración de la guía rápida: aflojar los tornillos de mano (B) del pasador de envío y retirarlo. | Generación Form 3 | 5 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-puerto-alimentacion` | Panel posterior: puertos Ethernet y USB (izquierda), etiqueta de nombre de serie, etiqueta de modelo «Form 3» con marcas de conformidad y datos eléctricos, y conector de alimentación (derecha). | Form 3 | 3 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-puertos-traseros` | Puertos del panel posterior señalados con iconos: 1, USB; 2, Ethernet. Se ven también la etiqueta de nombre de serie, la etiqueta de modelo y un pie nivelador. | Form 3 | 3, 5 | https://formlabs.com/support/Connecting-Formlabs-SLA-printers/ |

### Fotografias/Defectos (54)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `diag-agujeros-cortes` | Agujero o corte (pinhole): región de la pieza que no se formó, marcada con un óvalo rojo. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Pinholes-or-Cuts/ |
| `diag-boton-reset` | Parte trasera de una Form 3: puertos Ethernet y USB, etiqueta con el nombre de serie y, en el círculo azul, el orificio del botón de restablecimiento de fábrica debajo del puerto USB. | Generación Form 3 (la foto muestra una Form 3) | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-caracteristica-sin-desarrollar` | Característica sin desarrollar («volume explosion»): cráter de material faltante que se ensancha a medida que la impresión se aleja de la plataforma. El archivo original de Formlabs se llama volume-explosion.jpg. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Undeveloped-features/ |
| `diag-chip-cartucho` | Chip de identificación (EEPROM) en la parte inferior del cartucho de resina, junto a la válvula de mordida (círculo azul). | Generación Form 3 | 30, 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-chip-tanque` | Chip de identificación (EEPROM) en el marco de un tanque de resina de la Form 3 (círculo azul). | Generación Form 3 | 30, 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-delaminacion` | Delaminación: pieza cilíndrica translúcida con una separación visible entre capas. Equipo de impresión no especificado por Formlabs. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Delamination/ |
| `diag-desplazamiento-capas-x` | Desplazamiento de capas en el eje X: representación oficial (imagen renderizada) de un modelo cuyas capas se desplazan a izquierda y derecha sobre la plataforma. Formlabs la publica para la generación Form 3. | Generación Form 3 | 28, 30 | https://formlabs.com/support/Diagnosing-a-print-failure/ |
| `diag-ilus-bordes` | Ilustración propia: cara poco inclinada con soportes muy separados cuyos extremos se curvan («bat-winging»). | Genérico | 28 |  |
| `diag-ilus-cavidad-cerrada` | Ilustración propia: esfera hueca sin drenaje (aire y resina atrapados, succión) frente a la misma esfera con orificios de drenaje. | Genérico | 28 |  |
| `diag-ilus-deformacion` | Ilustración propia: pared delgada, voladizo largo e hilo esbelto que se deforman; con los valores de referencia de la guía de diseño de Formlabs para la Form 2. | Genérico | 28 |  |
| `diag-ilus-deformacion-curado` | Ilustración propia: pieza sin soportes que se flexiona en la plataforma giratoria de la Form Cure frente a la misma pieza curada sobre sus soportes. | Genérico | 28 |  |
| `diag-ilus-dimensiones` | Ilustración propia: pieza más baja que el diseño por base aplastada (sobrecompresión) y cotas que deben medirse. | Genérico | 28 |  |
| `diag-ilus-grietas` | Ilustración propia: pieza con grietas y una separación a lo largo de una capa; lista de momentos en que conviene ubicar la aparición de la grieta. | Genérico | 28 |  |
| `diag-ilus-hueca-agrietada` | Ilustración propia: pieza hueca sin drenaje con líquido atrapado y una grieta en la pared. | Genérico | 28 |  |
| `diag-ilus-impresion-incompleta` | Ilustración propia: pieza que termina en un corte recto porque la impresión se detuvo (pausa, corte de energía, cartucho vacío o desprendimiento a mitad del trabajo). | Genérico (SLA invertida) | 28 |  |
| `diag-ilus-islas` | Ilustración propia: mínimo local del modelo sin soporte que se imprime como una «isla» desconectada. | Genérico (vista de PreForm) | 28 |  |
| `diag-ilus-linea-pausa` | Ilustración propia: línea horizontal (posible separación de capas) a la altura en que la impresión estuvo en pausa. | Genérico | 28 |  |
| `diag-ilus-marcas-soportes` | Ilustración propia: marcas de los puntos de contacto en la cara orientada hacia los soportes. | Genérico | 28 |  |
| `diag-ilus-perdida-detalle` | Ilustración propia: relieve, grabado, holgura y orificio mínimos de referencia según la guía de diseño de Formlabs para la Form 2. | Genérico | 28 |  |
| `diag-ilus-rayas` | Ilustración propia: una obstrucción fija produce un orificio; una obstrucción que se mueve con la LPU produce un corte lineal. | Generación Form 3 (esquema) | 28 |  |
| `diag-ilus-resina-atrapada` | Ilustración propia: canal interno con resina o solvente sin drenar y jeringa con solvente limpio para enjuagarlo. | Genérico | 28 |  |
| `diag-ilus-soportes-desprendidos` | Ilustración propia: soportes que quedan en la plataforma con las puntas rotas mientras la pieza cae al tanque. | Genérico (SLA invertida) | 28 |  |
| `diag-ilus-soportes-insuficientes` | Ilustración propia: voladizo sin soportes (zona que PreForm sombrea en rojo) que se deforma durante la impresión. | Genérico (vista de PreForm) | 28 |  |
| `diag-ilus-superficie-rugosa` | Ilustración propia: comparación esquemática de una superficie correcta y una superficie rugosa o granulada. | Genérico | 28 |  |
| `diag-ilus-warping` | Ilustración propia: placa impresa paralela a la plataforma que se alabea frente a la misma placa inclinada cerca de 45°. | Genérico | 28 |  |
| `diag-msg-cartridge-error` | Pantalla «CARTRIDGE ERROR» con código QR, compartida por las generaciones Form 3 y Form 3L. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-cartridge-incompatible` | Pantalla «CARTRIDGE INCOMPATIBLE» con código QR, compartida por las generaciones Form 3 y Form 3L. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-cartridge-low` | Pantalla «CARTRIDGE LOW» de la generación Form 3, con los botones Abort y Continue. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-dispense-error` | Pantalla «DISPENSE ERROR» de la generación Form 3, con los botones Abort, Continue y Retry. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-heater-error` | Pantalla «HEATER ERROR» de la generación Form 3: el calentador no logró subir la resina a 30 °C. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-init-error` | Pantalla «ERROR — An unknown error was detected during printer initialization.» de la generación Form 3, con los botones Cancel y Accept. Imagen de 512 px de ancho (la única que publica Formlabs). | Generación Form 3 | 31 | https://formlabs.com/support/Printer-does-not-boot-up-Form-3/ |
| `diag-msg-motors-jammed` | Pantalla «MOTORS JAMMED» de la generación Form 3, con los botones Abort y Retry. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-overfill` | Pantalla «RESIN TANK OVERFILLED» de la generación Form 3, con los botones Abort, Ignore y Retry. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-printer-tilted` | Pantalla «PRINTER TILTED» de la generación Form 3, con los botones Abort y Adjust. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-resin-sensor-error` | Pantalla «RESIN LEVEL SENSOR ERROR» de la generación Form 3, con los botones Abort y Retry. | Generación Form 3 | 31 | https://formlabs.com/support/Form-3-error-messages/ |
| `diag-msg-tank-lifetime` | Pantalla «TANK LIFETIME» de la generación Form 3: vida consumida (7 %), días con resina (5/75) y horas impresas (4/250) de un Resin Tank V2. | Generación Form 3 | 30, 31 | https://formlabs.com/support/Resin-tank-lifetime-Form-3-Form-3B/ |
| `diag-no-adherencia-fragmento-tanque` | Restos de una pieza que no se adhirió, pegados en el fondo del tanque (flechas). Foto de Formlabs en un tanque de generación anterior (no es un tanque de la Form 3+); en la Form 3+ los restos quedan sobre la película flexible y se retiran con la herramienta para el tanque. | Impresora SLA de Formlabs de generación anterior (no Form 3+) | 28, 30 | https://formlabs.com/support/Non-Adherence/ |
| `diag-no-adherencia-plataforma-vacia` | No adherencia: la plataforma de impresión sale vacía al terminar el trabajo. Foto de Formlabs tomada en una impresora SLA de generación anterior (no es una Form 3+); el síntoma es el mismo en la Form 3+. | Impresora SLA de Formlabs de generación anterior (no Form 3+) | 28, 30 | https://formlabs.com/support/Non-Adherence/ |
| `diag-pie-elefante` | Rebaba de plataforma o «pie de elefante»: a la izquierda, material curado de más alrededor de la base; a la derecha, la misma pieza sin el defecto. Según el artículo, el ejemplo corresponde a ESD Resin en una Form 4 (no es una Form 3+); se usa solo para ilustrar el aspecto del defecto. | Form 4 (otra impresora SLA de Formlabs) | 28 | https://formlabs.com/support/Build-platform-flashing-or-elephant-foot/ |
| `diag-prueba-fallos-detalle` | Primer plano de un fallo en la impresión de prueba de Formlabs: varias puntas de soporte quedaron separadas de la pieza. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Submitting-a-Support-Request-for-Failed-Prints/ |
| `diag-prueba-vista-lateral` | Encuadre que pide Formlabs para fotografiar la impresión de prueba: vista lateral de soportes y bases sobre la plataforma. La plataforma de la foto no es de la Form 3+ (probablemente de la Form 2); se usa como guía de encuadre. | Impresora SLA de Formlabs de generación anterior (no Form 3+) | 28 | https://formlabs.com/support/Submitting-a-Support-Request-for-Failed-Prints/ |
| `diag-ragging` | Ragging: piezas grises con láminas finas de resina curada que cuelgan de los costados. La plataforma corresponde a una impresora de generación anterior (no Form 3+); el defecto es el mismo. | Impresora SLA de Formlabs de generación anterior (no Form 3+) | 28 | https://formlabs.com/support/Ragging/ |
| `diag-rashing` | Rashing: textura rugosa y granulada en una cara de una pieza negra que, por lo demás, se imprimió bien. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Rashing/ |
| `diag-reventon-ventosa` | Reventón por efecto ventosa (cupping blowout): cuenco impreso en resina gris con una ruptura irregular en la pared. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Cupping-Blowout/ |
| `diag-sensor-plataforma` | Émbolo de detección de la plataforma en el soporte de la plataforma de una impresora de la generación Form 3 (círculo rojo). | Generación Form 3 | 30, 31 | https://formlabs.com/support/Build-platform-not-detected-Form-3/ |
| `diag-silueta-base` | Silueta de la base (raft silhouetting): solo las primeras capas quedaron adheridas a la plataforma y el resto de las piezas no se formó. Plataforma de una impresora de generación anterior (no Form 3+). | Impresora SLA de Formlabs de generación anterior (no Form 3+) | 28 | https://formlabs.com/support/Raft-Silhouette/ |
| `diag-sobrecompresion-1` | Sobrecompresión: pieza de prueba numerada impresa directamente sobre la plataforma; las primeras capas quedan aplastadas y la pieza resulta más baja. Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Overcompression/ |
| `diag-sobrecompresion-2` | Sobrecompresión vista de perfil: en la pieza de prueba numerada falta parte de las primeras capas (numeradas desde la base). Equipo no especificado. | Impresora SLA de Formlabs (modelo no especificado) | 28 | https://formlabs.com/support/Overcompression/ |
| `diag-tanque-acoplamiento-optico` | Resina atrapada entre las dos películas de un tanque de la Form 3 (acoplamiento óptico): mancha transparente con ampliación. Indica una perforación de la película superior; el tanque debe desecharse. | Generación Form 3 | 28, 30 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `diag-tanque-cinta-vhb` | Tiras de cinta VHB desprendidas del marco flotando dentro de un tanque de tecnología LFS (círculos rojos). Formlabs indica desechar el tanque de inmediato. Imagen reducida a 1600 px de ancho por el laboratorio para uso web. | Generación Form 3 (tanque LFS; el artículo cubre Form 3, Form 3+, Form 3B, Form 3B+, Form 3L y Form 3BL) | 28, 30 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `diag-tanque-perforacion-inferior` | La misma perforación de un tanque de la Form 3 vista desde abajo; atraviesa las dos películas y supone riesgo de fuga. | Generación Form 3 | 30 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `diag-tanque-perforacion-superior` | Perforación de un tanque de la Form 3 vista desde arriba, con ampliación del orificio y burbujas alrededor. | Generación Form 3 | 30 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `diag-tanque-pulido` | Marcas de pulido en la película inferior de un tanque de la Form 3: zona más transparente por el roce entre las dos películas. Según Formlabs es normal y no afecta la calidad. | Generación Form 3 | 28, 30 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `diag-ventana-optica-iluminada` | Inspección de la ventana óptica de una Form 3: con la LPU en el centro de la cavidad, el operador ilumina el vidrio con una linterna en ángulo bajo, con guantes de nitrilo. | Generación Form 3 | 28, 30 | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |

### Fotografias/Impresora (10)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-desembalaje-espuma-superior` | Dos fotos del desembalaje: retirada de la espuma superior de la caja de la impresora. | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-desembalaje-levantar` | Desembalaje: manos que sujetan el embalaje de cartón para sacar la impresora de la caja. | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-form3-componentes-qsg` | Ilustración de la guía rápida con los componentes numerados del 1 al 8 (cartucho, luces de estado, cubierta, plataforma, tanque, pantalla táctil y disco de nivelación). | Form 3/Form 3+ | 3, 5 | https://formlabs.com/support/Quick-Start-Guide-Form3/ |
| `eq-form3-configuracion-qsg` | Ilustración de la guía rápida: vista frontal de la impresora con la pantalla de bienvenida en varios idiomas (configuración inicial). | Form 3/Form 3+ | 5 | https://formlabs.com/support/Quick-Start-Guide-Form3/ |
| `eq-form3-paquetes` | Cajas de envío: la caja de la impresora y dos cajas planas de accesorios. | Generación Form 3 | 5 | https://formlabs.com/support/Receiving-Your-Form-3/ |
| `eq-form3plus-ecosistema` | Ecosistema Form 3+: impresora Form 3+ y plataforma de impresión, con Form Wash y Form Cure. | Form 3+ | 1 | https://formlabs.com/blog/introducing-form-3-plus/ |
| `eq-form3plus-ecosistema-impresora` | Mano con guante que manipula la plataforma con piezas en una Form 3+ con la cubierta abierta. | Form 3+ | 2 | https://formlabs.com/3d-printers/form-3/ |
| `eq-form3plus-hero` | Form 3+ con la cubierta cerrada, una pieza en la plataforma y la pantalla en «Ready to Print»; a la derecha, una pieza impresa. | Form 3+ | 1, 3 | https://formlabs.com/3d-printers/form-3/ |
| `eq-form3plus-y-form3bplus` | Form 3+ (base oscura) y Form 3B+ (base clara), rotuladas con su nombre. | Form 3+ y Form 3B+ | 2, 12 | https://formlabs.com/blog/form-3-plus-improvements/ |
| `eq-gl-cubierta` | Cubierta naranja cerrada; a través de ella se ven la torre Z y la plataforma. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |

### Fotografias/Mantenimiento (50)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-lpu-posicion-mantenimiento` | Impresora con la cubierta abierta y sin tanque; el bastidor de la LPU está en la posición de mantenimiento para limpiar la ventana óptica. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `eq-ventana-optica-iluminada` | Mano con guante que ilumina la ventana óptica para inspeccionarla, con el bastidor de la LPU en la posición de mantenimiento. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `eq-ventana-optica-limpieza-seca` | Mano con guante que limpia la ventana óptica con una toallita, con el bastidor de la LPU en la posición de mantenimiento. | Generación Form 3 |  | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `mant-boton-reset` | Panel posterior de una Form 3: puertos Ethernet y USB, etiqueta con el nombre de serie y, en el círculo azul, el orificio del botón de restablecimiento bajo el puerto USB. | Generación Form 3 (etiqueta «Form 3») | 27 | https://formlabs.com/support/Form-3-error-messages/ |
| `mant-cable-plano-lpu` | Cavidad de la impresora sin la LPU montada en el carro: cable plano (flex) de la LPU suelto, husillo del eje X y, a la derecha, el ventilador del compartimento de la LPU. Vista con piezas retiradas (glosario oficial): solo para identificar el componente; ese desmontaje es tarea del servicio especializado. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Printer-does-not-boot-up-Form-3/ |
| `mant-calentador` | Calentador de la generación Form 3 visto con la carcasa retirada (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-carcasas` | Form 3 con la cubierta abierta y piezas en la plataforma: carcasas exteriores y pantalla frontal (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-chip-cartucho` | Parte inferior de un cartucho de resina: chip de identificación señalado junto a la válvula de mordida. | Generación Form 3 | 25 | https://formlabs.com/support/Resin-cartridge-maintenance-and-storage/ |
| `mant-chip-tanque` | Esquina del marco de un tanque de la Form 3 con el chip de identificación dorado. | Generación Form 3 | 25 | https://formlabs.com/support/Inspecting-and-cleaning-resin-tanks-Form-3/ |
| `mant-contactos-cartucho` | Piso del cartucho con el brazo dispensador y la placa de dedos de resorte que lee el chip del cartucho (glosario oficial). Vista con piezas retiradas (glosario oficial): solo para identificar el componente; ese desmontaje es tarea del servicio especializado. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-contactos-tanque` | Cuatro contactos de resorte dorados en la pared posterior del soporte del tanque, que leen el chip del tanque. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-desplazamiento-capas-x` | Ejemplo de desplazamiento de capas en el eje X: pieza con capas desplazadas a izquierda y derecha sobre la plataforma. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Diagnosing-a-print-failure/ |
| `mant-error-calentador` | Pantalla con el mensaje HEATER ERROR: el calentador no llevó la resina a 30 °C; botones Abort y Retry. | Generación Form 3 | 25 | https://formlabs.com/support/Form-3-error-messages/ |
| `mant-error-dispensado` | Pantalla con el mensaje DISPENSE ERROR: cartucho vacío o atascado; pide comprobar la válvula de mordida y la tapa de ventilación. Botones Abort, Continue y Retry. | Generación Form 3 | 27 | https://formlabs.com/support/Form-3-error-messages/ |
| `mant-error-motores` | Pantalla con el mensaje MOTORS JAMMED: retirar obstrucciones de la plataforma y del tanque; botones Abort y Retry. | Generación Form 3 | 27 | https://formlabs.com/support/Form-3-error-messages/ |
| `mant-error-sensor-nivel` | Pantalla con el mensaje RESIN LEVEL SENSOR ERROR, que remite al soporte de Formlabs; botones Abort y Retry. | Generación Form 3 | 25 | https://formlabs.com/support/Form-3-error-messages/ |
| `mant-exterior-impresora` | Form 3 con la cubierta cerrada y la pantalla en «Ready to Print». | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-filtrado-raspado` | Resina de un tanque de la Form 3 empujada con la espátula a través de un filtro de pintura suspendido en un soporte de anillo sobre un recipiente opaco. | Generación Form 3 | 25, 29 | https://formlabs.com/support/Resin-Filtration/ |
| `mant-filtrado-suministros` | Material para filtrar la resina: soporte de anillo con filtro de pintura sobre un recipiente opaco, tanque de la Form 3, su tapa y la herramienta del tanque. | Generación Form 3 | 25, 29 | https://formlabs.com/support/Resin-Filtration/ |
| `mant-flotador` | Flotador del tanque con su contrapeso de aluminio, que pasa frente a la placa LevelSense para medir el nivel de resina (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-form-wash-tapa-interna` | Form Wash (1.ª gen.): tapa interna bien asentada sobre la placa de bisagra de la tapa externa, señalada con flechas azules. | Form Wash (1.ª gen.) | 25, 27 | https://formlabs.com/support/troubleshooting-the-form-wash-v1/ |
| `mant-form-wash-v2-hidrometro` | Dibujo de los componentes del hidrómetro de la Form Wash, con referencias A–F. | Form Wash (2.ª gen.) | 25 | https://formlabs.com/support/Receiving-and-setting-up-the-Form-Wash-V2/ |
| `mant-herramienta-tanque` | Herramienta del tanque de la generación Form 3 montada. | Generación Form 3 | 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-herramienta-tanque-separada` | Herramienta del tanque de la generación Form 3 separada en sus dos piezas. | Generación Form 3 | 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-husillo-x` | Cavidad de la impresora sin la LPU: husillo del eje X, carril, carro con el cable plano y rieles del soporte del tanque (glosario oficial). Vista con piezas retiradas (glosario oficial): solo para identificar el componente; ese desmontaje es tarea del servicio especializado. | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-husillo-x-grasa` | Aplicación de grasa nueva en el husillo del eje X con el aplicador impreso de Formlabs. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-and-lubricating-the-X-axis-lead-screw-Form-3-generation/ |
| `mant-husillo-x-herramienta` | Herramienta de limpieza de rosca colocada sobre el husillo del eje X, con una flecha indicativa. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-and-lubricating-the-X-axis-lead-screw-Form-3-generation/ |
| `mant-husillo-z` | Husillo del eje Z en la torre Z, con la rejilla de ventilación a la izquierda y el alojamiento del cartucho a la derecha (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-imanes-interbloqueo` | Cubierta abierta con los imanes del interbloqueo marcados en rojo en las esquinas superiores (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-levelsense` | Pared posterior del soporte del tanque, donde se encuentran la placa LevelSense (sensor de nivel) y los contactos del tanque. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-lpu-carcasa` | Carcasa de la LPU en su alojamiento derecho, con el ventilador y el husillo del eje X (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-lpu-posicion-mantenimiento` | Form 3 con la cubierta abierta y sin consumibles, con la LPU en posición de mantenimiento en el centro de la cavidad. | Generación Form 3 | 25 | https://formlabs.com/support/Replacing-the-Form-3-roller-holder-optical-window-assembly/ |
| `mant-malla-limpieza` | Malla de limpieza curada levantada del fondo de un tanque de la Form 3 con guantes. | Generación Form 3 | 29 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `mant-menu-motor-moves` | Pantalla MOTOR MOVES: barrido y movimiento a izquierda y derecha del eje X, barrido del eje Z, Stop y Done. | Generación Form 3 (pantalla común a Form 3 y Form 3L) | 6, 25 | https://formlabs.com/support/Using-the-motor-movement-menu-SLA/ |
| `mant-mezclador-asentado` | Tanque de la Form 3 vacío con el mezclador en su posición de reposo. | Generación Form 3 | 25, 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-mezclador-desacoplado` | Tanque de la Form 3 vacío con el mezclador desacoplado y atravesado en el centro. | Generación Form 3 | 25, 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-pelicula-inferior` | Limpieza de la cara inferior de la película de un tanque invertido con un PEC*PAD, con guantes. | Generación Form 3 | 25 | https://formlabs.com/support/Inspecting-and-cleaning-resin-tanks-Form-3/ |
| `mant-pinza-resina` | Herramienta del tanque usada como pinza para sujetar un fragmento curado en la resina de un tanque de la Form 3. | Generación Form 3 | 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-portarrodillos` | Portarrodillos sobre el bastidor de la LPU: ventana óptica en el centro y rodillos a ambos lados. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-puertos-traseros` | Panel posterior: puertos Ethernet y USB, etiqueta de serie, placa de características «Form 3» (100–240 V, 50/60 Hz, 2.5 A) y toma de alimentación. | Generación Form 3 (etiqueta «Form 3») | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-raspado-resina` | Raspado de resina curada del fondo del tanque con la herramienta del tanque. | Generación Form 3 | 29 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `mant-sensor-plataforma` | Carro de la plataforma con el émbolo de detección de la plataforma marcado en rojo. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Build-platform-not-detected-Form-3/ |
| `mant-suministros-limpieza` | Suministros recomendados por Formlabs para limpiar la impresora: frasco lavador, papel absorbente, bastoncillos, guantes, destornillador, llave Allen, Super Lube, PEC*PAD, jeringa y Novus 1. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-torre-z` | Frente de la torre Z: husillo Z, rejilla de ventilación, alojamiento del cartucho, contactos del tanque y carril del eje X. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-After-a-Resin-Spill-Form3/ |
| `mant-ventana-iluminacion` | Ventana óptica iluminada en ángulo con la linterna de un teléfono para detectar polvo o manchas. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `mant-ventana-limpieza-ipa` | Limpieza de la ventana óptica con un paño de limpieza, con guantes. | Generación Form 3 | 25, 27 | https://formlabs.com/support/Cleaning-after-an-extensive-resin-spill-Form-3-Form-3B/ |
| `mant-ventana-limpieza-seca` | Limpieza en seco de la ventana óptica con un PEC*PAD. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `mant-ventana-optica` | Primer plano del portarrodillos con la ventana óptica marcada en rojo (glosario oficial). | Generación Form 3 | 25 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `mant-ventana-posicion-mantenimiento` | Form 3 con la cubierta abierta y sin consumibles, con la LPU en posición de mantenimiento en el centro de la cavidad. | Generación Form 3 | 25 | https://formlabs.com/support/Cleaning-the-Glass-Optical-Window-Form3/ |
| `mant-vida-tanque-pantalla` | Pantalla TANK LIFETIME: porcentaje de vida (7 %), días con resina (5/75) y horas impresas (4/250). | Generación Form 3 | 25 | https://formlabs.com/support/Resin-tank-lifetime-Form-3-Form-3B/ |

### Fotografias/Materiales (31)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-pieza-claridad-form3plus` | Dos piezas transparentes de Clear Resin con canales internos, impresas en la Form 3+, que muestran la mejora de transparencia. | Form 3+ | 1 | https://formlabs.com/blog/form-3-plus-improvements/ |
| `eq-pieza-detalle-form3` | Modelo de ala con plumas muy detalladas impreso en la Form 3, junto a una moneda como referencia de tamaño. | Form 3 | 1 | https://formlabs.com/blog/introducing-form-3-form-3l-low-force-stereolithography/ |
| `eq-pieza-form2-vs-form3plus` | Dos piezas transparentes con canales internos y un calibre digital, en el artículo que compara la Form 2 y la Form 3+. | Form 2 y Form 3+ (comparación de piezas) | 1 | https://formlabs.com/blog/form-3-form-2-3d-printer-comparison/ |
| `mat-alumina-4n-muestra` | Pieza cerámica de Alumina 4N. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/ceramic-alumina-4n-resin/ |
| `mat-black-v41-muestra` | Pieza de muestra impresa en Black Resin V4.1. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/black-resin-v4-1/ |
| `mat-castable-wax-muestra` | Anillo impreso en Castable Wax Resin (color morado). | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/castable-wax-resin/ |
| `mat-clear-cast-muestra` | Patrón de fundición transparente impreso en Clear Cast Resin junto a la pieza metálica fundida. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/clear-cast-resin/ |
| `mat-clear-v41-muestra` | Pieza de muestra transparente impresa en Clear Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/clear-resin-v4-1/ |
| `mat-color-kit-muestra` | Pieza de muestra impresa con Color Base Resin pigmentada (Color Kit). | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/color-base-resin/ |
| `mat-draft-muestra` | Pieza de muestra impresa en Draft Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/draft-v2-resin/ |
| `mat-durable-muestra` | Pieza de muestra impresa en Durable Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/durable-resin/ |
| `mat-esd-muestra` | Pieza de muestra impresa en ESD Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/esd-resin/ |
| `mat-flexible-50a-muestra` | Pieza de muestra impresa en Flexible 50A Resin (antes Elastic 50A). | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/flexible-50a-resin/ |
| `mat-flexible-80a-muestra` | Pieza de muestra impresa en Flexible 80A Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/flexible-80a-resin-v1/ |
| `mat-fr-carcasas` | Tres carcasas y bases para equipos electrónicos impresas en Flame Retardant Resin por un cliente de Formlabs; superficie mate y gris claro. Según el texto alternativo del blog oficial, impresas en la Form 3+. | Form 3+ (piezas impresas, según el texto alternativo del blog oficial) | 14 | https://formlabs.com/blog/flame-retardant-resin-3d-printing/ |
| `mat-fr-conectores` | Dos conectores impresos en Flame Retardant Resin, con el texto en relieve «formlabs Flame Retardant Resin»; color gris claro. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12, 14 | https://formlabs.com/products/flame-retardant-resin/ |
| `mat-fr-conectores-form3plus` | Conectores y carcasas de conector impresos en Flame Retardant Resin (gris claro), dos de ellos con contactos y cables montados. Según el texto alternativo del blog oficial, son piezas impresas en la Form 3+. | Form 3+ (piezas impresas, según el texto alternativo del blog oficial) | 14 | https://formlabs.com/blog/flame-retardant-resin-3d-printing/ |
| `mat-fr-soporte-roscado` | Montaje de un ventilador con tornillos en un soporte de calentador impreso en Flame Retardant Resin: la pieza admite roscado y montaje en conjuntos funcionales. | Muestra de material (blog oficial; la imagen no identifica la impresora) | 14 | https://formlabs.com/blog/flame-retardant-resin-3d-printing/ |
| `mat-fr-taladrado` | Taladrado de una pieza impresa en Flame Retardant Resin: el material admite taladrado, roscado y recorte (imagen pequeña, 512 px). | Generación Form 3 (artículo de soporte) | 14 | https://formlabs.com/support/Using-Flame-Retardant-Resin/ |
| `mat-grey-pro-muestra` | Pieza de muestra impresa en Grey Pro Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12, 13 | https://formlabs.com/products/grey-pro-resin/ |
| `mat-grey-pro-piezas-form3` | Conectores impresos en Grey Pro Resin con el relieve «Form 3», sobre fondo naranja. | Generación Form 3 (piezas impresas) | 13 | https://formlabs.com/products/grey-pro-resin/ |
| `mat-grey-v41-muestra` | Pieza de muestra (empuñadura) impresa en Grey Resin V4.1: superficie gris mate y opaca. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12, 13 | https://formlabs.com/products/grey-resin-v4-1/ |
| `mat-grey-v41-piezas` | Conjunto de piezas impresas en Grey Resin (empuñadura, carcasa y engranajes). El archivo de Formlabs las identifica como Grey V4.1; se publica en la página de Grey Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 13 | https://formlabs.com/products/grey-resin/ |
| `mat-high-temp-muestra` | Pieza de muestra impresa en High Temp Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/high-temp-resin/ |
| `mat-model-v3-muestra` | Modelo dental impreso en Model Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/model-resin/ |
| `mat-rigid-10k-muestra` | Pieza de muestra impresa en Rigid 10K Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/rigid-10k-resin/ |
| `mat-rigid-4000-muestra` | Pieza de muestra impresa en Rigid 4000 Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/rigid-4000-resin/ |
| `mat-silicone-40a-muestra` | Pieza de muestra impresa en Silicone 40A Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/silicone-40a-resin/ |
| `mat-tough-1500-muestra` | Pieza de muestra impresa en Tough 1500 Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/tough-1500-resin-v1/ |
| `mat-tough-2000-muestra` | Pieza de muestra impresa en Tough 2000 Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/tough-2000-resin-v1/ |
| `mat-white-v41-muestra` | Modelo de caja torácica impreso en White Resin. | Muestra de material (imagen de la página de producto de formlabs.com; no identifica impresora) | 12 | https://formlabs.com/products/white-resin-v4-1/ |

### Fotografias/Mezclador (11)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-gl-compartimento-mezclador` | Compartimento del mezclador en el lateral del tanque de resina. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-flotador` | Flotador articulado con su contrapeso, unido al compartimento del mezclador. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-mezclador` | Mezclador del tanque: barra negra con espátulas flexibles y brazos de acople. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-mezclador-instalado` | Tanque de resina con el mezclador asentado. | Generación Form 3 | 3 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-mezclador-orientado` | Tanque de resina con el mezclador bien orientado pero todavía sin asentar. | Generación Form 3 |  | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-mezclador-compartimento` | Compartimento del mezclador en el lado izquierdo del tanque, que aloja el flotador. | Generación Form 3 | 9 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-mezclador-desacoplado` | Mezclador desplazado de su posición de reposo tras una impresión fallida: hay que reasentarlo antes de imprimir. | Generación Form 3 | 9 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-mezclador-glosario` | Mezclador de la generación Form 3, con sus brazos flexibles e imanes (glosario oficial). | Generación Form 3 | 9 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-mezclador-instalado` | Mezclador en su posición de reposo, a la izquierda, junto al compartimento, tras encajar con un clic. | Generación Form 3 | 9 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-mezclador-orientacion` | Mezclador (Mixer) con la línea que indica la orientación: brazos flexibles hacia arriba y hacia el compartimento del mezclador. | Generación Form 3 | 9 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-mezclador-orientado` | Mezclador colocado en el tanque con la orientación correcta antes de deslizarlo a su posición. | Generación Form 3 | 9 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |

### Fotografias/Pantalla (26)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-gl-pantalla-tactil` | Carcasa frontal con la pantalla táctil en la pantalla de inicio «Ready to Print». | Generación Form 3 | 3, 6 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-pantalla-ahorro-energia` | Pantalla POWER SAVING con las opciones «Sleep Now» y «Sleep Timer» (en «Never»). | Form 3/Form 3L (interfaz de pantalla) | 6, 19 | https://formlabs.com/support/Turning-off-a-Formlabs-SLA-printer/ |
| `eq-pantalla-ajuste-fino-z` | Pantalla Z AXIS FINE TUNING (paso 3 de 3) con el desplazamiento Z (0 µm) y los botones − y +. | Generación Form 3 (artículo para impresoras LFS) | 24 | https://formlabs.com/support/Fine-Tuning-Formlabs-LFS-printers/ |
| `eq-pantalla-aviso-listo` | Notificación «The Printer is Ready to Print»: el siguiente trabajo de Grey V4 puede empezar automáticamente. | Form 3 (interfaz de pantalla de la generación Form 3) | 6, 19 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-borrar-listo` | Pantalla de estado (FORM 3, READY TO PRINT) con el botón «Clear Ready to Print». | Form 3 (interfaz de pantalla de la generación Form 3) | 6, 19 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-boton-listo` | Pantalla de estado (FORM 3, IDLE) con el botón «Make Ready to Print». | Form 3 (interfaz de pantalla de la generación Form 3) | 6, 19 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-cola-local` | Cola local (LOCAL QUEUE) con el estado READY TO PRINT y varios trabajos en la lista. | Form 3 (interfaz de pantalla de la generación Form 3); sin confirmar | 6 |  |
| `eq-pantalla-cola-trabajos` | Lista LOCAL QUEUE con el interruptor «Print All» y dos trabajos. | Form 3 (interfaz de pantalla de la generación Form 3); sin confirmar | 6, 19 |  |
| `eq-pantalla-confirmar-plataforma` | Pantalla CONFIRM BUILD PLATFORM: pregunta si la plataforma está limpia, con los botones «No, it's dirty» y «Yes, it's ready». | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-cuenta-atras` | Pantalla NEXT PRINT STARTS IN con la cuenta atrás del inicio automático y el botón Cancel. | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-error-inicio` | Mensaje ERROR «An unknown error was detected during printer initialization» con los botones Cancel y Accept. | Form 3 (interfaz de pantalla de la generación Form 3); sin confirmar | 6, 31 |  |
| `eq-pantalla-estado-listo` | Pantalla de estado (FORM 3, READY TO PRINT) con el cartucho, la plataforma y el tanque detectados. | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-firmware` | Pantalla FIRMWARE UPDATE (paso 1 de 3): «Press 'Install' to start the update process». | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Updating-firmware-SLA/ |
| `eq-pantalla-impresora-nivelada` | Pantalla «Level printer» del asistente (paso 5 de 11) con el punto central en verde: «The printer is level». | Form 4 (interfaz de pantalla de la generación Form 4) | 5 | https://formlabs.com/support/Leveling-Formlabs-SLA-printers/ |
| `eq-pantalla-inicio-confirmar-plataforma` | Pantalla de estado (FORM 3, IDLE) con la plataforma en naranja y el aviso «Confirm contents». | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-nivelacion-form3` | Pantalla LEVELING de la generación Form 3: el punto está en el centro de los anillos y los cuatro puntos son azules, lo que indica que la impresora está nivelada (botones Back y Done). | Generación Form 3 (interfaz compartida con la Form 2) | 5 | https://formlabs.com/support/Leveling-Formlabs-SLA-printers/ |
| `eq-pantalla-nivelar-aviso` | Pantalla «Level printer» del asistente (paso 5 de 11) que pide deslizar el disco de nivelación hasta el pie resaltado y girarlo. | Form 4 (interfaz de pantalla de la generación Form 4) | 5 | https://formlabs.com/support/Leveling-Formlabs-SLA-printers/ |
| `eq-pantalla-plataforma-insertada` | Notificación «Build Platform Inserted» que pregunta si la plataforma está lista para la siguiente impresión. | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `eq-pantalla-retirar-piezas` | Pantalla de estado (FORM 3, IDLE) con la plataforma en rojo y el aviso «Remove parts». | Form 3 (interfaz de pantalla de la generación Form 3) | 6 | https://formlabs.com/support/Starting-a-remote-print/ |
| `res-tanque-programacion-pantalla` | Pantalla de estado: cartucho, plataforma y tanque reconocidos; tanque programado con el mismo material que el cartucho (Grey V3). | Generación Form 3 | 8, 11 | https://formlabs.com/support/Priming-and-inserting-a-resin-tank-for-the-first-time/ |
| `res-tanque-reprogramar-completo` | Pantalla TANK REPROGRAMMING COMPLETE, paso 4 de 4: confirma el material para el que quedó programado el tanque (en el ejemplo, Black V4) y el botón Done. | Generación Form 3 | 11 | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ |
| `res-tanque-reprogramar-confirmar` | Pantalla CONFIRM TANK REPROGRAMMING, paso 3 de 4: confirmación del cambio de material del tanque. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ |
| `res-tanque-reprogramar-pantalla` | Pantalla REPROGRAM TANK, paso 1 de 4: advierte que el tanque debe estar bien limpio antes de continuar. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ |
| `res-tanque-reprogramar-seleccionar` | Pantalla SELECT TARGET RESIN, paso 2 de 4: lista de materiales; el actual aparece marcado «(Current)» con su versión y los no permitidos se muestran atenuados. | Generación Form 3 | 11 | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ |
| `res-tanque-reprogramar-sin-avisos` | Pantalla NO LIFETIME WARNINGS, paso 3 de 4: al reprogramar un tanque V2.1 a una resina de otra categoría de vida, la impresora deja de mostrar advertencias de vida del tanque. | Generación Form 3 | 11 | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ |
| `res-tanque-vida-pantalla` | Pantalla TANK LIFETIME: porcentaje de vida, días con resina (5/75) y horas impresas (4/250) de un tanque V2 usado con una resina agresiva. | Generación Form 3 | 8 | https://formlabs.com/support/Resin-tank-lifetime-Form-3-Form-3B/ |

### Fotografias/Plataforma (43)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-gl-carril-plataforma` | Render del carril de la plataforma (resaltado en azul) en la torre Z. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-cierre-plataforma` | Render de la palanca de cierre de la plataforma (resaltada en azul) sobre el carril. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-plataforma` | Render de la plataforma de impresión con su asa superior. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-sensor-plataforma` | Carril de la plataforma en la torre Z con el sensor de la plataforma marcado con un círculo rojo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-tornillos-cierre` | Render del carril con los tres tornillos de regulación del cierre marcados con un círculo rojo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `pos-finish-kit` | Finish Kit de la generación Form 3: estación de enjuague con dos cubetas, soporte (jig) para la plataforma, bandeja de acabado y herramientas (espátula, herramienta para retirar piezas, alicates de corte, pinzas). | Generación Form 3 | 20, 21 | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `pos-finish-kit-jig-colocar` | Uso del soporte (jig) del Finish Kit: con la impresión hacia arriba, empuje la plataforma sobre el soporte hasta que quede firme (1) y sujétela por el borde para trabajar (2). | Generación Form 3 | 20 | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `pos-plataforma-limpieza-ipa` | Limpieza de la plataforma de aluminio con IPA de una botella de enjuague y papel absorbente, con guantes de nitrilo. | Generación Form 3 | 20 | https://formlabs.com/support/SLA-basic-finishing/ |
| `pos-soportes-alicates` | Corte de soportes con alicates de corte al ras, con la cara plana de la cuchilla hacia la pieza y cerca de la superficie. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-alicates-ajuste` | Alicates de corte colocados en un punto de contacto de difícil acceso; la pieza se sujeta con la mano enguantada. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-cuchilla` | Separación de soportes con cuchilla de precisión en una zona donde el acabado superficial es importante. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-de-fuera-adentro` | Retirada de soportes trabajando desde los bordes exteriores hacia el interior en una pieza de resina gris. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-detalles-finos` | Pieza con detalles finos soportados: los elementos delicados pueden romperse si los soportes se arrancan sin cuidado. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-pelar` | Desprendimiento manual de los soportes; método rápido que deja marcas más visibles, solo para piezas cuyo acabado no es crítico. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-pinzas` | Retirada de soportes pequeños con pinzas en una pieza de tamaño reducido. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `pos-soportes-romper-balsa` | La balsa (raft) se divide en secciones antes de retirar los soportes restantes. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Advanced-Support-Removal-Techniques/ |
| `res-bp2-alineada` | Build Platform 2 correctamente ensamblada: superficie plana y alineada con el cuerpo. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-alinear` | Montaje: alinear el borde de la superficie con el canal de alineación de los imanes del cuerpo. | Generación Form 3 | 10 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ |
| `res-bp2-balsas-superpuestas` | Balsas superpuestas para piezas pequeñas (de 3 cm o menos) en la Build Platform 2. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-componentes` | Cuerpo y superficie de impresión de la Build Platform 2 separados para lavarlos al cambiar de resina. | Generación Form 3 | 10, 11 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ |
| `res-bp2-desalineada` | Build Platform 2 mal ensamblada: superficie desalineada; no debe usarse así. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-esquema` | Esquema de la Build Platform 2: cuerpo, superficie de impresión magnética, paletas de liberación y varillas de alineación. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-girar` | Montaje: girar la superficie hacia abajo sobre el cuerpo y apretar las paletas para asentar las varillas. | Generación Form 3 | 10 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ |
| `res-bp2-levantar-lado` | Desmontaje de la superficie de la Build Platform 2: levantar un lado por la paleta. | Generación Form 3 | 10, 11 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ |
| `res-bp2-levantar-superficie` | Desmontaje de la superficie: empujar ambas paletas hacia arriba y retirar la superficie del cuerpo. | Generación Form 3 | 10, 11 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ |
| `res-bp2-orientacion-paralela` | Orientación recomendada de las piezas en la Build Platform 2: paralelas al frente de la plataforma. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-retirar-1` | Retirada de piezas con liberación rápida, paso 1: sostener la plataforma con la superficie de impresión hacia abajo. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-retirar-2` | Retirada de piezas con liberación rápida, paso 2: presionar una paleta hacia dentro para flexionar la superficie. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-retirar-3` | Retirada de piezas con liberación rápida, paso 3: presionar la segunda paleta para terminar de liberar las piezas. | Generación Form 3 | 10 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ |
| `res-bp2-tornillo-asa` | Ubicación del tornillo del asa de la Build Platform 2 (llave hexagonal de 2 mm). | Generación Form 3 | 10 | https://formlabs.com/support/Replacing-the-build-platform-handle-Form-2-and-Form-3-generation/ |
| `res-finishkit-componentes` | Componentes del Finish Kit: incluye la herramienta de retirada de piezas, las pinzas y el soporte para la plataforma (ilustración). | Generación Form 3 | 10 | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `res-plataforma-acero-inox` | Stainless Steel Build Platform (plataforma de acero inoxidable) para resinas que la exigen. | Generación Form 3 | 10 | https://formlabs.com/products/stainless-steel-build-platform-v2/ |
| `res-plataforma-asa` | Asa de la plataforma de impresión estándar fijada con tornillos Phillips. | Generación Form 3 | 10 | https://formlabs.com/support/Replacing-the-build-platform-handle-Form-2-and-Form-3-generation/ |
| `res-plataforma-asa-grieta` | Asa de plataforma agrietada: se debe sustituir el asa. | Generación Form 3 | 10 | https://formlabs.com/support/Replacing-your-build-platform/ |
| `res-plataforma-asa-separada` | Asa de plataforma separada del cuerpo: se debe sustituir el asa. | Generación Form 3 | 10 | https://formlabs.com/support/Replacing-your-build-platform/ |
| `res-plataforma-carro` | Carro (carriage) del eje Z donde se inserta la plataforma. | Generación Form 3 | 10 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-plataforma-glosario` | Plataforma de impresión (Build Platform) de aluminio de la generación Form 3 (render del glosario). | Generación Form 3 | 10 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-plataforma-lijada` | Lijado oficial de una plataforma de aluminio muy rayada, en ambas direcciones y sobre toda la superficie. | Generación Form 3 | 10 | https://formlabs.com/support/Replacing-your-build-platform/ |
| `res-plataforma-palanca` | Cierre de la plataforma (platform lock): palanca del carro que fija la plataforma. | Generación Form 3 | 10 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-plataforma-sensor` | Sensor de la plataforma, que detecta si la plataforma está insertada. | Generación Form 3 | 10 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-plataforma-soporte-jig` | Plataforma colocada en el soporte (jig) del Finish Kit para retirar piezas con seguridad (ilustración). | Generación Form 3 | 10 | https://formlabs.com/support/Setting-up-and-using-the-Finish-Kit-Form-3-generation/ |
| `res-plataforma-superficie` | Superficie de una plataforma de aluminio con rayaduras de uso antes del lijado. | Generación Form 3 | 10 | https://formlabs.com/support/Removing-parts-from-the-build-platform/ |
| `res-plataforma-superficie-lijada` | Superficie de la misma plataforma de aluminio después del lijado uniforme. | Generación Form 3 | 10 | https://formlabs.com/support/Removing-parts-from-the-build-platform/ |

### Fotografias/Seguridad (5)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `pos-acabado-imprimacion` | Aplicación de la primera capa fina de imprimación en aerosol sobre una pieza montada en una varilla, con guantes. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Priming-Prints/ |
| `pos-acabado-lijado-1` | Lijado en seco de las marcas de soporte, primera etapa (grano grueso), con guantes de nitrilo. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Removing-Support-Marks/ |
| `pos-acabado-lijado-2` | Lijado en seco, etapa siguiente: la superficie se iguala y el polvo de lijado se acumula en el papel. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Removing-Support-Marks/ |
| `pos-acabado-lijado-humedo` | Lijado en húmedo de las marcas de soporte; el líquido reduce el polvo en suspensión. | Genérico (SLA Formlabs) | 23, 4 | https://formlabs.com/support/Removing-Support-Marks/ |
| `pos-acabado-marcas-soporte` | Marcas de soporte (pequeños relieves) que quedan en la superficie después de cortar los soportes. | Genérico (SLA Formlabs) | 23 | https://formlabs.com/support/Removing-Support-Marks/ |

### Fotografias/Tanque (55)

| Id | Descripción | Modelo | Capítulos | Página de origen |
|---|---|---|---|---|
| `eq-gl-asas-tanque` | Manos con guantes que sujetan el tanque de resina por sus asas sobre su contenedor. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-canaleta-tanque` | Detalle de la canaleta del tanque de resina, por donde entra la resina del cartucho. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-chip-tanque` | Chip de identificación del tanque, con contactos dorados, en la parte inferior del marco. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-contactos-tanque` | Contactos de detección del tanque en la parte posterior izquierda del soporte del tanque. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-contenedor-tanque` | Contenedor del tanque con tapa naranja e instrucciones impresas. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-pelicula-tanque` | Tanque de resina visto desde arriba, con la película del fondo enmarcada en negro. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-soporte-tanque` | Cavidad del soporte del tanque con la LPU retirada: raíles laterales, husillo del eje X y cable plano de la LPU. Imagen del glosario oficial de Formlabs con piezas retiradas: sirve solo para identificar el componente; ese desmontaje es tarea del servicio especializado y el operador no debe realizarlo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-tanque` | Tanque de resina vacío, con la película transparente en el fondo. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-gl-tensor-pelicula` | Lateral del soporte del tanque, bajo la carcasa superior, donde se aloja el tensor de la película. | Generación Form 3 | 3 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `eq-soporte-tanque-rieles` | Cavidad sin tanque: raíles del soporte del tanque, contactos del tanque (izquierda), husillo del eje X y bastidor de la LPU con su ventilador (derecha). | Generación Form 3 | 3 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-tanque-asentado` | Tanque de resina asentado en el soporte, delante de la torre Z (cubierta abierta). | Generación Form 3 |  | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `eq-tanque-riel` | Tanque de resina visto de frente: sus paredes laterales encajan en los raíles del soporte. | Generación Form 3 |  | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-filtrado-materiales` | Materiales para filtrar resina: soporte de anillo, filtro de pintura fino (190 µm), recipiente opaco, espátula de plástico y tanque. | Generación Form 3 | 8 | https://formlabs.com/support/Resin-Filtration/ |
| `res-filtrado-raspado` | Vertido de la resina del tanque por la canaleta hacia el filtro, mientras se arrastra suavemente con una espátula de plástico. | Generación Form 3 | 8 | https://formlabs.com/support/Resin-Filtration/ |
| `res-filtrado-retorno` | Retorno de la resina filtrada al tanque desde el recipiente opaco (nunca al cartucho). | Generación Form 3 | 8 | https://formlabs.com/support/Resin-Filtration/ |
| `res-malla-paso1` | Malla de limpieza, paso 1: colocar la herramienta en el lado derecho, opuesto al mezclador, cerca del centro. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `res-malla-paso2` | Malla de limpieza, paso 2: deslizar el borde inferior de la herramienta bajo la malla curada aplicando presión. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `res-malla-paso3` | Malla de limpieza, paso 3: avanzar con la herramienta más allá de la mitad de la malla. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `res-malla-paso4` | Malla de limpieza, paso 4: levantar el mango para despegar la malla curada, que arrastra los fragmentos. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `res-malla-preparacion` | Tanque en su estuche y herramienta para el tanque preparados para retirar la malla de limpieza (Cleaning Mesh). | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ |
| `res-tanque-acoplamiento-optico` | Acoplamiento óptico: la capa superior está perforada y hay resina entre las capas (mancha transparente). Desechar el tanque de inmediato. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-asas` | Manipulación del tanque por las asas, con guantes de nitrilo y en posición nivelada. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-caja-v2` | Caja de envío de un tanque reciente, que funciona también como estuche de almacenamiento. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Storing-resin-tanks-Form-3/ |
| `res-tanque-canaleta` | Canaleta (spout) del tanque, por donde se vierte la resina al filtrar o vaciar. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-cara-inferior` | Limpieza de la cara inferior (exterior) de la película con un paño PEC*PAD y una pequeña cantidad de alcohol isopropílico, con el tanque vacío y boca abajo. | Generación Form 3 | 8 | https://formlabs.com/support/Inspecting-and-cleaning-resin-tanks-Form-3/ |
| `res-tanque-chip-glosario` | Chip de identificación del tanque en el marco, que la impresora lee mediante sus contactos de resorte. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-cinta-vhb-desgarro` | Desgarros en la cinta VHB del borde de la película (círculos rojos). Desechar el tanque. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-cinta-vhb-separacion` | Separación de la cinta VHB en el borde de la película. Desechar el tanque y limpiar cualquier derrame. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-contactos` | Contactos de resorte (spring fingers) de la impresora que leen el chip del tanque, en la pared posterior izquierda del soporte. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-desecho-limpieza` | Retirada de los restos de resina del interior de un tanque vacío antes de desecharlo. | Generación Form 3 | 8 | https://formlabs.com/support/Disposing-of-resin-tanks/ |
| `res-tanque-estuche-abierto` | Tanque colocado en la base de su estuche, listo para cerrarse con la tapa. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Storing-resin-tanks-Form-3/ |
| `res-tanque-estuche-cerrado` | Tanque guardado en su estuche con la tapa naranja que bloquea la luz. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Storing-resin-tanks-Form-3/ |
| `res-tanque-flotador` | Flotador del compartimento del mezclador, que el sensor LevelSense usa para medir el nivel de resina. | Generación Form 3 | 8, 9 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-glosario` | Tanque de resina de la generación Form 3 (glosario oficial). | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-herramienta` | Herramienta para el tanque (Tank Tool) de plástico, ensamblada: es la única herramienta autorizada para tocar la película. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-herramienta-separada` | Las dos piezas de la herramienta para el tanque separadas; la pieza inferior se usa como rasqueta de borde redondeado. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-instalado` | Tanque de resina instalado en la impresora, con la cubierta abierta. | Generación Form 3 | 8, 11 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-tanque-pelicula` | Película flexible de doble capa en el fondo del tanque, con su marco; a la izquierda se ve el chip de identificación. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-pelicula-desprendida` | Película desprendida del marco por fallo de la cinta VHB. Desechar el tanque. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-pelicula-interior` | Tanque con el mezclador instalado, visto desde arriba: superficie interior de la película que se inspecciona antes de cada impresión. | Generación Form 3 | 8 | https://formlabs.com/support/Inspecting-and-cleaning-resin-tanks-Form-3/ |
| `res-tanque-perforacion-inferior` | Perforación vista desde la cara inferior de la película (ampliación). Desechar el tanque. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-perforacion-superior` | Perforación vista desde arriba, con resina curada y burbujas alrededor (ampliación). Desechar el tanque. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-pinza-1` | Uso de la herramienta como pinza: unir las dos piezas para sujetar el fragmento. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-pinza-2` | Sujeción del fragmento curado con la herramienta en modo pinza, sin presionar la película. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-pinza-3` | Extracción del fragmento fuera del tanque con la herramienta en modo pinza. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-pulido-1` | Pulido de la película (círculo): desgaste normal que no obliga a sustituir el tanque si no afecta la calidad. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-pulido-2` | Zona pulida y opaca en la película (círculo), desgaste normal por uso repetido. | Generación Form 3 | 8 | https://formlabs.com/support/LFS-resin-tank-damage-and-wear/ |
| `res-tanque-raspado-1` | Limpieza tras impresión fallida, paso 1: apoyar el lado largo de la herramienta en la película junto a la pared del tanque. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-raspado-2` | Limpieza tras impresión fallida, paso 2: deslizar la herramienta lateralmente sobre la película con presión moderada. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-raspado-3` | Limpieza tras impresión fallida, paso 3: girar la herramienta para levantar el fragmento curado despegado. | Generación Form 3 | 8 | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ |
| `res-tanque-rieles` | Instalación: paredes laterales del tanque alineadas con los raíles del soporte del tanque; las paredes delantera y trasera quedan por encima de los raíles. | Generación Form 3 | 8 | https://formlabs.com/support/Setting-Up-Your-Form-3/ |
| `res-tanque-soporte-rieles` | Soporte del tanque (tank carrier) con sus raíles, dentro de la impresora, sin tanque instalado. | Generación Form 3 | 8 | https://formlabs.com/support/Product-glossary-Form-3/ |
| `res-tanque-v2-etiqueta` | Identificación de un tanque V2: etiqueta «V2» en la parte posterior izquierda, encima del chip de identificación (ampliación). | Generación Form 3 | 8 | https://formlabs.com/support/Understanding-the-different-types-of-resin-tanks-Form-3/ |
| `res-tanque-v21-etiqueta` | Identificación de un tanque V2.1: pequeña etiqueta «V2.1» en la parte posterior izquierda, encima del chip de identificación (círculo). | Generación Form 3 | 8 | https://formlabs.com/support/Understanding-the-different-types-of-resin-tanks-Form-3/ |
| `res-tanque-v21-producto` | Form 3 Resin Tank V2.1 nuevo, con el mezclador colocado y la etiqueta azul de protección (imagen de la tienda oficial). | Generación Form 3 | 8 | https://formlabs.com/products/form-3-resin-tank/ |

## Vídeos

| Título | Canal | Duración | Capítulos | URL |
|---|---|---|---|---|
| Presentación de la Form 3+ y la Form 3B+ | Formlabs | 1:11 | 1, 2 | https://www.youtube.com/watch?v=s94KgsbGmzc |
| Dentro de la Form 3 y la Form 3L: análisis a fondo | Formlabs | 1:43 | 1, 3 | https://www.youtube.com/watch?v=dLIRAkXa6t8 |
| Desembalaje de la Form 3/3B/3+ \| Formación inicial Form 3/B/L | Formlabs Support | 1:23 | 5 | https://www.youtube.com/watch?v=lUb1Xf_6xCM |
| Preparación del espacio de trabajo para la Form 3, Form 3B y Form 3+ \| Instalación de la impresora SLA | Formlabs Support | 1:49 | 4, 5 | https://www.youtube.com/watch?v=jFG0LQvNNak |
| Cómo instalar la Form 3, Form 3B o Form 3+ \| Formación inicial | Formlabs Support | 7:07 | 5, 6, 8, 10, 32 | https://www.youtube.com/watch?v=KDpt5CWhqng |
| Iniciar una impresión con PreForm \| Formación inicial Form 3/B/L | Formlabs Support | 2:21 | 5, 15, 16, 19 | https://www.youtube.com/watch?v=6CKAhNmYK8M |
| El flujo de trabajo completo de la Form 3+ | Formlabs | 19:08 | 10, 19, 21, 22 | https://www.youtube.com/watch?v=CZa7al9XLKY |
| Flujo de trabajo completo de la Form 3+ en 6 minutos | EACPDS | 6:27 | 10, 19, 21, 22 | https://www.youtube.com/watch?v=96mQJ-M-wiY |
| Del diseño a la pieza impresa con la Form 3 | Formlabs | 4:53 | 1, 19 | https://www.youtube.com/watch?v=xf9oBcTzMFo |
| Consumibles de la Form 3/B/L: tanque de resina, plataforma de impresión y cartucho | Formlabs Support | 11:02 | 7, 8, 10, 11 | https://www.youtube.com/watch?v=oVcf6ZdNCnM |
| Cómo imprimen la Form 3, Form 3B y Form 3L \| Proceso de impresión LFS explicado | Formlabs Support | 5:08 | 1, 3, 8 | https://www.youtube.com/watch?v=EZNZJmQyBcs |
| Cómo cambiar los tanques y cartuchos de resina de Formlabs | Solid Print3D | 3:21 | 7, 8, 10, 11 | https://www.youtube.com/watch?v=mzbNS2oQnYI |
| Formlabs paso a paso: preparación del cartucho de resina | Freedspace | 0:43 | 7 | https://www.youtube.com/watch?v=liKkmrldsQQ |
| Cómo resolver los fallos de comprobación del mezclador en la Form 3 \| Solución de problemas de la impresora SLA | Formlabs Support | 3:44 | 8, 9, 29, 30, 31 | https://www.youtube.com/watch?v=28QxzIAeq4k |
| Solución de problemas y mantenimiento de la Form 3/B/L \| Evitar fallos de impresión y mantener la impresora en marcha | Formlabs Support | 17:29 | 8, 25, 26, 28, 29, 30, 31 | https://www.youtube.com/watch?v=CCwRsdTKPwo |
| Cómo limpiar la ventana óptica \| Mantenimiento de la impresora SLA Form 3 | Formlabs Support | 4:52 | 25, 27 | https://www.youtube.com/watch?v=IMJGnfBAg4s |
| Cómo limpiar el soporte de rodillos \| Mantenimiento de la impresora SLA Form 3 | Formlabs Support | 6:08 | 25, 27 | https://www.youtube.com/watch?v=CmZ7LPIrdsA |
| Cómo limpiar y lubricar el husillo del eje X \| Mantenimiento de la impresora SLA Form 3 | Formlabs Support | 3:21 | 25, 26 | https://www.youtube.com/watch?v=AcTForawhAQ |
| ¿Por qué su Form 3 hace ruidos extraños? Señales de que el eje X necesita mantenimiento | Formlabs Support | 4:10 | 25, 27, 28, 30 | https://www.youtube.com/watch?v=VC2BHcu78PI |
| Cómo limpiar un derrame de resina en la Form 3 \| Mantenimiento y prevención de la impresora SLA | Formlabs Support | 7:21 | 4, 25, 27, 29 | https://www.youtube.com/watch?v=xebfnofPJu4 |
| Cómo diagnosticar fallos de impresión causados por óptica contaminada \| SLA | Formlabs Support | 7:08 | 25, 28, 30 | https://www.youtube.com/watch?v=IbsBY7P8j7A |
| Cómo usar la prueba de ajuste (Fit Tuning Test) para mejorar la precisión dimensional \| Form 3 y Form 3B | Formlabs Support | 2:31 | 16, 24 | https://www.youtube.com/watch?v=dLMF2x6cpe4 |
| Cómo retirar piezas sin esfuerzo con la Build Platform 2 | Formlabs | 4:27 | 10, 20 | https://www.youtube.com/watch?v=ktHAqb6Ihp4 |
| Posprocesado de impresión 3D: cómo usar las Finishing Tools en piezas SLA | Formlabs | 13:08 | 23, 33 | https://www.youtube.com/watch?v=6ejjh0GdyDc |
| Cómo eliminar las marcas de los soportes \| Lijado y pulido de impresiones de resina con aceite mineral | Formlabs Support | 4:50 | 23 | https://www.youtube.com/watch?v=iwFKuCesQiA |
| Posprocesado con la Form 3, Form 3B y Form 3L \| Lavado, secado, curado y retirada de soportes | Formlabs Support | 6:47 | 19, 21, 22, 23 | https://www.youtube.com/watch?v=_or2-wYoqBY |
| Instalación de la Form Wash \| Formación en posprocesado de la Form 3, Form 3B y Form 3L | Formlabs Support | 4:39 | 21 | https://www.youtube.com/watch?v=K_mLeaMkudc |
| Limpieza y mantenimiento de la Form Wash \| Mantenimiento de la Form Wash V2 | Formlabs Support | 3:41 | 21, 25 | https://www.youtube.com/watch?v=9I209AK-rrI |
| Cómo saber si el IPA o el TPM es mejor para su flujo de trabajo \| SLA | Formlabs Support | 2:43 | 4, 21 | https://www.youtube.com/watch?v=nsMi-uYZ0E8 |
| Cómo instalar la Form Cure \| Formación inicial Form 3/B/L | Formlabs Support | 1:48 | 22 | https://www.youtube.com/watch?v=yOQ-MQwitqU |
| Cómo usar y mantener la Form Cure (2.ª gen.) \| Poscurado de impresiones SLA | Formlabs Support | 3:43 | 22, 25 | https://www.youtube.com/watch?v=W-5DlVOTAyU |
| Tutorial avanzado de PreForm para imprimir con éxito | Formlabs Support | 11:12 | 16, 18 | https://www.youtube.com/watch?v=UexcexZ4sIw |
| Cómo orientar modelos 3D como un profesional \| Formlabs PreForm | Formlabs Support | 2:34 | 16, 18 | https://www.youtube.com/watch?v=kvU7iFZEsKM |
| Soportes SLA en un clic: soportes automáticos en PreForm \| Guía para principiantes de Formlabs | Formlabs Support | 3:47 | 16 | https://www.youtube.com/watch?v=JB8NDMeD5ms |
| Dominar los soportes manuales en PreForm \| Guía para principiantes de Formlabs | Formlabs Support | 6:18 | 16 | https://www.youtube.com/watch?v=v9pQGmaQgOw |
| Cómo evitar ventosas y reventones en PreForm \| Formlabs | Formlabs Support | 3:22 | 16, 17, 28 | https://www.youtube.com/watch?v=nvszFYbPBGA |
| Cómo vaciar impresiones 3D en Formlabs PreForm \| Ahorrar resina | MLC CAD Systems | 0:38 | 17, 18 | https://www.youtube.com/watch?v=3EeKdunoqAg |
| Materiales de Formlabs explicados: resinas en escala de grises | Formlabs | 2:41 | 12, 13 | https://www.youtube.com/watch?v=4MIWA9_TLfo |
| Cómo la Flame Retardant Resin abre nuevas posibilidades en Avance Design (seminario web) | Formlabs | 12:23 | 12, 14 | https://www.youtube.com/watch?v=KuUZMlHea8A |
| Flame Retardant Resin para piezas impresas con certificación UL 94 V-0 | Formlabs | 0:36 | 12, 14 | https://www.youtube.com/watch?v=jJHzGVDzYZY |
| Cómo actualizar el firmware de las impresoras SLA de Formlabs \| Form 3, Form 3L, Form 4, Form 4L | Formlabs Support | 4:48 | 32 | https://www.youtube.com/watch?v=wPH-sliBieA |
| Cómo configurar Dashboard para impresoras 3D de Formlabs | Formlabs Support | 6:23 | 32 | https://www.youtube.com/watch?v=bOj05WNATKs |
| Automatización de la impresión 3D: cómo funciona la Form Auto | Formlabs | 1:58 | 33 | https://www.youtube.com/watch?v=ic-geA7WWlI |
