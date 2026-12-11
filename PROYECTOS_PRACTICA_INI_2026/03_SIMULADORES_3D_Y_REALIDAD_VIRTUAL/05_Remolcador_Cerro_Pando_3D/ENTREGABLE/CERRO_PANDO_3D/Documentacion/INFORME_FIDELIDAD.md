# CERRO PANDO: informe de fidelidad de la reconstrucción 3D

Fecha: 2026-11-25; actualizado el 2026-11-26 (hélice de 2.80 m exacta, alturas de los escapes con la ficha ACP 2026). Herramienta: **Blender 5.0.1** (la versión instalada en el entorno de trabajo), con generación por script bpy.
Los scripts usan solo API disponible desde Blender 4.2 LTS, pero **solo se probaron en 5.0.1**.
Las cifras de este informe salen de `validacion.json`, que se genera en cada ejecución.

## 1. Resumen

| Concepto | Oficial | Modelo (medido en malla, coordenadas del asset) | Criterio |
|---|---|---|---|
| Eslora máxima | 28.90 m | **28.900 m** | Envolvente sobre defensas. Ver §3. |
| Manga | 13.50 m | **13.4997 m** | Envolvente sobre defensas. |
| Calado máximo | 6.18 m | **6.180 m** | Flotación de referencia → canto bajo de skeg y patín. |
| Puntal | 5.17 m | **5.170 m** | Línea base → cubierta en el costado, a media eslora (x = 0). |
| Casco desnudo, sin defensas | n/d | 27.75 × 12.73 m | Estimación derivada del espesor de las defensas. |
| Altura máxima sobre la flotación | n/d | 15.15 m | Tope de la antena del mástil. Estimación del plano. |

En las cotas controladas el error es menor de 1 mm.
- La calibración del casco es automática: cálculo analítico más dos pasadas medidas sobre la malla real.
- El resto de cotas son reconstrucciones proporcionales o estimaciones (§5).

## 2. Fuentes

### Paquete suministrado (`Referencias/`, sin modificar)

| Archivo | Uso |
|---|---|
| `01_Referencias/Oficial_ACP/Remolcadores-CerroPando.pdf` | Ficha ACP, pág. 15/46. Dimensiones, equipos y orientación. Prioridad máxima. |
| `Plano_lateral_oficial_ACP.png` (628 × 338 px) | Perfil oficial. Ver la calibración anisótropa en §3. |
| `Foto_oficial_ACP.jpeg` | Colores, cubierta de proa, cabestrante, guardacalor «PD» de babor. |
| `Ficha_oficial_pagina_completa.png` | Consulta. |
| Fotografías 01 a 04 (MarineTraffic, VesselFinder, esclusas, navegación) | Volumen, chimeneas inclinadas, puente, chigres, defensas, rótulos y asimetrías. |
| `Fotografias_adicionales/05` y `06` (aportadas después por el usuario) | Costado de estribor y **vista de proa** de los escapes. |
| `Fotografias_adicionales/Armon_pruebas_de_mar_2013/` (8 fotos, galería de Astilleros Armon, <https://astillerosarmon.com/media/k2/galleries/676/>, consultada el 2026-11-25) | Pruebas de mar de 2013 desde proa, aletas y costados. **Fuente principal de la forma de los escapes.** |
| `01_Referencias/Oficial_ACP/Ficha_ACP_CERRO_PANDO_2026.pdf` (aportada el 2026-11-26; Illustrator, mayo de 2026) | Mismos datos que la ficha anterior. De ella se extrajeron `Plano_lateral_oficial_ACP_2026.png` (968 × 519 px, el mismo dibujo con 1.54 veces más resolución) y `Foto_oficial_ACP_2026.jpg` (969 × 484 px). Con la foto, y su cámara calibrada, se fijaron las **alturas de los escapes** (§5, §7). |
| `Designer (20).png` (aportada el 2026-11-26; no copiada a `Referencias/`) | **No se usó.** Es un boceto generado con IA (Microsoft Designer) que se declara «sin escala» y «no apto para construcción»; dibuja defensas de neumático y chimeneas rectas que no corresponden al barco. Solo repite las cuatro cotas de la ficha, que el modelo ya cumple. |
| `Fotografias_adicionales/07` | **Otro remolcador** (Isla Barro Colorado). Solo guía del estilo de los escapes; nada más se tomó de él. |

### Fuentes complementarias (`Referencias/Complementarias_gemelo_Cerro_Jefe/`)

| Fuente | Fecha de consulta | Qué aporta |
|---|---|---|
| Astilleros Armon, ficha web «Cerro Pando»: <https://astillerosarmon.com/shipbuilding/tugs/item/676-cerro-pando.html> | 2026-11-25 | Confirma C-723, *Azimuth Tractor Tug*, 2013, LOA 28,90 m y manga 13,50 m. No indica si la manga incluye defensas. |
| ACP, *Tugboat Fleet – Principal Particulars*, pág. 12/46, **CERRO JEFE** (casco 724, mismo astillero y año, mismas dimensiones): <https://pancanal.com/wp-content/uploads/2022/03/CerroJefe.pdf> | 2026-11-25 | Ver los tres puntos siguientes. |

Detalle de la ficha del CERRO JEFE:
- **Plano de perfil** en un ráster isótropo de 1075 × 679 px. Es el mismo dibujo que el del CERRO PANDO: superpuesto tras la calibración del §3, coincide línea a línea.
- **Foto de costado** de alta resolución (3997 × 1933 px).
- Mención de «**2 Kort Nozzles**», que se usa para modelar las toberas.

> **Inferencia declarada.** Los detalles tomados del gemelo son estos: la escala vertical, el trazado fino del perfil, la tobera Kort y el contorno del emblema ACP. Se marcan `[GE]` en `Scripts/cp/params.py`. Todo lo visible en las fotos propias del CERRO PANDO tiene prioridad sobre el gemelo; por ejemplo, las chimeneas (§6).

## 3. Calibración, orientación y criterio de medida

### Hallazgo: el plano oficial está comprimido en vertical

**Escala horizontal (17.99 px/m).** Sale de dos medidas que coinciden:
- las cuadernas, cada 500 mm (0 a 50);
- los extremos de las defensas, x = 49 a 569 px = 28.90 m.

**Escala vertical (≈ 14.81 px/m).** Con la escala horizontal, el calado de 6.18 m no encaja: de la flotación al patín hay 91.5 px, que serían 5.09 m. Cuatro datos independientes coinciden en una escala de unos 14.81 px/m, es decir, un ráster comprimido verticalmente con un factor de **0.823**:
- el calado: flotación → patín = 6.18 m;
- el puntal: 5.17 m;
- la hélice: D = 2.80 m, que ocupa de la línea base al patín;
- la elipse del tambor del chigre, que debería ser un círculo y mide 0.825 de alto respecto a su ancho.

**Confirmación con el gemelo.** El plano del CERRO JEFE es isótropo (29.48 px/m en ambos ejes) y cuadra con todo:
- su cota «**2940**» (línea base → patín) = 86 px = 2.92 m;
- de la flotación al patín = 6.17 m.

Además, en el PDF del gemelo la imagen nativa (proporción 1.583) se muestra estirada a 1.925. La razón entre ambas es 0.822.

**Cómo se trata cada plano:**
- El plano oficial **no se deforma**. Se calibra con escalas separadas X/Z obtenidas de datos oficiales y se coloca así como Image Empty en `00_REFERENCIAS`.
- La lámina `Renders/comparacion_plano_oficial.png` muestra el ráster original intacto y, debajo, su versión calibrada, con el factor indicado.
- El trazado fino se hizo sobre el plano del gemelo, que no necesita corrección.

### Alturas derivadas

| Referencia | Z | Cálculo |
|---|---|---|
| Canto bajo de skeg y patín | −6.18 | Calado máximo. |
| Línea base | −3.24 | −6.18 + 2.94. Calado de trazado ≈ 3.24 m. |
| Cubierta en el costado, a media eslora | +1.93 | −3.24 + 5.17 (puntal). |

### Orientación

- En el plano, la popa está a la izquierda y la proa a la derecha. Se comprobó con los elementos de cada extremo:
  - en popa: paquete de defensas, chigres y skeg;
  - en proa: nombre, cabestrante y propulsores.
- El plano muestra el **costado de estribor**.
- En el asset, +X apunta a proa.
- Los dos propulsores azimutales están bajo el sector de proa (x = 4.10) y el skeg en popa.

### Criterio de eslora y manga

En el plano, el valor 28.90 m solo cuadra con los extremos de las defensas, no con el casco. Por coherencia, la manga de 13.50 m también se toma sobre defensas.

| Medida | Valor |
|---|---|
| Envolvente | 28.90 × 13.50 m |
| Casco desnudo estimado | 27.75 × 12.73 m |

Si la manga oficial fuera de trazado, el casco debería ensancharse ≈ 0.77 m. Para hacerlo basta cambiar el objetivo de la calibración en `defensas.calibrar`.

## 4. Método de construcción

Generador paramétrico, idempotente y en escena limpia: `Scripts/generar_cerro_pando.py` más los módulos de `Scripts/cp/`.

| Módulo | Contenido |
|---|---|
| `casco.py` | Forro por estaciones con secciones superelípticas: n = 4.2 en el centro (pantoque redondo), 1.8 a 2.4 en los extremos. Planta en superelipse (popa ancha n = 3.2, proa n = 2.6). Perfil de crujía trazado del plano: roda lanzada con codillo, pie de roda curvo, quilla y espejo lanzado. Arrufo con el puntal oficial. Amurada con regala redondeada y retranqueo en popa. Cubierta con bombeo. Skeg, quillas de balance y patín. Línea de pintura roja cortada en z = +0.15 (`bisect`). Alojamiento en el fondo para el giro de 360° de las toberas. |
| `defensas.py` | Dos hileras de D 0.45 m alrededor de todo el casco, a las alturas medidas en el plano en 13 secciones. Tercera hilera en la proa. Paquete de popa (dos rollos de D 0.76 y 0.84 m y una hilera intermedia), enrasado lateralmente con las hileras de los costados. Cinchas. |
| `superestructura.py` | Caseta con chaflanes de 0.5 m (el perfil muestra el del mamparo de popa). Bloque bajo de proa. Guardacalores «PD». Pedestal. **Puente panorámico facetado**: tres anillos octogonales, caras inclinadas hacia fuera, **huecos reales** con vidrio rehundido, jambas, puertas laterales con ventanuco, lunas superiores en el chaflán del techo e interior ligero (piso, techo, dos consolas y dos sillas, sugeridos). |
| `equipos.py` | Escapes (ver §5): tramo vertical en bronce desde el guardacalor, tramo a 45° hacia crujía y remate abierto hacia fuera; boca en bisel con interior negro; tubo auxiliar de inox, abrazadera, tirante al techo del puente y riostra. Chigres de popa (bastidor fijo más tambor giratorio con cabo sintético verde, como en la foto 01). Bitas dobles azules con remate amarillo. Cabestrante vertical (tambor D 0.45 m oficial). Gatera de popa con rodillos. Pines de remolque. Gateras tipo Panamá. Contenedor amarillo de proa. |
| `propulsion.py` | Schottel SRP 2020 FP por banda: columna de perfil hidrodinámico, góndola, tobera Kort (perfil aproximado), hélice de 4 palas de paso fijo tipo Ka (punta ancha, propia de hélices en tobera): secciones helicoidales envueltas sobre el cilindro de cada radio, perfil NACA con curvatura, espesor decreciente, sesgo de 10° y esquinas de punta redondeadas; la punta de pala da **D = 2.800 m exactos** (antes la cuerda recta de la punta llegaba a 2.822 m). Carcasa fija y pivote. |
| `detalles.py` | Barandillas (cubierta superior oscura; techo del puente blanca). Escaleras de popa, de proa (ambas bandas) y de acceso al puente. Escala vertical a estribor. Mástil con tres luces de tope de remolque, luces de costado, proyectores, antenas, radar giratorio y bandera de Panamá. Monitor contra incendios, tubería roja, devanaderas. Balsas salvavidas (asimétricas, como en las fotos). Aros salvavidas, portillos, puertas, rejillas y armarios. |
| `rotulos.py` | Ver la lista siguiente. |
| `organizar.py` | Colecciones 00 a 90, raíz `CERRO_PANDO_ROOT` con los datos oficiales como propiedades, Image Empties de referencia, animación de demostración, validación, LOD, colisión y exportación. |

`rotulos.py` genera los rótulos como malla con 4 mm de espesor, a 7 mm de la superficie y ajustados al costado curvo (sin z-fighting ni letras espejadas):
- «CERRO PANDO» en la proa;
- emblema ACP con «CANAL DE PANAMÁ»: la estrella precede al texto en el sentido de lectura de cada banda, como en las fotos;
- emblema pequeño en la caseta;
- «PD» en los guardacalores;
- placas marrones con el nombre en el techo del puente (babor y estribor);
- marcas de calado (5.6 a 7.0 m sobre el canto bajo), marcas «SKEG» y símbolo de propulsor.

El emblema se **calcó de la foto de alta resolución del gemelo**: estrella de contorno con franjas horizontales, contorno guardado en `cp/emblema_acp.json`. No se usa ninguna estrella genérica. No se rotulan HP-8132 ni el número de casco, porque no hay evidencia de que estén pintados.

### Materiales

Todos son Principled BSDF:
- azul marino, rojo antiincrustante, caucho negro mate, blanco, gris de cubierta antideslizante y gris de equipos;
- rojo contraincendios, amarillo, inox con tinte térmico y hollín, bronce de hélice;
- vidrio gris verdoso semitransparente.

Las variaciones (casco, caucho, cubierta, escapes y bandera) se hornean a texturas JPG enlosables en `Texturas/`, generadas con numpy dentro de Blender. Los relieves de ruido solo se usan en render y no se exportan.

## 5. Estimaciones y decisiones (no documentadas oficialmente)

Etiquetas de procedencia: `[OF]` dato oficial, `[PL]` plano calibrado, `[FO]` fotos, `[GE]` gemelo, `[ES]` estimación.

| Elemento | Valor adoptado | Procedencia |
|---|---|---|
| Planta del casco (forma de regala) | Superelipse; manga máxima en x = −0.5 | [ES] ajustada a la foto 01 |
| Secciones transversales y pantoque | Superelipse n(x) | [ES]; no hay plano de formas |
| Perfil de roda, quilla, espejo y skeg | Trazado del plano | [PL] |
| Arrufo y regala (incluida la amurada baja junto a los chigres) | Tabla `ARRUFO`/`REGALA` | [PL] |
| Espesor del skeg | 0.42 m | [ES] |
| Patín de propulsores | Perfil del plano; situado en crujía | [PL] perfil / [ES] posición transversal |
| Propulsores | x 4.10, y ±2.85, eje z −4.62; tobera R ext 1.56 × L 1.40 m; 4 palas tipo Ka (relación de áreas ≈ 0.67); paso/D ≈ 0.95; D en la punta 2.800 m | [PL] x y altura / [OF] D / [ES] resto |
| Alojamiento del fondo para las toberas | z −2.92, radio 2.35 m | [ES]; necesario para el giro de 360° |
| Hileras de defensas | Alturas en 13 secciones; D 0.45 m | [PL] |
| Paquete de popa | 2 rollos gruesos más 3 hileras finas | [PL] + [FO] foto 01 y foto del gemelo |
| Caseta | x −3.0 a 8.2, techo 5.0 m, chaflán 0.5 | [PL] |
| Caseta, semimanga | 4.2 m (pasillo lateral ≈ 1 m) | [ES] de la foto 01 |
| Bloque bajo de proa | x 8.2 a 9.45, techo 4.35 | [ES] interpretación del perfil y de las fotos |
| Puente | Anillos en z 6.20 / 8.85 / 9.55 m; longitudes del perfil | [PL] |
| Puente, anchos | Semianchos 2.25 / 2.85 / 2.25 m y chaflanes de esquina | [ES] de las fotos 01 a 03 |
| Ventanas del costado del puente | Ventana, ventana, puerta, ventana (de popa a proa) | [PL] + [FO] |
| Ventanas del frente, de popa y lunas superiores | — | [FO] |
| Guardacalores PD | x 4.6 a 6.3, z hasta 6.40, y 2.95 a 4.25 | [PL] perfil / [ES] ancho |
| Escapes (chimeneas) | Simétricos, base en x 5.55, y ±3.45, z 6.40; D 0.66 m. Tramo vertical (bronce) hasta 7.45 m; tramo recto a 45° hacia crujía hasta 10.10 m, a 0.8 m de crujía (no se cruzan); remate de 1.33 m abierto 30° hacia fuera; boca centrada a ≈ 11.25 m, corte vertical que mira hacia fuera (óvalo negro de 2 D = 1.32 m, de z 10.6 a 11.9); codos vivos (R 0.18 m). Tubo auxiliar de inox vertical a proa (tope ≈ 10.4 m), tirante al techo del puente y riostra | [FO] forma: galería Armon 2013, fotos 05 y 06 (±5°) / [OF] alturas: foto de la ficha ACP 2026 con cámara calibrada (±0.1 m) |
| Chigres | x −5.45 lado a lado (y ±1.85); brida D 1.9 m | [PL] x y brida / [ES] disposición transversal y lado del motor |
| Cabestrante | x 11.85 en crujía | [OF] tambor / [ES] posición exacta |
| Monitor contra incendios, balsas, aros, devanaderas | Posiciones de las fotos | [FO]/[ES] |
| Mástil y luces | x 2.35, tope 13.55 m, tres luces de tope | [PL] |
| Radar | Antena abierta de 2.2 m | [ES] |
| Rótulos | Posición de las fotos y del plano; tipografía Arial Bold (Italic en el nombre de proa) | [FO]; tipografía real no identificada [ES] |
| Interior del puente | Piso, techo, consolas y sillas | [ES] sugerido; sin controles reales |

## 6. Diferencias conocidas y partes no verificadas

1. **Escapes (chimeneas), rehechos con las fotos de la galería de Armon.** El plano oficial de 2013 y las fotos del gemelo los muestran verticales. Las fotos del CERRO PANDO muestran otra forma, que se reprodujo:
   - **De proa:** forman una «Λ» con los remates vueltos hacia fuera; no se cruzan.
   - **De costado:** cada tubo se ve vertical, con la boca negra ovalada arriba.
   - **Desde la banda contraria:** se ve el dorso dorado del remate.
   - **Alturas (2026-11-26):** medidas sobre la foto oficial de la ficha ACP 2026 con cámara calibrada (§7). La boca bajó ≈ 1 m respecto a la primera versión.
   - **Estimaciones restantes:** ángulos (±5°), altura del primer codo (±0.25 m), posible avance hacia proa del tramo inclinado (§7) y forma exacta del corte.
   - **Vistas de comparación:** `Renders/render_frente_chimeneas.png`, `Renders/render_tres_cuartos_chimeneas.png` y `Renders/comparacion_escapes.png`.
   - Vista de comparación: `Renders/render_frente_chimeneas.png`.
2. **Altura de «CANAL DE PANAMÁ» en la amurada.** El plano la sitúa unos 0.25 m bajo la regala. Las fotos la muestran centrada en la banda azul. Se siguió la foto.
3. **Forma en planta y secciones del casco.** No hay plano de formas ni de cuadernas. La silueta lateral coincide con el plano; la planta es un ajuste visual.
4. **Anchos** de la caseta, del puente, de los guardacalores y de la separación transversal de los propulsores: estimados.
5. **Propulsores.** No se verificaron el número de palas, el perfil de la tobera, la longitud de la góndola ni la posición transversal del patín.
6. **Equipos.** Son aproximaciones fieles a su función, no reproducciones de catálogo Ibercisa:
   - la disposición de los chigres (lado a lado) y el lado del motor hidráulico;
   - la geometría de la gatera de popa y de los pines;
   - la función del contenedor amarillo de proa.
7. **Rótulos.** Se omitieron rótulos pequeños ilegibles, como «ESTACIÓN DE INCENDIO Nº 2» o las señales de seguridad.
8. **Desgaste.** Es sutil y procedural: variación de pintura, rozaduras en el caucho y hollín en las bocas. No hay óxido.

## 7. Comparaciones

### Plano de perfil

- `Renders/comparacion_plano_gemelo.png`: render ortográfico de estribor a 29.48 px/m, con las líneas del plano en rojo, sin deformar.
- `Renders/comparacion_plano_oficial.png`: plano oficial original y calibrado.
- `Renders/comparacion_plano_oficial_2026.png`: el mismo plano de la ficha ACP 2026 (968 × 519 px), también comprimido en vertical (0.827). Calibración: 27.99 px/m en X (defensas, 28.90 m) y 23.14 px/m en Z (flotación → canto bajo del patín, 6.18 m; la cota «2940» lo confirma con ±1 px).

Coinciden en el dibujo: roda y pie de roda, espejo y skeg, línea base y patín, hileras de defensas y paquete de popa, regala (incluida la parte baja junto a los chigres), caseta (mamparo de popa y chaflán), portillos, puerta, ventanas y anillos del puente, techo, mástil y luces, guardacalor y posición longitudinal de los chigres.

Diferencias visibles:
- la chimenea (punto 1 del §6);
- la altura del texto (punto 2 del §6);
- detalles menores de barandillas y escaleras de la cubierta superior.

No se declara un porcentaje de precisión.

### Foto oficial de la ficha ACP 2026 (cámara calibrada)

Costado de babor casi perpendicular, la mejor foto disponible para medir alturas. Cámara pinhole ajustada por Levenberg-Marquardt a **13 puntos de control** (letras de «CERRO PANDO» y «CANAL DE PANAMÁ», emblema, gateras de proa y popa, portillos y puerta de la caseta, guardacalor, placa del puente): cámara a 32 m del costado y 3.3 m sobre el agua, 58° de campo, **error medio 7.8 px (≈ 0.26 m)**.

Resultado:
- Coinciden el casco, las defensas, los rótulos, la caseta, el puente, el mástil y la bandera.
- **Escapes corregidos.** La boca negra quedaba entre z 11.0 y 12.94 m; en la foto va de 10.53 a 11.89 m (≈ 1 m más baja y más corta). La foto Armon 04 da la misma diferencia. Se bajó el primer codo a 7.45 m, se acortó el remate a 1.33 m y el corte pasó a vertical; ángulos y separación se mantienen, así que la «Λ» de proa no cambia. Tras la corrección, la boca se proyecta en v 81–124 px (foto 83–123) y el tope del tubo auxiliar en 109.6 px (foto 110). La foto 01 y la foto 06 también coinciden.
- **Diferencias pendientes, menores:** la puerta de la caseta tiene en la foto el dintel ≈ 0.45 m más alto (brazola alta); el texto pequeño «CANAL DE PANAMÁ» de la caseta va, en el barco real, encima del portillo de popa, sin tocarlo; y en la foto el tubo del escape no se desplaza hacia crujía al subir, lo que sugiere que el tramo inclinado también avanza hacia proa (≈ 0.6 m). Esto último no se modeló, por falta de una vista que lo confirme.

### Fotografía 01

`Renders/comparacion_foto01.png` muestra la foto, el modelo y un fundido de ambos. La cámara se estimó por correspondencias (`Scripts/cp/camara_foto01.json`):
- 8 puntos: placa de nombre, guardacalor PD, tope del mástil, gatera, estrella ACP y roda;
- distancia focal libre y elevación fijada en 10°, deducida de la separación aparente entre la regala cercana y la lejana;
- error medio de 10.3 px en una imagen de 800 px.

Un PnP libre converge a una elevación de ≈ 3° (8 px), pero no reproduce la cubierta visible. Por eso se descartó.

Resultado:
- **Coinciden** el puente, los guardacalores, las chimeneas, la caseta, las bitas y el contorno de proa y popa.
- **Error de cámara:** el render no lleva agua, así que el casco rojo bajo la flotación queda a la vista. Esto agranda la silueta del casco en la comparación.
- **Diferencias propias del modelo:** proporciones finas de la caseta y la disposición de los chigres. No se pueden atribuir con certeza al modelo o a la cámara.

### Otras vistas

Se renderizaron vistas ortográficas y en perspectiva (estudio neutro, sin agua):
- ortográficas: costados de babor y estribor, proa, popa, superior e inferior;
- en perspectiva: tres cuartos desde proa y desde popa, detalle del puente, casco inferior con propulsión, chigres de popa, y escapes de frente y en tres cuartos (como las fotos 06 y Armon 03);
- comparación de los escapes con las fotos reales: `Renders/comparacion_escapes.png`;
- hoja resumen: `Renders/lamina_vistas.jpg`.

## 8. Pruebas realizadas (última ejecución; ver `validacion.json`)

- **Generación:** `GENERAR_MODELO_WINDOWS.bat` completo (modelo, exportaciones, LOD, renders y láminas) terminó con **código de salida 0** (37 s en la primera prueba; 171 s en la última, con una vista más y la máquina cargada). Sin argumentos encontró Blender 5.0.1 en la ruta estándar.
- **Integridad de 44 mallas:** 0 caras degeneradas, 0 vértices sueltos y 0 caras duplicadas. Las aristas abiertas son intencionadas (barandillas, vidrios, rótulos y superficies del forro y la cubierta).
- **Reapertura del `.blend` maestro:** abre sin errores, con 0 imágenes sin datos (todas empaquetadas) y rutas relativas.
- **Reimportación de GLB y FBX en una escena limpia:** 44 mallas, 28 materiales y 5 texturas; 28.900 × 13.500 m; z de −6.18 a +15.15; proa en +X.

### Triángulos

| Versión | Triángulos | Objetivo del prompt |
|---|---|---|
| Maestro | ≈ 197 900 (las dos hélices nuevas suman ≈ 15 000) | — |
| LOD0 | ≈ 153 500 | 80 k a 180 k |
| LOD1 | ≈ 48 700 | 25 k a 60 k |
| LOD2 | ≈ 15 600 | 8 k a 20 k; sin barandillas, interior, rótulos ni detalles finos |

### Colisión

10 cascos convexos, `UCX_Cerro_Pando_00` a `_09`:
- casco con defensas;
- skeg;
- caseta;
- puente;
- 2 chimeneas;
- 2 propulsores;
- patín;
- mástil.

Ocultos en render y exportados aparte.

## 9. Lista de control (`CONTROL_DE_CALIDAD.md`)

**Escala y orientación**
- [x] Eslora 28.90 m y manga 13.50 m, con el criterio documentado (§3).
- [x] Puntal 5.17 m y calado 6.18 m, bien interpretados.
- [x] Dos azimutales tractor de 2.80 m bajo el sector de proa.
- [x] Dos chigres en popa y un cabestrante vertical en proa.
- [x] Perfil con popa a la izquierda y proa a la derecha, comparado en ortográfica a escala.

**Fidelidad visual**
- [x] Casco ancho, redondeado y continuo, con apéndices. Formas estimadas (§5).
- [x] Defensas negras en varias hileras.
- [x] Puente panorámico facetado, con ventanas y marcos proporcionados.
- [x] Dos chimeneas inclinadas, bases PD, mástil y techo.
- [x] Chigres, cabestrante, aros, escaleras, pasamanos, tuberías y monitor coherentes con las fotos. Algunas posiciones son estimadas.
- [x] Azul marino, blanco, negro y rojo en la obra viva; materiales PBR.
- [x] «CERRO PANDO» y «CANAL DE PANAMÁ» legibles; emblema calcado; sin marcas de agua.
- [x] Vistas de ambos costados, proa, popa, superior, inferior y perspectivas.

**Integridad y archivos**
- [x] `.blend` editable que abre sin errores, con los recursos empaquetados.
- [x] Piezas móviles separadas, pivotes y raíz funcionales.
- [x] Script reproducible y lanzador; prueba y versión de Blender informadas.
- [x] GLB y FBX comprobados.
- [x] LOD y colisión simplificada.
- [x] El informe distingue datos oficiales, estimaciones y partes no verificadas.
- [x] ZIP final extraíble, verificado en §10.

## 10. Entrega

`D:\remolcador\CERRO_PANDO_3D.zip` contiene la carpeta completa `CERRO_PANDO_3D/`. Su verificación (extracción en una carpeta temporal, archivos no vacíos y ausencia de rutas absolutas en los `.blend`) se registra en `Documentacion/verificacion_zip.txt`.

## 11. Límites

Con una ficha lateral y fotografías no se puede garantizar una réplica de ingeniería exacta. Faltan los planos de formas, de cuadernas y de disposición general, las cotas de la superestructura y los detalles de los equipos.

El modelo es una aproximación razonada, trazable y corregible. No sirve como plano de construcción, certificación, mantenimiento ni simulación hidrodinámica.
