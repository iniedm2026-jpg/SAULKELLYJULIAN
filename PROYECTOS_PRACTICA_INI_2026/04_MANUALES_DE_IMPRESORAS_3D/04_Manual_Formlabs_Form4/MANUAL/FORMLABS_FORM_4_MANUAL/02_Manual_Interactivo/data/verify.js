/* Datos por verificar. Generado por _herramientas/importar.js a partir del contenido verificado. No editar a mano: edite el JSON de origen y vuelva a importar. */
var FL4 = window.FL4 = window.FL4 || {};
FL4.verify = [
 {
  "id": "V01",
  "cat": "Equipo",
  "dato": "Modelo exacto de la impresora (Form 4 o Form 4B).",
  "ref": "El modelo figura en el campo «Model» de «Settings › System › Printer Details» o de «Settings › General › About» / «About this printer». La Form 4 no imprime materiales biocompatibles; la Form 4B sí. [oficial]",
  "como": "Pantalla táctil de la unidad, etiqueta trasera y orden de compra.",
  "tag": "POR VERIFICAR",
  "caps": "1 3 35"
 },
 {
  "id": "V02",
  "cat": "Equipo",
  "dato": "Número de serie y nombre de serie de la impresora.",
  "ref": "El nombre de serie tiene el formato Form4-AdjetivoAnimal y se solicita en los casos de soporte. [oficial]",
  "como": "Pantalla o etiqueta de la unidad. Anotarlo solo en el registro interno del equipo; nunca en el manual publicado.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "34 35"
 },
 {
  "id": "V03",
  "cat": "Equipo",
  "dato": "Fecha de fabricación o revisión de hardware de la unidad.",
  "ref": "Algunos procedimientos de reparación oficiales difieren según la fecha de fabricación (p. ej., «Replacing the Form 4 motherboard (pre 2024-11-15)»), y en unidades recientes los imanes de enclavamiento de la cubierta están bajo una moldura. [oficial]",
  "como": "Documentación de compra o consulta a Formlabs o al distribuidor con el número de serie. Lo atiende un técnico autorizado.",
  "tag": "TÉCNICO AUTORIZADO",
  "caps": "4 35"
 },
 {
  "id": "V04",
  "cat": "Equipo",
  "dato": "Fecha de compra, estado de la garantía, plan de servicio y canal de soporte (Formlabs directo o distribuidor autorizado).",
  "ref": "—",
  "como": "Orden de compra, certificado de garantía y contrato con el proveedor.",
  "tag": "POR VERIFICAR",
  "caps": "35"
 },
 {
  "id": "V05",
  "cat": "Firmware y software",
  "dato": "Versión de firmware instalada.",
  "ref": "Las fuentes dan rutas distintas: «Settings › Firmware Updates» (artículo de actualización, Form 4), «Settings › System › Printer Details › Firmware Version» (artículo genérico) y «Settings › System › Printer Info» (PreForm Software Issues). También puede consultarse en PreForm: «Edit Job Setup › Firmware Update». [oficial]",
  "como": "Comprobar en la pantalla de la unidad cuál de las rutas existe, registrar la versión y corregir el manual.",
  "tag": "POR VERIFICAR",
  "caps": "7 32 35"
 },
 {
  "id": "V06",
  "cat": "Firmware y software",
  "dato": "Rutas de menú citadas en el manual con el firmware instalado.",
  "ref": "Los artículos oficiales usan rutas distintas según el artículo y la versión, por ejemplo: «Settings › Analytics» o «Settings › General › Analytics»; «Settings › General › About this printer › Storage»; «Settings › Tools › Calibration › Z-Axis Fine Tune»; «Settings › Configuration › Camera»; «Settings › Configuration › Resin preheating». [oficial]",
  "como": "Recorrer los menús en la unidad y anotar las diferencias para corregir los capítulos afectados.",
  "tag": "POR VERIFICAR",
  "caps": "7 8 21 31 32"
 },
 {
  "id": "V07",
  "cat": "Firmware y software",
  "dato": "Funciones que dependen de la versión de firmware.",
  "ref": "Tiempo personalizado de la lámina de limpieza: firmware 1.15.0 o posterior. Fit Tuning: 1.10.0 o posterior. Open Material Mode: 1.6.0 o posterior. El error 1.1.1 se eliminó en la versión 1.4. [oficial]",
  "como": "Contrastar con la versión registrada en V05 y con las notas de versión de firmware.",
  "tag": "POR VERIFICAR",
  "caps": "21 25 32"
 },
 {
  "id": "V08",
  "cat": "Firmware y software",
  "dato": "Versión de PreForm y sistema operativo de la computadora asignada.",
  "ref": "PreForm requiere Windows 10 de 64 bits o macOS 13 o posterior. La versión se consulta en «Help › About PreForm». Open Material Mode requiere PreForm 3.38.1 o posterior. [oficial]",
  "como": "Computadora asignada a la impresora.",
  "tag": "POR VERIFICAR",
  "caps": "8 14 35"
 },
 {
  "id": "V09",
  "cat": "Firmware y software",
  "dato": "Procedimiento institucional para actualizar el firmware y PreForm (quién autoriza, con qué frecuencia y por qué vía si la red está restringida).",
  "ref": "Formlabs recomienda mantener el firmware y PreForm actualizados. La actualización manual se hace desde PreForm: «Edit Job Setup › Firmware Update › Upload File». También se puede volver a una versión anterior compatible con el modelo y con PreForm. [oficial]",
  "como": "Definirlo con el responsable del equipo y con Seguridad Informática.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "32"
 },
 {
  "id": "V10",
  "cat": "Firmware y software",
  "dato": "Persona que autoriza un restablecimiento de fábrica (factory reset).",
  "ref": "El restablecimiento de fábrica borra los trabajos en cola, la configuración personalizada, las conexiones de red y los registros de diagnóstico. Se hace en «Settings › General › Factory reset» o manteniendo pulsado el botón situado sobre el puerto USB. [oficial]",
  "como": "Designación del responsable. Comprobar físicamente la ubicación del botón en la unidad.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "31 32"
 },
 {
  "id": "V11",
  "cat": "Red y seguridad informática",
  "dato": "Método de conexión autorizado (USB, Ethernet o Wi-Fi).",
  "ref": "USB-C 2.0; Ethernet a 1000 Mbit con cable CAT-5 blindado; Wi-Fi de 2,4 y 5 GHz, IEEE 802.11 b/g/n/ac, WPA/WPA2. [oficial]",
  "como": "Autorización escrita de Seguridad Informática. No registrar en el manual direcciones IP, nombres de red ni contraseñas.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "8"
 },
 {
  "id": "V12",
  "cat": "Red y seguridad informática",
  "dato": "Compatibilidad del Wi-Fi con WPA3 o con redes empresariales (802.1X).",
  "ref": "Las fuentes solo mencionan WPA/WPA2. [oficial]",
  "como": "Consultar a Formlabs o al distribuidor y a TI.",
  "tag": "POR VERIFICAR",
  "caps": "8"
 },
 {
  "id": "V13",
  "cat": "Red y seguridad informática",
  "dato": "Si el hardware Wi-Fi está deshabilitado físicamente.",
  "ref": "Formlabs documenta cómo deshabilitar físicamente el Wi-Fi con un puente de 2 pines (2,54 mm) en la placa. [oficial]",
  "como": "Lo comprueba o realiza un técnico autorizado; dejar constancia en el registro interno.",
  "tag": "TÉCNICO AUTORIZADO",
  "caps": "8 35"
 },
 {
  "id": "V14",
  "cat": "Red y seguridad informática",
  "dato": "Uso de Dashboard, Remote Assistance y analítica (Share print logs / Share post-print photos).",
  "ref": "Dashboard requiere Internet, registro de la impresora y el registro de datos activado; el firewall debe permitir *.formlabs.com por el puerto 443. Remote Assistance está en «Settings › Support». [oficial]",
  "como": "Autorización de Seguridad Informática y registro del estado configurado en la unidad.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "8 35"
 },
 {
  "id": "V15",
  "cat": "Red y seguridad informática",
  "dato": "Estado de la cámara integrada (habilitada, deshabilitada o retirada).",
  "ref": "Se configura en «Settings › Configuration › Camera». La cámara puede deshabilitarse, cubrirse o retirarse, y está a la izquierda de la torre Z. [oficial]",
  "como": "Política de privacidad y seguridad institucional; registro interno.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "7 8"
 },
 {
  "id": "V16",
  "cat": "Red y seguridad informática",
  "dato": "Canal seguro para enviar registros de diagnóstico a soporte sin conexión directa a Internet.",
  "ref": "Sin Internet, los registros se descargan desde PreForm: «Edit Job Setup › impresora › Download Logs» (archivo FORMLOGS). Con Internet: «Settings › Support › Send diagnostic information». [oficial]",
  "como": "Probar la descarga en la unidad y definir con TI el medio de envío.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "31 35"
 },
 {
  "id": "V17",
  "cat": "Consumibles",
  "dato": "Tipo y generación de plataforma (Form 4 Build Platform o Form 4 Build Platform Flex).",
  "ref": "La lista de materiales para Form 4 incluye ambas plataformas. La Flex no es compatible con Durable, Flexible 80A ni Elastic 50A y debe estar bien ensamblada. [oficial]",
  "como": "Inspección física, factura y etiqueta del producto.",
  "tag": "POR VERIFICAR",
  "caps": "13 26"
 },
 {
  "id": "V18",
  "cat": "Consumibles",
  "dato": "Cantidad y estado de las plataformas (rayas profundas, rebabas).",
  "ref": "Las rebabas o rayas profundas en la plataforma pueden provocar errores de restos detectados (1.1.6, 1.1.7). [oficial]",
  "como": "Inventario e inspección visual.",
  "tag": "POR VERIFICAR",
  "caps": "13 26 33"
 },
 {
  "id": "V19",
  "cat": "Consumibles",
  "dato": "Tanques disponibles, resina asignada a cada uno y capas acumuladas.",
  "ref": "Se estima una vida de más de 75 000 capas (unas 190 impresiones). Es una estimación, no una vida útil universal. Formlabs recomienda un tanque por tipo de resina. [oficial]",
  "como": "Etiquetar cada tanque y consultar su estado en la pantalla de la impresora.",
  "tag": "POR VERIFICAR",
  "caps": "11 25"
 },
 {
  "id": "V20",
  "cat": "Consumibles",
  "dato": "Mezcladores disponibles y su asignación.",
  "ref": "Un mezclador por tanque. Formlabs recomienda reemplazar el mezclador cada vez que se reemplaza el tanque. [oficial]",
  "como": "Inventario y etiquetado.",
  "tag": "POR VERIFICAR",
  "caps": "12 25"
 },
 {
  "id": "V21",
  "cat": "Materiales",
  "dato": "Resinas en uso y su versión (código en la etiqueta del cartucho).",
  "ref": "Las versiones de un material son formulaciones distintas y pueden no ser mezclables. La versión se selecciona en «Edit Job Setup». [oficial]",
  "como": "Etiquetas de los cartuchos e inventario de materiales.",
  "tag": "POR VERIFICAR",
  "caps": "9 10 14"
 },
 {
  "id": "V22",
  "cat": "Materiales",
  "dato": "Versión de Grey Resin disponible.",
  "ref": "El historial oficial lista FLGPGR04 (2017), FLGPGR05 (abril de 2024, generación Form 4, no mezclable con versiones anteriores) y FLGPGR41 (marzo de 2025, mayor tenacidad, no mezclable). La lista de materiales para Form 4 descargada indica Grey Resin V5. [oficial]",
  "como": "Etiqueta del cartucho y lista de materiales de la versión de PreForm instalada.",
  "tag": "POR VERIFICAR",
  "caps": "9"
 },
 {
  "id": "V23",
  "cat": "Materiales",
  "dato": "Número de materiales compatibles con la Form 4.",
  "ref": "Las especificaciones descargadas mencionan 23 materiales; la lista de materiales para Form 4 descargada contiene 32. [oficial]",
  "como": "Consultar la lista vigente en PreForm o en el sitio de Formlabs al actualizar el manual.",
  "tag": "POR VERIFICAR",
  "caps": "3 9"
 },
 {
  "id": "V24",
  "cat": "Materiales",
  "dato": "Clasificación UL 94 de Flame Retardant Resin en piezas impresas en Form 4.",
  "ref": "La TDS declara UL 94 V-0 (3 mm) con probetas impresas en Form 3+/Form 3 a 50 µm, lavadas 10 min en IPA de 99 % o más y curadas a 70 °C durante 60 min. La TDS no menciona la Form 4. [TDS]",
  "como": "Solicitar a Formlabs datos para la Form 4. Mientras tanto, no afirmar V-0 para piezas impresas en esta impresora.",
  "tag": "POR VERIFICAR",
  "caps": "3 9"
 },
 {
  "id": "V25",
  "cat": "Materiales",
  "dato": "SDS vigentes en español de cada resina y solvente en uso.",
  "ref": "La SDS de Grey V5 en español incluye P280 («Utilizar guantes de protección, ropa de protección y protección ocular») y los controles de exposición de la sección 8. [SDS]",
  "como": "Descargar la SDS de cada material y versión, archivarla junto al equipo y revisarla en cada cambio de lote o versión.",
  "tag": "POR VERIFICAR",
  "caps": "2 9"
 },
 {
  "id": "V26",
  "cat": "Materiales",
  "dato": "Lote, fecha de vencimiento y condiciones de almacenamiento de los cartuchos.",
  "ref": "El lote tiene el formato AAAAMMDD. Almacenar entre 10 y 25 °C, en posición vertical y sin sol directo; no guardar el cartucho en la impresora. La resina vencida presenta viscosidad alta o grumos. [oficial]",
  "como": "Revisión periódica del inventario y registro de temperatura del almacén.",
  "tag": "POR VERIFICAR",
  "caps": "9 10"
 },
 {
  "id": "V27",
  "cat": "Materiales",
  "dato": "Lotes de cartuchos de la familia Tough en existencia (anteriores o posteriores a 20251022).",
  "ref": "Con el «Error 1.227.5», los lotes 20251022 o posteriores pueden seguir usándose; los anteriores deben dejar de usarse y debe contactarse a soporte. [oficial]",
  "como": "Revisar el número de lote en la parte inferior de cada cartucho.",
  "tag": "POR VERIFICAR",
  "caps": "10 31"
 },
 {
  "id": "V28",
  "cat": "Materiales",
  "dato": "Uso de Open Material Mode.",
  "ref": "Licencia de pago único por impresora; requiere firmware 1.6.0 o posterior y PreForm 3.38.1 o posterior. Se activa en «Settings › General › Advanced capabilities» y requiere Internet durante la activación. Con OMM el tanque se llena a mano. [oficial]",
  "como": "Decisión del responsable del equipo, con autorización de Seguridad Informática para la activación.",
  "tag": "OPCIONAL",
  "caps": "9 10 14"
 },
 {
  "id": "V29",
  "cat": "Posprocesado",
  "dato": "Generación de Form Wash (V1 o V2).",
  "ref": "Form Wash V2: balde de hasta 16,22 L, hidrómetro y perilla. Los mensajes difieren entre generaciones (p. ej., V1: «MOTOR JAMMED - Power down and clear obstructions»). [oficial]",
  "como": "Inspección física y etiqueta del equipo.",
  "tag": "POR VERIFICAR",
  "caps": "17 29"
 },
 {
  "id": "V30",
  "cat": "Posprocesado",
  "dato": "Generación de Form Cure (V1 o V2).",
  "ref": "Form Cure V2: dos calentadores de 450 W, hasta 100 °C, 48 LED de 405 nm y perilla. Las tablas de tiempo y temperatura son distintas para cada generación. [oficial]",
  "como": "Inspección física y etiqueta del equipo.",
  "tag": "POR VERIFICAR",
  "caps": "19 29"
 },
 {
  "id": "V31",
  "cat": "Posprocesado",
  "dato": "Solvente de lavado en uso (IPA de 90 % o más, TPM o Formlabs Resin Washing Solution) y su proveedor.",
  "ref": "La mayoría de las resinas se lavan con IPA de 90 % o más. El TPM requiere un segundo lavado con agua o IPA. No verter el solvente al desagüe. [oficial]",
  "como": "Registros de compras y SDS del solvente.",
  "tag": "POR VERIFICAR",
  "caps": "17"
 },
 {
  "id": "V32",
  "cat": "Posprocesado",
  "dato": "Disponibilidad de un hidrómetro y criterio para cambiar el solvente.",
  "ref": "Reemplazar la IPA cuando la concentración de resina llegue al 10 %, es decir, cuando la junta tórica del hidrómetro suba por encima de las alas. [oficial]",
  "como": "Inventario y registro de cambios de solvente.",
  "tag": "POR VERIFICAR",
  "caps": "17 29 34"
 },
 {
  "id": "V33",
  "cat": "Posprocesado",
  "dato": "Tablas oficiales de lavado y poscurado por material, versión y generación de equipo, disponibles sin conexión.",
  "ref": "Los tiempos dependen del material; el sobrecurado es aceptable salvo indicación contraria. No se deben superar los tiempos de lavado recomendados. [oficial]",
  "como": "Descargar e imprimir las tablas vigentes y revisarlas al incorporar materiales nuevos.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "17 19"
 },
 {
  "id": "V34",
  "cat": "Posprocesado",
  "dato": "Zona y método de secado de piezas.",
  "ref": "Secar por completo antes de curar, con aire comprimido o un ventilador; el solvente residual empaña el Form Cure y debilita las piezas. [oficial]",
  "como": "Definir una zona ventilada, sin fuentes de ignición ni calentadores domésticos.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "18"
 },
 {
  "id": "V35",
  "cat": "Posprocesado",
  "dato": "Horas de uso de los LED de la Form Cure V2.",
  "ref": "Los módulos LED están clasificados para 660 h; las horas se consultan en «Settings › System › Statistics». [oficial]",
  "como": "Pantalla del Form Cure V2; registrar el valor en cada mantenimiento.",
  "tag": "POR VERIFICAR",
  "caps": "19 29 34"
 },
 {
  "id": "V36",
  "cat": "Seguridad",
  "dato": "EPP disponible: guantes de nitrilo o neopreno, gafas de seguridad, ropa de protección y protección respiratoria según la SDS.",
  "ref": "Usar guantes de nitrilo o neopreno, no de látex, y gafas de seguridad. Para la piel, agua y jabón (no IPA). Protección respiratoria según la sección 8 de la SDS. [SDS] [oficial]",
  "como": "Evaluación de Seguridad Industrial e inventario de EPP.",
  "tag": "POR VERIFICAR",
  "caps": "2"
 },
 {
  "id": "V37",
  "cat": "Seguridad",
  "dato": "Ventilación del área y uso del puerto opcional de extracción de humos.",
  "ref": "La Form 4 tiene un puerto trasero opcional de extracción de humos. Form Wash y Form Cure deben operar a 18–28 °C en un área ventilada. [oficial]",
  "como": "Evaluación de Seguridad Industrial y salud ocupacional.",
  "tag": "OPCIONAL",
  "caps": "2 5 24"
 },
 {
  "id": "V38",
  "cat": "Seguridad",
  "dato": "Almacenamiento de IPA y cantidades máximas permitidas en el área.",
  "ref": "La IPA es inflamable. No operar el Form Wash con el cable o el enchufe dañados. [oficial]",
  "como": "Normas de Seguridad Industrial y de prevención de incendios.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "2 17"
 },
 {
  "id": "V39",
  "cat": "Seguridad",
  "dato": "Kit de derrames, lavaojos y plan de respuesta a emergencias del área.",
  "ref": "—",
  "como": "Seguridad Industrial y plan de emergencia de la instalación.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "2 30"
 },
 {
  "id": "V40",
  "cat": "Seguridad",
  "dato": "Vigencia del contacto de emergencia química en Panamá.",
  "ref": "Resin Care indica ChemTel +01-813-248-0585, contrato MIS4707563. [oficial]",
  "como": "Confirmar en la SDS de cada lote y con Seguridad Industrial.",
  "tag": "POR VERIFICAR",
  "caps": "2 35"
 },
 {
  "id": "V41",
  "cat": "Instalación",
  "dato": "Temperatura del área de trabajo.",
  "ref": "La Form 4 opera entre 18 y 28 °C; fuera de ese rango pueden aparecer los errores 1.3.1 y 1.3.3. [oficial]",
  "como": "Medición con termohigrómetro y registro periódico.",
  "tag": "POR VERIFICAR",
  "caps": "5 24"
 },
 {
  "id": "V42",
  "cat": "Instalación",
  "dato": "Circuito eléctrico, tomacorriente y uso de UPS.",
  "ref": "Requiere 100–240 VAC, 50/60 Hz, máximo 4,8 A y 480 W. Ante el «Error 1.226.5», Formlabs sugiere otro tomacorriente o un UPS. [oficial]",
  "como": "Revisión con Mantenimiento Eléctrico.",
  "tag": "OPCIONAL",
  "caps": "5 6"
 },
 {
  "id": "V43",
  "cat": "Instalación",
  "dato": "Espacio físico disponible.",
  "ref": "Espacio requerido: 40,7 × 47,8 × 84,4 cm. Ubicar lejos de polvo y chispas, con acceso al interruptor trasero y al filtro de malla. [oficial]",
  "como": "Medición en sitio.",
  "tag": "POR VERIFICAR",
  "caps": "5"
 },
 {
  "id": "V44",
  "cat": "Herramientas",
  "dato": "Herramientas incluidas con la impresora.",
  "ref": "Disco de nivelación, cuñas de alineación, llaves hexagonales (incluida la de 4 mm para alinear la plataforma) y raspador plástico, guardados en el portaherramientas (tool caddy). [oficial]",
  "como": "Inventario del kit de accesorios.",
  "tag": "POR VERIFICAR",
  "caps": "21 33"
 },
 {
  "id": "V45",
  "cat": "Herramientas",
  "dato": "Insumos de limpieza disponibles.",
  "ref": "IPA de 90 % o más, toallas de papel de baja pelusa, microfibra, PEC*PAD, guantes de nitrilo, filtro de pintura fino o de 190 µm, jeringa e hisopos. [oficial]",
  "como": "Inventario y punto de reposición.",
  "tag": "POR VERIFICAR",
  "caps": "24 25 30 33"
 },
 {
  "id": "V46",
  "cat": "Herramientas",
  "dato": "Lubricante para el husillo del eje Z.",
  "ref": "El artículo de limpieza indica Rheolube 362HB o una grasa de litio similar para rodamientos de bolas; la tabla de mantenimiento indica «light layer of lithium grease». [oficial]",
  "como": "Confirmar el producto con Formlabs o el distribuidor antes de comprarlo. Es el único punto de lubricación previsto.",
  "tag": "POR VERIFICAR",
  "caps": "28 33"
 },
 {
  "id": "V47",
  "cat": "Herramientas",
  "dato": "Herramientas impresas oficiales: herramienta de limpieza del husillo, cuña del cartucho Tough, bloque de Fit Tuning y herramienta de recorte del pasador.",
  "ref": "Formlabs las publica para imprimirlas. La herramienta de recorte del pasador solo debe usarla personal capacitado. [oficial]",
  "como": "Descargar los archivos oficiales, imprimirlos y guardarlos con el kit.",
  "tag": "OPCIONAL",
  "caps": "21 28 33"
 },
 {
  "id": "V48",
  "cat": "Repuestos",
  "dato": "Repuestos de consumo en existencia: tanque, mezclador, plataforma, tiras de desgaste, filtro de malla trasero y cartuchos.",
  "ref": "El filtro de malla se reemplaza si no puede limpiarse. Los tanques se reemplazan por perforaciones, cortes, arrugas, desgaste o fallas que solo ocurren con ese tanque. [oficial]",
  "como": "Inventario y punto de reposición definidos por el responsable.",
  "tag": "POR VERIFICAR",
  "caps": "33"
 },
 {
  "id": "V49",
  "cat": "Repuestos",
  "dato": "Repuestos internos y quién los instala: LPU, unidad de retroiluminación, fuente de alimentación, SOM, placa base, pantalla táctil, ventiladores, seguros del tanque e imanes de enclavamiento.",
  "ref": "Su sustitución sigue guías de reparación con riesgo de descarga eléctrica (esperar 5 min tras desconectar). El LPU tiene vida útil limitada («Error 1.10.8»). [oficial]",
  "como": "Contrato de servicio con el distribuidor autorizado o Formlabs.",
  "tag": "TÉCNICO AUTORIZADO",
  "caps": "27 28 33"
 },
 {
  "id": "V50",
  "cat": "Operación",
  "dato": "Frecuencia de uso estimada (impresiones por semana, horas y materiales).",
  "ref": "—",
  "como": "Registro de uso durante los primeros meses, para ajustar el plan de mantenimiento preventivo.",
  "tag": "POR VERIFICAR",
  "caps": "23 34"
 },
 {
  "id": "V51",
  "cat": "Operación",
  "dato": "Responsable del equipo y operadores autorizados.",
  "ref": "—",
  "como": "Designación formal de la División de Ingeniería.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "1 34"
 },
 {
  "id": "V52",
  "cat": "Operación",
  "dato": "Valores de calibración de la unidad: nivelación, Z-Axis Fine Tune (Z Offset) y Fit Tuning por material.",
  "ref": "Z-Axis Fine Tune se ajusta en pasos de 50 µm entre −1000 y +1000 µm. Align build platform restablece el Z Offset. Fit Tuning va de +20 a −20 por material, versión y espesor de capa. [oficial]",
  "como": "Registrar los valores en la bitácora tras cada ajuste.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "21 34"
 },
 {
  "id": "V53",
  "cat": "Residuos",
  "dato": "Procedimiento institucional de residuos: resina líquida, resina curada, IPA o TPM contaminados, cartuchos y tanques vacíos, toallas y guantes.",
  "ref": "La resina líquida puede ser residuo peligroso y debe ir a una corriente de residuos químicos. No verter resina ni solventes al desagüe. Algunos artículos oficiales describen el curado al sol y la eliminación como residuo común, pero eso depende de la normativa local. [oficial]",
  "como": "Ambiente y Seguridad Industrial, según la normativa panameña. La resina curada no se considera automáticamente residuo ordinario.",
  "tag": "RECOMENDACIÓN ACP PROPUESTA",
  "caps": "2 17 30"
 },
 {
  "id": "V54",
  "cat": "Accesorios",
  "dato": "Accesorios presentes: Finish Kit, Form Wash, Form Cure, extracción de humos y plataformas adicionales.",
  "ref": "El Finish Kit es un accesorio opcional para la generación Form 4. [oficial]",
  "como": "Inventario físico.",
  "tag": "OPCIONAL",
  "caps": "17 19 33"
 },
 {
  "id": "V55",
  "cat": "Datos dudosos",
  "dato": "Texto oficial del «Error 1.5.1: Backlight overheating».",
  "ref": "El artículo oficial indica comprobar que el ambiente esté «below 18 °C (64 °F)», lo que contradice el rango de operación de 18–28 °C. Probable errata (28 °C). [oficial]",
  "como": "Consultar a Formlabs o al distribuidor y comparar con el texto en pantalla si aparece el error.",
  "tag": "POR VERIFICAR",
  "caps": "31"
 },
 {
  "id": "V56",
  "cat": "Datos dudosos",
  "dato": "Fuente oficial específica para el caso «Form Wash no enciende».",
  "ref": "Los artículos descargados del Form Wash V2 solo cubren la pantalla sin respuesta y los pasos generales; no hay un procedimiento específico para un equipo sin alimentación. [oficial]",
  "como": "Consultar a Formlabs o al distribuidor; mientras tanto, escalar a soporte.",
  "tag": "POR VERIFICAR",
  "caps": "29 35"
 },
 {
  "id": "V57",
  "cat": "Datos dudosos",
  "dato": "Artículos individuales de defectos (Non-Adherence, Overcompression, Delamination, Raft silhouetting) no incluidos en el paquete offline.",
  "ref": "El artículo general «Diagnosing a print failure» remite a artículos específicos por defecto. [oficial]",
  "como": "Descargarlos e incorporarlos al paquete offline en la próxima revisión del manual.",
  "tag": "POR VERIFICAR",
  "caps": "16 22"
 }
];
