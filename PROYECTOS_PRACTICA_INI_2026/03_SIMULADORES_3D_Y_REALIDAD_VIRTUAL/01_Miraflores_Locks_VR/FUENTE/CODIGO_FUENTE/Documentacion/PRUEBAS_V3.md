# MIRAFLORES LOCKS V3 · Verificación final (2026-11-20)

**Entorno de prueba**
- Equipo: Windows 10 Pro, NVIDIA Quadro RTX 4000 (ANGLE D3D11), Core i7-9700, 64 GB.
- Navegador: Microsoft Edge sin ventana, controlado por CDP, a 1600×900.

**Registros**
- `RESULTADOS_PRUEBAS.txt`: prueba e2e.
- `RENDIMIENTO_V3.md`: rendimiento.
- `Capturas_V3/`: evidencia visual.

**Leyenda**
- ✅ ejecutado y superado.
- 👁 inspeccionado visualmente en capturas del juego real.
- ⚠ no automatizable; queda pendiente de verificación manual.

| Criterio pedido | Estado | Resultado / evidencia |
|---|---|---|
| Correspondencia visual con las referencias | 👁 | `Capturas_V3/planta/PLANTA_V2_satelite_V3.jpg` (planta V2, satélite y V3 en el mismo marco) y 9 láminas `Capturas_V3/antes_despues/LAMINA_*.jpg` (V2 y V3 con la misma cámara, en los ángulos de las fotos de 2023 a 2026). Las aproximaciones están en `CAMBIOS_V3.md` §3. |
| Logotipo y rótulos visibles | ✅ 👁 | Logotipo original en la carga, el menú, la caseta y la entrada del IMAX. Rótulos "MIRAFLORES LOCKS / PANAMA CANAL / 1913", "CENTRO DE VISITANTES MIRAFLORES" e "IMAX". |
| Sin geometría superpuesta, huecos ni objetos flotantes | 👁 ✅ | Edificios con base bajo el punto más bajo del terreno; explanadas aplanadas. Tras verlo en capturas se corrigieron el ala del CVM que invadía 1 m el muro y las carpas con caras invertidas. Las hojas abiertas quedan bajo la chapa del nicho (holgura de 4 cm medida). |
| Caminos y carreteras conectados | 👁 | Trazados OSM continuos; los tramos dentro de la zona de los muros se cortan a propósito. Los puentes interpolan su cota entre extremos. |
| Colisiones, escaleras y accesos | ✅ | Barrera de borde, rampa entre niveles, escalones y pasarela de la hoja, pasaje de 34 m de la caseta, muros de la caseta y mirador del CVM (tecla E). Hay colisión en el IMAX, la escalinata, el vertedero y los edificios auxiliares a menos de 1,4 km. |
| Compuertas y enclavamientos | ✅ | 11 comprobaciones (niveles, desbordes, persona sobre la pasarela). |
| Tránsitos completos de subida y bajada | ✅ | Vía Este de subida y vía Oeste de bajada: 13 de 13 etapas cada una. El buque desaparece y el escenario se restablece. |
| Separación entre locomotoras | ✅ | Mínimo de 19,2 m entre centros (largo 15,2 m) en dos tránsitos y en tres repeticiones del recorrido con tránsito activo. |
| Velocidad coherente con distintos FPS | ✅ (diseño) | Simulación a paso fijo de 1/60 s (`main.js`) y física al caminar en subpasos de ≤ 1/30 s (`player.js`). Las pruebas pasan a 60 FPS. No se forzó un escenario de pocos FPS en una GPU lenta. |
| Consola sin errores | ✅ | 0 errores; solo el registro informativo de tiempos de carga. |
| Rendimiento por nivel de calidad | ✅ | Sin límite de cuadros: Bajo 286–445 FPS, Medio 194–289, Alto 177–264, Ultra 148–212. Con sincronización vertical, 60 FPS estables. Detalle en `RENDIMIENTO_V3.md`. |
| Carga comprensible y errores identificados | ✅ | Barra de carga por etapas; el tiempo de cada etapa se anota en la consola. Si la carga falla se muestra el mensaje de error. Carga completa: 9,1 s. |
| Recorrido grabado | ✅ | `Capturas_V3/recorrido_V3.webm` (61,7 s, 1600×900, VP9, grabado del lienzo real; sin los rótulos HTML). |
| Doble clic en el `.bat` | ⚠ | Mismo iniciador de la V2 (CRLF y ASCII verificados) con el título cambiado. Probar con doble clic. |
| Ratón (bloqueo del puntero), Esc y audio | ⚠ | Sin cambios respecto a la V2; el navegador sin ventana no los puede probar. |
| Otros equipos o GPU integradas | ⚠ | Solo se midió en este PC. |
