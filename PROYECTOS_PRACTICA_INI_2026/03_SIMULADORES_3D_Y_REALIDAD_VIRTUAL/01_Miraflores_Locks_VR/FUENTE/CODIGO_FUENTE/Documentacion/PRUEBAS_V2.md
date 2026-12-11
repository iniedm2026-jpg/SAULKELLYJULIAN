# MIRAFLORES LOCKS V2 · Verificación (lista de `07_PRUEBAS_Y_VALIDACION/CRITERIOS_DE_ACEPTACION.md`)

**Equipo de prueba**
- Este PC: Windows 10 Pro, NVIDIA Quadro RTX 4000.
- Navegador: Microsoft Edge en modo sin ventana, conectado por DevTools (CDP) y usando la GPU real (ANGLE D3D11).
- Resolución: 1600×900.

**Registro automático:** `RESULTADOS_PRUEBAS.txt`, generado por `node pruebas\prueba_e2e.mjs`.

**Leyenda**
- ✅ = ejecutado y superado.
- 👁 = verificado visualmente en capturas del juego real.
- ⚠ = no se puede automatizar; queda la verificación manual.

## A. Comparación visual

| Criterio | Estado | Evidencia |
|---|---|---|
| Malla antes/después: no se extiende fuera de lugar ni solapa rieles | ✅ 👁 | `Capturas_V2\antes_despues\LAMINA_e01_rejilla.jpg`. Ya no hay rejilla: tapas grises con borde amarillo entre rieles y chapa sobre el nicho. |
| Caseta antes/después: forma y proporciones según fotos reales | 👁 | `LAMINA_e02_caseta.jpg`. Comparables con las fotos 110421/110422/121844: `Capturas_V2\fotos_comparables\V2_caseta_noreste.jpg`, `V2_caseta_norte.jpg` y `V2_caseta_pasaje.jpg`. |
| Locomotoras antes/después: separación verificable | ✅ 👁 | `LAMINA_e03_locomotoras.jpg`. Separación medida ≥ 19,2 m entre centros (largo 15,2 m) en dos tránsitos y en tres recorridos. |
| Rampa y barandas antes/después: sin elementos colgantes ni apoyos ilógicos | ✅ 👁 | `LAMINA_e04_rampa.jpg`. Sin barandales sobre la rejilla; vía, cremallera y canto continuos en la rampa; locomotoras apoyadas (desvío ≤ 1 cm). |
| Centro de Visitantes antes/después: corresponde a las referencias | 👁 | `LAMINA_e05_visitantes.jpg`. Comparables con 110435 y 121856_30: `V2_vc_desde_muro_este.jpg` y `V2_vc_desde_compuertas.jpg`. |
| Compuertas abiertas y cerradas: encaje y colisiones | ✅ 👁 | `Capturas_V2\compuertas\` (centrales y inferiores, cerradas y abiertas). Hojas abiertas bajo la chapa del nicho, con holgura de 4 cm medida. Pasarela, escalones y barandas con colisión. |
| Calidad visual: se conservan cielo, vegetación, agua, reflejos, iluminación y texturas de la V1 | 👁 | Mismos materiales, shaders y presets. `Capturas_V2\vistas_generales\` reproduce las 17 vistas de la V1 (compárense con `Capturas\v1_*`). |

## B. Pruebas funcionales

| Criterio | Estado | Resultado |
|---|---|---|
| Doble clic en el `.bat` abre el HTML V2 sin servidor ni Internet | ⚠ | El `.bat` es el de la V1 (probado en la etapa 1) con solo el título cambiado. Conserva CRLF y ASCII y abre el HTML de su propia carpeta (`%~dp0`). Probarlo con doble clic. |
| Inicio, menú y configuración gráfica | ✅ | Carga en 8,9 s, sin errores (41 pruebas automáticas superadas). Presets Bajo, Medio, Alto y Ultra aplicados. El menú muestra "Versión 2.0". |
| Recorrido cinematográfico sin romperse con locomotoras | ✅ | 3 repeticiones con un tránsito activo. Siempre termina en el mirador (primera persona) y nunca hay locomotoras superpuestas. |
| Primera persona, tercera persona y cámara aérea | ✅ | Usadas en las pruebas y en 17 vistas a 60 FPS. |
| Interacciones del edificio y mirador | ✅ | E en la entrada sur sube a la terraza superior; E en la terraza baja. |
| A pie no se atraviesan muros; pasarelas sin huecos | ✅ | Barrera de borde. Muros de la caseta (solo se atraviesa por el pasaje). Bajada y subida por los escalones de la hoja. Rampa entre niveles. |
| Locomotoras no se montan en tres repeticiones del recorrido | ✅ | Separación mínima de 19,2 m. |
| Tránsito en ambos sentidos y ambas vías, sin choques ni barcos permanentes | ✅ | Vía Este (subida) y vía Oeste (bajada) completas, 13/13 etapas. El buque desaparece y el escenario se restablece. La combinación de vía y sentido es libre en el diálogo; usa el mismo código. |
| Pausar, reiniciar y detener el tránsito; limpieza al salir | ✅ | Detener retira el buque y las locomotoras del registro de vías. Los botones de pausa y reinicio son los de la V1 (sin cambios). |
| Abrir y cerrar compuertas con pivotado, animación y estados seguros | ✅ | Enclavamientos por nivel, por persona sobre la pasarela y contra desbordes. |
| Velocidad razonable; sin fallos de consola ni regresión de FPS | ✅ | 60 FPS (límite de la pantalla) en las 17 vistas y en los 4 presets. 0 mensajes de consola. |
| `npm run build` reconstruye el HTML desde las fuentes | ✅ | `MIRAFLORES_LOCKS.html` de 0,68 MB, en ~0,1 s. |
| Ratón (bloqueo del puntero) y Esc | ⚠ | El navegador sin ventana no permite bloquear el puntero. La lógica no cambió respecto a la V1; probar a mano. |
| Audio | ⚠ | Sin cambios respecto a la V1. No se verificó de forma auditiva. |

## C. Evidencia y entrega

| Criterio | Estado |
|---|---|
| `CAMBIOS_V2.md` explica por archivo qué se modificó y por qué | ✅ |
| Indica qué fotos y videos sustentan cada corrección | ✅ |
| Señala los ajustes estimados (sin planos acotados) | ✅ (tabla de estimaciones en `CAMBIOS_V2.md` y anexo de `DIMENSIONES_Y_FUENTES.md`) |
| V1 intacta y V2 separada | ✅ La V1 es idéntica, archivo por archivo, a la copia del paquete; solo contiene además el zip que subió el usuario. |
| Instrucciones claras para Windows 11 | ✅ `LEEME_V2.txt` |
| Capturas del juego real, sin retoque | ✅ Tomadas con `pruebas\comparar.mjs` y `pruebas\capturas.mjs`. Las láminas solo colocan V1 y V2 lado a lado con un rótulo. |
