# OPP-S — Editor de imágenes en una sola pantalla (27/10/2026)

- **Pantalla:** `scrEditorImagenFinal_2` (reemplaza a la actual). La copia `scrEditorImagenMover` deja de usarse y se elimina de la app.
- **Base:** la pantalla que hoy está en la app: el borrador `20261027T133816Z`, idéntico en esta pantalla a la versión publicada `20261027T132840Z`. Conserva su ajuste a la lista de símbolos (icono en X 0 y nombre en X 28).
- **Generador:** `D:\ClaudeTemp\OPPS-final\scripts\editor_unico.py`. Parte de `editor_cambios.py` (zoom de solo vista y símbolos) e integra Mover. No se edita el YAML a mano.

---

## 1. Qué pidió el usuario

1. Que mover símbolos con el mouse esté disponible para **cada objeto** que se agregue.
2. Que se active **al agregar un objeto o al tocarlo** en la lista que está debajo de "Ajuste fino".
3. Que todo (mover, zoom y lo que ya existía) esté en **una sola pantalla** del editor.
4. Que el encabezado diga **"Editor de Imágenes - OPP-S"**.
5. Que todo funcione perfectamente.

## 2. Cómo funciona

### 2.1 Activación

| Acción del usuario | Qué pasa |
|---|---|
| Agrega una forma o un símbolo (cualquier herramienta) | La forma queda elegida y aparecen las **reglas**: un círculo cian bajo la imagen (X) y otro a la derecha (Y), alineados con la forma. La herramienta no cambia: el siguiente toque agrega otra forma. |
| Toca una forma en **"2. Ajuste fino"** | La forma queda elegida, aparecen las reglas y la herramienta pasa a **"Mover"**. El **próximo toque** en la imagen lleva la forma a ese lugar, una sola vez. Con zoom, si la forma está fuera de la vista, la vista se centra en ella. |
| Herramienta **"Mover"** (nueva, en "1. Herramientas") | Un toque sobre una forma la elige y la deja lista; el toque siguiente en otro lugar la lleva allí. Con una forma lista, tocarla otra vez la corre a esa celda; en un rectángulo o una elipse, tocar su borde solo la vuelve a elegir. Un toque en un lugar vacío sin forma lista quita la selección. |
| Usa el lápiz | Las reglas se ocultan mientras dibuja. |

Las reglas solo se muestran si el punto de anclaje de la forma está dentro de la vista. El anclaje es el centro en cajas, líneas y flechas, y X, Y en lo demás. Con zoom o recorte puede quedar fuera de la vista.

### 2.2 Arrastre con las reglas

- Mientras se arrastra un círculo, una **vista previa** de la forma lo sigue, con una guía cian y la posición nueva.
- Cuando la regla queda quieta **500 ms** (temporizador `tmrMover_3`, la idea original del usuario), la posición se guarda en `colFormas`. Así la imagen completa se redibuja una sola vez por movimiento, no en cada paso del arrastre.
- Solo cuenta como movimiento del usuario una regla visible que quedó distinta de la forma guardada. Un `Reset`, un cambio de `Default` o un recorte por `Min`/`Max` no confirman nada (`gblMovArrastre` y `gblMovId`).
- **La forma no sale de la imagen:** su caja queda dentro, y el eje que no se tocó no cambia. Si la regla llega más lejos, la forma se detiene en el borde y la regla vuelve a ella.
- Si el usuario hace otra cosa antes de que se confirme (elegir otra forma o herramienta, tocar la imagen, usar el zoom), el movimiento pendiente se aplica primero. "Guardar edición" espera esa confirmación, que dura menos de un segundo.
- Las reglas están separadas 12 px de la imagen, para no tocarlas al tocar la última fila o columna de celdas.

### 2.3 Deshacer

Historial `colDeshacer`, con estos pasos:
- **forma agregada**;
- **cambio de una forma**: guarda la forma completa como estaba antes. Lo generan mover (reglas o toque), color, grosor, opacidad, tamaño de texto, los deslizadores de "Ajuste fino" y el texto;
- **recorte**: guarda el encuadre anterior;
- **forma borrada con la papelera de la lista**.

Cada paso registra también cuántos trazos del lápiz había, para deshacer en orden con ellos.

"Deshacer" hace, en este orden:
1. Cancela un movimiento de las reglas sin confirmar.
2. Cancela un primer punto marcado (formas de dos toques, recorte, zoom).
3. Con el lápiz: descarta la tinta sin fijar, como antes.
4. Si lo último fue un trazo del lápiz ya fijado, lo quita.
5. Si no, deshace el último paso del historial:
   - quita la forma agregada; si era el último número, la numeración vuelve atrás;
   - devuelve la forma cambiada a como estaba;
   - vuelve al encuadre anterior;
   - devuelve la forma borrada.

Detalles:
- Una serie seguida de cambios con el mismo control sobre la misma forma es un solo paso; por ejemplo, arrastrar el deslizador de X varias veces. La serie se corta al deshacer y al elegir una forma.
- Las capturas del lápiz sin dibujo (por ejemplo, al elegir el lápiz y salir sin dibujar) no cuentan como paso. Se reconocen comparándolas con la imagen del lápiz vacío, que se toma al elegir el lápiz.
- Grosor y tamaño de texto solo se guardan en las formas donde se ven: grosor en cajas, líneas y flechas; tamaño en textos y números.
- No entran en el historial: los cambios de zoom (solo vista) y "Borrar todo".

Antes, sin el lápiz, el botón no hacía nada (ver la revisión del 26/10, §4.7).

### 2.4 Otros cambios de la misma pantalla

- **Encabezado:** "Editor de Imágenes - OPP-S".
- **Ayudas solo en pantalla:** la cruz del primer punto y la cuadrícula ("Ver cuadrícula") ya no se guardan en el archivo. Antes, "Guardar edición" con la cuadrícula visible o con un primer punto marcado las dejaba dentro de la imagen.
  - Ahora `lblSvg_3` (el archivo) no las lleva, y `imgLienzo_3` las dibuja encima de la vista.
- **Barra de estado** (`lblEstado_3`, bajo las herramientas, alto fijo): muestra `gblEstado`, que el editor escribía pero no se veía en ningún control.
- **Lista "2. Ajuste fino":** nombres legibles ("3. Cámara fija", "5. Rectángulo", "7. Texto - Sala") y una línea de ayuda.
- **Botones de herramienta:** la tinta del lápiz se fija solo al dejar el lápiz. Antes cada clic en cualquier herramienta agregaba un trazo vacío al archivo.
- **Deslizadores de "Ajuste fino":** comparan redondeado, así que un `Reset` que solo redondea el valor no cuenta como cambio. Grosor, opacidad y tamaño de texto escriben solo si el valor de la forma cambia.
- **Lienzo:** reserva un margen fijo para las reglas: 12 px arriba y a la izquierda, 40 px abajo y a la derecha. Es fijo para que la rejilla de toques no cambie de medida cuando las reglas aparecen.

## 3. Controles y variables nuevos

| Control | Tipo | Función |
|---|---|---|
| `sldRegX_3`, `sldRegY_3` | Deslizador clásico | Reglas de arrastre. El riel cubre exactamente la vista, así que el círculo queda a la altura de la forma. La Y es negativa porque el deslizador vertical crece hacia arriba. |
| `imgFantasma_3` | Imagen | Vista previa liviana: solo la forma elegida, sin la imagen de fondo, dibujada con el mismo código que `lblSvg_3`. |
| `shpMarco_3` | Rectángulo | Marco punteado de la forma elegida. |
| `shpGuiaV_3`, `shpGuiaH_3`, `lblCoord_3` | Rectángulos y etiqueta | Guías y posición nueva durante el arrastre. |
| `tmrMover_3` | Temporizador (500 ms) | Confirma la posición. Solo corre mientras se usan las reglas. |
| `lblEstado_3`, `lblFormasAyuda_3` | Etiquetas | Barra de estado y ayuda de la lista. |

Las figuras de ayuda van **debajo** de la rejilla de toques, que es transparente: se ven, pero no le quitan clics. Las reglas están en el margen, fuera de la rejilla.

| Variable o colección | Para qué |
|---|---|
| `gblMovArrastre`, `gblMovId` | El usuario movió una regla de esa forma y falta confirmar. |
| `gblMovPrevX`, `gblMovPrevY` | Valor de las reglas en el tic anterior. |
| `gblPulsoMov` | Vuelve a alinear solo las reglas. |
| `gblMovArmado` | La forma elegida va al lugar del próximo toque. |
| `gblCorteSerie` | El próximo cambio empieza un paso nuevo de "Deshacer". |
| `gblTintaVacia` | Imagen del lápiz vacío. |
| `colDeshacer` | Historial de "Deshacer". |

## 4. Verificación

- **Esquema oficial pa.yaml v3:** 0 errores.
  - Nombres de control únicos en toda la app.
  - Todo control referenciado existe.
  - Toda variable `gbl*` que se lee se asigna en algún lugar.
- **Sintaxis Power Fx** con el analizador oficial de Microsoft (`Microsoft.PowerFx.Core` 1.8.1): 0 errores en las 1194 fórmulas. El mismo verificador revisa sin errores las 5150 fórmulas actuales de la app y detecta errores puestos a propósito.
- **Nombres y tipos** con el motor Power Fx (`Microsoft.PowerFx.Interpreter` 1.8.1):
  - Modela las colecciones, las variables, los tipos de control y el `ThisItem` de cada galería.
  - Resultado: 0 errores en las 1187 fórmulas que se pueden modelar fuera de Studio, con la semántica clásica de la app y con Power Fx V1. Las 7 restantes llaman a flujos, a SharePoint o a `Navigate` y no cambiaron.
  - Detecta campos inexistentes y tipos equivocados puestos a propósito.
  - Scripts: `scripts\verificar_pfx.py` y `scripts\verificar_tipos.py`. El generador los ejecuta solo.
- **Comprobador de Studio guardado en la app (versión publicada hoy):** sin errores de fórmula en la copia "Mover" que ya se pegó, cuyas construcciones se reutilizan: reglas, temporizador, detección del toque y `Patch` sobre `colFormas`.
- **Revisión independiente en dos rondas:**
  1. Semántica Power Fx e interacción. Encontró, y se corrigieron:
     - Deshacer borraba una forma al cancelar un primer punto o al deshacer un color;
     - un toque fallido en "Mover" movía la forma elegida;
     - un redondeo tras recortar ocultaba las reglas;
     - la señal de arrastre se activaba sola;
     - la numeración no volvía atrás;
     - la barra de estado hacía saltar el panel;
     - un estado colgado tras un movimiento recortado.
  2. Solo los cambios nuevos. Encontró, y se corrigieron:
     - trazos vacíos como pasos de Deshacer;
     - reglas ocultas que disparaban un movimiento falso;
     - una serie de cambios que se unía después de deshacer;
     - pasos fantasma por redondeo de los deslizadores;
     - cambios invisibles en el historial;
     - una celda de distancia que no se podía mover con un toque;
     - la barra de estado algo corta.

## 5. Límites y pruebas que solo se pueden hacer en Studio (F5)

- Power Apps no entrega la posición del mouse sin componentes de código (PCF). Por eso el arrastre usa dos reglas, una por eje: un movimiento en diagonal se hace con las dos, o con un toque en "Mover".
- En Power Apps Studio los temporizadores solo corren en Vista previa (F5).
- **Comportamientos del deslizador clásico que no están documentados:**
  - que la vista previa siga al círculo mientras se arrastra. Si no, aparece al soltar;
  - que el deslizador vertical crezca hacia arriba. Si al subir el círculo la forma bajara, se corrige cambiando un signo.
- Los trazos del lápiz no son formas: no aparecen en "Ajuste fino" y no se mueven.
- Si el lápiz cambia de tamaño mientras se usa (por ejemplo, al mostrar "Ver cuadrícula"), una captura vacía puede contar como un paso más de Deshacer.

---

## 6. Actualización del 27/10 (final de la tarde): leyenda como objeto, Mover al tocar un símbolo y tamaño con flechas

- **Pedido:** hacer clic en la leyenda y cambiarla con el mouse (alargar, estirar, cambiar su tamaño); que al tocarla se comporte como un objeto y se pueda mover; que tocar un símbolo active Mover; y flechas con un cuadro para el número en el tamaño del símbolo.
- **Base:** la versión autoguardada `20261027T182426Z` (13:24), igual a la publicada a las 13:17 salvo un ajuste del usuario a la lista de símbolos (nombre en X 52, Y 2). El generador repite ese ajuste solo (`ajustes_del_usuario`): compara el editor entregado con el de la app y reaplica cada propiedad de una línea que el usuario cambió; si el generador también la cambió, se detiene.
- **Generador:** el mismo `scripts\editor_unico.py` (la versión anterior quedó en `editor_unico.antes_leyenda.py`). Salida: `borradores_v3\scrEditorImagenFinal_2.pa.yaml`.

### 6.1 La leyenda es una forma más

- Es un registro de `colFormas` con `Tipo = "leyenda"`: X, Y es su esquina superior izquierda y W x H su tamaño. Se dibuja al final de `lblSvg_3` (encima de todo) solo si "Leyenda visible" está activo y hay símbolos.
- **Contenido:** una fila por tipo de símbolo, como antes. El alto de fila es H / (filas + 0,5) (un cuarto de fila de margen arriba y otro abajo). La letra es la que cabe por alto, salvo que la caja sea angosta: entonces es la que cabe a lo ancho. Su opacidad es la de la forma (deslizador de opacidad).
- **Nace con el primer símbolo**, en la esquina y del tamaño elegidos en la sección Leyenda (`gblLeyEsquina`, `gblLeyTam`), con las mismas medidas de antes. Con cada tipo de símbolo nuevo crece una fila del mismo alto (y lo que haga falta a lo ancho), hacia el centro de la imagen, sin salir del recorte.
- **Recortar** la lleva al recorte nuevo: mismo lugar relativo y mismo tamaño relativo. Antes también se dibujaba siempre dentro del recorte, en una esquina.
- **Deshacer:**
  - el alta de un símbolo recuerda la leyenda: si la creó (`Origen = "leyenda"`), deshacerla la quita; si la hizo crecer (`Antes`), vuelve a como estaba;
  - el recorte guarda la leyenda en `Antes` y la devuelve;
  - moverla o cambiar su tamaño es un "cambio" como el de cualquier forma.
- **Se elige** tocándola en la imagen (con Mover o con una herramienta de dibujo; tiene prioridad porque se dibuja encima), en "2. Ajuste fino" (aparece mientras se dibuja, sin papelera) o con "✥ Mover" / "⤡ Tamaño" en la sección Leyenda.
- **Esquinas y tamaños** de la sección Leyenda: siguen fijando cómo nace, y además llevan o cambian la leyenda que ya existe (con Deshacer). Se resaltan según dónde está y qué alto de fila tiene.
- No usa color: la paleta no la cambia. Los deslizadores de Ancho y Alto de "Ajuste fino" no la bajan de 40 x 24 px.

### 6.2 Modo "Tamaño" de las reglas (`gblRegTam`)

- Botón **⤡** (`btnRegModo_3`) en la esquina donde se juntan las dos reglas. Se ve si la forma elegida tiene tamaño propio: leyenda, rectángulo, elipse, línea o flecha. No depende de que las reglas estén visibles, para poder volver a mover aunque el extremo quede fuera de la vista.
- En modo Tamaño las reglas siguen el **extremo** X + W, Y + H en vez del centro, y sus círculos son naranjas: la de abajo cambia el ancho y la de la derecha el alto. El extremo no sale de la imagen y la leyenda no baja de 40 x 24 px.
- La vista previa (`imgFantasma_3`), el marco, las guías y la etiqueta de coordenadas usan la forma como quedaría (`g`, con X, Y, W, H nuevos), así que también muestran el tamaño nuevo. La leyenda se previsualiza completa.
- Con la herramienta Mover y una forma lista, un toque pone ahí el extremo.
- El modo vuelve a "mover" al elegir otra forma, otra herramienta o un símbolo de la lista, al agregar una forma, con "Borrar todo" y al cargar otra imagen.

### 6.3 Tocar un símbolo activa Mover

- Rama nueva de `btnCelda_3.OnSelect`, justo después de la de Mover. Con una herramienta de dibujo (formas, texto, número o símbolo) y sin un primer punto marcado, tocar un símbolo o la leyenda los elige, activa Mover y los deja listos para el próximo toque.
- Cuenta la caja del símbolo, y al menos su celda, sin tolerancia extra: la celda vecina no lo toca, así se siguen poniendo símbolos uno al lado del otro.
- Con un primer punto marcado, el toque sigue siendo el segundo punto de la forma. Recortar y Zoom no cambian.

### 6.4 Tamaño del símbolo

- `sldSimTam_3` (deslizador de 8 a 1600 px) se reemplaza por `ctnSimTam_3`: ▼ (`btnSimTamMenos_3`), un cuadro numérico (`txtSimTam_3`) y ▲ (`btnSimTamMas_3`).
- Las flechas cambian de 5 en 5 px y el cuadro aplica el número al presionar Enter o al salir. El rango es de 8 px al lado mayor de la imagen. El símbolo sigue cuadrado y centrado.
- Deshacer: una serie de clics seguidos sobre el mismo símbolo es un solo paso, como con el deslizador. Si el texto del cuadro no es válido, vuelve al tamaño guardado.

### 6.5 Verificación

- Esquema pa.yaml v3: 0 errores. Nombres únicos en la app. Todo control referenciado existe y toda variable que se lee se asigna.
- Sintaxis Power Fx: 0 errores en las 1277 fórmulas. Nombres y tipos: 0 errores en las 1270 que se pueden modelar, con semántica clásica y con Power Fx V1. El verificador detecta errores puestos a propósito en la leyenda, en ⤡, en el toque sobre símbolos y en las flechas.
- Respecto del editor de la app solo cambian las propiedades previstas: 7 controles nuevos, `sldSimTam_3` quitado, 51 propiedades cambiadas y `icoBorrarForma_3.Visible` nuevo.

### 6.6 Límites

- No hay una esquina para arrastrar en diagonal: Power Apps no entrega la posición del mouse. El ancho y el alto se cambian con una regla cada uno, o con un toque en Mover.
- Si se achica mucho la leyenda, la letra también se achica y el texto puede salir de la caja.
- Tocar un símbolo con una herramienta de dibujo ya no pone otro encima.
