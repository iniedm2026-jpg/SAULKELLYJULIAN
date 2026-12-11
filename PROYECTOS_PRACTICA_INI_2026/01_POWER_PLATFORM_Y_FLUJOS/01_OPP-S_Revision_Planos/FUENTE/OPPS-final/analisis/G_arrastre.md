# G. Mover símbolos "con el mouse" en el editor de imágenes (investigación técnica)

Fecha: 2026-10-26. Alcance: solo lectura (no se tocó Power Platform, SharePoint ni `D:\FLUJOS OPPS\backup final`).

Archivos revisados:

- Versión publicada: `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\scrEditorImagenFinal_2.pa.yaml` (en adelante, **PUB**).
- Borrador de la nueva pantalla del editor, con zoom de solo vista y el símbolo `"biometrico"`: `D:\ClaudeTemp\OPPS-final\borradores\scrEditorImagenFinal_2.pa.yaml` (en adelante, **BOR**). Es trabajo en curso de otra línea; si cambia, hay que ajustar las fórmulas de la sección 5.
- `F_aux\msapp_20261026\Properties.json`: `"DocumentLayoutWidth": 1366`, `"DocumentLayoutHeight": 768`, `"DocumentLayoutScaleToFit": false`.
- Esquema local `D:\ClaudeTemp\OPPS-final\esquema\pa_schema.json`.

---

## 0. Respuesta corta

1. **Un Timer no puede "captar la posición del mouse".** Ningún control nativo de una app canvas expone las coordenadas del puntero. Tampoco hay un evento de movimiento o de "hover": `HoverFill` solo cambia el color. Lo revisé en la documentación oficial de Button, Image, Slider (clásico y moderno), Pen input, Timer, Button moderno y en las propiedades comunes (sección 1). Las coordenadas de clic o de puntero solo se obtienen con componentes de código (PCF), y este encargo los excluye.
2. **Lo único que cambia mientras el usuario arrastra, y que una fórmula puede leer, es el `Value` de un control deslizante (Slider).** La documentación del slider moderno lo dice de forma literal: *"updated as the user drags the handle"*. La del slider clásico no lo dice de forma explícita. La idea del usuario funciona si el "sensor" es un slider: el Timer de 500 ms lee el `Value` y **confirma** la posición en `colFormas`.
3. **Recomendación.** En la copia del editor, agregar una herramienta **"Mover"** que combine dos técnicas:
   - **(b) Tocar y soltar** sobre la rejilla que ya existe. Un toque sobre un símbolo lo elige y un toque en un lugar vacío lo lleva allí. No usa nada sin documentar.
   - **(a2) Dos "reglas"**: sliders clásicos alineados con la imagen, puestos en un margen fuera del área de la rejilla. Al arrastrarlas, un marco y una cruz de guía se mueven en vivo. Esas figuras van *debajo* de la rejilla transparente, así que no le roban clics. Un **Timer de 500 ms** (`Repeat`, sin `AutoStart`) escribe la posición en `colFormas` cuando la regla lleva 500 ms quieta, de modo que el SVG pesado se recompone una sola vez por movimiento.
4. **Límite que no se puede evitar sin PCF:** cada gesto de arrastre mueve un solo eje. Un movimiento en diagonal se hace con dos arrastres, o con un toque y luego un ajuste con las reglas.

---

## 1. Qué expone Power Apps canvas sobre el puntero y el arrastre (evidencia)

### 1.1 Documentación oficial (Microsoft Learn)

| Control / función | Qué expone (cita literal) | Conclusión para mover símbolos |
|---|---|---|
| **Slider clásico** (`Classic/Slider@2.1.0`, el que usa el editor) | *"A control with which the user can specify a value by dragging a handle."* · *"by dragging the handle of a slider left-right or up-down, depending on the direction that you choose."* · **Value** *"The value of an input control."* · **OnChange** *"Actions to perform when the user changes the value of a control (for example, by adjusting a slider)."* · **HandleActiveFill** *"The color of the handle for a slider as the user changes its value."* · **ShowValue** *"Whether a slider's or rating's value appears as the user changes that value or hovers over the control."* · **HandleSize** *"The diameter of the handle."* · **Layout** *"…adjusts a slider top to bottom (**Vertical**) or left to right (**Horizontal**)."* · **RailFill**/**ValueFill**: color de la línea a la derecha/izquierda del tirador. No hay propiedad **Step** ni evento "al soltar". | Es el único "sensor" de arrastre nativo, y mide un eje por control. La página **no dice** si `OnChange` se dispara durante el arrastre o al soltar, ni si `Value` se actualiza a mitad del gesto. `ShowValue` y `HandleActiveFill` sugieren que el valor se sigue mientras cambia, pero hay que confirmarlo (prueba 1). Tampoco documenta de qué lado queda `Min` en vertical (prueba 3). |
| **Slider moderno** | **Value** *"The current value of the slider, updated as the user drags the handle."* · Ejemplo: *"A label updates in real time as the user drags the handle."* · `LayoutDirection.Vertical`: *"Handle moves bottom to top."* · Estilo: solo `BasePaletteColor` y `Size` (`SliderSize.Small/Medium/Large`). | Confirma por escrito el valor en vivo y que en vertical sube hacia arriba. No tiene `RailFill`, `HandleFill` ni `HandleSize`, así que no se puede volver transparente ni dar forma de regla fina. Tampoco documenta cuándo se dispara `OnChange`. |
| **Button clásico** | **Pressed** *"True while a control is being pressed, false otherwise."* · **HoverFill** *"The background color of a control when the user keeps the mouse pointer on it."* | `Pressed` no da posición. Sirve como mucho para "mantener presionado = repetir" (técnica d), y su comportamiento real está en duda (1.2). `HoverFill` es solo visual: no hay propiedad de salida que diga "el puntero está encima". |
| **Button moderno** | Propiedades: `Text`, `OnSelect`, `DisplayMode`, tamaño, estilo, `Tooltip`… No aparece **Pressed**. | No aporta nada para arrastrar. |
| **Pen input** (`PenInput@2.3.0`, `penTrazos_3`) | **Image** *"Output property that represents the image drawn by the end user."* · **Mode** *"The control is in **Draw** or **Erase** mode. Select mode has been deprecated."* · **Input** *"**Deprecated.** Whether the input supports mouse, pen, or touch inputs."* · Limitación: *"The pen control only has partial support for drawing using a mouse or touch input in the Windows app. Strokes might be intermittent. For smooth drawing, use a pen or run the app in a browser."* | La única salida es una **imagen**. No expone trazos, puntos ni coordenadas. El modo Select está obsoleto. No sirve para saber de dónde a dónde se arrastró. |
| **Image** (`imgLienzo_3`) | **OnSelect** *"Actions to perform when the user taps or clicks a control."* Otras salidas: `OriginalHeight`/`OriginalWidth`. | El clic no lleva coordenadas. |
| **Timer** | Nota: *"In Power Apps Studio, timers run only in Preview mode."* · **Duration** *"How long a timer runs in milliseconds. The maximum is 24 hours expressed in milliseconds. Default is 60 seconds."* · **OnTimerEnd** *"Actions to perform when a timer finishes running."* · **Repeat** *"Whether a timer automatically restarts when it finishes running."* · **AutoStart** *"Whether the timer control automatically starts to play when the user navigates to the screen that contains that control."* · **AutoPause** *"Whether the timer control automatically pauses if the user navigates to a different screen."* · **Start** *"Whether the timer starts."* · *"Background timers should have their Visible property set to false"* | Ejecuta fórmulas cada `Duration` ms. Solo puede leer propiedades de controles y variables, y ninguna contiene la posición del puntero. No hay duración mínima documentada; 500 ms es razonable. |
| **Propiedades comunes** | **Default** *"The initial value of a control before it is changed by the user."* · **Reset** *"Whether a control reverts to its default value."* · **OnChange**: igual que arriba. | `Reset` es la base del "pulso" `gblPulso` que ya usa el editor. |
| **If** (Power Fx) | `If( Condition1, ThenResult1 [, Condition2, ThenResult2, ... [ , DefaultResult ] ] )` · *"Only one branch will trigger an action. Conditions and matches are evaluated in order…"* | Permite escribir el `OnTimerEnd` como una sola cadena de ramas. |
| **Select** (Power Fx) | *"Select queues the target OnSelect for later processing, which may happen after the current formula has finished being evaluated."* · *"You can't use Select across screens."* | Por eso la confirmación pendiente se escribe **en línea** y no con `Select(botonOculto)`: con `Select` se ejecutaría tarde. |
| **pa.yaml** | *"All controls now use an ascending order to determine the ZIndex value, starting from 1. This behavior aligns with the CSS 2 spec."* Esquema local (línea ~69): *"The order of the control instances in the sequence indicates the effective z-index of the control in the app."* | El primer hijo de `Children` queda **al fondo** y el último **al frente**. En **PUB**, `imgFoto_3` va antes que `imgLienzo_3` y su comentario dice *"Queda debajo de imgLienzo_3"* (líneas 567-569), lo que confirma la regla. |
| **PCF en canvas** | *"you need to enable the Power Apps component framework feature in each environment"* · *"turn on **Power Apps component framework for canvas apps**"* · *"System administrator privileges are required…"* · *"A Power Apps license is required."* | Es la única vía para tener coordenadas o arrastre 2D real, y está fuera de alcance. |

### 1.2 Fuentes de la comunidad y blogs

| Fuente | Qué dice | Estado |
|---|---|---|
| Blog oficial de Microsoft, *"UX Patterns: Custom Slider"* (Mehdi Slaoui Andaloussi, 15-nov-2017) | *"The Slider element is set to transparent and is only used to extract the slide gestures"* · *"which will be used to drive the formulas for SliderRail, Handle and HandleText."* · *"Notice how we are setting the alpha color of the built-in slider to 0 so that it's no longer visible."* | Verificado (página abierta). Respalda el patrón "slider transparente como sensor de arrastre". Muestra que un control transparente **sigue recibiendo la entrada**. De ahí deduzco, sin que el blog lo diga, que una capa transparente encima de la rejilla interceptaría sus clics (prueba 6). |
| Microsoft Learn Show *"Enabling drag & drop in canvas-based Power Apps with PCF"* (Scott Durow) | *"…he was able to add super flexible drag and drop capability to Power Apps."* Enlaza el código `CanvasDnD`. | Verificado. El arrastre real necesitó PCF. |
| pcf.gallery *"Click Coordinates"* (Argano) | *"A control to capture coordinates of a location where user click or touches on an app screen and store them in its attributes 'XAxis' and 'YAxis'."* | Verificado. Es PCF, fuera de alcance. |
| Hilo *"Get the coordinates of a click/touch event"* (foro de Power Apps) | Según el resumen del buscador, un representante de soporte de la comunidad respondió que *"this is not currently supported in PowerApps"*. Alternativa propuesta: una rejilla 2D de galerías encima de la imagen, que es justo lo que ya hace el editor. | **No verificado directamente**: el foro antiguo redirige a la portada de community.powerplatform.com. |
| Video *"PowerApps Draggable/Moveable Control"* (Power Users, 2019) | Según el buscador, usa un slider oculto para arrastrar otro objeto. | **No verificado**: la URL redirige a la portada. |
| Hilo *"Visible on ButtonPressed"* | Según el buscador, alguien afirma que `Pressed` se comporta como un **pulso** (se pone en true al soltar y vuelve a false), en contra de la documentación. | **No verificado**, y contradice Microsoft Learn. Habría que probarlo antes de usarlo (prueba 5). |
| Hilo *"Game Layout"* | Según el buscador, mueve un personaje con botones de dirección que fijan variables y dos timers con `Start`/`Repeat`. | **No verificado** (redirige). |

---

## 2. Cómo está construido el lienzo hoy (condiciona la solución)

Todo lo que sigue está en **PUB**; en **BOR** la estructura es la misma, con el zoom añadido.

1. **El lienzo es un contenedor manual.** `ctnLienzo_3` (`Variant: ManualLayout`, línea 553) tiene, del fondo al frente: `imgFoto_3`, `imgLienzo_3`, `galFilas_3`, `penTrazos_3` y `lblSinImagen_3`.
2. **La imagen visible es un SVG completo que se recompone con cada cambio.** `imgLienzo_3.Image` (líneas 591-599):
   ```
   =// SVG compuesto = fondo + trazos + formas + rejilla + leyenda.
   // Esta es la capa que hace visibles las ediciones:
   // debe apuntar SIEMPRE a lblSvg_3.Text, nunca a gblBase64.
   If(
       IsBlank(gblBase64),
       "",
       "data:image/svg+xml;utf8," & EncodeUrl(lblSvg_3.Text)
   )
   ```
   Y `lblSvg_3.Text` incrusta el fondo entero (líneas 2055-2063):
   ```
   "<image x='0' y='0' width='" & Round(gblAncho, 0) &
   "' height='" & Round(gblAlto, 0) &
   "' preserveAspectRatio='xMidYMid meet' xlink:href='" &
   If(
       gblFondoEsSvg,
       "data:image/svg+xml;utf8," & EncodeUrl(gblBase64),
       gblBase64
   ) &
   "'/>" &
   ```
   ⇒ Cada `Patch` sobre `colFormas` vuelve a armar y codificar con `EncodeUrl` un texto que contiene toda la imagen de fondo. **Escribir en `colFormas` en cada paso del arrastre sería pesado.** No puedo medir cuánto, porque depende del tamaño de `gblBase64` en cada plano. Por eso la propuesta usa un marco liviano para la vista en vivo y confirma una vez, con el Timer.
3. **La rejilla de clics es una galería de botones transparentes encima de la imagen.** `galFilas_3` → `galCeldas_3` → `btnCelda_3`, con `Fill: =RGBA(0, 0, 0, 0)`, `Color: =RGBA(0, 0, 0, 0)`, `HoverFill: =RGBA(255, 255, 255, 0.25)` (línea 662) y `PressedFill: =RGBA(255, 255, 255, 0.45)` (línea 846). El punto de imagen que corresponde a cada celda sale de (PUB, líneas 690-691):
   ```
   px: gblRecX + (col + 0.5) * gblRecW / nc,
   py: gblRecY + (fil + 0.5) * gblRecH / nf,
   ```
   En **BOR** (líneas 719-720) la ventana es la de zoom: `px: gblVisX + (col + 0.5) * gblVisW / nc,` y `py: gblVisY + (fil + 0.5) * gblVisH / nf,`.
4. **`btnCelda_3.OnSelect` es un `Switch(true, …)`.** Las ramas van en este orden: `"text"`, `"number"`, símbolos, **`!gblHayP1`** (fija el primer punto), `"crop"`, `"zoom"` (en BOR) y la rama por defecto (crea la forma). **Toda herramienta nueva tiene que ir antes de `!gblHayP1`**; si no, un clic en "Mover" fijaría un "primer punto".
5. **El lápiz y la rejilla nunca están activos a la vez.** `galFilas_3.Visible: =gblHerramienta <> "pen"` (línea 623) y `penTrazos_3.Visible: =gblHerramienta = "pen" && !IsBlank(gblBase64)` (línea 864). La herramienta Mover sigue el mismo patrón: se activa por modo.
6. **Los símbolos guardan su centro en X, Y.** Ejemplo, rama `"lector"` de `lblSvg_3` (líneas 2185-2190):
   ```
   "<rect x='" & Round(ThisRecord.x1 - s / 2, 0) &
   "' y='" & Round(ThisRecord.y1 - sh / 2, 0) &
   ```
   En cambio, `rect`/`ellipse`/`line`/`arrow` guardan una esquina o el origen (X, Y) y su extensión (W, H). Por eso la propuesta mueve el **centro** `X + W/2`, `Y + H/2` en esos tipos.
7. **Deslizadores de ajuste fino del panel izquierdo** (`sldX_3`, líneas 320-343):
   ```
   Default: =LookUp(colFormas, Id = gblSel, X)
   ...
   =// Solo escribe si el valor cambio de verdad. Al crear una
   // forma, gblPulso resetea el deslizador y eso dispara
   // OnChange; sin esta guarda se reescribe la forma recien
   // creada con el valor que el deslizador tuviera.
   ...
   Reset: =gblPulso
   ```
   El comentario del propio desarrollador dice que **`Reset` dispara `OnChange`** (lo comprobó en la app; no está documentado). `sldSimTam_3.OnChange` (líneas 471-491) **no** tiene esa guarda:
   ```
   Patch(
       colFormas,
       LookUp(colFormas, Id = gblSel),
       { W: sldSimTam_3.Value, H: sldSimTam_3.Value }
   )
   ```
   ⇒ **Si**, como dice ese comentario, `Reset` dispara `OnChange`, cada "pulso" de selección vuelve cuadrado un símbolo que se haya deformado (W ≠ H). Sería un efecto que ya existe al elegir desde `galFormas_3` (líneas 275-278: `Set(gblSel, ThisItem.Id); Set(gblPulso, true); Set(gblPulso, false)`). No lo probé en ejecución; la sección 5.7 propone una guarda que no cuesta nada aunque el efecto no ocurra.
8. **`gblEstado` se escribe pero nunca se muestra.** Lo verifiqué con una búsqueda en PUB y en BOR: ninguna propiedad que no sea de comportamiento lee `gblEstado`. Por eso la propuesta añade `lblCoord_mv` para que el usuario vea la posición.
9. **Ya hay un timer con `Start` por fórmula y `Repeat`.** `Timer5` (líneas 2942-2949):
   ```
   Repeat: =true
   Start: |-
     =// Se detiene mientras hay imagen en el lienzo; vuelve al pulsar
     // 'Borrar todo' o al salir de la pantalla.
     varTimerRecargarIMG &&
   ```
   El timer nuevo usa el mismo patrón, que ya funciona en esta app.

---

## 3. Técnicas evaluadas (sin PCF)

### (a1) Dos sliders transparentes encima de todo el lienzo (X e Y)

- **Cómo se vería:** el usuario no ve nada nuevo, pero el lienzo pasa a estar cubierto por dos sliders invisibles. Arrastrar en horizontal mueve el símbolo en X.
- **Problemas:**
  - Los controles transparentes **siguen recibiendo la entrada** (blog de Microsoft, 1.2). El slider de arriba tapa toda la rejilla, así que no se puede elegir ni crear nada.
  - El slider de abajo nunca recibe el gesto. Haría falta un interruptor de modo "↔ / ↕ / elegir".
  - El tirador es invisible. No está documentado si un clic en el riel salta a esa posición ni si toda la altura del control es zona de captura.
- **Precisión:** igual que (a2). **Fluidez:** igual que (a2).
- **Navegador / móvil:** funciona con mouse y dedo, pero cuesta descubrir cómo usarlo.
- **Veredicto:** no recomendada. Es (a2) con un conflicto total con la rejilla.

### (a2) "Reglas": sliders alineados con la imagen en los bordes, más marco y guías en vivo, más Timer de 500 ms — **RECOMENDADA (junto con b)**

- **Cómo se vería:**
  ```
  ┌──────────────────────── ctnLienzo_3 ─────────────────────────┐
  │ ┌─────────────── imgLienzo_3 (plano + SVG) ───────────────┐  ║ │
  │ │[X 812 · Y 350 (sin confirmar)]  ┆                       │  ║ │
  │ │                                 ┆                       │  ● │ ← sldRegY_mv (regla vertical)
  │ │- - - - - - - - - - - - - - - -┌┄┴┄┐- - - - - - - - - - -│  ║ │   (shpGuiaH_mv)
  │ │                               └┄┬┄┘ ← shpMarco_mv        │  ║ │
  │ │                                 ┆ ← shpGuiaV_mv         │  ║ │
  │ └─────────────────────────────────┆───────────────────────┘  ║ │
  │ ══════════════════════════════════●═════════════════════════   │ ← sldRegX_mv (regla horizontal)
  └───────────────────────────────────────────────────────────────┘
  ```
- **Uso:** el usuario elige un símbolo (con la técnica b o desde la lista). Arrastra el círculo de la regla de abajo y el marco y la línea vertical siguen al mouse a izquierda y derecha; con la regla de la derecha, arriba y abajo. Al soltar, entre 0,5 y 1 s después, el símbolo real se redibuja en su sitio.
- **Precisión (estimada con la disposición de BOR y el margen de 48 px de la sección 5.2):**

  | Ventana del navegador | Imagen | Rejilla de 20 px, zoom 1× | Regla, zoom 1× | Con zoom 8× (BOR): rejilla / regla |
  |---|---|---|---|---|
  | 1366×768 | 1600×1200 | 1600/29 ≈ **55 px** de imagen por celda | 1600/590 ≈ **2,7 px** de imagen por px de pantalla | ≈ 6,9 px / ≈ 0,34 px |
  | 1366×768 | PDF 1224×1584 | 1224/18 = **68 px** | 1224/376 ≈ **3,3 px** | ≈ 8,5 px / ≈ 0,41 px |
  | 1920×960 | 1600×1200 | 1600/45 ≈ **36 px** | 1600/905 ≈ **1,8 px** | ≈ 4,4 px / ≈ 0,22 px |

  Fórmula: rejilla = `gblVisW / nc` con `nc = RoundDown(imgLienzo_3.Width / gblCelda, 0)`; regla = `gblVisW / imgLienzo_3.Width`. Sale de las medidas del YAML: paneles de 320 y 340 px, rellenos, cabecera de 75 px, barra de acciones de 46 px y barra de zoom de 40 px en BOR. Como `ScaleToFit` es `false`, la pantalla mide lo mismo que la ventana. La documentación no menciona `Step` en el slider clásico, así que las fórmulas redondean con `Round(…, 0)`.
- **Fluidez:**
  - El marco y la cruz se redibujan en cada cambio de `Value`. Son tres rectángulos, sin coste apreciable. Esto depende de que `Value` cambie durante el gesto (está documentado para el slider moderno; hay que confirmarlo en el clásico con la prueba 1). Si `Value` solo cambiara al soltar, el marco saltaría al soltar y todo lo demás seguiría funcionando.
  - El SVG real se recompone **una vez** por movimiento, cuando el Timer ve la regla quieta durante 500 ms.
- **Navegador:** funciona con mouse. El clic en el riel puede saltar a esa posición, pero no está documentado.
- **Móvil / tablet:**
  - Arrastrar un tirador con el dedo funciona y el dedo no tapa el símbolo, porque las reglas están en el borde.
  - Conviene `HandleSize` de 26 a 28.
  - La pantalla del editor no sirve en teléfonos con o sin esta técnica: los paneles laterales miden fijo 320 y 340 px.
- **Límites:** un eje por gesto; el sentido del slider vertical clásico y el desfase del riel hay que calibrarlos (pruebas 3 y 4); los timers solo corren en Vista previa dentro de Studio.

### (b) Elegir y "soltar" con clic en la rejilla — **RECOMENDADA como base**

- **Cómo se vería:**
  - Con la herramienta "Mover", un toque sobre un símbolo lo elige y aparece el marco cian.
  - Un toque en un lugar vacío lo lleva al centro de esa celda.
  - Un toque sobre otro símbolo cambia la selección.
- **Precisión:** una celda (≈ 36-68 px de imagen con zoom 1×; ≈ 4-9 px con el zoom 8× de BOR). Se puede afinar después con las reglas.
- **Fluidez:** inmediata. El SVG se recompone una vez por toque, igual que hoy al crear un símbolo.
- **Navegador:** funciona, y `HoverFill` muestra la celda de destino antes del clic.
- **Móvil:** las celdas de 20 px son pequeñas para el dedo. Se puede elegir 30 o 40 px en `galPrecision_3`, o hacer zoom antes.
- **Conflictos:** ninguno. Usa la misma rejilla, con una rama nueva que va primero en el `Switch`.
- **Riesgo:** bajo. No depende de nada sin documentar.
- **Limitación:** no es un "arrastre": son dos toques.

### (c) Lápiz (Pen input) trazando desde el símbolo hasta el destino — **NO VIABLE**

- **Cómo se vería:** el usuario trazaría una línea del símbolo al destino.
- **Por qué no sirve:**
  - La única salida es `Image` (*"Output property that represents the image drawn by the end user."*). No hay trazos ni coordenadas. El modo Select está obsoleto (*"Select mode has been deprecated"*) y la propiedad `Input` también.
  - Sacar el punto inicial y el final del PNG no es posible en Power Fx. Mandarlo a un flujo o a IA sería lento, poco fiable y fuera de alcance.
  - La documentación avisa que en la app de Windows, con mouse o dedo, *"Strokes might be intermittent"*.
  - En modo `"pen"` la rejilla se oculta (`galFilas_3.Visible`), así que no se puede combinar con elegir.

### (d) Cruceta ◀ ▲ ▼ ▶, con repetición por `Button.Pressed` y un Timer (patrón de la comunidad)

- **Cómo se vería:** cuatro botones junto al lienzo. Cada clic mueve el símbolo elegido un paso (1 px, ¼ de celda o una celda).
- **"Mantener presionado":**
  - Un Timer con `Start: =btnDer.Pressed || …`, `Repeat: true` y `Duration` de 100 a 200 ms repetiría el paso.
  - A 500 ms serían 2 pasos por segundo, demasiado lento.
  - La documentación dice que `Pressed` es *"True while a control is being pressed"*, pero una fuente de la comunidad (no verificada) dice que es un pulso. El Button moderno no tiene `Pressed`.
- **Precisión:** exacta. **Fluidez:** baja, por pasos.
- **Navegador / móvil:** funciona; los botones grandes van bien para el dedo. En móvil, mantener presionado podría abrir menús del sistema (no verificado).
- **Veredicto:** solo como complemento de ajuste fino. No es "con el movimiento del mouse". Con el zoom de BOR y las reglas no hace falta.

### (e) PCF (fuera de alcance; solo como referencia)

Es lo único que da arrastre 2D real con coordenadas: *Click Coordinates*, *OnHover*, el Drag & Drop de Scott Durow. Requiere que un administrador active *"Power Apps component framework for canvas apps"* en el entorno y una licencia de Power Apps; además, el código de terceros hay que revisarlo (advertencia de seguridad de Microsoft Learn). Queda excluido por el encargo.

### Resumen comparativo

| Técnica | ¿Sigue al mouse? | Precisión | Fluidez | Conflicto con la rejilla | Lo que falta verificar | Veredicto |
|---|---|---|---|---|---|---|
| (a1) sliders transparentes encima | sí, un eje | 1,8-3,3 px | marco en vivo | **total** | clic en el riel, zona de captura | No |
| (a2) reglas + marco + Timer de 500 ms | **sí, un eje** | **1,8-3,3 px** (0,2-0,4 con zoom 8×) | marco en vivo; símbolo a los 0,5-1 s | **ninguno** | pruebas 1-4 | **Sí** |
| (b) tocar y soltar | no (dos toques) | 36-68 px (4-9 con zoom 8×) | inmediata | ninguno | — | **Sí (base)** |
| (c) lápiz | — | sin coordenadas | — | se excluyen entre sí | — | No viable |
| (d) cruceta + Timer | no (pasos) | exacta | baja | ninguno | `Pressed` | Opcional |
| (e) PCF | sí, 2D | píxel | alta | — | — | Excluida |

---

## 4. Recomendación

En la **copia** de la nueva pantalla del editor, crear una herramienta **"Mover"** que combine (b) y (a2):

1. **(b)** Un toque elige y un toque suelta, sobre la rejilla que ya existe, con una rama nueva al principio de `btnCelda_3.OnSelect`.
2. **(a2)** Dos reglas (`sldRegX_mv` y `sldRegY_mv`, sliders clásicos), visibles solo con "Mover" y una forma elegida. Van en un margen fijo fuera de la imagen.
3. Un marco `shpMarco_mv`, una cruz (`shpGuiaV_mv`, `shpGuiaH_mv`) y una etiqueta `lblCoord_mv`, **debajo** de `galFilas_3`. Se ven a través de los botones transparentes y no reciben clics.
4. El **Timer `tmrMover_mv`**: `Duration` 500, `Repeat` true, `AutoStart` false, `AutoPause` true, `Start` por fórmula. Su `OnTimerEnd` confirma en `colFormas` cuando la regla lleva 500 ms quieta. Así la idea del usuario del "timer de 500 ms" se usa donde sí aporta: confirmar sin recomponer el SVG pesado en cada paso.

Si las pruebas de la sección 6 muestran que el slider clásico se comporta mal, con (b) y el zoom de BOR igual se cumple el objetivo, con una precisión de 4 a 9 px a 8×.

---

## 5. Implementación en Power Fx (copia de la pantalla)

### 5.0 Antes de empezar

- **Los nombres de control son únicos en toda la app.** Al duplicar la pantalla, Studio renombra los controles (por ejemplo `imgLienzo_3` pasa a `imgLienzo_4`). Las fórmulas de abajo usan los nombres de BOR (`imgLienzo_3`, `btnCelda_3`, `sldX_3`…); en la copia hay que cambiarlos por los que Studio asigne. Los controles nuevos llevan el sufijo `_mv`.
- **Ventana visible.** Las fórmulas usan `gblVisX/gblVisY/gblVisW/gblVisH` como en BOR (líneas 41-49 y 719-720). Si la copia se hiciera desde PUB, que no tiene zoom, hay que reemplazar `gblVis*` por `gblRec*`. Con zoom 1×, en BOR son iguales.
- **Variables y colecciones compartidas.** `gblSel`, `colFormas`, `gblPulso`… son globales y las comparten la original y la copia. El `OnVisible` de la copia las reinicia, igual que el de la original.
#### 5.0.1 Hay dos diseños de zoom en curso: cómo adaptar las fórmulas

- **Borrador BOR** (`editor_cambios.py`): `imgLienzo_3` conserva su tamaño y el `viewBox` muestra la ventana `gblVis*`. Las fórmulas de 5.x están escritas para este diseño.
- **`analisis\C_editor.md` §7** (opción "G1: lupa pura"): `imgLienzo_3` se amplía (`rectBaseLienzo_3.Width * Coalesce(gblZoom, 1)`), se desplaza con `sldPanX_3`/`sldPanY_3`, `ctnLienzo_3` recorta lo que sobra, y la rejilla mantiene el mismo nc × nf usando `gblRec*`.

Si se adopta G1, hay que hacer estas sustituciones en todas las fórmulas de 5.2 a 5.9:

| Elemento | Con BOR (`gblVis*`) | Con G1 (`C_editor.md`) |
|---|---|---|
| Margen de 5.2 | en `imgLienzo_3` | en `rectBaseLienzo_3` (su `Width`/`X`/`Y`); `imgLienzo_3` lo hereda |
| Borde izquierdo de lo visible, en coordenadas de imagen (`gblVisX`) | `gblVisX` | `Max(gblRecX, gblRecX + (rectBaseLienzo_3.X - imgLienzo_3.X) * gblRecW / imgLienzo_3.Width)` |
| Borde derecho de lo visible (`gblVisX + gblVisW`) | `gblVisX + gblVisW` | `Min(gblRecX + gblRecW, gblRecX + (rectBaseLienzo_3.X + rectBaseLienzo_3.Width - imgLienzo_3.X) * gblRecW / imgLienzo_3.Width)` |
| Bordes superior e inferior | `gblVisY`, `gblVisY + gblVisH` | lo mismo con `Y`, `Height` y `gblRecY`/`gblRecH` |
| Imagen a pantalla (marco, guías) | `imgLienzo_3.X + (v - gblVisX) * imgLienzo_3.Width / Max(gblVisW, 1)` | `imgLienzo_3.X + (v - gblRecX) * imgLienzo_3.Width / Max(gblRecW, 1)` (y lo mismo en Y) |
| Tolerancia del toque | `gblVisW / nc / 2` | `gblRecW / nc / 2` (en G1 `px`/`py` siguen con `gblRec*`) |
| `X`/`Width` de `sldRegX_mv` (y `Y`/`Height` de `sldRegY_mv`) | alineados con `imgLienzo_3` | alineados con `rectBaseLienzo_3` |
| Conflicto con la rejilla | ninguno | con `gblZoom` > 1 la imagen ampliada también ocupa el margen: las franjas de las reglas tapan las celdas del borde. Se llega a ellas desplazando con `sldPanX_3`/`sldPanY_3`. |
| Botones de zoom en 5.7 | `btnZoomMenos_3`, `btnZoomMas_3`, `btnZoom100_3`, `btnPan*_3` | `icoZoomMenos_3`, `icoZoomMas_3`, `btnZoomRestablecer_3`, y `DisplayMode` de `sldPanX_3`/`sldPanY_3` |

En G1 la precisión del toque no mejora al ampliar (lo dice `C_editor.md` §7.2), así que las reglas pasan a ser la única forma de posicionar con precisión fina.

- **Validación hecha.** Los fragmentos YAML de esta sección:
  - se analizaron con la librería `yaml` (0 errores);
  - se comprobó el balance de paréntesis y llaves de todas las fórmulas;
  - se armó una pantalla de prueba a partir de BOR **solo en el scratchpad**: 121 controles, sin nombres duplicados, y la rama "mover" queda antes de `!gblHayP1`.

  Esto **no** sustituye probar en Studio: Power Fx no se puede ejecutar fuera de Studio.

### 5.1 `OnVisible` de la pantalla: agregar al final

```
;
// ---- Herramienta Mover (copia) ----
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulsoMov, false)
```

- `gblMovArrastre`: la regla se movió y todavía no se confirma.
- `gblMovPrevX/Y`: valor de la regla en el tic anterior del Timer.
- `gblPulsoMov`: pulso para reiniciar solo las reglas.

### 5.2 `imgLienzo_3`: margen fijo para las reglas

El margen es **siempre** el mismo, para que la rejilla no se vuelva a medir al entrar o salir de "Mover". `Height` no cambia.

```yaml
Width: |-
  =// Margen fijo: 12 px arriba/izquierda y 36 px abajo/derecha para las
  // reglas de la herramienta Mover. Es fijo para que la rejilla no se
  // vuelva a medir al entrar o salir de Mover.
  Min(
      Parent.Width - 48,
      (Parent.Height - 48) * gblRecW / Max(gblRecH, 1)
  )
X: =12 + (Parent.Width - 48 - Self.Width) / 2
Y: =12 + (Parent.Height - 48 - Self.Height) / 2
```

`imgFoto_3`, `galFilas_3` y `penTrazos_3` ya toman X, Y, Width y Height de `imgLienzo_3`, así que se mueven solos.

### 5.3 Herramienta "Mover" en el panel

`galHerramientas_3`: con 10 opciones son 4 filas de `TemplateSize` 38.

```yaml
Height: =160
Items: |-
  =Table(
      { Cod: "rect",    Nom: "Rectángulo" },
      { Cod: "ellipse", Nom: "Elipse" },
      { Cod: "line",    Nom: "Línea" },
      { Cod: "arrow",   Nom: "Flecha" },
      { Cod: "text",    Nom: "Texto" },
      { Cod: "number",  Nom: "Número" },
      { Cod: "crop",    Nom: "Recortar" },
      { Cod: "pen",     Nom: "Lápiz" },
      { Cod: "zoom",    Nom: "Zoom (ver)" },
      { Cod: "mover",   Nom: "Mover" }
  )
```

`btnHerramienta_3.OnSelect` queda así. Se parte del de BOR (líneas 1685-1714) y se agregan tres cosas, marcadas `(nuevo)`: la confirmación pendiente al principio, el texto de "mover" en el `Switch` y la sincronización de las reglas al final.

```
=// (nuevo) Confirma un arrastre de regla pendiente antes de cambiar de herramienta.
With(
    {
        f0: LookUp(colFormas, Id = gblSel),
        vx0: Round(sldRegX_mv.Value, 0),
        vy0: Round(-sldRegY_mv.Value, 0)
    },
    With(
        {
            ox0: If(f0.Tipo in ["rect", "ellipse", "line", "arrow"], f0.W / 2, 0),
            oy0: If(f0.Tipo in ["rect", "ellipse", "line", "arrow"], f0.H / 2, 0)
        },
        If(
            gblMovArrastre && sldRegX_mv.Visible && !IsBlank(f0) &&
            (vx0 <> Round(f0.X + ox0, 0) || vy0 <> Round(f0.Y + oy0, 0)),
            Patch(colFormas, f0, { X: vx0 - ox0, Y: vy0 - oy0 })
        )
    )
);
Set(gblHerramienta, ThisItem.Cod);
Set(gblHayP1, false);
Set(
    gblEstado,
    Switch(
        ThisItem.Cod,
        "text",   "Escribe el texto abajo y toca donde colocarlo.",
        "number", "Toca donde poner el siguiente numero.",
        "crop",   "Toca dos esquinas para recortar.",
        "zoom",   "Toca dos esquinas de la zona a ampliar. Solo cambia la vista; la imagen no se modifica.",
        "pen",    "Dibuja a mano y pulsa 'Fijar trazos'.",
        "mover",  "Toca un símbolo para elegirlo. Toca un lugar vacío para llevarlo allí, o arrastra los círculos de las reglas (abajo y a la derecha).",
        "Toca dos puntos, inicio y fin de la forma."
    )
);
If(gblHerramienta <> "pen",
Collect(
    colTrazos,
    {
        Id: CountRows(colTrazos) + 1,
        Uri: With(
            { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
            Mid(j, 2, Len(j) - 2)
        ),
        RX: gblVisX, RY: gblVisY,
        RW: gblVisW, RH: gblVisH
    }
);
Reset(penTrazos_3);
Set(gblEstado, "Trazos fijados como capa."));
// (nuevo) Reglas sincronizadas con la forma elegida y sin arrastre pendiente.
Set(gblMovArrastre, false);
Set(gblMovPrevX, -1);
Set(gblMovPrevY, -1);
Set(gblPulsoMov, true);
Set(gblPulsoMov, false)
```

> En `galSimbolos_3.OnSelect`, que también cambia `gblHerramienta`, conviene pegar el mismo bloque `With(...)` de confirmación al principio y las cinco líneas `Set(gblMovArrastre…)…Set(gblPulsoMov, false)` al final.

### 5.4 Rama "mover" en `btnCelda_3.OnSelect`

Va como **primera rama** del `Switch(true, …)`: justo después de `true,`, antes de `gblHerramienta = "text",` y, sobre todo, antes de `!gblHayP1,`.

- Usa `nc` del `With` exterior y `px`/`py` del `With` interior, que ya existen.
- Para buscar la forma tocada, toma **la última** de `colFormas` que contiene el punto, porque es la que se dibuja encima. La tolerancia es media celda.

```
gblHerramienta = "mover",
With(
    {
        tol: gblVisW / nc / 2,
        cajas: ["rect", "ellipse", "line", "arrow"],
        f0: LookUp(colFormas, Id = gblSel),
        vx0: Round(sldRegX_mv.Value, 0),
        vy0: Round(-sldRegY_mv.Value, 0)
    },
    // a) Arrastre de regla todavia sin confirmar: se confirma primero.
    If(
        gblMovArrastre && sldRegX_mv.Visible && !IsBlank(f0) &&
        (vx0 <> Round(f0.X + If(f0.Tipo in cajas, f0.W / 2, 0), 0) ||
         vy0 <> Round(f0.Y + If(f0.Tipo in cajas, f0.H / 2, 0), 0)),
        Patch(
            colFormas,
            f0,
            {
                X: vx0 - If(f0.Tipo in cajas, f0.W / 2, 0),
                Y: vy0 - If(f0.Tipo in cajas, f0.H / 2, 0)
            }
        )
    );
    Set(gblMovArrastre, false);
    With(
        {
            // b) Forma bajo el toque: la ULTIMA de colFormas que contiene el
            //    punto (la que se dibuja encima). tol = media celda.
            toque: Last(
                Filter(
                    colFormas,
                    If(
                        ThisRecord.Tipo in cajas,
                        px >= Min(ThisRecord.X, ThisRecord.X + ThisRecord.W) - tol &&
                        px <= Max(ThisRecord.X, ThisRecord.X + ThisRecord.W) + tol &&
                        py >= Min(ThisRecord.Y, ThisRecord.Y + ThisRecord.H) - tol &&
                        py <= Max(ThisRecord.Y, ThisRecord.Y + ThisRecord.H) + tol,
                        ThisRecord.Tipo in ["text", "number"],
                        Abs(ThisRecord.X - px) <= ThisRecord.Tam + tol &&
                        Abs(ThisRecord.Y - py) <= ThisRecord.Tam / 2 + tol,
                        // simbolos: X, Y = centro; W x H = tamano
                        Abs(ThisRecord.X - px) <= Abs(ThisRecord.W) / 2 + tol &&
                        Abs(ThisRecord.Y - py) <= Abs(ThisRecord.H) / 2 + tol
                    )
                )
            ),
            sel: LookUp(colFormas, Id = gblSel)
        },
        If(
            // c) Toque sobre una forma: elegirla.
            !IsBlank(toque),
            Set(gblSel, toque.Id);
            Set(gblEstado, "Forma " & toque.Id & " elegida. Toca un lugar vacío para llevarla allí o arrastra las reglas."),
            // d) Toque en un lugar vacío con una forma elegida: llevarla allí.
            !IsBlank(sel),
            Patch(
                colFormas,
                sel,
                {
                    X: Round(px - If(sel.Tipo in cajas, sel.W / 2, 0), 0),
                    Y: Round(py - If(sel.Tipo in cajas, sel.H / 2, 0), 0)
                }
            );
            Set(gblEstado, "Forma " & sel.Id & " movida."),
            // e) Nada elegido.
            Set(gblEstado, "Toca primero el símbolo que quieres mover.")
        )
    );
    Set(gblMovPrevX, -1);
    Set(gblMovPrevY, -1);
    Set(gblPulso, true);
    Set(gblPulso, false)
),
```

El pulso `gblPulso` es el mismo que ya usan `galFormas_3` y la creación de formas. Reinicia las reglas (su `Reset` incluye `gblPulso`) y los deslizadores del panel izquierdo.

### 5.5 Controles nuevos dentro de `ctnLienzo_3.Children`

**Bloque 1: entre `imgLienzo_3` y `galFilas_3`.** Quedan debajo de la rejilla transparente: se ven pero no reciben clics.

```yaml
- shpGuiaV_mv:
    Control: Rectangle@2.3.0
    Properties:
      Fill: =RGBA(0, 229, 255, 0.85)
      Height: =imgLienzo_3.Height
      Visible: =sldRegX_mv.Visible
      Width: =1
      X: =imgLienzo_3.X + (sldRegX_mv.Value - gblVisX) * imgLienzo_3.Width / Max(gblVisW, 1)
      Y: =imgLienzo_3.Y
- shpGuiaH_mv:
    Control: Rectangle@2.3.0
    Properties:
      Fill: =RGBA(0, 229, 255, 0.85)
      Height: =1
      Visible: =sldRegX_mv.Visible
      Width: =imgLienzo_3.Width
      X: =imgLienzo_3.X
      Y: =imgLienzo_3.Y + (-sldRegY_mv.Value - gblVisY) * imgLienzo_3.Height / Max(gblVisH, 1)
- shpMarco_mv:
    Control: Rectangle@2.3.0
    Properties:
      BorderColor: =RGBA(0, 229, 255, 1)
      BorderStyle: =BorderStyle.Dashed
      BorderThickness: =2
      Fill: =RGBA(0, 229, 255, 0.18)
      Height: |-
        =Max(
            With(
                { f: LookUp(colFormas, Id = gblSel) },
                If(f.Tipo in ["text", "number"], f.Tam, Abs(f.H))
            ) * imgLienzo_3.Height / Max(gblVisH, 1),
            14
        )
      Visible: =sldRegX_mv.Visible
      Width: |-
        =Max(
            With(
                { f: LookUp(colFormas, Id = gblSel) },
                If(f.Tipo in ["text", "number"], f.Tam, Abs(f.W))
            ) * imgLienzo_3.Width / Max(gblVisW, 1),
            14
        )
      X: =imgLienzo_3.X + (sldRegX_mv.Value - gblVisX) * imgLienzo_3.Width / Max(gblVisW, 1) - Self.Width / 2
      Y: =imgLienzo_3.Y + (-sldRegY_mv.Value - gblVisY) * imgLienzo_3.Height / Max(gblVisH, 1) - Self.Height / 2
- lblCoord_mv:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(255, 255, 255, 1)
      Fill: =RGBA(0, 62, 108, 0.80)
      Font: =Font.'Segoe UI'
      Height: =22
      PaddingLeft: =6
      Size: =9
      Text: |-
        ="X " & Round(sldRegX_mv.Value, 0) & "  ·  Y " & Round(-sldRegY_mv.Value, 0) &
        If(gblMovArrastre, "  (sin confirmar)", "")
      Visible: =sldRegX_mv.Visible
      Width: =190
      X: =imgLienzo_3.X + 4
      Y: =imgLienzo_3.Y + 4
```

**Bloque 2: al final de `ctnLienzo_3.Children`**, después de `lblSinImagen_3`. Están en el margen de 5.2, así que no tapan ninguna celda.

```yaml
- sldRegX_mv:
    Control: Classic/Slider@2.1.0
    Properties:
      AccessibleLabel: ="Posición horizontal del símbolo elegido"
      Default: |-
        =With(
            { f: LookUp(colFormas, Id = gblSel) },
            Round(f.X + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0), 0)
        )
      HandleActiveFill: =RGBA(0, 120, 212, 1)
      HandleFill: =RGBA(0, 229, 255, 1)
      HandleHoverFill: =RGBA(0, 120, 212, 1)
      HandleSize: =22
      Height: =28
      Layout: =Layout.Horizontal
      Max: =Round(gblVisX + gblVisW, 0)
      Min: =Round(gblVisX, 0)
      OnChange: =If(gblHerramienta = "mover", Set(gblMovArrastre, true))
      RailFill: =RGBA(210, 210, 210, 1)
      RailHoverFill: =RGBA(190, 190, 190, 1)
      Reset: =gblPulso || gblPulsoMov
      ShowValue: =false
      Tooltip: ="Arrastra el círculo para mover el símbolo a la izquierda o a la derecha"
      ValueFill: =RGBA(210, 210, 210, 1)
      ValueHoverFill: =RGBA(190, 190, 190, 1)
      Visible: |-
        =gblHerramienta = "mover" && gblSel > 0 &&
        With(
            { f: LookUp(colFormas, Id = gblSel) },
            With(
                {
                    ax: f.X + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0),
                    ay: f.Y + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0)
                },
                ax >= gblVisX && ax <= gblVisX + gblVisW &&
                ay >= gblVisY && ay <= gblVisY + gblVisH
            )
        )
      Width: =imgLienzo_3.Width + 22
      X: =imgLienzo_3.X - 11
      Y: =imgLienzo_3.Y + imgLienzo_3.Height + 6
- sldRegY_mv:
    Control: Classic/Slider@2.1.0
    Properties:
      AccessibleLabel: ="Posición vertical del símbolo elegido"
      Default: |-
        =// Valor NEGATIVO de la Y: el deslizador vertical crece hacia arriba
        // y la Y de la imagen crece hacia abajo (comprobar en Vista previa).
        -1 * With(
            { f: LookUp(colFormas, Id = gblSel) },
            Round(f.Y + If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0), 0)
        )
      HandleActiveFill: =RGBA(0, 120, 212, 1)
      HandleFill: =RGBA(0, 229, 255, 1)
      HandleHoverFill: =RGBA(0, 120, 212, 1)
      HandleSize: =22
      Height: =imgLienzo_3.Height + 22
      Layout: =Layout.Vertical
      Max: =-Round(gblVisY, 0)
      Min: =-Round(gblVisY + gblVisH, 0)
      OnChange: =If(gblHerramienta = "mover", Set(gblMovArrastre, true))
      RailFill: =RGBA(210, 210, 210, 1)
      RailHoverFill: =RGBA(190, 190, 190, 1)
      Reset: =gblPulso || gblPulsoMov
      ShowValue: =false
      Tooltip: ="Arrastra el círculo para mover el símbolo hacia arriba o hacia abajo"
      ValueFill: =RGBA(210, 210, 210, 1)
      ValueHoverFill: =RGBA(190, 190, 190, 1)
      Visible: =sldRegX_mv.Visible
      Width: =28
      X: =imgLienzo_3.X + imgLienzo_3.Width + 6
      Y: =imgLienzo_3.Y - 11
```

Por qué se configuran así:

- **`ValueFill` igual a `RailFill`:** la barra parece una regla y no una barra de progreso.
- **`ShowValue` en false:** en la regla vertical el valor es negativo; la posición real la muestra `lblCoord_mv`. Una etiqueta junto al valor es además una de las pautas de accesibilidad del slider.
- **`X - 11` y `Width + 22`:** suponen que el centro del tirador llega hasta media `HandleSize` del borde. No está documentado; hay que calibrarlo (prueba 4). Si queda desfasado, solo se nota visualmente, porque el marco y la confirmación usan `Value` y no la posición del tirador.
- **`Visible` exige que el centro de la forma esté dentro de la ventana de zoom.** Si no lo estuviera, el slider recortaría el valor a `Min`/`Max` y una confirmación movería el símbolo al borde.

### 5.6 El Timer `tmrMover_mv`

Va a nivel de pantalla, como hermano de `Timer3` y `Timer5`.

```yaml
- tmrMover_mv:
    Control: Timer@2.1.0
    Properties:
      AutoPause: =true
      AutoStart: =false
      Duration: =500
      OnTimerEnd: |-
        =With(
            {
                f: LookUp(colFormas, Id = gblSel),
                vx: Round(sldRegX_mv.Value, 0),
                vy: Round(-sldRegY_mv.Value, 0)
            },
            With(
                {
                    ox: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0),
                    oy: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0)
                },
                If(
                    // 1) La regla todavia se mueve: recordar el valor y esperar otro tic.
                    vx <> gblMovPrevX || vy <> gblMovPrevY,
                    Set(gblMovPrevX, vx);
                    Set(gblMovPrevY, vy),

                    // 2) Quieta durante 500 ms, movida por el usuario y distinta de lo
                    //    guardado: se confirma en colFormas (el SVG se recompone UNA vez).
                    gblMovArrastre && !IsBlank(f) &&
                    (vx <> Round(f.X + ox, 0) || vy <> Round(f.Y + oy, 0)),
                    Patch(colFormas, f, { X: vx - ox, Y: vy - oy });
                    Set(gblMovArrastre, false);
                    Set(gblEstado, "Posición confirmada: X " & vx & ", Y " & vy & "."),

                    // 3) Nada que confirmar (p. ej. OnChange disparado por un Reset).
                    gblMovArrastre,
                    Set(gblMovArrastre, false)
                )
            )
        )
      Repeat: =true
      Start: =sldRegX_mv.Visible && !IsBlank(gblBase64)
      Visible: =false
```

Qué hace cada propiedad:

- **`Duration` 500 y `Repeat` true:** un tic cada 0,5 s mientras `Start` sea verdadero. La confirmación llega entre 0,5 y 1,0 s después de soltar.
- **`AutoStart` false:** no arranca al navegar a la pantalla; solo arranca cuando `Start` es verdadero, es decir, con "Mover", una forma elegida y su centro dentro de la ventana.
- **`AutoPause` true:** se detiene al salir de la pantalla. La documentación no dice cuál es el valor por defecto, por eso se fija.
- **`Visible` false:** es un temporizador "de fondo", como recomienda Microsoft Learn.
- **`OnTimerEnd`:**
  - Rama 1: mientras el valor cambia entre tics, solo lo recuerda (*debounce*).
  - Rama 2: cuando el valor no cambió en 500 ms, **y** el usuario tocó la regla (`gblMovArrastre`), **y** es distinto de lo guardado, hace un solo `Patch`.
  - Rama 3: limpia la bandera cuando el `OnChange` vino de un `Reset`, sin cambiar nada.
  - El cálculo en reposo (un `LookUp` y unas comparaciones) es despreciable.
- **Por qué hace falta la bandera `gblMovArrastre`:** evita confirmar valores viejos de la regla si su `Default` no se propaga a tiempo. Solo se confirma lo que el usuario movió.

**Variante "throttle".** Con ella el símbolo real se mueve cada 0,5 s *durante* el arrastre, que es la idea literal del usuario. El coste son hasta dos recomposiciones del SVG por segundo. `OnTimerEnd` sería:

```
=With(
    {
        f: LookUp(colFormas, Id = gblSel),
        vx: Round(sldRegX_mv.Value, 0),
        vy: Round(-sldRegY_mv.Value, 0)
    },
    With(
        {
            ox: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0),
            oy: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0)
        },
        If(
            gblMovArrastre && !IsBlank(f) &&
            (vx <> Round(f.X + ox, 0) || vy <> Round(f.Y + oy, 0)),
            Patch(colFormas, f, { X: vx - ox, Y: vy - oy }),
            gblMovArrastre,
            Set(gblMovArrastre, false)
        )
    )
)
```

Solo conviene si los planos son livianos. Depende de `Len(gblBase64)`, que `Timer3` muestra en `gblDiagImg` como `" | bytes " & Len(gblBase64)` y que no puedo medir desde aquí.

### 5.7 Protecciones en controles que ya existen (copia)

1. **Deslizadores X, Y, Ancho y Alto del panel izquierdo** (`sldX_3`, `sldY_3`, `sldW_3`, `sldH_3`): desactivarlos en "Mover", para que la posición se edite por una sola vía en ese modo. Ejemplo para `sldX_3`; igual en los otros tres:
   ```
   DisplayMode: =If(gblSel > 0 && gblHerramienta <> "mover", DisplayMode.Edit, DisplayMode.Disabled)
   ```
2. **`btnGuardarEdicion_3.DisplayMode`:** no guardar mientras hay una posición sin confirmar. Como mucho son unos 1 s. Lee `lblSvg_3.Text`, así que necesita la posición ya escrita.
   ```
   =If(
       IsBlank(gblBase64) || CountRows(colEditadas) >= 1 ||
       (gblMovArrastre && sldRegX_mv.Visible),
       DisplayMode.Disabled,
       DisplayMode.Edit
   )
   ```
3. **Botones de zoom y desplazamiento de BOR** (`btnZoomMenos_3`, `btnZoom100_3`, `btnPan*_3` y `btnZoomMas_3`). Si se cambia la ventana con un arrastre pendiente, el slider podría recortar el valor. Hay que agregar la misma condición:
   ```
   =If(gblZoom > 1 && !IsBlank(gblBase64) && !(gblMovArrastre && sldRegX_mv.Visible), DisplayMode.Edit, DisplayMode.Disabled)
   ```
   y para `btnZoomMas_3`:
   ```
   =If(IsBlank(gblBase64) || gblZoom >= 8 || (gblMovArrastre && sldRegX_mv.Visible), DisplayMode.Disabled, DisplayMode.Edit)
   ```
4. **`sldSimTam_3.OnChange` (recomendado).** Agregar la guarda que ya tienen `sldX_3`, `sldY_3`, `sldW_3` y `sldH_3`, para que los pulsos de selección no vuelvan cuadrado un símbolo deformado. Es el efecto ya existente descrito en 2.7; la herramienta Mover lo haría más frecuente.
   ```
   =If(
       gblSel > 0 &&
       LookUp(colFormas, Id = gblSel, Tipo) in [
           "lector", "contacto", "camara", "camaraI",
           "teclado", "sirena", "presencia", "biometrico"
       ] &&
       sldSimTam_3.Value <> Abs(LookUp(colFormas, Id = gblSel, W)),
       Patch(
           colFormas,
           LookUp(colFormas, Id = gblSel),
           { W: sldSimTam_3.Value, H: sldSimTam_3.Value }
       )
   )
   ```

### 5.8 Cómo se evitan los conflictos con los clics de la rejilla

1. **Nada interactivo encima de las celdas.** Las reglas, que son los únicos controles nuevos que reciben entrada, están en el margen fijo de 5.2, **fuera** de `imgLienzo_3`, que es lo que cubre `galFilas_3`.
2. **Lo visual, debajo de la rejilla.** El marco, la cruz y la etiqueta van antes de `galFilas_3` en `Children` (z-order ascendente, según la documentación de pa.yaml). Se ven a través de los botones transparentes de `btnCelda_3` y no les roban clics. Un control transparente encima sí capturaría el clic: lo deduzco del blog de Microsoft (1.2) y se confirma con la prueba 6.
3. **Rama propia y primera en el `Switch`.** En "Mover", `btnCelda_3` nunca crea formas ni fija `gblHayP1`. Además, `btnHerramienta_3` ya hace `Set(gblHayP1, false)` al cambiar de herramienta.
4. **Todo depende del modo.** Las reglas, el marco y el Timer solo existen con `gblHerramienta = "mover"` y una forma elegida, igual que hoy el lápiz y la rejilla se excluyen por modo (`galFilas_3.Visible` / `penTrazos_3.Visible`).
5. **La rejilla no se vuelve a medir.** El margen es fijo, y las `Items` de `galFilas_3`/`galCeldas_3` dependen solo del tamaño de `imgLienzo_3` y de `gblCelda`, no de `colFormas`. Un `Patch` del Timer no reconstruye la rejilla. Esto importa porque, según el comentario de `Timer5`, volver a medir a mitad de un rectángulo de dos toques desalinea los puntos.
6. **Confirmar antes de cambiar de contexto.** La confirmación pendiente va en línea (no con `Select`, que se ejecuta después) en la rama "mover", en `btnHerramienta_3` y en `galSimbolos_3`. Guardar y el zoom quedan desactivados mientras hay algo sin confirmar.

### 5.9 Simplificación posible después de probar

Si la prueba 2 muestra que el `OnChange` del slider clásico se dispara **solo al soltar**, se puede confirmar directamente en el `OnChange`. Así no hay ventana de espera y basta una recomposición por gesto. El Timer queda opcional, como red de seguridad.

`sldRegX_mv.OnChange`:
```
=If(
    gblHerramienta = "mover" && Self.Visible,
    With(
        { f: LookUp(colFormas, Id = gblSel) },
        With(
            { ox: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.W / 2, 0) },
            If(
                !IsBlank(f) && Round(Self.Value, 0) <> Round(f.X + ox, 0),
                Patch(colFormas, f, { X: Round(Self.Value, 0) - ox })
            )
        )
    )
)
```

`sldRegY_mv.OnChange`:
```
=If(
    gblHerramienta = "mover" && Self.Visible,
    With(
        { f: LookUp(colFormas, Id = gblSel) },
        With(
            { oy: If(f.Tipo in ["rect", "ellipse", "line", "arrow"], f.H / 2, 0) },
            If(
                !IsBlank(f) && Round(-Self.Value, 0) <> Round(f.Y + oy, 0),
                Patch(colFormas, f, { Y: Round(-Self.Value, 0) - oy })
            )
        )
    )
)
```

Si en cambio `OnChange` se dispara continuamente durante el arrastre, hay que mantener el Timer de 5.6.

---

## 6. Pruebas en Vista previa (F5) antes de dar por buena la técnica

Los timers no corren en el modo de edición de Studio: *"In Power Apps Studio, timers run only in Preview mode."*

| # | Qué probar | Cómo | Resultado esperado / qué hacer si falla |
|---|---|---|---|
| 1 | ¿`Value` del slider clásico cambia **durante** el arrastre? | Mirar `lblCoord_mv` mientras se arrastra. | Debe cambiar en vivo. Si solo cambia al soltar, el marco "salta" al soltar; la técnica sigue funcionando. |
| 2 | ¿Cuándo se dispara `OnChange`? | Agregar temporalmente `Set(gblCnt, gblCnt + 1)` al `OnChange` y mostrar `gblCnt`. | Si sube **una** vez por arrastre, aplicar 5.9. Si sube continuamente, mantener el Timer de 5.6. |
| 3 | Sentido del slider **vertical** clásico. | Llevar el tirador arriba del todo: `lblCoord_mv` debe mostrar Y ≈ `gblVisY`. | El slider moderno documenta *"Handle moves bottom to top"*. Si el clásico fuera al revés, quitar el signo negativo: `Min = gblVisY`, `Max = gblVisY + gblVisH`, `Default` positivo, y `sldRegY_mv.Value` en lugar de `-sldRegY_mv.Value` en todas las fórmulas. |
| 4 | Desfase del riel. | Llevar cada regla a sus extremos: la guía debe tocar el borde de la imagen y el centro del tirador debe quedar sobre la guía. | Ajustar `X - 11` y `Width + 22` (y `Y - 11` y `Height + 22`) según `HandleSize`. |
| 5 | (Solo si se usa la cruceta d) ¿`Pressed` sigue en true mientras se mantiene presionado? | Etiqueta con `btnX.Pressed`. | La documentación dice que sí; la comunidad dice que es un pulso. |
| 6 | Interacción con la rejilla. | En "Mover", hacer clic sobre el marco y la cruz. | Debe elegir o soltar (el clic llega a `btnCelda_3`). Si no, el orden en `Children` quedó mal. |
| 7 | Rendimiento. | Plano grande: medir cuánto tarda el símbolo en aparecer después de soltar. | Con debounce, una recomposición. Si es lenta, no usar la variante throttle. |
| 8 | Teclado (opcional). | Tab hasta la regla y flechas. | La documentación del slider exige mostrar el valor al usarlo con teclado (`lblCoord_mv` lo cumple). El tamaño del paso con flechas no está documentado. |

---

## 7. Riesgos y puntos NO verificados

1. **No documentado para el slider clásico:**
   - si `Value` cambia durante el arrastre (sí lo está para el moderno);
   - cuándo se dispara `OnChange`;
   - el sentido del modo vertical;
   - el desfase del riel;
   - el tamaño del paso.

   Se cubre con las pruebas 1 a 4. El diseño funciona en ambos casos de `OnChange`.
2. **Que `Reset` dispare `OnChange`** solo consta en un comentario del desarrollador en `sldX_3` (PUB, líneas 328-331), no en Microsoft Learn. El diseño lo tolera con la bandera y la comparación.
3. **Fuentes de la comunidad (1.2) sin poder abrirlas:** "no soportado", el video del slider oculto, el `Pressed` como pulso y el hilo del juego. Están citadas por el resumen del buscador y marcadas así.
4. **Copia de la pantalla:**
   - Los timers copiados (`Timer3` y `Timer5`) comparten las variables globales de arranque (`inicioTimer`, `varTimerRecargarIMG`).
   - No está documentado si un timer de una pantalla **no visible** arranca cuando cambia su `Start`; solo se describe `AutoPause`. Si arrancara, `OPPSgetImg.Run` podría llamarse dos veces.
   - Recomendación: en la copia, fijar `AutoPause: =true` en todos los timers y usar variables de arranque propias (por ejemplo, `inicioTimerMov`).
   - La navegación hacia la copia necesita las mismas variables de contexto que la original: `PDForIMG`, `varDisplayName`, `varProyIDeditado`, `varIdentifier`, `PDFIdentifier`, `rutaPdfPrev`. Hoy se pasan en `scrInicio.pa.yaml` (dos `Navigate` a `scrEditorImagenFinal_2`) y en `scrEditorPdf.pa.yaml`.
5. **La selección por toque de un texto es aproximada.** Solo cerca de su inicio, porque el texto se dibuja hacia la derecha desde X. Para textos largos es mejor elegirlos en `galFormas_3`.
6. **Arrastre pendiente de menos de 1 s** al cambiar de herramienta: se confirma en línea (5.3 y 5.4). Si se elige otra forma desde `galFormas_3` en ese instante, el movimiento pendiente se **pierde**, pero no se aplica a la forma equivocada: el pulso reinicia las reglas a la nueva forma y la comparación evita escribir.
7. **Dependencia del diseño de zoom final.** Las fórmulas siguen el borrador BOR (`gblVis*`, herramienta `"zoom"`, símbolo `"biometrico"`). `analisis\C_editor.md` §7 recomienda otro diseño (G1, con `rectBaseLienzo_3`, `sldPanX_3` y `sldPanY_3`); en ese caso se aplica la tabla de 5.0.1. Con cualquiera de los dos hay que revisar los nombres antes de pegar.
8. **Teléfonos:** el editor no es usable por diseño (paneles fijos de 320 y 340 px), con o sin esta técnica. En tablet horizontal y en navegador de escritorio sí.

---

## 8. URLs consultadas

Microsoft Learn (abiertas; `ms.date` entre paréntesis):

- Slider (clásico): https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-slider (2016-10-25; actualizado 2026-10-13)
- Slider moderno: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/modern-controls/modern-control-slider (2026-04-16)
- Pen input: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-pen-input (2024-03-25)
- Timer: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-timer (2016-10-25; actualizado 2026-10-13)
- Button (clásico): https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-button (2025-05-23)
- Button moderno: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/modern-controls/modern-control-button (2026-04-16)
- Image: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/control-image (2021-09-22)
- Propiedades comunes: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/controls/properties-core (2025-07-25)
- If y Switch: https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-if (2024-06-10)
- Select: https://learn.microsoft.com/en-us/power-platform/power-fx/reference/function-select (2025-06-20)
- Archivos pa.yaml: https://learn.microsoft.com/en-us/power-apps/maker/canvas-apps/power-apps-yaml (2025-03-18). El esquema que enlaza es https://raw.githubusercontent.com/microsoft/PowerApps-Tooling/refs/heads/master/schemas/pa-yaml/v3.0/pa.schema.yaml; usé la copia local `D:\ClaudeTemp\OPPS-final\esquema\pa_schema.json`.
- Componentes de código en canvas: https://learn.microsoft.com/en-us/power-apps/developer/component-framework/component-framework-for-canvas-apps (2026-08-20)
- Show "Enabling drag & drop in canvas-based Power Apps with PCF": https://learn.microsoft.com/en-us/shows/powerful-devs/enabling-drag-drop-in-canvas-based-power-apps-with-pcf (actualizado 2021-11-16)

Otras fuentes:

- Blog de Microsoft, "UX Patterns: Custom Slider" (2017-11-15): https://www.microsoft.com/en-us/power-platform/blog/power-apps/ux-patterns-custom-slider-2/ (llegué desde https://www.microsoft.com/en-us/power-platform/blog/?p=147)
- pcf.gallery, Click Coordinates: https://pcf.gallery/click-coordinates
- SharePains, "OnChange events in Power Apps" (2025): https://sharepains.com/2025/03/09/onchange-events-in-power-apps/. No aclara cuándo se dispara el `OnChange` del slider.

No se pudieron abrir (redirigen a la portada del foro; contenido tomado solo del resumen del buscador):

- https://community.powerapps.com/t5/Building-Power-Apps/Get-the-coordinates-of-a-click-touch-event/m-p/8461
- https://powerusers.microsoft.com/t5/Videos/PowerApps-Draggable-Moveable-Control/m-p/354672
- https://powerusers.microsoft.com/t5/PowerApps-Forum/Visible-on-ButtonPressed/m-p/34098
- https://powerusers.microsoft.com/t5/Building-Power-Apps/Game-Layout/td-p/32997

Solo vistas en resultados de búsqueda, no abiertas:

- https://pcf.gallery/onhover-for-power-apps-canvas-apps
- https://pcf.gallery/power-drag-drop/
- https://github.com/scottdurow/powerapps-pcf-samples/tree/master/CanvasDnD
