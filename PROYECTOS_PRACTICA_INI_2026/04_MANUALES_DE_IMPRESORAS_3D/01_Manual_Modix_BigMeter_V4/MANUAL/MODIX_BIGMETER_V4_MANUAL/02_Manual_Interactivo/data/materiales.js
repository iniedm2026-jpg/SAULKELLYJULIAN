/* Base de materiales del manual Modix BIG-Meter V4.
   Valores ORIENTATIVOS: la ficha técnica del fabricante del filamento que se use siempre prevalece.
   Ajustes a la máquina: hotend Griffin (boquilla de latón hasta 300 °C; componentes verificados por Modix hasta 340 °C),
   cama Mic6 con PEI (máximo 110 °C según las especificaciones Gen4; la página de configuración del calentador menciona
   120 °C, ver capítulo 15), filamento de 1,75 mm únicamente, extrusor Bondtech de doble engranaje.
   Fuentes: Modix (guías V4 e IDEX), tabla de materiales de Prusa Research y fichas técnicas de Polymaker. */

MDX.material({
  id: 'pla', n: 'PLA', fam: 'Estándar', dif: 1,
  temp: '200–220 °C. Modix usa 200–210 °C en sus ejemplos (precalentamiento 205 °C); Prusa indica 210–215 °C. Con boquillas de mayor diámetro, subir unos 10 °C por cada 0,2 mm adicionales {MODIX}.',
  cama: '50–65 °C. Modix usa 65 °C para la primera compensación de la cama con PLA; Prusa indica 60 °C.',
  boq: 'Latón 0,4 mm (de serie) o mayor. No abrasivo.',
  vel: 'Hasta 100 mm/s en calidad normal con boquilla de 0,4 mm (especificación Gen4).',
  secado: '55 °C durante 6 h si absorbió humedad (Polymaker).',
  vent: 'Ventilador de capa al 100 % después de las primeras capas. Con el cerramiento cerrado el PLA puede ablandarse en el disipador: Modix recomienda abrir la tapa superior.',
  adh: 'Buena sobre PEI limpio con IPA. No necesita adhesivo.',
  prob: 'Atascos por calor en el disipador con cerramiento cerrado; deformación baja; frágil al impacto; se ablanda alrededor de 55–60 °C.',
  apps: 'Prototipos, maquetas, plantillas de verificación, piezas de prueba y soporte para PETG en IDEX.',
  fuente: 'Modix (V4 Test Print, General Macros, Troubleshoot clogs); Prusa Material Table; Polymaker PolyMax PLA.',
  nota: 'Material recomendado para las primeras impresiones y para todas las pruebas de calibración.'
});

MDX.material({
  id: 'petg', n: 'PETG', fam: 'Estándar', dif: 2,
  temp: '230–250 °C. Modix usa 240 °C en sus perfiles IDEX; Polymaker PolyLite PETG 230–260 °C; Prusa 230–250 °C.',
  cama: '70–85 °C. Modix usa 70 °C; Polymaker 70–80 °C; Prusa 85–90 °C con adhesivo.',
  boq: 'Latón 0,4 mm o mayor.',
  vel: '40–80 mm/s como punto de partida {ACP}; ajustar con el perfil de Modix.',
  secado: '65 °C durante 6 h (Polymaker PolyLite PETG).',
  vent: 'Ventilador de capa moderado (30–60 %) {ACP}. Retracción mayor que con PLA: Modix sobrescribe 1,2 mm en su perfil de PETG.',
  adh: '**Riesgo de adherencia permanente sobre PEI liso.** Modix recomienda PEI con recubrimiento en polvo o una capa de barra adhesiva o Magigoo como separador.',
  prob: 'Hilos y gotas (stringing); se adhiere demasiado a PEI liso; arranca trozos de PEI si se retira en caliente.',
  apps: 'Piezas funcionales, carcasas, soportes, piezas con humedad o exposición química moderada.',
  fuente: 'Modix (petg-pla-support, idex_petg_soluble, Maintenance); Polymaker PolyLite PETG TDS v5.4; Prusa Material Table.',
  nota: 'Para IDEX: PETG en T0 con PLA o soporte soluble en T1 (perfiles de Modix).'
});

MDX.material({
  id: 'abs', n: 'ABS', fam: 'Técnico', dif: 3,
  temp: '245–265 °C. Polymaker PolyLite ABS 260 °C; Prusa 255 °C.',
  cama: '90–110 °C. Polymaker 90 °C. **No superar el máximo de la cama (110 °C según Gen4).**',
  boq: 'Latón 0,4 mm o mayor.',
  vel: '40–80 mm/s {ACP}.',
  secado: '70 °C durante 6 h (Polymaker PolyLite ABS).',
  vent: 'Cerramiento cerrado y ventilador de capa bajo (0–30 %). Emite estireno y partículas: Modix recomienda el filtro de aire activo para cualquier plástico distinto del PLA {OPC}.',
  adh: 'PEI limpio y caliente; en piezas grandes puede requerir adhesivo o borde (brim).',
  prob: 'Deformación (warping) y grietas entre capas por contracción; olor; requiere cámara caliente estable.',
  apps: 'Piezas resistentes al impacto y a la temperatura moderada; carcasas técnicas.',
  fuente: 'Polymaker PolyLite ABS TDS v5.5; Prusa Material Table; Modix Tech Specs Gen4 (Active Air Filter).',
  nota: 'Usar con las puertas y la tapa cerradas y con ventilación del local. Ver capítulo 2 (Seguridad).'
});

MDX.material({
  id: 'asa', n: 'ASA', fam: 'Técnico', dif: 3,
  temp: '240–265 °C. Prusa 260–265 °C.',
  cama: '75–110 °C. Polymaker PolyLite ASA 75–95 °C; Prusa 95–110 °C. No superar el máximo de la cama.',
  boq: 'Latón 0,4 mm o mayor.',
  vel: '40–80 mm/s {ACP}.',
  secado: '70 °C durante 7 h (Polymaker PolyLite ASA).',
  vent: 'Como el ABS: cerramiento cerrado, ventilador bajo, filtrado de aire recomendado {OPC}.',
  adh: 'PEI limpio y caliente.',
  prob: 'Deformación algo menor que el ABS; emisiones durante la impresión.',
  apps: 'Piezas para exteriores: resiste rayos UV y la intemperie mejor que el ABS (útil en el clima de Panamá).',
  fuente: 'Polymaker PolyLite ASA TDS v5.4; Prusa Material Table.',
  nota: 'Alternativa al ABS para piezas que quedarán al sol.'
});

MDX.material({
  id: 'tpu', n: 'TPU / TPE (flexible)', fam: 'Flexible', dif: 4,
  temp: '220–250 °C {VERIFICAR} según la dureza Shore y el fabricante.',
  cama: '30–60 °C {VERIFICAR}.',
  boq: 'Latón 0,4 mm o mayor.',
  vel: 'Lenta: 15–30 mm/s {ACP}. Extruir siempre a velocidad baja.',
  secado: '70 °C durante 8 h (Polymaker, TPU 90A).',
  vent: 'Ventilador de capa medio.',
  adh: 'Muy alta sobre PEI; usar separador si cuesta retirar la pieza.',
  prob: 'Se dobla dentro del extrusor; hilos; retracciones largas provocan atascos.',
  apps: 'Juntas, topes, protectores, piezas que deben deformarse.',
  fuente: 'Modix (Hotend tightening & filament loading: tensión del extrusor para flexibles); Polymaker brochure 2024; Prusa Flexible materials.',
  nota: 'Modix indica aflojar 3–4 vueltas la perilla de tensión del extrusor para filamento flexible (1–2 vueltas para filamento rígido). El tramo de PTFE entre el sensor y el extrusor puede dificultar los flexibles muy blandos {VERIFICAR}.'
});

MDX.material({
  id: 'nylon', n: 'Nylon (PA)', fam: 'Técnico', dif: 4,
  temp: '250–285 °C. Prusa 285 °C. Por debajo del límite de 300 °C de la boquilla de latón.',
  cama: '70–110 °C. Prusa 110 °C. No superar el máximo de la cama.',
  boq: 'Latón para nylon sin carga; **acero endurecido** si lleva fibras.',
  vel: '30–60 mm/s {ACP}.',
  secado: 'Muy higroscópico: secar siempre antes de imprimir y mantener en caja seca. Temperatura y tiempo según la ficha del fabricante {VERIFICAR}.',
  vent: 'Ventilador bajo; cerramiento cerrado.',
  adh: 'Difícil sobre PEI liso: adhesivo específico (barra o Magigoo PA) {VERIFICAR}.',
  prob: 'Absorbe humedad en minutos u horas (burbujas, chasquidos, hilos); deformación.',
  apps: 'Engranajes, bisagras, piezas de desgaste.',
  fuente: 'Prusa Polyamide (Nylon); Modix Tech Specs Gen4 (lista de filamentos soportados).',
  nota: 'En el clima húmedo de Panamá conviene imprimir directamente desde un secador de filamento {OPC}.'
});

MDX.material({
  id: 'pc', n: 'Policarbonato (PC)', fam: 'Técnico', dif: 5,
  temp: '270–300 °C. Prusa 270–275 °C. **Por encima de 300 °C se debe reemplazar la boquilla de latón** (especificación Gen4).',
  cama: '100–110 °C. Prusa indica 100–115 °C, pero **el máximo de la cama de la BIG-Meter es 110 °C** según las especificaciones Gen4.',
  boq: 'Latón hasta 300 °C; acero endurecido o de alta temperatura por encima.',
  vel: '30–60 mm/s {ACP}.',
  secado: '75 °C durante 6 h (Polymaker PolyMax PC).',
  vent: 'Ventilador apagado o muy bajo; cerramiento cerrado. Filtrado de aire recomendado {OPC}.',
  adh: 'PEI caliente; en piezas grandes, adhesivo.',
  prob: 'Deformación fuerte en piezas grandes; se despega de la cama; requiere cámara caliente.',
  apps: 'Piezas con alta resistencia mecánica y térmica.',
  fuente: 'Prusa Material Table; Polymaker PolyMax PC; Modix Tech Specs Gen4.',
  nota: 'Material exigente para una cama de 1 m: hacer primero pruebas pequeñas. La cama no alcanza la temperatura que algunos fabricantes piden.'
});

MDX.material({
  id: 'cf', n: 'Compuestos con fibra de carbono (PLA-CF, PETG-CF, PA-CF)', fam: 'Compuesto abrasivo', dif: 4,
  temp: 'La del polímero base más 0–10 °C; Prusa indica 240–285 °C para compuestos.',
  cama: 'La del polímero base (Prusa 70–110 °C).',
  boq: '**Obligatorio acero endurecido** (u otra boquilla resistente al desgaste). Diámetro de 0,6 mm o mayor recomendado {ACP}.',
  vel: 'Similar al polímero base; flujo moderado.',
  secado: 'Según el polímero base; PA-CF 100 °C durante 8 h (Polymaker).',
  vent: 'Según el polímero base. Las fibras generan polvo al lijar: usar protección respiratoria.',
  adh: 'Según el polímero base.',
  prob: 'Desgasta en pocas horas una boquilla de latón; atascos con boquillas pequeñas.',
  apps: 'Piezas rígidas y livianas, plantillas de montaje, soportes.',
  fuente: 'Prusa Composite materials; Polymaker brochure 2024; Modix Tech Specs Gen4 (compuestos soportados).',
  nota: 'Modix sugiere dedicar un conjunto de fusión completo (heat-break, bloque y boquilla) a filamentos abrasivos.'
});

MDX.material({
  id: 'gf', n: 'Compuestos con fibra de vidrio (PETG-GF, PA-GF)', fam: 'Compuesto abrasivo', dif: 4,
  temp: 'La del polímero base; Prusa 240–285 °C para compuestos.',
  cama: 'La del polímero base.',
  boq: '**Obligatorio acero endurecido.** Diámetro de 0,6 mm o mayor recomendado {ACP}.',
  vel: 'Similar al polímero base.',
  secado: 'Según el polímero base; PA-GF 100 °C durante 8 h (Polymaker).',
  vent: 'Según el polímero base.',
  adh: 'Según el polímero base.',
  prob: 'Abrasión de la boquilla y del engranaje del extrusor.',
  apps: 'Piezas estructurales con buena estabilidad dimensional.',
  fuente: 'Prusa Composite materials; Polymaker brochure 2024.',
  nota: 'Revisar el desgaste de la boquilla con más frecuencia que con filamentos sin carga.'
});

MDX.material({
  id: 'soporte-pla', n: 'PLA como soporte de PETG (IDEX)', fam: 'Soporte', dif: 3,
  temp: 'PLA 200 °C en T1 con PETG 240 °C en T0 (ejemplo de Modix).',
  cama: '70 °C (ejemplo de Modix para la combinación).',
  boq: 'Latón 0,4 mm en ambos cabezales.',
  vel: 'Según el perfil `Meter_0.4_PLA+PETG` de Modix.',
  secado: 'Según cada material.',
  vent: 'Según el PETG.',
  adh: 'El PLA y el PETG se adhieren poco entre sí: por eso el soporte se separa limpio.',
  prob: 'Cambios de herramienta lentos (unos 30 s cada uno); goteo del cabezal en espera si no baja su temperatura.',
  apps: 'Capas de interfaz del soporte de piezas de PETG con fondo liso.',
  fuente: 'Modix V4 IDEX – PETG + PLA as Support.',
  nota: 'Combinación documentada por Modix para la V4. Ver capítulo 14.'
});

MDX.material({
  id: 'soluble-modix', n: 'Modix Advanced Support (soluble)', fam: 'Soporte soluble', dif: 4,
  temp: '200–220 °C (Modix).',
  cama: '50–80 °C (Modix).',
  boq: 'Latón 0,4 mm.',
  vel: '20–80 mm/s (Modix); con el perfil soluble, soporte a 50 mm/s como máximo y velocidad volumétrica máxima de 3,5 mm³/s.',
  secado: '4–5 h a 40 °C, aunque el rollo sea nuevo (Modix).',
  vent: 'Según el material principal. Enfriar la boquilla cuando está estacionada.',
  adh: 'Distancia de contacto Z 0 mm con el material principal.',
  prob: 'Muy higroscópico: se degrada con la humedad del ambiente; se carameliza si queda caliente en la boquilla.',
  apps: 'Soporte de geometrías internas que no se pueden retirar a mano.',
  fuente: 'Modix V4 IDEX – PETG + Water Soluble support.',
  nota: 'Guardar sellado con gel de sílice. Disolver con equipo de protección personal según el capítulo 14.'
});

MDX.material({
  id: 'pva', n: 'PVA (soluble en agua)', fam: 'Soporte soluble', dif: 4,
  temp: '170–220 °C (Modix).',
  cama: '50–60 °C (Modix).',
  boq: 'Latón 0,4 mm.',
  vel: '20–50 mm/s (Modix).',
  secado: 'Obligatorio, según la ficha del fabricante {VERIFICAR}.',
  vent: 'Según el material principal.',
  adh: 'Adecuado con PLA.',
  prob: 'Absorbe humedad muy rápido; se degrada si permanece caliente en la boquilla.',
  apps: 'Soporte soluble para PLA.',
  fuente: 'Modix V4 IDEX – PETG + Water Soluble support (tabla de materiales solubles).',
  nota: 'Rango de temperatura bajo: compatible sobre todo con PLA.'
});

MDX.material({
  id: 'bvoh', n: 'BVOH (soluble en agua)', fam: 'Soporte soluble', dif: 4,
  temp: '200–230 °C (Modix).',
  cama: '50–80 °C (Modix).',
  boq: 'Latón 0,4 mm.',
  vel: '20–50 mm/s (Modix).',
  secado: 'Obligatorio, según la ficha del fabricante {VERIFICAR}.',
  vent: 'Según el material principal.',
  adh: 'Compatible con PLA y PETG según el fabricante {VERIFICAR}.',
  prob: 'Muy higroscópico; costo elevado.',
  apps: 'Soporte soluble que se disuelve más rápido que el PVA.',
  fuente: 'Modix V4 IDEX – PETG + Water Soluble support (tabla de materiales solubles).',
  nota: 'Guardar sellado con desecante.'
});
