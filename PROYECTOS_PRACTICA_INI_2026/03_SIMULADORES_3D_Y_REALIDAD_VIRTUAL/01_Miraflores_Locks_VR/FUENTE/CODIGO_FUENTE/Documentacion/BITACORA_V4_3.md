# Bitácora V4.3 (plantilla 11 del paquete)

**Repositorio original:** `MIRAFLORES LOCKS\MIRAFLORES_JUEGO_V4.2` (git, 4 commits). La V4.3 se trabajó sobre una copia en `MIRAFLORES_JUEGO_V4.3`.
**Versión base verificada:** 4.2.0 (`41329fd`), etiquetada `base-v4.2` en la carpeta V4.3.
**Commit/copia de seguridad:** etiqueta `base-v4.2`, un commit por etapa (`git log`), y la carpeta 4.2 intacta con su ZIP.
**Motor gráfico:** three.js 0.170 (WebGL 2), compilado con esbuild en un único HTML autocontenido.
**Rutas modificadas:** `src/` (sim, world, player, render, ui, core), `pruebas/`, `herramientas/`, `Documentacion/`.
**Resolución de render original / nueva:** sin cambios. Los ajustes de calidad son los mismos: Bajo 0,75, Medio 1,0, Alto 1,0 y Ultra 1,25, con las mismas sombras, el mismo antialiasing y el mismo posproceso.
**FPS promedio original / nuevo (mismo equipo y escena, sin límite de cuadros):**
- Alto, vista general: 172,8 → 148,4 FPS.
- Ultra, vista general: 135,8 → 140,4 FPS.

Tablas completas en `RENDIMIENTO_V4_2_misma_sesion.md` y `RENDIMIENTO_V4_3.md`. Con sincronización vertical: 60 FPS en todos los niveles.
**Fecha de la versión:** 24-11-2026.

| Zona | Hallazgo | Referencia original | Cambio exacto | Archivo de código/asset | Prueba | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| Miraflores | Rueda obsoleta en compuerta | Capturas 05, 06, 08; Bosch Rexroth 2005; foto de Schmucki | Fuera la rueda, la biela, el pedestal y el motor. Cilindro: barril y muñón en el foso, vástago oscuro, cabeza gris, horquilla y soporte en «A» atornillado. Cinemática: se extiende al cerrar y se retrae al abrir | `src/world/gates.js` | GATE-01/02 | OK (geometría exacta por compuerta: estimada) |
| Miraflores | Pasarela representada como escalera | Capturas 04, 07, 08 | Rampita inclinada con listones, labio y barandas amarillas sobre placas amarillas y roja; se pliega al abrir. Pasarela desplazada hacia aguas abajo | `src/world/gates.js`, `src/sim/collision.js` (colisión inclinada orientada) | GATE-03 | OK |
| Miraflores | Torre y accesos | Capturas 03/04 y fotos del paquete (torre, entrada, MIRAFLORES LOCKS, locomotora subiendo, vista de noche) | Arcos de las fachadas largas abiertos hasta el pasaje; escaleras azules abiertas en ambos extremos (lado oeste); balcón caminable; colisiones propias | `src/world/buildings.js` | TOWER-01/02 | OK |
| Miraflores | Centro de Visitantes incompleto | Captura 09; fotos 110318 y 110438 | Mirador de anillos de celosía con plataforma, vidrio, escalera, cubierta curva y apoyos; el edificio, sin cambios (obras 2026 sin imágenes) | `src/world/buildings.js` | VSTR-01 | OK (estado 2026: ver pendientes) |
| Miraflores/Cocolí | Carreteras cortadas | Captura 02 | Cinta densa que no queda bajo el terreno, bordillo y faldón, prolongación de extremos sueltos hasta 25 m, calle sin flotar sobre las cabezas de Cocolí | `src/world/geom.js`, `src/world/roads.js`, `src/world/site.js` | ROAD-01 | OK |
| Todo | Colisiones del jugador | Requisito del usuario | El relieve es obstáculo (escalón 0,45 m, pendiente máxima 42°), resbala en taludes, rescates, tecla R, choque con NPC, cámara libre separada | `src/player/player.js`, `src/player/cameras.js`, `src/main.js` | PHY-01/04 | OK |
| Todo | Roca atravesando vegetación | Captura 10 | Detalle de árboles según la cámara (reparto incremental), paleta de floración corregida, troncos apoyados y con colisión, rocas con reglas | `src/world/vegetation.js` | NATURE-01 | OK |
| Todo | Pájaro repetitivo | Requisito del usuario | Eliminado `bird()`. Mezclador 3D por eventos, con volumen por categoría y limitador | `src/render/audio.js`, `src/ui/ui.js` | AUD-01 | OK |
| Miraflores | Simulación de actividad autónoma | Requisito del usuario | Director con máquina de esclusaje por vía, 8 buques, locomotoras permanentes, fondeaderos, control manual por vía y NPC | `src/sim/director.js`, `src/sim/npcs.js` | LIFE-01/04 | OK |
| Cocolí | Tránsito con remolcadores | Referencias de Cocolí del paquete; ACP (remolcadores) | Neopanamax con 2 remolcadores, 8 compuertas rodantes móviles, niveles, tinas, canal sur, torre y camionetas | `src/sim/cocoli_sim.js`, `src/world/tug.js`, `src/world/cocoli*.js` | COC-01/02 | OK (posiciones estimadas) |

## Pendientes honestos

**Elementos sin buenas imágenes:**
- Geometría del actuador en cada hoja.
- Primer tramo de la escalera azul.
- Estructuras nuevas de 2026 en el Centro de Visitantes.
- Torre de Cocolí (posición).
- Recorrido real del canal de acceso sur de Cocolí fuera de la región de datos.

**Diferencias entre referencias de fechas distintas.** Las fotos 06 y 08 no tienen fecha ni ubicación. Muestran el vástago largo y negro, coherente con la hoja cerrada y el cilindro extendido. La foto de Schmucki (Miraflores) confirma la disposición bajo la chapa.

**Sonidos sustitutos no específicos del Canal.** Todos lo son: síntesis original, rotulada como recreación sonora.

**Verificaciones que el entorno no pudo ejecutar:**
- No se pudo escuchar el audio: se midió el nivel RMS con analizadores.
- No se probó en otro hardware.
- No se leyó la página archivada de la ACP sobre los 80 brazos hidráulicos (llegó vacía).

**Licencias pendientes de confirmar.** Fotos del paquete del usuario: no se incluyen en el juego.
