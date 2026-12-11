# v1.5 · Pruebas

- **Fecha y equipo:** 25-11-2026, Windows 10, Intel i7-9700, Quadro RTX 4000.
- **Navegador:** Microsoft Edge sin ventana, conectado por CDP.
- **Datos brutos:** `Documentacion/pruebas_v1_5/`.
- **Criterio:** PASS solo si se ejecutó y se midió. Una revisión solo visual se indica como tal. Nada queda como NO EJECUTADA.

## Batería ejecutada

| Prueba | Comprobaciones | Resultado | Evidencia |
|---|---|---|---|
| `prueba_galerias.mjs` (**nueva**: PE-3 y PC-4 a 20, 60 y 144 FPS) | 63 | 63 OK con la compilación final, 0 rescates | `galerias_final.json` / `.log` |
| `prueba_fisica.mjs` (20, 60 y 144 FPS) | 15 | 15 OK con la compilación final, 0 rescates | `fisica_final.json` / `.log` |
| `prueba_e2e.mjs` (funcional completa) | 36 | 36 OK con la compilación final (y antes, 36 OK) | `e2e_final.log` (y `e2e.log`) |
| `prueba_inicio.mjs` 1920 × 1080 (carga, menú, transiciones, recorrido) | 24 | 24 OK con la compilación final | `inicio_final.log`, `Capturas_v1.5/inicio/` |
| `prueba_vida.mjs`, 45 min simulados (misma duración que en la 5.0) | 8 | 8 OK; 2 tránsitos completos por vía y en Cocolí | `vida45.json` |
| `prueba_vida.mjs`, 10 min simulados | 8 | 6 OK, 2 FAIL | `vida.json`. En 10 min no alcanzan a completarse tránsitos en ambas vías ni en Cocolí. Es la duración de la corrida, no una regresión: la corrida de 45 min da 8/8 |
| `prueba_audio.mjs` | 4 | 4 OK | `audio.json` |
| `prueba_naturaleza.mjs` | 4 | 4 OK | `naturaleza.json` |
| `prueba_resoluciones.mjs` (1280×720, 1366×768, 1920×1080, 2560×1440) | 4 | 4 OK. Minimapa, botones, brújula y mapa completo dentro de la ventana, sin solapes | `resoluciones.json`, `Capturas_v1.5/resoluciones/` |
| `diagnostico.mjs` (todo el mapa) | 4 indicadores | Idéntico a la 5.0: 2 celdas de tierra en agua, 23 edificios enterrados de 3935, 0 puntos obstruidos en las rutas, 5 tramos de calle | `diagnostico.json` (comparar con `pruebas_v5_0/diag8.json`) |
| `rendimiento.mjs`, 5.0 y v1.5 en la misma sesión, sin límite de cuadros (y con sincronización vertical) | 28 medidas cada una | FPS medio 150,8 → 150,5; ver prueba 10 | `RENDIMIENTO_v1_5.md`, `RENDIMIENTO_V5_0_misma_sesion_v1_5.md` (y `*_vsync.md`) |

## Las 14 pruebas obligatorias del pedido v1.5

| # | Prueba | ESTADO | Evidencia y medida |
|---|---|---|---|
| 1 | El puente se parece a la referencia | PASS (revisión visual) | `Capturas_v1.5/puente/LAMINA_puente_antes_referencia_despues.jpg`. Arco de celosía sobre el tablero con péndolas, rodillas sobre pilas de concreto, brazos de anclaje y accesos en celosía, acero gris oscuro. El eje cruza el canal (1676 m, vano de 344 m centrado en el cruce). Antes: tablero de 4,9 km en diagonal sobre tierra y dos costillas delgadas |
| 2 | Miraflores sigue funcionando | PASS | e2e (enclavamientos, nivelación, compuertas, locomotoras, caseta, pasaje) y vida 45 min 8/8 (tránsitos completos en ambas vías, sin cascos cruzando compuertas, locomotoras separadas) |
| 3 | Centro más detallado y más parecido al satélite | PASS (medición + revisión visual) | `Capturas_v1.5/centro/LAMINA_muro_central_satelite_antes_despues.jpg` (misma escala, 48,4 px/m) y `LAMINA_03_04_caseta_antes_despues.jpg`. Los objetos nuevos quedan en su posición medida (≤ 0,1 m; solo se recortaron para no tocar los rieles). Los antepechos de PC-4 están 0,4–0,6 m al oeste, por el gálibo de la locomotora. El par de tapas grandes que ya existía conserva su posición, ligada a los fosos de las compuertas (hasta 1,3 m de diferencia en x). Caseta 10 m al norte |
| 4 | PE-3 existe y se identifica | PASS (revisión visual) | `Capturas_v1.5/accesos/LAMINA_accesos_PE3_PC4_fotos_vs_juego.jpg` frente a la foto 08: caseta blanca y azul, losa gris con borde amarillo, rótulo «PE-3», pasamanos amarillo con poste. También el letrero «PE-3» sobre la puerta del vestíbulo |
| 5 | Bajada coherente | PASS | 21 peldaños de 0,186 m en 5,2 m. `prueba_galerias` ACC-02: el pie nunca queda bajo la huella que pisa (0 muestras), sin subidas espurias, llega a 15,60 m en 2,85 s a 60 FPS |
| 6 | El jugador puede bajar la escalera | PASS | ACC-01 y ACC-02 en PE-3 y PC-4 a 20, 60 y 144 FPS, con el controlador real del jugador. ACC-09: vuelve a subir y sale a la superficie |
| 7 | Interior del túnel caminable | PASS | ACC-03 (puerta), ACC-04 (≈ 61 m hacia el norte, 0 muestras bajo el piso o fuera del pasillo) y ACC-08 (hacia el sur). Lámina `LAMINA_galeria_PE3_360_video_vs_juego.jpg` frente a GS__0010, GS__0011 y el video |
| 8 | PC-4 mejor ubicado y modelado | PASS (medición) | La 5.0 no tenía PC-4. Losa z −30,3…−23,75 frente a −30,3…−23,6 medidos, y x hasta −1,25 frente a −1,2. Testero alto como en la foto 07; lámina de accesos frente a la foto 07. Las mismas 30 comprobaciones de recorrido que PE-3 |
| 9 | Sin fallas de colisión en escalera y túnel | PASS | ACC-05 (paredes en ambos lados), ACC-06 (maqueta sólida), ACC-04/08 (puertas cerradas), ACC-07 (cabeza ≤ techo: máx. 18,20 m), ACC-10 (0 rescates, jugador fuera de sólidos) en 6 recorridos. Total de rescates de la prueba: 0 |
| 10 | Sin reducción de calidad gráfica | PASS | Sin cambios en `src/render/renderer.js` ni en `src/core/settings.js` (`git diff base-v5.0`). Escala de render, sombras de 4096 px, MSAA ×4, anisotropía 8, bloom, distancia de visión y texturas existentes iguales. Texturas nuevas de 128–256 px/m. Medidas: sin límite de cuadros, misma sesión y mismas 28 vistas: FPS medio 150,8 (5.0) → 150,5 (v1.5); llamadas de dibujo +3,1 % (galerías y detalles nuevos); triángulos ±1 %. Las diferencias por vista (±7 %) son ruido de medición (`RENDIMIENTO_v1_5.md`, `RENDIMIENTO_V5_0_misma_sesion_v1_5.md`; con sincronización vertical ambas se mantienen a ~60 FPS: `*_vsync.md`) |
| 11 | Interfaz intacta | PASS | inicio 24 OK con la compilación final (carga, menú «Versión 1.5», transiciones, pausa, salida) y resoluciones 4/4 |
| 12 | Minimapa intacto | PASS | Resoluciones 4/4 (minimapa, botones, brújula y mapa completo dentro y sin solapes) y e2e. Único cambio: el destino «Caseta de control» a su nueva posición |
| 13 | Cámara intacta | PASS | ACC-11: en 14 casos por acceso, 1.ª y 3.ª persona quedan dentro del hueco real (pasillo, vestíbulo o hueco de la escalera) sin atravesar techo ni paredes. e2e e inicio (cámara aérea, libre y recorrido) sin errores. La toma «Caseta de control» del recorrido se movió 10 m al norte con la caseta |
| 14 | Sin objetos fuera de lugar en la zona corregida | PASS (revisión visual + construcción) | Láminas del centro y de accesos. Equipos fuera del gálibo de las locomotoras y con colisionador. Sin choque con bolardos, postes ni la escalera de la caseta (sonda de colisionadores). Capa de manchas recortada sobre el hueco de PC-4. Las galerías evitan el talud del relieve (≥ 2,8 m bajo el piso) y el agua de las cámaras (nivel 0 en todos los puntos con las cámaras llenas) |

## Errores encontrados y corregidos durante las pruebas

| Hallazgo | Corrección |
|---|---|
| Talud del relieve dentro de la galería de PE-3 (primer trazado en x 52–54) | Galería en x 50,9–52,9 |
| Agua de la cámara dentro de la galería (segundo trazado, al oeste) | Galería al este, nichos solo al oeste |
| Losa de la caseta sobre el hueco de la escalera: la tapaba y su colisionador impedía bajar | Losa en anillo |
| La cabeza atravesaba el techo al saltar | Tope de techo |
| `spawn()` (rescate, tecla R) llevaba al jugador al coronamiento | Primero el suelo cercano |
| Hoja de la puerta de PC-4 dentro del pasillo | Plegada contra la pared |
| Teléfono de PC-4 fuera del tramo; extintor de PE-3 en el vano | Reubicados |
| Tolerancia demasiado holgada de la prueba de cámaras en el vestíbulo (PASS falsos) | Corregida antes de dar el resultado |
| Extractor de cotas de la prueba con CRLF | Corregido |
