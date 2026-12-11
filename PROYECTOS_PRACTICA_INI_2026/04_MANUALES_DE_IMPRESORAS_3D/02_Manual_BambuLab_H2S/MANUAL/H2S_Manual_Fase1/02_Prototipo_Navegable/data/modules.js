/* Datos de los módulos: materiales, defectos, calibraciones, lubricación,
   menús de pantalla, checklists y tutoriales.
   Todo lo marcado «por verificar» o «Fase 2» se completará con documentación oficial y fotografías. */
var H2S = window.H2S = window.H2S || {};

/* ---------------- Materiales (cap. 8) ----------------
   Secado: tabla oficial «Dry Filament» de Bambu Lab (AMS 2 Pro / AMS HT / horno / cama).
   Las temperaturas de impresión NO se fijan aquí: dependen del fabricante y del perfil oficial de cada filamento. */
H2S.materials = [
  { id: 'pla', nombre: 'PLA', familia: 'PLA', color: '#2F80ED', dificultad: 1, camara: 'No requiere cámara calefactada. Evitar temperaturas de cámara altas [verificar recomendación oficial para H2S].', ventilacion: 'Baja emisión; ventilación general del local.', ams: 'Compatible.', boquilla: 'Todas las boquillas compatibles.', secado: 'AMS 2 Pro 45 °C · 12 h | AMS HT 45 °C · 12 h | Horno 50 °C · 8 h | Cama 60–70 °C · 12 h', aplicaciones: 'Prototipos, maquetas, plantillas de baja exigencia térmica.', precauciones: 'Se deforma con calor moderado; no usar en piezas expuestas al sol o a motores.' },
  { id: 'pla-matte', nombre: 'PLA Matte', familia: 'PLA', color: '#7A8794', dificultad: 1, camara: 'Igual que PLA.', ventilacion: 'Igual que PLA.', ams: 'Compatible.', boquilla: 'Todas las boquillas compatibles.', secado: 'Igual que PLA (tabla oficial).', aplicaciones: 'Maquetas y piezas de presentación con acabado mate.', precauciones: 'Acabado sensible a la temperatura de impresión.' },
  { id: 'pla-silk', nombre: 'PLA Silk', familia: 'PLA', color: '#C9A227', dificultad: 2, camara: 'Igual que PLA.', ventilacion: 'Igual que PLA.', ams: 'Compatible [verificar].', boquilla: 'Todas las boquillas compatibles.', secado: 'Igual que PLA (tabla oficial).', aplicaciones: 'Piezas decorativas y de presentación.', precauciones: 'Menor resistencia entre capas que el PLA estándar.' },
  { id: 'petg', nombre: 'PETG', familia: 'PET', color: '#27AE60', dificultad: 2, camara: 'No requiere calefacción activa [verificar].', ventilacion: 'Ventilación general.', ams: 'Compatible.', boquilla: 'Todas las boquillas compatibles.', secado: 'AMS 2 Pro 65 °C · 8 h | AMS HT 65 °C · 8 h | Horno 60–65 °C · 8 h | Cama 75–85 °C · 12 h', aplicaciones: 'Piezas funcionales, resistencia química moderada.', precauciones: 'Tiende al stringing; puede adherirse en exceso a placas lisas.' },
  { id: 'abs', nombre: 'ABS', familia: 'Estirénicos', color: '#E67E22', dificultad: 2, camara: 'Cámara cerrada; calefacción activa recomendada. High-temperature Bed Leveling antes de imprimir (oficial).', ventilacion: 'Emite COV y estireno: filtro en buen estado y local ventilado.', ams: 'Compatible.', boquilla: 'Todas las boquillas compatibles.', secado: 'AMS 2 Pro 65 °C · 12 h (puede no secar por completo) | AMS HT 80 °C · 8 h | Horno 75–85 °C · 8 h | Cama 90–100 °C · 12 h', aplicaciones: 'Carcasas, piezas con temperatura moderada.', precauciones: 'Warping si hay corrientes de aire; no abrir la puerta durante la impresión.' },
  { id: 'asa', nombre: 'ASA', familia: 'Estirénicos', color: '#D35400', dificultad: 2, camara: 'Igual que ABS.', ventilacion: 'Igual que ABS.', ams: 'Compatible.', boquilla: 'Todas las boquillas compatibles.', secado: 'Igual que ABS (tabla oficial).', aplicaciones: 'Piezas expuestas a exteriores y radiación UV.', precauciones: 'Igual que ABS.' },
  { id: 'tpu', nombre: 'TPU', familia: 'Flexibles', color: '#8E44AD', dificultad: 3, camara: 'No requiere calefacción.', ventilacion: 'Ventilación general.', ams: 'Restricciones según dureza y modelo de AMS [verificar].', boquilla: 'Preferible 0.4 mm o mayor [verificar].', secado: 'AMS 2 Pro 65 °C · 12 h (puede no secar por completo) | AMS HT 75 °C · 18 h | Horno 70 °C · 8 h | Cama 90 °C · 16 h', aplicaciones: 'Juntas, amortiguadores, protectores.', precauciones: 'Imprimir lento; retirar el TPU del AMS antes de secar materiales de alta temperatura (oficial).' },
  { id: 'pa', nombre: 'Nylon (PA)', familia: 'Técnicos', color: '#34495E', dificultad: 3, camara: 'Calefacción activa recomendada; High-temperature Bed Leveling (oficial).', ventilacion: 'Filtro en buen estado; local ventilado.', ams: 'Preferible AMS HT con secado [verificar].', boquilla: 'Acero endurecido (incluida).', secado: 'Muy higroscópico: secar antes de imprimir [ver tabla oficial por variante].', aplicaciones: 'Engranajes, piezas de desgaste.', precauciones: 'Absorbe humedad en minutos en el clima de Panamá.' },
  { id: 'pc', nombre: 'Policarbonato (PC)', familia: 'Técnicos', color: '#5D6D7E', dificultad: 3, camara: 'Calefacción activa; High-temperature Bed Leveling (oficial).', ventilacion: 'Filtro en buen estado; local ventilado.', ams: 'Compatible [verificar].', boquilla: 'Acero endurecido (incluida).', secado: 'AMS 2 Pro 65 °C · 12 h (puede no secar por completo) | AMS HT 80 °C · 8 h | Horno 75–85 °C · 8 h | Cama 90–100 °C · 12 h', aplicaciones: 'Piezas de alta resistencia térmica y al impacto.', precauciones: 'Warping elevado; temperaturas altas de boquilla.' },
  { id: 'cf', nombre: 'Reforzados con fibra de carbono', familia: 'Compuestos', color: '#212121', dificultad: 3, camara: 'Según la matriz (PLA-CF, PETG-CF, PA-CF…).', ventilacion: 'Según la matriz.', ams: 'Según material y modelo de AMS [verificar].', boquilla: 'Obligatorio acero endurecido (la boquilla incluida lo es).', secado: 'PA-CF: AMS HT 85 °C · 12 h | Horno 75–85 °C · 8–12 h (tabla oficial).', aplicaciones: 'Piezas rígidas y livianas, utillaje.', precauciones: 'Abrasivo: cold pull cada 2 bobinas y revisar la cuchilla cada 1–2 bobinas (oficial).' },
  { id: 'gf', nombre: 'Reforzados con fibra de vidrio', familia: 'Compuestos', color: '#95A5A6', dificultad: 3, camara: 'Según la matriz.', ventilacion: 'Según la matriz.', ams: 'Según material y modelo de AMS [verificar].', boquilla: 'Obligatorio acero endurecido.', secado: 'PA-GF: AMS HT 85 °C · 12 h | Horno 75–85 °C · 8–12 h (tabla oficial).', aplicaciones: 'Piezas rígidas y estables dimensionalmente.', precauciones: 'Abrasivo, igual que CF.' },
  { id: 'soporte', nombre: 'Materiales de soporte (PVA, BVOH)', familia: 'Soporte', color: '#F2C94C', dificultad: 3, camara: 'Según material principal.', ventilacion: 'Ventilación general.', ams: 'Requiere AMS para combinar con el material principal [opcional].', boquilla: 'Según perfil oficial.', secado: 'PVA: AMS 2 Pro 65 °C · 12 h (puede no secar por completo) | AMS HT 85 °C · 18 h | Horno 75–85 °C · 8–12 h', aplicaciones: 'Soportes solubles en agua para geometrías complejas.', precauciones: 'Extremadamente higroscópico; almacenar sellado.' }
];

/* ---------------- Defectos (cap. 16) ---------------- */
H2S.defectCats = ['Adhesión y primera capa', 'Extrusión', 'Superficie', 'Estructura y dimensiones', 'Geometría', 'Fallas graves', 'Multicolor'];
H2S.defects = [
  { id: 'stringing', t: 'Stringing', alias: 'hilos telaraña', cat: 'Superficie', sev: 1, foto: 'def.stringing', desc: 'Hilos finos de material entre zonas separadas de la pieza.', causas: ['Material: humedad (no es la única causa)', 'Laminador: temperatura o retracción', 'Material: tipo (PETG, TPU)'] },
  { id: 'warping', t: 'Warping', alias: 'deformación esquinas levantadas', cat: 'Adhesión y primera capa', sev: 2, foto: 'def.warping', desc: 'Las esquinas o bordes se levantan de la placa por contracción térmica.', causas: ['Ambiente: corrientes de aire, puerta abierta', 'Material: ABS, ASA, PC, PA', 'Placa sucia o inadecuada', 'Laminador: falta de brim'] },
  { id: 'adhesion', t: 'Mala adhesión', alias: 'se despega', cat: 'Adhesión y primera capa', sev: 2, foto: 'def.adhesion', desc: 'La pieza no se adhiere o se suelta durante la impresión.', causas: ['Placa con grasa o huellas', 'Placa incorrecta para el material', 'Temperatura de cama inadecuada', 'Nivelación no realizada'] },
  { id: 'primera', t: 'Primera capa irregular', alias: 'first layer', cat: 'Adhesión y primera capa', sev: 2, foto: 'def.primera_irregular', desc: 'Líneas separadas, aplastadas o con huecos en la primera capa.', causas: ['Placa sucia o mal asentada', 'Residuos en la boquilla', 'Calibración pendiente'] },
  { id: 'elephant', t: 'Elephant foot', alias: 'pata de elefante', cat: 'Adhesión y primera capa', sev: 1, foto: 'def.elephant', desc: 'La base de la pieza se ensancha respecto al resto.', causas: ['Cama demasiado caliente', 'Primera capa demasiado comprimida', 'Laminador: compensación de pata de elefante'] },
  { id: 'subextrusion', t: 'Subextrusión', alias: 'falta material', cat: 'Extrusión', sev: 2, foto: 'def.subextrusion', desc: 'Paredes delgadas, huecos entre líneas o capas incompletas.', causas: ['Obstrucción parcial', 'Filamento enredado o con fricción', 'Velocidad o flujo excesivos', 'Material húmedo'] },
  { id: 'sobreextrusion', t: 'Sobreextrusión', alias: 'exceso material', cat: 'Extrusión', sev: 1, foto: 'def.sobreextrusion', desc: 'Exceso de material: bordes abultados y superficies irregulares.', causas: ['Flow Rate incorrecto', 'Perfil de filamento inadecuado'] },
  { id: 'obstruida', t: 'Boquilla parcialmente obstruida', alias: 'clog atasco', cat: 'Extrusión', sev: 3, foto: 'def.obstruida', desc: 'Extrusión intermitente o líneas faltantes.', causas: ['Restos carbonizados', 'Materiales abrasivos', 'Falta de cold pull periódico'] },
  { id: 'manchas', t: 'Manchas de material', alias: 'blobs zits', cat: 'Extrusión', sev: 1, foto: 'def.manchas', desc: 'Gotas o puntos de material sobre la superficie.', causas: ['Laminador: costura y retracción', 'Material húmedo'] },
  { id: 'acumulacion', t: 'Acumulación de plástico alrededor del hotend', alias: 'blob hotend', cat: 'Extrusión', sev: 3, foto: 'def.acumulacion', desc: 'Material envolviendo la boquilla y el bloque calefactor.', causas: ['Pieza desprendida', 'Protector de silicona ausente o dañado'] },
  { id: 'ghosting', t: 'Ghosting o ringing', alias: 'ondulaciones', cat: 'Superficie', sev: 1, foto: 'def.ghosting', desc: 'Ondulaciones repetidas después de esquinas o detalles.', causas: ['Compensación de vibraciones pendiente', 'Correas', 'Velocidad o aceleración'] },
  { id: 'zbanding', t: 'Z-banding', alias: 'bandas horizontales', cat: 'Superficie', sev: 2, foto: 'def.zbanding', desc: 'Bandas horizontales periódicas a lo largo de la altura.', causas: ['Husillos Z sucios o sin lubricar', 'Variaciones de temperatura'] },
  { id: 'costuras', t: 'Costuras visibles', alias: 'seam', cat: 'Superficie', sev: 1, foto: 'def.costuras', desc: 'Línea vertical marcada donde comienza cada capa.', causas: ['Laminador: posición de la costura'] },
  { id: 'rugosa', t: 'Superficie rugosa', alias: 'áspera', cat: 'Superficie', sev: 1, foto: 'hum.muestra_humeda', desc: 'Textura áspera o porosa.', causas: ['Material húmedo', 'Temperatura inadecuada'] },
  { id: 'agujeros', t: 'Agujeros en capas superiores', alias: 'pillowing', cat: 'Superficie', sev: 1, foto: 'def.agujeros', desc: 'Huecos o almohadillado en la cara superior.', causas: ['Pocas capas superiores', 'Relleno muy bajo', 'Enfriamiento insuficiente'] },
  { id: 'desplazamiento', t: 'Desplazamiento de capas', alias: 'layer shift', cat: 'Estructura y dimensiones', sev: 3, foto: 'def.desplazamiento', desc: 'Capas desplazadas lateralmente.', causas: ['Colisión con la pieza', 'Correas', 'Obstrucción mecánica'] },
  { id: 'separacion', t: 'Separación entre capas', alias: 'delaminación', cat: 'Estructura y dimensiones', sev: 2, foto: 'def.separacion', desc: 'Grietas o separación entre capas.', causas: ['Temperatura baja', 'Ventilación excesiva', 'Material húmedo'] },
  { id: 'debil', t: 'Impresiones débiles o quebradizas', alias: 'frágil', cat: 'Estructura y dimensiones', sev: 2, foto: 'def.debil', desc: 'La pieza se rompe con facilidad, normalmente entre capas.', causas: ['Material húmedo o degradado', 'Orientación inadecuada', 'Paredes insuficientes'] },
  { id: 'dimensiones', t: 'Dimensiones incorrectas', alias: 'tolerancias', cat: 'Estructura y dimensiones', sev: 2, foto: 'def.dimensiones', desc: 'Medidas fuera de tolerancia respecto al modelo.', causas: ['Contracción del material', 'Flujo', 'Precisión de movimiento (Vision Encoder opcional)'] },
  { id: 'soportes', t: 'Soportes defectuosos', alias: 'supports', cat: 'Geometría', sev: 2, foto: 'def.soportes', desc: 'Soportes caídos, insuficientes o difíciles de retirar.', causas: ['Configuración de soportes', 'Orientación', 'Adhesión de la base'] },
  { id: 'puentes', t: 'Puentes deficientes', alias: 'bridging', cat: 'Geometría', sev: 1, foto: 'def.puentes', desc: 'Hilos colgantes en zonas sin apoyo entre dos puntos.', causas: ['Enfriamiento', 'Velocidad de puente'] },
  { id: 'voladizos', t: 'Voladizos deformados', alias: 'overhangs', cat: 'Geometría', sev: 1, foto: 'def.voladizos', desc: 'Voladizos curvados o rugosos.', causas: ['Ángulo excesivo sin soportes', 'Enfriamiento insuficiente'] },
  { id: 'spaghetti', t: 'Spaghetti', alias: 'maraña', cat: 'Fallas graves', sev: 3, foto: 'def.spaghetti', desc: 'Maraña de filamento extruido en el aire tras desprenderse la pieza.', causas: ['Pérdida de adhesión', 'Colisión', 'Soportes insuficientes'] },
  { id: 'contaminados', t: 'Colores contaminados', alias: 'mezcla color', cat: 'Multicolor', sev: 1, foto: 'def.contaminados', desc: 'Restos de un color aparecen en otro.', causas: ['Volumen de purga insuficiente'] },
  { id: 'purga', t: 'Exceso de residuos de purga', alias: 'purge waste', cat: 'Multicolor', sev: 1, foto: 'def.purga', desc: 'Gran cantidad de residuos para la pieza impresa.', causas: ['Muchos cambios de color por capa', 'Volúmenes de purga altos'] }
];

/* ---------------- Calibraciones (cap. 10) ---------------- */
H2S.calibrations = [
  { n: 'Auto Bed Leveling', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Calibración inicial, tras mover la impresora o tras mantenimiento de la cama; opción al enviar la impresión.', fuente: 'Oficial' },
  { n: 'High-temperature Bed Leveling', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Antes de imprimir ABS, ASA, PC o PA.', fuente: 'Oficial' },
  { n: 'Vibration Compensation', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Calibración inicial, tras tensar correas o mover la impresora. Monitorea la tensión de correas.', fuente: 'Oficial' },
  { n: 'Motor Noise Cancellation', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Calibración inicial y tras actualizar a 01.02.00.00 o volver a una versión anterior.', fuente: 'Oficial' },
  { n: 'Flow Dynamics', ruta: 'Diálogo de envío (Auto / On / Off) · Bambu Studio › Calibration', cuando: 'Filamento nuevo, boquilla cambiada o gastada, cambios de velocidad volumétrica o temperatura.', fuente: 'Oficial' },
  { n: 'Flow Rate (manual)', ruta: 'Bambu Studio › Calibration', cuando: 'Material nuevo o problemas de sobre/subextrusión.', fuente: 'Oficial' },
  { n: 'Motion Accuracy Calibration', ruta: 'Settings › Calibration › Motion Accuracy Calibration (requiere Vision Encoder)', cuando: 'Cada 2 semanas, tras golpes, traslados o tensado de correas.', fuente: 'Oficial · accesorio opcional' },
  { n: 'Live View Camera Calibration', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Solo tras sustituir o reinstalar la cámara.', fuente: 'Oficial' },
  { n: 'Nozzle Clumping Detection Calibration', ruta: 'Settings › Calibration › Print Calibration', cuando: 'Para usar la detección de atascos por sondeo.', fuente: 'Oficial' },
  { n: 'Bed Tramming (nivelación manual asistida)', ruta: 'Guía oficial con archivo G-code específico de la H2S', cuando: 'Solo si un técnico autorizado lo determina.', fuente: 'Oficial · técnico autorizado' }
];

/* ---------------- Matriz de lubricación (cap. 19) ---------------- */
H2S.lubrication = [
  { c: 'Guía lineal del eje X', l: 'Aceite', f: 'Cada mes', nota: 'Limpiar antes; aplicar en caras superior e inferior.' },
  { c: 'Varillas lineales del eje Y', l: 'Aceite', f: 'Cada 3 meses', nota: 'Aplicar en forma de «S».' },
  { c: 'Husillos del eje Z (3)', l: 'Grasa', f: 'Cada 3 meses', nota: 'Luego ejecutar Lead Screws Lubrication o subir y bajar la cama.' },
  { c: 'Varillas lisas del eje Z (3)', l: 'Aceite', f: 'Cada 3 meses', nota: '' },
  { c: 'Correas y poleas', l: 'Ninguno', f: '—', nota: 'Nunca lubricar: pierden agarre.' },
  { c: 'Sensores, cámaras y lentes', l: 'Ninguno', f: '—', nota: 'Solo alcohol en tela escurrida.' },
  { c: 'Componentes eléctricos y conectores', l: 'Ninguno', f: '—', nota: 'No aplicar productos.' },
  { c: 'Placa de impresión y cama', l: 'Ninguno', f: '—', nota: 'Cualquier grasa arruina la adhesión.' },
  { c: 'Engranaje del extrusor', l: 'Ninguno [verificar]', f: 'Limpieza periódica', nota: 'Limpieza con soplador y pinzas según guía oficial.' }
];

/* ---------------- Mapa de menús de la pantalla (cap. 6) ---------------- */
H2S.menuTree = [
  { t: 'Homepage', hijos: ['Print Files', 'Temperatura de boquilla', 'Filament', 'Network Settings', 'HMS'] },
  { t: 'Controls', hijos: ['Air Management', 'Speed (Silent / Standard / Sport / Ludicrous)', 'Motion', 'Nozzle & Extruder', 'Chamber Temp', 'Heatbed Temp', 'LED'] },
  { t: 'Filament', hijos: ['Device', 'Spool (Edit / Load / Re-Read)', 'Dry and Humidity', 'External spool', 'Tools (Auto Refill)', 'Guide'] },
  { t: 'Settings', hijos: ['Account', 'Wi-Fi', 'USB Storage', 'Firmware', 'Calibration › Print Calibration', 'Toolbox (Dry Filament, Nozzle Cold Pull, Lead Screws Lubrication, XYZ Axis cleaning, Laser Module Cleaning)', 'Settings › Print Options', 'Settings › AMS Settings', 'Settings › LAN Only', 'Settings › Restore Factory Settings'] },
  { t: 'HMS / Assistant', hijos: ['Lista de mensajes', 'Código y QR hacia la guía oficial'] }
];

/* ---------------- Checklists interactivas ---------------- */
H2S.checklists = {
  'primer-encendido': { t: 'Antes del primer encendido', items: ['Equipo sobre superficie firme y nivelada, a ≥ 10 cm de la pared', 'Seguros de transporte retirados (tornillos de cama, bridas, espumas)', 'Placa limpia y alineada con los topes', 'Tubos PTFE totalmente insertados', 'AMS conectado con su cable de 6 pines (si aplica)', 'Recipiente de residuos colocado en la salida posterior', 'Llave de seguridad insertada', 'Cable conectado a toma con puesta a tierra, sin extensiones', 'Interior libre de herramientas y objetos', 'Puerta y tapa cerradas'] },
  'antes-imprimir': { t: 'Antes de imprimir', items: ['Placa correcta para el material, limpia y bien asentada', 'Placa configurada en Bambu Studio igual a la física', 'Material cargado y configurado (tipo y color)', 'Filamento seco y sin enredos', 'Boquilla configurada igual a la instalada', 'Recipiente de residuos con espacio', 'Sin mensajes HMS pendientes', 'Interior libre de objetos', 'Vista previa por capas revisada'] },
  'despues-imprimir': { t: 'Después de imprimir', items: ['Esperar el enfriamiento de la cama antes de retirar la placa', 'Retirar la pieza flexionando la placa', 'Limpiar residuos de la placa y del interior', 'Guardar filamentos higroscópicos en bolsa con desecante', 'Cerrar puerta y tapa', 'Registrar la impresión y cualquier anomalía'] }
};

/* ---------------- Tutoriales paso a paso (borradores) ---------------- */
H2S.tutorials = {
  'primera-impresion': {
    t: 'Primera impresión paso a paso', cap: 14, nivel: 'Básico', tiempo: '≈ 60–90 min (según el modelo)',
    pasos: [
      { t: 'Inspeccionar la impresora', foto: 'gen.interior', txt: 'Abra la puerta y verifique que no haya objetos, residuos ni herramientas dentro de la cámara.', herr: [], av: [] },
      { t: 'Encender la impresora', foto: 'enc.interruptor_on', txt: 'Verifique que la llave de seguridad esté insertada y accione el interruptor posterior.', herr: [], av: ['Toma con puesta a tierra, sin extensiones'] },
      { t: 'Limpiar y colocar la placa', foto: 'pla.pei_textura', txt: 'Limpie la placa y colóquela apoyándola contra los topes posteriores.', herr: ['Tela no tejida', 'Alcohol isopropílico'], av: ['No tocar la superficie con los dedos'] },
      { t: 'Cargar el material', foto: 'fil.carga_progreso', txt: 'Cargue el filamento desde la pantalla (externo) o verifique la ranura del AMS.', herr: [], av: [] },
      { t: 'Abrir Bambu Studio', foto: 'bs.prepare', txt: 'Abra Bambu Studio y confirme que la impresora seleccionada sea la H2S con boquilla de 0.4 mm.', herr: [], av: [] },
      { t: 'Importar el modelo', foto: 'lam.importar', txt: 'Importe el archivo de prueba (STL o 3MF).', herr: [], av: [] },
      { t: 'Seleccionar el perfil', foto: 'lam.perfiles', txt: 'Seleccione «0.20mm Standard @BBL H2S» y el filamento cargado.', herr: [], av: ['Mantener valores predeterminados en la primera impresión'] },
      { t: 'Orientar el modelo', foto: 'lam.orientar', txt: 'Use «Auto Orient» o «Lay on face» para apoyar la cara más grande y plana sobre la placa.', herr: [], av: [] },
      { t: 'Configurar soportes', foto: 'def.soportes', txt: 'Active soportes solo si hay voladizos; para el modelo de prueba no deberían ser necesarios.', herr: [], av: [] },
      { t: 'Laminar', foto: 'lam.slice', txt: 'Pulse Slice y revise el tiempo y el consumo estimados.', herr: [], av: [] },
      { t: 'Revisar la vista previa', foto: 'lam.capas', txt: 'Recorra las capas con el deslizador buscando zonas sin apoyo o huecos.', herr: [], av: [] },
      { t: 'Enviar a imprimir', foto: 'lam.enviar', txt: 'Pulse Print / Send y elija la impresora.', herr: [], av: [] },
      { t: 'Confirmar las opciones de impresión', foto: 'lam.enviar', txt: 'Confirme placa, nivelación y Flow Dynamics (Auto). Verifique la asignación de material.', herr: [], av: ['La placa del diálogo debe coincidir con la placa física'] },
      { t: 'Supervisar la primera capa', foto: 'pri.supervision', txt: 'Observe la primera capa a través de la puerta: líneas uniformes y bien adheridas.', herr: [], av: ['No abrir la puerta ni introducir las manos'] },
      { t: 'Monitorear el proceso', foto: 'pt.imprimiendo', txt: 'Supervise el progreso en la pantalla o en Bambu Studio (pestaña Device).', herr: [], av: [] },
      { t: 'Esperar el enfriamiento', foto: 'enc.temp_cama', txt: 'Espere a que la cama se enfríe antes de retirar la placa.', herr: [], av: ['Superficies calientes'] },
      { t: 'Retirar la pieza', foto: 'pla.retiro_flexion', txt: 'Retire la placa y flexiónela suavemente para liberar la pieza.', herr: [], av: [] },
      { t: 'Inspeccionar la calidad', foto: 'def.dimensiones', txt: 'Revise la superficie y mida las dimensiones críticas con el calibrador.', herr: ['Calibrador'], av: [] },
      { t: 'Limpiar el equipo', foto: 'man.cama', txt: 'Retire residuos de la placa y del interior; vuelva a colocar la placa.', herr: ['Cepillo suave'], av: [] },
      { t: 'Registrar la impresión', foto: 'pt.imprimiendo', txt: 'Anote la impresión en el registro institucional, con observaciones.', herr: [], av: [] }
    ]
  },
  'carga-externa': {
    t: 'Carga de filamento externo', cap: 9, nivel: 'Básico', tiempo: '≈ 5 min',
    pasos: [
      { t: 'Inspeccionar el filamento', foto: 'fil.diametro', txt: 'Corte el extremo en bisel y verifique que no esté doblado.', herr: ['Alicate de corte'], av: [] },
      { t: 'Colocar la bobina', foto: 'comp.portabobinas', txt: 'Monte la bobina en el portabobinas izquierdo respetando el sentido de giro.', herr: [], av: [] },
      { t: 'Introducir en el tubo PTFE', foto: 'fil.ptfe_entrada', txt: 'Empuje el filamento por el tubo PTFE hasta sentir resistencia.', herr: [], av: [] },
      { t: 'Seleccionar el material', foto: 'pt.filament', txt: 'En Filament › External spool, seleccione el material y el color.', herr: [], av: ['El material configurado define las temperaturas'] },
      { t: 'Cargar desde la pantalla', foto: 'fil.carga_progreso', txt: 'Inicie la carga y espere a que la boquilla caliente y el extrusor tome el filamento.', herr: [], av: ['Boquilla caliente'] },
      { t: 'Verificar la extrusión', foto: 'fil.purga_carga', txt: 'Confirme que la purga sale con el color nuevo y de forma continua.', herr: [], av: [] }
    ]
  },
  'cambio-hotend': {
    t: 'Cambio de hotend', cap: 18, nivel: 'Técnico autorizado', tiempo: 'Por verificar',
    pasos: [
      { t: 'Enfriar y cortar el filamento', foto: 'hot.cortar', txt: 'Espere a que el hotend esté a temperatura ambiente y corte el filamento con la palanca.', herr: [], av: ['No manipular el hotend caliente'] },
      { t: 'Retirar la cubierta frontal', foto: 'hot.cubierta', txt: 'Presione la cubierta frontal del cabezal hacia abajo y tire de ella.', herr: [], av: [] },
      { t: 'Retirar el protector de silicona', foto: 'hot.silicona', txt: 'Tire del protector de silicona hacia abajo.', herr: [], av: [] },
      { t: 'Abrir la hebilla', foto: 'hot.hebilla_abrir', txt: 'Abra la hebilla de sujeción del hotend.', herr: [], av: [] },
      { t: 'Extraer el hotend', foto: 'hot.extraer', txt: 'Sujete el hotend por el disipador y extráigalo.', herr: [], av: ['No tirar de los cables'] },
      { t: 'Insertar el nuevo hotend', foto: 'hot.insertar', txt: 'Con la hebilla totalmente abierta, inserte el nuevo hotend.', herr: [], av: [] },
      { t: 'Cerrar la placa metálica izquierda', foto: 'hot.placa_izq', txt: 'Cierre primero la placa metálica izquierda.', herr: [], av: [] },
      { t: 'Bloquear con el anillo derecho', foto: 'hot.placa_izq', txt: 'Apriete el anillo derecho para bloquear la hebilla.', herr: [], av: [] },
      { t: 'Colocar el protector y la cubierta', foto: 'hot.silicona_poner', txt: 'Coloque el protector de abajo hacia arriba y reinstale la cubierta.', herr: [], av: [] },
      { t: 'Verificar la sujeción', foto: 'hot.cubierta_poner', txt: 'Compruebe que el hotend no quede suelto.', herr: [], av: [] },
      { t: 'Actualizar el tipo de boquilla', foto: 'hot.nozzle_type', txt: 'Si cambió el diámetro o material: Controls › Nozzle & Extruder › Nozzle type.', herr: [], av: ['Debe coincidir en Bambu Studio'] }
    ]
  }
};
