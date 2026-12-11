# Bitácora V5.0 · Pacific Living World

**Repositorio:** `MIRAFLORES LOCKS\MIRAFLORES_JUEGO_V5.0`, copia de la 4.3 con git.
- Etiqueta `base-v4.3` = punto de partida.
- Un commit por fase (`git log`).
- La carpeta y el ZIP de la 4.3 siguen intactos.

**Motor:** three.js 0.170 (WebGL 2), compilado con esbuild en un único HTML autocontenido (2,56 MB).

**Resolución de render, original / nueva:** sin cambios. Niveles de calidad:

| Nivel | Escala de render |
|---|---|
| Bajo | 0,75 |
| Medio | 1,0 |
| Alto | 1,0 |
| Ultra | 1,25 |

Se mantienen las sombras de 4096 px, el MSAA ×4, la anisotropía 8 y el posproceso con bloom. La malla del terreno **ganó** resolución: parches de 3 m en Miraflores y Cocolí.

**Fecha:** 24-11-2026.

## Orden de trabajo

| Fase | Estado | Commit |
|---|---|---|
| 1 · Respaldo y diagnóstico | Hecha. `base-v4.3` y `pruebas/diagnostico.mjs` | `1e1e176` |
| 2 · Errores visuales (capturas 01 a 08) | Hecha | `d618977` |
| 3 · Modelos (remolcador, buques, locomotora) | Hecha | `663b49d` |
| 4 · Sector Pacífico hasta el Puente de las Américas | Hecha (contexto panorámico) | `e4c6738` |
| 5 · Física | Sin cambios de diseño en el personaje. Nuevas colisiones: vehículos, bancas, concreto de Cocolí, agua de las cavidades | Varios |
| 6 · Mundo vivo | Hecha: tráfico, aves, viento, bancas, ropa del personal | `5ef54c3` |
| 7 · Minimapa e interfaz | Hecha | `0cb7319` |
| 8 · Sonido y gráficos | Sonido hecho. Gráficos sin reducción; neblina más ligera | `5ef54c3` |
| 9 · Validación | Ver `PRUEBAS_V5_0.md` | — |
| 10 · Entrega | Documentos y ZIP | — |

## Hallazgos y cambios por zona

| Zona | Hallazgo | Referencia | Cambio | Archivos | Prueba | Estado |
|---|---|---|---|---|---|---|
| Cocolí | Compuertas sin entorno de concreto; el terreno corta las estructuras | Capturas 01 y 04 | Plan de sólidos y cavidades, nichos inundados con baranda, parche de terreno de 3 m, taludes, muesca de las tinas (OSM) | `cocoli.js`, `cocoli_build.js`, `terrain.js` | VIS-01/04, diagnóstico (rutas de Cocolí sin obstáculos) | PASS |
| Todo el mapa | Tierra dentro del agua | Captura 05 | Relleno de huecos, muros guía, salida sur, diques, recorte de bordes | `site.js`, `terrain.js` | Diagnóstico: de 2080 a 2 celdas | PASS (quedan 2 celdas en el borde de los datos) |
| Todo el mapa | Edificios enterrados | Captura 06 | Plataformas niveladas, piso sobre la plataforma, zócalo, fachadas desde el piso | `terrain.js`, `buildings.js` | Diagnóstico: 23 de 3935 | PASS en la región detallada; los 23 restantes están casi todos en el sector Pacífico (malla de 25 m) |
| General | Niebla que oculta el paisaje; corte de la cobertura; sector incompleto | Capturas 07 y 08 | Neblina según altura, mosaico exterior, anillo lejano, sector Pacífico | `main.js`, `terrain.js`, `sector_pacifico.js` | Láminas 07 y 08 | PASS (revisión visual) |
| Cocolí | Remolcador simplificado | Captura 02, referencia 10 | Modelo nuevo, animación, estela y evasión de cascos | `tug.js`, `cocoli_sim.js` | LIFE-11 (0 remolcadores dentro de un casco) | PASS |
| Buques | Exceso de ventanas | Captura 03 | Superestructura por pisos, puente, alerones, mástil, botes, chimenea; puentes de trincaje | `ship.js` | Lámina 03 | PASS (revisión visual) |
| Miraflores | Locomotora como caja | Referencia 09 | Modelo según el perfil; ruedas que giran | `locomotive.js` | Lámina 09; e2e (desvío sobre el riel) | PASS |
| Personal | Ropa y EPP | Referencias 11 a 14 | Cascos de 5 colores, pantalón azul, camisetas o camisa celeste con bolsillos, chaleco, botas, distintivo ficticio | `npcs.js` | Lámina 11 | PASS (revisión visual) |
| Sector Pacífico | No existía (el canal terminaba en el bosque) | Requisito, captura 07 | Datos OSM y relieve nuevos; canal, puente, puerto, ciudad, bahía, rutas de los buques | `datos_pacifico.py`, `sector_pacifico.js`, `site.js`, `water.js`, `director.js`, `cocoli_sim.js` | Diagnóstico (6 rutas de hasta 10,6 km sin obstáculos) | PASS |
| Mundo vivo | Sin vehículos ni aves; vegetación inmóvil; nadie sentado | Requisito | Tráfico, aves, viento, bancas | `traffic.js`, `birds.js`, `materials.js`, `npcs.js` | LIFE-10/11, TRF-01 | Ver `PRUEBAS_V5_0.md` |
| Interfaz | Sin minimapa | Requisito | Minimapa GPS y mapa completo | `minimapa.js`, `ui.js`, `styles.css` | MAP-01, UI-10 | Ver `PRUEBAS_V5_0.md` |
| Sonido | Categorías distintas a las pedidas; sin aves ni música | Requisito | 4 categorías, vehículos, aves ocasionales, música | `audio.js` | AUD-01/02/10 | Ver `PRUEBAS_V5_0.md` |

## Pendientes honestos

Ver la sección «Limitaciones y pendientes» de `CAMBIOS_V5_0.md`. En resumen:
- cotas de Cocolí estimadas;
- el sector Pacífico es contexto (malla de 25 m, el puente no es caminable, sin vegetación instanciada, ciudad este fuera de la región);
- tráfico sin prioridades en las intersecciones;
- audio medido, no escuchado;
- un solo equipo de prueba.
