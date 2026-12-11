# Dimensiones, posiciones y fuentes · MIRAFLORES LOCKS v1.0

Todas las cifras viven en `src/core/config.js`. Cambiar un valor allí regenera la geometría al reconstruir.

**Fuentes**
- **[ACP]** pancanal.com/diseno-de-las-esclusas (dato oficial de la Autoridad del Canal de Panamá).
- **[WIK]** Wikipedia, artículo de Miraflores (resumen; usado solo como apoyo).
- **[MOD]** Imágenes del modelo entregado (`MIRAFLORES LOCKS/1–23.webp` y `PLANO1–14.webp`): disposición relativa.
- **[EST]** Estimado o derivado. No había plano acotado. Se puede corregir con planos reales.

> Las imágenes `PLANO*.webp` son vistas en alambre del mismo modelo comercial, no planos acotados. No hay
> archivos 3D (FBX/OBJ/GLB) ni CAD en la carpeta: la geometría se reconstruyó por código.

## Sistema de coordenadas
- Metros. Y hacia arriba; Y = 0 es el nivel medio del mar.
- −Z apunta al Lago Miraflores (norte aproximado) y +Z al Pacífico (sur). +X es el este, lado del Centro de Visitantes.
- El eje real de las esclusas va de NNO a SSE. Se supone un rumbo de ~332° hacia el lago **[EST]**. Solo afecta a la brújula y al sol.

## Cámaras y muros
| Elemento | Valor | Fuente |
|---|---|---|
| Ancho de cámara | 33,53 m (110 pies) | ACP |
| Longitud útil de cámara | 304,8 m (1000 pies) | ACP |
| Distancia entre ejes de compuertas que limitan una cámara | 320 m | EST |
| Niveles y vías | 2 niveles × 2 vías paralelas | ACP / MOD |
| Elevación total | ~16,5 m (54 pies) en dos etapas | ACP / WIK |
| Nivel del Lago Miraflores | 16,5 m | derivado de la elevación total |
| Nivel intermedio (cámaras igualadas) | 8,25 m | EST |
| Marea del Pacífico | ±3 m (no simulada; nivel medio 0) | EST ("variación extrema" según ACP) |
| Ancho del muro central | 18,3 m (~60 pies) | EST |
| Corona de los muros laterales | 16 m (incluye relleno) | EST |
| Coronamiento del tramo superior / inferior | 19,5 m / 12,0 m | EST (el desnivel y la rampa salen de MOD) |
| Rampa de las locomotoras entre niveles | z = 21 a 81 m (60 m, perfil en S) | MOD (forma) / EST (longitud) |
| Piso de la cámara superior / inferior | −5,5 m / −14,5 m | EST (calado ≥ 12,8 m) |

## Compuertas (hojas a inglete)
| Elemento | Valor | Fuente |
|---|---|---|
| Ancho × grosor de la hoja | 19,5 m × 2,1 m (64 × 7 pies) | ACP |
| Alturas | de 14,3 a 25 m (47 a 82 pies) | ACP |
| Las más altas | compuertas inferiores de Miraflores (marea del Pacífico) | ACP |
| Superiores (U), umbral +3,7 m | altura 14,8 m | EST, dentro del rango ACP |
| Intermedias (I) y centrales (M), umbral −5,0 m | altura 23,5 m | EST |
| Inferiores (L), umbral −14,0 m | altura 25,0 m | ACP (82 pies) |
| Ángulo de cierre | 18,4° (pendiente 1:3), vértice aguas arriba | EST (práctica usual) |
| Quicio (eje de giro) | dentro del muro, a ~1,74 m del paramento | derivado de la geometría |
| Nicho | 3 m de profundidad, aguas arriba del quicio | EST |
| Rueda maestra | 6,1 m de diámetro (20 pies), horizontal | ACP |
| Biela | une la rueda con la hoja a 5 m del quicio; se resuelve por cinemática | EST |
| Ubicación de los pares (eje z) | U1 −363, U2 −337, I −200, M1 −17, M2 +17, L1 +337, L2 +363 | MOD (disposición) / EST |

- Dobles en ambos extremos de la cámara superior: **[ACP]**. Dobles en el extremo inferior: **[MOD]**.
- Intermedias solo en la cámara superior (tramos de 400 + 600 pies): **[ACP]**, ya que las cámaras inferiores de Miraflores no las tienen.
- Recuento total: el modelo muestra 3 posiciones dobles por vía. Se añadió el par intermedio oficial, así que quedan 7 pares por vía y 14 en total, con 28 hojas.
- El recuento histórico exacto de Miraflores no se pudo verificar en la fuente oficial **[pendiente]**.

## Edificios y entorno
| Elemento | Representación | Fuente |
|---|---|---|
| Caseta de control | Sobre el muro central, junto a las compuertas centrales; arcadas sobre las vías; rótulo "MIRAFLORES LOCKS · PANAMA CANAL · 1913" | ACP (muro central de la cámara superior) / MOD (forma y rótulo) |
| Centro de Visitantes | Lado este, junto a la cámara superior; 4 plantas, terrazas escalonadas y torre | MOD / EST (medidas) |
| Locomotoras ("mulas") | 15,2 × 3,2 × 4,2 m, cabina central y cabrestantes | EST (forma según MOD imagen 13) |
| Vías | Remolque (con cremallera) junto al borde y retorno más atrás; 1,524 m de trocha | EST |
| Rótulos de distancia | Amarillos, en pies (110…1040), en los muros de las cámaras | MOD (atlas de texturas, imagen 23) |
| Vertedero de Miraflores | Al suroeste del lago, con 8 compuertas | EST: posición y forma aproximadas |
| Pedro Miguel | Silueta simple ~1,7 km al norte | EST: no forma parte del modelo |
| Ciudad de Panamá | Perfil lejano al sureste, muy atenuado por la atmósfera | EST |
| Lago, colinas, río y carreteras | Generados por procedimiento, coherentes con la disposición general | EST |

## Buque de demostración (solo en "Tránsito de ejemplo")
Es un portacontenedores genérico, sin librea real:
- 250 m de eslora, 32 m de manga y 11,5 m de calado (dentro de los límites Panamax: 294 × 32,3 × 12 m).

## Tiempos de la demostración [EST]
- Apertura o cierre de compuertas: ~2 min reales.
- Nivelación completa de 8,25 m: ~8 min reales.
- La velocidad por defecto es ×10 y se ajusta de ×1 a ×40.

## Qué falta o está simplificado
- Alcantarillas, válvulas y orificios del piso: no se representan; el llenado se ve como agitación del agua.
- Marea variable del Pacífico.
- Cadenas de defensa, cámaras de máquinas cubiertas y escaleras de las hojas. La maquinaria se muestra bajo una rejilla con fines didácticos.
- Estructura con arcos del muro lateral que aparece en la imagen 1 del modelo: su función no se pudo identificar con certeza, así que no se incluyó.
- Interiores de edificios.

---

## Anexo V2 · Cambios de dimensiones y nuevas fuentes (fotos reales del 2026-10-06)
Nueva etiqueta **[FOTO]**: la disposición se observó en las fotos o videos reales. Las proporciones medidas en las fotos siguen siendo **[EST]**, porque no hay planos acotados.

| Elemento | V1 | V2 | Fuente |
|---|---|---|---|
| Eje de la vía de remolque (cremallera) | 4,2 m del borde | **1,65 m** del borde | [FOTO] 113243, 115231 · [EST] |
| Cubierta del nicho de la hoja | Losa de hormigón de 0,9 m | **Chapa de acero de 0,30 m** a ras | [FOTO] 113243 · hipótesis [EST] |
| Foso de maquinaria | 2,5 m bajo rejilla | **3,2 m**, cerrado con losa de 0,60 m y tapas de registro | [FOTO] 115231 · [EST] |
| Tapas de registro | — | 4 × 8 m y 2,6 × 2,6 m, grises con borde amarillo, entre rieles | [FOTO] 115231 · [EST] |
| Bandeja superior de las hojas | 1,0 m bajo el coronamiento | **1,75 m**; pasarela +0,35 m; 3 escalones de 0,35 m | [FOTO] 110503, 121904 · [EST] |
| Barandal en los bordes de las cámaras | Barandal de cadena visible | **Sin barandal visible**; barrera invisible de juego | [FOTO] 110503, 113243, 115231, 121926 |
| Caseta de control | 17,3 × 23 m, arcada abierta | **11 × 29 m**, planta baja maciza de 8,5 m, pasaje central | [FOTO] 110421/422, 110502/503, 121844 · [EST] |
| Centro de Visitantes | Bloque arena, fachada oscura, terrazas escalonadas | Podio gris, bloque arena con ventanal en arco, muro cortina, terrazas apiladas, cubierta plana, anillos | [FOTO] 110435, 110444, 110318, 110438, 121856 · [EST] |

Con esto, la nota anterior "La maquinaria se muestra bajo una rejilla con fines didácticos" ya no se aplica a la V2. La maquinaria queda en un foso cerrado y solo se ve la biela a través del nicho.
