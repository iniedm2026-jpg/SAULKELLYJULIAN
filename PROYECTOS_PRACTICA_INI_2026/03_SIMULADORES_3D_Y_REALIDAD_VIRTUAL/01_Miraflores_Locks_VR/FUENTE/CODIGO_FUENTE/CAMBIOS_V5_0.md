# MIRAFLORES LOCKS SIMULATOR 5.0 · Pacific Living World (24-11-2026)

La 5.0 está en `MIRAFLORES_JUEGO_V5.0`. Es una copia de la 4.3 con control de versiones: la etiqueta `base-v4.3` marca el punto de partida y hay un commit por fase (`git log`). La 4.3 sigue intacta en `MIRAFLORES_JUEGO_V4.3` y en `MIRAFLORES_LOCKS_SIMULATOR_V4.3.zip`.

**Lo que no se tocó (requisito «prohibido reducir resolución»):** el renderizador, la resolución interna y los niveles de calidad (Bajo 0,75 · Medio 1,0 · Alto 1,0 · Ultra 1,25), las sombras de 4096 px, el MSAA de 4 muestras, la anisotropía 8, el posproceso con bloom, la distancia de visión y la resolución de las texturas. La geometría del terreno **aumentó** de resolución (parches de 3 m). Medidas en `Documentacion/PRUEBAS_V5_0.md` (GFX-01).

Comparaciones con la misma cámara en las dos versiones: `Capturas_V5_0/antes_despues/LAMINA_*.jpg`.

## Fase 1 · Diagnóstico automático (herramienta interna, no visible para el jugador)

`pruebas/diagnostico.mjs` revisa todo el mapa, no una muestra:
- tierra que asoma dentro del agua;
- edificios enterrados o flotando respecto del relieve (terreno sobre el piso dentro de la huella o en una franja de 1,5 m);
- rutas de los buques con el casco sobre el fondo (eje y bordes, con la manga y el calado de cada tipo);
- calles sin puente que cruzan agua.

| Indicador | V4.3 (inicio de la V5.0) | V5.0 final |
|---|---|---|
| Celdas de tierra dentro del agua | 2080 | 2 (una laguna pequeña al borde de los datos) |
| Puntos de ruta obstruidos (6 rutas) | 37 + 15 + 39 + 7 + 8 + 8 | 0 en las 6 rutas, ahora de hasta 10,6 km |
| Edificios enterrados | 370 de 398 con la métrica inicial (que medía la pendiente) | 23 de 3935 con la métrica corregida (casi todos en el sector Pacífico, con malla de 25 m) |

Resultados: `Documentacion/pruebas_v5_0/diagnostico_inicial.json` y `diag2.json` … `diag8.json`.

## Fase 2 · Errores visuales (capturas 01 a 08)

### Capturas 01 y 04 · Cocolí: compuertas sin entorno de concreto y terreno que corta las estructuras
**Causa.** La malla del terreno tenía triángulos de 13 a 17 m en Cocolí y las estructuras eran caras sueltas (una sola cara por muro). El césped subía y bajaba entre las caras, cortaba los nichos y dejaba las compuertas «en el aire».
**Solución (geometría corregida, no oculta):**
- `cocoli.js` describe el complejo como un **plan de sólidos y cavidades**: muros de 8 m, monolitos de las cabezas, bordes de las tinas, cámaras, nichos y tinas. Construcción, relieve, calles, colisiones y agua usan el mismo plan.
- `cocoli_build.js` genera desde el plan:
  - cubiertas;
  - fondos;
  - una sola cara vertical entre celdas vecinas, de la superficie baja a la alta.
- Resultado: sin paredes delgadas, huecos, superficies dobles ni parpadeo.
- Los nichos son cajones de concreto inundados, con fondo, paredes y baranda amarilla. Las compuertas ruedan dentro de ellos.
- El terreno se hunde bajo las cavidades y queda 1 m bajo las cubiertas, así que toda transición ocurre dentro del concreto.
- Parche de terreno de **3 m** sobre todo Cocolí, cosido a la malla general sin grietas, con faldón.
- La plataforma exterior baja en taludes de 40 m antes de cada cabeza intermedia. Los muros conservan su cota y muestran su cara de concreto.
- La primera fila de tinas deja libre el nicho (muesca según OSM 819667747). En la 4.3 los nichos invadían las tinas.
- Canal sur con taludes proporcionales a la altura. Ya no hay acantilado junto al final de los muros.
- Torre de Cocolí apoyada en el terreno, con zócalo.
- Camionetas y personal sobre la cubierta del muro oeste.
- El jugador flota y se rescata en cámaras, nichos y tinas con su nivel real.

### Captura 05 · Tierra indebida en el agua
**Causas:**
- huecos estrechos en la máscara de agua de OSM;
- una franja de tierra de 20 m bajo los muros guía centrales de Miraflores;
- el polígono del mar empezaba 30 m al sur de los muros;
- la plataforma de Cocolí invadía el canal de acceso y la laguna del este;
- lagunas cortadas en el borde de la región de datos;
- paredes verticales de tierra entre cuerpos de agua de distinta cota.

**Solución (`site.js`, `terrain.js`):**
- relleno de huecos estrechos (1010 celdas), sin tocar islas reales, calles ni edificios;
- lecho de la aproximación junto a los muros guía;
- salida sur completada con mar;
- el agua de la máscara manda fuera de los sólidos de Cocolí;
- recorte de lagunas en el borde;
- **diques con taludes** entre cuerpos de distinta cota.

### Captura 06 · Edificios enterrados
**Causa.** El edificio iba de la cota más baja de su huella a la más alta más su altura, sobre la ladera sin nivelar. El terreno cortaba la fachada en diagonal.
**Solución:**
- **Plataforma nivelada** bajo cada edificio de OSM: la mediana de su cota, fundida con la ladera en 12 m.
- El piso apoya en la plataforma, con zócalo de concreto hasta el punto más bajo (8 m como máximo).
- Las fachadas se texturan desde el piso: las ventanas ya no quedan cortadas.
- Segundo parche de terreno de 3 m sobre todo el núcleo de Miraflores (antes, 9 m de paso norte-sur).

### Capturas 07 y 08 · Mapa general y niebla
- Neblina más ligera (0,00023 → 0,00017) que además se aclara con la altura de la cámara. A ras de suelo la atmósfera es casi la misma.
- El borde de la cobertura satelital se funde en 250 m con un mosaico de bosque, claros, manglar y zonas urbanas.
- El anillo lejano usa el mismo mosaico: ya no se ve el círculo oscuro.
- Sector Pacífico completo (fase 4).

## Fase 3 · Modelos

- **Remolcador (captura 02, referencia 10).** Modelo genérico de ~32 × 12 m, sin logotipos y con nombre ficticio:
  - casco por secciones con arrufo pronunciado hacia la proa y pantoque redondeado;
  - obra viva oscura y franja blanca;
  - defensa cilíndrica de caucho en la regala, defensa gruesa a proa y defensa a popa;
  - caseta con ventanas, cubierta superior con baranda y escaleras exteriores;
  - puente de gobierno con ventanas corridas y parteluces, y techo con visera;
  - chimeneas gemelas, mástil con radar, antenas, domo y luces de navegación;
  - chigres, bitas y aros salvavidas.
  
  En movimiento: balanceo, cabeceo y asiento según la velocidad, más estela y bigote de proa. **Evasión:** no atraviesa cascos, rodea al buque si el canal lo permite, espera si no, y se mantiene en el agua. Sonido de motor 3D.
- **Buques (captura 03):**
  - acomodación por pisos de 2,9 m con **una** fila de ventanas cada uno (antes, cuadrícula de oficina);
  - pasillos exteriores con barandas y pisos superiores retranqueados;
  - puerta, escaleras exteriores en zigzag y botes salvavidas en pescantes;
  - puente con ventanas corridas, parteluces y alerones abiertos hasta el costado, con ménsulas;
  - techo con visera, mástil de radar, dos radares, antenas, domos y luces;
  - chimenea perfilada e inclinada, con banda de color y tubos de escape.
  
  En los portacontenedores se añadieron puentes de trincaje, rompeolas, palo de proa y molinetes. Hay variedad de colores de casco, 30 nombres ficticios sin repetición y número de pisos variable. No copia un buque concreto.
- **Locomotora (referencia 09).** Sigue la silueta de la referencia:
  - bastidor profundo con extremos inclinados;
  - bogíes con cajas de grasa, resortes y caja de la cremallera;
  - **cabina central alta** con puerta y ventana de esquinas redondeadas;
  - capós achaflanados con rejillas en grupos de tres;
  - casetas de los cabrestantes en los extremos, con alero, salida del cable y faro;
  - escaleras en los extremos y bajo la puerta, barandas, topes y enganche.
  
  **Las ruedas giran** con el avance. La placa muestra solo el número.

## Fase 4 · Sector Pacífico (hasta el Puente de las Américas)

- **Datos abiertos nuevos:** `herramientas/descargar_pacifico.py` descarga 24 teselas de relieve y un extracto OSM del 24-11-2026. `herramientas/datos_pacifico.py` genera `src/world/data/pacifico.js` con:
  - relieve de 25 m con batimetría;
  - mar de 10 m derivado de la **línea de costa** de OSM, por votos a cada lado de la costa;
  - 2748 calles, 3527 edificios del corredor y 94 rascacielos;
  - 68 grúas, 190 muelles y rompeolas;
  - el eje del puente y 43 topónimos.
- **Terreno.**
  - Malla propia al sur de z = 4500, cosida a la malla general.
  - El anillo lejano se funde con ella.
  - Coloración urbana según la densidad de edificios.
- **Agua.** El canal sigue desde Miraflores y Cocolí, se une y pasa por Balboa y bajo el puente hasta la bahía. Sustituye al cauce recto de la 4.2, que terminaba sobre el bosque.
- **Puente de las Américas.** Arco de dos costillas en celosía, con péndolas y montantes:
  - vano principal de 344 m centrado en el cruce del canal;
  - clave a ~117 m;
  - tablero con rasante de hasta ~64 m, asfalto, barrera, marcas, barandas y faroles;
  - celosía bajo el tablero, pilas de acero sobre zapatas y brazos en voladizo.
  
  Modelo de contexto: no es caminable.
- **Otros elementos.**
  - Puerto de Balboa: grúas pórtico en las posiciones de OSM, orientadas al agua, y patio de contenedores.
  - Muelles, rompeolas, calles, edificios con plataforma, rascacielos y 7 buques fondeados en la bahía.
- **Tráfico marítimo.**
  - Los buques de Miraflores y Cocolí llegan y salen por el canal del Pacífico, a lo largo de un eje calculado sobre la máscara de agua.
  - Los que llegan aparecen ~500 m antes del punto de la 4.3, así que el tiempo de tránsito no cambia.
  - Los que salen pasan bajo el puente.
  - El grupo de buques de Miraflores pasa de 8 a 10.

## Fase 5 y 6 · Física y mundo vivo

- **Tráfico vehicular** (`src/sim/traffic.js`).
  - **47 vehículos de 6 tipos** (sedán, SUV, camioneta, furgón, bus y camión), instanciados, con ruedas que giran y luces.
  - Recorren 947 tramos de calles OSM y el tablero del puente, por el carril derecho.
  - Ajustan la velocidad a la clase de vía y la curvatura, y mantienen distancia con el de delante.
  - **Se detienen ante el jugador** y lo empujan como obstáculo: nunca lo atraviesan.
- **Aves** (`src/sim/birds.js`). 40 aves en tres mallas instanciadas:
  - zopilotes en térmicas sobre las lomas;
  - fragatas altas sobre el canal;
  - pelícanos en fila sobre el agua;
  - garzas entre orillas.
  
  Alternan aleteo y planeo; las bandadas derivan.
- **Viento.** La vegetación (copas, hojas y palmas) se mueve en el sombreador de vértices, con fase por ejemplar y ráfagas lentas.
- **NPC.**
  - Cinco bancas en la explanada, donde los visitantes se sientan y se levantan.
  - Siguen pasear, mirar el buque, tomar fotos, señalar y conversar.
  - Más visitantes en la explanada (59 → 63 NPC).
  - **Separación mínima de 0,62 m** entre NPC, también quietos y dentro de su zona: la lámina 11 mostró dos trabajadores superpuestos.
  - Altura y complexión variables, calzado, y gorras en parte de los visitantes.
- **Ropa del personal (referencias 11 a 14):**
  - cascos blancos, amarillos, anaranjados, rojos o azules, sin funciones por color;
  - pantalón azul de trabajo y botas;
  - camisetas blancas, azules o amarillas, o camisa celeste de botones con dos bolsillos;
  - chaleco reflectante en parte del personal;
  - **distintivo ficticio:** placa blanca lisa, sin texto, logotipos, parches ni credenciales.
- **Física del personaje:** sin cambios de diseño (cápsula, gravedad, escalón, pendiente máxima, subpasos y rescates). La V5.0 añade:
  - colisión con vehículos;
  - suelo de concreto en Cocolí;
  - bancas;
  - nivel de agua en las cavidades de Cocolí.

## Fase 7 · Minimapa GPS e interfaz

- **Minimapa** (abajo a la derecha, `src/ui/minimapa.js`).
  - Mapa base prerrenderizado (110 ms): relieve sombreado, cobertura, agua, esclusas, Cocolí, calles, vías férreas, edificios y puente.
  - Muestra posición y rumbo con cono de visión, zona actual, coordenadas del mundo virtual y rumbo en grados.
  - Dibuja los buques, los destinos públicos y la escala.
  - **Norte arriba** (norte geográfico) o **rumbo arriba** (N); zoom (+ / − y botones); tamaño pequeño, mediano o grande; se oculta desde Configuración o con H.
- **Mapa completo (M).** Se arrastra para moverse y la rueda acerca. Clic en un destino lo marca como objetivo, con línea y distancia en el minimapa. Incluye leyenda y topónimos.
- **Sin rutas restringidas.** Solo calles OSM públicas y destinos públicos. «Vistas de referencia» sigue fuera del menú.
- **Transiciones:**
  - fundido breve entre cámaras;
  - el HUD, la pausa y los paneles entran con animación;
  - los botones del menú de pausa tienen subrayado animado, resaltado y pulsación;
  - el minimapa aparece y desaparece con transición.
- **Reducir movimiento de cámara** (Configuración): fundidos en lugar de vuelos de cámara y sin animaciones largas. La sensibilidad del ratón sigue en Controles.

## Fase 8 · Sonido

- **Cuatro categorías** con volumen propio: **ambiente, efectos, voces y música**. Los subcanales internos se mantienen para las mediciones.
- **Nuevos sonidos:**
  - motores de los 3 vehículos cercanos;
  - **cantos de aves ocasionales:** 5 variantes que no se repiten seguidas, a intervalos aleatorios de 12 a ~90 s, en 3D desde un ave o la vegetación cercana;
  - **música original** generativa para el menú y la pausa.
- Todo sigue siendo síntesis propia: `Documentacion/audio_licenses.csv`.

## Archivos principales

- **Nuevos:**
  - `src/world/sector_pacifico.js`, `src/world/data/pacifico.js`;
  - `src/sim/traffic.js`, `src/sim/birds.js`, `src/ui/minimapa.js`;
  - `herramientas/descargar_pacifico.py`, `herramientas/datos_pacifico.py`, `herramientas/lamina_v50.py`;
  - `pruebas/diagnostico.mjs`, `pruebas/prueba_v5.mjs`.
- **Modificados:**
  - `cocoli.js`, `cocoli_build.js`, `terrain.js`, `site.js`, `water.js`, `buildings.js`, `roads.js`;
  - `ship.js`, `tug.js`, `locomotive.js`, `materials.js`;
  - `director.js`, `cocoli_sim.js`, `npcs.js`;
  - `audio.js`, `ui.js`, `styles.css`, `settings.js`, `main.js`;
  - `prueba_fisica.mjs` (punto de caída en ladera seca).

## Limitaciones y pendientes (honestos)

- **Cocolí.** Las cotas de muros, plataformas, taludes y la altura de las compuertas son estimadas: no hay planos públicos acotados. Los edificios sobre los nichos solo existen donde OSM los mapea (cabeza 1).
- **Sector Pacífico.** Es contexto panorámico:
  - malla de 25 m;
  - edificios genéricos;
  - sin vegetación instanciada;
  - el puente no es caminable;
  - la ciudad al este de x = 3600 (Punta Paitilla, Costa del Este) queda fuera de la región: solo hay 94 rascacielos dentro de ella.
- **Remolcadores y buques.** Modelos genéricos inspirados en la referencia y en fotos públicas; ni el remolcador ni los buques reproducen unidades reales.
- **Tráfico.** Sin semáforos ni intersecciones con prioridad: en los nodos los vehículos eligen tramo sin cederse el paso. La distancia de seguimiento solo se aplica dentro de un mismo tramo.
- **Audio.** Se midió con analizadores (RMS y conteo de eventos); no se escuchó.
- **Rendimiento.** Sin límite de cuadros, la V5.0 cuesta 20-30 % más que la 4.3 (Alto, vista general: 164 → 127 FPS; mínimo 119 FPS en Ultra) por el contenido nuevo y la malla más fina. Con sincronización vertical son 60 FPS en todos los niveles. No se redujo ningún parámetro de calidad.
- **No se probó en otro hardware.**
