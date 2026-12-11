# V4.3 · Matriz de aceptación (formato de `07_CRITERIOS_DE_ACEPTACION.md`)

- **Fecha y equipo:** 24-11-2026, Windows 10, Intel i7, Quadro RTX 4000.
- **Navegador:** Microsoft Edge sin ventana, conectado por CDP.
- **Datos brutos:** `Documentacion/pruebas_v4_3/` (`e2e.txt`, `inicio.txt`, `fisica.json`, `vida.json`, `audio.json`, `naturaleza.json`).
- **Criterio de «OK»:** solo se marca OK lo que se ejecutó y se midió.

## Resumen

| Prueba | Comprobaciones | Resultado |
|---|---|---|
| `prueba_e2e.mjs` (funcional) | 36 | 36 OK |
| `prueba_inicio.mjs` (carga y menú) | 24 | 24 OK |
| Repetición de `prueba_inicio.mjs` con `ML_NOSHOT=1` | Transiciones sin capturas de pantalla | 0 cuadros > 50 ms; máximo 38 ms |
| `prueba_fisica.mjs` | 15 | 15 OK |
| `prueba_vida.mjs` (45 min simulados) | 8 | 8 OK |
| `prueba_audio.mjs` | 4 | 4 OK |
| `prueba_naturaleza.mjs` | 4 | 4 OK |

Consola sin errores en todas las pruebas.

## Matriz

| ID | ESTADO | CAMBIO REALIZADO | ARCHIVOS MODIFICADOS | EVIDENCIA | OBSERVACIONES |
|---|---|---|---|---|---|
| UI-01 | OK | Retirada la tarjeta «Vistas de referencia» y cerrado su espacio. Solo se abre con `?dev=1` + F9 | `src/ui/inicio.js`, `inicio.css`, `src/main.js` | `inicio.txt`: 7 opciones, ningún elemento oculto, teclado con ciclo 1-6-0. `Capturas_V4_3/inicio/1920x1080_menu.jpg` | El menú de pausa nunca la incluyó |
| ROAD-01 | OK | Cinta densa que no queda bajo el terreno, bordillo y faldón, extremos sueltos conectados (≤ 25 m), calle recortada sobre las cabezas de Cocolí | `geom.js`, `roads.js`, `site.js` | `Capturas_V4_3/calles/CENITAL_*`: Miraflores K1, K2, K4 y P0; Cocolí C1, C2 y K3. Suelo: `antes_despues/LAMINA_c02_calles_suelo.jpg` | Extremos sin nada a 25 m: se dejan, son finales reales de OSM |
| TOWER-01 | OK | Arcos de las fachadas largas abiertos hasta el pasaje, con colisiones propias | `buildings.js` | `fisica.json` «TOWER-01 cruzar arcos»: entra por un arco de la fachada este y sale por uno de la oeste. `LAMINA_c03_puertas_caseta.jpg`, `foto_vs_juego/FOTO_F1_caseta_este.jpg` | Sin interior operativo: el espacio jugable es el pasaje real |
| TOWER-02 | OK | Escaleras azules abiertas en ambos extremos (oeste), con descansos y balcón caminable | `buildings.js` | `fisica.json`: sube la escalera sur hasta y = 28,45; baja a 19,49; sube la norte y recorre el balcón hasta la fachada este. `LAMINA_c04_*.jpg`, `FOTO_F2_caseta_sur_escalera.jpg` | Dimensiones estimadas |
| GATE-01 | OK | Rueda maestra, biela, pedestal y motor eliminados | `gates.js` | `LAMINA_c05_mecanismo_compuerta.jpg` (misma cámara que la captura 05) | — |
| GATE-02 | OK | Cilindro: barril en el foso, vástago 0,24 m, cabeza gris, horquilla y soporte en «A». Se extiende al cerrar | `gates.js` | Capturas cerrada y al 25, 50, 75 y 100 % (revisadas en el desarrollo). `LAMINA_c06_actuador_desde_arriba.jpg`, `FOTO_F3_actuador_08.jpg`. e2e: hojas abiertas bajo la chapa, holgura 7 cm | La geometría por compuerta es estimada; principio y medidas según Bosch Rexroth 2005 |
| GATE-03 | OK | Rampita inclinada en lugar de escalones, con barandas amarillas y placas en el coronamiento; se pliega al abrir | `gates.js`, `collision.js` | `fisica.json` «GATE-03 rampita y pasarela» (pasarela en y = 18,10) y «baranda bloquea». `LAMINA_c07_rampita.jpg` | — |
| VSTR-01 | OK (parcial) | Mirador de anillos reconstruido; sin losas flotantes | `buildings.js` | `LAMINA_c09_*.jpg`, `FOTO_F4_mirador_110318.jpg` (110318 del 06-10-2026) | Edificio principal sin cambios: las obras de 2026 no tienen imágenes públicas de lo terminado |
| NATURE-01 | OK | Detalle de árboles según la cámara, floración corregida, troncos apoyados, rocas con reglas | `vegetation.js` | `naturaleza.json`: 280 rocas y 59 071 árboles, 0 errores; ningún árbol de copa lejana a < 500 m de la cámara. `LAMINA_c10_*.jpg` | Barrido completo (no muestreo) |
| PHY-01 | OK | El relieve es obstáculo; muros y edificios con colisión | `player.js` | `fisica.json`: se detiene en x = −5,82 ante la caseta (cara en −5,5) y en x = 69,68 ante el CVM, a 20, 60 y 144 FPS | — |
| PHY-02 | OK | Pendiente máxima de 42°, resbalamiento y rescates | `player.js` | `fisica.json`: talud de 62,2°, sube solo 0,23 m y nunca queda bajo el suelo; caída de 40 m con aterrizaje en el suelo | — |
| PHY-03 | OK | Escaleras, rampas, barandas y arcos | `player.js`, `buildings.js`, `gates.js` | `fisica.json` (TOWER-02, GATE-03). e2e: rampa entre niveles, pasarela de la hoja, pasaje de la caseta | — |
| PHY-04 | OK | Subpasos ≤ 1/30 s, sin efecto túnel | `player.js` | `fisica.json`: resultados idénticos a 20, 60 y 144 FPS | — |
| LIFE-01 | OK | Director autónomo desde el primer cuadro | `director.js` | `vida.json` inicio: 4 buques (2 en esclusaje y 2 en espera), Cocolí en marcha, 59 NPC. e2e sección 4 | — |
| LIFE-02 | OK | Máquina de esclusaje, locomotoras permanentes y registro de vías | `director.js` | `vida.json` (45 min simulados): 2 + 2 tránsitos completos, 0 cascos cruzando compuertas cerradas, separación mínima entre locomotoras de 25,2 m, 0 duplicados, 0 saltos. e2e: desvío máximo de las locomotoras sobre el riel 1 cm | — |
| LIFE-03 | OK | 59 NPC en zonas validadas, que esperan si alguien bloquea | `npcs.js` | Capturas de NPC en la explanada, las terrazas, el mirador y los muros; estados variados | No hay prueba numérica de densidades distintas; la densidad adaptable está implementada pero solo se activa con < 32 FPS |
| LIFE-04 | OK | Al iniciar el recorrido el mundo sigue: sin reinicio ni teletransporte | `main.js`, `director.js` | `vida.json` transición: el reloj sigue y el desplazamiento máximo en 2 s es de 1,46 m. e2e: el recorrido guiado termina a pie con la simulación corriendo | — |
| COC-01 | OK | Compuertas rodantes móviles y remolcadores; sin locomotoras | `cocoli_sim.js`, `tug.js`, `cocoli_build.js` | `vida.json`: 0 locomotoras en Cocolí. `calles/CENITAL_C2_cocoli_norte.jpg`: buque con 2 remolcadores y compuertas abiertas | — |
| COC-02 | OK | Tránsitos, niveles, tinas y camionetas autónomos | `cocoli_sim.js` | `vida.json`: 2 tránsitos completos en Cocolí | Torre y canal sur estimados |
| AUD-01 | OK | `bird()` y su temporizador eliminados | `audio.js` | `audio.json`: búsqueda en el HTML construido sin coincidencias | — |
| AUD-02 | OK | Emisores 3D ligados a eventos y posiciones | `audio.js` | `audio.json`: agua de nivelación a 25/150/600 m = 0,055/0,016/0,006 RMS; locomotora a 12/80/400 m = 0,142/0,057/0,020 RMS; pico de salida 0,34 (sin saturación) | Medido con analizadores; no se escuchó |
| AUD-03 | OK | Solo síntesis original, sin grabaciones de terceros | `audio.js` | `Documentacion/audio_licenses.csv` | Son recreaciones sonoras, no grabaciones del Canal |
| GFX-01 | OK | Sin cambios en la configuración de render | — | Tabla GFX-01 abajo. `RENDIMIENTO_V4_3.md` y `RENDIMIENTO_V4_2_misma_sesion.md` | FPS sin límite: −8 a −14 % en Alto, por buques, NPC y calles densas. Con 60 Hz no se nota |
| GFX-02 | OK (revisión visual) | Más detalle geométrico: compuertas, caseta, mirador, buques y remolcadores | — | `Capturas_V4_3/antes_despues/`, `foto_vs_juego/` | Sin posproceso nuevo: la oclusión ambiental en pantalla se descartó por el búfer de profundidad logarítmico |
| QA-01 | OK | — | — | Consola sin errores en todas las pruebas. Carga del mundo en ~10 s y menú a los 13 s | — |
| QA-02 | OK | Etiqueta `base-v4.2`, un commit por etapa, carpeta y ZIP de la 4.2 intactos | — | `git log`, `CAMBIOS_V4_3.md` | — |

## GFX-01 · Configuración y medidas, antes y después

Medidas en el mismo equipo y la misma sesión. Calidad «Alto», vista del menú.

| | V4.2 | V4.3 |
|---|---|---|
| Escala de render (preset Alto/Ultra) | 1,0 / 1,25 | 1,0 / 1,25 |
| Relación de píxeles efectiva | 1 | 1 |
| Sombras | altas, 4096 px | altas, 4096 px |
| Antialiasing | MSAA (render target con 4 muestras) | igual |
| Anisotropía | 8 | 8 |
| Posproceso y bloom | sí / sí | sí / sí |
| Distancia de visión | 1,0 | 1,0 |
| Texturas en GPU | 69 | 86 (buques, remolcadores, NPC, rótulos) |
| Geometrías en GPU | 586 | 561 |
| Montón JS retenido (tras recolectar) | 87 MB | 179 MB (simulación, colisionadores de árboles, NPC, buques) |
| FPS con sincronización vertical (4 presets) | 60 | 60 / 60 / 60 / 61 |
| FPS sin límite, Alto, vista general | 172,8 | 148,4 |
| FPS sin límite, Ultra, vista general | 135,8 | 140,4 |

## Pruebas físicas y de vida adicionales del paquete

| Requisito | Resultado |
|---|---|
| NPC espera cuando otro NPC u otra persona bloquea | Implementado en `npcs.js`: espera y, si el bloqueo dura más de 2 s, elige otro destino (nunca lo atraviesa). Sin prueba numérica |
| Nadie atraviesa puertas ni camina sobre el agua | NPC solo en zonas validadas contra el suelo y los sólidos; el jugador que cae al agua vuelve al punto seguro (e2e) |
| El jugador no puede pisar una compuerta en movimiento | Hay bloqueo de acceso con la hoja no cerrada, y la compuerta no se opera con alguien sobre ella (e2e «No opera la compuerta con una persona sobre la pasarela»). El director reintenta cada segundo |
| El buque no entra con la compuerta cerrada ni sale antes de tiempo | `vida.json`: 0 violaciones en 45 min |
| Las locomotoras no se pisan | Separación mínima de 25,2 m (registro de ocupación) |
| Cocolí no reutiliza las mulas de Miraflores | 0 locomotoras en Cocolí |
| Densidad de NPC adaptable a los FPS | Implementada (oculta primero los lejanos y nunca los que están a < 60 m). No se forzó una caída de FPS para probarla |
| Audio sustituto legítimo | Síntesis propia (ver `audio_licenses.csv`) |
| El Centro de Visitantes no aparece como terminado sin confirmación | No se añadió ninguna estructura de las obras de 2026 |
