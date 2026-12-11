# MIRAFLORES LOCKS 4.1 · Pantalla de carga y menú cinematográficos (2026-11-23)

Se implementaron las dos imágenes aprobadas de `INTERFAZ_MIRAFLORES_LOCKS_INICIO_Y_CARGA.zip`. Las copias usadas están en `recursos/interfaz_aprobada/`:

| Imagen aprobada | Uso |
|---|---|
| IMAGEN DE CARGA DE INICIO | pantalla de carga |
| SEGUNDA FASE, MENU MIRAFLORES LOCKS | menú principal |

No cambiaron la geometría, la ubicación de las estructuras, los modelos, las locomotoras, la iluminación ni los ajustes gráficos del juego. La versión 4.0 sigue disponible completa en `MIRAFLORES_JUEGO_V4.zip`; la 4.1 se entrega en `MIRAFLORES_JUEGO_V4.1.zip`.

## 1. Secuencia

Abrir el juego → pantalla de carga → barra con el progreso real → «¡Bienvenido a Miraflores Locks!» → la interfaz de carga se desvanece y el fondo se abre hacia la escena 3D en vivo, con una subida de exposición → el menú aparece de forma escalonada sobre las esclusas, con la cámara a la deriva → «Iniciar recorrido» → el menú se desvanece → la misma cámara desciende hasta las compuertas inferiores y continúa el recorrido guiado. No hay pantallas negras ni se recarga nada.

**Estados** (`app.flow` en `src/main.js`):

| Estado | Interfaz | Cámara | Controles |
|---|---|---|---|
| `BOOT` | se crea la interfaz | — | no |
| `LOADING` | pantalla de carga | — | no |
| `MENU_READY` | carga encima; la escena ya se renderiza detrás | cámara del menú | no |
| `MENU_INTRO` | carga desvaneciéndose y menú apareciendo | cámara del menú | no |
| `MAIN_MENU` | menú | cámara del menú (deriva) | menú (ratón y teclado) |
| `TRANSITION_TO_GAME` | menú desvaneciéndose | vuelo de transición o primer tramo del recorrido | no |
| `PLAYING` | interfaz del modo | la del modo | sí |
| `TRANSITION_TO_MENU` | sin HUD | vuelo de regreso | no |
| `ERROR` | mensaje con botón «Reintentar» | — | no |

Una opción del menú solo se acepta en `MAIN_MENU`. Así se ignoran las pulsaciones repetidas y no pueden coincidir dos transiciones.

## 2. Pantalla de carga (`src/ui/inicio.js`, `src/ui/inicio.css`)

**Capas.** `herramientas/preparar_interfaz.py` separa la imagen aprobada en capas sin rediseñarla:
- fondo con los elementos de interfaz retirados (OpenCV rellena solo los píxeles que ocupaban);
- logotipo, título, emblema de las compuertas y subtítulo, con canal alfa.

Superpuestas, las capas reproducen la imagen aprobada con un error medio de 0,12 sobre 255 (p99: 3,9). Una lámina de control está en `recursos/interfaz_aprobada/_control_recomposicion_carga.jpg`.

**Barra y mensaje.** La barra y el mensaje horneados en la imagen se reemplazaron por elementos reales:
- posición, grosor y colores muestreados de la imagen (cian → verde amarillento → blanco dorado sobre pista azul);
- el destello avanza con el extremo de la barra.

**Progreso real.**
- 11 fases medidas: motor, texturas (dividida en 6 partes reales), escenario, esclusas, agua, modelos, vegetación, navegación, materiales, iluminación y primeros cuadros, y experiencia.
- La barra avanza según las fases completadas y su peso medido.
- Dentro de una fase solo se interpola hasta el 90 % de su tramo, con una duración corregida según lo que tardaron las fases anteriores en ese equipo.
- La barra nunca retrocede y no llega al 100 % hasta que terminan la carga y los primeros cuadros reales.
- No hay esperas artificiales: lo único que se añade al final es el mensaje de bienvenida (0,7 s) y el desvanecimiento hacia el menú.

**Animaciones.**
- Aparición escalonada del logotipo, el título, el emblema (se abre) y el subtítulo.
- Respiración muy lenta del fondo (2,2 % en 28 s), pulso tenue de la luz del sol y destellos suaves en los reflejos del agua.
- Todas usan solo opacidad y transformaciones: el compositor las mantiene fluidas aunque el hilo principal esté construyendo el mundo.
- Con «reducir movimiento» del sistema se desactivan.

**Errores.** Si la carga falla, aparece el mensaje y un botón «Reintentar», que recarga la página.

## 3. Menú sobre el escenario 3D en vivo

**Escena.** El fondo es el juego real: agua, reflejos, sombras, nubes, simulación y locomotoras siguen funcionando. Detrás del menú no hay video ni imagen fija.

**Cámara** (`MenuCam` en `src/player/cameras.js`).
- Encuadre aéreo con las esclusas en diagonal, de abajo a la derecha hacia arriba a la izquierda, y a la izquierda el Centro de Visitantes, los edificios de techo rojo, el cauce y los tanques, como en la referencia.
- Deriva muy lenta y acotada, de ±26 m con periodos de 70 a 115 s: sin giros completos ni cambios de escala.
- Antes, la cámara del menú giraba sin parar alrededor del complejo.

**Cabecera.** Logotipo, «CANAL DE PANAMÁ», líneas doradas, título y subtítulo salen de la imagen aprobada con canal alfa.

**Opciones.** Son botones reales en el orden y con las descripciones de la referencia.
- Iconos SVG, texto en Segoe UI y «Tránsito de ejemplo» en dorado.
- Marco de selección hexagonal dorado con curvas de nivel generadas por código y un destello que pulsa suavemente.
- El marco se desliza hasta la opción bajo el cursor o la elegida con el teclado.
- Hay sonidos suaves al cambiar de opción y al elegir.

**Teclado.** ↑/↓ o W/S recorren las opciones en ciclo; Enter o Espacio activan la opción.

**Pie.** Línea dorada y el texto de versión.

**Proporciones.** Todo se escala con la ventana sin deformarse. Se verificó a 1920×1080 y 3840×2160.

## 4. Del menú al juego sin cortes

Todos los modos reutilizan el mismo renderizador, escena, modelos y texturas: no se crea una segunda escena ni se vuelve a cargar nada.

| Opción | Transición |
|---|---|
| Iniciar recorrido | La pose actual de la cámara del menú pasa a ser el primer punto del recorrido. La cámara desciende 7 s hasta las compuertas inferiores con el rótulo de la vista general y luego sigue el recorrido existente. |
| Exploración libre, Vista aérea, Tránsito de ejemplo | Vuelo (`CameraFlight`) desde la cámara del menú hasta la pose inicial del modo. Es una curva que llega desde arriba y por detrás para no atravesar edificios, con suavizado de 5.º grado, nunca a menos de 3 m del terreno. Al llegar se activan el modo, los controles y su interfaz. |
| Vistas de referencia | La vista aérea empieza exactamente en el encuadre del menú y se abre el panel. |
| Configuración gráfica, Controles | El panel se abre sobre el menú en vivo. |
| Salir | Igual que antes. |
| Menú principal (desde la pausa) | La cámara vuela de vuelta al encuadre del menú y éste reaparece. |

## 5. Rendimiento y fluidez

**Compilación anticipada.** Durante la carga se compilan los sombreadores de todos los objetos (también de los que están ocultos en ese momento), se suben las texturas a la GPU y se renderizan los primeros cuadros.
- Esos cuadros tardan unos 4 s en este equipo, por las sombras, los reflejos, el posproceso y la geometría.
- En la 4.0 ese tiempo ocurría con el menú ya visible y congelado. Ahora forma parte de la barra de carga.

**Tirones eliminados** (medidos cuadro a cuadro):
- **Desenfoque de fondo:** su primer uso en los avisos sobre el lienzo 3D detenía la imagen unos 120 ms al iniciar el recorrido. Avisos y paneles usan ahora un fondo opaco equivalente.
- **Audio:** reanudarlo en el mismo clic que inicia la transición detenía la imagen hasta unos 280 ms. El audio se prepara durante la carga y se reanuda al terminar la transición.

**Medido en este equipo** (1920×1080, sin límite de cuadros): menú con la escena en vivo a 292 FPS en Bajo, 185 en Medio, 157 en Alto y 126 en Ultra. Con sincronización vertical: 60 FPS.

## 6. Archivos

**Nuevos:**
- `src/ui/inicio.js`, `src/ui/inicio.css`
- `src/ui/inicio_capas.js` (generado)
- `src/assets/inicio/*.webp` (6 capas, 376 KB en total)
- `herramientas/preparar_interfaz.py`
- `recursos/interfaz_aprobada/` (las dos imágenes aprobadas y la lámina de control)
- `pruebas/prueba_inicio.mjs`

**Modificados:**
- `src/main.js` (fases de carga, estados, transiciones, teclado del menú, exposición, compilación y texturas anticipadas)
- `src/ui/ui.js` (usa los nuevos componentes; se retiraron la carga y el menú anteriores)
- `src/ui/styles.css` (se retiraron los estilos de la carga y el menú anteriores; avisos y paneles sin desenfoque)
- `src/player/cameras.js` (`MenuCam`, `CameraFlight`, `lookQuat`)
- `src/world/materials.js` (`prepareTextures`: las mismas texturas, generadas por partes)
- `src/render/audio.js` (sonidos de interfaz)
- `herramientas/construir.mjs` (WebP e `inicio.css`)
- `herramientas/empaquetar_zip.py` (nombre del ZIP)
- `package.json` (4.1.0)

## 7. Limitaciones y diferencias deliberadas

- **4K.** Las imágenes aprobadas miden 1672×941. A 3840×2160 las capas que salen de ellas (fondo de carga, logotipo, título y cabecera del menú) se amplían 2,3 veces y se ven algo más suaves. La barra, los textos, las opciones y el marco son elementos reales y se ven nítidos a cualquier resolución.
- **Luz del menú.** La escena del menú usa la hora del día configurada (Mañana, por defecto). La referencia es una ilustración al atardecer; el ajuste «Atardecer» se le acerca más. No se cambió la luz por defecto para no alterar el escenario.
- **Encuadre.** Se reproduce con la geometría real. El sol de la ilustración (arriba a la derecha) no coincide con la posición real del sol para ese encuadre.
- **Elementos de la ilustración.** Las hojas en primer plano y la neblina del menú son parte de la ilustración, no de la interfaz. No se reprodujeron, porque el fondo debe ser el escenario real.
- **Versión.** El pie dice «Versión 4.1». La referencia dice «Versión 3.0», que ya no corresponde.
- **Mando.** No se añadió: el proyecto no lo admitía. El menú funciona con ratón y teclado.
- **Sonido de selección.** En el primer clic, el de selección no suena porque el audio se reanuda al terminar la transición. A partir de ahí suena normalmente.
- **Salir.** El navegador solo deja cerrar ventanas abiertas por el iniciador; en una pestaña normal muestra el aviso «Alt+F4».
