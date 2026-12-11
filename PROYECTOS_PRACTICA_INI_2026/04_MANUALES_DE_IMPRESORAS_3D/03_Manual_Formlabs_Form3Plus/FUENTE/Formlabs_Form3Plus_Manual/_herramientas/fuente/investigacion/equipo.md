# Notas de investigación — Bloque «Equipo y puesta en marcha» (caps. 1, 2, 3, 5, 6 y 24)

Fecha de consulta de todas las fuentes: 2026-12-03. Todas las URL se comprobaron con `curl` (HTTP 200; las redirecciones se anotan).
Abreviatura **MAN** = Manual Form 3+ en español, REV 01, sept. 2023 (texto en `_investigacion/manual_form3plus_es_REV01.txt`):
https://media.formlabs.com/m/3ad60074ac39cfc0/original/-ES-Form-3-manual.pdf

## 1. Identificación y alcance

| Dato | Valor | Fuente |
|---|---|---|
| Uso previsto | Herramienta comercial de precisión para fabricación aditiva con resina fotopolimerizable (MAN §2.1) | MAN |
| Prohibición de modificar | Modificar sin consentimiento de Formlabs invalida la garantía (MAN §2.1) | MAN |
| Nombre de serie | Formato AdjetivoAnimal, en el panel posterior (MAN §1.2.1); también en la pantalla: icono de impresora en Home, esquina superior izquierda | MAN; https://formlabs.com/support/Receiving-Your-Form-3/ |
| Sucesor | «Form 3+ is now succeeded by Form 4» | https://formlabs.com/3d-printers/form-3/ |
| Plataforma abierta | Resinas 405 nm no validadas con licencia opcional de pago (Open Material) | https://formlabs.com/3d-printers/form-3/ |
| Lanzamiento Form 3+/3B+ | Publicación del 4 ene. 2022 | https://formlabs.com/blog/introducing-form-3-plus/ ; https://dental.formlabs.com/blog/introducing-form-3b-plus/ |
| Lanzamiento Form 3 y Form 3L (LFS) | Publicación del 2 abr. 2019 | https://formlabs.com/blog/introducing-form-3-form-3l-low-force-stereolithography/ |

## 2. Especificaciones (Form 3+)

| Dato | Valor | Fuente |
|---|---|---|
| Tecnología | Low Force Stereolithography (LFS) | MAN §2.2 |
| Volumen de impresión | 145 × 145 × 185 mm | MAN §2.2; https://formlabs.com/3d-printers/form-auto/tech-specs/ (columna Form 3/B/+: 14.5 × 14.5 × 18.5 cm) |
| Dimensiones exteriores (An × Pr × Al) | 40.5 × 37.5 × 53 cm | https://formlabs.com/3d-printers/form-auto/tech-specs/ (columna «Form 3/B/+») |
| Espacio mínimo de acceso | MAN: 40 × 53 × 78 cm (An × Pr × Al). Artículo web: 41 × 53 × 79 cm (16 × 21 × 31 in) | MAN §2.2 y §4.1; https://formlabs.com/support/Receiving-Your-Form-3/ — DISCREPANCIA |
| Peso del producto | MAN tabla: 17.5 kg; MAN misma página, fila «Peso»: 17.2 kg; web Form Auto: 17.5 kg | MAN §2.2; Form Auto tech specs — DISCREPANCIA interna del manual |
| Peso de envío | 22.7 kg; cartucho 1.5 kg; tanque 1.4 kg; plataforma 0.67 kg | MAN §2.2; Receiving-Your-Form-3 |
| Dimensiones de envío | Impresora 57 × 51 × 69 cm; cartucho 24 × 20 × 8 cm; tanque 35 × 30 × 8 cm; plataforma 18 × 17 × 8 cm | MAN §2.2 |
| Peso de producto (consumibles) | Cartucho 1.35–1.6 kg; tanque 0.8 kg; plataforma 0.65 kg | MAN §2.2 |
| Alimentación | 100–240 V~, 2.5 A, 50/60 Hz, 220 W | MAN §2.2; Form Auto tech specs |
| Fuente interna | Convierte la red a +24 V CC | MAN glosario |
| Láser | 1 LPU; violeta 405 nm; 250 mW (potencia máxima del diodo); producto láser clase 1; EN 60825-1:2014 | MAN §2.2 y §3.1.1 |
| Potencia en el plano de impresión | 180 mW máx. «at the print plane» | https://formlabs.com/blog/form-3-form-2-3d-printer-comparison/ |
| Norma láser (blog) | El blog indica «EN 60825-1:2007 certified»; el MAN indica EN 60825-1:2014 → se usa el MAN | Blog comparativo; MAN — DISCREPANCIA |
| Punto láser (FWHM) | 85 µm (0.0033 in) | MAN §2.2; blog comparativo |
| Resolución XY | 25 µm (paso de movimiento, no tamaño del punto) | Blog comparativo; https://formlabs.com/blog/sla-dlp-msla-lcd-resin-3d-printer-comparison/ |
| Alturas de capa | 25–300 µm según material (dato publicado para Form 3 y Form 3L) | https://formlabs.com/blog/introducing-form-3-form-3l-low-force-stereolithography/ ; https://formlabs.com/3d-printers/form-3l/ — no se encontró página oficial vigente con la ficha propia de la Form 3+ |
| Pantalla | Táctil interactiva de 5.5 in, 1280 × 720; LCD capacitiva | Blog comparativo; MAN glosario |
| Alertas | Pantalla; SMS/correo vía Dashboard; dos indicadores LED de estado; altavoz | Blog comparativo |
| Conectividad | Wi-Fi IEEE 802.11 b/g/n, 2.4 y 5 GHz, WPA/WPA2; Ethernet RJ-45 10BASE-T/100BASE-TX/1000BASE-T (cable Cat5/5e/6 no incluido); USB | MAN §2.2 y §4.4 |
| Emisión sonora | No supera 70 dBA | MAN §2.2 |
| Llenado de resina | Automático | MAN §2.2 |
| Soportes | Autogenerados, extraíbles | MAN §2.2 |
| Temperatura de funcionamiento (ambiente) | 18–28 °C | MAN §5.1 |
| Temperatura de la resina | ~35 °C (MAN §5.2.4; página de seguridad). MAN §2.2: «Autocalefacción hasta 35 °C» | MAN; https://formlabs.com/support/Safety-Formlabs-SLA-printers/ |
| Error de calentador | Deja de calentar si no alcanza 30 °C en 60 min | https://formlabs.com/support/Form-3-error-messages/ |
| Control de temperatura | Cámara de impresión con calefacción por aire; calentador en la torre detrás del tanque; sensor térmico en la toma de aire | MAN §2.2, §5.4.4 |
| Mejora Form 3+ | «improves airflow and reads temperature closer to the print bed» | https://formlabs.com/blog/form-3-plus-improvements/ |
| Normas | UL 62368-1; CSA C22.2 No. 62368-1-14; EN 62368-1:2014+A11:2017; AS/NZS 62368.1:2018; J62368-1 (2020); IEC/EN 60825-1:2014; FDA (Laser Notice No. 56); expediente UL E477754; FCC parte 15 clase B | MAN §3.1.4 y §11 |
| Ventilación | Aire que circule libremente; HVAC con al menos tres renovaciones completas de aire por hora; no operar en espacios cerrados sin ventilación (armarios) | https://formlabs.com/support/Safety-Formlabs-SLA-printers/ |
| Humedad ambiente | No encontrada en fuentes oficiales → Pendiente de confirmar | — |
| Software | PreForm gratuito; Windows 10 64 bits (1809) o posterior; macOS 13 o posterior | https://formlabs.com/software/preform/ |
| Formatos | STL u OBJ → archivo FORM (MAN §5.2.3); PreForm importa además STEP y otros formatos CAD | MAN; PreForm |
| Materiales Form 3/3+ | Alumina 4N, Black, Castable Wax, Clear, Color Kit, Draft, Durable, ESD, Flame Retardant, Flexible 50A, Flexible 80A, Grey, Grey Pro, High Temp, Model, PU Rigid 650, PU Rigid 1000, Rigid 4000, Rigid 10K, Silicone 40A, Tough 1500, Tough 2000, White. Biocompatibles: «Form 3B/3B+» | https://formlabs.com/support/Choosing-the-Right-Material/ |
| Cartucho | 1 L; chip EEPROM; válvula de mordida; tapa de ventilación; fecha en etiqueta blanca inferior; >24 meses → desechar | MAN §6.5 y glosario; https://formlabs.com/support/Schedule-of-maintenance-Form-3/ |

## 3. Comparativa (solo diferencias verificadas)

- Form 3+ vs Form 3: mejor alineación LPU–plataforma (5–15 min menos en primeras capas); componente de estabilización de la LPU actualizado; mejor flujo de aire y lectura de temperatura más cercana a la zona de impresión. Mejoras de software (20–40 % más rápido en algunas resinas, Adaptive Layer Thickness, puntas de soporte, precalentamiento, modo de reposo) también disponibles para Form 3/3B. Fuente: https://formlabs.com/blog/form-3-plus-improvements/
- Build Platform 2: accesorio compatible con Form 2, Form 3, Form 3B, Form 3+ y Form 3B+; no se confirmó que venga incluida con la Form 3+. Fuente: https://formlabs.com/blog/introducing-form-3-plus/
- Form 3B+: mismas mejoras que la 3+ (calentamiento, láser, primeras capas). Las resinas biocompatibles se listan para «Form 3B/3B+», no para «Form 3/3+». La foto oficial muestra la 3B+ con base clara y la 3+ con base oscura. Fuentes: dental blog 3B+; Choosing-the-Right-Material; imagen eq-form3plus-y-form3bplus.
- Form 3L: 33.5 × 20 × 30 cm; dos LPU; dos cartuchos; 77 × 52 × 74 cm; 54.4 kg; 25–300 µm; sucedida por Form 4L. Fuente: https://formlabs.com/3d-printers/form-3l/
- Form 4: MSLA, motor Low Force Display (LFD); 20.0 × 12.5 × 21.0 cm; 39.8 × 36.7 × 55.4 cm; 18.3 kg; 25–200 µm; píxel 50 µm; 405 nm; Wi-Fi b/g/n/ac, Ethernet 1000 Mbit, USB-C 2.0; 100–240 V, 4.8 A, 480 W; pantalla 7 in 1280 × 800; calentamiento por conducción con sensor infrarrojo. Fuente: https://formlabs.com/3d-printers/resin/tech-specs/ (redirigida desde /3d-printers/tech-specs/)

## 4. Tecnología (cap. 1)

- LFS: «flexible tank and linear illumination»; reduce las fuerzas de despegue; soportes «light-touch». La LPU contiene lentes y espejos; un galvanómetro posiciona el haz en Y; filtro espacial; espejo plegado y espejo parabólico; haz perpendicular al plano. La LPU se desplaza en X. Fuentes: blog lanzamiento 2019; blog comparativo Form 2/Form 3+.
- SLA invertida, fuerzas de despegue («peel») y de aplastamiento («squish»); DLP (proyector, micro-espejos, vóxeles); MSLA/LCD (LED + máscara LCD); láser: bordes curvos «truly rounded»; láser puede ser más lento en piezas medianas/grandes o lotes. Fuente: https://formlabs.com/blog/sla-dlp-msla-lcd-resin-3d-printer-comparison/
- FDM: extrusión de plástico fundido, anisotropía, líneas de capa; SLA: piezas muy isotrópicas, estancas, red polimérica continua; algunas resinas sensibles a la exposición prolongada a UV. Fuente: https://formlabs.com/blog/fdm-vs-sla-vs-sls-how-to-choose-the-right-3d-printing-technology/

## 5. Instalación (cap. 5)

- Desembalaje y pasador de envío (dos tornillos de palomilla), guardar embalaje (necesario para la garantía); no cubrir la impresora durante la impresión (puede dañar la LPU); no orientarla hacia ventanas. Fuentes: MAN §4.2; Receiving-Your-Form-3; Setting-Up-Your-Form-3.
- Encendido: la impresora se enciende al conectar el cable (MAN §5.2.2). No se documenta interruptor.
- Secuencia QSG: nivelar → red → firmware → consumibles (cartucho, tanque, plataforma). Fuente: https://formlabs.com/support/Quick-Start-Guide-Form3/
- Idiomas de pantalla Form 3: inglés, japonés, chino simplificado, chino tradicional; ruta Settings > System > Language. Fuente: https://formlabs.com/support/Changing-the-printer-touchscreen-language/
- Tanque: alinear con raíles, canaleta en el orificio de la torre Z, empujar hasta clic; la impresora muestra mensaje, sonido y luces. Mezclador: brazos flexibles arriba, imanes abajo, deslizar a la izquierda hasta clic. Plataforma: levantar palanca, insertar, bajar palanca. Cartucho: agitar, quitar cubierta naranja de la válvula, no quitar la válvula de goma, empujar hasta enrasar, abrir tapa de ventilación. Fuentes: MAN §4.3.3–4.3.5; Setting-Up-Your-Form-3.

## 6. Pantalla (cap. 6) — rutas documentadas y discrepancias

| Función | Ruta | Fuente |
|---|---|---|
| Wi-Fi | Settings > Connectivity > Wi-Fi (icono de engranaje) | Connecting-Formlabs-SLA-printers |
| Wi-Fi (manual) | Settings > Wi-Fi | MAN §4.4.3 — DISCREPANCIA |
| IP manual | Wi-Fi: red > Manual IP; Ethernet: Connectivity > Ethernet > Manual IP Settings; «Use Manual IP» ON | Connecting-Formlabs-SLA-printers; MAN §4.4.3 |
| Registro en Dashboard | Settings > Connectivity > Register to Dashboard > Register (código de 4 caracteres) | https://formlabs.com/support/Adding-and-removing-printers-on-Dashboard/ |
| Idioma | Settings > System > Language | Changing-the-printer-touchscreen-language |
| Firmware | Settings > System > Firmware Update | https://formlabs.com/support/Updating-firmware-SLA/ |
| Almacenamiento | Settings > System > Printer Details > Storage | Updating-firmware-SLA |
| MAC | Settings > System > Printer Details > Wi-Fi Address / Ethernet Address | viewing-the-mac-address |
| Registros | Settings > System > Upload Diagnostic Info > Next | Form-3-error-messages |
| Asistencia remota | Settings > System > Remote Assistance | Form-3-error-messages |
| Reposo | System > Sleep > Sleep (artículo); Settings > System > Power Saving (artículo y captura: «Sleep Now», «Sleep Timer») | https://formlabs.com/support/Turning-off-a-Formlabs-SLA-printer/ — DISCREPANCIA |
| Nivelación | icono de impresora > Settings > Maintenance > Printer Leveling (artículo de nivelación); Settings > Printer Leveling (error «Printer tilted») | Leveling-Formlabs-SLA-printers; Form-3-error-messages — DISCREPANCIA |
| Movimientos de motor | llave > Settings > Maintenance > Motor Moves; mantener Left (<) | Cleaning-the-Glass-Optical-Window-Form3 |
| Calibración Z | engranaje > Settings > Maintenance > Calibration > Calibrate Z-axis / Fine Tune Z-Axis | Fine-Tuning-Formlabs-LFS-printers |
| Calibración nivel de resina | llave > Settings > Maintenance > Calibration > Resin Level Calibration | Form-3-error-messages |
| Sensor del mezclador | Settings > Maintenance > Calibration > Calibrate Tank Mixer Sensor | Form-3-error-messages |
| Fit Tuning | Settings (llave) > Maintenance > Calibration > Fit Tuning > Enter Test Value (artículo para Form 3/3B) | https://formlabs.com/support/fit-tuning-test/ |
| Sustitución de LPU | Settings > Maintenance > LPU Replacement (errores) vs Settings > Calibration > LPU Replacement (artículo LPU) | Form-3-error-messages; Replacing-the-Form-3-Light-Processing-Unit — DISCREPANCIA |
| Envío | «icono de la llave inglesa … menú Settings … opción de envío» (nombre exacto no indicado) | MAN §4.5 |
| Restablecer fábrica | Botón de reinicio bajo el puerto USB (parte trasera), mantener pulsado al conectar | Form-3-error-messages; MAN §7.2 |

- Icono de ajustes: algunas fuentes dicen «llave inglesa» y otras «engranaje». Las capturas oficiales muestran ambos según versión de firmware (captura de Power Saving: barra lateral con casa, cola, impresora y llave; capturas de cola/estado: impresora, cola, engranaje).
- Pantalla principal (capturas oficiales): «FORM 3», nombre de serie, estado (IDLE / READY TO PRINT), Cartridge (material, barra, «<1000 mL»), Platform (Present / Confirm contents / Remove parts), Tank V2.1 (material, barra y temperatura «31.0 °C»).
- Cola: icono de cola > Queue/Local Queue; «Print All»; borrar: seleccionar trabajo > Delete > Delete. Inicio: tocar trabajo > Print > confirmar consumibles > Confirm. Fuentes: Starting-a-print-job..., Deleting-a-print-job..., Automatically-printing-queued-prints...
- Detener: Pause y cancelar (MAN §5.2.5). Etiquetas exactas en pantalla no documentadas → Pendiente.
- Apagado: desconectar cable (MAN §5.4.5). Reposo automático (Turning-off).
- Luces de estado: dos luces + logo frontal; el significado se consulta en la pantalla (MAN §2.4). Sin tabla oficial de colores → Pendiente.

## 7. Calibración y verificación (cap. 24)

- Calibrate Z-axis: actualizar firmware, guantes, plataforma limpia, retirar tanque, impresora Idle, seguir instrucciones (varios minutos). Restablece la altura de la plataforma a valores de fábrica. Fine Tune Z-Axis: «Z Offset» en pasos de 50 µm, de −1000 a +1000 µm; positivo sube la plataforma. Sobrecompresión: subir. No adherencia: el artículo indica bajar (incoherencia interna del artículo). Alternativa PreForm: Z-Compression Correction. Fuente: Fine-Tuning-Formlabs-LFS-printers (artículo para Form 3 y Form 3L; no menciona la 3+ por su nombre).
- Error 310/311: diferencia ≥ 0.4 mm entre recorrido izquierdo/derecho en la calibración Z. Fuente: Form-3-error-messages.
- LPU: vuelve a su posición de inicio y se calibra al encender tras la limpieza de la ventana (Cleaning-the-Glass-Optical-Window-Form3) y tras su sustitución (Replacing-the-Form-3-Light-Processing-Unit). No usar «LPU Replacement» si no se sustituye la LPU.
- Tare Cartridge Sensor: solo Form 3L/3BL (célula de carga). No aplica a la Form 3+. Fuente: https://formlabs.com/support/Taring-the-cartridge-floor/
- Prueba de impresión Formlabs: resina estándar, 100 µm, soportes por defecto. Archivo: https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Form%202/Troubleshooting%20the%20Form%202/115000045684-Submitting%20a%20Support%20Request%20for%20Failed%20Prints/Formlabs_test_print.zip (HTTP 206 con petición parcial). Fuente: https://formlabs.com/support/Submitting-a-Support-Request-for-Failed-Prints/
- Comprobaciones automáticas antes de imprimir: accesorios (sensores), temperatura (~35 °C), resina (sensor de nivel). MAN §5.2.4.
- Sensores documentados: interbloqueo de cubierta (imanes + sensor; mensaje «Cover open»), contactos del tanque (EEPROM), contactos del cartucho (EEPROM), sensor de la plataforma (interruptor de fin de carrera en el eje Z), placa de fin de carrera con dos sensores ópticos, LevelSense (dos bobinas de inducción + flotador), sensor térmico en la toma de aire, sensor de fuerza del eje Z (error «Force Sensor Timeout»), sensor de movimiento del acoplador del mezclador (Error 169), comprobación de nivel al iniciar. Fuentes: MAN glosario; Product-glossary-Form-3; Form-3-error-messages; Leveling.

## 8. Imágenes

Todas en `03_Recursos_Visuales/Fotografias/...` con prefijo `eq-`; procedencia: formlabs-media.formlabs.com (artículos y páginas indicados en `fotos_equipo.json`) y s3.amazonaws.com/servicecloudassets.formlabs.com (glosario oficial Form 3). Descartadas: placa base/antena, ventiladores internos, conjunto de pantalla desmontado, calentador con carcasa retirada (vistas internas de servicio), duplicados (sensor de nivel = contactos del tanque; rieles; ajuste fino Z), pantalla de nivelación con nombre «f2-lfs» (posible Form 2).
