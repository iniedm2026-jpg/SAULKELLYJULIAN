# Bitácora v1.5

**Repositorio:** `MIRAFLORES LOCKS\MIRAFLORES_JUEGO_v1.5`, copia de la 5.0 con git.
- Etiqueta `base-v5.0` = punto de partida.
- La carpeta y el ZIP de la 5.0 siguen intactos.

**Motor:** three.js 0.170 (WebGL 2), compilado con esbuild en un único HTML autocontenido (2,59 MB).

**Calidad gráfica:** sin cambios en la resolución de render, los niveles de calidad, las sombras, el antialiasing, la anisotropía, el posproceso y las texturas existentes.

## Fase 1 · Respaldo
- Copia de la 5.0 a `MIRAFLORES_JUEGO_v1.5` con la etiqueta `base-v5.0`.
- Se revisó el paquete completo antes de modificar:
  - las 13 imágenes (juego, satélite, fotos, fotos anotadas, mapas de pared) y las 2 hojas de contacto de las 360;
  - 25 fotos 360 (`GS__0007…0031`, `GP__0009`);
  - el video del recorrido por PE-3, extraído en 24 fotogramas, uno cada 2,3 s.

## Fase 2 · Puente
- Con el eje de OSM a la vista se encontró la causa: el filtro incluía las rampas del «Bulevar de las Américas».
- Se corrigió el filtro y se regeneraron los datos.
- Se rehízo la estructura con la foto de referencia (vano de 344 m como escala).
- Lámina antes / referencia / después. Commit `763048f`.

## Fase 3 · Centro de Miraflores
- **Comparación 03 ↔ 04.**
- **Caseta:** la escala inicial, deducida del largo del techo, daba un 10 % de más. Se corrigió con el ancho de la cámara (33,53 m).
- **Caseta 10 m al norte**, medida con las bisagras de M1 y M2.
- **Recorte del muro central calibrado** con las tapas de M1 (a lo largo) y con los paramentos (a lo ancho).
  - Una primera lámina con la escala horizontal mal estimada sugería la vía de retorno 1,6 m al este.
  - El perfil de intensidad transversal la ubicó en el eje (±0,3 m), como en el juego. Se corrigió la calibración, no la vía.
- **Inventario de 12 objetos** del satélite, cruzado con la foto 15 (solo objetos bajos).
- **Modelado:** tapas, gabinetes, tapas redondas y capa de manchas.
  - La primera versión de las manchas mostraba círculos de borde duro; se rehízo con degradados difusos.

## Fases 4 y 5 · PE-3 y PC-4

**Primer intento de PE-3 (galería en x 52–54):**
- La pared este del pasillo se veía oscura.
- Con `pruebas/sonda.mjs` se midió el relieve: sube de −30 a 19,6 m entre x 50,3 y 53,3, dentro del muro este. Era el talud del terreno, y además habría bloqueado al jugador y a la cámara en 3.ª persona.

**Segundo intento (galería al oeste de la escalera):**
- Apareció el agua de la cámara: la malla llega a x 46,18.
- La 360 GS__0011 y el mapa del video ubican la puerta al ESTE.

**Solución final:**
- Galería al este, en x 50,9–52,9, donde el relieve queda ≥ 2,8 m bajo el piso.
- Nichos solo al oeste.

**Correcciones de las capturas:**
- **Losa de la caseta:** tapaba el hueco de la escalera. Desde arriba no se veía la escalera y su colisionador caminable impedía bajar. Ahora es un anillo.
- **Hoja de la puerta:**
  - antes sobresalía 0,56 m en el pasillo de PC-4;
  - ahora queda plegada contra la pared;
  - el teléfono de PC-4 quedaba fuera del tramo y el extintor de PE-3 caía en el vano.
- **Escalera:**
  - se veía sobreexpuesta y sin cantos; ahora tiene banda antideslizante en la nariz;
  - el pasamanos remata contra la pared en ambos extremos.
- **Piso:** concreto gris pintado (video), con chapa estriada solo en los nichos.

**PC-4:**
- Se sacó del gálibo de la locomotora central.
- Se desplazó 1,3 m al sur para coincidir con el satélite (alero norte en z −11,8, aleros de 1,8 m).
- Las tapas pequeñas de M1 pasaron a su posición medida.

## Fase 6 · Integración y física
- Muros recortados con colisionadores, revestimiento con vanos automáticos y materiales emisivos.
- **Tope de techo** para el salto.
- **`spawn()` busca primero el suelo cercano.** Sin eso, la prueba de cámaras mostró que el rescate o la tecla R dentro de la galería llevaban al jugador al coronamiento.
- La franja de NPC del muro central se acortó para que no cruce los gabinetes.

## Fase 7 · Pruebas
- **`prueba_galerias.mjs` (nueva):** 63 comprobaciones, entre ellas la cámara dentro del hueco en 28 casos.
- **Error de la propia prueba:**
  - una primera tolerancia demasiado holgada en el vestíbulo dio PASS falsos;
  - se endureció a «la cámara está en un hueco real».
- **Error del extractor:** fallaba con fines de línea CRLF; se corrigió.
- Resultados en `PRUEBAS_v1_5.md`.

## Herramientas de esta versión

| Herramienta | Uso |
|---|---|
| `pruebas/sonda.mjs` | Evalúa expresiones dentro del juego |
| `pruebas/prueba_galerias.mjs` | Recorrido por PE-3 y PC-4 |
| `pruebas/explorar.mjs` | Con cámara libre (`__pf`) para vistas interiores; la órbita aérea se eleva sobre el relieve |
