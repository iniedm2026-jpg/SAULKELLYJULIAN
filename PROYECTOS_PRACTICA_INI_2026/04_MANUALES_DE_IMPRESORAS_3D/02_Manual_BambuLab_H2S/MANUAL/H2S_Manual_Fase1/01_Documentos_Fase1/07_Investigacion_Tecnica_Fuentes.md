# Investigación técnica y fuentes — Bambu Lab H2S

**Manual interactivo de uso, operación y mantenimiento · División de Ingeniería · Fase 1**
Fecha de consulta de las fuentes: 2026-12-02

## Criterios

- Solo se usaron fuentes oficiales de Bambu Lab: página del producto, especificaciones técnicas, wiki oficial y repositorio oficial de Bambu Studio en GitHub.
- No se tomaron datos de la H2D, H2C, X1, P1S, A1 u otros equipos, salvo cuando la wiki oficial declara que la página aplica a la serie H2 completa. En esos casos el dato se marca como «por verificar» en la H2S.
- Cuando dos fuentes oficiales se contradicen, se registra la discrepancia y el dato pasa a la lista **06_Datos_Tecnicos_Por_Verificar** (identificador V##).
- Las rutas de menú corresponden al firmware **01.03.00.00** y a **Bambu Studio 2.9.2**, vigentes a la fecha de consulta. Deben confirmarse con las versiones instaladas en la ACP (V04, V22, V32).
- Este documento resume la investigación. El texto técnico definitivo se redactará en la Fase 2 a partir de las fotografías del equipo real.

## 1. Fuentes consultadas

| Fuente | Dirección | Uso |
|---|---|---|
| Especificaciones técnicas H2S | https://bambulab.com/en/h2s/tech-specs | Especificaciones, materiales, alimentación, red, almacenamiento |
| Introducción a la H2S (wiki) | https://wiki.bambulab.com/en/h2s/manual/h2s-intro | Componentes, sensores, cabezal, movimiento |
| Operación de la pantalla (wiki) | https://wiki.bambulab.com/en/h2s/manual/screen-operation | Menús de la pantalla táctil, calibraciones, ajustes |
| Historial de firmware H2S (wiki) | https://wiki.bambulab.com/en/h2s/manual/h2s-firmware-release-history | Versiones y funciones por versión |
| Mantenimiento periódico H2S (wiki) | https://wiki.bambulab.com/en/h2s/maintenance/period-maintenance | Frecuencias, lubricación, limpieza, consumibles |
| Preguntas frecuentes H2S (wiki) | https://wiki.bambulab.com/en/h2/manual/h2s-faq | Compatibilidades y limitaciones |
| Motion Accuracy (wiki) | https://wiki.bambulab.com/en/h2/manual/motion-accuracy | Vision Encoder y calibración de precisión de movimiento |
| Secado de filamentos (wiki) | https://wiki.bambulab.com/en/filament-acc/filament/dry-filament | Tabla oficial de temperaturas y tiempos de secado |
| Códigos HMS (wiki) | https://wiki.bambulab.com/en/hms/home | Formato y consulta de códigos de error |
| Bambu Studio (GitHub) | https://github.com/bambulab/BambuStudio/releases | Versiones del laminador y soporte de la H2S |

## 2. Especificaciones verificadas

| Dato | Valor oficial | Observación |
|---|---|---|
| Volumen de impresión | 340 × 320 × 340 mm | |
| Boquilla | Hasta 350 °C; hotend all-metal; boquilla de acero endurecido | Una sola boquilla |
| Diámetros de boquilla | 0.2 / 0.4 / 0.6 / 0.8 mm | Incluida: 0.4 mm (V10) |
| Cama caliente | Hasta 120 °C | |
| Cámara | Calentamiento activo hasta 65 °C | |
| Velocidad y aceleración máximas | 1000 mm/s · 20 000 mm/s² | Valores máximos, no de uso habitual |
| Flujo volumétrico | 40 mm³/s (estándar) · 65 mm³/s con hotend de alto flujo | Hotend de alto flujo: opcional |
| Filamento | 1.75 mm | |
| Materiales | PLA, PETG, TPU, PVA, BVOH, ABS, ASA, PC, PA, PET, PPS y variantes con fibra de carbono o vidrio | Compatibilidad con el AMS: ver V55 |
| Dimensiones y peso | 492 × 514 × 626 mm · 30 kg | |
| Alimentación | 100–120 VAC / 200–240 VAC | Potencia: **discrepancia** (ver sección 13) |
| Pantalla | Táctil de 5", 720 × 1280 | |
| Conectividad | Wi-Fi 2.4 / 5 GHz | Ethernet no figura en las especificaciones (V14) |
| Almacenamiento | 8 GB eMMC + USB-A 2.0 (FAT32 / exFAT, sin hub, ≥ 10 MB/s) | Sin ranura microSD |
| Entorno de operación | 10–30 °C, humedad relativa < 85 % | Separación mínima de 10 cm de la pared |

## 3. Variantes y accesorios

- Variantes: **H2S**, **H2S AMS Combo** y **H2S Laser Full Combo** (módulo láser de 10 W). La variante adquirida debe confirmarse (V01).
- AMS compatibles: AMS 2 Pro (hasta 4) y AMS HT (hasta 8), hasta 24 colores. **AMS Lite no es compatible.** El AMS de primera generación funciona sin la función de secado. Con 2 o más AMS se usa el adaptador PTFE 4 en 1.
- Módulo láser de 10 W y módulo de corte: compatibles. Láser de 40 W: **no** compatible.
- Opcionales: Vision Encoder, botón de parada de emergencia (opcional para imprimir, obligatorio para el láser), hotend de alto flujo.
- Accesorios incluidos en la caja: llaves Allen H1.5 y H2.0, aguja de desatasco, aceite y grasa lubricante, boquilla de repuesto de 0.4 mm, protector de silicona, cortador del cabezal, componente de limpieza de boquilla, rascador, tubo PTFE, desecante y cubierta de privacidad de la cámara. Se confirmará con la foto de las herramientas (carpeta 04).

## 4. Cabezal, hotend y extrusión

- Extrusor **DynaSense** con motor servo PMSM; detecta extrusión vacía y obstrucciones.
- Hotend de cambio rápido con cierre sin herramientas.
- Palanca del cortador y tope plegable del cortador de filamento (lado derecho).
- Ventiladores: de pieza (5015), de refrigeración del hotend, auxiliar, de escape de la cámara, de circulación de calor de la cámara y de la placa MC.
- Limpiador de boquilla, rampa de purga, componente de expulsión de filamento, lámina limpiadora y protector de silicona. Los residuos salen por una abertura rectangular posterior hacia un recipiente del usuario.
- Tubos PTFE: AMS → buffer 900 mm; portabobinas → buffer 340 mm; buffer → extrusor 590 mm.
- **Procedimiento oficial de cambio de hotend (resumen):** esperar a que se enfríe, cortar el filamento, retirar la cubierta frontal (presionar hacia abajo y tirar), bajar el protector de silicona, abrir el cierre y extraer el hotend sujetándolo por el disipador. Para instalar: cierre totalmente abierto, cerrar primero la placa metálica izquierda y después apretar el anillo derecho, colocar el protector de abajo hacia arriba y reponer la cubierta. Después, indicar el tipo de boquilla en *Controls › Nozzle & Extruder › Nozzle type*. La cámara Live View reconoce el tipo de hotend. Las calibraciones posteriores al cambio están por confirmar (V54).

## 5. Sistema de movimiento

- Cinemática CoreXY.
- Eje X: guía lineal. Eje Y: varillas lineales.
- Eje Z: 3 husillos y 3 varillas lisas, accionados por un único motor con correa.
- Tensión de correas: monitorizada durante la calibración (aviso HMS). Existe un procedimiento manual oficial: apagar, aflojar 4 tornillos, mover el cabezal, apretar y ejecutar después la compensación de vibraciones. Sin frecuencia publicada.
- Firmware 01.03.00.00: función **XYZ Free Move** (V26).
- Existe un procedimiento oficial de nivelación manual de la cama (*bed tramming*) con un G-code específico. No se incluirán ajustes de Z-offset ni tornillos de nivelación fuera de ese procedimiento.

## 6. Sensores, cámaras y seguridad

- Sensores documentados: puerta, fin de filamento, enredo, odometría (AMS), recuperación ante corte eléctrico, sensor de filamento sobre el extrusor, sensor Hall del buffer, servo del extrusor (extrusión vacía u obstrucción), 5 termistores NTC, sensores de llama, sensores Hall (puerta, tapa superior, paneles laterales, ventila superior, parada de emergencia), bobina de corrientes de Foucault sobre el hotend (medición de *pressure advance*) y monitor de tensión de correas.
- El sensor de *homing* y nivelación no está descrito explícitamente en la documentación consultada.
- Cámaras: Live View 1080p (esquina), cámara del cabezal 1600 × 1200; la cámara BirdsEye solo viene con el kit láser (V18).
- Llave de seguridad en la parte posterior: sin ella la impresora no enciende.
- Botón de parada de emergencia (opcional) en el lado derecho (V07).
- El manual **no** recomendará desactivar ni puentear sensores o mecanismos de seguridad.

## 7. Gestión del aire y filtrado

- Filtro G3 + HEPA H12 + carbón activado, en el lado interior derecho. Reemplazo cada **1440 h de impresión o 60 días**.
- Calentador PTC de cámara, ventila superior y compuerta de cambio de filtrado (*Filter Switch Flap*).

## 8. Placas de impresión

- Incluida: PEI texturizada (dorada).
- Compatibles: PEI lisa / alta temperatura; Engineering y SuperTack (opcionales). Las placas de la H2D son compatibles.
- Bambu Studio no ofrece Cool Plate ni 3D Effect Plate para la H2S (V34).

## 9. Instalación y transporte

- Seguros de transporte: 4 tornillos de la cama, bridas cerca del cabezal, espumas y cintas. La espuma bajo la cama se retira después de la primera calibración.
- Interruptor de encendido: abajo a la izquierda en la parte posterior, según una página de ejemplo de la H2D. Debe confirmarse en la H2S (V12).

## 10. Pantalla táctil y menús (firmware 01.03.00.00)

- **Homepage**: archivos, temperaturas, filamento, red y HMS.
- **Controls**: Air Management; Speed (Silent 50 %, Standard, Sport 124 %, Ludicrous 166 %); Motion; Nozzle & Extruder; Chamber Temp; Heatbed Temp; LED.
- **Filament**: Device; Spool (Edit / Load / Re-Read); Dry and Humidity; External spool; Tools (Auto Refill); Guide.
- **Settings**: Account, Wi-Fi, USB Storage, Firmware, Calibration, Toolbox, *Settings › Print Options* (AI Print Monitoring, Build Plate Detection, Auto-Recovery from Step Loss, Open Door Detection, Store Sent Files on External Storage, Motion Accuracy Enhancement), AMS Settings, Video, Auto-Sleep, Sound, Status Indicator, Low Power Mode, Chamber Light, Language, Device and Serial Number, LAN Only, Export Log y Restore Factory Settings.
- **Toolbox**: Dry Filament, Laser Module Cleaning, Nozzle Cold Pull Maintenance, Lead Screws Lubrication, limpieza de ejes XYZ.

## 11. Calibraciones

Ruta: *Settings › Calibration › Print Calibration*.

| Calibración | Nota |
|---|---|
| Motor Noise Cancellation | |
| Vibration Compensation | También después de ajustar las correas |
| Auto Bed Leveling | También como opción al enviar la impresión |
| High-temperature Bed Leveling | Para ABS, ASA, PC, PA |
| Live View Camera Calibration | |
| Motion Accuracy Calibration | Solo con Vision Encoder; repetir cada 2 semanas |
| Nozzle Clumping Detection Calibration | |
| Flow Dynamics | Mediante el sensor de corrientes de Foucault; Auto / On / Off al enviar |
| Flow Rate | Manual, desde la pestaña Calibración de Bambu Studio |

La mención a «nozzle offset calibration» parece copiada de la H2D (equipo de dos boquillas) y debe verificarse (V24). Duraciones: se cronometrarán durante la sesión de fotografías (V25).

## 12. Firmware

- Versión vigente: **01.03.00.00** (16-11-2026). Historial: 01.02.00.00 (31-03-2026), 01.01.02.00, 01.01.00.00 (26-08-2025).
- Actualización por OTA, desde Bambu Studio o sin conexión por USB (*Settings › Firmware › Update Offline*, 20–30 min).
- 01.02.00.00: impresión LAN sin memoria USB, secado remoto y secado durante la impresión.
- El *timelapse* requiere memoria USB.
- Power Loss Recovery no actúa durante la primera capa.

## 13. Bambu Studio

- Versión vigente: **2.9.2** (24-11-2026). La H2S está soportada desde la 2.2.1.
- Perfil de referencia del manual: **«0.20mm Standard @BBL H2S»** con **«Bambu PLA Basic @BBL H2S»** y boquilla de 0.4 mm (V33).
- Exportar perfiles: *File › Export › Export Preset Bundle*. Importar: *File › Import › Import Configs* (V36).

## 14. Red y modo LAN Only

- *Settings › Settings › LAN Only*, con código de acceso (Access Code). Para otra VLAN se usan la IP y el código de acceso.
- Existe un modo desarrollador. El manual no lo recomendará sin autorización del área de tecnología.
- El manual no recomendará abrir puertos, desactivar protecciones ni modificar redes institucionales. El modo de conexión autorizado debe definirse con el área de tecnología (V38–V42).

## 15. Códigos HMS

- Formato de 4 bloques, por ejemplo `0C00_0300_0002_001C`.
- Módulo (primeros dos dígitos): 03 MC, 05 AP, 07 AMS, 08 cabezal (TH), 0C XCAM (cámaras), 18 AMS HT.
- Nivel (tercer bloque): 0001 Error (detiene la impresión), 0002 Warning, 0003 Notification.
- Consulta oficial: wiki.bambulab.com/en/hms/home o código QR en la pantalla. El prototipo interpreta solo el formato y el nivel; no inventa significados de códigos.

## 16. Mantenimiento periódico (wiki oficial)

| Actividad | Frecuencia oficial |
|---|---|
| Guía lineal del eje X: limpiar y aceitar | Mensual |
| Varillas del eje Y: aceitar | Cada 3 meses |
| Husillos Z: grasa · varillas Z: aceite | Cada 3 meses |
| Exterior, pantalla, cama, cabezal, cámaras, marco superior, sensores de llama, paneles y forros | Cada 3 meses |
| Ventilador auxiliar, cubierta del filtro, rejilla y ventilador de escape | Cada 3 meses |
| Filtro de carbón activado | 1440 h o 60 días |
| Engranaje del extrusor | **Discrepancia**: semanal / cada 3 meses (V51) |
| Cuchilla del cortador | Revisar cada 3–5 bobinas (1–2 con abrasivos); reemplazar a las 10–15 bobinas (V52) |
| Limpiador de boquilla y protector de silicona | Reemplazar si están dañados |
| Cold pull | Cada 5 bobinas (2 con fibra de carbono) |
| Desecante del AMS 2 Pro | Cada 4–6 semanas |

Limpieza: etanol al 75 % o alcohol isopropílico al 70 % sobre un paño no tejido bien escurrido, o cepillo. La cubierta del filtro y la rejilla son lavables. Se usan solo el aceite y la grasa incluidos. No se lubrican correas, poleas, sensores ni componentes eléctricos.

## 17. Secado de filamentos

Se usa la tabla oficial «Dry Filament» (AMS 2 Pro hasta 65 °C, AMS HT hasta 85 °C, horno y cama caliente), ya cargada en el selector de materiales del prototipo. Las temperaturas de impresión no se fijan como valores universales: provienen del perfil oficial de cada filamento.

## 18. Discrepancias y vacíos de información

| ID | Tema | Detalle |
|---|---|---|
| V15 | Potencia máxima | Las fuentes oficiales indican 2050 W a 220 V / 1170 W a 110 V en un lugar y 1800 W / 1250 W en otro. Se confirmará con la placa de características. |
| V17 | Sensores de llama | La página de mantenimiento menciona 4 en el marco; la página del producto menciona 5. |
| V51 | Engranaje del extrusor | La sección de consumibles indica limpieza semanal; la tabla de mantenimiento, cada 3 meses. |
| V52 | Cuchilla del cortador | Criterios de revisión y reemplazo distintos según la página. |
| V53 | Impresión LAN sin USB | La FAQ dice que hace falta USB; el historial de firmware indica que desde 01.02.00.00 no es necesario. |
| V54 | Calibraciones tras cambiar el hotend | No hay una lista oficial explícita para la H2S. |
| V55 | TPU y filamentos con fibra en el AMS | Depende del modelo de AMS instalado. |
| V24 | «Nozzle offset calibration» | Probable texto copiado de la H2D. |
| V12 / V13 / V14 | Interruptor, USB y Ethernet | Ubicación del interruptor tomada de una página de la H2D; Ethernet no figura en las especificaciones. |
| V30 / V37 | Power Loss Recovery y First Layer Inspection | No se confirmó el interruptor ni la disponibilidad en la H2S. |

## 19. Exclusiones explícitas

Para no confundir la H2S con otros equipos, el manual **no** incluirá: procedimientos IDEX o de doble boquilla (H2D), BLTouch, configuraciones de placas Duet, pines electrónicos, comandos de otras máquinas, ajustes manuales de Z-offset o tornillos de nivelación fuera del procedimiento oficial, láser de 40 W, AMS Lite, modificaciones del firmware, ni recomendaciones de puentear sensores o desactivar mecanismos de seguridad.
