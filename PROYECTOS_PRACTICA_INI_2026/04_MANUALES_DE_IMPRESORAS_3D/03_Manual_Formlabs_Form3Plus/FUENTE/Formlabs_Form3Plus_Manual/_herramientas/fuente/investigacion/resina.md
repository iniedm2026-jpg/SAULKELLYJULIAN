# Notas de investigación — Bloque «Sistema de resina» (capítulos 7 a 11)

Autor del bloque: agente «Sistema de resina». Fecha de consulta de todas las fuentes: 2026-12-03.
Equipo: Formlabs Form 3+. Todas las páginas web citadas se abrieron y respondieron HTTP 200 (o redirección válida) en esa fecha.

## 1. Fuentes principales leídas

| Fuente | URL | Qué aporta |
|---|---|---|
| Manual Form 3+ ES REV 01 (sept. 2023) | https://media.formlabs.com/m/3ad60074ac39cfc0/original/-ES-Form-3-manual.pdf | §2.2 pesos y dimensiones de tanque, cartucho y base; §4.3.3–4.3.5 instalación de tanque, mezclador, base y cartucho; §5.2.4 dispensación y sensor de nivel; §5.4.2 cambio de resina; §6.1–6.5 inspecciones y plan; §6.5.2 mantenimiento del tanque; §6.5.3 filtrado; §6.5.4 cartucho; §7.3 limpieza tras impresión fallida; §7.4.1 válvula de mordida; §8.1.1 eliminación; glosario. |
| Understanding the different types of resin tanks (Form 3/Form 3B/Form 3+/Form 3B+) | https://formlabs.com/support/Understanding-the-different-types-of-resin-tanks-Form-3/ | V1 (RT-F3-01), V2 (RT-F3-02), V2.1 (RT-F3-02-01); fechas de sustitución; etiquetas; compatibilidades; firmware 1.4.8+ para ver la versión. El título incluye explícitamente la Form 3+. |
| Resin tank lifetime and monitoring (Form 3/Form 3B) | https://formlabs.com/support/Resin-tank-lifetime-Form-3-Form-3B/ | Tabla por grupo de resina (agresiva, moderadamente agresiva, no agresiva, demás) y por versión V1/V2/V2.1; avisos verde/amarillo/rojo; Tank Details; error de fecha «1970» (firmware 1.18.3, 16-mar-2022). |
| Form 3 Resin Tank V2.1 (tienda) | https://formlabs.com/products/form-3-resin-tank/ | SKU RT-F3-02-01; 149 USD sin impuestos (tienda EE. UU.); película de doble capa; «compatible con todas las resinas, requerido para algunas». La ficha lista «Form 3, Form 3B» como familias. |
| Maintaining the resin tank (Form 3/Form 3B) | https://formlabs.com/support/Maintaining-the-Resin-Tank-Form3/ | Índice de artículos del tanque. |
| Inspecting and cleaning resin tanks (Form 3/Form 3B) | https://formlabs.com/support/Inspecting-and-cleaning-resin-tanks-Form-3/ | Inspección interior y exterior; «no limpie la cara interior de la película con IPA ni otro solvente»; resina atrapada entre capas inutiliza el tanque; pulido normal de la película; limpieza de la cara inferior con PEC*PAD e IPA con el tanque vacío y boca abajo. |
| Storing resin tanks (Form 3/Form 3B) | https://formlabs.com/support/Storing-resin-tanks-Form-3/ | Guardar en el estuche; la caja de envío nueva sirve de estuche; etiquetar tanque y estuche (tipo y antigüedad). |
| Disposing of resin tanks | https://formlabs.com/support/Disposing-of-resin-tanks/ | Procedimiento de retirada y desecho; trasvase de resina; filtrar si hay restos; no devolver al cartucho. |
| Cleaning after a failed print (Form 3/Form 3B) | https://formlabs.com/support/Cleaning-After-a-Failed-Print-Form3/ | Herramienta para el tanque (dos piezas, plástico, bordes redondeados); prohibición de herramientas metálicas; raspar, pinzar; limpieza de la herramienta (IPA o Form Wash 5 min); filtrado opcional; reasentar el mezclador. |
| Cleaning a failed print with the cleaning mesh (Form 3/Form 3B) | https://formlabs.com/support/Cleaning-a-failed-print-with-the-cleaning-mesh/ | Malla de limpieza: firmware 1.5.15+; Settings > Maintenance > Cleaning Mesh; 15–20 min; lista de resinas (incluye Grey Resin; NO incluye Flame Retardant Resin). |
| Resin filtration | https://formlabs.com/support/Resin-Filtration/ | Cuándo filtrar; filtro de pintura «fino» o 190 µm; soporte de anillo; recipiente opaco; precaución con la película. |
| Resin cartridge maintenance and storage | https://formlabs.com/support/Resin-cartridge-maintenance-and-storage/ | Retirar el cartucho tras imprimir; no guardarlo en la impresora; cerrar ventilación; chip; válvula; lote; almacenamiento vertical. |
| Resin care | https://formlabs.com/support/Resin-Care/ | Almacenamiento 10–25 °C; congelación breve; altas temperaturas; vida útil por resina; los cartuchos se venden con al menos el 25 % de su vida útil; formato de lote AAAAMMDD y etiqueta AAAA-MM; tanques dedicados por resina; recipiente HDPE/PP opaco. |
| Disposing of resin cartridges | https://formlabs.com/support/Disposing-of-resin-cartridges/ | Vaciar, triple enjuague fuera de EE. UU., retirar chip, reciclaje. |
| Choosing the right resin | https://formlabs.com/support/Choosing-the-Right-Material/ | Vida útil por resina (Grey 24 meses; Flame Retardant 18 meses) y tanques compatibles por resina. |
| Using Flame Retardant Resin | https://formlabs.com/support/Using-Flame-Retardant-Resin/ | Agitar 2 min rotando; si pasan más de dos semanas, agitar y remover el tanque; cebado de tanque nuevo por viscosidad; BP2 recomendada si se imprime directo en la base. |
| Priming and inserting a resin tank for the first time | https://formlabs.com/support/Priming-and-inserting-a-resin-tank-for-the-first-time/ | Programación automática; llenado manual opcional (cubrir la película); tanque Form 3 ≈ 285 mL. |
| Reprogramming a resin tank (Form 3/Form 3B) | https://formlabs.com/support/Reprogramming-a-Form-3-Form-3B-resin-tank/ | Vaciar y raspar con la herramienta; no usar IPA en la película; Reprogram Tank; restricciones biocompatibles; reprogramar a resina agresiva desactiva avisos de vida. |
| Setting up your Form 3/Form 3B | https://formlabs.com/support/Setting-Up-Your-Form-3/ | Inserción de tanque (rieles, canaleta en la torre Z), mezclador (brazos flexibles arriba y hacia el compartimento, imanes abajo), base y cartucho. |
| Product glossary (Form 3/Form 3B) | https://formlabs.com/support/Product-glossary-Form-3/ | Fotografías y definiciones de cartucho, tapa de ventilación, chip, válvula, brazo dispensador, contactos, base, palanca, carro, tanque, película, mezclador, flotador, estuche, herramienta. |
| Form 3 generation error messages | https://formlabs.com/support/Form-3-error-messages/ | Cartridge Dispense Error, Cartridge Low, Cartridge Error, Cartridge Incompatible, Resin Tank Overfilled, Missing Resin Tank/Cartridge, Resin Tank/Cartridge Warning, Error 186, Resin Level Sensor Error, Mixer Check Failure, Error 169, Cartridge worn out. |
| Schedule of maintenance (Form 3 generation) | https://formlabs.com/support/Schedule-of-maintenance-Form-3/ | Incluye Form 3+. Base diaria; mezclador; cartucho (fugas, >24 meses, válvula); tanque al final de su vida. |
| Printing with the Build Platform 2 | https://formlabs.com/support/Printing-with-the-Build-Platform-2/ | Cuerpo + superficie de impresión magnética; paletas; inspección; orientación; retirada de piezas; restricción Temporary CB / Permanent Crown. |
| Cleaning and maintaining the Build Platform 2 | https://formlabs.com/support/Cleaning-and-maintaining-the-Build-Platform-2/ | Limpieza con la misma resina y con resinas distintas (desmontar, Form Wash 5 min IPA o TPM, reinstalar). |
| Removing parts from the build platform | https://formlabs.com/support/Removing-parts-from-the-build-platform/ | Retirada en base convencional; plantilla (jig); piezas adheridas; lijado 80–120. |
| Replacing your build platform | https://formlabs.com/support/Replacing-your-build-platform/ | Arañazos, lijado, asa agrietada, recubrimiento descascarado. |
| Replacing the build platform handle (Form 2 and Form 3 generation) | https://formlabs.com/support/Replacing-the-build-platform-handle-Form-2-and-Form-3-generation/ | Asa de Build Platform y Build Platform 2; tornillo Phillips o hexagonal de 2 mm; 5–10 min; inserción con la palanca. |
| Build Platform 2 (Formlabs Dental) | https://dental.formlabs.com/global/products/build-platform-2/ | Superficie de acero inoxidable flexible; comparación Build Platform / BP2 / Stainless Steel. |
| Stainless Steel Build Platform (tienda) | https://formlabs.com/products/stainless-steel-build-platform-v2/ | SKU BP-CBSS-02; 120 USD; compatible Form 3, Form 3B, Form 2; requerida para Permanent Crown y Temporary CB. |
| Introducing the Form 3+ and Form 3B+ (blog) | https://formlabs.com/blog/introducing-form-3-plus/ | BP2 compatible con Form 2, Form 3, Form 3B, Form 3+ y Form 3B+. |
| Form 3+ (página de producto) | https://formlabs.com/3d-printers/form-3/ | La Form 3+ fue sucedida por la Form 4; ecosistema con BP2. |
| Piezas de repuesto (tienda) | https://formlabs.com/products/parts/ | Form 3 Tank Cleaning Tool (F3-ASM-000121, 25 USD), BP2 Replacement Print Surface (RP-BP-F3-PS-01, 75 USD), Form 2/3/3+ Build Platform Handle (RP-BP2-HNDL-01, 10 USD). No se encontró un mezclador de Form 3 vendido por separado. |

## 2. Hechos clave confirmados

- Tanque Form 3: V1 (RT-F3-01), V2 (RT-F3-02, por defecto desde enero de 2020), V2.1 (RT-F3-02-01, por defecto desde enero de 2021). V2.1: cambio de proceso de fabricación que mejora las características químicas de la película. Etiqueta «V2.1»/«V2» atrás a la izquierda, encima del chip; V1: etiqueta «RT-F3-01» atrás a la derecha, junto a la canaleta.
- Vida: sustituir ante daño físico (esperado hacia 600–800 h de impresión), desgaste que afecte la calidad, perforaciones/cortes/arrugas/hendiduras, o al alcanzar la vida máxima por grupo de resina (10 semanas / 75 días o 250 h; 35 semanas / 250 días o 600 h; sin máximo).
- Grey Resin: «All other resins» en la tabla de vida → sin vida máxima; estimación 600–800 h. Compatible con todos los tanques Form 3 (Choosing the right resin). Vida útil de la resina 24 meses.
- Flame Retardant Resin: no figura en la tabla de vida → «All other resins» (sin vida máxima). Choosing the right resin indica tanques «Form 3 Tank V2/V2.1». Vida útil 18 meses. No figura en la lista de resinas para la malla de limpieza.
- Cartucho: 1 L; válvula de mordida; tapa de ventilación; chip EEPROM en la falda (contactos de resorte en el piso del cartucho); cubierta naranja de la válvula. Almacenar vertical, ventilación cerrada, 10–25 °C, lejos del sol.
- Mezclador: incluido con cada tanque; acoplado magnéticamente al portarrodillos (LPU housing); se desacopla a propósito si encuentra resina curada (Mixer Check Failure). Calibración: Settings > Maintenance > Calibration > Calibrate Tank Mixer Sensor.
- Base: la del manual es de aluminio (glosario). BP2 compatible con Form 3+ (blog oficial). Acero inoxidable compatible con «Form 3, Form 3B, Form 2» (familias) según la tienda.

## 3. Discrepancias y puntos pendientes

1. **Ruta de menús**: la malla de limpieza figura como «Settings > Maintenance > Cleaning Mesh»; la calibración del mezclador como «Settings > Maintenance > Calibration > Calibrate Tank Mixer Sensor»; Reprogram Tank aparece en el menú Maintenance. El acceso a Settings se describe con icono de llave en unas páginas y de engranaje en otras → Pendiente de confirmar en la pantalla del equipo.
2. **Orientación del mezclador**: manual ES «brazos flexibles apuntando hacia arriba y hacia el compartimento»; Setting up «flexure arms facing upward and toward the float case… magnets facing down»; error messages «arms facing left and magnets facing down». Son compatibles (el compartimento está a la izquierda); se redacta combinando las tres.
3. **Desbloqueo de la válvula de mordida**: manual ES (punta de las pinzas del Finish Kit o de la Form Wash) frente a artículo web (esquina redondeada de una espátula de plástico). Se citan ambas; el laboratorio prioriza el objeto de plástico redondeado (recomendación del laboratorio, menor riesgo de dañar la válvula).
4. **Compatibilidad por resina**: la tabla de vida y «Choosing the right resin» difieren en algunos casos (Draft, Model, Flame Retardant). Regla del manual: usar la indicación más restrictiva. Para Flame Retardant: usar V2 o V2.1.
5. **Base incluida con la Form 3+**: no se encontró declaración oficial del contenido de la caja que diga si la Form 3+ se entrega con Build Platform 2 o con la base convencional. Pendiente de confirmar con el inventario del laboratorio (foto pendiente).
6. **Mezclador de repuesto**: no hay un mezclador de Form 3 a la venta por separado en la tienda de piezas consultada; viene con cada tanque. Pendiente de confirmar con soporte o distribuidor.
7. **Vida útil del cartucho una vez abierto**: no se encontró un dato oficial para Form 3 distinto de la vida útil de la resina. Se usa la fecha del lote + vida útil por resina.
8. **Lijado de la base**: oficial solo para la base de aluminio convencional (Removing parts / Replacing your build platform). No se encontró respaldo para lijar la superficie de la Build Platform 2 → no lijar la BP2.
9. **Desecho exponiendo al sol**: las guías de Formlabs lo mencionan; el manual del laboratorio remite a la FDS y normativa local (capítulo 4) y no asume que todo residuo quede inerte tras el sol.

## 4. Recomendaciones del laboratorio incluidas (no oficiales)
- Sistema de identificación por color y código para tanques, estuches, cartuchos y herramientas (capítulo 11).
- Registro de horas/fechas de tanques y lotes (módulos control-tanques y control-cartuchos).
- Herramienta para el tanque y filtros dedicados por material.
