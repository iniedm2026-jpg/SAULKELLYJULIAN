# OPP-S — Entrega final

- **Fecha:** 26/10/2026. **Actualizada el 27/10/2026:** editor de imágenes en una sola pantalla; por la tarde, "Crear nuevo proyecto" solo para INI y el combo de Admin; y al final, la leyenda como objeto en el editor (ver abajo).
- **Entorno:** IN_Prod.
- **Versión base de la app:** `20261026T175905Z`. Es la última publicada; lo verifiqué antes y después de los cambios.
- **Respaldo completo previo a los cambios:** `D:\FLUJOS OPPS\backup final` (listas con esquema, pantallas, `.msapp`, flujos y paquete importable). Para restaurar, consulte `LEEME_RESPALDO.md` en esa carpeta.

---

## Novedad del 27/10/2026 (final de la tarde): leyenda como objeto, Mover al tocar un símbolo y tamaño con flechas

Lo que pidió: hacer clic en la leyenda y cambiarla con el mouse (alargarla, estirarla, cambiar su tamaño) y moverla como un objeto; que tocar un símbolo active Mover; y que el tamaño del símbolo se cambie con flechas y un cuadro con el número.

**Qué cambia en `scrEditorImagenFinal_2`:**
- **La leyenda es un objeto.** Se elige de tres maneras: tocándola en la imagen (con cualquier herramienta de dibujo o con Mover), en la lista "2. Ajuste fino" o con **"✥ Mover"** en la sección Leyenda. Al elegirla se activa Mover y se mueve como cualquier forma: con los círculos cian o tocando su nuevo lugar.
- **Cambiar el tamaño con el mouse.** Toque **⤡**, el botón cuadrado donde se juntan los dos círculos (abajo a la derecha de la imagen), o **"⤡ Tamaño"** en la sección Leyenda. Los círculos se ponen **naranjas**:
  - el de abajo cambia el **ancho** (alargar);
  - el de la derecha cambia el **alto** (estirar);
  - con la herramienta Mover, también puede tocar dónde quiere la esquina inferior derecha.

  El texto y los íconos se ajustan a la caja. Toque ⤡ otra vez para volver a mover. ⤡ también sirve para rectángulos, elipses, líneas y flechas.
- **Esquinas y tamaños de la sección Leyenda** (Sup. izq.… y Peq., Med., Gr.): ahora también llevan o cambian la leyenda que ya está en la imagen, y se resaltan según cómo está.
- **La leyenda nace con el primer símbolo** y crece una fila con cada tipo de símbolo nuevo, sin salir de la imagen. Si se recorta la imagen, la leyenda queda dentro del recorte. "Deshacer" deshace también sus cambios.
- **Tocar un símbolo activa Mover.** Con cualquier herramienta de dibujo, tocar un símbolo ya colocado lo elige y activa Mover: el toque siguiente lo lleva a ese lugar. Tocar la celda vecina sigue poniendo un símbolo nuevo. Para seguir agregando símbolos, elíjalo otra vez en "Símbolos".
- **Tamaño del símbolo:** en "2. Ajuste fino", flechas **▼ ▲** (de 5 en 5 px) y un cuadro con el número en px (escriba el número y presione Enter). Reemplazan al deslizador, que iba de 8 a 1600 px y era difícil de ajustar.

**Qué debe hacer en Power Apps Studio:** paso 7 de la sección 3. Solo hay que pegar el editor: lo demás de la tarde ya lo publicó usted a las 13:17.

---

## Novedad del 27/10/2026 (tarde): "Crear nuevo proyecto" solo para INI — ✅ aplicado y publicado por usted (13:17)

A su pedido, el botón **"Crear nuevo proyecto"** (`btnActualizarInicio_2`) deja de verse para OPPS y se ve **solo para INI**, es decir, para quien tiene una fila con `Seccion = INI` en OPPSencargados. El 26/10 se había pedido solo para OPPS (requisito 6).

| Usuario | ¿Ve "Crear nuevo proyecto"? |
|---|---|
| Con fila INI, aunque tenga además una fila Admin u OPPS | Sí |
| Solo OPPS | No |
| Solo Admin | No |
| Correo que no está en OPPSencargados | No |

**Qué cambia:**
- `App.OnStart` calcula un rol nuevo, `varEsINI`, igual que `varEsAdmin` y `varEsOPPS`. El resto del OnStart no cambia. Archivo: `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\App_OnStart.txt`.
- `btnActualizarInicio_2.Visible` pasa de `varEsOPPS` a `varEsINI`. Es una sola propiedad, así que `scrInicio` no se vuelve a pegar y se conservan sus ajustes.

**Qué debe hacer en Power Apps Studio:** paso 5 de la sección 3.

---

## Novedad del 27/10/2026: editor de imágenes en una sola pantalla

Usted ya pegó y publicó las pantallas de esta entrega (versión de la app `20261027T132840Z`, 8:31 a. m.). La nueva versión del editor se generó **a partir de esa versión**, así que conserva su ajuste a la lista de símbolos. `scrInicio` y `srcCrear` no cambian, y `App.OnStart` solo cambia por la novedad de la tarde (arriba). Sus archivos anteriores quedaron en `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\`, porque si se vuelven a pegar se perderían sus ajustes.

**Qué cambia en `scrEditorImagenFinal_2`:**
- **Mover con el mouse, en el mismo editor y para cualquier objeto** (símbolos, rectángulos, elipses, líneas, flechas, textos y números):
  - **Al agregar un objeto**, quedan visibles junto a la imagen dos **círculos cian**: uno abajo (izquierda/derecha) y otro a la derecha (arriba/abajo). Arrástrelos y el objeto los sigue con una vista previa. Medio segundo después de soltar, queda en su lugar. La herramienta no cambia, así que puede seguir agregando objetos.
  - **Al tocar un objeto en la lista "2. Ajuste fino"**, se activa la herramienta **"Mover"**: aparecen los círculos y el **próximo toque** en la imagen lleva el objeto a ese lugar. Con zoom, la vista se centra en el objeto.
  - La herramienta **"Mover"** también está en "1. Herramientas": un toque sobre un objeto lo elige y el toque siguiente lo lleva. Un toque en un lugar vacío, sin objeto elegido, quita la selección.
  - El objeto nunca sale de la imagen: se detiene en el borde.
- **Encabezado:** "Editor de Imágenes - **OPP-S**".
- **Deshacer** deshace en orden:
  - lo último que se agregó;
  - lo último que se movió o cambió (color, grosor, tamaño, giro, texto);
  - un recorte;
  - un trazo del lápiz ya fijado.

  También cancela un primer punto marcado. Antes, sin el lápiz, no hacía nada. Con el lápiz sigue descartando la tinta sin fijar.
- **La cuadrícula y la cruz del primer punto ya no se guardan en la imagen** (antes, "Guardar edición" con la cuadrícula visible la dejaba dentro del archivo).
- **Barra de estado** bajo las herramientas, con lo que hay que hacer en cada paso. La lista "Ajuste fino" muestra nombres legibles ("Cámara fija", "Rectángulo"…).
- El zoom, el recorte, el lápiz, los símbolos, la leyenda, guardar y enviar funcionan igual que antes.

**Qué debe hacer en Power Apps Studio** (detalle en el paso 4 de la sección 3):
1. ✅ Elimine la pantalla **`scrEditorImagenMover`**: ya no se usa.
2. ✅ Elimine **`scrEditorImagenFinal_2`** y pegue el archivo del editor. Compruebe que el nombre quedó exactamente igual.
3. Pruebe con F5 (sección 4), guarde y publique.

Los puntos 1 y 2 ya están hechos en su borrador de las 12:10 p. m. Falta el 3.

---

## 1. Qué se hizo (por requisito)

| # | Requisito | Qué se hizo | Archivo |
|---|---|---|---|
| 1 | Flujo diario de días faltantes | Flujo nuevo `OPPSdiasFaltantesDiario`. Funciona así:<br>• Se ejecuta todos los días a las 6:00 a. m. (hora de Panamá).<br>• Actualiza `Dias_Faltantes` de cada proyecto no completado. Nunca toca `Estado`.<br>• Cada semana desde la recepción envía un **recordatorio**: "semanal" si está a tiempo, "con atraso" si ya venció.<br>• Cuando falta **una semana**, envía "Falta una semana para el vencimiento" con **importancia alta**. Si ese día no hubo ejecución, lo envía en la siguiente con los días reales ("Faltan N días…"). Si el proyecto se creó con 7 días o menos de plazo, lo envía en la primera ejecución después de crearlo.<br>• No repite correos si se ejecuta dos veces el mismo día.<br>• Limitación conocida: si el flujo no corre justo el día de un recordatorio semanal, ese recordatorio no se reenvía. El siguiente llega a la semana. | `02_Flujos\OPPSdiasFaltantesDiario__nuevo.json` |
| 1b | Máximo 3 semanas al crear | En `srcCrear`, la fecha de vencimiento solo admite de 5 a 21 días. Por defecto es hoy + 21. Valida al elegir la fecha y al guardar. | `01_App_pantallas\srcCrear.pa.yaml` |
| 2 | Zoom en el editor sin editar la imagen | El zoom es **independiente de "Recortar"** y solo cambia la vista; la imagen guardada no cambia. Tiene dos formas de uso:<br>• una barra bajo el lienzo con − / + / 100 % y flechas para desplazar la vista;<br>• la herramienta "Zoom (ver)", que amplía una zona tocando dos esquinas. | `01_App_pantallas\scrEditorImagenFinal_2.pa.yaml` |
| 3 | Símbolo "lector biométrico" | Cuadro rosado con una **B** negra al centro. Aparece en la lista de símbolos, sobre la imagen y en la leyenda. | ídem |
| 4 | Renombrar cámaras | "Cámara fija - Exterior" → **"Cámara fija"** y "Cámara fija - Interior" → **"Cámara PTZ"**. | ídem |
| 5 | Correos de cambio de estado | En los 6 correos de 4 flujos:<br>• el asunto empieza con **[ESI]**;<br>• se incluye **el enlace indicado**, con un botón "Abrir la aplicación OPP-S".<br>2 correos llevaban a la app antigua "OPPS"; ya llevan a OPP-S. | `02_Flujos\` |
| 6 | `btnActualizarInicio_2` solo para OPPS → **27/10 (tarde): solo para INI** | El botón "Crear nuevo proyecto" solo se ve si el correo del usuario tiene `Seccion = INI` en OPPSencargados (`varEsINI`). El 26/10 se entregó solo para OPPS (`varEsOPPS`). | `01_App_pantallas\App_OnStart.txt` y la propiedad `Visible` del botón (paso 5) |
| 7 | Análisis de listas y bibliotecas | Las 13 listas y bibliotecas visibles: columnas, datos, relaciones, índices, delegación, riesgos y recomendaciones. | `03_Analisis\01_Analisis_SharePoint_OPPS.md` |
| 8 | Combo de personas solo para Admin | Solo para quien tiene `Seccion = Admin` en OPPSencargados, aparece un combo con las personas. Desde el 27/10 por la tarde lista a todos los encargados de OPPSencargados, con sus secciones (paso 6). Al elegir una persona, la galería y los contadores muestran sus plantas. Hay dos opciones adicionales: "(Mis proyectos)" y "(Todas las personas)". Para cualquier otro usuario el combo no existe y la pantalla funciona igual. | `01_App_pantallas\scrInicio.pa.yaml` |
| 9 | Mover símbolos con el mouse | **27/10: integrado en el editor normal** (antes era la copia `scrEditorImagenMover`, que se elimina). Para cualquier objeto:<br>• al agregarlo o tocarlo en "2. Ajuste fino" aparecen dos **reglas** (círculos cian) junto a la imagen; al arrastrarlas, una vista previa sigue al mouse y un **temporizador de 500 ms** confirma la posición cuando la regla queda quieta;<br>• con la herramienta **"Mover"** (se activa sola al tocar un objeto en la lista), un toque elige el objeto y el siguiente lo lleva a ese lugar.<br>"Deshacer" ahora deshace en orden objetos agregados, movimientos, cambios, recortes y trazos. | `01_App_pantallas\scrEditorImagenFinal_2.pa.yaml` y `03_Analisis\03_Editor_unico.md` |
| 9b | Encabezado del editor | "Editor de Imágenes - OPP-S". | ídem |
| 9c | Leyenda como objeto (27/10, final de la tarde) | Se toca en la imagen, se mueve como cualquier forma y cambia de tamaño con el mouse: botón ⤡ (o "⤡ Tamaño") y los círculos, que pasan a cambiar el ancho y el alto. ⤡ sirve también para rectángulos, elipses, líneas y flechas. | `01_App_pantallas\scrEditorImagenFinal_2.pa.yaml` (paso 7) |
| 9d | Tocar un símbolo activa Mover | Con cualquier herramienta de dibujo, tocar un símbolo colocado lo elige y activa Mover. | ídem |
| 9e | Tamaño del símbolo con flechas | ▼ ▲ de 5 en 5 px y un cuadro con el número, en vez del deslizador. | ídem |
| 10 | Revisión de flujos y app | Se verificó la última versión de todo y se corrigieron fallos que estaban en producción (sección 5). | `03_Analisis\02_Revision_flujos_y_app.md` |

---

## 2. Contenido de esta carpeta

```
OPP-S entrega final\
├─ LEEME_ENTREGA.md                 (este archivo)
├─ 01_App_pantallas\
│   ├─ scrEditorImagenFinal_2.pa.yaml   27/10, final de la tarde: PEGAR (leyenda como objeto, paso 7)
│   ├─ ya_aplicadas_27-10_no_volver_a_pegar\   ya están en la app (publicada a las 13:17)
│   │   ├─ App_OnStart.txt              OnStart con varEsINI (paso 5)
│   │   ├─ scrInicio.pa.yaml            inicio con el combo de Admin y "Crear nuevo proyecto" solo INI (pasos 5 y 6)
│   │   ├─ combo_admin_scrInicio\       las fórmulas sueltas del paso 6
│   │   ├─ scrEditorImagenFinal_2.pa.yaml   editor de las 12:10 (su copia), por si hay que volver atrás
│   │   └─ srcCrear.pa.yaml             con sus ajustes
│   └─ obsoletas\
│       ├─ App_OnStart__manana_27-10.txt              OnStart de la mañana (sin varEsINI)
│       ├─ scrInicio__manana_27-10.pa.yaml            inicio de la mañana (su copia)
│       ├─ scrEditorImagenMover.pa.yaml               copia "Mover" del 26/10 (eliminarla de la app)
│       └─ scrEditorImagenFinal_2__version_26-10.pa.yaml  editor del 26/10
├─ 02_Flujos\                        definición JSON de cada flujo modificado y del nuevo
├─ 03_Analisis\                      análisis de SharePoint, revisión, editor único y anexos técnicos
└─ 04_Pruebas_correos\               vistas previas de los avisos del flujo diario
```

Todos los YAML se validaron contra el esquema oficial de Power Apps (pa.yaml v3) y dan **0 errores**. Ningún nombre de control se repite en la app. Además, las 1277 fórmulas del editor nuevo se revisaron con el motor Power Fx de Microsoft:
- sintaxis: 0 errores;
- nombres y tipos: 0 errores en las 1270 fórmulas que se pueden modelar fuera de Studio. Las 7 restantes llaman a flujos, a SharePoint o a `Navigate` y no cambiaron.

---

## 3. Cómo aplicar los cambios (en este orden)

### Paso 1. Flujos — ✅ PUBLICADOS el 27/10/2026 a las 7:14 (hora de Panamá)

- Los 6 flujos modificados se publicaron en IN_Prod. Antes de publicar cada uno se guardó la versión anterior en `02_Flujos\respaldos\`.
- El flujo nuevo **OPPSdiasFaltantesDiario** (`df55d5f9-6802-471c-b7b1-1bf383b78b62`) quedó **activado**. Primera ejecución: **28/10/2026 a las 6:00 a. m.**
- Se comprobó en producción que los 7 están encendidos y que su definición es idéntica a la de los JSON de esta carpeta.
- **Pendiente de decisión** (no se hizo):
  - desactivar `OPPSdiasfaltantes`;
  - reenviar la ejecución fallida de `OPPSguardadofinal` del proyecto 145 (`08584085669558790271188526178CU10`). Generaría su consolidado y el correo de completado.

| Flujo | Cambio |
|---|---|
| OPPScreateFolderProy | [ESI] + enlace. Quita 3 acciones finales que fallaban siempre (por eso cada creación quedaba "Failed"). `Recibido_OPPS` en hora de Panamá. Fecha del correo dd/MM/yyyy. |
| OPPScreateEncargado | [ESI] + enlace (antes llevaba a la app antigua). |
| OPPSfinalizarRevisión | [ESI] + enlace. Tabla de responsables reparada. Escribe el estado válido "Pendiente de aprobación posterior a rechazo". |
| OPPSconsolidadoPDF | [ESI] + enlace en los dos correos (rechazo y completado). |
| OPPScreateSupEncargados | Ya no reescribe filas con `Seccion = Admin`. |
| OPPSguardadofinal | Acepta comentarios vacíos (causa del proyecto 145 "Completado" sin consolidado). |
| **OPPSdiasFaltantesDiario** | **Nuevo.** Primera ejecución: el día siguiente a las 6:00 a. m. |

**Recomendado:** desactivar `OPPSdiasfaltantes` (manual), porque escribe "Vencido" o "Próximo a vencer" en `Estado` y rompe las acciones de la app. El flujo nuevo lo reemplaza.

### Paso 2. SharePoint: dar de alta a los Admin

En la lista **OPPSencargados**, agregue un elemento por cada Admin con estos valores:
- **Encargado:** la persona.
- **Seccion:** `Admin`.
- **Email:** su correo en minúsculas.

Si esa persona también trabaja como OPPS o INI, **conserve su fila actual y agregue otra** con `Admin`. La app reconoce cada rol por separado, y `OPPScreateSupEncargados` ya no modifica las filas Admin.

### Paso 3. App (Power Apps Studio) — ✅ HECHO por usted el 27/10/2026 (publicado a las 8:31 a. m.)

Se deja la descripción como referencia. Los archivos de este paso están ahora en `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\` (y la copia Mover en `obsoletas\`): **no los vuelva a pegar**.

1. Abra OPP-S en modo edición. El `.msapp` de respaldo está en `D:\FLUJOS OPPS\backup final\app\`.
2. **App > OnStart:** seleccione el objeto **App**, propiedad **OnStart**, borre la fórmula de la barra de fórmulas y pegue el contenido completo de `App_OnStart.txt`. El archivo ya viene sin el signo `=` inicial, tal como lo espera la barra de fórmulas.
   - Agrega los roles `varEsAdmin` y `varEsOPPS`.
   - Para quien no es Admin, `varUserUnidad` se calcula igual que antes.
3. **Pantalla nueva:** pegue `scrEditorImagenMover.pa.yaml` en la vista de árbol. Hágalo antes que el editor, porque el botón nuevo del editor navega a esta pantalla.
4. **Pantallas que se reemplazan**, en este orden: `scrEditorImagenFinal_2`, `srcCrear` y `scrInicio`. Para cada una:
   1. Elimine la pantalla actual.
   2. Pegue el YAML completo.
   3. Compruebe que el nombre quedó **exactamente igual**, sin sufijos como "_1".

   Mientras falta una pantalla, otras fórmulas que la usan pueden mostrar error. El error desaparece al pegar la nueva.
5. Mueva **scrInicio** al **primer lugar** de la lista de pantallas: es la pantalla de inicio.
6. Revise el **Comprobador de la app** (Errores). Si alguna fórmula que menciona una pantalla reemplazada sigue con error, selecciónela y pulse Enter para que se reevalúe.
7. Pruebe con F5 (sección 4) y después **Guardar** y **Publicar**.

### Paso 4. Editor en una sola pantalla (27/10/2026) — ✅ HECHO por usted (publicado a las 13:17)

Su borrador ya tiene el editor nuevo y ya no tiene `scrEditorImagenMover`. Coincide con el archivo entregado (125 controles); solo difieren dos ajustes suyos a la lista de símbolos (`imgSimIcono_3.Width` y `lblSimNom_3.X` en 1), que se conservan. Ese editor quedó en `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\scrEditorImagenFinal_2.pa.yaml`. El de la raíz es el nuevo del paso 7.

Se deja la descripción como referencia:

1. Abra OPP-S en modo edición.
2. Elimine la pantalla **`scrEditorImagenMover`** (clic derecho → Eliminar). Ya no la usa ningún botón.
3. Elimine la pantalla **`scrEditorImagenFinal_2`**.
4. Abra el archivo del editor, copie **todo** el contenido y péguelo en la vista de árbol, igual que la vez anterior.
5. Compruebe que el nombre quedó **exactamente** `scrEditorImagenFinal_2`, sin sufijos como "_1". Mientras faltaba la pantalla, los botones de `scrInicio` y `scrEditorPdf` que navegan a ella muestran error; desaparece al pegarla. Si alguno sigue con error, selecciónelo y pulse Enter.
6. Revise el **Comprobador de la app** (Errores) y pruebe con F5 (sección 4, "Editor"). Los círculos de mover usan un temporizador, y en Studio los temporizadores solo corren en Vista previa (F5).
7. **Guardar** y **Publicar**.

Para volver atrás: Power Apps conserva las versiones anteriores de la app (Detalles → Versiones → Restaurar). También puede pegar los archivos de `01_App_pantallas\obsoletas\`.

### Paso 5. "Crear nuevo proyecto" solo para INI (27/10/2026, tarde) — ✅ HECHO por usted (publicado a las 13:17)

Se deja la descripción como referencia. El archivo está ahora en `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\`.

1. Abra OPP-S en modo edición. Puede hacerlo sobre el mismo borrador del paso 4.
2. **App > OnStart:** seleccione el objeto **App**, propiedad **OnStart**, borre la fórmula y pegue todo `App_OnStart.txt`. Es el OnStart actual con un bloque nuevo (`varEsINI`); viene sin el `=` inicial.
3. **Botón:** en `scrInicio`, seleccione **`btnActualizarInicio_2`** ("Crear nuevo proyecto"), propiedad **Visible**, borre `varEsOPPS` (con su comentario) y pegue:
   ```
   // Solo integrantes de INI (Seccion INI en OPPSencargados).
   varEsINI
   ```
4. En la vista de árbol, **App > ⋯ > Ejecutar OnStart**. Studio no ejecuta el OnStart al pegarlo: sin este paso, `varEsINI` queda vacía y el botón no se ve ni en Studio ni en F5.
5. Pruebe (sección 4, "Inicio") y después **Guardar** y **Publicar**. Si publica junto con el editor del paso 4, pruebe ambos antes.

Para volver atrás: ponga otra vez `varEsOPPS` en `Visible`. El bloque `varEsINI` del OnStart puede quedar: no afecta nada más.

### Paso 6. Combo de Admin con todos los encargados (27/10/2026, tarde) — ✅ HECHO por usted (publicado a las 13:17)

Se deja la descripción como referencia. Los archivos están ahora en `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\`.

El combo `cmbPersonaAdminInicio` se ve solo si `varEsAdmin` (App.OnStart) es verdadero, y lista **todos los encargados** de OPPSencargados, una vez por persona y con sus secciones ("Ana Pérez (OPPS, Admin)"), además de "(Mis proyectos)" y "(Todas las personas)". Antes listaba solo a quienes participaban en algún proyecto, y su texto mostraba el correo.

La lista se arma siempre en `scrInicio.OnVisible`, sea o no Admin el usuario. La app tiene activado el OnStart sin bloqueo, así que `OnVisible` puede ejecutarse antes de que `varEsAdmin` exista. El combo, en cambio, solo aparece para Admin. `OnVisible` ya no vuelve a calcular `varEsAdmin` ni `varEsOPPS`: solo los calcula el OnStart.

**Cómo aplicarlo: pantalla completa** `scrInicio.pa.yaml`. Se generó con `scripts/inicio_combo_admin.py` a partir de su autoguardado de las 13:02 (`20261027T180226Z`), así que conserva todos sus ajustes. Solo cambian 3 propiedades:
- `scrInicio.OnVisible`: la lista completa de encargados, sin las 6 líneas repetidas que quedaron al pegar (la versión publicada a las 12:59 tiene ese error).
- `cmbPersonaAdminInicio.ItemDisplayText` = `ThisItem.Etiqueta`. El combo moderno no admite funciones (`If`, `IsBlank`…) en esa propiedad, así que el texto "Nombre (secciones)" viene armado en la columna `Etiqueta` de `colPersonasAdmin`.
- `btnActualizarInicio_2.Visible` = `varEsINI` (paso 5).

En Studio:
1. Elimine la pantalla `scrInicio`.
2. Pegue todo `scrInicio.pa.yaml` en la vista de árbol y compruebe que el nombre quedó exactamente `scrInicio`.
3. Muévala al **primer lugar** de la lista de pantallas.
4. **App › Ejecutar OnStart**; luego vaya a otra pantalla y vuelva a `scrInicio`, para que se ejecute el `OnVisible`.
5. Revise el Comprobador: `scrInicio.OnVisible` ya no debe tener errores. Pruebe, guarde y **publique**.

Las fórmulas sueltas de `combo_admin_scrInicio\` son las mismas, por si prefiere cambiar solo las propiedades.

Elegir a un encargado sin proyectos deja la galería vacía.

### Paso 7. Editor: leyenda como objeto, Mover al tocar un símbolo y tamaño con flechas (27/10/2026, final de la tarde)

Se generó a partir de su versión autoguardada de las 13:24 (`20261027T182426Z`), así que conserva su último ajuste a la lista de símbolos (nombre en X 52, Y 2). Si cambió algo más en el editor después de esa hora, avíseme antes de pegar: pegar la pantalla reemplaza la suya.

1. Abra OPP-S en modo edición.
2. Elimine la pantalla **`scrEditorImagenFinal_2`**.
3. Abra `01_App_pantallas\scrEditorImagenFinal_2.pa.yaml`, copie **todo** el contenido y péguelo en la vista de árbol.
4. Compruebe que el nombre quedó **exactamente** `scrEditorImagenFinal_2`, sin sufijos como "_1". Mientras falta la pantalla, los botones de `scrInicio` y `scrEditorPdf` que navegan a ella muestran error; desaparece al pegarla. Si alguno sigue con error, selecciónelo y pulse Enter.
5. Revise el **Comprobador de la app** (Errores).
6. Pruebe con F5 (sección 4, "Editor: leyenda, Mover y tamaño"). Los círculos usan un temporizador, y en Studio los temporizadores solo corren en Vista previa.
7. **Guardar** y **Publicar**.

Para volver atrás: pegue `01_App_pantallas\ya_aplicadas_27-10_no_volver_a_pegar\scrEditorImagenFinal_2.pa.yaml` (el editor de las 12:10) o restaure la versión anterior en Detalles → Versiones.

---

## 4. Pruebas sugeridas

**Inicio (`scrInicio`)**
- Como **OPPS**:
  - **no** se ve "Crear nuevo proyecto" (desde el paso 5 es solo para INI);
  - no se ve el combo de Admin;
  - se ven los mismos proyectos de siempre, ordenados por vencimiento (activos primero).
- Como **INI**: se ve "Crear nuevo proyecto" y abre la pantalla de creación; la lista no cambia.
- Como **Admin** sin fila INI: no se ve "Crear nuevo proyecto".
- Como **Admin**, con una fila de prueba:
  - aparece el combo con "(Mis proyectos)" seleccionado;
  - al elegir una persona, la galería y el encabezado ("Vista Admin: …") muestran sus plantas;
  - "(Todas las personas)" muestra todas;
  - los filtros de estado y año siguen funcionando.
- Contadores: "próximas a vencer" son las que vencen en 0 a 7 días; "vencidas" son las que tienen la fecha pasada.

**Crear (`srcCrear`)**
- El selector muestra hoy + 21 y la etiqueta dice "21 días".
- Fechas a menos de 5 días o a más de 21: mensaje de error y **no** se crea el proyecto.
- Crear con hoy + 10: en SharePoint debe quedar `Dias_Faltantes = 10`, y en el correo [ESI] la fecha dd/MM/yyyy.
- El combo de encargado INI ahora encuentra personas al escribir.

**Editor: leyenda, Mover y tamaño (paso 7)**
- Coloque un símbolo: aparece la leyenda abajo a la derecha. Coloque otro de otro tipo: la leyenda crece una fila hacia arriba, sin salir de la imagen.
- Con la herramienta del símbolo, toque la leyenda: se activa Mover. Arrastre los círculos cian: la leyenda se mueve; al soltar, queda en su lugar.
- Toque **⤡** (abajo a la derecha de la imagen): los círculos se ponen naranjas. El de abajo cambia el ancho y el de la derecha el alto; el texto se ajusta a la caja. Con Mover, tocar un punto pone ahí la esquina inferior derecha. Toque ⤡ otra vez: vuelven a mover.
- Pruebe "⤡ Tamaño" y "✥ Mover" de la sección Leyenda, las esquinas (Sup. izq.…) y los tamaños (Peq., Med., Gr.) con la leyenda ya en la imagen.
- "Deshacer" devuelve la leyenda a como estaba, paso a paso; deshacer el primer símbolo también la quita.
- Recorte la imagen: la leyenda queda dentro del recorte. "Deshacer" la devuelve a donde estaba.
- Con la herramienta Rectángulo (o cualquier símbolo), toque un símbolo ya colocado: se activa Mover y el toque siguiente lo lleva. Con un símbolo elegido, toque la celda de al lado de otro símbolo: se pone un símbolo nuevo.
- Elija un símbolo y use ▼ ▲ (de 5 en 5 px) y el cuadro (escriba 80 y presione Enter): cambia de tamaño; "Deshacer" lo devuelve.
- "Guardar edición": la imagen guardada lleva la leyenda tal como se ve.
- ⤡ con un rectángulo, una línea o una flecha: el extremo sigue al círculo.

**Editor (`scrEditorImagenFinal_2`)**
- Botones +, − y 100 %, y la herramienta "Zoom (ver)" (tocar dos esquinas). Las flechas desplazan la vista.
- Con zoom:
  - dibujar formas, símbolos y lápiz;
  - volver a 100 %: todo debe quedar en su sitio.
- "Guardar edición" con zoom activo: la imagen guardada es la completa, sin zoom.
- "Recortar" sigue funcionando igual y deja la vista al 100 %.
- Símbolos: "Cámara fija", "Cámara PTZ" y "Lector biométrico" (rosado con B), sobre la imagen y en la leyenda.
- Lápiz:
  1. Dibuje con el lápiz sin pulsar "Fijar trazos".
  2. Elija un símbolo y use el zoom.
  3. Vuelva a 100 %: el trazo debe seguir en su sitio, porque se fija al elegir el símbolo.

**Editor: mover con el mouse (27/10)**, con F5. En Studio los temporizadores solo corren en Vista previa.
- El encabezado dice "Editor de Imágenes - OPP-S" y ya no existe el botón "Mover símbolos con el mouse ▸".
- **Al agregar:** elija "Cámara fija" y toque la imagen.
  - Aparecen el marco cian alrededor de la cámara y los dos círculos cian (abajo y a la derecha).
  - Arrastre el círculo de abajo: una vista previa de la cámara lo sigue. Al soltar, en menos de un segundo la cámara queda en su nuevo lugar.
  - Toque otra celda: se agrega otra cámara, porque la herramienta no cambió.
- **Desde la lista:** toque un objeto en "2. Ajuste fino".
  - Se selecciona "Mover" en "1. Herramientas" y aparecen los círculos en ese objeto.
  - Toque un lugar de la imagen: el objeto va allí.
  - Toque otra vez un lugar vacío: se quita la selección y no se mueve nada.
  - Pruébelo con un rectángulo, una línea, una flecha, un texto y un número, además de los símbolos.
- **Herramienta "Mover":**
  - un toque sobre un objeto lo elige; el toque siguiente en otro lugar lo lleva allí;
  - un rectángulo se elige tocando cerca de su borde;
  - un símbolo dentro de un rectángulo se elige tocándolo;
  - para meter un símbolo dentro de un rectángulo: elija el símbolo y toque dentro del rectángulo.
- **Bordes:** arrastre un rectángulo grande hacia el borde izquierdo de la imagen. Se detiene en el borde y no sale de la imagen.
- **Arriba y abajo:** arrastre el círculo de la derecha hacia arriba; el objeto debe subir. Si bajara, avíseme: es un detalle del control deslizante vertical que se corrige cambiando un signo.
- **Con zoom (+ o "Zoom (ver)"):** los círculos siguen al objeto y lo mueven con más precisión. Al tocar en la lista un objeto que quedó fuera de la vista, la vista se centra en él.
- **Deshacer**, después de cada uno de estos pasos:
  - mover un objeto → vuelve a su lugar;
  - cambiar su color o su tamaño → vuelve a como estaba;
  - agregar un número → se quita y el siguiente número vuelve a ser el mismo;
  - recortar → vuelve el encuadre anterior;
  - marcar el primer punto de un rectángulo → se cancela ese punto y no se borra nada más;
  - dibujar con el lápiz, pulsar "Fijar trazos" y pasar a otra herramienta → Deshacer quita ese trazo con una sola pulsación;
  - con el lápiz activo, sigue descartando lo último dibujado sin fijar.
- **Guardar edición** inmediatamente después de soltar un círculo: el botón espera menos de un segundo y la imagen guardada incluye el objeto en su nuevo lugar.
- **Cuadrícula:** con "Ver cuadrícula" activado, guarde una edición. La imagen guardada no debe llevar la cuadrícula.
- **Lo de siempre:** zoom (+, −, 100 %, flechas), "Recortar", lápiz con "Fijar trazos", leyenda, "Guardar edición" y "Enviar a OPPSpdf".

**Flujo diario:** después de publicarlo, revise el historial de la primera ejecución (6:00 a. m.). Ya se probó en un flujo temporal sin escribir en SharePoint, enviando los correos solo al buzón de prueba y simulando distintos días. Resultados esperados:
- 1 día después: "Faltan 2 días" para el proyecto 144.
- 7 días después: recordatorio semanal para los proyectos 147 y 148.
- 8 días después: "con atraso" para el 144.
- 46 días después: "Falta una semana" para el 147.
- Proyecto ficticio creado ayer con 7 días: "Faltan 6 días".

Las vistas previas están en `04_Pruebas_correos`.

---

## 5. Problemas en producción encontrados y corregidos

Detalle en `03_Analisis\02_Revision_flujos_y_app.md`.
- `OPPScreateFolderProy` terminaba con error en el 100 % de las ejecuciones. Buscaba la carpeta con otra hora en 3 acciones finales redundantes, que se eliminaron.
- `OPPSguardadofinal` falló el 26/10 con el proyecto 145: quedó "Completado" sin consolidado ni correo porque un comentario vacío llegó como `null`.
- 2 correos llevaban a la app antigua "OPPS".
- La tabla de responsables de un correo estaba dañada.
- `OPPSfinalizarRevisión` escribía un estado que no existe como opción.
- `OPPScreateSupEncargados` habría quitado el rol Admin.
- Los contadores "próximas a vencer" y "vencidas" de Inicio siempre daban 0, y la galería ordenaba los días faltantes como texto ("9" después de "52").
- El combo de encargado INI de `srcCrear` no encontraba a nadie al escribir.

---

## 6. Advertencias y decisiones a tener en cuenta

1. **Solo INI crea proyectos** (27/10, tarde; el 26/10 se había pedido solo OPPS). OPPS y quien solo es Admin dejan de ver "Crear nuevo proyecto". Si más adelante OPPS también debe crear, ponga en `btnActualizarInicio_2.Visible`:
   ```
   varEsINI || varEsOPPS
   ```
2. **Proyectos existentes con más de 21 días** (4 de 5): el límite aplica solo a los nuevos. El flujo diario los atiende igual.
3. **Correos reales.** El flujo diario envía correos a los participantes desde la conexión de Office 365 de los flujos.
   - En la primera ejecución (28/10, 6:00 a. m.), el proyecto 144 ("Proyecto 1", vence el 29/10) recibirá **"Falta 1 día para el vencimiento"** con importancia alta.
   - Los demás proyectos activos (147 y 148) recibirán su recordatorio semanal el 02/11.
4. **Imágenes antiguas:** los SVG guardados antes conservan en su leyenda los nombres viejos de las cámaras. No hace falta migrarlos.
5. **Mover con el mouse:** Power Apps no entrega la posición del mouse sin componentes de código (PCF). Por eso se arrastran dos reglas (círculos cian), cada una en un eje, o se toca el destino con la herramienta "Mover".
   - Un movimiento en diagonal se hace con los dos círculos, o con un toque en "Mover".
   - Los trazos del lápiz no son objetos de la lista y no se pueden mover.
   - El lienzo se achicó 52 px para dejar lugar a los círculos, con una separación que evita tocarlos sin querer.
   - Deshacer no incluye los cambios de zoom (solo cambian la vista; use "100 %") ni "Borrar todo".
   - **Cambiar el tamaño (⤡)** usa los mismos dos círculos: no hay una esquina para arrastrar en diagonal, por la misma razón. El ancho y el alto se cambian por separado, o se toca dónde va la esquina con la herramienta Mover.
   - La leyenda tiene un tamaño mínimo (40 x 24 px de la imagen). Si se achica mucho, la letra también se achica para caber.
   - Con una herramienta de dibujo, tocar un símbolo ya no pone otro encima: activa Mover. Para poner un símbolo pegado a otro, toque la celda de al lado.
6. **Límite de 500 filas (delegación):** la galería de inicio y las búsquedas en OPPSrepositorio se evalúan en el dispositivo, igual que antes. Ver el análisis de SharePoint, §5.
