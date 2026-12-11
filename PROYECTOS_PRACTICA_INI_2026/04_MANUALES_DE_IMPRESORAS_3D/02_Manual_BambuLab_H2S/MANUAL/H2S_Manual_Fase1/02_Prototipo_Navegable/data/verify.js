/* Datos técnicos que deben confirmarse físicamente en la impresora, en el software instalado
   o con las áreas institucionales. ref = lo que indican las fuentes oficiales consultadas (02-12-2026). */
var H2S = window.H2S = window.H2S || {};

H2S.verify = [
  // A. Identificación del equipo
  { id: 'V01', cat: 'Identificación del equipo', dato: 'Variante adquirida', ref: 'H2S, H2S AMS Combo o H2S Laser Full Combo (10 W)', como: 'Factura, caja o accesorios presentes', caps: '1.8' },
  { id: 'V02', cat: 'Identificación del equipo', dato: 'Número de serie (registro interno)', ref: '—', como: 'Settings › Settings › Device and Serial Number o etiqueta posterior', caps: '3.12 26.10' },
  { id: 'V03', cat: 'Identificación del equipo', dato: 'Código de activo ACP y fecha de adquisición', ref: '—', como: 'Registro de activos', caps: '26.8' },
  { id: 'V04', cat: 'Identificación del equipo', dato: 'Versión de firmware instalada', ref: 'Última publicada: 01.03.00.00 (16-11-2026)', como: 'Settings › Firmware', caps: '22.1' },
  { id: 'V05', cat: 'Identificación del equipo', dato: 'Idioma configurado en la pantalla', ref: '—', como: 'Settings › Settings › Language (define el idioma de las fotos de pantalla)', caps: '6.1' },
  // B. Accesorios
  { id: 'V06', cat: 'Accesorios instalados', dato: 'AMS instalado: modelo y cantidad', ref: 'AMS 2 Pro (hasta 4) o AMS HT (hasta 8). AMS Lite no compatible', como: 'Inspección física', caps: '3.11 9.5' },
  { id: 'V07', cat: 'Accesorios instalados', dato: 'Botón de parada de emergencia', ref: 'Opcional para impresión, obligatorio para láser; lado derecho', como: 'Inspección del lateral derecho', caps: '2.10' },
  { id: 'V08', cat: 'Accesorios instalados', dato: 'Módulo láser o de corte', ref: 'Admite láser 10 W y Cutting Module; no admite 40 W', como: 'Inspección física', caps: '1.1 1.8' },
  { id: 'V09', cat: 'Accesorios instalados', dato: 'Vision Encoder disponible', ref: 'Accesorio opcional, se vende por separado', como: 'Inventario', caps: '10.8' },
  { id: 'V10', cat: 'Accesorios instalados', dato: 'Hotends disponibles (diámetros y tipo, incluido alto flujo)', ref: '0.2 / 0.4 / 0.6 / 0.8 mm; High Flow opcional', como: 'Inventario y marcas del hotend', caps: '18.1' },
  { id: 'V11', cat: 'Accesorios instalados', dato: 'Placas disponibles', ref: 'Textured PEI incluida; Smooth PEI, Engineering y SuperTack opcionales', como: 'Inventario', caps: '11.2' },
  // C. Hardware físico
  { id: 'V12', cat: 'Hardware y ubicación física', dato: 'Ubicación del interruptor de encendido', ref: 'Posterior inferior izquierda (documentado con la H2D como ejemplo)', como: 'Inspección posterior', caps: '5.1' },
  { id: 'V13', cat: 'Hardware y ubicación física', dato: 'Ubicación del puerto USB-A', ref: 'Indicado «arriba» (página H2D como ejemplo)', como: 'Inspección física', caps: '3.3 7.9' },
  { id: 'V14', cat: 'Hardware y ubicación física', dato: 'Existencia de puerto Ethernet', ref: 'No figura en las especificaciones oficiales', como: 'Inspección posterior', caps: '7.3' },
  { id: 'V15', cat: 'Hardware y ubicación física', dato: 'Voltaje y potencia de la placa de características', ref: 'Discrepancia oficial: 2050 W (220 V) / 1170 W (110 V) frente a 1800 W / 1250 W', como: 'Etiqueta de características', caps: '1.7 4.3' },
  { id: 'V16', cat: 'Hardware y ubicación física', dato: 'Tipo de clavija y tensión de la toma del laboratorio', ref: '100–120 V o 200–240 V', como: 'Inspección con mantenimiento eléctrico', caps: '4.3' },
  { id: 'V17', cat: 'Hardware y ubicación física', dato: 'Cantidad de sensores de llama visibles', ref: '4 en el marco (guía de mantenimiento) o 5 (página de producto)', como: 'Inspección del marco superior', caps: '3.8 21.8' },
  { id: 'V18', cat: 'Hardware y ubicación física', dato: 'Cámaras presentes', ref: 'Live View y Toolhead; BirdsEye solo con láser', como: 'Inspección física', caps: '3.8 21.7' },
  { id: 'V19', cat: 'Hardware y ubicación física', dato: 'Tapa superior: se abre o se retira', ref: '—', como: 'Inspección física', caps: '3.2' },
  { id: 'V20', cat: 'Hardware y ubicación física', dato: 'Etiquetas de seguridad presentes en el equipo', ref: '—', como: 'Inspección física', caps: '2.1' },
  { id: 'V21', cat: 'Hardware y ubicación física', dato: 'Ubicación de ventiladores del hotend y de pieza', ref: '—', como: 'Inspección del cabezal', caps: '3.4' },
  // D. Firmware y menús
  { id: 'V22', cat: 'Firmware y menús', dato: 'Rutas de menú del capítulo 6 en el firmware instalado', ref: 'Homepage, Controls, Filament, Settings, HMS (wiki «Screen operation»)', como: 'Recorrer cada menú al fotografiarlo', caps: '6.14' },
  { id: 'V23', cat: 'Firmware y menús', dato: 'Lista de calibraciones en Print Calibration', ref: 'Motor Noise Cancellation, Vibration Compensation, Auto Bed Leveling, High-temp Bed Leveling, Live View Camera, Nozzle Clumping Detection', como: 'Settings › Calibration › Print Calibration', caps: '10.1' },
  { id: 'V24', cat: 'Firmware y menús', dato: 'Presencia de «nozzle offset calibration»', ref: 'Probable error de copia de la H2D (doble boquilla)', como: 'Settings › Calibration', caps: '10.1' },
  { id: 'V25', cat: 'Firmware y menús', dato: 'Duración de cada calibración', ref: 'No publicada', como: 'Cronometrar en la próxima calibración', caps: '10.1' },
  { id: 'V26', cat: 'Firmware y menús', dato: 'XYZ Free Move disponible', ref: 'Firmware 01.03.00.00', como: 'Controls › Motion', caps: '20.4' },
  { id: 'V27', cat: 'Firmware y menús', dato: 'Historial de impresiones en pantalla', ref: '—', como: 'Recorrer menús', caps: '6.9' },
  { id: 'V28', cat: 'Firmware y menús', dato: 'Apagado por software o solo interruptor', ref: '—', como: 'Recorrer menús', caps: '5.9' },
  { id: 'V29', cat: 'Firmware y menús', dato: 'Tiempo de arranque y de enfriamiento de la boquilla hasta temperatura segura', ref: '—', como: 'Cronometrar', caps: '5.2 5.11' },
  { id: 'V30', cat: 'Firmware y menús', dato: 'Interruptor de Power Loss Recovery', ref: 'Función soportada; interruptor no documentado', como: 'Settings › Print Options', caps: '15.7' },
  { id: 'V31', cat: 'Firmware y menús', dato: 'Menú Speed disponible fuera de impresión', ref: '—', como: 'Controls › Speed', caps: '15.4' },
  // E. Bambu Studio
  { id: 'V32', cat: 'Bambu Studio', dato: 'Versión instalada en la computadora del laboratorio', ref: 'Estable: 2.9.2 (24-11-2026); H2S desde 2.2.1', como: 'Help › About', caps: '12.1' },
  { id: 'V33', cat: 'Bambu Studio', dato: 'Perfil «0.20mm Standard @BBL H2S» presente', ref: 'Perfil por defecto para 0.4 mm', como: 'Selector de proceso', caps: '13.19' },
  { id: 'V34', cat: 'Bambu Studio', dato: 'Placas seleccionables para la H2S', ref: 'Textured PEI, Smooth PEI/High Temp, Engineering, SuperTack', como: 'Selector de placa', caps: '11.3' },
  { id: 'V35', cat: 'Bambu Studio', dato: 'Idioma de Bambu Studio para las capturas', ref: 'Decisión institucional (español o inglés)', como: 'Preferences', caps: '12.12' },
  { id: 'V36', cat: 'Bambu Studio', dato: 'Nombres de menú de exportar/importar perfiles', ref: 'File › Export › Export Preset Bundle · File › Import › Import Configs', como: 'Menú File', caps: '22.4' },
  { id: 'V37', cat: 'Bambu Studio', dato: 'First Layer Inspection disponible para H2S', ref: 'Documentada solo para H2D/X1C', como: 'Diálogo de envío', caps: '15.5' },
  // F. Red y TI
  { id: 'V38', cat: 'Red y seguridad informática', dato: 'Modo de conexión autorizado (nube, LAN Only o solo USB)', ref: '—', como: 'Consulta formal a TI', caps: '7.1' },
  { id: 'V39', cat: 'Red y seguridad informática', dato: 'Uso de Bambu Handy autorizado', ref: '—', como: 'Consulta a TI', caps: '7.5' },
  { id: 'V40', cat: 'Red y seguridad informática', dato: 'Nombre institucional de la impresora en la red', ref: '—', como: 'Convención de TI', caps: '7.7' },
  { id: 'V41', cat: 'Red y seguridad informática', dato: 'Cuenta Bambu Lab institucional y su administrador', ref: '—', como: 'Consulta interna', caps: '7.4' },
  { id: 'V42', cat: 'Red y seguridad informática', dato: 'Uso de memorias USB permitido', ref: '—', como: 'Política de TI', caps: '7.9' },
  // G. Institucional
  { id: 'V43', cat: 'Institucional', dato: 'Responsable del equipo y personal técnico autorizado', ref: '—', como: 'Jefatura de la división', caps: '2.13' },
  { id: 'V44', cat: 'Institucional', dato: 'Canal de compra de repuestos y proveedor', ref: '—', como: 'Compras', caps: '25.9' },
  { id: 'V45', cat: 'Institucional', dato: 'Procedimiento interno de reporte de fallas', ref: '—', como: 'Jefatura / mantenimiento', caps: '26.9 26.10' },
  { id: 'V46', cat: 'Institucional', dato: 'Materiales aprobados para uso', ref: '—', como: 'Jefatura / seguridad industrial', caps: '8.12' },
  { id: 'V47', cat: 'Institucional', dato: 'Temperatura y humedad típicas del laboratorio', ref: 'Rango oficial de operación: 10–30 °C y < 85 % HR', como: 'Higrómetro durante una semana', caps: '4.2 17.2' },
  { id: 'V48', cat: 'Institucional', dato: 'Horas de impresión acumuladas actuales', ref: '—', como: 'Pantalla o historial (alimenta el calendario)', caps: '24.10' },
  { id: 'V49', cat: 'Institucional', dato: 'Fecha del último mantenimiento realizado', ref: '—', como: 'Registros existentes', caps: '24.10' },
  { id: 'V50', cat: 'Institucional', dato: 'Uso de adhesivos en placas', ref: '—', como: 'Práctica del laboratorio', caps: '11.7' },
  // H. Discrepancias en fuentes oficiales
  { id: 'V51', cat: 'Discrepancias en fuentes oficiales', dato: 'Frecuencia de limpieza del engranaje del extrusor', ref: 'Semanal (consumibles) frente a 3 meses (tabla)', como: 'Consultar a soporte o adoptar la más conservadora', caps: '19.9 24.4' },
  { id: 'V52', cat: 'Discrepancias en fuentes oficiales', dato: 'Criterio de la cuchilla del cortador', ref: 'Revisar cada 3–5 bobinas frente a reemplazar a las 10–15', como: 'Consultar a soporte', caps: '19.9' },
  { id: 'V53', cat: 'Discrepancias en fuentes oficiales', dato: 'Impresión LAN sin memoria USB', ref: 'FAQ: requiere USB; notas de firmware 01.02.00.00: ya no', como: 'Probar con el firmware instalado', caps: '7.9' },
  { id: 'V54', cat: 'Discrepancias en fuentes oficiales', dato: 'Calibraciones recomendadas tras cambiar el hotend', ref: 'No documentadas para H2S', como: 'Consultar a soporte', caps: '18.8' },
  { id: 'V55', cat: 'Discrepancias en fuentes oficiales', dato: 'Compatibilidad de TPU y filamentos con fibra en el AMS instalado', ref: 'Depende del modelo de AMS', como: 'Guía oficial del AMS instalado', caps: '8.11 9.10' },
  // H. Módulo láser (accesorio opcional, no adquirido)
  { id: 'V56', cat: 'Módulo láser (opcional)', dato: 'Bomba de aire del kit láser para la H2S', ref: 'El kit trae una bomba externa (puerto de 4 pines); la guía del módulo pide quitar tornillos de una bomba de la impresora', como: 'Consultar a Bambu Lab antes de comprar', caps: '27.4 27.12' },
  { id: 'V57', cat: 'Módulo láser (opcional)', dato: 'Ventanas laterales aptas para láser en una H2S actualizada', ref: 'Se exige ventana de seguridad láser en puerta, laterales y cubierta; la guía de la H2S omite el cambio de vidrio lateral', como: 'Confirmación escrita de Bambu Lab antes de cualquier uso', caps: '27.7' },
  { id: 'V58', cat: 'Módulo láser (opcional)', dato: 'Especificaciones del módulo para la H2S', ref: 'La tabla es de la serie H2 (área 310 × 270 mm, altura 0–280 mm, bomba integrada)', como: 'Ficha técnica del kit para la H2S', caps: '27.4' },
  { id: 'V59', cat: 'Módulo láser (opcional)', dato: 'Protección ocular (valor OD) y responsable de seguridad láser (LSO)', ref: 'Longitudes de onda 455 nm y 850 nm; no se indica valor OD', como: 'Oficina de seguridad ocupacional de la ACP', caps: '27.6 27.10' },
  { id: 'V60', cat: 'Módulo láser (opcional)', dato: 'Rango de temperatura de operación del láser', ref: '0–35 °C (módulo) y 10–30 °C recomendado (equipo); conviene el más estrecho', como: 'Condiciones del lugar de instalación', caps: '27.11' },
  { id: 'V61', cat: 'Módulo láser (opcional)', dato: 'Materiales autorizados para láser', ref: 'Lista oficial solo de referencia; el documento de seguridad prohíbe materiales desconocidos', como: 'Política interna: limitar a los materiales de la lista', caps: '27.15' },
  { id: 'V62', cat: 'Módulo láser (opcional)', dato: 'Equipo de extinción y descarga de humos', ref: 'La documentación recomienda extintor de CO2; la descarga al exterior debe cumplir normas locales', como: 'Área de seguridad y ambiente de la ACP', caps: '27.8 27.9' },
  { id: 'V63', cat: 'Módulo láser (opcional)', dato: 'Voltaje del purificador de humos opcional', ref: 'Las fotos muestran placa de 220 V', como: 'Ficha del distribuidor para Panamá', caps: '27.8' }
];
