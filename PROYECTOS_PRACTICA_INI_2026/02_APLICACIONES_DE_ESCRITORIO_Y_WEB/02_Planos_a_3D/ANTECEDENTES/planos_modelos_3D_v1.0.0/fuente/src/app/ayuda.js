/* Texto de la ayuda (botón «Ayuda» o F1). */
export const AYUDA = [
  { titulo: 'Qué hace', html: `<p>Convierte planos 2D (PDF o imagen) en un modelo 3D y vincula cada pieza con su ubicación en el plano. Al hacer clic en una pieza del modelo 3D, el plano de la derecha se abre en su hoja, centrado y ampliado en su ubicación (contorno, globo con su línea guía, vista de detalle o fila de la lista de partes), sin ocultar el modelo. También acepta modelos 3D ya hechos (CAD) para vincular sus piezas al plano.</p>` },
  { titulo: 'Flujo de trabajo', html: `<ol>
<li><b>Añadir el plano</b> (botón «Plano» o arrastrándolo). Mejor un PDF vectorial exportado desde el CAD: se lee su texto (códigos, escala, rótulos).</li>
<li><b>Definir las vistas</b> con la herramienta <kbd>Q</kbd>: recuadra la planta, el alzado o el lateral e indica su tipo y su escala. Si el PDF trae el rótulo «ESCALA 1:N» se detecta solo. Sin rótulo, calibra con <kbd>K</kbd>: dos clics sobre una cota conocida y su valor.</li>
<li><b>Marcar el origen</b> de cada vista con <kbd>O</kbd>: el mismo punto físico (un eje, una esquina) en todas las vistas, para que encajen en 3D.</li>
<li><b>Trazar las piezas</b>: rectángulo <kbd>R</kbd>, polígono <kbd>P</kbd>, círculo <kbd>C</kbd> o contorno automático <kbd>W</kbd> (clic dentro de una zona cerrada del dibujo; detecta también los agujeros). Cada trazo se convierte en un sólido al momento. Para modelar una vista entera de una vez, pestaña «Planos» › botón de la varita junto a la vista: <b>Detectar piezas</b> crea una pieza por cada zona cerrada del dibujo (después se borran las que sobren).</li>
<li><b>Completar la ficha</b>: código del plano (p. ej. 24C), nombre, conjunto, profundidad y posición «Desde». Mide en otra vista con <kbd>M</kbd> y usa el resultado. Para ejes, pasadores y cilindros elige «Revolución».</li>
<li><b>Añadir ubicaciones</b>: con <kbd>U</kbd> recuadra el globo, la vista de detalle o la fila de la lista de partes; o pulsa «Buscar código» para encontrarlo en el texto del PDF.</li>
<li><b>Guardar</b> el proyecto (.p3d) y, si quieres compartirlo, «Exportar visor autónomo (HTML)»: un solo archivo que se abre con doble clic.</li></ol>` },
  { titulo: 'Modelos 3D ya hechos', html: `<p>«Modelo 3D» adjunta GLB/GLTF, OBJ (+MTL), STL, PLY, FBX, 3MF, DAE y, con la carpeta <i>complementos</i>, STEP, IGES y BREP (OpenCascade). Cada objeto del archivo es una pieza del árbol; si el nombre empieza por un código (p. ej. «24C base»), se usa como código. Ajusta unidades, posición y giro en la pestaña «Modelos». «Vincular por código» busca el código de cada pieza en los planos PDF; «Importar vínculos» lee un vinculos_plano.json (formato del simulador del pasamanos).</p>` },
  { titulo: 'Vista 3D', html: `<table>
<tr><td>Girar</td><td>arrastrar con el botón izquierdo</td></tr>
<tr><td>Acercar / alejar</td><td>rueda del ratón</td></tr>
<tr><td>Desplazar</td><td>arrastrar con el botón derecho</td></tr>
<tr><td>Elegir pieza</td><td>clic · doble clic: enfocarla</td></tr>
<tr><td>Orientación</td><td>clic en los ejes de la esquina inferior derecha</td></tr>
<tr><td>Rayos X <kbd>X</kbd></td><td>las demás piezas se vuelven transparentes</td></tr>
<tr><td>Planos en 3D</td><td>dibuja cada vista del plano en su posición, detrás del modelo</td></tr>
<tr><td>Explosión</td><td>separa las piezas desde el centro</td></tr></table>` },
  { titulo: 'Plano', html: `<table>
<tr><td>Desplazar</td><td>arrastrar (herramienta Mano), botón derecho o Espacio + arrastrar</td></tr>
<tr><td>Ampliar</td><td>rueda del ratón · + / −</td></tr>
<tr><td>Elegir pieza</td><td>clic en su contorno o ubicación (herramienta Mano; activa «ver todo» en la ficha del plano)</td></tr>
<tr><td>Seguir selección</td><td>el botón de la chincheta hace que el plano vaya a la pieza elegida</td></tr>
<tr><td>Polígono</td><td>Mayús: tramos horizontales o verticales · Retroceso: borra el último vértice · Intro o doble clic: cierra</td></tr>
<tr><td>Editar vértices <kbd>E</kbd></td><td>arrastra un vértice; arrastra un punto medio para añadir uno; Alt+clic borra</td></tr></table>` },
  { titulo: 'Atajos de teclado', html: `<table>
<tr><td><kbd>V</kbd> <kbd>R</kbd> <kbd>P</kbd> <kbd>C</kbd> <kbd>W</kbd> <kbd>E</kbd></td><td>Mano, rectángulo, polígono, círculo, contorno automático, editar vértices</td></tr>
<tr><td><kbd>U</kbd> <kbd>Q</kbd> <kbd>O</kbd> <kbd>K</kbd> <kbd>M</kbd></td><td>Ubicación, vista, origen, escala, medir</td></tr>
<tr><td><kbd>F</kbd> <kbd>I</kbd> <kbd>H</kbd> <kbd>Mayús</kbd>+<kbd>H</kbd> <kbd>X</kbd></td><td>Enfocar, aislar, ocultar, mostrar todo, rayos X</td></tr>
<tr><td><kbd>Ctrl</kbd>+<kbd>Z</kbd> / <kbd>Ctrl</kbd>+<kbd>Y</kbd></td><td>Deshacer / rehacer</td></tr>
<tr><td><kbd>Ctrl</kbd>+<kbd>S</kbd> / <kbd>Ctrl</kbd>+<kbd>O</kbd></td><td>Guardar / abrir proyecto</td></tr>
<tr><td><kbd>Supr</kbd> · <kbd>Esc</kbd></td><td>Eliminar la pieza · cancelar el trazo o la selección</td></tr></table>` },
  { titulo: 'Cómo se colocan las vistas en 3D', html: `<p>Unidades en milímetros, Y hacia arriba. Planta: la hoja queda en el suelo (derecha = X, abajo en la hoja = +Z) y la profundidad sube en Y. Alzado frontal: derecha = X, arriba = Y, profundidad hacia el observador (+Z). Lateral derecho: derecha = −Z, profundidad +X. Lateral izquierdo, alzado posterior y vista inferior, de forma análoga. El origen de cada vista es el punto (0, 0, 0) más su «posición del origen en 3D». Así, una pieza trazada en planta toma su espesor de la profundidad y su altura de «Desde»; una trazada en alzado, al revés.</p>` },
  { titulo: 'Limitaciones', html: `<ul>
<li>El modelado desde el plano produce sólidos por extrusión o revolución de cada contorno; no reconstruye automáticamente superficies complejas ni intersecciones entre vistas. Para piezas complejas conviene adjuntar el modelo CAD (STEP/GLB) y vincularlo al plano.</li>
<li>El contorno automático depende de que la pieza esté cerrada en el dibujo: cotas, ejes o rayados que la cruzan pueden cortarla; en ese caso usa el polígono o sube «Cierre».</li>
<li>DWG/DXF no se leen directamente: exporta el plano a PDF desde el CAD.</li>
<li>Los proyectos guardan una copia de los planos y modelos: un proyecto con modelos grandes ocupa lo mismo que ellos.</li></ul>` },
];
