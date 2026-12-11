# MIRAFLORES LOCKS 4.1 · Pruebas de la carga, el menú y las transiciones (2026-11-23)

**Equipo:** Windows 10 Pro, NVIDIA Quadro RTX 4000 (ANGLE D3D11), Core i7-9700, 64 GB.
**Navegador:** Microsoft Edge sin ventana, controlado por CDP.

**Pruebas ejecutadas:**

| Comando | Qué cubre | Resultado |
|---|---|---|
| `node pruebas/prueba_inicio.mjs 1920 1080` | Prueba del inicio, con capturas | `Capturas_V4/inicio/resultado_1920x1080.txt` |
| `node pruebas/prueba_inicio.mjs 3840 2160` | Prueba del inicio a 4K, con capturas | `Capturas_V4/inicio/resultado_3840x2160.txt` |
| `ML_NOSHOT=1 node pruebas/prueba_inicio.mjs 1920 1080 …` | Tirones, sin capturas (cada captura detiene el renderizado) | `Capturas_V4/inicio/sin_capturas/resultado_1920x1080.txt` |
| `npm test` | Funciones existentes del simulador | `Documentacion/RESULTADOS_PRUEBAS.txt` |

| Criterio | Resultado |
|---|---|
| El juego inicia desde cero y aparece la nueva pantalla de carga | ✅ Capturas `*_carga_*.jpg`. Comparación con la imagen aprobada en `Capturas_V4/inicio/REFERENCIA_vs_JUEGO.jpg`. |
| La barra avanza con la preparación real | ✅ Nunca retrocede. Solo llega al 100 % cuando termina la carga, a los ~10 s. Mensajes por fase: texturas (en partes), agua, modelos, vegetación, navegación, materiales, iluminación y bienvenida. |
| Transición carga → menú sin pantallas negras | ✅ El fondo se abre hacia la escena 3D, que ya se renderiza detrás, y el menú aparece de forma escalonada. Captura `*_transicion_carga_menu.jpg`. |
| Menú como en la imagen aprobada, sobre la escena real | ✅ Las 8 opciones en el orden de la referencia, con «Iniciar recorrido» seleccionado. La cámara del menú se mueve lenta y continuamente (2,8 m en 1,5 s). |
| Teclado | ✅ ↑/↓ con ciclo. Enter y Espacio activan la opción seleccionada. |
| Iniciar recorrido: transición directa al juego | ✅ El menú se desvanece y la misma cámara desciende hasta las compuertas inferiores. Una doble pulsación inicia un solo recorrido. |
| Sin saltos de cámara | ✅ En todas las transiciones, el máximo por cuadro fue de 5,7 a 8,4 m y de 0,5 a 1,0°. |
| Sin congelamientos (sin capturas) | ✅ 0 cuadros de más de 50 ms en las 6 transiciones. Cuadro p95 de 17,3 a 17,5 ms y máximo de 18,7 a 46,4 ms, con sincronización vertical a 60 Hz. |
| Regreso al menú desde el juego | ✅ La cámara vuela de vuelta y el menú reaparece. |
| Exploración libre, Vista aérea, Tránsito de ejemplo y Vistas de referencia | ✅ Vuelo hasta la pose del modo y luego el modo con sus controles y su panel. Se probaron sucesivamente, volviendo al menú entre uno y otro. |
| Configuración gráfica y Controles | ✅ Panel sobre el menú en vivo. |
| Salir | ✅ No rompe el menú. En una pestaña normal muestra el aviso. |
| 1920×1080 y 3840×2160 | ✅ Todas las comprobaciones superadas en ambas resoluciones. |
| Funciones existentes (`npm test`) | ✅ 45 de 45: compuertas, enclavamientos, dos tránsitos completos, locomotoras, recorrido ×3, vertedero, viaducto, presets y consola sin errores. |
| Consola | ✅ Sin errores. |

**Rendimiento** (1920×1080, sin límite de cuadros, menú sobre la escena en vivo): 292 FPS en Bajo, 185 en Medio, 157 en Alto y 126 en Ultra.

**Tiempos de carga:**
- Carga del mundo: 9,1 a 9,6 s.
- Incluye unos 4 s de primeros cuadros, que antes ocurrían con el menú visible y congelado.
- Menú interactivo a los 12,1 s de abrir la página.

**Sin verificar:**
- Pantalla física a 4K: se probó con una ventana virtual de 3840×2160.
- Otros equipos o GPU integradas.
- Sonido audible: el navegador sin ventana no reproduce audio.
- Doble clic en el `.bat`.
