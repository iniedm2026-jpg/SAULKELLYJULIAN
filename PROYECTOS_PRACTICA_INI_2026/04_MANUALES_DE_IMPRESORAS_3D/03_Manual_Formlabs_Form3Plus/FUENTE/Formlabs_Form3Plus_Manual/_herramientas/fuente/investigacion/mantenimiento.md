# Notas de investigación — Bloque «Mantenimiento» (capítulos 25, 26, 27 y 29)

Fecha de consulta de todas las fuentes: 2026-12-03. Equipo: Formlabs Form 3+ (generación Form 3).
Todas las páginas web se descargaron con `curl` (HTTP 200) y se leyó su contenido completo; los PDF se extrajeron a texto.

## 1. Fuentes leídas

| Fuente | Tipo | Aplicabilidad | Uso |
|---|---|---|---|
| Manual Form 3+ ES REV 01 (sept. 2023) — https://media.formlabs.com/m/3ad60074ac39cfc0/original/-ES-Form-3-manual.pdf | manual | Form 3+ | §3.3, §5.4.4, §6 completo, §7 completo, glosario |
| Schedule of maintenance (Form 3 generation) — https://formlabs.com/support/Schedule-of-maintenance-Form-3/ | soporte | Form 3/3+/3B/3B+ (lo dice la página) | calendario |
| PDF descargable «Schedule of maintenance (Form 3/Form 3+/Form 3B/Form 3B+)» (S3 de Formlabs, enlazado desde la página anterior) | soporte | ídem | calendario (columnas D/M/Q/I) |
| Cleaning the glass optical window (Form 3/Form 3B) | soporte | generación Form 3 | 25.7 |
| What should I use to clean my Formlabs SLA printer? | soporte | Form 2/3/3L/4 (filas por superficie) | 25.1, 25.2 |
| Cleaning and lubricating the X-axis lead screw (Form 3 generation) | soporte | generación Form 3 | 25.9 |
| X-axis layer shifting (Form 3 generation) | soporte | generación Form 3 | 25.9, 27 |
| Cleaning after a resin spill (Form 3/Form 3B) | soporte | generación Form 3 | 25.1, 25.9, 25.10, 25.11, 27 |
| Cleaning after an extensive resin spill (Form 3/Form 3B) | soporte | generación Form 3 | 27 (solo para derivar) |
| Cleaning after a failed print (Form 3/Form 3B) | soporte | generación Form 3 | 29 |
| Cleaning a failed print with the cleaning mesh (Form 3/Form 3B) | soporte | generación Form 3 | 29 |
| Resin filtration | soporte | todas las SLA (fotos de Form 3) | 25.4, 29 |
| Inspecting and cleaning resin tanks (Form 3/Form 3B) | soporte | generación Form 3 | 25.4 |
| Resin tank lifetime and monitoring (Form 3/Form 3B) | soporte | generación Form 3 | 25.4, 26 |
| Resin cartridge maintenance and storage | soporte | Form 2/3/3L/4 | 25.6, 27 |
| Cartridge fullness tracking is incorrect (Form 3 generation) | soporte | generación Form 3 | 27 |
| Form 3 generation error messages | soporte | generación Form 3 | 25.11, 27 (los códigos completos los desarrolla el cap. 31) |
| Downloading and sending diagnostic logs / What information do the diagnostic logs include? | soporte | varias | 27 |
| Using the motor movement menu (SLA) | soporte | Form 3: Settings > Maintenance > Motor Moves | 25.7 |
| Product glossary (Form 3/Form 3B) | soporte | generación Form 3 | 25.5, 25.8, 25.10, 25.11 |
| Maintaining resin temperature | soporte | por generación | 25.12 |
| Build platform not detected (Form 3 generation) | soporte | generación Form 3 | 25.11, 27 |
| Printer does not turn on (Form 3 generation) / Display and touchscreen issues | soporte | generación Form 3 | 27 |
| Replacing the Form 3 Light Processing Unit / roller holder / LevelSense board / cover | soporte (reparación) | generación Form 3 | solo para clasificar como Servicio especializado |
| Cleaning the Form 3/Form 3B cartridge floor | soporte (requiere retirar carcasa posterior) | generación Form 3 | 27 (Servicio especializado) |
| Choosing an Uninterruptible Power Supply (UPS) | soporte | Form 3 gen.: 100 W normal / 200 W pico; onda senoidal pura no requerida | 25.15 |
| Ongoing support for the Form 3 and Form 3B | soporte | generación Form 3 | 25.8, 26 |
| Cleaning and maintaining the Build Platform 2 / Replacing your build platform | soporte | Form 3 | 25.3 |
| Form Wash ES (1.ª gen., nov. 2019 REV 01) y Form Wash V2 ES (jul. 2026 REV 02) | manual | Form Wash | 25.13 |
| Form Cure ES (1.ª gen., nov. 2019 REV 01) y Form Cure 2.ª gen. ES (feb. 2025 REV 01) | manual | Form Cure | 25.14 |
| Cleaning and maintaining the Form Wash / the Form Cure; Troubleshooting Form Wash V2 / Form Cure V2 | soporte | Form Wash / Form Cure | 25.13, 25.14, 27 |

Aplicabilidad a la Form 3+: las páginas «(Form 3/Form 3B)» y «(Form 3 generation)» cubren la Form 3+; la página del calendario lo dice expresamente
(«Form 3 generation (Form 3/Form 3+/Form 3B/Form 3B+)»), y el manual oficial de la Form 3+ describe los mismos componentes (LPU, portarrodillos, LevelSense, etc.).

## 2. Discrepancias encontradas (se citan ambas fuentes en los capítulos)

1. **Ventana óptica.** Manual §6: no figura en las tablas de inspección (solo §3.3: limpiar superficies ópticas con PEC*PAD). Web y PDF del calendario: **mensual** y cuando haya defectos.
2. **Ruta de menú para mover la LPU.** Web (ventana óptica, derrames, portarrodillos, menú de motores): `Settings > Maintenance > Motor Moves`, mantener `Left (<)`.
   PDF del calendario: `Settings > Maintenance > LPU Replacement`. La guía de sustitución de la LPU advierte que usar LPU Replacement sin sustituir la LPU «puede provocar errores»,
   y la guía de la LPU indica `Settings > Calibration > LPU Replacement`, mientras que la sección Error 61 indica `Settings > Maintenance > LPU Replacement`.
   Icono de Settings: «llave» (wrench) en unas páginas y «engranaje» (gear) en otras. → Pendiente de confirmar en la pantalla del equipo.
3. **Husillo X.** Manual §6.1.3: inspección cada 3 meses (lubricar si falta grasa o hay ruidos). PDF: «Quarterly» con encabezado «Maintenance ONLY if problems are noted». Web: incidental (chasquidos, LPU atascada, capas desplazadas en X).
4. **Lubricante del husillo Z.** Manual §6.4.5: grasa de litio para X y Z. Web (derrame): si se limpió el husillo Z con IPA, lubricar con «Superlube with Syncolon» antes de imprimir. → Pendiente de confirmar con Soporte.
5. **Cubierta.** Manual: microfibra + agua jabonosa o limpiador de uso general tipo limpiacristales. Tabla web: IPA ✕, Novus 1 ✔, agua y jabón ✔, PEC*PAD ✕, papel ✔ (no evalúa limpiacristales).
6. **Piso del cartucho.** Solo en la web (incidental, 0.5 h) y exige retirar la carcasa posterior → Servicio especializado en el laboratorio.
7. **Firmware desde PreForm.** Web del calendario: panel derecho > nombre de la impresora > Printer Details > Firmware Update; PDF: File > Devices > Update; guía de firmware: Edit Job Setup > Firmware Update. Depende de la versión de PreForm.
8. **Abrir una válvula de mordida sellada.** Manual: punta de las pinzas del Finish Kit o de la Form Wash. Web: esquina redondeada de una espátula de plástico.
9. **Tienda.** La página del kit de limpieza del eje X (`/store/parts/f3-x-axis-cleaning-kit/`) y la del conjunto del motor X (`/store/parts/form-3-x-drive-assembly/`) devolvieron HTTP 404 el 2026-12-03 → disponibilidad pendiente.

## 3. Datos clave verificados

- Mantenimiento solo por personas cualificadas; desconectar antes; piezas móviles y tornillos guía: aplastamiento/enredo (manual §6).
- Láser violeta 405 nm, 250 mW; producto láser clase 1; si el interbloqueo falla, riesgo de exposición clase 3B (manual §3.1.1).
- Alimentación 100–240 V~, 2.5 A, 50/60 Hz, 220 W; fuente interna a +24 V CC (manual §2.2 y glosario).
- Resina ~35 °C; inicio automático ~30 °C; «Start Now» a 20–30 °C puede causar falta de adherencia; precalentamiento hasta 15 min; mantiene temperatura 30 min tras imprimir (web).
- Heater Error: no alcanza 30 °C en 60 min (web). Entorno 18–28 °C (manual §5.1).
- Vida del tanque: daño físico esperable a 600–800 h; vida máxima por grupo de resina (agresivas 75 días/250 h; moderadamente agresivas 250 días/600 h; resto sin vida máxima); avisos al 25 % y 0 % (web).
- Cartucho: 1 L; vacío ≈ 290 g; densidad ≈ 1.1 g/mL; lleno ≈ 1390 g; resina > 24 meses: comprobar (web). Agitar antes de cada impresión y cada ~2 semanas en almacenamiento (manual §4.3.5).
- Filtro de pintura «fino» ≈ 190 µm (manual §6.5.3 y web).
- Malla de limpieza: firmware ≥ 1.5.15; 15–20 min; `Settings > Maintenance > Cleaning Mesh`; lista de resinas incluye Grey Resin; Flame Retardant no figura (web).
- Restablecimiento de fábrica: botón bajo el puerto USB, al encender; borra trabajos, ajustes, red y registros (web; manual §7.2).
- Registros: `Settings > System > Upload Diagnostic Info`; sin internet: PreForm > Edit Job Setup > Download Logs (.formlogs) (web).
- Soporte de la generación Form 3 hasta al menos enero de 2028; repuestos sustituibles por el usuario hasta al menos enero de 2027 (web «Ongoing support»).
- Form Wash: mensual medir concentración; cada 3 meses limpiar cubeta (al cambiar solvente); sustituir según hidrómetro; 1.ª gen. 8.6 L, 2.ª gen. hasta 20 L (manuales).
- Form Cure 1.ª gen.: mensual superficies internas y difusores; cada 3 meses cubierta y pantalla. 2.ª gen.: «cada 1-3 meses de uso» superficies, difusores, puerta y pantalla; crear un registro (manuales).
- No existe limpiaparabrisas (wiper) en la Form 3+: el wiper es de la Form 2; en LFS su función la cumple el mezclador (glosario Form 3; «Resin filtration»; «Maintaining resin temperature»).

## 4. Decisiones de clasificación (laboratorio)

- Operador: limpieza exterior, cubierta, plataforma, inspección y limpieza del tanque, mezclador, cartucho, chips y contactos, filtrado de resina, recuperación tras fallo, Form Wash y Form Cure.
- Técnico capacitado: ventana óptica, husillos X/Z, bandeja de goteo, portarrodillos (solo vista externa y superficie), calibraciones de menú (nivel, mezclador), firmware, registros, restablecimiento de fábrica.
- Servicio especializado: retirar carcasas, desmontar el portarrodillos, LPU y su cable, LevelSense, pantalla, tensor, calentador, piso del cartucho, fuente, placas; cualquier fallo eléctrico interno; derrame extenso.
- No se describen: apertura de la LPU, anulación de interbloqueos, desactivación de la detección de plataforma (aunque Formlabs documenta la opción), manipulación de placas o fuentes.

## 5. Pendientes

- Ruta exacta de menús e icono de Settings en el firmware instalado (fotografía `lab-mant-pantalla-maintenance`).
- Generación de la Form Wash y de la Form Cure del laboratorio (fotografías `lab-mant-form-wash` y `lab-mant-form-cure`).
- Lubricante del husillo Z (grasa de litio según manual vs Superlube con Syncolon según web).
- Disponibilidad actual del kit de limpieza del eje X (página de tienda 404).
- Método oficial de limpieza del mezclador (no se encontró procedimiento específico).
- Producto para la rejilla de ventilación posterior (no se encontró indicación oficial).
