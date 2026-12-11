# PE-3 · La réplica del Tour 360 dentro del juego

**Pedido:** «lo que hiciste en Blender ponlo en el juego, a ver cómo queda, y el nicho viejo lo quitas y pon ese nuevo».

Se trabajó en la copia de trabajo `MIRAFLORES_LOCKS_V1_6_FASES`. La v1.6 original no se tocó. El juego listo para abrir está en `JUEGO/` (`INICIAR_MIRAFLORES_LOCKS.bat`).

## Qué cambió

| Antes (v1.6) | Ahora |
|---|---|
| Al cruzar la puerta de PE-3 se pasaba, con teletransporte, a un **entorno de exploración ficticio** (escena aparte, otra distribución) | Al cruzar la puerta se entra al **túnel PE-3 replicado del Tour 360**: galería, nichos, sala eléctrica, sala celeste, sala de máquinas, bahía con escotillas, cámara del cilindro y foso |
| El jugador aparecía en otro lugar (llegada fija) | **Sin teletransporte:** la réplica usa las mismas coordenadas del mundo. Se sigue caminando desde la misma posición y se vuelve al mundo al cruzar la misma puerta hacia el vestíbulo |
| Minimapa con un punto fijo mientras se estaba dentro | El minimapa sigue la posición real dentro del túnel |
| Puerta de malla con letreros «ZONA DE EXPLORACIÓN» y «CUIDADO» | Placa **«PE-3»** y letrero **«CUIDADO»**, como en el tour |

Se retiraron del juego `entorno_exploracion.glb` y sus datos. Los archivos originales siguen en la carpeta de la v1.6.

## Cómo se hizo

1. **Exportación desde Blender** (`PE3_FASE_01B_REPLICA_TOUR360/scripts/pe3_exportar_juego.py`):
   - la arquitectura se une en una malla;
   - se quitan las 7 450 caras exteriores que nunca se ven;
   - mapa de luz horneado en Cycles (4000 px, 200 muestras): luminarias, rebotes y cielo por la escalera;
   - equipos, tuberías, señales y luminarias unidos por recinto y material: 150 grupos;
   - resultado: un GLB de 23,9 MB, parecido al entorno viejo (23,1 MB).
2. **Iluminación en el juego:**
   - mapa de luz en la arquitectura;
   - sondas cúbicas por recinto (la galería tiene tres: norte, centro y sur) para reflejos e iluminación de los equipos;
   - la misma exposición de interiores que antes.
3. **Puertas:**
   - las puertas del mundo de PE-3 y PC-4 se clonan de la puerta de la réplica;
   - PC-4 sigue oculta, como se dejó en la fase 1.
4. **Texturas compartidas:** el nicho PC-4 y los actuadores de las 28 hojas ahora toman sus texturas de la réplica (31 y 9 imágenes, sin faltantes). Antes las tomaban del entorno viejo.
5. **Ajustes de jugabilidad en el modelo:**
   - la puerta baja hacia la cámara del cilindro pasó de 1,75 a **1,95 m** (el personaje mide 1,8 m);
   - la unidad de la sala celeste es más angosta, para dejar un paso de 0,8 m.

## Pruebas (ejecutadas sobre la misma compilación que está en `JUEGO/`, una instancia a la vez)

| Prueba | Resultado |
|---|---|
| `prueba_pe3_replica.mjs` (nueva) | **18 PASS · 0 FAIL · 0 errores de consola.** Comprueba: <br>• entrada y salida por la puerta sin teletransporte; <br>• minimapa; <br>• galería de punta a punta a 20/60/144 FPS (las rejas de los extremos detienen); <br>• muros; <br>• salas eléctrica, celeste y de máquinas; <br>• equipos sólidos; <br>• bahía, puerta baja con peldaño, cámara del cilindro y bajar y subir el foso a 20/60/144 FPS; <br>• muñón del cilindro; <br>• rejilla de los nichos (pasos metálicos); <br>• cámaras de 1.ª y 3.ª persona dentro de los recintos; <br>• vuelta al mundo y subida por la escalera; <br>• sin rescates. |
| `prueba_v16.mjs` (ajustada al túnel) | **25 PASS · 0 FAIL.** Cubre: <br>• puertas (aviso E, animación, sonido, bloqueo); <br>• entrada y salida del túnel; <br>• exposición gradual; <br>• pasos sobre concreto y sobre metal; <br>• nicho PC-4 completo; <br>• PC-4 oculta; <br>• texturas en la GPU bajo demanda. |
| `prueba_galerias.mjs` | **20 PASS · 0 FAIL** (escalera de PE-3 a 3 frecuencias, PC-4 oculta) |
| `prueba_e2e.mjs` | **36 OK · 0 fallas** (prueba funcional completa del juego) |
| Capturas reales en el juego | `CAPTURAS_PE3_REPLICA/juego/` (19 capturas a 1920 × 1080), `LAMINA_JUEGO_PE3_REPLICA.jpg` y `LAMINA_TOUR_BLENDER_JUEGO.jpg` (tour, Blender y juego desde los mismos puntos). **Revisión visual:** el juego reproduce el render de Blender. |

## Pendiente / notas

- Los cambios del código están en la rama `fases-pe3` de `CODIGO_FUENTE`, **sin confirmar todavía** (no se hizo commit).
- Lo que más se aleja del tour sigue siendo lo mismo que en la réplica de Blender: la distribución interior de la sala de máquinas y del foso es aproximada.

---

## Ronda 2 (2026-11-30): paredes abiertas, tirones y detalles

### 1. «Paredes como abiertas» en los vanos: corregido

- **Causa:** el exportador descartaba por error dos tipos de caras:
  - las caras de los marcos (el espesor del muro) en los vanos de nichos y salas, porque leía mal el formato de los vanos;
  - el piso de los umbrales, porque el generador no partía los pisos en los bordes de los vanos que tienen encima, y esa cara se fundía con una cara oculta bajo el muro.
  - En esos puntos se veía el vacío.
- **Arreglo:**
  - en Blender (`pe3_replica360.py`), los vacíos y sólidos vecinos ahora también cortan la cuadrícula, y el umbral queda con el piso pintado;
  - en el exportador, una cara se conserva si **cualquier** punto de ella da hacia un recinto o un vano.
- **Comprobación nueva** (`pruebas/huecos_pe3.mjs`):
  - el fondo del túnel se pone magenta y se renderiza desde 768 vistas que cubren todos los recintos;
  - resultado: **0 huecos**, salvo el cielo real por el hueco de la escalera del vestíbulo.

### 2. Tirones

| Medición | Antes | Ahora |
|---|---|---|
| Al bajar la escalera de PE-3 (se preparan los reflejos del túnel) | 1,45 s (v1.6 original: 1,03 s) | **0,32 s** |
| Carga inicial del juego: «listo» | 19,1 s (v1.6 original) | 20,0 s (con el túnel) |
| Carga inicial: congelón más largo | 5,6 s (v1.6 original) | 5,9 s (con el túnel) |

- **Cómo se bajó el tirón de la escalera:**
  - los materiales con reflejo por recinto se compilan en paralelo (`compileAsync`) en vez de todos de golpe;
  - las sondas se capturan de a una por cuadro mientras se baja;
  - el mapa de luz bajó a 2048 px (≈2 cm por texel): 4 veces menos que subir a la GPU.
- **Carga inicial:** la traba **ya existía en la v1.6**. Es el primer cuadro del juego entero (sombras, agua, posprocesado) y el túnel casi no la cambia (+0,3 s en el congelón más largo). Mejorarla es trabajo aparte, fuera del túnel.

### 3. Detalles nuevos (según los panoramas)

Nuevo `PE3_FASE_01B_REPLICA_TOUR360/scripts/detalles_pe3.py`:

- **Desgaste (calcomanías de manchas):**
  - suciedad de zócalo y manchas en los muros;
  - chorreados de humedad y óxido bajo el tubo rojo;
  - marcas de rodadura y suciedad en el piso de la galería y en los umbrales;
  - óxido alrededor de las escotillas;
  - aceite y suciedad en la cámara del cilindro, el foso, los nichos y la sala de máquinas;
  - aureolas de humedad en el vestíbulo.
- **Instalaciones eléctricas en los muros de la galería:** cajas con placa genérica, conductos que suben a la bandeja (o bajo el tubo rojo) e interruptores. Los tramos de muro liso del nodo M quedan limpios, como en el tour.
- **Cables y tuberías:**
  - cables que bajan de la bandeja;
  - 4 válvulas de compuerta con volante en el tubo rojo.
- **Señales:**
  - señales de salida rojas colgadas de la bandeja, en lugar de la verde genérica;
  - caja de alarma roja en el vestíbulo.
- **Equipos:**
  - mangueras del cabezal de cada actuador al fondo del nicho;
  - caja y conducto lateral en cada nicho;
  - manómetros, filtro y manguera en las unidades hidráulicas;
  - mangueras del cilindro;
  - ventanillas y medidores en los gabinetes de la sala eléctrica, con sus conductos al techo.

Todo es genérico y no operativo. Evidencia: `CAPTURAS_PE3_REPLICA/LAMINA_TOUR_BLENDER_JUEGO.jpg` y `LAMINA_JUEGO_PE3_REPLICA.jpg`.
