# MIRAFLORES LOCKS · Informe de la Etapa 1

*Simulador Interactivo 3D | Canal de Panamá · versión 1.0 · noviembre de 2026*

## 1. Resultado
Es un videojuego navegable de las Esclusas de Miraflores en un solo archivo HTML. Se abre en Windows con doble clic, sin instalación, servidor ni Internet.

Incluye:
- Las esclusas modeladas: dos niveles, dos vías y 28 hojas de compuerta animadas.
- Un entorno tropical: el Lago Miraflores, el cauce hacia el Pacífico, colinas con bosque, cielo con nubes y atmósfera.
- Navegación en primera persona, tercera persona y vista aérea, con colisiones.
- Compuertas interactivas con enclavamientos y niveles de agua.
- El tránsito de ejemplo con buque y locomotoras.
- Un recorrido cinematográfico.
- La interfaz completa en español.

- **Archivo de juego:** `MIRAFLORES_LOCKS.html` (0,7 MB; las texturas y la geometría se generan al iniciar).
- **Iniciador:** `INICIAR_MIRAFLORES_LOCKS.bat`.
- **Código editable:** `src\`.
- **Construcción:** `node herramientas\construir.mjs`.

## 2. Inspección de la carpeta `MIRAFLORES LOCKS`
| Archivos | Contenido | Uso |
|---|---|---|
| `1.webp` – `22.webp` | Renders a color de un modelo 3D comercial de Miraflores, con barcos, remolcadores y locomotoras | Disposición general; forma de muros, aletas, ensanche sur, rampa en S, caseta, Centro de Visitantes, casetas, postes, defensas amarillas y rótulos |
| `23.webp` | Atlas de texturas del modelo: hormigón, compuertas, tejas, rótulo "MIRAFLORES LOCKS · PANAMA CANAL · 1913" y rótulos de distancia en pies | Referencia para crear texturas propias y rótulos |
| `PLANO1` – `PLANO14.webp` | Vistas en alambre del mismo modelo | Confirmar la topología: nichos, compuertas dobles, rampas y edificios |

**Hallazgos:**
- No hay archivos 3D ni CAD (FBX, OBJ, GLB, DWG…), solo imágenes.
- Los "planos" no tienen cotas.
- La geometría se reconstruyó por código. Las medidas vienen de las fuentes oficiales o se estimaron, y todas quedaron documentadas (ver `DIMENSIONES_Y_FUENTES.md`).
- Los barcos del modelo no aparecen en el escenario principal, como se pidió.

**Representado en el modelo:**
- Esclusas, dos vías y dos niveles, con 3 posiciones de compuertas dobles por vía.
- Caseta de control y Centro de Visitantes.
- Locomotoras, casetas, iluminación y explanadas con caminos.

**Faltaba en el modelo y se completó:**
- Compuertas intermedias de la cámara superior (fuente ACP).
- Maquinaria de las compuertas.
- Terreno y vegetación tropical.
- Lago con orillas naturales y cauce hacia el Pacífico.
- Vertedero, carreteras, estacionamiento, silueta de Pedro Miguel y horizonte.

## 3. Investigación
- **Fuente oficial:** pancanal.com/diseno-de-las-esclusas.
  - Cámaras de 110 × 1000 pies.
  - Hojas de 64 × 7 pies, con alturas de 47 a 82 pies; las más altas están en las cámaras inferiores de Miraflores.
  - Rueda maestra de 20 pies y alcantarillas de 18 pies.
  - Llenado por gravedad.
  - Locomotoras sobre los muros con pendiente entre cámaras.
  - Caseta de control en el muro central.
  - Compuertas dobles en ambos extremos de la cámara superior e intermedias solo en esa cámara.
- La página específica de Miraflores en pancanal.com devolvió error 404. La elevación total de 54 pies (16,5 m) se tomó de Wikipedia.
- **Diferencias con Pedro Miguel y Cocolí:** Miraflores tiene **dos** niveles; Pedro Miguel, uno. Cocolí (neopanamax) no se modeló.

## 4. Tecnología elegida
- **Three.js (WebGL 2) en un HTML autocontenido**, como el simulador de Pedro Miguel que encontré en `D:\PMPM_trabajo\PASAMANOS_PEDRO_MIGUEL`.
- **Unreal Engine 5:** la carpeta `UE_5.0` no contiene el editor. Empaquetar exige Visual Studio y mucho espacio, y C: tiene solo ~3 GB libres. Se descartó en esta etapa.
- **Blender 5.0** está instalado, pero no hizo falta: todo el modelado es procedural y paramétrico. Así se puede ajustar con datos reales en `src\core\config.js`.

**Técnicas usadas:**
- Materiales PBR con texturas procedurales (hormigón con escurrimientos, acero remachado, tejas, césped, asfalto).
- Banda de humedad y algas según la oscilación del agua en cada tramo.
- Variación macro para romper la repetición.
- Agua con oleaje animado, fresnel, reflejo del cielo, brillo solar y turbulencia durante el llenado.
- Cielo propio con nubes en un cubemap HDR, que también sirve de iluminación ambiental (IBL).
- Sombras suaves que siguen a la cámara.
- Búfer de profundidad logarítmico, para ver kilómetros sin parpadeos.
- Bloom y gradación de color.
- Vegetación instanciada en dos niveles de detalle: unos 62 000 árboles y palmas.
- Geometría estática agrupada para reducir las llamadas de dibujo.

## 5. Estado: qué funciona y qué se verificó
Verificado con la prueba automática `pruebas\prueba_e2e.mjs`:
- Navegador real (Edge sin ventana) usando la GPU NVIDIA Quadro RTX 4000 de este PC.
- Resultados en `RESULTADOS_PRUEBAS.txt` y capturas en `Capturas\`.

| Función | Estado |
|---|---|
| Carga sin errores de consola (~9 s) | ✅ verificado |
| Menú principal: recorrido, exploración, aérea, tránsito, configuración, controles, salir | ✅ verificado visualmente |
| Recorrido cinematográfico con rótulos, que termina a pie en el mirador | ✅ verificado (capturas) |
| Primera y tercera persona: caminar, correr, saltar, volar | ✅ verificado (caminar, correr y rampa entre niveles) |
| Colisiones: barandales, muros y edificios; caída al agua con regreso al punto seguro | ✅ verificado |
| Caminar sobre la pasarela de una hoja cerrada | ✅ verificado |
| Cámara de tercera persona que no atraviesa objetos | ✅ implementado; revisión visual |
| Vista aérea: órbita, desplazamiento, zoom y selección con clic | ✅ implementado; capturas |
| Compuertas: abrir y cerrar, hojas sobre el quicio, rueda maestra y biela | ✅ verificado |
| Enclavamiento por nivel, por persona sobre la hoja y contra desbordes | ✅ verificado |
| Igualar niveles por gravedad, con agua agitada durante el llenado | ✅ verificado |
| Reiniciar operaciones y velocidad ×1 a ×40 | ✅ verificado |
| Tránsito de ejemplo: subida y bajada, en cualquier vía, con 13 etapas | ✅ verificado completo en ambos sentidos |
| Al terminar o detener el tránsito, el buque desaparece y el escenario se restablece | ✅ verificado |
| Calidad Bajo, Medio, Alto y Ultra; resolución, sombras, reflejos, posproceso, vegetación, hora del día, FOV, FPS y volumen | ✅ presets verificados; resto implementado |
| Rendimiento | ✅ 60 FPS (límite de la pantalla) en los 4 presets a 1600×900 en este PC |
| Controles personalizables (reasignar teclas, sensibilidad, invertir eje) | ✅ implementado; no automatizado |
| Pantalla completa | ✅ implementado (botón y F11) |
| Audio ambiente sintetizado (viento, agua, aves, motores) | ✅ implementado; no verificado de forma auditiva |

**Limitaciones de la verificación:**
- No se pudo probar automáticamente el bloqueo del ratón ni Esc, porque el navegador sin ventana no los permite. La lógica está implementada y debe probarse a mano.
- La medición de FPS está limitada a 60 por la sincronización vertical. El margen real de la GPU no se midió.

## 6. Mejoras necesarias para la Etapa 2
- **Fidelidad:**
  - Contrastar con planos acotados de la ACP: posiciones exactas de compuertas, alturas de muros, recuento oficial de pares, forma de las aletas, rampa y Centro de Visitantes.
  - Confirmar la orientación geográfica real.
- **Calidad visual:**
  - Reflejos planares en las cámaras.
  - Hierba en volumen cerca de la cámara.
  - Árboles con hojas en tarjetas en lugar de volúmenes.
  - Oclusión ambiental (GTAO) compatible con la profundidad logarítmica.
  - Más detalle en la fachada del Centro de Visitantes y en la caseta.
  - Interiores.
  - Iluminación nocturna completa.
- **Simulación:** alcantarillas y válvulas visibles, marea variable, varios buques y tránsito simultáneo en ambas vías. No se agregaron porque se pidió no hacerlo todavía.
- **Interacción:** escaleras mecanizadas de las hojas (como en Pedro Miguel) en lugar del escalón de 1 m.
- **Referencia de calidad:** GTA VI y God of War fueron el objetivo visual, **no se alcanzó esa calidad**. La versión actual es un simulador realista y fluido en el navegador, con una base modular lista para seguir mejorando.

## 7. Archivos originales
No se modificó, movió ni eliminó ningún archivo de la carpeta `MIRAFLORES LOCKS`. Todo el trabajo está en `MIRAFLORES_JUEGO_V1`.
