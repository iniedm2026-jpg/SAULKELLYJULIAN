# MIRAFLORES LOCKS · Cambios de la V2

*Actualización puntual de la V1 · noviembre de 2026*

La V2 es una **copia de la V1** (`..\MIRAFLORES_JUEGO_V1`, que no se tocó) con las cinco correcciones pedidas, las compuertas completadas y algunos detalles confirmados por las fotos reales.

**Lo que se conservó**
- Motor (three.js 0.170 + esbuild 0.24) y HTML autocontenido con su iniciador `.bat`.
- Materiales PBR de la V1, agua, cielo, iluminación, sombras, vegetación, terreno y colorimetría.
- Menús, controles, cámaras, recorrido guiado y tránsito de ejemplo.
- No se modificó ningún material de la V1. Solo se **añadieron** cinco materiales nuevos: chapa oxidada, canto de acero, tapa gris, borde amarillo y pasarela.

**Pruebas:** la verificación automática está en `Documentacion\RESULTADOS_PRUEBAS.txt` y la lista de verificación, en `Documentacion\PRUEBAS_V2.md`.

**Capturas antes y después:** están en `Capturas_V2\antes_despues\`.
- Se tomaron con el script `pruebas\comparar.mjs`, que coloca la cámara en las mismas coordenadas en la V1 y en la V2.
- Las vistas están en `pruebas\vistas_errores.mjs`.
- Ninguna imagen está retocada.

---

## Evidencia utilizada

| Recurso | Qué se extrajo |
|---|---|
| `01_ERRORES_CAPTURAS\01…05` | Los cinco defectos. Cada uno se reprodujo en la V1 antes de corregirlo. |
| Fotos `110421`, `110422`, `110502`, `110503` | **Caseta de control**:<br>- Bloque macizo con zócalo azul.<br>- Fachada larga: arco ciego, puerta en arco, rótulo, emblema y segunda puerta.<br>- Balcón corrido con antepecho.<br>- Planta alta con ventanas pequeñas.<br>- Alero blanco y techo de tejas de dos niveles con linternón.<br>- Extremo norte: gran arco, panel azul y escalera metálica.<br>- Tubería roja. |
| Foto `121844` / `121844(0)` | Interior de la caseta: **pasaje con una vía** que la atraviesa entre arcos, con zócalo azul. |
| Fotos `113243`, `115231` y fotogramas `121856_05/15` | **Bordes de las cámaras**:<br>- Canto de acero oxidado.<br>- Cremallera de la vía de remolque pegada al borde.<br>- **Sin barandal continuo**.<br>- Defensas amarillas. |
| Fotos `115231`, `110625` | **Muro central**:<br>- Tapas de registro grises con borde amarillo, siempre entre rieles.<br>- Vía central.<br>- Postes con rótulos de distancia algo apartados del borde.<br>- Casetas blancas con zócalo azul. |
| Fotos `110502`, `110503` y fotogramas `121904_05/30` | **Hojas de compuerta**:<br>- Bandeja superior de acero remachado.<br>- Pasarela gris elevada.<br>- Barandas amarillas con postes inclinados.<br>- Bita.<br>- Biela tubular negra que sale bajo el coronamiento. |
| Fotos `113635`, `113636`, `121926` y fotogramas `113639_*`, `115637_15` | Rampa entre niveles y caída del coronamiento entre la cámara superior y la inferior. |
| Fotos `110435`, `110444`, `110438`, `110318` y fotograma `121856_30` | **Centro de Visitantes**:<br>- Podio gris.<br>- Bloque de piedra arena con ventanal en arco.<br>- Muro cortina.<br>- Terrazas blancas apiladas sobre columnas redondas.<br>- Gran cubierta plana gris.<br>- Estructura de anillos de acero al norte. |
| Videos `04_VIDEOS_REALES_COMPRIMIDOS` | Revisados mediante los fotogramas `05_FOTOGRAMAS_DE_VIDEOS`. Sirvieron para confirmar la continuidad de bordes, cremallera, pasarelas y accesos. |

> **Las fotos no dan medidas exactas.** Todas las proporciones nuevas son **estimaciones** hechas sobre las fotos.
> - Llevan la etiqueta `[EST]` o `[FOTO]` en `src\core\config.js`.
> - Se resumen al final de este documento.

---

## ERROR 01 · Rejilla o malla junto a los rieles

**Qué estaba mal (V1)**
- En `src/world/locks.js`, cada foso de maquinaria llevaba una **rejilla oscura**.
- Esa rejilla cubría a la vez el nicho de la hoja y el foso: unos 9 m de ancho desde el borde.
- Pasaba bajo las tres vías del muro central, porque los fosos de ambos lados casi se juntaban.
- Además era semitransparente, así que se veía el fondo del foso bajo los rieles.

**Qué hay en la realidad** (fotos 115231, 110625 y 113243)
- No hay rejillas en el coronamiento.
- Los fosos están cerrados con **tapas de registro grises con borde amarillo pintado**, a ras del piso y siempre **entre** los rieles.
- El nicho de la hoja queda bajo el coronamiento: junto al borde se ve una chapa de acero oxidada y la cremallera.

**Cambios**
- `locks.js`:
  - Se eliminó la rejilla.
  - El **nicho** de la hoja se cubre con una **chapa de acero** de 0,30 m a ras del coronamiento. Es caminable.
  - El **foso** se cierra con una **losa de hormigón** de 0,60 m. Su profundidad pasa de 2,5 a 3,2 m, para alojar la rueda maestra.
  - El foso sigue abierto hacia el nicho, para que pase la biela.
  - Sobre cada foso hay una **tapa gris con borde amarillo** de 4 × 8 m, y otra pequeña de 2,6 × 2,6 m algo aguas arriba.
  - Las tapas se colocan entre la vía de remolque y la vía central. Hay al menos 0,8 m libres hasta cualquier riel.
  - Las tapas que caen bajo la caseta se recortan o se omiten.
- `materials.js`: se añadieron los materiales `rustPlate`, `hatch` y `hatchBorder`.
- `config.js`: `pitDepth`, `pitLid` y `recessPlate`.

**Resultado:** se ve coherente desde arriba y a pie. No hay paños suspendidos ni cruces con rieles, y se camina por toda la superficie.

---

## ERROR 02 · Caseta o torre de control

**Qué estaba mal (V1)**
- Era una arcada abierta de pilares, con la planta alta como una banda de ventanas altas.
- El rótulo era un plano a 1,45 m bajo la cornisa, **en el hueco de los arcos**. Se veía flotando entre los pilares.
- No se parecía al edificio real.

**Cambios** (`buildings.js`, bloque *Caseta de control*, reescrito; dimensiones en `config.js → CONTROL_HOUSE`)
- **Planta y altura:** 11 × 29 m en planta. Planta baja maciza de 8,5 m, con **zócalo azul**.
- **Fachadas largas** (hacia las cámaras), de sur a norte en la fachada este:
  - **arco ciego**;
  - **puerta en arco**, con el **rótulo "MIRAFLORES LOCKS / PANAMA CANAL / 1913" pintado sobre la fachada** encima;
  - **emblema** (estrella y "CANAL DE PANAMÁ", dibujado de forma simplificada);
  - **segunda puerta en arco**, más ventanas pequeñas altas.
- **Rótulos:** van en planos pegados a la fachada maciza (desfase de polígonos). Ya no hay huecos detrás.
- **Pasaje de la vía central** (foto 121844): la vía de retorno atraviesa la planta baja por un pasaje de 4,8 m.
  - Tiene **arcos en ambos extremos** y zócalo azul interior.
  - Una locomotora cabe holgadamente.
  - Se puede cruzar a pie, y las paredes tienen colisión.
- **Vías de remolque:** pasan **por fuera** de la caseta, junto a los bordes del muro central.
- **Plantas superiores:**
  - Balcón corrido con antepecho macizo.
  - Planta alta con ventanas pequeñas, más el ventanal de la sala de control en la esquina noreste y en el extremo norte.
- **Cubierta:** alero blanco, techo de tejas a cuatro aguas y **linternón** con celosías y su propio techo, como en la foto.
- **Extremo norte:**
  - Rótulo pequeño "MIRAFLORES 1913".
  - **Cuerpo revestido en azul** elevado sobre pilares.
  - **Escalera metálica** hasta el alero, con antena.
  - Tubería roja contra incendios en la esquina.
- Las luminarias, bolardos y postes de rótulos que caían dentro de la caseta se desplazan o se omiten.

**Supuestos** (no se fotografió)
- La fachada oeste es simétrica a la este (giro de 180°).
- El extremo sur repite el arco del pasaje.

---

## ERROR 03 · Locomotoras superpuestas

**Causa (V1)**
- `parkedLocomotives()` (`locomotive.js`) colocaba unidades estacionadas **sobre las vías de remolque**: `O-rem`, `C-remO`, `C-remE` y `E-rem`.
- Esas son las mismas vías que usa el tránsito de ejemplo.
- `transit.js` movía sus cuatro locomotoras sin conocer a las demás y las atravesaba.
- Lo mismo pasaba si se iniciaba el recorrido guiado con un tránsito en marcha.
- Se reprodujo en la V1: la captura "antes" muestra la locomotora móvil exactamente encima de la estacionada en `C-remE`, z = −110.

**Cambios**
- `locomotive.js`: nuevo **registro de ocupación de vías** (`TrackRegistry`, `trackRegistry`).
  - Cada unidad ocupa su tramo de vía.
  - La distancia mínima entre centros es de **19,2 m**: largo de 15,2 m + 4 m de margen.
  - `isFree()` impide **crear** una unidad sobre otra.
  - `clampMove()` impide **avanzar** dentro del tramo de otra.
- **Estacionadas:** solo en **vías de retorno** (sin cremallera). Se descartan si caen sobre una vía de remolque o sobre otra unidad.
- `transit.js`:
  - Las cuatro unidades se registran al crearse, buscando un hueco libre.
  - En cada cuadro, su avance se limita con `clampMove()`.
  - Al detener o terminar el tránsito, se retiran del registro.
  - La separación proa/popa usa la misma regla.
- **Altura sobre la rampa:** `placeOnTrack()` ya apoyaba los bogíes sobre el riel. La prueba ahora mide el desvío de cada bogíe respecto al riel, incluso en la rampa.

**Verificación**
- La prueba e2e mide la distancia entre **todas** las locomotoras (estacionadas y móviles) en:
  - dos tránsitos completos (Este subida, Oeste bajada);
  - tres repeticiones del recorrido guiado con un tránsito activo.
- Resultados en `RESULTADOS_PRUEBAS.txt`.

---

## ERROR 04 · Rampa, rieles y barandas mal conectados

**Qué estaba mal (V1)**
- Junto a los bordes había **barandales de cadena** con postes cada 2,5 m.
- Sus postes se apoyaban sobre la rejilla semitransparente de los fosos, que parecía hundida. Daba la impresión de postes sin apoyo.
- Seguían la pendiente de la rampa.
- Se interrumpían de forma brusca en los accesos a las hojas.
- Las fotos reales **no muestran barandal continuo** en los bordes de las cámaras.

**Cambios** (`locks.js`)
- **Barandales:**
  - Se retiraron los barandales visibles de los bordes de las cámaras.
  - Se mantienen los de las aletas norte, el ensanche sur y los extremos de los muros guía, que no aparecen en las fotos.
  - Se conserva una **barrera de seguridad invisible** de 1,6 m en el canto. Sigue la rampa sin cortes, no bloquea la cámara en tercera persona y deja los accesos a las pasarelas de las hojas.
- **Vía de remolque:**
  - Su eje pasa de 4,2 m a **1,65 m** del borde (`DIM.rackEdge`), como en las fotos.
  - Cremallera en un canal oscuro más ancho (0,52 m).
  - Rieles, cremallera y canal siguen el coronamiento sin cortes a lo largo de la rampa.
- Nuevo **canto de acero oxidado** continuo en todos los bordes de las cámaras, también en la rampa.
- **Bolardos y rótulos de distancia:** se desplazan a 3,5 y 3,6 m del borde. Antes caían sobre la vía de remolque.
- **Locomotoras:** ruedas a la altura del riel en la rampa (ver Error 03).

**No modificado (limitación)**
- El **perfil de la rampa** (z = 21 a 81, curva suave de 19,5 a 12 m) es el de la V1.
- Las fotos 113636 y 121926 sugieren que, en la realidad, el coronamiento cae en una curva más corta y la vía de las locomotoras baja por una estructura de acero.
- Sin medidas no se rehízo: cambiarlo alteraría el tránsito y las colisiones. Queda pendiente.

---

## ERROR 05 · Centro de Visitantes

**Qué estaba mal (V1)**
- Una torre arena con ventanas punteadas.
- Una fachada de **paneles oscuros dominantes**.
- Terrazas escalonadas hacia el oeste, que no corresponden al edificio.

**Cambios** (`buildings.js`, bloque *Centro de Visitantes*, reescrito; misma ubicación en `POI.visitorCenter`)
- De norte a sur:
  - **Podio gris** de placas grandes, con franja de vidrio.
  - **Bloque de piedra color arena** de 21,5 m con un **gran ventanal en arco** de 7,4 m, con montantes, en las fachadas oeste y norte. Lleva un cilindro de piedra en la esquina y una pérgola de acero oscuro arriba.
  - **Muro cortina** retranqueado, de vidrio con montantes blancos y franjas de forjado.
  - **Terrazas-mirador** blancas, **apiladas** en tres niveles cada 4,5 m, con el mismo voladizo de 9,5 m hacia las esclusas.
- **Terrazas:** sobre **columnas redondas** blancas, con barandal de vidrio.
- **Cubierta:** una **gran losa plana de borde gris** corona el muro cortina y las terrazas.
- Al norte, **estructura de acceso con dos anillos de acero**, plataforma con barandal, escalera y cubierta ligera (fotos 110318 y 110438).
- **Interacción:**
  - **E** en la entrada sur, en planta baja, sube a la terraza superior; E en la terraza baja.
  - El recorrido guiado termina en esa terraza.
  - Colisiones en volúmenes, columnas, barandales y escalera.
- **Materiales:** los de la V1 (`tan`, `white`, `glass`, `glassRail`, `whiteMetal`). Ya no hay paneles oscuros dominantes.
- `vegetation.js`: la zona sin árboles ornamentales se amplía hacia el norte para incluir los anillos.

**Limitaciones**
- El edificio está en obras (malla verde y andamios en las fotos), así que su estado final no se ve completo.
- Las caras este y sur, y la planta exacta, no se fotografiaron y son aproximadas.
- La posición de la estructura de anillos es aproximada.

---

## Compuertas (hojas, maquinaria y colisiones)

La V1 ya tenía 28 hojas con su cinemática: quicio, ángulo de inglete, rueda maestra y biela. **No se duplicaron ni se rehízo el sistema.** Cambia lo que se ve y lo que se pisa (`gates.js`):

- **Hojas abiertas:** se alojan **bajo la chapa del nicho** sin atravesarla.
  - En la V1 los pasamanos atravesaban la tapa del nicho al abrir.
  - Ahora la bandeja superior queda 1,75 m bajo el coronamiento (`DIM.leafDrop`).
  - Lo verifica la prueba: holgura medida en cada hoja abierta.
- **Parte superior según las fotos:**
  - Bandeja con borde.
  - **Pasarela gris elevada** sobre pedestales.
  - **Barandas amarillas con postes inclinados** alternados y pasamanos intermedio.
  - **Bita.**
- **Acceso sin saltar:** tres **escalones** de 0,35 m desde el coronamiento hasta la pasarela. Sustituye al escalón de 1 m de la V1.
- **Biela:** ahora es un **tubo negro**, como en las fotos. Sale a la altura de la bandeja, bajo el coronamiento.
  - La rueda maestra queda dentro del foso cerrado.
  - La biela se ve desde la cámara, a través del nicho.
- **Colisiones:** bandeja, pasarela y escalones son caminables y giran con la hoja. Las barandas bloquean.
  - El enclavamiento "persona sobre la hoja" reconoce todas esas superficies.
- **Sin cambios:** kinemática de apertura, operaciones, enclavamientos, niveles y agua (`operations.js`, `water.js`).

---

## Otros detalles confirmados por las fotos

- **Casetas de operador** sobre los muros: zócalo azul (fotos 110320 y 115231).
- **Recorrido guiado:** el rótulo de la caseta menciona el pasaje de la vía central, y el encuadre se ajustó al nuevo edificio.
- **Menú:** "Versión 2.0". El iniciador muestra "MIRAFLORES LOCKS V2".

## Archivos modificados

| Archivo | Cambio |
|---|---|
| `src/core/config.js` | Nuevos `rackEdge`, `recessPlate`, `pitLid`, `leafDrop`, `CONTROL_HOUSE`; `pitDepth` 3,2; altura de hojas; etiqueta `[FOTO]`. |
| `src/world/locks.js` | Vías de remolque junto al borde; chapas de nicho y losas de foso; tapas grises; canto oxidado; barrera invisible; bolardos y rótulos reubicados. |
| `src/world/gates.js` | Parte superior de las hojas (pasarela, escalones, barandas, bita); biela tubular; colisiones y ocupación. |
| `src/world/buildings.js` | Caseta de control y Centro de Visitantes reconstruidos; zócalo azul de las casetas; funciones `archShape`, `archPlane`, `archFrame` y `emblemTexture`. |
| `src/world/locomotive.js` | Registro de ocupación de vías; estacionadas solo en vías de retorno. |
| `src/sim/transit.js` | Locomotoras del tránsito registradas y limitadas por el registro. |
| `src/world/materials.js` | Cinco materiales nuevos (los de la V1 no cambian). |
| `src/world/vegetation.js` | Zona sin árboles ampliada (Centro de Visitantes y anillos). |
| `src/player/cameras.js` | Encuadre y rótulo de la caseta en el recorrido. |
| `src/ui/ui.js` | "Versión 2.0". |
| `pruebas/prueba_e2e.mjs` | Pruebas nuevas: pasarela y escalones, holgura de hojas abiertas, mirador, pasaje de la caseta, superposición de locomotoras, apoyo en la rampa, recorrido ×3 con tránsito. |
| `pruebas/comparar.mjs`, `pruebas/vistas_errores.mjs` | Nuevos: capturas antes/después desde coordenadas idénticas. |
| `INICIAR_MIRAFLORES_LOCKS.bat` | Título "V2" (misma lógica; CRLF y ASCII). |
| `herramientas/lamina_antes_despues.py` | Nuevo: une cada par de capturas antes/después en una lámina rotulada. |
| `package.json`, `package-lock.json` | Versión 2.0.0 (mismas dependencias). |
| `LEEME.txt` | Nota inicial que remite a `LEEME_V2.txt` (el resto es el de la V1). |

## Estimaciones e hipótesis (sin planos acotados)

| Dato | Valor V2 | Base |
|---|---|---|
| Eje de la vía de remolque desde el borde | 1,65 m | Fotos 113243 y 115231 (cremallera pegada al canto); ancho de locomotora 3,2 m [EST] |
| Caseta: planta | 11 × 29 m | Perspectiva de 110422/110503 (largo/ancho ≈ 2,6); debe caber entre las vías de remolque |
| Caseta: alturas | Planta baja 8,5 m; balcón 0,45 + antepecho 1,1 m; planta alta 3,4 m; alero 0,6 m; techos 2,1 + 1,0 m | Proporciones medidas en 110422 |
| Pasaje de la caseta | 4,8 m de ancho; arco de 4,5 m, con clave a 5,6 m | Fotos 121844 y 110422 |
| Tapas de registro | 4 × 8 m y 2,6 × 2,6 m | Foto 115231 |
| Chapa del nicho / losa del foso | 0,30 m / 0,60 m | Hipótesis de diseño: la hoja abierta se aloja bajo el coronamiento |
| Bandeja de la hoja bajo el coronamiento | 1,75 m | Fotos 110503 y 121904 (bandeja claramente más baja que el canto) |
| Centro de Visitantes | Bloque de 28 × 22 × 21,5 m; terrazas cada 4,5 m con voladizo de 9,5 m; cubierta a 18 m | Fotos 110435, 110444, 121856_30 |
| Anillos de acceso | Radio 6,8 m, en x = 78, z = −176/−156 | Fotos 110318 y 110438 (posición aproximada) |

## Pendiente o no resuelto

- **Planos acotados de la ACP:** todas las medidas nuevas son estimaciones fotográficas.
- **Rampa:** perfil real de la caída del coronamiento y estructura de acero de la vía inclinada (ver Error 04).
- **Fachada oeste y extremo sur de la caseta, e interior:** no fotografiados.
- **Centro de Visitantes:** caras este y sur, estado final tras la obra y posición exacta de los anillos.
- **Recesos de las hojas:** la cubierta de chapa es una hipótesis coherente con las fotos, no está verificada.
- **Barrera invisible en los bordes:** es una decisión de juego para evitar caídas. No existe en la realidad.
- **Verificación manual pendiente:** ratón y Esc no se pueden probar en el navegador sin ventana de las pruebas.
