/* =====================================================================
   Datos por verificar — Manual interactivo Modix BIG-Meter V4.
   Cada dato se clasifica en una de las 7 categorías del manual. «doc» resume lo que dice la
   documentación consultada (Modix Support Gen4/V4, Duet3D, fabricantes); «como» indica cómo
   confirmarlo en el equipo del Canal de Panamá sin riesgo. Ningún dato de red, dirección IP,
   contraseña o credencial se registra en este manual.
   ===================================================================== */
(function () {
  'use strict';
  var PV = 'POR VERIFICAR', OM = 'OFICIAL MODIX', OD = 'OFICIAL DUET3D', OC = 'OFICIAL DEL COMPONENTE',
    ACP = 'RECOMENDACIÓN ACP PROPUESTA', OPC = 'OPCIONAL', TEC = 'TÉCNICO AUTORIZADO';
  function v(id, cat, cap, dato, doc, como) { MDX.ver({ id: id, dato: dato, cat: cat, doc: doc, como: como, cap: cap }); }

  /* ---------------- POR VERIFICAR (datos propios del equipo instalado) ---------------- */
  v('ver-duet', PV, 'mant-electronica', 'Modelo y revisión de la placa principal',
    'La especificación Gen4 de la BIG-Meter indica una Duet 2 WiFi con controladores TMC2660.',
    'Enviar `M115` desde la consola de DWC o del PanelDue: la respuesta muestra la placa y la versión de firmware. Anotar el resultado en la bitácora. No abrir la caja electrónica para comprobarlo.');
  v('ver-duex', PV, 'mant-electronica', 'Placa de expansión Duex 5',
    'Modix incluye la Duex 5 en la BIG-Meter Gen4 (finales de carrera X-F-S, X-B-S, Y-S, Y-1-S, entrada «Z-Offset Tool» y SRV).',
    'Enviar `M122` y comprobar que el informe menciona la expansión. Si hay dudas, un técnico autorizado lo confirma con el equipo apagado y desconectado.');
  v('ver-rrf', PV, 'firmware', 'Versión de RepRapFirmware instalada',
    'Modix soporta RepRapFirmware 3.5.3 para la V4 y pide no actualizar a la serie 3.6.',
    'Leer la versión con `M115` o en DWC (Settings → Machine-specific). Registrar la versión antes de cualquier cambio.');
  v('ver-dwc', PV, 'dwc', 'Versión de Duet Web Control',
    'DWC se distribuye junto con el firmware; debe coincidir con la versión de RepRapFirmware.',
    'Consultar DWC → Settings → General (versión de la interfaz) y compararla con la versión del firmware.');
  v('ver-paneldue', PV, 'pantalla', 'Modelo y firmware de la pantalla PanelDue',
    'La V4 usa una PanelDue 7i conectada con el cable de 4 hilos. El cable plano de 10 pines (CONN_SD) no es compatible con la BIG-Meter.',
    'Ver la versión en la pantalla de configuración del PanelDue y el tamaño de la pantalla. Anotar ambos datos.');
  v('ver-electrica', PV, 'seguridad', 'Configuración eléctrica de la instalación',
    'Modix indica que la Meter tiene 5 cables de alimentación, cada uno a una toma independiente protegida con 15 A o más, sin regletas; ofrece como alternativa una PDU (Tripp Lite PDUH30HV, clavija NEMA L6-30P).',
    'Un electricista o técnico autorizado de la ACP verifica la tensión de la instalación, las tomas y sus protecciones con la impresora apagada. No modificar la instalación eléctrica.');
  v('ver-zonas-cama', PV, 'cama', 'Zonas y potencia de la cama caliente (discrepancia)',
    'La guía de ensamblaje de la Meter V4 describe 3 calentadores de 1000 W, cada uno con su controlador Autonics e interruptor; la ficha general de especificaciones menciona 1370 W y doble zona.',
    'Contar los controladores Autonics y los interruptores del frente del equipo. La potencia real la confirma un técnico en la placa del calentador, con el equipo desconectado y frío.');
  v('ver-temp-cama', PV, 'cama', 'Temperatura máxima de la cama (discrepancia)',
    'El ajuste del controlador Autonics publicado por Modix fija H-Su = 120 °C; la ficha de especificaciones indica 110 °C con cerramiento.',
    'Hasta confirmarlo, no programar más de 110 °C. Un técnico consulta el parámetro H-Su en el controlador sin modificarlo.');
  v('ver-paro-cama', PV, 'seguridad', '¿El paro de emergencia corta el calentador de la cama?',
    'Según Duet3D, M112 detiene motores y calentadores controlados por la Duet, pero no corta la fuente. En la Meter la cama se controla con controladores Autonics alimentados desde la red, independientes de la Duet.',
    'Un técnico autorizado lo comprueba en una prueba controlada. Mientras no se confirme, después de un paro de emergencia apagar también los interruptores de la cama.');
  v('ver-m140', PV, 'gcode', 'Aplicabilidad de M140 y M190 a la cama',
    'La cama de la Meter V4 la regulan los controladores Autonics; el fusible azul de la Duet para la cama no se usa por defecto.',
    'Revisar en modo de solo lectura si config.g define un calentador de cama. Confirmar con un técnico antes de usar M140 o M190 en el laminador.');
  v('ver-cama-reposo', PV, 'seguridad', 'Comportamiento de la cama con los motores Z sin energía',
    'La cama de gran masa se mueve con husillos de bolas. Modix advierte mover los ejes lentamente con el equipo apagado porque los motores generan corriente de retorno.',
    'Observar con un técnico si la cama mantiene su posición tras apagar. Nunca colocar manos u objetos bajo la cama.');
  v('ver-cabezales', PV, 'especificaciones', 'Tipo de cabezal instalado',
    'El cabezal Griffin de la V4 lleva extrusor Bondtech BMG-M espejado, heatbreak Copperhead, sensor PT1000, calentador de 50 W, boquillas Volcano, ventilador del disipador de 40 mm, ventilador de capa, funda de silicona, LED, final de carrera óptico y cable de horquilla para el Z-offset.',
    'Inspección visual con el cabezal frío y el equipo detenido, comparando con las fotos del capítulo 3.');
  v('ver-boquillas', PV, 'mant-hotends', 'Diámetro y material de las boquillas instaladas',
    'Modix entrega boquillas Volcano de latón de 0.4, 0.6 y 0.8 mm; hay boquillas endurecidas como accesorio. El puck y la herramienta de Z-offset no funcionan con boquillas con punta de rubí o recubiertas.',
    'Leer la marca grabada en la boquilla con el hotend frío y anotarla por cabezal (T0 y T1).');
  v('ver-idex', PV, 'idex', 'Presencia y configuración del IDEX',
    'En la Gen4 el IDEX es opcional. El cabezal secundario usa el eje U y su archivo config_probe_secondary.g.',
    'Comprobar que hay dos cabezales y que DWC muestra los ejes X, Y, U y Z y dos herramientas.');
  v('ver-auto-dual', PV, 'idex', 'Herramienta de calibración IDEX automática o puck',
    'Modix ofrece el puck para el Z-offset y una herramienta de calibración IDEX automática (macros «Setup IDEX Auto Calibration» y «Run IDEX Auto Calibration»). Con la herramienta instalada, las macros del puck se renombran con el prefijo «puck_».',
    'Ver en DWC → Macros qué juego de macros existe y si está el archivo idex_auto_variables.g en la carpeta del sistema.');
  v('ver-zc0-zc1', PV, 'idex', 'Conectores ZC0 y ZC1 tras instalar la herramienta IDEX',
    'ZC0 es el conector de horquilla del cabezal primario (extremo del cable IGUS gris) y ZC1 el del secundario (caja lateral pequeña). El cable del puck se divide en ZC0 y ZC1. La documentación consultada no indica conectarlos ni desconectarlos durante la calibración.',
    'POR VERIFICAR EN EL EQUIPO. Un técnico autorizado documenta con fotos su estado, con el equipo apagado y desconectado. Nunca manipularlos con la electrónica energizada.');
  v('ver-sensores-filamento', PV, 'mant-sensores', 'Sensores de filamento (detector de atascos)',
    'La V4 usa un detector de atascos de tipo encoder por cabezal, conectado a las entradas «Clog E0» y «Clog E1» de la Duet.',
    'Consultar su configuración con `M591 D0` y `M591 D1` (solo consulta).');
  v('ver-finales', PV, 'finales', 'Finales de carrera instalados',
    'Ópticos X-F-S y X-B-S (X delantero y trasero), Y-S (primario, en el cabezal) e Y-1-S (secundario). El BLTouch usa la entrada LVL y la señal SRV. En la V4 el origen está en la esquina delantera izquierda.',
    'Con los ejes detenidos, consultar `M119` o el complemento Endstop Monitor de DWC.');
  v('ver-detector-choque', PV, 'mant-sensores', 'Detector de choque',
    'Sensor inductivo conectado a la entrada Z-stop de la Duet. config.g contiene `M581 P2 T0 S0 R0`, que provoca un paro de emergencia al activarse.',
    'Revisar config.g en modo de solo lectura y comprobar que el LED del detector está apagado en reposo.');
  v('ver-macros', PV, 'archivos', 'Macros instaladas y sus nombres',
    'Los nombres de las macros de Modix cambian según la versión de la configuración (por ejemplo, Initialization, Probe Calibration, Z-offset Calibration, IDEX Dual Auto-Z, PID tune, WiFi reset).',
    'Exportar o fotografiar la lista de DWC → Macros y compararla con los nombres usados en este manual.');
  v('ver-laminador', PV, 'laminador', 'Laminador usado en el taller',
    'Modix publica perfiles Meter_V4 para OrcaSlicer, PrusaSlicer, Simplify3D y Cura.',
    'Confirmar con el responsable del taller y con TI qué laminador y versión están autorizados e instalados.');
  v('ver-superficie', PV, 'cama', 'Superficie de impresión instalada',
    'De fábrica: tres placas Mic6 de 6.35 mm con lámina PEI adhesiva 3M. La cama magnética es un accesorio.',
    'Inspección visual con la cama fría.');
  v('ver-diametro-filamento', PV, 'laminado', 'Diámetro de filamento en el laminador',
    'La Meter usa filamento de 1.75 mm; Cura propone 2.85 mm por defecto, lo que provoca subextrusión.',
    'Revisar el perfil del laminador antes de la primera impresión.');

  /* ---------------- OFICIAL MODIX ---------------- */
  v('mdx-volumen', OM, 'especificaciones', 'Volumen de impresión y dimensiones',
    'BIG-Meter Gen4: 1010 × 1010 × 1010 mm de volumen; equipo de 1739 × 1424 × 1808 mm; unos 200 kg de envío.',
    'Comparar con la placa de identificación del equipo.');
  v('mdx-firmware', OM, 'firmware', 'Firmware soportado',
    'RepRapFirmware 3.5.3. No actualizar a la serie 3.6.',
    'Solo un técnico autorizado actualiza el firmware, con respaldo previo.');
  v('mdx-electronica-apagada', OM, 'seguridad', 'Pruebas eléctricas con la máquina apagada',
    '«Todos los procedimientos que impliquen probar componentes electrónicos deben hacerse con la máquina apagada». No abrir la caja de control sin desconectarla. Hay etiquetas de energía almacenada (esperar 1 minuto) y de múltiples fuentes.',
    'Verificar que las etiquetas estén visibles en el equipo.');
  v('mdx-supervision', OM, 'seguridad', 'Supervisión y detección de humo',
    'Modix pide no dejar la impresora sin supervisión y disponer de detección de humo y llama.',
    'Confirmar con Seguridad Ocupacional el detector y el extintor del área.');
  v('mdx-z-offset', OM, 'calibracion', 'Rangos válidos del Z-offset',
    'Primario: G31 Z entre 1 y 3 mm (config_probe.g); un valor negativo implica riesgo de choque. Secundario: G10 P1 Z entre −1 y +1 mm (config_probe_secondary.g); no editar a mano, repetir la calibración.',
    'Consultar con `G31` (solo lectura) después de calibrar.');
  v('mdx-cama-fria', OM, 'idex', 'Cama fría para el Z-offset automático',
    'Las calibraciones automáticas con puck o con la herramienta IDEX se hacen con la cama apagada, a temperatura ambiente, y con las boquillas limpias.',
    'Comprobar la temperatura en los controladores Autonics antes de lanzar la macro.');
  v('mdx-tilt', OM, 'calibracion', 'Diferencia de altura entre esquinas',
    'Si las esquinas difieren más de 5 mm el cabezal puede dañarse; se corrige con la impresora apagada girando la polea grande inferior, no la rosca del husillo. Si el mapa de alturas muestra más de 2 mm entre esquinas, repetir la calibración de inclinación.',
    'Revisar el mapa de alturas en DWC.');
  v('mdx-lubricacion', OM, 'mant-guias', 'Lubricación de guías y husillos',
    'Cada 3 meses (o ante ruido, desplazamientos de capa o corrosión): guías HIWIN MGW9H y husillos TBI SFU1204 con Mobil Vactra Oil No. 2 SLC.',
    'Registrar cada lubricación en la bitácora.');
  v('mdx-boquilla', OM, 'mant-hotends', 'Apriete en caliente de la boquilla',
    'Apretar a 270 °C como mínimo (15 °C por encima de la temperatura de impresión), con unos 2 N·m y llave de 7 mm. Cambiar la boquilla cada 3 a 6 meses.',
    'Usar guantes térmicos; trabajo del operador capacitado.');
  v('mdx-cama-consigna', OM, 'cama', 'Consigna de temperatura de la cama',
    'Programar 5 °C más que la temperatura deseada (el sensor está bajo la placa gruesa); con cama magnética, de 3 a 5 °C adicionales.',
    'Medir la superficie con termómetro infrarrojo si se requiere precisión.');
  v('mdx-pei', OM, 'cama', 'Limpieza del PEI',
    'Alcohol isopropílico de 90 % o más con la cama fría. No usar acetona. El PETG puede adherirse en exceso.',
    'Seguir la guía de limpieza de la cama.');
  v('mdx-tensor', OM, 'mant-extrusores', 'Tensor del extrusor Bondtech',
    'Apretar por completo y aflojar 1 a 2 vueltas para filamento rígido o 3 a 4 para flexible; par máximo de 0.4 N·m. El extrusor no está cubierto por la garantía.',
    'Revisar la posición del tornillo tensor al cambiar de material.');
  v('mdx-pid', OM, 'mant-hotends', 'Afinación PID del hotend',
    'Macros de PID entre 220 y 270 °C para E0 y E1, unos 10 minutos, con parámetro F para el ventilador; resultados en PID_tune_E0.g y PID_tune_E1.g.',
    'Ejecutar con supervisión y el equipo despejado.');

  /* ---------------- OFICIAL DUET3D ---------------- */
  v('duet-m112', OD, 'seguridad', 'Efecto de M112 (paro de emergencia)',
    'Los movimientos se interrumpen, la Duet se apaga y motores y calentadores quedan desactivados; la fuente de alimentación NO se apaga. Se reinicia con M999 o el botón de reinicio.',
    'Comprobar el estado «Halted» en la pantalla tras un paro.');
  v('duet-rssi', OD, 'red', 'Calidad de la señal WiFi',
    'En el informe de `M122`: −30 a −50 dBm buena, −50 a −60 aceptable, −60 a −70 marginal, por debajo de −70 débil.',
    'Consultar `M122` y anotar solo el valor de señal, nunca nombres de red ni direcciones.');
  v('duet-ssid', OD, 'red', 'Redes guardadas en el módulo WiFi',
    'M587 almacena redes; el nombre distingue mayúsculas y minúsculas y conviene evitar caracteres especiales. M588 olvida una red.',
    'La configuración de red la realiza TI.');
  v('duet-heater-fault', OD, 'resolucion', 'Falla de calentador',
    'RepRapFirmware apaga el calentador si la lectura se aparta del modelo térmico (por ejemplo, «temperature excursion exceeded») o si el sensor marca circuito abierto o en corto. M562 reinicia la falla.',
    'Corregir la causa antes de reiniciar la falla; si se repite, avisar a un técnico.');
  v('duet-endstop-led', OD, 'finales', 'LED de estado de las entradas de final de carrera',
    'La Duet 2 WiFi tiene LED de estado en las entradas de final de carrera.',
    'Solo un técnico observa los LED, con la caja cerrada o con autorización.');

  /* ---------------- OFICIAL DEL COMPONENTE ---------------- */
  v('cmp-bltouch-led', OC, 'bltouch', 'Indicaciones del LED del BLTouch',
    'ANTCLABS: autoprueba al encender (despliega y retrae la punta); LED rojo fijo = normal; parpadeo = alarma.',
    'Observar el BLTouch al encender el equipo.');
  v('cmp-hiwin', OC, 'mant-guias', 'Bloques de las guías lineales',
    'Si un bloque se sale del riel pierde sus bolas; Modix advierte que no está cubierto por la garantía.',
    'No retirar los topes de las guías.');
  v('cmp-husillo', OC, 'mant-husillos', 'Tuerca de bolas del husillo Z',
    'La tuerca de bolas no debe salir del husillo (las bolas se pierden).',
    'Solo técnico autorizado en desmontajes.');
  v('cmp-autonics', OC, 'cama', 'Parámetros del controlador Autonics',
    'Modix publica los ajustes (H-Su, PAr2, t = 0.5, autoajuste AT con ambos interruptores encendidos) según el manual del fabricante Autonics.',
    'No modificar parámetros; un técnico los revisa contra el manual del fabricante.');
  v('cmp-fuente', OC, 'mant-electronica', 'Fuente de alimentación',
    'Fuente Meanwell de 24 V y 280 W según la especificación Gen4.',
    'Un técnico lee la etiqueta de la fuente con el equipo desconectado.');

  /* ---------------- RECOMENDACIÓN ACP PROPUESTA ---------------- */
  v('acp-red', ACP, 'red', 'Datos de red y acceso remoto',
    'Este manual no registra direcciones IP, nombres de red, contraseñas ni credenciales.',
    'Solicitarlos a TI de la ACP. No exponer la impresora a internet, no abrir puertos y no crear redes ni puntos de acceso sin autorización de TI.');
  v('acp-respaldo', ACP, 'archivos', 'Respaldo de la configuración',
    'Respaldar las carpetas del sistema y de macros antes de cualquier cambio de configuración o firmware.',
    'Guardar la copia en un medio institucional autorizado.');
  v('acp-bitacora', ACP, 'mant-plan', 'Bitácora del equipo',
    'Registrar calibraciones, mantenimientos, fallas y cambios de configuración.',
    'Usar el módulo de bitácora del manual o el formato del taller.');
  v('acp-humedad', ACP, 'materiales', 'Humedad ambiental en Panamá',
    'La humedad relativa alta degrada el filamento higroscópico.',
    'Almacenar el filamento en contenedores cerrados con desecante y secarlo antes de imprimir si es necesario.');
  v('acp-repuestos', ACP, 'herramientas', 'Inventario de repuestos',
    'Propuesta: boquillas, tubo PTFE, fusibles de cuchilla mini, funda de silicona, sensor PT1000 y calentador de repuesto.',
    'Verificar existencias en el inventario del taller.');
  v('acp-epp', ACP, 'seguridad', 'Equipo de protección personal',
    'Guantes térmicos para trabajos en el hotend y lentes de seguridad para retirar piezas.',
    'Confirmar con Seguridad Ocupacional.');

  /* ---------------- OPCIONAL ---------------- */
  v('opc-filtro', OPC, 'mant-electronica', 'Filtro de aire del cerramiento', 'Accesorio de Modix para el cerramiento.', 'Verificar si está instalado.');
  v('opc-pdu', OPC, 'seguridad', 'PDU inteligente', 'Accesorio que concentra las tomas de alimentación de la Meter.', 'Verificar si está instalado; su instalación es de técnico.');
  v('opc-ups', OPC, 'encendido', 'UPS y recuperación tras corte de energía', 'Modix menciona un UPS de 390 W y la macro «Power out recovery» (con presencia del operador y la cama a la temperatura original).', 'Verificar si existe UPS en la instalación.');
  v('opc-secador', OPC, 'materiales', 'Secador de filamento', 'Accesorio de Modix.', 'Verificar si existe en el taller.');
  v('opc-cama-magnetica', OPC, 'cama', 'Cama magnética', 'Accesorio; requiere sumar de 3 a 5 °C a la consigna.', 'Verificar la superficie instalada.');
  v('opc-boquillas-endurecidas', OPC, 'mant-hotends', 'Boquillas endurecidas', 'Accesorio para materiales abrasivos.', 'Verificar en inventario.');
  v('opc-kits', OPC, 'herramientas', 'Kits de mantenimiento básico y avanzado', 'Kits de Modix con repuestos y herramientas.', 'Verificar en inventario.');
  v('opc-estante', OPC, 'filamento', 'Estante de carretes', 'Accesorio de Modix para carretes.', 'Verificar si está instalado.');

  /* ---------------- TÉCNICO AUTORIZADO ---------------- */
  v('tec-caja', TEC, 'mant-electronica', 'Apertura de la caja electrónica', 'Solo con el equipo apagado y desconectado de todas sus fuentes; esperar 1 minuto.', 'Registrar la intervención en la bitácora.');
  v('tec-fusibles', TEC, 'mant-electronica', 'Revisión de fusibles', 'Fusibles de cuchilla mini: verde = ventiladores; rojo = calentadores del hotend y motores; azul = cama (no usado por defecto).', 'Solo técnico, con el equipo desconectado.');
  v('tec-config', TEC, 'archivos', 'Edición de config.g y archivos de sonda', 'Los cambios en config.g, config_probe.g y similares afectan la seguridad del equipo.', 'Respaldo previo y registro del cambio.');
  v('tec-firmware', TEC, 'firmware', 'Actualización de firmware y del módulo WiFi', 'Incluye M997; Modix pide mantener RepRapFirmware 3.5.3.', 'Respaldo previo; coordinar con TI.');
  v('tec-hotend', TEC, 'mant-hotends', 'Reemplazo de calentador, PT1000 o heatbreak', 'Trabajo con calor y cableado del cabezal.', 'Con el equipo apagado; afinar PID después.');
  v('tec-cableado', TEC, 'mant-sensores', 'Revisión de cables y conectores de sensores', 'Nunca conectar ni desconectar sensores con la electrónica energizada.', 'Equipo apagado y desconectado.');
  v('tec-tilt-mecanico', TEC, 'calibracion', 'Corrección mecánica de la inclinación de la cama', 'Girar la polea grande inferior con la impresora apagada.', 'Dos personas; registrar la corrección.');
  v('tec-autonics', TEC, 'cama', 'Ajuste de los controladores Autonics y del calentador de la cama', 'Alimentados desde la red eléctrica.', 'Solo técnico; no modificar sin el manual del fabricante.');
})();
