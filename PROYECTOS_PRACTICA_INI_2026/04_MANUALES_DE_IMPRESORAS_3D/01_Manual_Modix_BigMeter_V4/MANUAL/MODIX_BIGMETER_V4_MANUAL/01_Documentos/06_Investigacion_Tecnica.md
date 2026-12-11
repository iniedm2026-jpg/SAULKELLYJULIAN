# Investigación técnica y referencias — Manual Modix BIG-Meter V4

Versión 1.0 · 3 de diciembre de 2026 · División de Ingeniería, Autoridad del Canal de Panamá.
Material de consulta interna. No es una publicación aprobada oficialmente por la ACP ni por Modix.

Este documento resume cómo se investigó el contenido técnico del manual, qué datos se verificaron, qué discrepancias se encontraron en las fuentes y qué decisiones se tomaron. La lista completa de fuentes con URL está en `06_Fuentes_y_Referencias/Referencias.html` y `Referencias.csv`. Los datos pendientes de confirmar en el equipo están en `05_Datos_Tecnicos_Por_Verificar.csv` y en el módulo «Datos por verificar» del manual (`#/verificar`).

## 1. Método

1. **Fuente principal:** centro de soporte de Modix (`support.modix3d.com`), área de clientes. Se consultó con el acceso autorizado disponible en el navegador de la institución; no se extrajeron cookies ni credenciales y no se evadió ninguna restricción. Se leyeron 64 páginas: guías de ensamblaje y cableado de la V4/Meter e IDEX, calibraciones (BLTouch, Z offset, inclinación, compensación de cama, IDEX Auto Dual y XY), mantenimiento, solución de problemas, macros, Duet Web Control, slicers, seguridad y descargas.
2. **Especificaciones de la generación 4:** página «Tech Specs» y «BIG-Meter» de `modix3d.com` en su copia archivada del 3 de octubre de 2023 (Internet Archive), porque el sitio actual ya describe la generación 5.
3. **Controlador y firmware:** documentación oficial de Duet3D (`docs.duet3d.com`): referencia G-code de RepRapFirmware, Duet 2 WiFi, Duet Web Control, PanelDue, tarjeta SD, sensores de filamento, BLTouch, ajuste de calentadores, compensación de malla y actualización de firmware.
4. **Videos:** identificadores obtenidos de las páginas de Modix (videos incrustados) y de búsquedas en los canales oficiales; cada id se comprobó. Se enlazan, no se descargan.
5. **Imágenes:** 334 imágenes oficiales de Modix con código `MDX-###`, página de origen, URL y fecha (ver `02_Lista_Maestra_Imagenes.html`). No se usaron imágenes generadas por IA para piezas, conexiones ni procedimientos; los diagramas propios (54) se rotulan «Ilustración educativa».
6. **Etiquetado:** cada dato lleva su origen: MODIX, DUET3D, COMPONENTE (fabricante), ACP PROPUESTA (recomendación de la División, no política aprobada), OPCIONAL, POR VERIFICAR o TÉCNICO AUTORIZADO.

## 2. Datos verificados principales

| Tema | Dato | Fuente |
|---|---|---|
| Volumen de impresión | 1010 × 1010 × 1010 mm (BIG-Meter) | Modix, Tech Specs Gen4 (archivo 2023) |
| Dimensiones de la máquina | 1739 × 1424 × 1808 mm; envío ≈ 200 kg | Modix, Tech Specs Gen4 |
| Electrónica | Duet 2 WiFi (controladores TMC2660) + Duex 5; pantalla PanelDue 7i | Modix, Tech Specs Gen4 y guías de cableado |
| Firmware | RepRapFirmware 3.5.3 soportado por Modix para la generación 4; no 3.6.x | Modix, descargas / actualización de firmware |
| Movimiento | Guías HIWIN MGW9H; 4 husillos de bolas de 12 mm y paso 4 mm en Z; correas GT2 de 9 mm con fibra de vidrio | Modix, Tech Specs Gen4 |
| Motores | X y Z NEMA 23; Y NEMA 17 | Modix, Tech Specs Gen4 |
| Cabezal | Griffin: extrusor Bondtech, heat-break bimetálico Slice Engineering, sensor PT1000, boquillas tipo Volcano | Modix |
| Cama | Placa de aluminio fundido de 6,35 mm con lámina PEI; calentamiento por corriente alterna gobernado por un controlador Autonics externo | Modix |
| Alimentación | BIG-Meter: 208–240 V, 32 A; fuente de 24 V para la electrónica | Modix, Tech Specs Gen4 |
| IDEX | T0 = cabezal principal, delantero, eje Y; T1 = cabezal secundario, trasero, eje U | Modix y confirmación del usuario |
| Sensores | Finales de carrera ópticos; BLTouch para la malla; detector de atascos (encoder) por cabezal; detector de choque inductivo | Modix, guías de cableado |
| Herramienta IDEX (2024) | Se conecta al puerto E2_STOP de la Duex 5 (conector P-4); macros «01_ Run» y «02_ Setup»; se usa con la cama fría | Modix, IDEX calibration tool setup |
| ZC0 / ZC1 | ZC0 = conector de horquilla del cabezal primario; ZC1 = del secundario; parte del cableado del puck de Z offset, cuyo conector blanco va a E2 de la Duex | Modix, printheads wiring IDEX |
| Lubricación | Mobil Vactra Oil No. 2 SLC en guías y husillos, cada 3 meses | Modix, Maintenance |
| Correas X | Flecha de 30 a 45 mm con una carga de unos 500 g, similar en ambas | Modix, pulley and belt checks |
| Paro de emergencia | Reinicia el controlador Duet y detiene la impresión | Modix |

## 3. Discrepancias encontradas en las fuentes

| Tema | Fuente A | Fuente B | Tratamiento en el manual |
|---|---|---|---|
| Temperatura máxima de la cama | 110 °C con cerramiento (Tech Specs) | 120 °C (configuración del calentador de cama) | Se usa 110 °C como límite operativo; se marca POR VERIFICAR |
| Potencia del calentador de la cama | 3 calentadores de 1000 W de zona única (página de la Meter) | 1370 W en dos zonas (otra página) | Ambos datos citados; POR VERIFICAR en la placa del equipo |
| Altura del pin del BLTouch retraído | 1–2 mm (Modix) | 2,3–4,3 mm (Duet3D/fabricante) | Se sigue a Modix para la V4; nota con el dato del fabricante |
| Diámetro del tubo PTFE de la Meter | 4 mm | 6 mm | POR VERIFICAR en el equipo |
| Nombre del final de carrera X trasero | X-B-S | X-R-S | Se citan ambos según la página |
| Fusible de ventiladores | 1 A | 3 A | POR VERIFICAR |
| Arranque del ventilador del disipador | 40 °C | 45 °C | POR VERIFICAR en config.g |
| Engranaje del husillo | 50T | 40T | POR VERIFICAR |
| Firmware citado en la puesta en marcha | 3.4.5 | 3.5.3 soportado | Se indica 3.5.3 como versión soportada |
| Guía de compensación de cama | Menciona una referencia trasera izquierda (procede de la V3) | Procedimiento V4 | Se aplica el procedimiento V4 y se advierte la diferencia |

## 4. Decisiones de contenido

- **No se recomienda actualizar a «la última versión» del firmware.** Se documenta RRF 3.5.3 como versión soportada por Modix para la generación 4 y se exige respaldo de la tarjeta SD antes de cualquier cambio, hecho por el técnico autorizado.
- **No se incluye** la sugerencia de Modix de desconectar el detector de choque, ni ningún procedimiento que conecte o desconecte sensores con la electrónica energizada. No se desactivan ni puentean sensores de seguridad.
- **No se reproducen** el SSID, la contraseña ni la dirección IP por defecto del modo punto de acceso de Modix, ni datos de red institucionales. No se recomienda abrir puertos, exponer la impresora a internet ni crear redes no autorizadas.
- **No se inventa pinout.** Las conexiones que no están documentadas se marcan «POR VERIFICAR EN EL EQUIPO» (por ejemplo, el estado de ZC0/ZC1 tras instalar la herramienta IDEX de 2024).
- **Modos IDEX de duplicación y espejo:** no se encontró documentación de Modix que los respalde para la V4 con Duet 2; no se presentan como disponibles.
- **Generaciones:** se excluyeron 16 videos del cabezal Titan Aero (generación 3), un video de la BIG-60 y el contenido de la generación 5 (Duet 3). Cuatro videos de la SWOSU (terceros) y tres de la página actual de Modix se marcan con aviso de generación no confirmada.
- **Cama:** `M140`/`M190` se documentan con la advertencia de que la cama la gobierna el controlador Autonics; su efecto real en el equipo está POR VERIFICAR.

## 5. Distinciones que el manual mantiene

Generación 3 / 4 / 5 · Duet 2 / Duet 3 · BLTouch / herramienta de calibración IDEX / puck de Z offset · Bed Tilt (inclinación, `G32`) / Bed Leveling (compensación de malla, `G29`) · nivelación / Z offset · husillos de bolas / guías lineales · sensores de filamento (atasco) / detector de choque · pausa / paro de emergencia · deshabilitar motores (`M18`/`M84`, la cama puede descender) / apagar el equipo.

## 6. Derechos y publicación

Las imágenes y textos de origen son © Modix Modular Technologies Ltd. y en su mayoría proceden del área de clientes, de acceso autenticado. Se usan con fines internos de capacitación. **Antes de publicar el manual en GitHub Pages (público), confirme la autorización de Modix o use un repositorio privado.** La documentación de Duet3D se cita con enlace a la fuente. Los videos se enlazan a YouTube (no se descargan ni redistribuyen).

## 7. Pendientes

- 68 datos del módulo «Datos por verificar» (23 de ellos POR VERIFICAR en el equipo).
- 40 fotografías institucionales pendientes marcadas en los capítulos y 66 pasos de guías sin imagen (ver `03_Checklist_Imagenes.html`).
- Confirmar con el técnico: configuración instalada (firmware, DWC, PanelDue, boquillas, sensor de filamento), efecto del paro de emergencia sobre la cama de CA, ubicación del interruptor principal y estado de ZC0/ZC1 con la herramienta IDEX.
