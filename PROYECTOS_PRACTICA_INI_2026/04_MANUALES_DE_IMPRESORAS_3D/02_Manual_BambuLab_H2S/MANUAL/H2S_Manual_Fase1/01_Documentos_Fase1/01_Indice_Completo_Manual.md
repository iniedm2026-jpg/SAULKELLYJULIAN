# Índice completo del manual — Bambu Lab H2S

Manual interactivo de uso, operación, calibración, mantenimiento y diagnóstico · División de Ingeniería  
Generado: 2026-12-02 · v0.2 (Fase 1)

Etiquetas: **[Oficial]** documentado por Bambu Lab · **[Por verificar]** confirmar en el equipo · **[Opcional]** accesorio o función opcional · **[Sugerencia ACP]** recomendación institucional.


## Parte I · Fundamentos

### Capítulo 1. Introducción y características generales
_Qué es la H2S, para qué se usa en la División de Ingeniería y cuáles son sus especificaciones verificadas._ · Nivel: Todos · Imágenes: 2

- **1.1 Bienvenida, objetivo y alcance**
  - Introducción humanizada
  - Objetivo del manual
  - Alcance: impresión 3D FDM con la H2S (los módulos láser y de corte quedan fuera, salvo que estén instalados) [Por verificar]
  - Público al que está dirigido: usuario nuevo, operador capacitado, técnico autorizado
- **1.2 Cómo usar este manual**
  - Niveles de lectura y rutas de aprendizaje
  - Simbología de seguridad (PELIGRO, ADVERTENCIA, PRECAUCIÓN, AVISO)
  - Etiquetas: Oficial, Sugerencia institucional, Opcional, Por verificar
  - Búsqueda, marcadores y uso sin conexión
- **1.3 Qué es la impresión 3D FDM**
  - Principio de fabricación por deposición de filamento fundido
  - Conceptos básicos: capa, perímetro, relleno, soporte, primera capa
  - Flujo de trabajo: modelo 3D → laminado → envío → impresión → postproceso
- **1.4 Cómo funciona la Bambu Lab H2S**
  - Arquitectura CoreXY con cámara cerrada y calefacción activa [Oficial]
  - Sistema de una sola boquilla con hotend de cambio rápido [Oficial]
  - Diferencias con la H2D: una boquilla, cabezal distinto, mismo bastidor [Oficial]
  - Sensores, cámaras e inteligencia de detección (resumen)
- **1.5 Aplicaciones en la División de Ingeniería**
  - Prototipos y validación de forma y ensamble
  - Plantillas, guías y utillajes de taller
  - Maquetas y material didáctico
  - Criterios de cuándo NO usar impresión 3D (piezas críticas o estructurales) [Sugerencia ACP]
- **1.6 Ventajas y limitaciones**
  - Ventajas: volumen grande, cámara calefactada, automatización de calibración
  - Limitaciones: anisotropía, tolerancias, materiales, tiempos de impresión
  - Limitaciones propias del equipo (una boquilla, purga en multicolor)
- **1.7 Especificaciones técnicas verificadas**
  - Volumen de impresión 340 × 320 × 340 mm [Oficial]
  - Boquilla hasta 350 °C; hotend all-metal con boquilla de acero endurecido [Oficial]
  - Cama caliente hasta 120 °C [Oficial]
  - Cámara con calentamiento activo hasta 65 °C [Oficial]
  - Diámetros de boquilla 0.2 / 0.4 / 0.6 / 0.8 mm [Oficial]
  - Filamento de 1.75 mm y materiales compatibles [Oficial]
  - Velocidad 1000 mm/s y aceleración 20 000 mm/s² (máximas) [Oficial]
  - Alimentación 100–120 / 200–240 VAC; potencia máxima con datos oficiales discrepantes [Por verificar]
  - Pantalla táctil de 5", Wi-Fi 2.4/5 GHz, 8 GB eMMC + puerto USB-A [Oficial]
  - Dimensiones 492 × 514 × 626 mm y 30 kg [Oficial]
  - Número de serie, variante y firmware del equipo ACP [Por verificar]
- **1.8 Configuración instalada en la ACP**
  - Variante adquirida (H2S, AMS Combo o Laser Full Combo) [Por verificar]
  - AMS instalado: modelo y cantidad (AMS 2 Pro / AMS HT) [Por verificar]
  - Accesorios opcionales: Vision Encoder, botón de parada de emergencia, hotend de alto flujo [Opcional]
  - Placas de impresión disponibles en el laboratorio [Por verificar]

### Capítulo 2. Seguridad y recomendaciones generales
_Riesgos, respuestas ante emergencias, apagado seguro y matriz de autorización del personal._ · Nivel: Todos · Imágenes: 3

- **2.1 Principios de seguridad y señalización**
  - Palabras de señal ANSI Z535 / ISO 3864 usadas en el manual
  - Etiquetas de advertencia presentes en el equipo [Por verificar]
  - Equipo de protección personal recomendado [Sugerencia ACP]
- **2.2 Riesgos por altas temperaturas**
  - Boquilla hasta 350 °C, cama hasta 120 °C, cámara hasta 65 °C
  - Zonas calientes del cabezal y del bloque calefactor
  - Tiempos de enfriamiento antes de manipular [Por verificar]
- **2.3 Riesgos eléctricos**
  - Conexión a tomacorriente con puesta a tierra
  - No abrir cubiertas eléctricas ni manipular tarjetas
  - Cable de alimentación, toma e interruptor posteriores
- **2.4 Partes móviles y puntos de atrapamiento**
  - Cabezal CoreXY a alta velocidad
  - Movimiento de la cama en el eje Z
  - No introducir las manos durante la impresión
- **2.5 Manipulación segura de la cama y la placa**
  - Diferencia entre cama caliente y placa extraíble
  - Retiro de la placa solo con la cama fría o con protección
  - Riesgo de cortes con espátulas y bordes
- **2.6 Manipulación segura del cabezal**
  - Cubierta frontal del cabezal y hotend
  - Cortador de filamento y cuchilla
  - Nunca forzar el cabezal con los motores energizados
- **2.7 Ventilación, emisiones y calidad del aire**
  - Emisiones de COV y partículas según material (ABS, ASA, PC, PA)
  - Sistema de filtración: prefiltro G3, HEPA H12 y carbón activado [Oficial]
  - Ventilación del local y ubicación del equipo [Sugerencia ACP]
  - Sustitución del filtro según horas de uso [Oficial]
- **2.8 Uso seguro de herramientas**
  - Espátula y cuchilla rascadora
  - Aguja de desobstrucción y pinzas
  - Llaves Allen H1.5 / H2.0 incluidas [Oficial]
  - Guantes térmicos para trabajos en caliente
- **2.9 Cuándo pausar y cuándo cancelar una impresión**
  - Criterios de pausa (supervisión, cambio de material, verificación)
  - Criterios de cancelación (spaghetti, desprendimiento, colisión)
  - Qué no hacer durante una pausa
- **2.10 Parada de emergencia y apagado seguro**
  - Botón de parada de emergencia: opcional para impresión, obligatorio para láser [Oficial]
  - Configuración real del equipo ACP (instalado o no) [Por verificar]
  - Llave de seguridad (safety key) posterior [Oficial]
  - Secuencia de apagado seguro
- **2.11 Respuesta ante humo, olor a quemado o sobrecalentamiento**
  - Árbol de respuesta inmediata
  - Sensores de llama y detección por cámara [Oficial]
  - Movimientos anormales o colisiones
  - Reporte del incidente [Sugerencia ACP]
- **2.12 Cuándo desconectar la alimentación eléctrica**
  - Situaciones que exigen corte de energía
  - Situaciones en que conviene NO cortar (enfriamiento del hotend) [Por verificar]
  - Reconexión segura
- **2.13 Matriz de autorización del personal**
  - Usuario, operador capacitado, técnico autorizado y soporte oficial [Sugerencia ACP]
  - Procedimientos reservados a personal técnico autorizado
  - Registro de capacitación [Sugerencia ACP]
- **2.14 Prohibiciones**
  - No desactivar ni puentear sensores o enclavamientos
  - No modificar firmware ni archivos internos
  - No dejar impresiones de alta temperatura sin supervisión periódica [Sugerencia ACP]

### Capítulo 3. Identificación de las partes de la impresora
_Vista interactiva de la H2S: cada componente con imagen oficial, función, ubicación y mantenimiento._ · Nivel: Básico · Imágenes: 29

- **3.1 Vista interactiva general**
  - Vistas frontal, interior, cabezal y posterior con puntos interactivos
  - Ficha de cada componente: nombre, función, ubicación, mantenimiento y problemas relacionados
- **3.2 Estructura exterior, puerta y cubierta superior**
  - Chasis de aluminio fundido y paneles
  - Puerta frontal y tapa superior (con sensores Hall) [Oficial]
  - Paneles laterales y forros interiores
  - Rejilla de escape y ventilación superior automática (top vent) [Oficial]
- **3.3 Pantalla táctil, alimentación y llave de seguridad**
  - Pantalla táctil de 5"
  - Interruptor y toma de alimentación posterior [Por verificar]
  - Llave de seguridad (safety key) [Oficial]
  - Puerto USB-A [verificar ubicación]
- **3.4 Cabezal de impresión**
  - Extrusor DynaSense con motor servo [Oficial]
  - Hotend de cambio rápido con hebilla de sujeción (buckle) [Oficial]
  - Boquilla de acero endurecido y protector de silicona
  - Cortador de filamento con palanca y tope plegable [Oficial]
  - Ventiladores del cabezal: enfriamiento de pieza y de hotend
  - Cámara del cabezal (Toolhead Camera) y sensor eddy current [Oficial]
  - Cubierta frontal del cabezal
- **3.5 Sistema de movimiento**
  - CoreXY: correas, poleas y motores [Oficial]
  - Eje X: guía lineal (linear guideway) [Oficial]
  - Eje Y: varillas lineales [Oficial]
  - Eje Z: 3 husillos y 3 varillas lisas, un motor con correa [Oficial]
  - Cadena portacables
- **3.6 Cama caliente y placa de impresión**
  - Cama caliente y superficie magnética
  - Placa extraíble (PEI texturizada incluida) [Oficial]
  - Lámina limpiadora de boquilla en la cama (Nozzle Wiper Sheet) [Oficial]
- **3.7 Limpieza de boquilla y purga**
  - Limpiador de boquilla (tira gruesa y tira de silicona) [Oficial]
  - Rampa de purga y componente de expulsión de filamento [Oficial]
  - Salida posterior de residuos y recipiente colector [Oficial]
- **3.8 Sensores y cámaras**
  - Cámara Live View (esquina de la cámara de impresión) [Oficial]
  - Cámara del cabezal [Oficial]
  - Cámara BirdsEye: solo con módulo láser [Opcional]
  - Sensores de filamento, buffer, puerta, tapa y llama [Oficial]
- **3.9 Gestión del aire y temperatura de cámara**
  - Calentador PTC con ventilador de circulación [Oficial]
  - Ventilador de escape de cámara y ventilador auxiliar [Oficial]
  - Filtro: prefiltro G3, HEPA H12 y carbón activado (lateral derecho interior) [Oficial]
  - Compuerta de conmutación del filtro (Filter Switch Flap) [Oficial]
- **3.10 Alimentación de filamento**
  - Portabobinas externo (lado izquierdo) [Oficial]
  - Buffer de filamento con sensor Hall [Oficial]
  - Tubos PTFE y sus longitudes oficiales [Oficial]
  - Entrada de filamento posterior
- **3.11 Sistema AMS (si está instalado)**
  - AMS 2 Pro o AMS HT [Opcional]
  - Ranuras, alimentadores y desecante
  - Cable de 6 pines y adaptadores [Oficial]
  - AMS Lite: no compatible con la H2S [Oficial]
- **3.12 Conexiones posteriores e identificación**
  - Puerto AMS de 6 pines y puertos de 4 pines reservados [Oficial]
  - Toma de alimentación con interruptor [Por verificar]
  - Etiqueta de identificación y número de serie (ocultar en fotos públicas) [Sugerencia ACP]
- **3.13 Galería de componentes**
  - Catálogo completo con fichas
  - Relación componente → mantenimiento → problemas frecuentes

## Parte II · Puesta en marcha y operación

### Capítulo 4. Instalación y preparación inicial
_Ubicación, condiciones ambientales, desembalaje, retiro de seguros y checklist antes del primer encendido._ · Nivel: Intermedio · Imágenes: 9

- **4.1 Ubicación adecuada y espacio libre**
  - Superficie firme y nivelada para 30 kg
  - Separación mínima de 10 cm respecto a la pared [Oficial]
  - Espacio para abrir puerta y tapa, y acceso posterior
  - Ubicación del recipiente de residuos de purga
- **4.2 Condiciones ambientales**
  - Temperatura de trabajo 10–30 °C y humedad < 85 % [Oficial]
  - Clima de Panamá: humedad, salinidad y polvo [Sugerencia ACP]
  - Ventilación del local y fuentes de calor cercanas
- **4.3 Conexión eléctrica**
  - Tomacorriente con puesta a tierra y capacidad adecuada
  - Evitar extensiones y regletas no certificadas [Sugerencia ACP]
  - Uso de UPS o regulador según política institucional [Por verificar]
- **4.4 Desembalaje y verificación de accesorios**
  - Inventario contra la lista oficial de accesorios [Oficial]
  - Caja de herramientas: llaves, aguja, lubricantes, boquilla de repuesto, etc.
  - Conservación del embalaje para traslados [Sugerencia ACP]
- **4.5 Retiro de seguros de transporte**
  - 4 tornillos y fijaciones de la cama (guardarlos) [Oficial]
  - Bridas cerca del cabezal y del cable (sin cortar correas) [Oficial]
  - Espumas, películas y cinta detrás de la placa [Oficial]
  - Espuma bajo la cama: retirar después de la primera calibración [Oficial]
- **4.6 Instalación del portabobinas externo**
  - Montaje en el lado izquierdo [Oficial]
  - Orientación de la bobina
- **4.7 Instalación de tubos PTFE**
  - Rutas y longitudes oficiales: AMS→buffer 900 mm, portabobinas→buffer 340 mm, buffer→extrusor 590 mm [Oficial]
  - Inserción completa y verificación
- **4.8 Instalación y conexión del AMS**
  - Ubicación del AMS [Opcional]
  - Cable de 6 pines y tubos PTFE
  - Adaptador PTFE 4 en 1 con dos o más AMS [Oficial]
  - Alimentación adicional para secado [Oficial]
- **4.9 Colocación correcta de la placa**
  - Alineación con los topes posteriores
  - Superficie limpia y sin residuos
- **4.10 Inspección inicial de componentes**
  - Estado del cabezal, cables y cadena portacables
  - Correas y guías sin daños visibles
  - Limpiador de boquilla y rampa de purga
- **4.11 Checklist antes del primer encendido**
  - Checklist interactiva con registro
- **4.12 Configuración inicial guiada**
  - Idioma, región y zona horaria [Por verificar]
  - Red (según política institucional)
  - Calibración inicial y verificación de firmware

### Capítulo 5. Encendido y apagado
_Secuencias seguras de encendido, calentamiento, apagado, enfriamiento y recuperación tras un corte de energía._ · Nivel: Básico · Imágenes: 9

- **5.1 Identificación del interruptor principal**
  - Interruptor en el módulo de la toma, parte posterior inferior izquierda [Por verificar]
  - Llave de seguridad insertada: sin ella no enciende [Oficial]
- **5.2 Encendido paso a paso**
  - Inspección previa
  - Encendido y secuencia de arranque
  - Tiempo de arranque [Por verificar]
- **5.3 Pantalla de inicio y estado de la máquina**
  - Indicadores de estado y notificaciones
  - Verificación de errores HMS pendientes
- **5.4 Comprobación de temperaturas**
  - Boquilla, cama y cámara en pantalla
- **5.5 Cama caliente frente a placa de impresión**
  - La cama es el elemento calefactor fijo; la placa es la superficie extraíble
  - La cama se controla desde el sistema, sin interruptor independiente [Por verificar]
- **5.6 Calentamiento de la cama**
  - Ajuste de temperatura desde la pantalla [verificar ruta]
- **5.7 Precalentamiento de la boquilla**
  - Ajuste de temperatura desde la pantalla [verificar ruta]
- **5.8 Preparación de la cámara calefactada**
  - Calentamiento activo de cámara para ABS/ASA/PC/PA
  - Control desde pantalla o desde el perfil del filamento [Por verificar]
- **5.9 Apagado normal**
  - Esperar enfriamiento de la boquilla antes de cortar la energía [Por verificar]
  - Secuencia de apagado
- **5.10 Apagado después de una impresión**
  - Enfriamiento, retiro de pieza y limpieza básica
- **5.11 Enfriamiento antes de realizar mantenimiento**
  - Temperaturas seguras para manipular
  - Verificación en pantalla
- **5.12 Después de una interrupción eléctrica**
  - Recuperación de impresión (Power Loss Recovery) [Oficial]
  - Inspección antes de reanudar
  - Cuándo descartar la impresión

### Capítulo 6. Interfaz de la pantalla táctil
_Recorrido visual por los menús de la pantalla táctil de 5" según el firmware instalado._ · Nivel: Básico · Imágenes: 16

- **6.1 Recorrido general y gestos**
  - Barra lateral: Homepage, Controls, Filaments, Settings y HMS/Assistant [Oficial]
  - Navegación, desplazamiento y confirmaciones
  - Rutas verificadas con firmware 01.03.00.00; confirmar en el equipo ACP [Por verificar]
- **6.2 Pantalla principal**
  - Print Files, temperatura de boquilla, Filament, Network Settings y HMS [Oficial]
- **6.3 Estado de impresión**
  - Progreso, capa, tiempo restante y controles
- **6.4 Temperaturas**
  - Controls › Heatbed Temp y Chamber Temp; boquilla en Nozzle & Extruder [Oficial]
- **6.5 Control de movimientos**
  - Controls › Motion: movimiento de ejes y retorno a origen [Oficial]
  - Controls › Speed: Silent, Standard, Sport, Ludicrous [Oficial]
  - Controls › Air Management (enfriamiento / calefacción) y LED [Oficial]
  - Movimiento libre XYZ (XYZ Free Move, firmware 01.03.00.00) [Oficial] [Por verificar]
- **6.6 Filamentos y AMS**
  - Filament: Device, Spool (Edit / Load / Re-Read), External spool, Tools, Guide [Oficial]
  - Dry and Humidity y estado de ranuras del AMS [Opcional]
  - Settings › AMS Settings: lectura RFID, filamento restante, Auto-Refill [Oficial]
- **6.7 Calibración**
  - Settings › Calibration › Print Calibration [Oficial]
- **6.8 Caja de herramientas (Toolbox)**
  - Nozzle Cold Pull Maintenance, Lead Screws Lubrication, XYZ Axis cleaning, Dry Filament [Oficial]
  - Recordatorios de mantenimiento [Oficial]
- **6.9 Archivos e historial de impresión**
  - Print Files: memoria interna (8 GB eMMC) y USB [Oficial]
  - Historial de trabajos [Por verificar]
- **6.10 Notificaciones, errores y HMS**
  - Niveles HMS: Error (rojo, detiene), Warning (amarillo, pausa), Notification (azul) [Oficial]
  - Assistant/HMS con código QR hacia la guía oficial [Oficial]
  - Lectura de un código HMS de 4 bloques
- **6.11 Configuración general**
  - Settings › Settings: Video, Auto-Sleep, Sound, Status Indicator, Low Power Mode, Chamber Light, Language [Oficial]
  - Print Options: AI Print Monitoring, Build Plate Detection, Auto-Recovery from Step Loss, Open Door Detection, Motion Accuracy Enhancement [Oficial]
- **6.12 Red**
  - Settings › Wi-Fi y Account (vinculación) [Oficial]
  - Settings › Settings › LAN Only [Oficial]
- **6.13 Información, firmware y actualizaciones**
  - Settings › Firmware: versión y actualización [Oficial]
  - Device and Serial Number; Export Log to External Storage [Oficial]
  - Restore Factory Settings (irreversible) [Oficial]
- **6.14 Mapa de menús**
  - Árbol navegable de menús (ilustrado con las capturas oficiales de la pantalla)

### Capítulo 7. Conexión a la red y comunicación
_Conexión Wi-Fi, vinculación con Bambu Studio, modo LAN Only y transferencia de archivos según la política de TI._ · Nivel: Intermedio · Imágenes: 5

- **7.1 Política de seguridad informática institucional**
  - Autorización de TI antes de conectar el equipo [Sugerencia ACP]
  - No abrir puertos, no modificar redes, no usar servicios externos sin autorización [Sugerencia ACP]
- **7.2 Conexión Wi-Fi**
  - Bandas 2.4 GHz y 5 GHz [Oficial]
  - Procedimiento en pantalla
- **7.3 Conexión Ethernet**
  - Ethernet no figura en las especificaciones oficiales de la H2S [verificar en el equipo]
- **7.4 Vinculación con Bambu Studio**
  - Modo nube (cuenta Bambu Lab) frente a modo LAN
  - Procedimiento de vinculación
- **7.5 Bambu Handy (cuando esté permitido)**
  - Uso en dispositivos autorizados [Sugerencia ACP] [Opcional]
- **7.6 Modo LAN Only**
  - Settings › Settings › LAN Only: desactiva nube, Handy e historial [Oficial]
  - Vinculación por Access Code (o IP + Access Code en otra VLAN) [Oficial]
  - Developer Mode: no habilitar sin autorización de TI [Sugerencia ACP]
  - Código de acceso: nunca mostrarlo en capturas
- **7.7 Identificar la impresora en el laminador**
  - Nombre del equipo y convención institucional de nombres [Sugerencia ACP]
- **7.8 Envío de archivos a imprimir**
  - Desde Bambu Studio
  - Opciones del cuadro de envío
- **7.9 Impresión local mediante USB**
  - Memoria USB-A 2.0 FAT32/exFAT, sin hub, mínimo 10 MB/s [Oficial]
  - El timelapse requiere memoria USB [Oficial]
  - Impresión LAN sin USB desde firmware 01.02.00.00 [Oficial]
- **7.10 Solución de problemas de conexión**
  - Impresora desconectada
  - Fallas de transferencia de archivos
- **7.11 Protección de datos en capturas**
  - Ocultar IP, códigos de acceso, número de serie y cuentas [Sugerencia ACP]

## Parte III · Materiales, carga y calibración

### Capítulo 8. Filamentos y materiales
_Familias de materiales, compatibilidad con boquillas y AMS, y selector interactivo con perfiles oficiales._ · Nivel: Básico · Imágenes: 1

- **8.1 Qué es un filamento y diámetro compatible**
  - Filamento de 1.75 mm [Oficial]
  - Tolerancias y calidad
- **8.2 Cómo leer una bobina y su etiqueta**
  - Fabricante, material, color, temperaturas recomendadas
  - Etiqueta RFID de bobinas Bambu Lab (con AMS)
- **8.3 PLA, PLA Silk y PLA Matte**
  - Características, usos y precauciones
- **8.4 PETG**
  - Características, usos y precauciones
- **8.5 ABS y ASA**
  - Necesidad de cámara cerrada y ventilación
- **8.6 TPU**
  - Flexibles: restricciones con el AMS [Por verificar]
- **8.7 Nylon (PA) y policarbonato (PC)**
  - Higroscopicidad y temperaturas altas
- **8.8 Reforzados con fibra de carbono y de vidrio**
  - Abrasividad: boquilla de acero endurecido [Oficial]
  - Desgaste de componentes
- **8.9 Materiales de soporte**
  - PVA, BVOH y soportes de interfaz [Oficial]
- **8.10 Selector interactivo de materiales**
  - Boquilla, cama, cámara, ventilación, AMS, secado, dificultad y precauciones por material
- **8.11 Compatibilidad con AMS, boquillas y placas**
  - Tabla cruzada de compatibilidad
- **8.12 Materiales aprobados en la institución**
  - Lista de materiales autorizados y proveedores [Sugerencia ACP]

### Capítulo 9. Cambio, carga y descarga de filamento
_Procedimientos separados para filamento externo y sistema AMS, con secuencias fotográficas numeradas._ · Nivel: Básico · Imágenes: 12

- **9.1 Antes de empezar: inspección del filamento**
  - Extremo recto, sin dobleces, cortado en bisel
  - Bobina sin cruces ni enredos
- **9.2 Filamento externo: preparación y colocación**
  - Preparación de la bobina
  - Colocación en el portabobinas
  - Introducción en el tubo PTFE
- **9.3 Filamento externo: carga desde la pantalla**
  - Selección del material
  - Carga y verificación de extrusión
- **9.4 Filamento externo: descarga y retiro**
  - Descarga desde la pantalla
  - Retiro y almacenamiento de la bobina
- **9.5 AMS: identificación de ranuras y colocación de bobinas**
  - Numeración de ranuras
  - Colocación correcta de bobinas [Opcional]
- **9.6 AMS: carga automática e identificación del material**
  - Lectura RFID de bobinas Bambu Lab
  - Configuración manual de material y color
- **9.7 AMS: sincronización con Bambu Studio**
  - Sincronizar materiales y colores del AMS
- **9.8 AMS: cambio y retiro de bobinas**
  - Cambio de filamento y retiro seguro
- **9.9 Errores de alimentación**
  - Filamento atascado, enredado o roto dentro del tubo
  - Acciones permitidas y cuándo escalar
- **9.10 Materiales incompatibles con el AMS**
  - Materiales no recomendados en el AMS [Por verificar]
- **9.11 Cambio de color y gestión de purgas**
  - Volumen de purga y residuos
- **9.12 Secado con el AMS**
  - AMS 2 Pro hasta 65 °C; AMS HT hasta 85 °C [Oficial]
  - Secado mientras imprime: firmware 01.02.00.00 o superior [Oficial]
  - Requisitos de alimentación [Oficial]

### Capítulo 10. Calibración de la Bambu Lab H2S
_Todas las calibraciones oficiales: para qué sirven, cuándo hacerlas, ruta de menú, duración y resultado esperado._ · Nivel: Intermedio · Imágenes: 2

- **10.1 Mapa de calibraciones**
  - Tabla resumen: qué, cuándo, ruta, duración, resultado
- **10.2 Calibración inicial de la impresora**
  - Calibración del primer arranque [Oficial]
  - Settings › Calibration › Print Calibration [Oficial]
  - Duración de cada calibración [Por verificar]
- **10.3 Nivelación automática de la cama**
  - Auto Bed Leveling [Oficial]
  - High-temperature Bed Leveling: antes de ABS/ASA/PC/PA [Oficial]
  - Cuándo repetirla
- **10.4 Compensación de vibraciones**
  - Vibration Compensation [Oficial]
  - Monitoreo de tensión de correas durante la calibración [Oficial]
- **10.5 Cancelación de ruido de motores**
  - Motor Noise Cancellation [Oficial]
  - Repetir tras actualizar a 01.02.00.00 o volver a una versión anterior [Oficial]
- **10.6 Calibración dinámica de flujo**
  - Flow Dynamics (Pressure Advance) medida con el sensor eddy current [Oficial]
  - Opción Auto / On / Off al enviar la impresión [Oficial]
  - Repetir con filamento nuevo o boquilla cambiada o gastada [Oficial]
- **10.7 Calibración de flujo en Bambu Studio**
  - Flow Rate: calibración manual en Bambu Studio [Oficial]
  - Pestaña Calibration: Flow Dynamics y Flow Rate [Oficial]
  - Pruebas de Developer Mode (temperatura, retracción, VFA): aplicabilidad a H2S [Por verificar]
- **10.8 Precisión de movimiento y compensación dimensional**
  - Motion Accuracy Calibration con cámara del cabezal y Vision Encoder [Oficial] [Opcional]
  - Activa Motion Accuracy Enhancement; repetir cada 2 semanas, tras golpes, traslados o tensado de correas [Oficial]
  - Live View Camera Calibration (tras sustituir la cámara) [Oficial]
  - Nozzle Clumping Detection Calibration [Oficial]
- **10.9 Nivelación manual asistida (Bed Tramming)**
  - Procedimiento oficial excepcional, reservado a técnico autorizado [Oficial]
- **10.10 Calibraciones según la situación**
  - Después de cambiar la boquilla
  - Después de mantenimiento
  - Después de mover la impresora
  - Al cambiar de material
- **10.11 Calibraciones fallidas**
  - Cómo detectar una calibración incorrecta
  - Qué hacer si falla

### Capítulo 11. Cama caliente y placas de impresión
_Tipos de placa, colocación, limpieza, adhesión, primera capa y retiro correcto de las piezas._ · Nivel: Básico · Imágenes: 8

- **11.1 Cama caliente y superficie de impresión**
  - Diferencias y funciones
- **11.2 Tipos de placas compatibles**
  - Textured PEI (incluida) y Smooth PEI / High Temp [Oficial]
  - Cool Plate SuperTack y Engineering Plate para H2S [Opcional]
  - Cool Plate y 3D Effect Plate no figuran para la H2S en Bambu Studio [Por verificar]
  - Compatibilidad con placas de la H2D [Oficial]
- **11.3 Selección de la placa en Bambu Studio**
  - Coincidencia entre placa física y placa configurada
  - Detección del tipo de placa por cámara [Oficial]
- **11.4 Colocación correcta**
  - Alineación y asentamiento
- **11.5 Limpieza de la placa**
  - Agua tibia y detergente sin aceites; nunca acetona [Oficial]
  - Alcohol isopropílico para limpieza rápida
- **11.6 Prevención de marcas y daños**
  - Manipulación, almacenamiento y temperaturas
- **11.7 Uso de adhesivos**
  - Cuándo corresponde según material y placa
- **11.8 Temperaturas según material y placa**
  - Según perfil oficial del filamento
- **11.9 Primera capa: correcta e incorrecta**
  - Comparador visual
- **11.10 Piezas que se despegan y warping**
  - Causas y medidas
- **11.11 Retiro correcto de las impresiones**
  - Enfriamiento, flexión de la placa y espátula
- **11.12 Cuándo reemplazar una placa**
  - Criterios de desgaste

## Parte IV · Software e impresión

### Capítulo 12. Instalación y configuración de Bambu Studio
_Descarga oficial, instalación, selección de la H2S, vinculación y recorrido por la interfaz._ · Nivel: Básico · Imágenes: 3

- **12.1 Requisitos y descarga oficial**
  - Descarga desde bambulab.com/en/download/studio [Oficial]
  - Soporte de la H2S desde la versión 2.2.1; estable actual 2.9.2 (24-11-2026) [Oficial]
  - Versión instalada en la ACP [Por verificar]
- **12.2 Instalación**
  - Instalación por TI o con permisos de administrador [Sugerencia ACP]
- **12.3 Configuración inicial**
  - Región, idioma y modo de uso
- **12.4 Selección de la H2S, boquilla y placa**
  - Perfil de impresora H2S y diámetro de boquilla
- **12.5 Configuración de materiales**
  - Filamentos del sistema y personalizados
- **12.6 Vinculación con la impresora**
  - Nube o LAN según política
- **12.7 Recorrido de la interfaz**
  - Barra superior, pestañas y paneles
- **12.8 Pestaña Prepare**
  - Placa, objetos y parámetros
- **12.9 Pestaña Preview**
  - Vista por capas y estadísticas
- **12.10 Pestaña Device**
  - Estado de la impresora, cámara y AMS
- **12.11 Menú de calibración**
  - Flow Dynamics y Flow Rate [Oficial]
- **12.12 Preferencias recomendadas**
  - Configuración sugerida para la institución [Sugerencia ACP]

### Capítulo 13. Uso completo del laminador
_Desde la importación del modelo hasta el envío: parámetros, soportes, multicolor y ejemplo práctico completo._ · Nivel: Intermedio · Imágenes: 7

- **13.1 Importación de modelos**
  - STL, 3MF, OBJ, STEP y otros formatos compatibles [Por verificar]
- **13.2 Mover, rotar y escalar**
  - Herramientas de manipulación
- **13.3 Orientación correcta**
  - Resistencia, soportes, acabado y tiempo
- **13.4 Colocación automática y duplicación**
  - Arrange y copias
- **13.5 Dividir y cortar objetos**
  - Split y Cut
- **13.6 Organización de múltiples placas**
  - Varias placas en un proyecto
- **13.7 Pintado por colores y pintado de soportes**
  - Herramientas de pintura
- **13.8 Perfiles: impresora, filamento y proceso**
  - Jerarquía de perfiles
- **13.9 Calidad**
  - Altura de capa y de primera capa
  - Ancho de línea
  - Costuras
  - Ironing
  - Altura de capa variable
- **13.10 Resistencia**
  - Número de paredes
  - Capas superiores e inferiores
  - Densidad y patrón de relleno
- **13.11 Velocidad, aceleración y flujo volumétrico**
  - Límites y relación con el material
- **13.12 Temperaturas, retracción y ventilación**
  - Parámetros del perfil de filamento
- **13.13 Soportes normales y tipo árbol**
  - Configuración y retiro
- **13.14 Brim y skirt**
  - Cuándo utilizarlos
- **13.15 Multicolor con AMS**
  - Torre de purga y volumen de purga [Opcional]
- **13.16 Laminado, estimaciones y vista previa por capas**
  - Tiempo, consumo y verificación visual
- **13.17 Verificación de errores y advertencias**
  - Mensajes frecuentes del laminador
- **13.18 Guardar proyectos y enviar a imprimir**
  - Proyecto 3MF y envío
- **13.19 Ejemplo práctico completo**
  - Boquilla 0.4 mm, perfil «0.20mm Standard @BBL H2S» y filamento «Bambu PLA Basic @BBL H2S» [Oficial]
  - Confirmar el perfil en la versión instalada [Por verificar]
- **13.20 Qué modificar y qué mantener al inicio**
  - Semáforo de parámetros para usuarios nuevos [Sugerencia ACP]

### Capítulo 14. Primera impresión paso a paso
_Tutorial guiado de 20 pasos con imagen, instrucción, herramientas y advertencias en cada paso._ · Nivel: Básico · Imágenes: 15

- **14.1 Antes de empezar**
  - Requisitos, tiempo estimado y modelo de prueba recomendado
- **14.2 Tutorial interactivo**
  - Inspeccionar
  - Encender
  - Limpiar y colocar la placa
  - Cargar material
  - Abrir Bambu Studio
  - Importar el modelo
  - Seleccionar perfil
  - Orientar
  - Soportes
  - Laminar
  - Vista previa
  - Enviar
  - Confirmar opciones
  - Supervisar la primera capa
  - Monitorear
  - Esperar enfriamiento
  - Retirar la pieza
  - Inspeccionar calidad
  - Limpiar el equipo
  - Registrar la impresión
- **14.3 Registro de la impresión**
  - Formato de registro institucional [Sugerencia ACP]

### Capítulo 15. Supervisión y control de impresiones
_Cámaras, progreso, pausas, cancelación, detecciones inteligentes y criterios para detener una impresión._ · Nivel: Básico · Imágenes: 6

- **15.1 Visualización de cámaras**
  - Pantalla, Bambu Studio y Bambu Handy [Opcional]
- **15.2 Progreso, tiempo, temperaturas, velocidad y consumo**
  - Lectura de indicadores
- **15.3 Pausar, reanudar y cancelar**
  - Procedimientos y efectos
- **15.4 Modos de velocidad**
  - Silent (50 %), Standard, Sport (124 %) y Ludicrous (166 %) [Oficial]
- **15.5 Detección de spaghetti y anomalías**
  - AI Print Monitoring en Settings › Print Options; sensibilidad alta, media o baja [Oficial]
  - Detección de objetos extraños (firmware 01.03.00.00) [Oficial]
  - Detección de atascos por sondeo (opción de Bambu Studio) [Oficial]
- **15.6 Agotamiento de filamento**
  - Sensor de agotamiento y comportamiento [Oficial]
- **15.7 Recuperación ante interrupciones**
  - Power Loss Recovery; no actúa durante la primera capa [Oficial]
- **15.8 Criterios para detener una impresión**
  - Matriz de decisión [Sugerencia ACP]

## Parte V · Calidad de impresión

### Capítulo 16. Diagnóstico de defectos de impresión
_Galería visual de 25 defectos con síntomas, causas, gravedad, solución y prevención._ · Nivel: Intermedio · Imágenes: 26

- **16.1 Cómo usar la galería**
  - Filtros por categoría y gravedad
  - Ficha tipo: imagen de referencia, síntomas, causas, gravedad, verificaciones, solución, ajustes en Bambu Studio, prevención y escalamiento
- **16.2 Adhesión y primera capa**
  - Warping
  - Mala adhesión
  - Primera capa irregular
  - Elephant foot
- **16.3 Extrusión**
  - Subextrusión
  - Sobreextrusión
  - Boquilla parcialmente obstruida
  - Manchas de material
  - Acumulación de plástico alrededor del hotend
- **16.4 Superficie**
  - Stringing
  - Ghosting o ringing
  - Z-banding
  - Costuras visibles
  - Superficies rugosas
  - Agujeros en capas superiores
- **16.5 Estructura y dimensiones**
  - Desplazamiento de capas
  - Separación entre capas
  - Impresiones débiles o quebradizas
  - Dimensiones incorrectas
- **16.6 Geometría**
  - Soportes defectuosos
  - Puentes deficientes
  - Voladizos deformados
- **16.7 Fallas graves**
  - Spaghetti
- **16.8 Multicolor**
  - Colores contaminados
  - Exceso de residuos de purga

### Capítulo 17. Humedad y almacenamiento de filamentos
_Efecto del clima húmedo de Panamá, diagnóstico de filamento húmedo, secado oficial y almacenamiento._ · Nivel: Intermedio · Imágenes: 3

- **17.1 Por qué los filamentos absorben humedad**
  - Higroscopicidad por material
- **17.2 Influencia del clima de Panamá**
  - Humedad relativa alta durante todo el año [Sugerencia ACP]
- **17.3 Cómo identificar filamento húmedo**
  - Hilos excesivos, burbujas, chasquidos, superficies rugosas, extrusión irregular, pérdida de resistencia
- **17.4 Diagnóstico diferencial**
  - Humedad, temperatura incorrecta o retracción incorrecta
  - El stringing por sí solo no confirma humedad
- **17.5 Secado del filamento**
  - Secadores dedicados, horno de convección y cama caliente [Oficial]
  - Secado en AMS 2 Pro / AMS HT [Opcional]
  - Función Dry Filament de la impresora [Oficial] [Por verificar]
- **17.6 Temperaturas y tiempos por material**
  - Tabla oficial de secado de Bambu Lab [Oficial]
- **17.7 Almacenamiento**
  - Bolsas herméticas, cajas secas, gel de sílice y tamiz molecular [Oficial]
  - Regeneración del desecante [Oficial]
- **17.8 Control de humedad**
  - Higrómetros y umbrales de alerta [Sugerencia ACP]
- **17.9 Registro de apertura y secado de bobinas**
  - Formato de registro [Sugerencia ACP]

## Parte VI · Mantenimiento

### Capítulo 18. Cambio y mantenimiento de boquillas
_Tipos de hotend, selección por material, cambio sin herramientas, sincronización y calibración posterior._ · Nivel: Técnico · Imágenes: 15

- **18.1 Tipos y diámetros compatibles**
  - 0.2 / 0.4 / 0.6 / 0.8 mm, acero endurecido [Oficial]
  - Compatibilidad de hotend con la H2D [Oficial]
- **18.2 Hotend estándar y de alto flujo**
  - 40 mm³/s estándar y 65 mm³/s alto flujo [Oficial] [Opcional]
- **18.3 Selección según material**
  - Materiales abrasivos y diámetros recomendados
- **18.4 Cuándo cambiar la boquilla**
  - Desgaste, daño u obstrucción persistente
- **18.5 Identificación de una obstrucción**
  - Síntomas y detección del extrusor servo [Oficial]
  - Cold pull: cada 5 bobinas (sin fibra) o 2 (con fibra) [Oficial]
- **18.6 Procedimiento de cambio de hotend**
  - Enfriamiento y corte del filamento con la palanca [Oficial]
  - Retiro de la cubierta frontal del cabezal [Oficial]
  - Retiro del protector de silicona [Oficial]
  - Apertura de la hebilla y extracción del hotend [Oficial]
  - Instalación y cierre de la hebilla [Oficial]
  - Verificación de sujeción
- **18.7 Actualización en la impresora y en Bambu Studio**
  - Controls › Nozzle & Extruder › Nozzle type [Oficial] [Por verificar]
  - Reconocimiento del tipo de hotend por cámara [Oficial]
- **18.8 Calibración posterior e impresión de prueba**
  - Calibraciones recomendadas tras el cambio [Por verificar]
- **18.9 Limpieza de boquilla y retiro de grumos**
  - Procedimiento oficial de limpieza en caliente y de grumos [Oficial]

### Capítulo 19. Limpieza y mantenimiento preventivo
_Procedimientos de limpieza, revisión y lubricación autorizada con frecuencias oficiales e institucionales._ · Nivel: Técnico · Imágenes: 27

- **19.1 Matriz de lubricación**
  - Grasa: husillos del eje Z [Oficial]
  - Aceite: guía lineal X, varillas Y, varillas lisas Z [Oficial]
  - Sin lubricación: correas, poleas, sensores, cámaras y componentes eléctricos
- **19.2 Herramientas y productos autorizados**
  - Alcohol (etanol 75 % o IPA 70 %) y tela no tejida [Oficial]
  - Cepillo, soplador y pinzas [Oficial]
- **19.3 Limpieza exterior e interior**
  - Exterior y pantalla, marco superior, paneles y forros [Oficial]
- **19.4 Limpieza de la placa PEI**
  - Procedimiento oficial
- **19.5 Boquilla y protector de silicona**
  - Limpieza y criterios de reemplazo
- **19.6 Sistema de purga y limpiador de boquilla**
  - Residuos en el paso de los forros interiores [Oficial]
- **19.7 Ventiladores y filtros**
  - Ventilador auxiliar, escape de cámara, rejillas y cubierta del filtro [Oficial]
  - Reemplazo del filtro cada 1440 h o 60 días [Oficial]
- **19.8 Cámaras y sensores accesibles**
  - Cámaras y sensores de llama: alcohol en tela escurrida [Oficial]
- **19.9 Cortador de filamento y extrusor**
  - Revisión de cuchilla según bobinas [Oficial]
  - Limpieza del engranaje del extrusor [Oficial]
- **19.10 Tubos PTFE**
  - Revisión y reemplazo
- **19.11 Correas y poleas**
  - Inspección visual y aviso automático de tensión [Oficial]
- **19.12 Guías y husillos**
  - Ver capítulo 20
- **19.13 Mantenimiento del AMS**
  - Desecante, acopladores, PTFE y limpieza [Oficial] [Opcional]
- **19.14 Cables y conexiones visibles**
  - Inspección visual sin desconectar
- **19.15 Ficha tipo de actividad**
  - Herramientas, productos, lubricante, frecuencia oficial, frecuencia ACP, estado del equipo, pasos, precauciones, resultado

### Capítulo 20. Mantenimiento de los ejes X, Y y Z
_Funcionamiento, limpieza, lubricación autorizada, correas, síntomas de falla y verificación posterior._ · Nivel: Técnico · Imágenes: 10

- **20.1 Funcionamiento de cada eje**
  - CoreXY y eje Z de tres husillos [Oficial]
- **20.2 Identificación física**
  - Guía lineal X, varillas Y, husillos y varillas Z
- **20.3 Movimiento desde la pantalla**
  - Control de ejes y posición de servicio [Por verificar]
- **20.4 Movimiento libre de ejes**
  - XYZ Free Move (firmware 01.03.00.00 o superior) [Oficial] [Por verificar]
- **20.5 Limpieza y lubricación del eje X**
  - Guía lineal: limpieza y aceite, mensual [Oficial]
- **20.6 Limpieza y lubricación del eje Y**
  - Varillas lineales: aceite, cada 3 meses [Oficial]
- **20.7 Limpieza y lubricación del eje Z**
  - Husillos: grasa; varillas lisas: aceite; cada 3 meses [Oficial]
  - Función Lead Screws Lubrication del Toolbox [Oficial]
- **20.8 Correas**
  - Ajuste oficial de tensión y compensación de vibraciones posterior [Oficial]
- **20.9 Síntomas de falla**
  - Ruidos, vibraciones, movimiento irregular y resistencia
- **20.10 Fallas de posicionamiento y homing**
  - Desplazamiento de capas y fallas de origen
- **20.11 Inspección posterior y calibración de comprobación**
  - Verificación funcional

### Capítulo 21. Sensores y diagnóstico electrónico
_Sensores reales de la H2S, sus síntomas de falla, el sistema HMS y cuándo escalar a soporte._ · Nivel: Técnico · Imágenes: 10

- **21.1 Mapa de sensores de la H2S**
  - 23 sensores y 3 cámaras anunciados [Oficial]
- **21.2 Sensores de filamento**
  - Sensor sobre el extrusor, buffer con sensor Hall, enredos y odometría con AMS [Oficial]
- **21.3 Posicionamiento y homing**
  - Método de detección de origen [Por verificar]
- **21.4 Nivelación**
  - Sensor eddy current sobre el hotend [Oficial]
  - Método de nivelación [Por verificar]
- **21.5 Sensores de temperatura**
  - 5 sondas NTC y sensores de flujo de aire [Oficial]
- **21.6 Sensores del cabezal**
  - Extrusor servo: extrusión en vacío y obstrucción [Oficial]
  - Posición de la palanca del cortador [Oficial]
- **21.7 Cámaras de monitoreo**
  - Live View 1080p, Toolhead y BirdsEye (láser) [Oficial]
- **21.8 Sensores de seguridad**
  - Sensores Hall de puerta, tapa, paneles y top vent [Oficial]
  - Sensores de llama [Oficial]
  - Monitor de tensión de correas (BTM) [Oficial]
- **21.9 Detección de fallas de impresión**
  - Spaghetti, grumos, purga, objetos extraños, llamas y lente sucia [Oficial]
- **21.10 Sistema HMS**
  - Formato de 4 bloques (p. ej. 0C00_0300_0002_001C) y módulos [Oficial]
  - Niveles: Error, Warning, Notification [Oficial]
  - Consulta en wiki.bambulab.com/en/hms/home [Oficial]
- **21.11 Inspección visual y limpieza permitida**
  - Qué se puede limpiar y cómo
- **21.12 Cuándo escalar a soporte técnico**
  - Criterios y datos a reportar

### Capítulo 22. Firmware, perfiles y configuraciones
_Versiones, actualizaciones oficiales, perfiles personalizados, respaldos y control de cambios._ · Nivel: Técnico · Imágenes: 1

- **22.1 Identificación de la versión de firmware**
  - Settings › Firmware [Oficial]
  - Última versión publicada: 01.03.00.00 (16-11-2026) [Oficial]
  - Versión instalada en el equipo ACP [Por verificar]
- **22.2 Actualizaciones oficiales**
  - Por red desde la pantalla (OTA) o desde Bambu Studio [Oficial]
  - Sin conexión por USB: Settings › Firmware › Update Offline (20–30 min) [Oficial]
  - Requisitos previos, verificación posterior y calibraciones requeridas
- **22.3 Versiones de Bambu Studio**
  - Compatibilidad con el firmware
- **22.4 Perfiles personalizados**
  - Crear perfiles de usuario
  - File › Export › Export Preset Bundle y File › Import › Import Configs [Oficial] [Por verificar]
- **22.5 Respaldo de configuraciones y proyectos 3MF**
  - Política de respaldo [Sugerencia ACP]
- **22.6 Registro de parámetros aprobados**
  - Formato institucional [Sugerencia ACP]
- **22.7 Restauración y restablecimiento de fábrica**
  - Settings › Settings › Restore Factory Settings (irreversible) [Oficial]
- **22.8 Control de cambios institucional**
  - Quién autoriza actualizaciones [Sugerencia ACP]

## Parte VII · Diagnóstico, gestión y anexos

### Capítulo 23. Diagnóstico y resolución de fallas
_Asistente interactivo con árboles de decisión, desde lo más sencillo hasta el escalamiento a soporte._ · Nivel: Todos · Imágenes: 7

- **23.1 Cómo usar el asistente**
  - Búsqueda por síntoma, imagen o código HMS
  - Condiciones de parada obligatoria
- **23.2 Energía y pantalla**
  - La impresora no enciende
  - La pantalla no responde
- **23.3 Red y software**
  - No se conecta a la red
  - Bambu Studio no detecta la impresora
- **23.4 Filamento y AMS**
  - No carga filamento
  - No descarga filamento
  - El AMS presenta errores
  - El filamento se rompe dentro de un tubo
- **23.5 Extrusión y temperatura**
  - La boquilla no extruye
  - La boquilla no calienta
  - La cama no calienta
  - La cámara no alcanza la temperatura
- **23.6 Calibración y movimiento**
  - La impresora no calibra
  - La nivelación falla
  - El cabezal no se mueve correctamente
  - El eje Z presenta movimientos anormales
  - Se escuchan ruidos extraños
- **23.7 Ventilación y cámaras**
  - Los ventiladores no funcionan
  - La cámara no muestra imagen
- **23.8 Sistema de purga**
  - El sistema de purga se obstruye
- **23.9 Códigos HMS y paradas inesperadas**
  - Aparecen códigos HMS
  - La impresión se detiene inesperadamente
- **23.10 Escalamiento a soporte**
  - Información a recopilar y canales [Sugerencia ACP]

### Capítulo 24. Calendario de mantenimiento
_Módulo interactivo con estados de color, registro de actividades, historial y exportación._ · Nivel: Todos · Imágenes: 1

- **24.1 Cómo funciona el módulo**
  - Estados: verde al día, amarillo próximo, rojo vencido, gris pendiente de verificación
  - Oficial frente a sugerencia institucional
- **24.2 Antes de cada impresión**
  - Checklist previa
- **24.3 Después de cada impresión**
  - Checklist posterior
- **24.4 Semanal**
  - Actividades semanales
- **24.5 Mensual**
  - Actividades mensuales
- **24.6 Trimestral y por horas acumuladas**
  - Actividades por tiempo y horas de impresión
- **24.7 Por desgaste detectado**
  - Reemplazo por condición
- **24.8 Después de una reparación**
  - Verificación posterior
- **24.9 Después de transportar la impresora**
  - Seguros de transporte y recalibración
- **24.10 Historial, exportación e importación**
  - Último y próximo mantenimiento, horas, responsable, repuestos, observaciones y estado

### Capítulo 25. Herramientas, consumibles y repuestos
_Catálogo visual de herramientas, consumibles y repuestos, con su uso y criterio de reemplazo._ · Nivel: Intermedio · Imágenes: 5

- **25.1 Herramientas de mantenimiento**
  - Llaves Allen, aguja de desobstrucción, pinzas, cepillos, paños de microfibra
- **25.2 Productos de limpieza y lubricantes autorizados**
  - Aceite y grasa lubricante incluidos [Oficial]
- **25.3 Consumibles del cabezal**
  - Boquillas, hotends, protectores de silicona, cortadores
- **25.4 Tubos PTFE y limpiadores de boquilla**
  - Longitudes y repuestos
- **25.5 Placas de impresión**
  - Tipos y criterio de reemplazo
- **25.6 Filtros**
  - Filtro de carbón activado / HEPA [Oficial]
- **25.7 Correas y repuestos mecánicos**
  - Repuestos para técnicos autorizados
- **25.8 Consumibles del AMS**
  - Desecante, PTFE, acopladores [Opcional]
- **25.9 Inventario mínimo recomendado**
  - Existencias sugeridas para la institución [Sugerencia ACP]

### Capítulo 26. Buenas prácticas y anexos
_Checklists, glosario, preguntas frecuentes, tablas resumen, referencias y formatos institucionales._ · Nivel: Todos · Imágenes: 1

- **26.1 Checklist antes de imprimir**
  - Checklist interactiva
- **26.2 Checklist después de imprimir**
  - Checklist interactiva
- **26.3 Checklist de mantenimiento**
  - Versión imprimible
- **26.4 Glosario técnico**
  - Términos de impresión 3D y de la H2S
- **26.5 Preguntas frecuentes**
  - Dudas habituales de usuarios nuevos
- **26.6 Tablas resumen**
  - Materiales
  - Defectos
  - Calibraciones
  - Repuestos
- **26.7 Referencias oficiales**
  - Wiki de Bambu Lab, página de producto, Bambu Studio y soporte
- **26.8 Control de versiones y registro de cambios**
  - Versión del manual, firmware y Bambu Studio de referencia
- **26.9 Formato de reporte de fallas**
  - Formulario institucional [Sugerencia ACP]
- **26.10 Contacto con soporte técnico**
  - Flujo interno ACP → Bambu Lab [Sugerencia ACP]

## Parte VIII · Accesorios opcionales

### Capítulo 27. Módulo láser (accesorio opcional)
_Información para evaluar el módulo láser de 10 W de la H2S y, si se adquiere, instalarlo y operarlo de forma segura: es un producto láser de clase 4 que solo funciona como clase 1 con todas las protecciones de la impresora completas y activas. La ACP no ha comprado ni usado este accesorio._ · Nivel: Técnico autorizado · Imágenes: 14

- **27.1 Qué es el módulo láser y qué opciones hay para la H2S**
  - La ACP no ha comprado ni usado este accesorio; este capítulo es informativo, para evaluarlo y operarlo de forma segura si se adquiere.
  - Para convertir una H2S en la versión H2SL se compra el kit de actualización láser de 10 W (10W Laser Upgrade Kit) y se siguen estrictamente los pasos de la guía de actualización. [Oficial]
  - La instalación del kit es relativamente compleja: se recomienda leer toda la guía y ver el video instructivo antes de empezar. Tiempo estimado: 1 hora. [Oficial]
  - La documentación oficial tiene además una guía de instalación del módulo láser para la H2S, que incluye quitar los tornillos de fijación de la bomba de aire de la impresora. [Oficial]
  - El módulo láser de Bambu Lab usa luz láser azul de 455 nm ± 5 nm para grabar patrones en superficies o cortar materiales. [Oficial]
  - Producto: Bambu Lab Laser Module 10W, modelo SL001. [Oficial]
  - El documento de seguridad de la serie H2 muestra la ubicación de la etiqueta en módulos de 10 W y de 40 W. [Oficial]
  - Las páginas de la H2S revisadas solo mencionan el módulo de 10 W [Por verificar].
- **27.2 Contenido del kit de actualización láser**
  - 1: base láser (plataforma láser). [Oficial]
  - 2: placa protectora láser superior. [Oficial]
  - 3: ventana de seguridad láser frontal. [Oficial]
  - 4: lamas (6). [Oficial]
  - 5: cámara BirdsEye (sus clips y tornillos vienen incluidos aunque no aparecen en la imagen). [Oficial]
  - 6: llave Allen H2.5. [Oficial]
  - 7: tubo de extracción de humos. [Oficial]
  - 8: tubo de asistencia de aire. [Oficial]
  - 9: cable de conexión de la bomba de aire. [Oficial]
  - 10: módulo láser de 10 W (su caja trae guía de inicio rápido y un lente láser de repuesto). [Oficial]
  - 11: abrazadera del tubo. [Oficial]
  - 12: botón de parada de emergencia. [Oficial]
  - 13: cepillo de limpieza. [Oficial]
  - 14: bomba de aire. [Oficial]
  - 15: adaptador del tubo de extracción de humos. [Oficial]
  - 16: bloques de sujeción (4). [Oficial]
  - Herramienta adicional que indica la guía: llave Allen H2.0. [Oficial]
- **27.3 Partes del módulo láser**
  - Connector: conector del cable que va al cabezal. [Oficial]
  - Air Assist Tube Coupler: acople del tubo de asistencia de aire, en la parte superior. [Oficial]
  - Quick-release Lever: palanca de liberación rápida, con posiciones «Unlocked» (desbloqueada) y «Locked» (bloqueada). [Oficial]
  - Status Indicator: indicador de estado (franja vertical del frente). [Oficial]
  - Air Concentrator: concentrador de aire, en la parte inferior. [Oficial]
  - Laser Height Probe: sonda de altura láser, en el costado. [Oficial]
  - Flame Sensor: sensor de llama, en la cara inferior. [Oficial]
  - Air Assist Nozzle & Laser Lens: boquilla de asistencia de aire y lente láser, en la cara inferior. [Oficial]
  - Temperature Sensor: sensor de temperatura, en la cara inferior. [Oficial]
- **27.4 Especificaciones técnicas (documento de la serie H2)**
  - Tipo de láser: semiconductor. [Oficial]
  - Longitud de onda: 455 nm ± 5 nm (luz azul) y 850 nm ± 5 nm (infrarroja). [Oficial]
  - Potencia del láser: 10 W ± 1 W. [Oficial]
  - Tamaño del punto láser: 0,03 mm × 0,14 mm. [Oficial]
  - Temperatura de trabajo: 0 °C a 35 °C. [Oficial]
  - Velocidad máxima de grabado: 400 mm/s. [Oficial]
  - Espesor máximo de corte: 5 mm (contrachapado de tilo, basswood plywood). [Oficial]
  - Clase de seguridad láser del módulo: clase 4. [Oficial]
  - Clase de seguridad láser del conjunto: clase 1, cuando la protección de la impresora está completa y funciona correctamente. [Oficial]
  - Área de grabado: 310 mm × 270 mm. Rango de altura de procesamiento: 0 mm a 280 mm (valores de la tabla de la serie H2; ver dudas). [Oficial]
  - Posicionamiento XY: visual, precisión < 0,3 mm. Medición de altura Z: micro lidar, precisión ± 0,1 mm. [Oficial]
  - Funciones de seguridad: detección de llama, detección de temperatura, sensor de puerta, detección de instalación del módulo láser y llave de seguridad incluida. Incluye también grabación en timelapse. [Oficial]
  - Bomba de aire: integrada; 30 kPa, 30 L/min. [Oficial]
  - El kit de actualización de la H2S trae una bomba de aire externa que se coloca sobre la mesa [Por verificar].
  - Diámetro exterior del adaptador del tubo de ventilación: 100 mm. [Oficial]
  - Tipos de material admitidos: madera, caucho, lámina metálica, cuero, acrílico oscuro, piedra y otros. [Oficial]
- **27.5 Clasificación y riesgos del láser**
  - PELIGRO: un rayo láser intenso puede causar daños irreversibles en los ojos, incluso ceguera, por exposición directa o indirecta. La radiación láser de alta potencia puede quemar la piel y, en ciertas situaciones, provocar incendios o explosiones. [Oficial]
  - La luz azul y la ultravioleta son más peligrosas que la roja o la infrarroja: atraviesan la córnea y el cristalino y llegan a la retina, con posible daño a largo plazo como degeneración macular y quemaduras de retina. [Oficial]
  - El riesgo aumenta con mayor potencia, mayor concentración del haz y mayor tiempo en un mismo punto. La exposición directa, la reflexión especular y la reflexión difusa pueden causar lesiones de distinta gravedad. [Oficial]
  - Etiqueta del módulo de 10 W: «DANGER», «LASER 4» y «VISIBLE AND INVISIBLE LASER RADIATION – AVOID EYE OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION» (radiación láser visible e invisible; evite la exposición de ojos o piel a la radiación directa o dispersa). Potencia máxima de salida 10 W; longitudes de onda 455 nm ± 5 nm y 850 nm ± 5 nm. [Oficial]
  - Aviso de cumplimiento: «VISIBLE AND INVISIBLE LASER RADIATION – DO NOT STARE INTO BEAM – CLASS 4 LASER PRODUCT», clasificado según IEC 60825-1:2014, EN 60825-1:2014+A11:2021, GB 7247.1-2012, BS EN 60825-1:2014+A11:2021 y AS/NZS 60825-1:2014. [Oficial]
  - Tabla de clases del documento: clase 3B (5–500 mW) y clase 4 (> 500 mW) exigen equipo de protección láser para ojos y piel; la clase 4 incluye equipos de corte láser. [Oficial]
  - Cualquier equipo láser puede reclasificarse como clase 1 si tiene los cerramientos y salvaguardas adecuados instalados. [Oficial]
  - El procesamiento láser puede generar contaminantes del aire potencialmente nocivos. [Oficial]
  - Normas de referencia que cita el fabricante: EN 60825-1:2014 + A11:2021 (Europa), IEC 60825-1:2014 (internacional), ANSI Z136.1-2022 (EE. UU.) y GB 7247.1-2012 (China). [Oficial]
- **27.6 Capacitación, protección ocular y prácticas de trabajo seguro**
  - Todo el personal que trabaje con láser debe recibir capacitación en seguridad láser (sistema de clasificación y procedimientos), en especial antes de trabajar con láseres de clase 3B o 4. [Oficial]
  - El producto debe usarlo personal con la capacitación, los conocimientos y la experiencia necesarios. No opere el módulo láser sin la orientación adecuada. [Oficial]
  - Marque las áreas controladas de láser con señales de advertencia que indiquen la clase del láser y sus peligros. [Oficial]
  - Gafas de protección: elíjalas según la longitud de onda del láser y su valor OD; revise el lente (manchas, picaduras, rayas, recubrimiento dañado) y la montura (rota, agrietada, correa floja); compruebe el ajuste a la cara y guárdelas según las indicaciones del fabricante. [Oficial]
  - No mire intencionalmente la luz láser. No luche contra el reflejo de parpadeo o de apartar la vista. [Oficial]
  - Nunca dirija el haz hacia personas. Use el láser solo en el área destinada y nunca permita que el haz salga de ella. [Oficial]
  - Retire del área del haz los objetos reflectantes innecesarios, como relojes, joyas o herramientas. [Oficial]
  - No mire el punto láser ni la luz reflejada a través de la puerta frontal, de las ventanas de seguridad láser ni de otras aberturas durante periodos prolongados. Si siente molestias, deje de mirar, cierre los ojos o mire a lo lejos; si los síntomas persisten, busque atención médica de inmediato. [Oficial]
  - Se recomienda vigilar el trabajo con la función de vista en vivo (live view) en lugar de mirarlo directamente. [Oficial]
  - Si alguna placa protectora está abierta y el módulo está encendido, evite mirar directamente el punto de emisión del láser. [Oficial]
  - Use el láser estrictamente según las instrucciones del fabricante. [Oficial]
- **27.7 Protecciones de la máquina: interbloqueos, ventanas, llave de seguridad y parada de emergencia**
  - El módulo láser trabaja dentro de una carcasa cerrada con interbloqueos de seguridad que impiden el contacto directo con el láser. El módulo deja de funcionar si se abre la puerta frontal, la cubierta de vidrio superior o la ventana de seguridad. [Oficial]
  - La puerta frontal, las ventanas laterales y la cubierta superior deben ser ventanas de seguridad láser y permanecer cerradas durante el trabajo láser. [Oficial]
  - La placa protectora láser superior filtra el láser. [Oficial]
  - Protección contra apertura de puerta: el láser se apaga de inmediato si la puerta se abre por accidente. [Oficial]
  - Protección contra caída y de comunicación: el módulo apaga el láser si se cae o si se pierde la comunicación. [Oficial]
  - Triple detección de llama (sensor de llama, visión y temperatura): al detectar fuego, un zumbador avisa al usuario. [Oficial]
  - Inspección de la plataforma: no se permite procesar si se coloca un soporte no compatible. [Oficial]
  - Algunos materiales oficiales se identifican por código QR y el trabajo se bloquea si el material no corresponde o si se olvidó quitar la película del acrílico. [Oficial]
  - Después de enviar un trabajo hay que pulsar el botón físico de la impresora; así se asegura que el usuario esté frente a la máquina. [Oficial]
  - Botón de parada de emergencia: «Press to cut off power» (presione para cortar la alimentación) y «Rotate to restore power» (gire para restablecerla). Debe estar instalado correctamente y en funcionamiento. [Oficial]
  - La parte trasera de la impresora y el botón de parada traen llaves de seguridad instaladas; guarde en un lugar seguro la llave que retire de la impresora. [Oficial]
  - No use el módulo láser si no está instalado correctamente y con todos los mecanismos de bloqueo y detección de seguridad activos. No cambie ninguna pieza relacionada con la seguridad. [Oficial]
  - Nunca opere el equipo con alguna pieza retirada o faltante. No desarme ni altere la estructura, las piezas ni el modo de funcionamiento salvo indicación del soporte de Bambu Lab. [Oficial]
  - Norma de la ACP: nunca desactive, puentee ni retire los interbloqueos, los sensores, la ventana de seguridad láser, la placa protectora superior, la llave de seguridad ni el botón de parada de emergencia. [Sugerencia ACP]
  - Cuando no se use, guarde el módulo láser de forma que se impida su uso no autorizado. [Oficial]
- **27.8 Ventilación y extracción de humos**
  - PELIGRO: el corte láser genera humo que afecta la calidad del aire. Todo el aire extraído debe filtrarse con un purificador de humos (se vende por separado) o descargarse al exterior, donde pueda disiparse con seguridad. [Oficial]
  - Antes de descargar al exterior, confirme que cumple las leyes y normas locales y que no afecta el entorno. [Oficial]
  - El sistema incluye un adaptador que se fija sobre el ventilador de extracción trasero y un conducto de 100 mm de diámetro y 2 m de largo, sujeto con abrazadera. [Oficial]
  - Asegúrese de que el sistema de extracción (adaptador, tubo y demás piezas) esté bien instalado y sujeto, y trabaje en un ambiente bien ventilado. [Oficial]
  - Si hay una fuga importante de humo u olores inusuales, detenga de inmediato el trabajo láser, revise el sistema de ventilación y corríjalo. [Oficial]
  - Si aparecen síntomas respiratorios, deje de usar el equipo y busque atención médica de inmediato. [Oficial]
  - En el purificador opcional, la velocidad del ventilador se ajusta con la perilla; el cartucho filtrante debe reemplazarse con regularidad. [Oficial]
  - La acumulación de humo dentro de la máquina reduce la eficiencia y el rendimiento y puede causar daños. [Oficial]
- **27.9 Prevención de incendios**
  - PELIGRO: el trabajo láser tiene riesgo de incendio. Siempre debe haber una persona supervisando el módulo láser mientras trabaja; no se aleje ni deje la impresora sin atención. [Oficial]
  - Los materiales orgánicos, como el tilo (basswood) y el acrílico, tienen alta probabilidad de producir llama abierta. Vigile de cerca el interior y, si aparecen llamas, use de inmediato un extintor de CO2 u otro medio adecuado. [Oficial]
  - Tenga cerca de la máquina un extintor de CO2 u otro equipo de extinción adecuado, inspeccionado y mantenido con regularidad. Conozca los protocolos contra incendios. [Oficial]
  - Mantenga lejos del equipo las sustancias inflamables, explosivas o volátiles, como papel, alcohol y gasolina. [Oficial]
  - Antes de imprimir o procesar, retire la película protectora del láser y compruebe que no haya objetos extraños ni restos de impresión dentro de la cámara. [Oficial]
  - Al terminar cada trabajo, retire todos los restos de la plataforma láser. Limpie con regularidad el equipo y el área de trabajo. [Oficial]
  - Mantenga el sistema de extracción funcionando durante el trabajo para disipar el humo. [Oficial]
- **27.10 Procedimiento de emergencia y responsable de seguridad láser (LSO)**
  - Prepare de antemano un plan para accidentes con láser, con primeros auxilios y contactos de emergencia. [Oficial]
  - Ante una emergencia: detenga la máquina (parada de emergencia, apagado, desconexión), busque atención médica si hace falta y avise al área de protección radiológica para revisar el incidente. [Oficial]
  - Durante todo el trabajo láser debe haber alguien presente, listo para pulsar el botón de parada de emergencia y cortar la alimentación de inmediato ante una emergencia o una situación inesperada. [Oficial]
  - El LSO (Laser Safety Officer) es la persona responsable de gestionar el riesgo y con autoridad para asegurar el cumplimiento de las normas. Debe poder evaluar los sistemas y validar los conocimientos y habilidades del personal. [Oficial]
  - El LSO puede ser un gestor de riesgos, un oficial de salud y seguridad ocupacional u otra persona calificada. Es el contacto y portavoz del programa láser ante auditorías, inspecciones o situaciones médico-legales. [Oficial]
  - Debe haber un solo LSO; cuando no esté presente durante el uso del láser, debe designarse un LSO adjunto (DLSO) con igual autoridad, responsabilidad y conocimientos. [Oficial]
- **27.11 Condiciones del lugar y del personal**
  - Desconecte el producto de la alimentación antes de cualquier instalación o mantenimiento. La instalación y el mantenimiento deben hacerlos personas capacitadas, según las instrucciones del fabricante y las normas de seguridad locales. [Oficial]
  - El producto debe estar bien ensamblado con una impresora de la serie H2 de Bambu Lab para poder usarse. [Oficial]
  - Uso solo en interiores, en ambiente seco; humedad recomendada menor de 85 %. [Oficial]
  - Temperatura de funcionamiento recomendada del producto: 10 °C a 30 °C. El módulo láser debe operarse entre 0 °C y 35 °C y almacenarse entre −10 °C y 40 °C [Por verificar]. [Oficial]
  - Coloque el equipo sobre un banco de trabajo limpio, estable y nivelado, en un lugar bien ventilado. Mantenga el área ordenada y las mesas o estantes que lo soportan firmes. [Oficial]
  - Revise el equipo antes de usarlo; si detecta daños, deje de usarlo de inmediato. [Oficial]
  - No toque el producto con partes del cuerpo mojadas ni lo opere descalzo. No meta las manos dentro mientras funciona. [Oficial]
  - No abra ningún panel de acceso (puerta frontal, cubierta superior, cubiertas laterales) mientras el láser trabaja. [Oficial]
  - No se permite su uso por niños; no se recomienda que lo operen menores de edad. Mantenga el área libre de curiosos, niños y mascotas mientras el láser trabaja. [Oficial]
- **27.12 Instalación (resumen)**
  - Antes de usarlo, descargue el software Bambu Suite y actualice el firmware de la impresora a la última versión. [Oficial]
  - Lea la guía de inicio rápido, el descargo de responsabilidad y la información de seguridad antes del primer uso. [Oficial]
  - Kit de actualización (H2S → H2SL), en orden: desempaque; cambio de la puerta de vidrio frontal por la ventana de seguridad láser; cámara BirdsEye; bomba de aire y tubos; adaptador y tubo de extracción de humos; botón de parada de emergencia; módulo láser; configuración de la cámara BirdsEye; plataforma láser; placa protectora superior; configuración del módulo láser (ver las guías correspondientes del manual). [Oficial]
  - Instalación del módulo láser en la H2S: retirar la placa y apagar; botón de parada de emergencia; conducto de escape (al exterior o al purificador); quitar los tornillos de fijación de la bomba de aire; montar el módulo, su cable y su tubo de aire; encender; calibrar la cámara superior; montar el panel de panal; inicialización del módulo (ver las guías correspondientes del manual). [Oficial]
  - Guarde los tornillos de fijación de la bomba de aire: si transporta la impresora, reinstálelos y use el embalaje original. [Oficial]
  - Confirme que la plataforma láser esté bien colocada, el módulo bien montado y todas las conexiones del módulo y del tubo de asistencia de aire firmes. [Oficial]
- **27.13 Calibraciones del módulo láser**
  - Antes de procesar, busque los avisos de calibración en la página «Assistant»: suelen ser «Laser Module Begin Setup», «Laser Module Mount Calibration» y «BirdsEye Camera Begin Setup». [Oficial]
  - Sin estas calibraciones la máquina no puede usar las funciones láser ni de corte; sirven para medir la posición del foco y poner la máquina en modo de posición absoluta. [Oficial]
  - Laser Module Begin Setup: se hace una sola vez al usar el módulo por primera vez, y de nuevo si se cambia por otro módulo. Calibra la posición y la distancia focal del láser (XYZ) y requiere la plataforma láser y la tarjeta de calibración sobre la cama. [Oficial]
  - Laser Module Mount Calibration: se repite cada vez que la máquina o los motores se vuelven a encender, o si los motores pierden pasos. Aparece sola en «Assistant». Lleva el módulo a su origen y determina su posición respecto a la cama; requiere la plataforma láser colocada. [Oficial]
  - El posicionamiento del foco se pierde si la impresora se apaga, si se hace el origen de los ejes X/Y/Z, si se ejecutan otras calibraciones o si hay pérdida de pasos; entonces hay que recalibrar. [Oficial]
  - BirdsEye Camera Begin Setup: calibra la cámara BirdsEye para mejorar la corrección de las fotos. Usa los cuatro marcadores de la cama, que deben quedar a la vista; no ponga nada sobre la cama. [Oficial]
  - La cámara viene calibrada de fábrica, pero el transporte o el uso prolongado pueden desajustarla. Si la precisión no es satisfactoria, recalíbrela desde «Settings › Toolbox». [Oficial]
- **27.14 Flujo de trabajo de un grabado o corte**
  - Vincule la impresora con Bambu Handy escaneando el código QR, abra Bambu Suite en la PC e inicie sesión. [Oficial]
  - En el lienzo de Bambu Suite, importe la imagen que quiere procesar y elija el tipo de proceso. [Oficial]
  - Coloque la plataforma láser y el material sobre la cama. Haga clic en «Prepare» y elija el material en «Material Batch», a la derecha. [Oficial]
  - Haga clic en «Capture image»: en unos segundos obtiene la imagen de fondo del área de trabajo. Ajuste el diseño a la posición deseada y, cuando esté correcto, haga clic en «Make» para enviar el trabajo. [Oficial]
  - Si eligió el material antes de «Capture image», la cámara mide su espesor al tomar la imagen. Puede volver a medirlo con «Measure» en «Material Batch › Thickness». [Oficial]
  - Antes de la medición de altura, no deje en la cámara objetos ajenos al trabajo: el punto de medición se elige automáticamente según el contorno del objeto. [Oficial]
  - Configure parámetros correctos en el software; no grabe ni corte materiales desconocidos o que puedan liberar gases nocivos. [Oficial]
  - Asegúrese de que la cubierta y la puerta frontal estén cerradas. Después de enviar el trabajo, pulse «Start» en la pantalla o mantenga pulsado el botón físico de la parte superior de la impresora (alrededor de 1 segundo) para iniciar. [Oficial]
  - PELIGRO: el trabajo láser puede causar incendios. No se aleje ni deje la impresora sin atención mientras procesa. [Oficial]
- **27.15 Materiales procesables y no procesables**
  - La lista oficial es solo de referencia y aplica a la serie H2 (láser y corte). La documentación oficial aclara que un material que no está en la lista no es necesariamente imposible de procesar. [Oficial]
  - Sin embargo, el documento de seguridad pide no grabar ni cortar materiales desconocidos o que puedan liberar gases nocivos, como el PVC. [Oficial]
  - Evite procesar materiales muy reflectantes: las superficies tipo espejo pueden reflejar el láser y causar daños al equipo o lesiones. [Oficial]
  - Los materiales azules o casi azules, muy transparentes o muy reflectantes no absorben la luz azul del láser. El cobre, el oro, otros metales que no la absorben y los materiales espejo no se pueden procesar. [Oficial]
  - La humedad en la superficie o un alto contenido de humedad reducen el rendimiento del grabado. Limpie o seque el material, sin secarlo en exceso porque puede combarse o deformarse. [Oficial]
  - La tabla también tiene una columna «Basic Cut (Fine Point Blade)» del módulo de corte con cuchilla; aquí solo se copian las columnas de grabado y corte láser.
  - Para materiales combados, resbaladizos, altos e inestables o livianos, use bloques de sujeción; se recomiendan en general para tableros de madera dura y placas metálicas. [Oficial]
  - Espesor máximo de corte: 5 mm en contrachapado de tilo. [Oficial]
- **27.16 Limpieza y mantenimiento**
  - Después de cada trabajo, limpie los restos y el polvo del área de trabajo para reducir el riesgo de incendio y la exposición a partículas nocivas. [Oficial]
  - Al terminar cada trabajo, retire todos los restos de la plataforma láser. [Oficial]
  - El humo se acumula dentro de la máquina y reduce su eficiencia y rendimiento, y puede dañarla. Haga mantenimiento periódico según los avisos de mantenimiento del equipo. [Oficial]
  - Si el láser no marca, revise que la boquilla y el lente láser estén bien montados, sin objetos extraños que los tapen, y que el lente de la ventana no esté sucio; si lo está, límpielo. [Oficial]
  - El kit incluye un cepillo de limpieza y la caja del módulo trae un lente láser de repuesto. [Oficial]
  - La documentación oficial remite a guías de mantenimiento periódico del módulo láser que no forman parte de esta revisión; no se indican aquí frecuencias ni procedimientos de limpieza del lente [Por verificar].
- **27.17 Preguntas frecuentes y solución de problemas**
  - Diferencia entre calibraciones: «Begin Setup» ubica el foco en X, Y y Z con material de prueba (primera vez); «Mount Calibration» ubica X e Y y usa la Z guardada, sin material de prueba (cada vez que hace falta reubicar el foco). [Oficial]
  - Si la posición de trabajo del láser es incorrecta, la cámara BirdsEye pudo moverse por vibraciones: con el módulo láser conectado, haga «Toolbox › BirdsEye Camera Calibration». [Oficial]
  - No se recomienda procesar directamente sobre la base sin soporte (lamas o rejilla): solo permite grabado superficial, no corte; el módulo puede chocar con la plataforma cerca del borde; y la altura medida resulta unos 15 mm más baja, incluso negativa. [Oficial]
  - Si la calibración inicial tiene mucha vibración y ruido, confirme que quitó el tornillo de fijación de la bomba de aire (llave H2.0, marcado en rojo). Si ya lo quitó y el ruido sigue, grabe un video y contacte al soporte técnico. [Oficial]
  - Si el láser no emite o no deja marca: revise si la luz está bloqueada o el lente sucio; si la energía es insuficiente (pruebe velocidad y potencia, por ejemplo con una matriz potencia-velocidad); si el material está húmedo, es azul, transparente, reflectante o metálico no compatible; si la posición o el espesor medido son incorrectos (vuelva a calibrar la altura o ingrese el espesor a mano). Si todo está bien, el módulo puede estar dañado: contacte al servicio al cliente. [Oficial]
  - Si el corte no atraviesa el material y el grabado es normal, la bomba de aire puede no estar bien conectada o la boquilla de asistencia de aire no está soplando aire. [Oficial]
  - Si la pantalla indica tipo de plataforma incorrecto con la plataforma correcta puesta, tome una foto para refrescar el tipo de plataforma, o ignore el error e inicie: la máquina lo verifica al iniciar. [Oficial]
  - Piezas pequeñas: si el sistema indica por error que no hay material, confirme que sí está y pulse «Ignore». Elija el material e ingrese el espesor correcto antes de tomar la foto. [Oficial]
  - Para piezas pequeñas y livianas que el aire puede mover, use la rejilla en lugar de las lamas y, si hace falta, un bloque de peso colocado en horizontal (no vertical, para que no choque con la herramienta) y sin cubrir la pieza. [Oficial]
