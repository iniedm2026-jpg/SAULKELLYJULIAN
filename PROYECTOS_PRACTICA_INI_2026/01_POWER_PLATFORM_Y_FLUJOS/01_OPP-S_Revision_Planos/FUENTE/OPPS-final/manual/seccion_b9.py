# B9 Símbolos del editor
A(h(1, "opps-simbolos", "B9. Símbolos del editor (OPPS)", salto=True))
A(f"<p>En esta pantalla se crean y editan los símbolos que aparecen en la lista <b>Símbolos</b> del editor de imágenes (apartado B4). "
  f"La abren los usuarios de OPPS (y Admin) con {boton('Símbolos del editor')} en la barra de la pantalla de inicio. Los símbolos se guardan "
  "en la lista <i>OPPSsimbolos</i> del sitio OPPS.</p>")
A(figura("opps_30_simbolos_nuevo", "Pantalla <b>Símbolos del editor</b> con un símbolo nuevo en preparación (aún sin guardar).",
         [(22, 127), (172, 127), (1597, 127), (26, 193), (617, 289), (617, 332), (617, 469), (617, 525), (617, 579), (868, 579), (617, 622)]))
A(leyenda([
    ("Volver al inicio", "Regresa a la pantalla de inicio."),
    ("Resumen", "Cantidad de símbolos activos e inactivos."),
    ("Nuevo símbolo", "Deja el formulario listo para crear un símbolo."),
    ("Lista de símbolos", "Todos los símbolos, en el orden en que aparecen en el editor, con su estado. Haga clic en uno para editarlo."),
    ("Nombre (leyenda)", "Texto que aparece en la leyenda de la imagen (obligatorio)."),
    ("Forma", "Cuadrado, Círculo, Triángulo, Rombo, Pentágono, Hexágono, Estrella o Anillo. Las miniaturas ya muestran el color y la letra elegidos."),
    ("Color", "Elija un color de la paleta o escríbalo como #RRGGBB y presione Enter."),
    ("Letra (opcional)", "1 o 2 caracteres al centro del símbolo, en negro o en blanco."),
    ("Orden en la lista", "Posición del símbolo en la lista del editor."),
    ("Activo / Inactivo", "Un símbolo inactivo no aparece en el editor."),
    ("Vista previa", "Cómo se verá el símbolo con lo que está en el formulario (figura siguiente)."),
]))
A(h(2, "opps-simbolos-crear", "Crear un símbolo"))
A(pasos([
    f"Pulse {boton('Nuevo símbolo')} (al abrir la pantalla el formulario ya está listo para uno nuevo).",
    "Escriba el nombre, elija la forma y el color y, si lo desea, una letra.",
    "Revise la vista previa: el símbolo en grande, a tamaño real en el plano (de 48 a 2 px), uno de 4 px con zoom y su fila en la leyenda.",
    f"Pulse {boton('Crear símbolo')}. Un mensaje verde confirma que se guardó. El símbolo aparece en la lista <b>Símbolos</b> del editor "
    "la próxima vez que se abre el editor.",
]))
A(figura("opps_31_simbolos_vista_previa", "Vista previa y botones del formulario.",
         [(866, 530), (1016, 530), (1296, 530), (875, 717), (612, 790), (790, 790)]))
A(leyenda([
    ("Grande", "El símbolo ampliado, para revisar su forma."),
    ("Tamaño real en el plano", "El símbolo con 48, 32, 20, 12, 8, 4 y 2 px, como se verá sobre la imagen."),
    ("Uno de 4 px, con zoom", "Un símbolo de 4 px visto de cerca, como al acercar la imagen en el editor."),
    ("Leyenda", "Cómo se verá su fila en la leyenda de la imagen."),
    ("Crear símbolo / Guardar cambios", "Guarda el símbolo en la lista."),
    ("Descartar cambios", "Vuelve a lo que estaba guardado (o deja el formulario vacío si el símbolo es nuevo)."),
]))
A(nota("Los símbolos nuevos admiten los mismos tamaños que los de siempre: en el editor se agrandan o achican desde 2 px con ▼ ▲ o "
       "escribiendo el valor. Los de forma de triángulo, rombo, pentágono, hexágono o estrella también se pueden girar.", "tip"))
A(h(2, "opps-simbolos-editar", "Editar, activar o desactivar un símbolo"))
A(pasos([
    "Haga clic en el símbolo en la lista de la izquierda. El formulario muestra <b>Editar:</b> y el nombre del símbolo.",
    f"Cambie lo que necesite y pulse {boton('Guardar cambios')}.",
    f"Para quitarlo del editor sin borrarlo, elija {boton('Inactivo')} y guarde. Para volver a usarlo, elija {boton('Activo')} y guarde.",
]))
A(figura("opps_32_simbolos_editar", "Edición de un símbolo inactivo.", [(24, 705), (617, 195), (986, 579)], ancho=85))
A(h(2, "opps-simbolos-efecto", "Qué ocurre con lo que ya está colocado"))
A("<p>Cada símbolo colocado en una imagen guarda dentro del archivo su propio dibujo, color y nombre. Por eso los cambios de esta pantalla "
  "solo afectan a lo que se coloque <b>después</b>; lo ya colocado sigue como estaba.</p>")
A("<table class='tabla'><tr><th>Cambio</th><th>Lo que se coloque después</th><th>Lo ya colocado</th></tr>"
  "<tr><td>Crear un símbolo</td><td>Aparece en la lista del editor.</td><td>—</td></tr>"
  "<tr><td>Desactivar</td><td>Ya no aparece en la lista del editor.</td><td>Se sigue viendo igual en las revisiones guardadas y al volver "
  "a editarlas; se puede mover, cambiar de tamaño o borrar, pero no agregar más.</td></tr>"
  "<tr><td>Activar de nuevo</td><td>Vuelve a la lista y comparte la fila de la leyenda con los anteriores.</td><td>Sin cambios.</td></tr>"
  "<tr><td>Editar nombre, forma, color o letra</td><td>Se coloca con lo nuevo.</td><td>Conserva lo anterior. Si en una misma imagen quedan "
  "los dos, la leyenda muestra las dos filas; para dejar solo la nueva, borre los anteriores y coloque los nuevos.</td></tr>"
  "<tr><td>Cambiar solo el orden</td><td>Cambia la posición en la lista del editor.</td><td>Sin cambios.</td></tr></table>")
A(nota("El editor lee la lista al abrirse: quien ya tiene el editor abierto verá los cambios la próxima vez que lo abra. Las revisiones ya "
       "guardadas, las correcciones de rechazados (que se abren con lo que tenían) y los informes y PDF consolidados no cambian.", "imp"))
