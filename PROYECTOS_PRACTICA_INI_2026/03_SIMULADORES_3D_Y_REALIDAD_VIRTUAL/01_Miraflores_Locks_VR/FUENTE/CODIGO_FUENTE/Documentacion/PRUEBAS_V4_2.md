# MIRAFLORES LOCKS 4.2 · Pruebas y validación (2026-11-23)

**Entorno**
- Windows 10 Pro, NVIDIA Quadro RTX 4000 (ANGLE D3D11), Core i7-9700, 64 GB.
- Microsoft Edge sin ventana, controlado por CDP.

| Prueba | Resultado |
|---|---|
| `npm test` (funciones del simulador) | ✅ **45 de 45**: compuertas, enclavamientos, dos tránsitos de 13 de 13 etapas, locomotoras sin superposición, recorrido ×3, vertedero, viaducto, presets y consola sin errores. Salida en `RESULTADOS_PRUEBAS.txt` |
| `ML_NOSHOT=1 node pruebas/prueba_inicio.mjs 1920 1080` (carga, menú y transiciones) | ✅ Todas las comprobaciones superadas. 0 cuadros de más de 50 ms en las 6 transiciones. Menú interactivo a los 12,7 s |
| Con sincronización vertical (presets de `npm test`) | ✅ 60 FPS en Bajo, Medio, Alto y Ultra |
| Rendimiento sin límite de cuadros (`pruebas/rendimiento.mjs`, misma sesión, 4.1 frente a 4.2) | Vista general sin cambios apreciables. Vista de Cocolí más baja, porque ahora tiene estructuras, pero por encima de 189 FPS en todos los niveles. Ver la tabla |
| Carga del mundo | 9,5 s, frente a 8,9 s de la 4.1 (+0,55 s: Cocolí, Corozal y relieve) |
| Comparación por sectores con el satélite | `Capturas_V4_2/comparacion/` (CMP_ y AD_): planta, Cocolí ×2, cauce sur, Corozal Oeste, vertedero, Centro de Visitantes y talleres |
| Foto contra juego | `Capturas_V4_2/foto_vs_juego/`: caseta (2026) y mula 119 (2025), cada una con el antes y el después |
| Antes/después con la misma cámara | `Capturas_V4_2/antes_despues/LAMINA_*.jpg`: 12 vistas (compuertas, mula, caseta, Centro de Visitantes, talleres, Cocolí ×2, Corozal ×2) |
| Calidad gráfica | Sin cambios en renderizador, resolución, sombras, reflejos, antialiasing, distancia de visión ni texturas. Triángulos en la vista general: 5,18 M → 5,23 M |

**FPS sin límite de cuadros, misma sesión.** Rango en 7 vistas. Entre paréntesis, la vista general y la de Cocolí.

| Calidad | 4.1 | 4.2 |
|---|---|---|
| Bajo | 275–944 (292 · 944) | 250–589 (260 · 589) |
| Medio | 176–386 (176 · 386) | 183–354 (183 · 354) |
| Alto | 176–300 (176 · 300) | 173–253 (173 · 236) |
| Ultra | 144–248 (144 · 248) | 144–203 (144 · 189) |

**Sin verificar:**
- otros equipos o GPU integradas;
- doble clic en el `.bat`;
- sonido audible;
- comparación con las fotos de Wikimedia Commons (bloqueadas en esta red).
