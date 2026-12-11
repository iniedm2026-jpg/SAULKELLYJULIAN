# V5.0 · Pruebas de aceptación (formato de `03_GUIAS/PRUEBAS_DE_ACEPTACION.md` del paquete)

- **Fecha y equipo:** 24-11-2026, Windows 10, Intel i7, Quadro RTX 4000.
- **Navegador:** Microsoft Edge sin ventana, conectado por CDP.
- **Datos brutos:** `Documentacion/pruebas_v5_0/`.
- **Criterio:** PASS solo si se ejecutó y se midió. Una revisión solo visual se indica como tal.

## Resumen de ejecuciones

| Prueba | Comprobaciones | Resultado | Evidencia |
|---|---|---|---|
| `prueba_e2e.mjs` (funcional completa) | 36 | 36 OK, repetida con la compilación final | `e2e_final.txt` |
| `prueba_inicio.mjs` 1920 × 1080 (carga, menú, transiciones) | 24 | 24 OK, repetida con la compilación final | `inicio_final.txt`, `Capturas_V5_0/inicio/` |
| `prueba_fisica.mjs` (20, 60 y 144 FPS) | 15 | 15 OK, tras corregir la prueba (punto de caída en ladera seca) | `fisica.json` |
| `prueba_vida.mjs` (45 min simulados) | 8 | 8 OK | `vida.json` |
| `prueba_audio.mjs` | 4 | 4 OK | `audio.json` |
| `prueba_naturaleza.mjs` (barrido completo) | 4 | 4 OK. 280 rocas y 58 518 árboles, 0 errores | `naturaleza.json` |
| `diagnostico.mjs` (todo el mapa) | 4 indicadores | Ver VIS-05/06 | `diag8.json` |
| `prueba_v5.mjs`, **10 min en tiempo real** con el jugador quieto, luego caminata, tráfico y minimapa | 8 | 8 OK con la compilación final (la primera corrida, previa a la separación de NPC, dio 7/7) | `v5_10min_final.json` (y `v5_10min.json`) |
| `prueba_resoluciones.mjs` | 4 resoluciones | Ver UI-10 | `resoluciones.json`, `Capturas_V5_0/resoluciones/` |
| `rendimiento.mjs`, V4.3 y V5.0 en la misma sesión | — | Ver GFX-01 | `RENDIMIENTO_V5_0.md`, `RENDIMIENTO_V4_3_misma_sesion.md` |

## Matriz

| ID | Requisito del paquete | ESTADO | Escena y evidencia | Acción pendiente |
|---|---|---|---|---|
| VIS-01 | Compuertas de Cocolí sin bloques flotantes ni tierra atravesando estructuras | PASS | Lámina `LAMINA_01_cocoli_compuertas.jpg` (cabeza 2). Los nichos y compuertas quedan dentro del concreto. Diagnóstico: 0 puntos obstruidos en las rutas de Cocolí | Las cotas son estimadas |
| VIS-02/10 | Remolcador con silueta naval, flotación y estela; no atraviesa otros barcos | PASS | `LAMINA_02_remolcador.jpg`. 10 min reales: `remolcador_en_casco_max = 0` (muestra cada 10 s). Balanceo, asiento y estela según la velocidad | — |
| VIS-03 | Superestructura mercante sin cuadrícula uniforme de ventanas | PASS (revisión visual) | `LAMINA_03_buque_superestructura.jpg` | — |
| VIS-04 | Muros y taludes sin intersecciones, huecos ni parpadeo | PASS (revisión visual + construcción) | `LAMINA_04_cocoli_nicho.jpg`; capturas generales de Cocolí. Por construcción, una sola cara entre celdas y ninguna superficie duplicada | — |
| VIS-05 | Sin tierra en el agua; rutas sin bloqueo | PASS | Diagnóstico: 2080 → 2 celdas; 6 rutas de 3,8 a 10,6 km con 0 puntos obstruidos. `LAMINA_05a/05b` | 2 celdas en el borde de los datos (laguna en x = −1511) |
| VIS-06 | Edificios sin enterramiento ni flotación | PASS en la región detallada. Parcial en el sector Pacífico | Diagnóstico: 23 de 3935 con terreno sobre el piso; 4 con zócalo limitado a 8 m. `LAMINA_06a/06b` | En el sector Pacífico la malla es de 25 m |
| VIS-07/08 | Continuidad del escenario y perspectiva atmosférica; calidad al acercarse | PASS (revisión visual) | `LAMINA_07_aerea_sector_pacifico.jpg`, `LAMINA_08_aerea_miraflores.jpg`. Sector Pacífico hasta el puente y la bahía. Neblina menor a gran altura | — |
| VIS-09 | Locomotora reconocible, original y con movimiento coherente | PASS | `LAMINA_09_locomotora.jpg`. Las ruedas giran con el avance. e2e: desvío sobre el riel ≤ 1 cm | — |
| VIS-11/14 | Prendas diversas y EPP genérico, sin credenciales | PASS (revisión visual) | `LAMINA_11_personal.jpg`. 5 colores de casco, 4 prendas, chaleco en parte del personal, placa lisa sin texto | Los dos trabajadores superpuestos de la lámina se corrigieron con la separación mínima (ver LIFE-12) |
| PHY-01/02/03/04 | Choque con muros, escaleras, pendientes, sin hundirse ni caer indefinidamente | PASS | `fisica.json`: 15/15 a 20, 60 y 144 FPS. Caída de 40 m con aterrizaje en ladera seca | — |
| PHY-10 | Recorrido a pie con las teclas del juego | PASS | `v5_10min.json` B: tramos de 13,4, 13,2 y 6,5 m, nunca bajo el suelo, 0 rescates | Sin ventana no hay captura del ratón: el bloqueo del puntero se simuló |
| NPC-01 | Evitan obstáculos y no atraviesan al jugador | PASS | V4.3 (esperan y eligen otro destino) + V5.0: no cruzan las bancas y mantienen una separación mínima de 0,62 m | — |
| LIFE-10 | Mundo autónomo ≥ 10 min con el jugador quieto | PASS | `v5_10min.json` A: 600 s reales, jugador inmóvil, 19 etapas distintas de esclusaje, 42 de 47 vehículos en marcha, aves en movimiento, 9 estados de NPC (incluidos sentarse, fotos y conversación), 60 FPS | En 10 min reales Cocolí no completó un tránsito (ciclo más largo); en 45 min simulados completa 2 (`vida.json`) |
| LIFE-11 | No se congela ni duplica actores | PASS | `v5_10min.json`: duplicados 0 (por malla y por nombre), remolcador en casco 0, solapes de vehículos 0 | — |
| LIFE-12 | NPC sin superposición | PASS | `v5_10min_final.json` (60 muestras en 10 min) y `v5_1min_separacion.json`: 0 pares de NPC a menos de 0,4 m. La separación mínima se añadió después de ver dos trabajadores superpuestos en la lámina 11 | — |
| LIFE-02 | Miraflores y Cocolí coherentes: remolcadores en Cocolí y locomotoras en Miraflores | PASS | `vida.json`: 0 cascos cruzando compuertas cerradas, locomotoras separadas ≥ 25,2 m, 0 locomotoras en Cocolí, 2 tránsitos en Cocolí | — |
| TRF-01 | Vehículos que no atraviesan al jugador | PASS | `v5_10min.json` C: una camioneta a 15 m se detiene a 8,5 m y queda a 0 m/s | Sin prioridades en las intersecciones |
| AUD-01 | Sin pájaro repetitivo | PASS | `audio.json`: no aparece `bird(` en el HTML | — |
| AUD-02 | Volumen por distancia, sin saturación | PASS | Agua: 0,058, 0,016 y 0,006 RMS a 25, 150 y 600 m. Locomotora: 0,136, 0,056 y 0,020 a 12, 80 y 400 m. Pico 0,43 | Medido con analizadores, no escuchado |
| AUD-10 | Aves ocasionales, variadas y espaciales | PASS | 10 min reales (final): 16 cantos a intervalos de 20,6 a 97 s; en la primera corrida, 15 entre 12,1 y 81,2 s. Nunca la misma variante dos veces seguidas (por código) | No escuchado |
| AUD-11 | Licencias documentadas | PASS | `audio_licenses.csv`: toda la síntesis es propia, incluidas las 4 entradas nuevas | — |
| MAP-01 | Minimapa: posición, orientación, zoom, mapa completo, ocultar | PASS | `v5_10min.json` A/B/D: visible en juego, las coordenadas cambian al caminar, el zoom cambia, conmuta norte/rumbo y abre el mapa completo. Se oculta con H (código de interfaz) | — |
| UI-01 | Inicio, pausa, salida, foco, controles, transiciones; sin «Vistas de referencia» | PASS | `inicio.txt`: 24 OK, 7 opciones, sin tarjeta ni elemento oculto de «Vistas de referencia» | — |
| UI-10 | Interfaz y minimapa en distintas resoluciones | PASS | `resoluciones.json` y `Capturas_V5_0/resoluciones/`: en 1280×720, 1366×768, 1920×1080 y 2560×1440, el minimapa, su rótulo, los botones y la brújula quedan dentro de la ventana, el minimapa no tapa los botones, el mapa completo cabe y no hay errores | Tamaño del minimapa en px fijos (pequeño 170, mediano 220, grande 290); no se probaron pantallas táctiles |
| GFX-01 | Rendimiento y calidad conservada | PASS (sin reducción de calidad). El coste sube 20-30 % sin límite de cuadros | Tabla GFX-01 abajo | Optimizaciones posibles (no aplicadas): agrupar las mallas del sector Pacífico y detalle por distancia para el parche de Cocolí |
| QA-01 | Regresión: funcionalidades conservadas y consola sin errores | PASS | e2e 36/36, inicio 24/24, física 15/15, vida 8/8, audio 4/4, naturaleza 4/4. Consola sin errores en todas | — |
| QA-02 | Entrega: código, recursos, instrucciones, respaldo, comparativas, limitaciones | PASS | `LEEME_V5_0.txt`, `CAMBIOS_V5_0.md`, `BITACORA_V5_0.md`, `REFERENCIAS_V5_0.md`, `Capturas_V5_0/`, git con `base-v4.3`, carpeta y ZIP de la 4.3 intactos | — |

## GFX-01 · Configuración y medidas, antes y después

Mismo equipo (i7-9700, Quadro RTX 4000), misma sesión y mismas vistas (`pruebas/rendimiento.mjs`, 1600×900, 300 cuadros por medida).

### Configuración gráfica

| | V4.3 | V5.0 |
|---|---|---|
| Escala de render (Bajo, Medio, Alto, Ultra) | 0,75 / 1,0 / 1,0 / 1,25 | **Igual** |
| Sombras | 4096 px | **Igual** |
| Antialiasing | MSAA ×4 | **Igual** |
| Anisotropía | 8 | **Igual** |
| Posproceso y bloom | Sí | **Igual** |
| Distancia de visión | 1,0 | **Igual** |
| Neblina | 0,00023 | 0,00017, menor con la altura (más paisaje visible) |
| Malla del terreno | 641 × 641 deformada (paso de 9-17 m en Miraflores y Cocolí) | Igual, más parches de **3 m** en Miraflores y Cocolí y una malla de 25 m en el sector Pacífico |

### FPS sin límite de cuadros

| Nivel · vista | V4.3 | V5.0 |
|---|---|---|
| Alto · general | 164,2 (p95 7,8 ms) · 5,67 M triángulos | 126,6 (p95 9,3 ms) · 6,97 M |
| Alto · aérea 2023 | 168,4 | 129,3 |
| Alto · Cocolí aérea | 255,5 | 168,0 |
| Ultra · general | 142,8 (p95 10,8 ms) | 123,8 (p95 9,8 ms) |
| Ultra · aérea 2023 | 139,0 | 118,7 (mínimo de la V5.0) |

### Otras medidas

| | V4.3 | V5.0 |
|---|---|---|
| FPS con sincronización vertical (4 niveles × 7 vistas) | 60 | 60 en las 28 medidas (mínimo 59,9) |
| Carga del mundo | 10,4 s | 13,1 s (sector Pacífico, parches de terreno, plataformas de 3935 edificios, minimapa de 110 ms) |
| Tamaño del HTML | 1,61 MB | 2,56 MB (datos del sector Pacífico, 0,9 MB) |

Tablas completas:
- `RENDIMIENTO_V5_0.md`: sin límite de cuadros.
- `RENDIMIENTO_V5_0_vsync.md`: con sincronización vertical.
- `RENDIMIENTO_V4_3_misma_sesion.md`.

**Conclusión.** No se redujo ningún parámetro de calidad. El coste adicional viene de más contenido y de una geometría de terreno más fina. En este equipo sobra margen para 60 Hz en todos los niveles.
