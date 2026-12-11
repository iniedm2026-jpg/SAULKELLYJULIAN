/* =====================================================================
   ÍNDICE COMPLETO DEL MANUAL — fuente única de datos
   Marcadores en los ítems:
     [opcional]  función o accesorio opcional
     [verificar] dato o ruta que debe confirmarse en el equipo real
     [oficial]   procedimiento o dato documentado por Bambu Lab
     [ACP]       recomendación institucional (no oficial de Bambu Lab)
   ===================================================================== */
var H2S = window.H2S = window.H2S || {};

H2S.parts = [
  { id: 'I', titulo: 'Fundamentos', caps: [1, 2, 3] },
  { id: 'II', titulo: 'Puesta en marcha y operación', caps: [4, 5, 6, 7] },
  { id: 'III', titulo: 'Materiales, carga y calibración', caps: [8, 9, 10, 11] },
  { id: 'IV', titulo: 'Software e impresión', caps: [12, 13, 14, 15] },
  { id: 'V', titulo: 'Calidad de impresión', caps: [16, 17] },
  { id: 'VI', titulo: 'Mantenimiento', caps: [18, 19, 20, 21, 22] },
  { id: 'VII', titulo: 'Diagnóstico, gestión y anexos', caps: [23, 24, 25, 26] },
  { id: 'VIII', titulo: 'Accesorios opcionales', caps: [27] }
];

H2S.chapters = [
  {
    n: 1, id: 'introduccion', icon: 'book', nivel: 'Todos', titulo: 'Introducción y características generales',
    resumen: 'Qué es la H2S, para qué se usa en la División de Ingeniería y cuáles son sus especificaciones verificadas.',
    carpetas: ['01_Fotografias_Generales'],
    secciones: [
      { id: '1.1', t: 'Bienvenida, objetivo y alcance', items: ['Introducción humanizada', 'Objetivo del manual', 'Alcance: impresión 3D FDM con la H2S (los módulos láser y de corte quedan fuera, salvo que estén instalados) [verificar]', 'Público al que está dirigido: usuario nuevo, operador capacitado, técnico autorizado'] },
      { id: '1.2', t: 'Cómo usar este manual', items: ['Niveles de lectura y rutas de aprendizaje', 'Simbología de seguridad (PELIGRO, ADVERTENCIA, PRECAUCIÓN, AVISO)', 'Etiquetas: Oficial, Sugerencia institucional, Opcional, Por verificar', 'Búsqueda, marcadores y uso sin conexión'] },
      { id: '1.3', t: 'Qué es la impresión 3D FDM', items: ['Principio de fabricación por deposición de filamento fundido', 'Conceptos básicos: capa, perímetro, relleno, soporte, primera capa', 'Flujo de trabajo: modelo 3D → laminado → envío → impresión → postproceso'] },
      { id: '1.4', t: 'Cómo funciona la Bambu Lab H2S', items: ['Arquitectura CoreXY con cámara cerrada y calefacción activa [oficial]', 'Sistema de una sola boquilla con hotend de cambio rápido [oficial]', 'Diferencias con la H2D: una boquilla, cabezal distinto, mismo bastidor [oficial]', 'Sensores, cámaras e inteligencia de detección (resumen)'] },
      { id: '1.5', t: 'Aplicaciones en la División de Ingeniería', items: ['Prototipos y validación de forma y ensamble', 'Plantillas, guías y utillajes de taller', 'Maquetas y material didáctico', 'Criterios de cuándo NO usar impresión 3D (piezas críticas o estructurales) [ACP]'] },
      { id: '1.6', t: 'Ventajas y limitaciones', items: ['Ventajas: volumen grande, cámara calefactada, automatización de calibración', 'Limitaciones: anisotropía, tolerancias, materiales, tiempos de impresión', 'Limitaciones propias del equipo (una boquilla, purga en multicolor)'] },
      { id: '1.7', t: 'Especificaciones técnicas verificadas', items: ['Volumen de impresión 340 × 320 × 340 mm [oficial]', 'Boquilla hasta 350 °C; hotend all-metal con boquilla de acero endurecido [oficial]', 'Cama caliente hasta 120 °C [oficial]', 'Cámara con calentamiento activo hasta 65 °C [oficial]', 'Diámetros de boquilla 0.2 / 0.4 / 0.6 / 0.8 mm [oficial]', 'Filamento de 1.75 mm y materiales compatibles [oficial]', 'Velocidad 1000 mm/s y aceleración 20 000 mm/s² (máximas) [oficial]', 'Alimentación 100–120 / 200–240 VAC; potencia máxima con datos oficiales discrepantes [verificar]', 'Pantalla táctil de 5", Wi-Fi 2.4/5 GHz, 8 GB eMMC + puerto USB-A [oficial]', 'Dimensiones 492 × 514 × 626 mm y 30 kg [oficial]', 'Número de serie, variante y firmware del equipo ACP [verificar]'] },
      { id: '1.8', t: 'Configuración instalada en la ACP', items: ['Variante adquirida (H2S, AMS Combo o Laser Full Combo) [verificar]', 'AMS instalado: modelo y cantidad (AMS 2 Pro / AMS HT) [verificar]', 'Accesorios opcionales: Vision Encoder, botón de parada de emergencia, hotend de alto flujo [opcional]', 'Placas de impresión disponibles en el laboratorio [verificar]'] }
    ]
  },
  {
    n: 2, id: 'seguridad', icon: 'shield', nivel: 'Todos', titulo: 'Seguridad y recomendaciones generales',
    resumen: 'Riesgos, respuestas ante emergencias, apagado seguro y matriz de autorización del personal.',
    carpetas: ['02_Seguridad'], modulos: [{ sec: '2.1', m: 'senales' }],
    secciones: [
      { id: '2.1', t: 'Principios de seguridad y señalización', items: ['Palabras de señal ANSI Z535 / ISO 3864 usadas en el manual', 'Etiquetas de advertencia presentes en el equipo [verificar]', 'Equipo de protección personal recomendado [ACP]'] },
      { id: '2.2', t: 'Riesgos por altas temperaturas', items: ['Boquilla hasta 350 °C, cama hasta 120 °C, cámara hasta 65 °C', 'Zonas calientes del cabezal y del bloque calefactor', 'Tiempos de enfriamiento antes de manipular [verificar]'] },
      { id: '2.3', t: 'Riesgos eléctricos', items: ['Conexión a tomacorriente con puesta a tierra', 'No abrir cubiertas eléctricas ni manipular tarjetas', 'Cable de alimentación, toma e interruptor posteriores'] },
      { id: '2.4', t: 'Partes móviles y puntos de atrapamiento', items: ['Cabezal CoreXY a alta velocidad', 'Movimiento de la cama en el eje Z', 'No introducir las manos durante la impresión'] },
      { id: '2.5', t: 'Manipulación segura de la cama y la placa', items: ['Diferencia entre cama caliente y placa extraíble', 'Retiro de la placa solo con la cama fría o con protección', 'Riesgo de cortes con espátulas y bordes'] },
      { id: '2.6', t: 'Manipulación segura del cabezal', items: ['Cubierta frontal del cabezal y hotend', 'Cortador de filamento y cuchilla', 'Nunca forzar el cabezal con los motores energizados'] },
      { id: '2.7', t: 'Ventilación, emisiones y calidad del aire', items: ['Emisiones de COV y partículas según material (ABS, ASA, PC, PA)', 'Sistema de filtración: prefiltro G3, HEPA H12 y carbón activado [oficial]', 'Ventilación del local y ubicación del equipo [ACP]', 'Sustitución del filtro según horas de uso [oficial]'] },
      { id: '2.8', t: 'Uso seguro de herramientas', items: ['Espátula y cuchilla rascadora', 'Aguja de desobstrucción y pinzas', 'Llaves Allen H1.5 / H2.0 incluidas [oficial]', 'Guantes térmicos para trabajos en caliente'] },
      { id: '2.9', t: 'Cuándo pausar y cuándo cancelar una impresión', items: ['Criterios de pausa (supervisión, cambio de material, verificación)', 'Criterios de cancelación (spaghetti, desprendimiento, colisión)', 'Qué no hacer durante una pausa'] },
      { id: '2.10', t: 'Parada de emergencia y apagado seguro', items: ['Botón de parada de emergencia: opcional para impresión, obligatorio para láser [oficial]', 'Configuración real del equipo ACP (instalado o no) [verificar]', 'Llave de seguridad (safety key) posterior [oficial]', 'Secuencia de apagado seguro'] },
      { id: '2.11', t: 'Respuesta ante humo, olor a quemado o sobrecalentamiento', items: ['Árbol de respuesta inmediata', 'Sensores de llama y detección por cámara [oficial]', 'Movimientos anormales o colisiones', 'Reporte del incidente [ACP]'] },
      { id: '2.12', t: 'Cuándo desconectar la alimentación eléctrica', items: ['Situaciones que exigen corte de energía', 'Situaciones en que conviene NO cortar (enfriamiento del hotend) [verificar]', 'Reconexión segura'] },
      { id: '2.13', t: 'Matriz de autorización del personal', items: ['Usuario, operador capacitado, técnico autorizado y soporte oficial [ACP]', 'Procedimientos reservados a personal técnico autorizado', 'Registro de capacitación [ACP]'] },
      { id: '2.14', t: 'Prohibiciones', items: ['No desactivar ni puentear sensores o enclavamientos', 'No modificar firmware ni archivos internos', 'No dejar impresiones de alta temperatura sin supervisión periódica [ACP]'] }
    ]
  },
  {
    n: 3, id: 'componentes', icon: 'target', nivel: 'Básico', titulo: 'Identificación de las partes de la impresora',
    resumen: 'Vista interactiva de la H2S: cada componente con imagen oficial, función, ubicación y mantenimiento.',
    carpetas: ['01_Fotografias_Generales', '03_Componentes'], modulos: [{ sec: '3.1', m: 'componentes' }],
    secciones: [
      { id: '3.1', t: 'Vista interactiva general', items: ['Vistas frontal, interior, cabezal y posterior con puntos interactivos', 'Ficha de cada componente: nombre, función, ubicación, mantenimiento y problemas relacionados'] },
      { id: '3.2', t: 'Estructura exterior, puerta y cubierta superior', items: ['Chasis de aluminio fundido y paneles', 'Puerta frontal y tapa superior (con sensores Hall) [oficial]', 'Paneles laterales y forros interiores', 'Rejilla de escape y ventilación superior automática (top vent) [oficial]'] },
      { id: '3.3', t: 'Pantalla táctil, alimentación y llave de seguridad', items: ['Pantalla táctil de 5"', 'Interruptor y toma de alimentación posterior [verificar]', 'Llave de seguridad (safety key) [oficial]', 'Puerto USB-A [verificar ubicación]'] },
      { id: '3.4', t: 'Cabezal de impresión', items: ['Extrusor DynaSense con motor servo [oficial]', 'Hotend de cambio rápido con hebilla de sujeción (buckle) [oficial]', 'Boquilla de acero endurecido y protector de silicona', 'Cortador de filamento con palanca y tope plegable [oficial]', 'Ventiladores del cabezal: enfriamiento de pieza y de hotend', 'Cámara del cabezal (Toolhead Camera) y sensor eddy current [oficial]', 'Cubierta frontal del cabezal'] },
      { id: '3.5', t: 'Sistema de movimiento', items: ['CoreXY: correas, poleas y motores [oficial]', 'Eje X: guía lineal (linear guideway) [oficial]', 'Eje Y: varillas lineales [oficial]', 'Eje Z: 3 husillos y 3 varillas lisas, un motor con correa [oficial]', 'Cadena portacables'] },
      { id: '3.6', t: 'Cama caliente y placa de impresión', items: ['Cama caliente y superficie magnética', 'Placa extraíble (PEI texturizada incluida) [oficial]', 'Lámina limpiadora de boquilla en la cama (Nozzle Wiper Sheet) [oficial]'] },
      { id: '3.7', t: 'Limpieza de boquilla y purga', items: ['Limpiador de boquilla (tira gruesa y tira de silicona) [oficial]', 'Rampa de purga y componente de expulsión de filamento [oficial]', 'Salida posterior de residuos y recipiente colector [oficial]'] },
      { id: '3.8', t: 'Sensores y cámaras', items: ['Cámara Live View (esquina de la cámara de impresión) [oficial]', 'Cámara del cabezal [oficial]', 'Cámara BirdsEye: solo con módulo láser [opcional]', 'Sensores de filamento, buffer, puerta, tapa y llama [oficial]'] },
      { id: '3.9', t: 'Gestión del aire y temperatura de cámara', items: ['Calentador PTC con ventilador de circulación [oficial]', 'Ventilador de escape de cámara y ventilador auxiliar [oficial]', 'Filtro: prefiltro G3, HEPA H12 y carbón activado (lateral derecho interior) [oficial]', 'Compuerta de conmutación del filtro (Filter Switch Flap) [oficial]'] },
      { id: '3.10', t: 'Alimentación de filamento', items: ['Portabobinas externo (lado izquierdo) [oficial]', 'Buffer de filamento con sensor Hall [oficial]', 'Tubos PTFE y sus longitudes oficiales [oficial]', 'Entrada de filamento posterior'] },
      { id: '3.11', t: 'Sistema AMS (si está instalado)', items: ['AMS 2 Pro o AMS HT [opcional]', 'Ranuras, alimentadores y desecante', 'Cable de 6 pines y adaptadores [oficial]', 'AMS Lite: no compatible con la H2S [oficial]'] },
      { id: '3.12', t: 'Conexiones posteriores e identificación', items: ['Puerto AMS de 6 pines y puertos de 4 pines reservados [oficial]', 'Toma de alimentación con interruptor [verificar]', 'Etiqueta de identificación y número de serie (ocultar en fotos públicas) [ACP]'] },
      { id: '3.13', t: 'Galería de componentes', items: ['Catálogo completo con fichas', 'Relación componente → mantenimiento → problemas frecuentes'] }
    ]
  },
  {
    n: 4, id: 'instalacion', icon: 'box', nivel: 'Intermedio', titulo: 'Instalación y preparación inicial',
    resumen: 'Ubicación, condiciones ambientales, desembalaje, retiro de seguros y checklist antes del primer encendido.',
    carpetas: ['04_Instalacion'], modulos: [{ sec: '4.11', m: 'checklist:primer-encendido' }],
    secciones: [
      { id: '4.1', t: 'Ubicación adecuada y espacio libre', items: ['Superficie firme y nivelada para 30 kg', 'Separación mínima de 10 cm respecto a la pared [oficial]', 'Espacio para abrir puerta y tapa, y acceso posterior', 'Ubicación del recipiente de residuos de purga'] },
      { id: '4.2', t: 'Condiciones ambientales', items: ['Temperatura de trabajo 10–30 °C y humedad < 85 % [oficial]', 'Clima de Panamá: humedad, salinidad y polvo [ACP]', 'Ventilación del local y fuentes de calor cercanas'] },
      { id: '4.3', t: 'Conexión eléctrica', items: ['Tomacorriente con puesta a tierra y capacidad adecuada', 'Evitar extensiones y regletas no certificadas [ACP]', 'Uso de UPS o regulador según política institucional [verificar]'] },
      { id: '4.4', t: 'Desembalaje y verificación de accesorios', items: ['Inventario contra la lista oficial de accesorios [oficial]', 'Caja de herramientas: llaves, aguja, lubricantes, boquilla de repuesto, etc.', 'Conservación del embalaje para traslados [ACP]'] },
      { id: '4.5', t: 'Retiro de seguros de transporte', items: ['4 tornillos y fijaciones de la cama (guardarlos) [oficial]', 'Bridas cerca del cabezal y del cable (sin cortar correas) [oficial]', 'Espumas, películas y cinta detrás de la placa [oficial]', 'Espuma bajo la cama: retirar después de la primera calibración [oficial]'] },
      { id: '4.6', t: 'Instalación del portabobinas externo', items: ['Montaje en el lado izquierdo [oficial]', 'Orientación de la bobina'] },
      { id: '4.7', t: 'Instalación de tubos PTFE', items: ['Rutas y longitudes oficiales: AMS→buffer 900 mm, portabobinas→buffer 340 mm, buffer→extrusor 590 mm [oficial]', 'Inserción completa y verificación'] },
      { id: '4.8', t: 'Instalación y conexión del AMS', items: ['Ubicación del AMS [opcional]', 'Cable de 6 pines y tubos PTFE', 'Adaptador PTFE 4 en 1 con dos o más AMS [oficial]', 'Alimentación adicional para secado [oficial]'] },
      { id: '4.9', t: 'Colocación correcta de la placa', items: ['Alineación con los topes posteriores', 'Superficie limpia y sin residuos'] },
      { id: '4.10', t: 'Inspección inicial de componentes', items: ['Estado del cabezal, cables y cadena portacables', 'Correas y guías sin daños visibles', 'Limpiador de boquilla y rampa de purga'] },
      { id: '4.11', t: 'Checklist antes del primer encendido', items: ['Checklist interactiva con registro'] },
      { id: '4.12', t: 'Configuración inicial guiada', items: ['Idioma, región y zona horaria [verificar]', 'Red (según política institucional)', 'Calibración inicial y verificación de firmware'] }
    ]
  },
  {
    n: 5, id: 'encendido', icon: 'power', nivel: 'Básico', titulo: 'Encendido y apagado',
    resumen: 'Secuencias seguras de encendido, calentamiento, apagado, enfriamiento y recuperación tras un corte de energía.',
    carpetas: ['05_Encendido'],
    secciones: [
      { id: '5.1', t: 'Identificación del interruptor principal', items: ['Interruptor en el módulo de la toma, parte posterior inferior izquierda [verificar]', 'Llave de seguridad insertada: sin ella no enciende [oficial]'] },
      { id: '5.2', t: 'Encendido paso a paso', items: ['Inspección previa', 'Encendido y secuencia de arranque', 'Tiempo de arranque [verificar]'] },
      { id: '5.3', t: 'Pantalla de inicio y estado de la máquina', items: ['Indicadores de estado y notificaciones', 'Verificación de errores HMS pendientes'] },
      { id: '5.4', t: 'Comprobación de temperaturas', items: ['Boquilla, cama y cámara en pantalla'] },
      { id: '5.5', t: 'Cama caliente frente a placa de impresión', items: ['La cama es el elemento calefactor fijo; la placa es la superficie extraíble', 'La cama se controla desde el sistema, sin interruptor independiente [verificar]'] },
      { id: '5.6', t: 'Calentamiento de la cama', items: ['Ajuste de temperatura desde la pantalla [verificar ruta]'] },
      { id: '5.7', t: 'Precalentamiento de la boquilla', items: ['Ajuste de temperatura desde la pantalla [verificar ruta]'] },
      { id: '5.8', t: 'Preparación de la cámara calefactada', items: ['Calentamiento activo de cámara para ABS/ASA/PC/PA', 'Control desde pantalla o desde el perfil del filamento [verificar]'] },
      { id: '5.9', t: 'Apagado normal', items: ['Esperar enfriamiento de la boquilla antes de cortar la energía [verificar]', 'Secuencia de apagado'] },
      { id: '5.10', t: 'Apagado después de una impresión', items: ['Enfriamiento, retiro de pieza y limpieza básica'] },
      { id: '5.11', t: 'Enfriamiento antes de realizar mantenimiento', items: ['Temperaturas seguras para manipular', 'Verificación en pantalla'] },
      { id: '5.12', t: 'Después de una interrupción eléctrica', items: ['Recuperación de impresión (Power Loss Recovery) [oficial]', 'Inspección antes de reanudar', 'Cuándo descartar la impresión'] }
    ]
  },
  {
    n: 6, id: 'pantalla', icon: 'monitor', nivel: 'Básico', titulo: 'Interfaz de la pantalla táctil',
    resumen: 'Recorrido visual por los menús de la pantalla táctil de 5" según el firmware instalado.',
    carpetas: ['06_Pantalla_Tactil'], modulos: [{ sec: '6.14', m: 'menu-pantalla' }],
    secciones: [
      { id: '6.1', t: 'Recorrido general y gestos', items: ['Barra lateral: Homepage, Controls, Filaments, Settings y HMS/Assistant [oficial]', 'Navegación, desplazamiento y confirmaciones', 'Rutas verificadas con firmware 01.03.00.00; confirmar en el equipo ACP [verificar]'] },
      { id: '6.2', t: 'Pantalla principal', items: ['Print Files, temperatura de boquilla, Filament, Network Settings y HMS [oficial]'] },
      { id: '6.3', t: 'Estado de impresión', items: ['Progreso, capa, tiempo restante y controles'] },
      { id: '6.4', t: 'Temperaturas', items: ['Controls › Heatbed Temp y Chamber Temp; boquilla en Nozzle & Extruder [oficial]'] },
      { id: '6.5', t: 'Control de movimientos', items: ['Controls › Motion: movimiento de ejes y retorno a origen [oficial]', 'Controls › Speed: Silent, Standard, Sport, Ludicrous [oficial]', 'Controls › Air Management (enfriamiento / calefacción) y LED [oficial]', 'Movimiento libre XYZ (XYZ Free Move, firmware 01.03.00.00) [oficial] [verificar]'] },
      { id: '6.6', t: 'Filamentos y AMS', items: ['Filament: Device, Spool (Edit / Load / Re-Read), External spool, Tools, Guide [oficial]', 'Dry and Humidity y estado de ranuras del AMS [opcional]', 'Settings › AMS Settings: lectura RFID, filamento restante, Auto-Refill [oficial]'] },
      { id: '6.7', t: 'Calibración', items: ['Settings › Calibration › Print Calibration [oficial]'] },
      { id: '6.8', t: 'Caja de herramientas (Toolbox)', items: ['Nozzle Cold Pull Maintenance, Lead Screws Lubrication, XYZ Axis cleaning, Dry Filament [oficial]', 'Recordatorios de mantenimiento [oficial]'] },
      { id: '6.9', t: 'Archivos e historial de impresión', items: ['Print Files: memoria interna (8 GB eMMC) y USB [oficial]', 'Historial de trabajos [verificar]'] },
      { id: '6.10', t: 'Notificaciones, errores y HMS', items: ['Niveles HMS: Error (rojo, detiene), Warning (amarillo, pausa), Notification (azul) [oficial]', 'Assistant/HMS con código QR hacia la guía oficial [oficial]', 'Lectura de un código HMS de 4 bloques'] },
      { id: '6.11', t: 'Configuración general', items: ['Settings › Settings: Video, Auto-Sleep, Sound, Status Indicator, Low Power Mode, Chamber Light, Language [oficial]', 'Print Options: AI Print Monitoring, Build Plate Detection, Auto-Recovery from Step Loss, Open Door Detection, Motion Accuracy Enhancement [oficial]'] },
      { id: '6.12', t: 'Red', items: ['Settings › Wi-Fi y Account (vinculación) [oficial]', 'Settings › Settings › LAN Only [oficial]'] },
      { id: '6.13', t: 'Información, firmware y actualizaciones', items: ['Settings › Firmware: versión y actualización [oficial]', 'Device and Serial Number; Export Log to External Storage [oficial]', 'Restore Factory Settings (irreversible) [oficial]'] },
      { id: '6.14', t: 'Mapa de menús', items: ['Árbol navegable de menús (ilustrado con las capturas oficiales de la pantalla)'] }
    ]
  },
  {
    n: 7, id: 'red', icon: 'wifi', nivel: 'Intermedio', titulo: 'Conexión a la red y comunicación',
    resumen: 'Conexión Wi-Fi, vinculación con Bambu Studio, modo LAN Only y transferencia de archivos según la política de TI.',
    carpetas: ['07_Conexion'],
    secciones: [
      { id: '7.1', t: 'Política de seguridad informática institucional', items: ['Autorización de TI antes de conectar el equipo [ACP]', 'No abrir puertos, no modificar redes, no usar servicios externos sin autorización [ACP]'] },
      { id: '7.2', t: 'Conexión Wi-Fi', items: ['Bandas 2.4 GHz y 5 GHz [oficial]', 'Procedimiento en pantalla'] },
      { id: '7.3', t: 'Conexión Ethernet', items: ['Ethernet no figura en las especificaciones oficiales de la H2S [verificar en el equipo]'] },
      { id: '7.4', t: 'Vinculación con Bambu Studio', items: ['Modo nube (cuenta Bambu Lab) frente a modo LAN', 'Procedimiento de vinculación'] },
      { id: '7.5', t: 'Bambu Handy (cuando esté permitido)', items: ['Uso en dispositivos autorizados [ACP] [opcional]'] },
      { id: '7.6', t: 'Modo LAN Only', items: ['Settings › Settings › LAN Only: desactiva nube, Handy e historial [oficial]', 'Vinculación por Access Code (o IP + Access Code en otra VLAN) [oficial]', 'Developer Mode: no habilitar sin autorización de TI [ACP]', 'Código de acceso: nunca mostrarlo en capturas'] },
      { id: '7.7', t: 'Identificar la impresora en el laminador', items: ['Nombre del equipo y convención institucional de nombres [ACP]'] },
      { id: '7.8', t: 'Envío de archivos a imprimir', items: ['Desde Bambu Studio', 'Opciones del cuadro de envío'] },
      { id: '7.9', t: 'Impresión local mediante USB', items: ['Memoria USB-A 2.0 FAT32/exFAT, sin hub, mínimo 10 MB/s [oficial]', 'El timelapse requiere memoria USB [oficial]', 'Impresión LAN sin USB desde firmware 01.02.00.00 [oficial]'] },
      { id: '7.10', t: 'Solución de problemas de conexión', items: ['Impresora desconectada', 'Fallas de transferencia de archivos'] },
      { id: '7.11', t: 'Protección de datos en capturas', items: ['Ocultar IP, códigos de acceso, número de serie y cuentas [ACP]'] }
    ]
  },
  {
    n: 8, id: 'materiales', icon: 'spool', nivel: 'Básico', titulo: 'Filamentos y materiales',
    resumen: 'Familias de materiales, compatibilidad con boquillas y AMS, y selector interactivo con perfiles oficiales.',
    carpetas: ['08_Filamentos'], modulos: [{ sec: '8.10', m: 'materiales' }],
    secciones: [
      { id: '8.1', t: 'Qué es un filamento y diámetro compatible', items: ['Filamento de 1.75 mm [oficial]', 'Tolerancias y calidad'] },
      { id: '8.2', t: 'Cómo leer una bobina y su etiqueta', items: ['Fabricante, material, color, temperaturas recomendadas', 'Etiqueta RFID de bobinas Bambu Lab (con AMS)'] },
      { id: '8.3', t: 'PLA, PLA Silk y PLA Matte', items: ['Características, usos y precauciones'] },
      { id: '8.4', t: 'PETG', items: ['Características, usos y precauciones'] },
      { id: '8.5', t: 'ABS y ASA', items: ['Necesidad de cámara cerrada y ventilación'] },
      { id: '8.6', t: 'TPU', items: ['Flexibles: restricciones con el AMS [verificar]'] },
      { id: '8.7', t: 'Nylon (PA) y policarbonato (PC)', items: ['Higroscopicidad y temperaturas altas'] },
      { id: '8.8', t: 'Reforzados con fibra de carbono y de vidrio', items: ['Abrasividad: boquilla de acero endurecido [oficial]', 'Desgaste de componentes'] },
      { id: '8.9', t: 'Materiales de soporte', items: ['PVA, BVOH y soportes de interfaz [oficial]'] },
      { id: '8.10', t: 'Selector interactivo de materiales', items: ['Boquilla, cama, cámara, ventilación, AMS, secado, dificultad y precauciones por material'] },
      { id: '8.11', t: 'Compatibilidad con AMS, boquillas y placas', items: ['Tabla cruzada de compatibilidad'] },
      { id: '8.12', t: 'Materiales aprobados en la institución', items: ['Lista de materiales autorizados y proveedores [ACP]'] }
    ]
  },
  {
    n: 9, id: 'carga-filamento', icon: 'route', nivel: 'Básico', titulo: 'Cambio, carga y descarga de filamento',
    resumen: 'Procedimientos separados para filamento externo y sistema AMS, con secuencias fotográficas numeradas.',
    carpetas: ['08_Filamentos', '09_AMS_Carga_Descarga'], modulos: [{ sec: '9.2', m: 'tutorial:carga-externa' }],
    secciones: [
      { id: '9.1', t: 'Antes de empezar: inspección del filamento', items: ['Extremo recto, sin dobleces, cortado en bisel', 'Bobina sin cruces ni enredos'] },
      { id: '9.2', t: 'Filamento externo: preparación y colocación', items: ['Preparación de la bobina', 'Colocación en el portabobinas', 'Introducción en el tubo PTFE'] },
      { id: '9.3', t: 'Filamento externo: carga desde la pantalla', items: ['Selección del material', 'Carga y verificación de extrusión'] },
      { id: '9.4', t: 'Filamento externo: descarga y retiro', items: ['Descarga desde la pantalla', 'Retiro y almacenamiento de la bobina'] },
      { id: '9.5', t: 'AMS: identificación de ranuras y colocación de bobinas', items: ['Numeración de ranuras', 'Colocación correcta de bobinas [opcional]'] },
      { id: '9.6', t: 'AMS: carga automática e identificación del material', items: ['Lectura RFID de bobinas Bambu Lab', 'Configuración manual de material y color'] },
      { id: '9.7', t: 'AMS: sincronización con Bambu Studio', items: ['Sincronizar materiales y colores del AMS'] },
      { id: '9.8', t: 'AMS: cambio y retiro de bobinas', items: ['Cambio de filamento y retiro seguro'] },
      { id: '9.9', t: 'Errores de alimentación', items: ['Filamento atascado, enredado o roto dentro del tubo', 'Acciones permitidas y cuándo escalar'] },
      { id: '9.10', t: 'Materiales incompatibles con el AMS', items: ['Materiales no recomendados en el AMS [verificar]'] },
      { id: '9.11', t: 'Cambio de color y gestión de purgas', items: ['Volumen de purga y residuos'] },
      { id: '9.12', t: 'Secado con el AMS', items: ['AMS 2 Pro hasta 65 °C; AMS HT hasta 85 °C [oficial]', 'Secado mientras imprime: firmware 01.02.00.00 o superior [oficial]', 'Requisitos de alimentación [oficial]'] }
    ]
  },
  {
    n: 10, id: 'calibracion', icon: 'sliders', nivel: 'Intermedio', titulo: 'Calibración de la Bambu Lab H2S',
    resumen: 'Todas las calibraciones oficiales: para qué sirven, cuándo hacerlas, ruta de menú, duración y resultado esperado.',
    carpetas: ['10_Calibracion'], modulos: [{ sec: '10.1', m: 'calibraciones' }],
    secciones: [
      { id: '10.1', t: 'Mapa de calibraciones', items: ['Tabla resumen: qué, cuándo, ruta, duración, resultado'] },
      { id: '10.2', t: 'Calibración inicial de la impresora', items: ['Calibración del primer arranque [oficial]', 'Settings › Calibration › Print Calibration [oficial]', 'Duración de cada calibración [verificar]'] },
      { id: '10.3', t: 'Nivelación automática de la cama', items: ['Auto Bed Leveling [oficial]', 'High-temperature Bed Leveling: antes de ABS/ASA/PC/PA [oficial]', 'Cuándo repetirla'] },
      { id: '10.4', t: 'Compensación de vibraciones', items: ['Vibration Compensation [oficial]', 'Monitoreo de tensión de correas durante la calibración [oficial]'] },
      { id: '10.5', t: 'Cancelación de ruido de motores', items: ['Motor Noise Cancellation [oficial]', 'Repetir tras actualizar a 01.02.00.00 o volver a una versión anterior [oficial]'] },
      { id: '10.6', t: 'Calibración dinámica de flujo', items: ['Flow Dynamics (Pressure Advance) medida con el sensor eddy current [oficial]', 'Opción Auto / On / Off al enviar la impresión [oficial]', 'Repetir con filamento nuevo o boquilla cambiada o gastada [oficial]'] },
      { id: '10.7', t: 'Calibración de flujo en Bambu Studio', items: ['Flow Rate: calibración manual en Bambu Studio [oficial]', 'Pestaña Calibration: Flow Dynamics y Flow Rate [oficial]', 'Pruebas de Developer Mode (temperatura, retracción, VFA): aplicabilidad a H2S [verificar]'] },
      { id: '10.8', t: 'Precisión de movimiento y compensación dimensional', items: ['Motion Accuracy Calibration con cámara del cabezal y Vision Encoder [oficial] [opcional]', 'Activa Motion Accuracy Enhancement; repetir cada 2 semanas, tras golpes, traslados o tensado de correas [oficial]', 'Live View Camera Calibration (tras sustituir la cámara) [oficial]', 'Nozzle Clumping Detection Calibration [oficial]'] },
      { id: '10.9', t: 'Nivelación manual asistida (Bed Tramming)', items: ['Procedimiento oficial excepcional, reservado a técnico autorizado [oficial]'] },
      { id: '10.10', t: 'Calibraciones según la situación', items: ['Después de cambiar la boquilla', 'Después de mantenimiento', 'Después de mover la impresora', 'Al cambiar de material'] },
      { id: '10.11', t: 'Calibraciones fallidas', items: ['Cómo detectar una calibración incorrecta', 'Qué hacer si falla'] }
    ]
  },
  {
    n: 11, id: 'placas', icon: 'plate', nivel: 'Básico', titulo: 'Cama caliente y placas de impresión',
    resumen: 'Tipos de placa, colocación, limpieza, adhesión, primera capa y retiro correcto de las piezas.',
    carpetas: ['11_Placas_Impresion'], modulos: [{ sec: '11.9', m: 'comparador' }],
    secciones: [
      { id: '11.1', t: 'Cama caliente y superficie de impresión', items: ['Diferencias y funciones'] },
      { id: '11.2', t: 'Tipos de placas compatibles', items: ['Textured PEI (incluida) y Smooth PEI / High Temp [oficial]', 'Cool Plate SuperTack y Engineering Plate para H2S [opcional]', 'Cool Plate y 3D Effect Plate no figuran para la H2S en Bambu Studio [verificar]', 'Compatibilidad con placas de la H2D [oficial]'] },
      { id: '11.3', t: 'Selección de la placa en Bambu Studio', items: ['Coincidencia entre placa física y placa configurada', 'Detección del tipo de placa por cámara [oficial]'] },
      { id: '11.4', t: 'Colocación correcta', items: ['Alineación y asentamiento'] },
      { id: '11.5', t: 'Limpieza de la placa', items: ['Agua tibia y detergente sin aceites; nunca acetona [oficial]', 'Alcohol isopropílico para limpieza rápida'] },
      { id: '11.6', t: 'Prevención de marcas y daños', items: ['Manipulación, almacenamiento y temperaturas'] },
      { id: '11.7', t: 'Uso de adhesivos', items: ['Cuándo corresponde según material y placa'] },
      { id: '11.8', t: 'Temperaturas según material y placa', items: ['Según perfil oficial del filamento'] },
      { id: '11.9', t: 'Primera capa: correcta e incorrecta', items: ['Comparador visual'] },
      { id: '11.10', t: 'Piezas que se despegan y warping', items: ['Causas y medidas'] },
      { id: '11.11', t: 'Retiro correcto de las impresiones', items: ['Enfriamiento, flexión de la placa y espátula'] },
      { id: '11.12', t: 'Cuándo reemplazar una placa', items: ['Criterios de desgaste'] }
    ]
  },
  {
    n: 12, id: 'bambu-studio', icon: 'layers', nivel: 'Básico', titulo: 'Instalación y configuración de Bambu Studio',
    resumen: 'Descarga oficial, instalación, selección de la H2S, vinculación y recorrido por la interfaz.',
    carpetas: ['12_Bambu_Studio'],
    secciones: [
      { id: '12.1', t: 'Requisitos y descarga oficial', items: ['Descarga desde bambulab.com/en/download/studio [oficial]', 'Soporte de la H2S desde la versión 2.2.1; estable actual 2.9.2 (24-11-2026) [oficial]', 'Versión instalada en la ACP [verificar]'] },
      { id: '12.2', t: 'Instalación', items: ['Instalación por TI o con permisos de administrador [ACP]'] },
      { id: '12.3', t: 'Configuración inicial', items: ['Región, idioma y modo de uso'] },
      { id: '12.4', t: 'Selección de la H2S, boquilla y placa', items: ['Perfil de impresora H2S y diámetro de boquilla'] },
      { id: '12.5', t: 'Configuración de materiales', items: ['Filamentos del sistema y personalizados'] },
      { id: '12.6', t: 'Vinculación con la impresora', items: ['Nube o LAN según política'] },
      { id: '12.7', t: 'Recorrido de la interfaz', items: ['Barra superior, pestañas y paneles'] },
      { id: '12.8', t: 'Pestaña Prepare', items: ['Placa, objetos y parámetros'] },
      { id: '12.9', t: 'Pestaña Preview', items: ['Vista por capas y estadísticas'] },
      { id: '12.10', t: 'Pestaña Device', items: ['Estado de la impresora, cámara y AMS'] },
      { id: '12.11', t: 'Menú de calibración', items: ['Flow Dynamics y Flow Rate [oficial]'] },
      { id: '12.12', t: 'Preferencias recomendadas', items: ['Configuración sugerida para la institución [ACP]'] }
    ]
  },
  {
    n: 13, id: 'laminador', icon: 'layers', nivel: 'Intermedio', titulo: 'Uso completo del laminador',
    resumen: 'Desde la importación del modelo hasta el envío: parámetros, soportes, multicolor y ejemplo práctico completo.',
    carpetas: ['13_Laminado'],
    secciones: [
      { id: '13.1', t: 'Importación de modelos', items: ['STL, 3MF, OBJ, STEP y otros formatos compatibles [verificar]'] },
      { id: '13.2', t: 'Mover, rotar y escalar', items: ['Herramientas de manipulación'] },
      { id: '13.3', t: 'Orientación correcta', items: ['Resistencia, soportes, acabado y tiempo'] },
      { id: '13.4', t: 'Colocación automática y duplicación', items: ['Arrange y copias'] },
      { id: '13.5', t: 'Dividir y cortar objetos', items: ['Split y Cut'] },
      { id: '13.6', t: 'Organización de múltiples placas', items: ['Varias placas en un proyecto'] },
      { id: '13.7', t: 'Pintado por colores y pintado de soportes', items: ['Herramientas de pintura'] },
      { id: '13.8', t: 'Perfiles: impresora, filamento y proceso', items: ['Jerarquía de perfiles'] },
      { id: '13.9', t: 'Calidad', items: ['Altura de capa y de primera capa', 'Ancho de línea', 'Costuras', 'Ironing', 'Altura de capa variable'] },
      { id: '13.10', t: 'Resistencia', items: ['Número de paredes', 'Capas superiores e inferiores', 'Densidad y patrón de relleno'] },
      { id: '13.11', t: 'Velocidad, aceleración y flujo volumétrico', items: ['Límites y relación con el material'] },
      { id: '13.12', t: 'Temperaturas, retracción y ventilación', items: ['Parámetros del perfil de filamento'] },
      { id: '13.13', t: 'Soportes normales y tipo árbol', items: ['Configuración y retiro'] },
      { id: '13.14', t: 'Brim y skirt', items: ['Cuándo utilizarlos'] },
      { id: '13.15', t: 'Multicolor con AMS', items: ['Torre de purga y volumen de purga [opcional]'] },
      { id: '13.16', t: 'Laminado, estimaciones y vista previa por capas', items: ['Tiempo, consumo y verificación visual'] },
      { id: '13.17', t: 'Verificación de errores y advertencias', items: ['Mensajes frecuentes del laminador'] },
      { id: '13.18', t: 'Guardar proyectos y enviar a imprimir', items: ['Proyecto 3MF y envío'] },
      { id: '13.19', t: 'Ejemplo práctico completo', items: ['Boquilla 0.4 mm, perfil «0.20mm Standard @BBL H2S» y filamento «Bambu PLA Basic @BBL H2S» [oficial]', 'Confirmar el perfil en la versión instalada [verificar]'] },
      { id: '13.20', t: 'Qué modificar y qué mantener al inicio', items: ['Semáforo de parámetros para usuarios nuevos [ACP]'] }
    ]
  },
  {
    n: 14, id: 'primera-impresion', icon: 'graduation', nivel: 'Básico', titulo: 'Primera impresión paso a paso',
    resumen: 'Tutorial guiado de 20 pasos con imagen, instrucción, herramientas y advertencias en cada paso.',
    carpetas: ['14_Primera_Impresion'], modulos: [{ sec: '14.2', m: 'tutorial:primera-impresion' }],
    secciones: [
      { id: '14.1', t: 'Antes de empezar', items: ['Requisitos, tiempo estimado y modelo de prueba recomendado'] },
      { id: '14.2', t: 'Tutorial interactivo', items: ['Inspeccionar', 'Encender', 'Limpiar y colocar la placa', 'Cargar material', 'Abrir Bambu Studio', 'Importar el modelo', 'Seleccionar perfil', 'Orientar', 'Soportes', 'Laminar', 'Vista previa', 'Enviar', 'Confirmar opciones', 'Supervisar la primera capa', 'Monitorear', 'Esperar enfriamiento', 'Retirar la pieza', 'Inspeccionar calidad', 'Limpiar el equipo', 'Registrar la impresión'] },
      { id: '14.3', t: 'Registro de la impresión', items: ['Formato de registro institucional [ACP]'] }
    ]
  },
  {
    n: 15, id: 'supervision', icon: 'eye', nivel: 'Básico', titulo: 'Supervisión y control de impresiones',
    resumen: 'Cámaras, progreso, pausas, cancelación, detecciones inteligentes y criterios para detener una impresión.',
    carpetas: ['15_Monitoreo'],
    secciones: [
      { id: '15.1', t: 'Visualización de cámaras', items: ['Pantalla, Bambu Studio y Bambu Handy [opcional]'] },
      { id: '15.2', t: 'Progreso, tiempo, temperaturas, velocidad y consumo', items: ['Lectura de indicadores'] },
      { id: '15.3', t: 'Pausar, reanudar y cancelar', items: ['Procedimientos y efectos'] },
      { id: '15.4', t: 'Modos de velocidad', items: ['Silent (50 %), Standard, Sport (124 %) y Ludicrous (166 %) [oficial]'] },
      { id: '15.5', t: 'Detección de spaghetti y anomalías', items: ['AI Print Monitoring en Settings › Print Options; sensibilidad alta, media o baja [oficial]', 'Detección de objetos extraños (firmware 01.03.00.00) [oficial]', 'Detección de atascos por sondeo (opción de Bambu Studio) [oficial]'] },
      { id: '15.6', t: 'Agotamiento de filamento', items: ['Sensor de agotamiento y comportamiento [oficial]'] },
      { id: '15.7', t: 'Recuperación ante interrupciones', items: ['Power Loss Recovery; no actúa durante la primera capa [oficial]'] },
      { id: '15.8', t: 'Criterios para detener una impresión', items: ['Matriz de decisión [ACP]'] }
    ]
  },
  {
    n: 16, id: 'defectos', icon: 'grid', nivel: 'Intermedio', titulo: 'Diagnóstico de defectos de impresión',
    resumen: 'Galería visual de 25 defectos con síntomas, causas, gravedad, solución y prevención.',
    carpetas: ['16_Defectos_Impresion'], modulos: [{ sec: '16.1', m: 'defectos' }],
    secciones: [
      { id: '16.1', t: 'Cómo usar la galería', items: ['Filtros por categoría y gravedad', 'Ficha tipo: imagen de referencia, síntomas, causas, gravedad, verificaciones, solución, ajustes en Bambu Studio, prevención y escalamiento'] },
      { id: '16.2', t: 'Adhesión y primera capa', items: ['Warping', 'Mala adhesión', 'Primera capa irregular', 'Elephant foot'] },
      { id: '16.3', t: 'Extrusión', items: ['Subextrusión', 'Sobreextrusión', 'Boquilla parcialmente obstruida', 'Manchas de material', 'Acumulación de plástico alrededor del hotend'] },
      { id: '16.4', t: 'Superficie', items: ['Stringing', 'Ghosting o ringing', 'Z-banding', 'Costuras visibles', 'Superficies rugosas', 'Agujeros en capas superiores'] },
      { id: '16.5', t: 'Estructura y dimensiones', items: ['Desplazamiento de capas', 'Separación entre capas', 'Impresiones débiles o quebradizas', 'Dimensiones incorrectas'] },
      { id: '16.6', t: 'Geometría', items: ['Soportes defectuosos', 'Puentes deficientes', 'Voladizos deformados'] },
      { id: '16.7', t: 'Fallas graves', items: ['Spaghetti'] },
      { id: '16.8', t: 'Multicolor', items: ['Colores contaminados', 'Exceso de residuos de purga'] }
    ]
  },
  {
    n: 17, id: 'humedad', icon: 'drop', nivel: 'Intermedio', titulo: 'Humedad y almacenamiento de filamentos',
    resumen: 'Efecto del clima húmedo de Panamá, diagnóstico de filamento húmedo, secado oficial y almacenamiento.',
    carpetas: ['17_Humedad'],
    secciones: [
      { id: '17.1', t: 'Por qué los filamentos absorben humedad', items: ['Higroscopicidad por material'] },
      { id: '17.2', t: 'Influencia del clima de Panamá', items: ['Humedad relativa alta durante todo el año [ACP]'] },
      { id: '17.3', t: 'Cómo identificar filamento húmedo', items: ['Hilos excesivos, burbujas, chasquidos, superficies rugosas, extrusión irregular, pérdida de resistencia'] },
      { id: '17.4', t: 'Diagnóstico diferencial', items: ['Humedad, temperatura incorrecta o retracción incorrecta', 'El stringing por sí solo no confirma humedad'] },
      { id: '17.5', t: 'Secado del filamento', items: ['Secadores dedicados, horno de convección y cama caliente [oficial]', 'Secado en AMS 2 Pro / AMS HT [opcional]', 'Función Dry Filament de la impresora [oficial] [verificar]'] },
      { id: '17.6', t: 'Temperaturas y tiempos por material', items: ['Tabla oficial de secado de Bambu Lab [oficial]'] },
      { id: '17.7', t: 'Almacenamiento', items: ['Bolsas herméticas, cajas secas, gel de sílice y tamiz molecular [oficial]', 'Regeneración del desecante [oficial]'] },
      { id: '17.8', t: 'Control de humedad', items: ['Higrómetros y umbrales de alerta [ACP]'] },
      { id: '17.9', t: 'Registro de apertura y secado de bobinas', items: ['Formato de registro [ACP]'] }
    ]
  },
  {
    n: 18, id: 'hotend', icon: 'nozzle', nivel: 'Técnico', titulo: 'Cambio y mantenimiento de boquillas',
    resumen: 'Tipos de hotend, selección por material, cambio sin herramientas, sincronización y calibración posterior.',
    carpetas: ['18_Cambio_Hotend'], modulos: [{ sec: '18.6', m: 'tutorial:cambio-hotend' }],
    secciones: [
      { id: '18.1', t: 'Tipos y diámetros compatibles', items: ['0.2 / 0.4 / 0.6 / 0.8 mm, acero endurecido [oficial]', 'Compatibilidad de hotend con la H2D [oficial]'] },
      { id: '18.2', t: 'Hotend estándar y de alto flujo', items: ['40 mm³/s estándar y 65 mm³/s alto flujo [oficial] [opcional]'] },
      { id: '18.3', t: 'Selección según material', items: ['Materiales abrasivos y diámetros recomendados'] },
      { id: '18.4', t: 'Cuándo cambiar la boquilla', items: ['Desgaste, daño u obstrucción persistente'] },
      { id: '18.5', t: 'Identificación de una obstrucción', items: ['Síntomas y detección del extrusor servo [oficial]', 'Cold pull: cada 5 bobinas (sin fibra) o 2 (con fibra) [oficial]'] },
      { id: '18.6', t: 'Procedimiento de cambio de hotend', items: ['Enfriamiento y corte del filamento con la palanca [oficial]', 'Retiro de la cubierta frontal del cabezal [oficial]', 'Retiro del protector de silicona [oficial]', 'Apertura de la hebilla y extracción del hotend [oficial]', 'Instalación y cierre de la hebilla [oficial]', 'Verificación de sujeción'] },
      { id: '18.7', t: 'Actualización en la impresora y en Bambu Studio', items: ['Controls › Nozzle & Extruder › Nozzle type [oficial] [verificar]', 'Reconocimiento del tipo de hotend por cámara [oficial]'] },
      { id: '18.8', t: 'Calibración posterior e impresión de prueba', items: ['Calibraciones recomendadas tras el cambio [verificar]'] },
      { id: '18.9', t: 'Limpieza de boquilla y retiro de grumos', items: ['Procedimiento oficial de limpieza en caliente y de grumos [oficial]'] }
    ]
  },
  {
    n: 19, id: 'mantenimiento-preventivo', icon: 'wrench', nivel: 'Técnico', titulo: 'Limpieza y mantenimiento preventivo',
    resumen: 'Procedimientos de limpieza, revisión y lubricación autorizada con frecuencias oficiales e institucionales.',
    carpetas: ['19_Mantenimiento'], modulos: [{ sec: '19.1', m: 'lubricacion' }],
    secciones: [
      { id: '19.1', t: 'Matriz de lubricación', items: ['Grasa: husillos del eje Z [oficial]', 'Aceite: guía lineal X, varillas Y, varillas lisas Z [oficial]', 'Sin lubricación: correas, poleas, sensores, cámaras y componentes eléctricos'] },
      { id: '19.2', t: 'Herramientas y productos autorizados', items: ['Alcohol (etanol 75 % o IPA 70 %) y tela no tejida [oficial]', 'Cepillo, soplador y pinzas [oficial]'] },
      { id: '19.3', t: 'Limpieza exterior e interior', items: ['Exterior y pantalla, marco superior, paneles y forros [oficial]'] },
      { id: '19.4', t: 'Limpieza de la placa PEI', items: ['Procedimiento oficial'] },
      { id: '19.5', t: 'Boquilla y protector de silicona', items: ['Limpieza y criterios de reemplazo'] },
      { id: '19.6', t: 'Sistema de purga y limpiador de boquilla', items: ['Residuos en el paso de los forros interiores [oficial]'] },
      { id: '19.7', t: 'Ventiladores y filtros', items: ['Ventilador auxiliar, escape de cámara, rejillas y cubierta del filtro [oficial]', 'Reemplazo del filtro cada 1440 h o 60 días [oficial]'] },
      { id: '19.8', t: 'Cámaras y sensores accesibles', items: ['Cámaras y sensores de llama: alcohol en tela escurrida [oficial]'] },
      { id: '19.9', t: 'Cortador de filamento y extrusor', items: ['Revisión de cuchilla según bobinas [oficial]', 'Limpieza del engranaje del extrusor [oficial]'] },
      { id: '19.10', t: 'Tubos PTFE', items: ['Revisión y reemplazo'] },
      { id: '19.11', t: 'Correas y poleas', items: ['Inspección visual y aviso automático de tensión [oficial]'] },
      { id: '19.12', t: 'Guías y husillos', items: ['Ver capítulo 20'] },
      { id: '19.13', t: 'Mantenimiento del AMS', items: ['Desecante, acopladores, PTFE y limpieza [oficial] [opcional]'] },
      { id: '19.14', t: 'Cables y conexiones visibles', items: ['Inspección visual sin desconectar'] },
      { id: '19.15', t: 'Ficha tipo de actividad', items: ['Herramientas, productos, lubricante, frecuencia oficial, frecuencia ACP, estado del equipo, pasos, precauciones, resultado'] }
    ]
  },
  {
    n: 20, id: 'ejes', icon: 'move', nivel: 'Técnico', titulo: 'Mantenimiento de los ejes X, Y y Z',
    resumen: 'Funcionamiento, limpieza, lubricación autorizada, correas, síntomas de falla y verificación posterior.',
    carpetas: ['20_Ejes_XYZ'],
    secciones: [
      { id: '20.1', t: 'Funcionamiento de cada eje', items: ['CoreXY y eje Z de tres husillos [oficial]'] },
      { id: '20.2', t: 'Identificación física', items: ['Guía lineal X, varillas Y, husillos y varillas Z'] },
      { id: '20.3', t: 'Movimiento desde la pantalla', items: ['Control de ejes y posición de servicio [verificar]'] },
      { id: '20.4', t: 'Movimiento libre de ejes', items: ['XYZ Free Move (firmware 01.03.00.00 o superior) [oficial] [verificar]'] },
      { id: '20.5', t: 'Limpieza y lubricación del eje X', items: ['Guía lineal: limpieza y aceite, mensual [oficial]'] },
      { id: '20.6', t: 'Limpieza y lubricación del eje Y', items: ['Varillas lineales: aceite, cada 3 meses [oficial]'] },
      { id: '20.7', t: 'Limpieza y lubricación del eje Z', items: ['Husillos: grasa; varillas lisas: aceite; cada 3 meses [oficial]', 'Función Lead Screws Lubrication del Toolbox [oficial]'] },
      { id: '20.8', t: 'Correas', items: ['Ajuste oficial de tensión y compensación de vibraciones posterior [oficial]'] },
      { id: '20.9', t: 'Síntomas de falla', items: ['Ruidos, vibraciones, movimiento irregular y resistencia'] },
      { id: '20.10', t: 'Fallas de posicionamiento y homing', items: ['Desplazamiento de capas y fallas de origen'] },
      { id: '20.11', t: 'Inspección posterior y calibración de comprobación', items: ['Verificación funcional'] }
    ]
  },
  {
    n: 21, id: 'sensores', icon: 'chip', nivel: 'Técnico', titulo: 'Sensores y diagnóstico electrónico',
    resumen: 'Sensores reales de la H2S, sus síntomas de falla, el sistema HMS y cuándo escalar a soporte.',
    carpetas: ['21_Sensores_HMS'],
    secciones: [
      { id: '21.1', t: 'Mapa de sensores de la H2S', items: ['23 sensores y 3 cámaras anunciados [oficial]'] },
      { id: '21.2', t: 'Sensores de filamento', items: ['Sensor sobre el extrusor, buffer con sensor Hall, enredos y odometría con AMS [oficial]'] },
      { id: '21.3', t: 'Posicionamiento y homing', items: ['Método de detección de origen [verificar]'] },
      { id: '21.4', t: 'Nivelación', items: ['Sensor eddy current sobre el hotend [oficial]', 'Método de nivelación [verificar]'] },
      { id: '21.5', t: 'Sensores de temperatura', items: ['5 sondas NTC y sensores de flujo de aire [oficial]'] },
      { id: '21.6', t: 'Sensores del cabezal', items: ['Extrusor servo: extrusión en vacío y obstrucción [oficial]', 'Posición de la palanca del cortador [oficial]'] },
      { id: '21.7', t: 'Cámaras de monitoreo', items: ['Live View 1080p, Toolhead y BirdsEye (láser) [oficial]'] },
      { id: '21.8', t: 'Sensores de seguridad', items: ['Sensores Hall de puerta, tapa, paneles y top vent [oficial]', 'Sensores de llama [oficial]', 'Monitor de tensión de correas (BTM) [oficial]'] },
      { id: '21.9', t: 'Detección de fallas de impresión', items: ['Spaghetti, grumos, purga, objetos extraños, llamas y lente sucia [oficial]'] },
      { id: '21.10', t: 'Sistema HMS', items: ['Formato de 4 bloques (p. ej. 0C00_0300_0002_001C) y módulos [oficial]', 'Niveles: Error, Warning, Notification [oficial]', 'Consulta en wiki.bambulab.com/en/hms/home [oficial]'] },
      { id: '21.11', t: 'Inspección visual y limpieza permitida', items: ['Qué se puede limpiar y cómo'] },
      { id: '21.12', t: 'Cuándo escalar a soporte técnico', items: ['Criterios y datos a reportar'] }
    ]
  },
  {
    n: 22, id: 'firmware', icon: 'refresh', nivel: 'Técnico', titulo: 'Firmware, perfiles y configuraciones',
    resumen: 'Versiones, actualizaciones oficiales, perfiles personalizados, respaldos y control de cambios.',
    carpetas: ['22_Firmware'],
    secciones: [
      { id: '22.1', t: 'Identificación de la versión de firmware', items: ['Settings › Firmware [oficial]', 'Última versión publicada: 01.03.00.00 (16-11-2026) [oficial]', 'Versión instalada en el equipo ACP [verificar]'] },
      { id: '22.2', t: 'Actualizaciones oficiales', items: ['Por red desde la pantalla (OTA) o desde Bambu Studio [oficial]', 'Sin conexión por USB: Settings › Firmware › Update Offline (20–30 min) [oficial]', 'Requisitos previos, verificación posterior y calibraciones requeridas'] },
      { id: '22.3', t: 'Versiones de Bambu Studio', items: ['Compatibilidad con el firmware'] },
      { id: '22.4', t: 'Perfiles personalizados', items: ['Crear perfiles de usuario', 'File › Export › Export Preset Bundle y File › Import › Import Configs [oficial] [verificar]'] },
      { id: '22.5', t: 'Respaldo de configuraciones y proyectos 3MF', items: ['Política de respaldo [ACP]'] },
      { id: '22.6', t: 'Registro de parámetros aprobados', items: ['Formato institucional [ACP]'] },
      { id: '22.7', t: 'Restauración y restablecimiento de fábrica', items: ['Settings › Settings › Restore Factory Settings (irreversible) [oficial]'] },
      { id: '22.8', t: 'Control de cambios institucional', items: ['Quién autoriza actualizaciones [ACP]'] }
    ]
  },
  {
    n: 23, id: 'diagnostico', icon: 'pulse', nivel: 'Todos', titulo: 'Diagnóstico y resolución de fallas',
    resumen: 'Asistente interactivo con árboles de decisión, desde lo más sencillo hasta el escalamiento a soporte.',
    carpetas: ['23_Diagnostico'], modulos: [{ sec: '23.1', m: 'diagnostico' }],
    secciones: [
      { id: '23.1', t: 'Cómo usar el asistente', items: ['Búsqueda por síntoma, imagen o código HMS', 'Condiciones de parada obligatoria'] },
      { id: '23.2', t: 'Energía y pantalla', items: ['La impresora no enciende', 'La pantalla no responde'] },
      { id: '23.3', t: 'Red y software', items: ['No se conecta a la red', 'Bambu Studio no detecta la impresora'] },
      { id: '23.4', t: 'Filamento y AMS', items: ['No carga filamento', 'No descarga filamento', 'El AMS presenta errores', 'El filamento se rompe dentro de un tubo'] },
      { id: '23.5', t: 'Extrusión y temperatura', items: ['La boquilla no extruye', 'La boquilla no calienta', 'La cama no calienta', 'La cámara no alcanza la temperatura'] },
      { id: '23.6', t: 'Calibración y movimiento', items: ['La impresora no calibra', 'La nivelación falla', 'El cabezal no se mueve correctamente', 'El eje Z presenta movimientos anormales', 'Se escuchan ruidos extraños'] },
      { id: '23.7', t: 'Ventilación y cámaras', items: ['Los ventiladores no funcionan', 'La cámara no muestra imagen'] },
      { id: '23.8', t: 'Sistema de purga', items: ['El sistema de purga se obstruye'] },
      { id: '23.9', t: 'Códigos HMS y paradas inesperadas', items: ['Aparecen códigos HMS', 'La impresión se detiene inesperadamente'] },
      { id: '23.10', t: 'Escalamiento a soporte', items: ['Información a recopilar y canales [ACP]'] }
    ]
  },
  {
    n: 24, id: 'calendario', icon: 'calendar', nivel: 'Todos', titulo: 'Calendario de mantenimiento',
    resumen: 'Módulo interactivo con estados de color, registro de actividades, historial y exportación.',
    carpetas: [], modulos: [{ sec: '24.1', m: 'mantenimiento' }],
    secciones: [
      { id: '24.1', t: 'Cómo funciona el módulo', items: ['Estados: verde al día, amarillo próximo, rojo vencido, gris pendiente de verificación', 'Oficial frente a sugerencia institucional'] },
      { id: '24.2', t: 'Antes de cada impresión', items: ['Checklist previa'] },
      { id: '24.3', t: 'Después de cada impresión', items: ['Checklist posterior'] },
      { id: '24.4', t: 'Semanal', items: ['Actividades semanales'] },
      { id: '24.5', t: 'Mensual', items: ['Actividades mensuales'] },
      { id: '24.6', t: 'Trimestral y por horas acumuladas', items: ['Actividades por tiempo y horas de impresión'] },
      { id: '24.7', t: 'Por desgaste detectado', items: ['Reemplazo por condición'] },
      { id: '24.8', t: 'Después de una reparación', items: ['Verificación posterior'] },
      { id: '24.9', t: 'Después de transportar la impresora', items: ['Seguros de transporte y recalibración'] },
      { id: '24.10', t: 'Historial, exportación e importación', items: ['Último y próximo mantenimiento, horas, responsable, repuestos, observaciones y estado'] }
    ]
  },
  {
    n: 25, id: 'repuestos', icon: 'tag', nivel: 'Intermedio', titulo: 'Herramientas, consumibles y repuestos',
    resumen: 'Catálogo visual de herramientas, consumibles y repuestos, con su uso y criterio de reemplazo.',
    carpetas: ['24_Herramientas_Repuestos'],
    secciones: [
      { id: '25.1', t: 'Herramientas de mantenimiento', items: ['Llaves Allen, aguja de desobstrucción, pinzas, cepillos, paños de microfibra'] },
      { id: '25.2', t: 'Productos de limpieza y lubricantes autorizados', items: ['Aceite y grasa lubricante incluidos [oficial]'] },
      { id: '25.3', t: 'Consumibles del cabezal', items: ['Boquillas, hotends, protectores de silicona, cortadores'] },
      { id: '25.4', t: 'Tubos PTFE y limpiadores de boquilla', items: ['Longitudes y repuestos'] },
      { id: '25.5', t: 'Placas de impresión', items: ['Tipos y criterio de reemplazo'] },
      { id: '25.6', t: 'Filtros', items: ['Filtro de carbón activado / HEPA [oficial]'] },
      { id: '25.7', t: 'Correas y repuestos mecánicos', items: ['Repuestos para técnicos autorizados'] },
      { id: '25.8', t: 'Consumibles del AMS', items: ['Desecante, PTFE, acopladores [opcional]'] },
      { id: '25.9', t: 'Inventario mínimo recomendado', items: ['Existencias sugeridas para la institución [ACP]'] }
    ]
  },
  {
    n: 26, id: 'anexos', icon: 'clipboard', nivel: 'Todos', titulo: 'Buenas prácticas y anexos',
    resumen: 'Checklists, glosario, preguntas frecuentes, tablas resumen, referencias y formatos institucionales.',
    carpetas: ['25_Logos_Institucionales'], modulos: [{ sec: '26.1', m: 'checklist:antes-imprimir' }, { sec: '26.2', m: 'checklist:despues-imprimir' }],
    secciones: [
      { id: '26.1', t: 'Checklist antes de imprimir', items: ['Checklist interactiva'] },
      { id: '26.2', t: 'Checklist después de imprimir', items: ['Checklist interactiva'] },
      { id: '26.3', t: 'Checklist de mantenimiento', items: ['Versión imprimible'] },
      { id: '26.4', t: 'Glosario técnico', items: ['Términos de impresión 3D y de la H2S'] },
      { id: '26.5', t: 'Preguntas frecuentes', items: ['Dudas habituales de usuarios nuevos'] },
      { id: '26.6', t: 'Tablas resumen', items: ['Materiales', 'Defectos', 'Calibraciones', 'Repuestos'] },
      { id: '26.7', t: 'Referencias oficiales', items: ['Wiki de Bambu Lab, página de producto, Bambu Studio y soporte'] },
      { id: '26.8', t: 'Control de versiones y registro de cambios', items: ['Versión del manual, firmware y Bambu Studio de referencia'] },
      { id: '26.9', t: 'Formato de reporte de fallas', items: ['Formulario institucional [ACP]'] },
      { id: '26.10', t: 'Contacto con soporte técnico', items: ['Flujo interno ACP → Bambu Lab [ACP]'] }
    ]
  },
  {
    n: 27, id: 'laser', icon: 'laser', nivel: 'Técnico autorizado', opcional: true, titulo: 'Módulo láser (accesorio opcional)',
    resumen: 'Información para evaluar el módulo láser de 10 W de la H2S y, si se adquiere, instalarlo y operarlo de forma segura: es un producto láser de clase 4 que solo funciona como clase 1 con todas las protecciones de la impresora completas y activas. La ACP no ha comprado ni usado este accesorio.',
    carpetas: ['26_Modulo_Laser_Opcional'], modulos: [{ sec: '27.15', m: 'laser-materiales' }],
    secciones: [
      { id: '27.1', t: 'Qué es el módulo láser y qué opciones hay para la H2S', items: ['La ACP no ha comprado ni usado este accesorio; este capítulo es informativo, para evaluarlo y operarlo de forma segura si se adquiere.', 'Para convertir una H2S en la versión H2SL se compra el kit de actualización láser de 10 W (10W Laser Upgrade Kit) y se siguen estrictamente los pasos de la guía de actualización. [oficial]', 'La instalación del kit es relativamente compleja: se recomienda leer toda la guía y ver el video instructivo antes de empezar. Tiempo estimado: 1 hora. [oficial]', 'La documentación oficial tiene además una guía de instalación del módulo láser para la H2S, que incluye quitar los tornillos de fijación de la bomba de aire de la impresora. [oficial]', 'El módulo láser de Bambu Lab usa luz láser azul de 455 nm ± 5 nm para grabar patrones en superficies o cortar materiales. [oficial]', 'Producto: Bambu Lab Laser Module 10W, modelo SL001. [oficial]', 'El documento de seguridad de la serie H2 muestra la ubicación de la etiqueta en módulos de 10 W y de 40 W. [oficial]', 'Las páginas de la H2S revisadas solo mencionan el módulo de 10 W [verificar].'] },
      { id: '27.2', t: 'Contenido del kit de actualización láser', items: ['1: base láser (plataforma láser). [oficial]', '2: placa protectora láser superior. [oficial]', '3: ventana de seguridad láser frontal. [oficial]', '4: lamas (6). [oficial]', '5: cámara BirdsEye (sus clips y tornillos vienen incluidos aunque no aparecen en la imagen). [oficial]', '6: llave Allen H2.5. [oficial]', '7: tubo de extracción de humos. [oficial]', '8: tubo de asistencia de aire. [oficial]', '9: cable de conexión de la bomba de aire. [oficial]', '10: módulo láser de 10 W (su caja trae guía de inicio rápido y un lente láser de repuesto). [oficial]', '11: abrazadera del tubo. [oficial]', '12: botón de parada de emergencia. [oficial]', '13: cepillo de limpieza. [oficial]', '14: bomba de aire. [oficial]', '15: adaptador del tubo de extracción de humos. [oficial]', '16: bloques de sujeción (4). [oficial]', 'Herramienta adicional que indica la guía: llave Allen H2.0. [oficial]'] },
      { id: '27.3', t: 'Partes del módulo láser', items: ['Connector: conector del cable que va al cabezal. [oficial]', 'Air Assist Tube Coupler: acople del tubo de asistencia de aire, en la parte superior. [oficial]', 'Quick-release Lever: palanca de liberación rápida, con posiciones «Unlocked» (desbloqueada) y «Locked» (bloqueada). [oficial]', 'Status Indicator: indicador de estado (franja vertical del frente). [oficial]', 'Air Concentrator: concentrador de aire, en la parte inferior. [oficial]', 'Laser Height Probe: sonda de altura láser, en el costado. [oficial]', 'Flame Sensor: sensor de llama, en la cara inferior. [oficial]', 'Air Assist Nozzle & Laser Lens: boquilla de asistencia de aire y lente láser, en la cara inferior. [oficial]', 'Temperature Sensor: sensor de temperatura, en la cara inferior. [oficial]'] },
      { id: '27.4', t: 'Especificaciones técnicas (documento de la serie H2)', items: ['Tipo de láser: semiconductor. [oficial]', 'Longitud de onda: 455 nm ± 5 nm (luz azul) y 850 nm ± 5 nm (infrarroja). [oficial]', 'Potencia del láser: 10 W ± 1 W. [oficial]', 'Tamaño del punto láser: 0,03 mm × 0,14 mm. [oficial]', 'Temperatura de trabajo: 0 °C a 35 °C. [oficial]', 'Velocidad máxima de grabado: 400 mm/s. [oficial]', 'Espesor máximo de corte: 5 mm (contrachapado de tilo, basswood plywood). [oficial]', 'Clase de seguridad láser del módulo: clase 4. [oficial]', 'Clase de seguridad láser del conjunto: clase 1, cuando la protección de la impresora está completa y funciona correctamente. [oficial]', 'Área de grabado: 310 mm × 270 mm. Rango de altura de procesamiento: 0 mm a 280 mm (valores de la tabla de la serie H2; ver dudas). [oficial]', 'Posicionamiento XY: visual, precisión < 0,3 mm. Medición de altura Z: micro lidar, precisión ± 0,1 mm. [oficial]', 'Funciones de seguridad: detección de llama, detección de temperatura, sensor de puerta, detección de instalación del módulo láser y llave de seguridad incluida. Incluye también grabación en timelapse. [oficial]', 'Bomba de aire: integrada; 30 kPa, 30 L/min. [oficial]', 'El kit de actualización de la H2S trae una bomba de aire externa que se coloca sobre la mesa [verificar].', 'Diámetro exterior del adaptador del tubo de ventilación: 100 mm. [oficial]', 'Tipos de material admitidos: madera, caucho, lámina metálica, cuero, acrílico oscuro, piedra y otros. [oficial]'] },
      { id: '27.5', t: 'Clasificación y riesgos del láser', items: ['PELIGRO: un rayo láser intenso puede causar daños irreversibles en los ojos, incluso ceguera, por exposición directa o indirecta. La radiación láser de alta potencia puede quemar la piel y, en ciertas situaciones, provocar incendios o explosiones. [oficial]', 'La luz azul y la ultravioleta son más peligrosas que la roja o la infrarroja: atraviesan la córnea y el cristalino y llegan a la retina, con posible daño a largo plazo como degeneración macular y quemaduras de retina. [oficial]', 'El riesgo aumenta con mayor potencia, mayor concentración del haz y mayor tiempo en un mismo punto. La exposición directa, la reflexión especular y la reflexión difusa pueden causar lesiones de distinta gravedad. [oficial]', 'Etiqueta del módulo de 10 W: «DANGER», «LASER 4» y «VISIBLE AND INVISIBLE LASER RADIATION – AVOID EYE OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION» (radiación láser visible e invisible; evite la exposición de ojos o piel a la radiación directa o dispersa). Potencia máxima de salida 10 W; longitudes de onda 455 nm ± 5 nm y 850 nm ± 5 nm. [oficial]', 'Aviso de cumplimiento: «VISIBLE AND INVISIBLE LASER RADIATION – DO NOT STARE INTO BEAM – CLASS 4 LASER PRODUCT», clasificado según IEC 60825-1:2014, EN 60825-1:2014+A11:2021, GB 7247.1-2012, BS EN 60825-1:2014+A11:2021 y AS/NZS 60825-1:2014. [oficial]', 'Tabla de clases del documento: clase 3B (5–500 mW) y clase 4 (> 500 mW) exigen equipo de protección láser para ojos y piel; la clase 4 incluye equipos de corte láser. [oficial]', 'Cualquier equipo láser puede reclasificarse como clase 1 si tiene los cerramientos y salvaguardas adecuados instalados. [oficial]', 'El procesamiento láser puede generar contaminantes del aire potencialmente nocivos. [oficial]', 'Normas de referencia que cita el fabricante: EN 60825-1:2014 + A11:2021 (Europa), IEC 60825-1:2014 (internacional), ANSI Z136.1-2022 (EE. UU.) y GB 7247.1-2012 (China). [oficial]'] },
      { id: '27.6', t: 'Capacitación, protección ocular y prácticas de trabajo seguro', items: ['Todo el personal que trabaje con láser debe recibir capacitación en seguridad láser (sistema de clasificación y procedimientos), en especial antes de trabajar con láseres de clase 3B o 4. [oficial]', 'El producto debe usarlo personal con la capacitación, los conocimientos y la experiencia necesarios. No opere el módulo láser sin la orientación adecuada. [oficial]', 'Marque las áreas controladas de láser con señales de advertencia que indiquen la clase del láser y sus peligros. [oficial]', 'Gafas de protección: elíjalas según la longitud de onda del láser y su valor OD; revise el lente (manchas, picaduras, rayas, recubrimiento dañado) y la montura (rota, agrietada, correa floja); compruebe el ajuste a la cara y guárdelas según las indicaciones del fabricante. [oficial]', 'No mire intencionalmente la luz láser. No luche contra el reflejo de parpadeo o de apartar la vista. [oficial]', 'Nunca dirija el haz hacia personas. Use el láser solo en el área destinada y nunca permita que el haz salga de ella. [oficial]', 'Retire del área del haz los objetos reflectantes innecesarios, como relojes, joyas o herramientas. [oficial]', 'No mire el punto láser ni la luz reflejada a través de la puerta frontal, de las ventanas de seguridad láser ni de otras aberturas durante periodos prolongados. Si siente molestias, deje de mirar, cierre los ojos o mire a lo lejos; si los síntomas persisten, busque atención médica de inmediato. [oficial]', 'Se recomienda vigilar el trabajo con la función de vista en vivo (live view) en lugar de mirarlo directamente. [oficial]', 'Si alguna placa protectora está abierta y el módulo está encendido, evite mirar directamente el punto de emisión del láser. [oficial]', 'Use el láser estrictamente según las instrucciones del fabricante. [oficial]'] },
      { id: '27.7', t: 'Protecciones de la máquina: interbloqueos, ventanas, llave de seguridad y parada de emergencia', items: ['El módulo láser trabaja dentro de una carcasa cerrada con interbloqueos de seguridad que impiden el contacto directo con el láser. El módulo deja de funcionar si se abre la puerta frontal, la cubierta de vidrio superior o la ventana de seguridad. [oficial]', 'La puerta frontal, las ventanas laterales y la cubierta superior deben ser ventanas de seguridad láser y permanecer cerradas durante el trabajo láser. [oficial]', 'La placa protectora láser superior filtra el láser. [oficial]', 'Protección contra apertura de puerta: el láser se apaga de inmediato si la puerta se abre por accidente. [oficial]', 'Protección contra caída y de comunicación: el módulo apaga el láser si se cae o si se pierde la comunicación. [oficial]', 'Triple detección de llama (sensor de llama, visión y temperatura): al detectar fuego, un zumbador avisa al usuario. [oficial]', 'Inspección de la plataforma: no se permite procesar si se coloca un soporte no compatible. [oficial]', 'Algunos materiales oficiales se identifican por código QR y el trabajo se bloquea si el material no corresponde o si se olvidó quitar la película del acrílico. [oficial]', 'Después de enviar un trabajo hay que pulsar el botón físico de la impresora; así se asegura que el usuario esté frente a la máquina. [oficial]', 'Botón de parada de emergencia: «Press to cut off power» (presione para cortar la alimentación) y «Rotate to restore power» (gire para restablecerla). Debe estar instalado correctamente y en funcionamiento. [oficial]', 'La parte trasera de la impresora y el botón de parada traen llaves de seguridad instaladas; guarde en un lugar seguro la llave que retire de la impresora. [oficial]', 'No use el módulo láser si no está instalado correctamente y con todos los mecanismos de bloqueo y detección de seguridad activos. No cambie ninguna pieza relacionada con la seguridad. [oficial]', 'Nunca opere el equipo con alguna pieza retirada o faltante. No desarme ni altere la estructura, las piezas ni el modo de funcionamiento salvo indicación del soporte de Bambu Lab. [oficial]', 'Norma de la ACP: nunca desactive, puentee ni retire los interbloqueos, los sensores, la ventana de seguridad láser, la placa protectora superior, la llave de seguridad ni el botón de parada de emergencia. [ACP]', 'Cuando no se use, guarde el módulo láser de forma que se impida su uso no autorizado. [oficial]'] },
      { id: '27.8', t: 'Ventilación y extracción de humos', items: ['PELIGRO: el corte láser genera humo que afecta la calidad del aire. Todo el aire extraído debe filtrarse con un purificador de humos (se vende por separado) o descargarse al exterior, donde pueda disiparse con seguridad. [oficial]', 'Antes de descargar al exterior, confirme que cumple las leyes y normas locales y que no afecta el entorno. [oficial]', 'El sistema incluye un adaptador que se fija sobre el ventilador de extracción trasero y un conducto de 100 mm de diámetro y 2 m de largo, sujeto con abrazadera. [oficial]', 'Asegúrese de que el sistema de extracción (adaptador, tubo y demás piezas) esté bien instalado y sujeto, y trabaje en un ambiente bien ventilado. [oficial]', 'Si hay una fuga importante de humo u olores inusuales, detenga de inmediato el trabajo láser, revise el sistema de ventilación y corríjalo. [oficial]', 'Si aparecen síntomas respiratorios, deje de usar el equipo y busque atención médica de inmediato. [oficial]', 'En el purificador opcional, la velocidad del ventilador se ajusta con la perilla; el cartucho filtrante debe reemplazarse con regularidad. [oficial]', 'La acumulación de humo dentro de la máquina reduce la eficiencia y el rendimiento y puede causar daños. [oficial]'] },
      { id: '27.9', t: 'Prevención de incendios', items: ['PELIGRO: el trabajo láser tiene riesgo de incendio. Siempre debe haber una persona supervisando el módulo láser mientras trabaja; no se aleje ni deje la impresora sin atención. [oficial]', 'Los materiales orgánicos, como el tilo (basswood) y el acrílico, tienen alta probabilidad de producir llama abierta. Vigile de cerca el interior y, si aparecen llamas, use de inmediato un extintor de CO2 u otro medio adecuado. [oficial]', 'Tenga cerca de la máquina un extintor de CO2 u otro equipo de extinción adecuado, inspeccionado y mantenido con regularidad. Conozca los protocolos contra incendios. [oficial]', 'Mantenga lejos del equipo las sustancias inflamables, explosivas o volátiles, como papel, alcohol y gasolina. [oficial]', 'Antes de imprimir o procesar, retire la película protectora del láser y compruebe que no haya objetos extraños ni restos de impresión dentro de la cámara. [oficial]', 'Al terminar cada trabajo, retire todos los restos de la plataforma láser. Limpie con regularidad el equipo y el área de trabajo. [oficial]', 'Mantenga el sistema de extracción funcionando durante el trabajo para disipar el humo. [oficial]'] },
      { id: '27.10', t: 'Procedimiento de emergencia y responsable de seguridad láser (LSO)', items: ['Prepare de antemano un plan para accidentes con láser, con primeros auxilios y contactos de emergencia. [oficial]', 'Ante una emergencia: detenga la máquina (parada de emergencia, apagado, desconexión), busque atención médica si hace falta y avise al área de protección radiológica para revisar el incidente. [oficial]', 'Durante todo el trabajo láser debe haber alguien presente, listo para pulsar el botón de parada de emergencia y cortar la alimentación de inmediato ante una emergencia o una situación inesperada. [oficial]', 'El LSO (Laser Safety Officer) es la persona responsable de gestionar el riesgo y con autoridad para asegurar el cumplimiento de las normas. Debe poder evaluar los sistemas y validar los conocimientos y habilidades del personal. [oficial]', 'El LSO puede ser un gestor de riesgos, un oficial de salud y seguridad ocupacional u otra persona calificada. Es el contacto y portavoz del programa láser ante auditorías, inspecciones o situaciones médico-legales. [oficial]', 'Debe haber un solo LSO; cuando no esté presente durante el uso del láser, debe designarse un LSO adjunto (DLSO) con igual autoridad, responsabilidad y conocimientos. [oficial]'] },
      { id: '27.11', t: 'Condiciones del lugar y del personal', items: ['Desconecte el producto de la alimentación antes de cualquier instalación o mantenimiento. La instalación y el mantenimiento deben hacerlos personas capacitadas, según las instrucciones del fabricante y las normas de seguridad locales. [oficial]', 'El producto debe estar bien ensamblado con una impresora de la serie H2 de Bambu Lab para poder usarse. [oficial]', 'Uso solo en interiores, en ambiente seco; humedad recomendada menor de 85 %. [oficial]', 'Temperatura de funcionamiento recomendada del producto: 10 °C a 30 °C. El módulo láser debe operarse entre 0 °C y 35 °C y almacenarse entre −10 °C y 40 °C [verificar]. [oficial]', 'Coloque el equipo sobre un banco de trabajo limpio, estable y nivelado, en un lugar bien ventilado. Mantenga el área ordenada y las mesas o estantes que lo soportan firmes. [oficial]', 'Revise el equipo antes de usarlo; si detecta daños, deje de usarlo de inmediato. [oficial]', 'No toque el producto con partes del cuerpo mojadas ni lo opere descalzo. No meta las manos dentro mientras funciona. [oficial]', 'No abra ningún panel de acceso (puerta frontal, cubierta superior, cubiertas laterales) mientras el láser trabaja. [oficial]', 'No se permite su uso por niños; no se recomienda que lo operen menores de edad. Mantenga el área libre de curiosos, niños y mascotas mientras el láser trabaja. [oficial]'] },
      { id: '27.12', t: 'Instalación (resumen)', items: ['Antes de usarlo, descargue el software Bambu Suite y actualice el firmware de la impresora a la última versión. [oficial]', 'Lea la guía de inicio rápido, el descargo de responsabilidad y la información de seguridad antes del primer uso. [oficial]', 'Kit de actualización (H2S → H2SL), en orden: desempaque; cambio de la puerta de vidrio frontal por la ventana de seguridad láser; cámara BirdsEye; bomba de aire y tubos; adaptador y tubo de extracción de humos; botón de parada de emergencia; módulo láser; configuración de la cámara BirdsEye; plataforma láser; placa protectora superior; configuración del módulo láser (ver las guías correspondientes del manual). [oficial]', 'Instalación del módulo láser en la H2S: retirar la placa y apagar; botón de parada de emergencia; conducto de escape (al exterior o al purificador); quitar los tornillos de fijación de la bomba de aire; montar el módulo, su cable y su tubo de aire; encender; calibrar la cámara superior; montar el panel de panal; inicialización del módulo (ver las guías correspondientes del manual). [oficial]', 'Guarde los tornillos de fijación de la bomba de aire: si transporta la impresora, reinstálelos y use el embalaje original. [oficial]', 'Confirme que la plataforma láser esté bien colocada, el módulo bien montado y todas las conexiones del módulo y del tubo de asistencia de aire firmes. [oficial]'] },
      { id: '27.13', t: 'Calibraciones del módulo láser', items: ['Antes de procesar, busque los avisos de calibración en la página «Assistant»: suelen ser «Laser Module Begin Setup», «Laser Module Mount Calibration» y «BirdsEye Camera Begin Setup». [oficial]', 'Sin estas calibraciones la máquina no puede usar las funciones láser ni de corte; sirven para medir la posición del foco y poner la máquina en modo de posición absoluta. [oficial]', 'Laser Module Begin Setup: se hace una sola vez al usar el módulo por primera vez, y de nuevo si se cambia por otro módulo. Calibra la posición y la distancia focal del láser (XYZ) y requiere la plataforma láser y la tarjeta de calibración sobre la cama. [oficial]', 'Laser Module Mount Calibration: se repite cada vez que la máquina o los motores se vuelven a encender, o si los motores pierden pasos. Aparece sola en «Assistant». Lleva el módulo a su origen y determina su posición respecto a la cama; requiere la plataforma láser colocada. [oficial]', 'El posicionamiento del foco se pierde si la impresora se apaga, si se hace el origen de los ejes X/Y/Z, si se ejecutan otras calibraciones o si hay pérdida de pasos; entonces hay que recalibrar. [oficial]', 'BirdsEye Camera Begin Setup: calibra la cámara BirdsEye para mejorar la corrección de las fotos. Usa los cuatro marcadores de la cama, que deben quedar a la vista; no ponga nada sobre la cama. [oficial]', 'La cámara viene calibrada de fábrica, pero el transporte o el uso prolongado pueden desajustarla. Si la precisión no es satisfactoria, recalíbrela desde «Settings › Toolbox». [oficial]'] },
      { id: '27.14', t: 'Flujo de trabajo de un grabado o corte', items: ['Vincule la impresora con Bambu Handy escaneando el código QR, abra Bambu Suite en la PC e inicie sesión. [oficial]', 'En el lienzo de Bambu Suite, importe la imagen que quiere procesar y elija el tipo de proceso. [oficial]', 'Coloque la plataforma láser y el material sobre la cama. Haga clic en «Prepare» y elija el material en «Material Batch», a la derecha. [oficial]', 'Haga clic en «Capture image»: en unos segundos obtiene la imagen de fondo del área de trabajo. Ajuste el diseño a la posición deseada y, cuando esté correcto, haga clic en «Make» para enviar el trabajo. [oficial]', 'Si eligió el material antes de «Capture image», la cámara mide su espesor al tomar la imagen. Puede volver a medirlo con «Measure» en «Material Batch › Thickness». [oficial]', 'Antes de la medición de altura, no deje en la cámara objetos ajenos al trabajo: el punto de medición se elige automáticamente según el contorno del objeto. [oficial]', 'Configure parámetros correctos en el software; no grabe ni corte materiales desconocidos o que puedan liberar gases nocivos. [oficial]', 'Asegúrese de que la cubierta y la puerta frontal estén cerradas. Después de enviar el trabajo, pulse «Start» en la pantalla o mantenga pulsado el botón físico de la parte superior de la impresora (alrededor de 1 segundo) para iniciar. [oficial]', 'PELIGRO: el trabajo láser puede causar incendios. No se aleje ni deje la impresora sin atención mientras procesa. [oficial]'] },
      { id: '27.15', t: 'Materiales procesables y no procesables', items: ['La lista oficial es solo de referencia y aplica a la serie H2 (láser y corte). La documentación oficial aclara que un material que no está en la lista no es necesariamente imposible de procesar. [oficial]', 'Sin embargo, el documento de seguridad pide no grabar ni cortar materiales desconocidos o que puedan liberar gases nocivos, como el PVC. [oficial]', 'Evite procesar materiales muy reflectantes: las superficies tipo espejo pueden reflejar el láser y causar daños al equipo o lesiones. [oficial]', 'Los materiales azules o casi azules, muy transparentes o muy reflectantes no absorben la luz azul del láser. El cobre, el oro, otros metales que no la absorben y los materiales espejo no se pueden procesar. [oficial]', 'La humedad en la superficie o un alto contenido de humedad reducen el rendimiento del grabado. Limpie o seque el material, sin secarlo en exceso porque puede combarse o deformarse. [oficial]', 'La tabla también tiene una columna «Basic Cut (Fine Point Blade)» del módulo de corte con cuchilla; aquí solo se copian las columnas de grabado y corte láser.', 'Para materiales combados, resbaladizos, altos e inestables o livianos, use bloques de sujeción; se recomiendan en general para tableros de madera dura y placas metálicas. [oficial]', 'Espesor máximo de corte: 5 mm en contrachapado de tilo. [oficial]'] },
      { id: '27.16', t: 'Limpieza y mantenimiento', items: ['Después de cada trabajo, limpie los restos y el polvo del área de trabajo para reducir el riesgo de incendio y la exposición a partículas nocivas. [oficial]', 'Al terminar cada trabajo, retire todos los restos de la plataforma láser. [oficial]', 'El humo se acumula dentro de la máquina y reduce su eficiencia y rendimiento, y puede dañarla. Haga mantenimiento periódico según los avisos de mantenimiento del equipo. [oficial]', 'Si el láser no marca, revise que la boquilla y el lente láser estén bien montados, sin objetos extraños que los tapen, y que el lente de la ventana no esté sucio; si lo está, límpielo. [oficial]', 'El kit incluye un cepillo de limpieza y la caja del módulo trae un lente láser de repuesto. [oficial]', 'La documentación oficial remite a guías de mantenimiento periódico del módulo láser que no forman parte de esta revisión; no se indican aquí frecuencias ni procedimientos de limpieza del lente [verificar].'] },
      { id: '27.17', t: 'Preguntas frecuentes y solución de problemas', items: ['Diferencia entre calibraciones: «Begin Setup» ubica el foco en X, Y y Z con material de prueba (primera vez); «Mount Calibration» ubica X e Y y usa la Z guardada, sin material de prueba (cada vez que hace falta reubicar el foco). [oficial]', 'Si la posición de trabajo del láser es incorrecta, la cámara BirdsEye pudo moverse por vibraciones: con el módulo láser conectado, haga «Toolbox › BirdsEye Camera Calibration». [oficial]', 'No se recomienda procesar directamente sobre la base sin soporte (lamas o rejilla): solo permite grabado superficial, no corte; el módulo puede chocar con la plataforma cerca del borde; y la altura medida resulta unos 15 mm más baja, incluso negativa. [oficial]', 'Si la calibración inicial tiene mucha vibración y ruido, confirme que quitó el tornillo de fijación de la bomba de aire (llave H2.0, marcado en rojo). Si ya lo quitó y el ruido sigue, grabe un video y contacte al soporte técnico. [oficial]', 'Si el láser no emite o no deja marca: revise si la luz está bloqueada o el lente sucio; si la energía es insuficiente (pruebe velocidad y potencia, por ejemplo con una matriz potencia-velocidad); si el material está húmedo, es azul, transparente, reflectante o metálico no compatible; si la posición o el espesor medido son incorrectos (vuelva a calibrar la altura o ingrese el espesor a mano). Si todo está bien, el módulo puede estar dañado: contacte al servicio al cliente. [oficial]', 'Si el corte no atraviesa el material y el grabado es normal, la bomba de aire puede no estar bien conectada o la boquilla de asistencia de aire no está soplando aire. [oficial]', 'Si la pantalla indica tipo de plataforma incorrecto con la plataforma correcta puesta, tome una foto para refrescar el tipo de plataforma, o ignore el error e inicie: la máquina lo verifica al iniciar. [oficial]', 'Piezas pequeñas: si el sistema indica por error que no hay material, confirme que sí está y pulse «Ignore». Elija el material e ingrese el espesor correcto antes de tomar la foto. [oficial]', 'Para piezas pequeñas y livianas que el aire puede mover, use la rejilla en lugar de las lamas y, si hace falta, un bloque de peso colocado en horizontal (no vertical, para que no choque con la herramienta) y sin cubrir la pieza. [oficial]'] }
    ]
  }
];

/* Capítulo 27: materiales procesables con el módulo láser (lista oficial de la serie H2, solo de referencia) y materiales prohibidos. */
H2S.laser = {
  materiales: [{"material":"Madera","grabado":"sí","corte":"sí","nota":""},{"material":"Corcho","grabado":"sí","corte":"sí","nota":""},{"material":"Acrílico","grabado":"sí","corte":"sí","nota":"No se puede procesar acrílico azul, blanco ni transparente; solo es compatible parte del acrílico opaco."},{"material":"Acero inoxidable","grabado":"sí","corte":"no","nota":""},{"material":"Aluminio","grabado":"sí","corte":"no","nota":""},{"material":"Metal chapado","grabado":"sí","corte":"no","nota":""},{"material":"Metal pintado con aerosol","grabado":"sí","corte":"no","nota":""},{"material":"Bambú","grabado":"sí","corte":"sí","nota":""},{"material":"Vidrio","grabado":"sí","corte":"no","nota":"Solo vidrio opaco."},{"material":"Cerámica","grabado":"sí","corte":"no","nota":""},{"material":"MDF","grabado":"sí","corte":"sí","nota":""},{"material":"Pizarra (shale)","grabado":"sí","corte":"no","nota":""},{"material":"Papel","grabado":"sí","corte":"sí","nota":""},{"material":"Papel kraft","grabado":"sí","corte":"sí","nota":""},{"material":"Papel adhesivo","grabado":"no","corte":"no","nota":"La lista solo lo marca para corte con cuchilla (módulo de corte), no para láser."},{"material":"Cartulina","grabado":"sí","corte":"sí","nota":""},{"material":"Vinilo termotransferible","grabado":"no","corte":"no","nota":"La lista solo lo marca para corte con cuchilla (módulo de corte), no para láser."},{"material":"Adhesivo de PVC","grabado":"no","corte":"no","nota":"Solo corte con cuchilla (módulo de corte). El PVC puede liberar gases nocivos: prohibido procesarlo con láser."},{"material":"Adhesivo reflectante","grabado":"no","corte":"no","nota":"La lista solo lo marca para corte con cuchilla (módulo de corte), no para láser."},{"material":"Polipiel PU granulada","grabado":"sí","corte":"sí","nota":""},{"material":"Parche termoadhesivo de PU","grabado":"sí","corte":"no","nota":""},{"material":"Papel de cuaderno","grabado":"sí","corte":"sí","nota":"Aparece también en la tabla de materiales adicionales a los oficiales de la serie H2."},{"material":"Papel perlado","grabado":"sí","corte":"sí","nota":"Aparece también en la tabla de materiales adicionales a los oficiales de la serie H2."},{"material":"Lámina de PVC","grabado":"no","corte":"no","nota":"Solo corte con cuchilla (módulo de corte), hasta 0,3 mm, con mucho desgaste de la cuchilla. El PVC puede liberar gases nocivos: prohibido procesarlo con láser."},{"material":"Cartón corrugado","grabado":"sí","corte":"sí","nota":"Aparece también en la tabla de materiales adicionales a los oficiales de la serie H2."},{"material":"Película protectora de tapete de corte","grabado":"no","corte":"no","nota":"La lista solo la marca para corte con cuchilla (módulo de corte), no para láser."},{"material":"Papel de transferencia por sublimación","grabado":"no","corte":"no","nota":"La lista solo lo marca para corte con cuchilla (módulo de corte), no para láser."},{"material":"Fieltro","grabado":"sí","corte":"sí","nota":"Aparece también en la tabla de materiales adicionales a los oficiales de la serie H2."},{"material":"Mezclilla (denim)","grabado":"sí","corte":"no","nota":""},{"material":"Terciopelo","grabado":"sí","corte":"no","nota":""}],
  prohibidos: ["PVC en cualquier forma (lámina de PVC, adhesivos de PVC): el documento de seguridad prohíbe grabar o cortar materiales que puedan liberar gases nocivos, como el PVC, porque puede dañar la salud o el equipo. La lista de materiales lo marca como no procesable con láser.","Cualquier material que pueda liberar gases nocivos al grabarlo o cortarlo: puede dañar la salud o el equipo.","Materiales desconocidos, poco conocidos o cuyas propiedades no conozca: el documento de seguridad y la información importante del módulo piden no grabarlos ni cortarlos.","Materiales muy reflectantes o con superficie tipo espejo: pueden reflejar el láser y causar daños al equipo o lesiones al usuario.","No procesable: cobre, oro, otros metales que no absorben la luz azul y materiales espejo, porque no absorben la longitud de onda del láser (cambie de material).","No procesable: acrílico azul, blanco y transparente, y vidrio transparente (solo se graba vidrio opaco).","No procesable: materiales azules o casi azules, muy transparentes o muy reflectantes, porque no absorben la luz azul del láser. La documentación oficial menciona cubrirlos con marcador negro o adhesivo para mejorar la absorción, pero advierte prestar atención a la seguridad del material."]
};
