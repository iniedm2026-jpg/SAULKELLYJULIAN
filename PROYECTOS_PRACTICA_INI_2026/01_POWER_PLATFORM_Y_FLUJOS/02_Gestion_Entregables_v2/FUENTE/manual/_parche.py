p = "manual_ent.py"
s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)

rep('RECORTE = {"e_13_inicio_observaciones": 470,', 'RECORTE = {"n_inicio_participo": 860, "n_filtro_estado": 660, "n_buscar": 800, "n_buscar_versiones": 640, "e_13_inicio_observaciones": 470,')
rep("""<td>Ve todos los "
  "entregables (vista <i>Todos</i>) y puede comentar""", """<td>Puede comentar""")
rep("""A(figura("e_13_inicio_observaciones", "Vista general del ingeniero responsable con un entregable devuelto con observaciones.",
         [(28, 131), (1290, 131), (1520, 131), (1650, 131), (1846, 131), (20, 197), (21, 260), (616, 260), (1752, 260),
          (47, 335), (683, 328), (1259, 328), (1607, 334), (1607, 394), (1607, 432)]))""",
"""A(figura("n_inicio_participo", "Vista general del ingeniero responsable (vista <i>En los que participo</i>).",
         [(31, 145), (1381, 145), (1524, 145), (1623, 145), (1838, 145), (22, 218), (23, 287), (596, 287), (1735, 287),
          (51, 370), (684, 362), (1258, 362), (1605, 367), (1605, 434), (1605, 476)]))""")
rep("""    ("Saludo", "Su nombre y cuántos entregables tiene pendientes (en los que le toca actuar)."),
    ("Comentarios nuevos (n)", "Aparece solo si alguien le dejó comentarios en la aplicación que aún no ha leído (apartado 2.3)."),
    ("Actualizar", "Vuelve a leer los datos de SharePoint. Úselo si otra persona acaba de hacer un cambio."),""",
"""    ("Saludo", "Su nombre y cuántos entregables tiene pendientes (en los que le toca actuar). Si alguien le dejó comentarios "
     "que aún no ha leído, a la derecha aparece el botón <i>Comentarios nuevos (n)</i> (apartado 2.3)."),
    ("Actualizar", "Vuelve a leer los datos de SharePoint. Úselo si otra persona acaba de hacer un cambio."),
    ("Búsqueda", "Abre la pantalla de búsqueda de todos los entregables (apartado 2.2)."),""")
rep("""    ("Búsqueda", "Filtra por nombre, código, descripción, proyecto o persona."),""",
    """    ("Buscar", "Filtra por nombre, código, descripción, proyecto o persona."),""")
rep("""  "<tr><td><b>Completados</b></td><td>Los entregables completados en los que participó.</td></tr>"
  "<tr><td><b>Todos</b></td><td>Solo para administradores: todos los entregables registrados.</td></tr></table>")""",
"""  "<tr><td><b>Completados</b></td><td>Los entregables completados en los que participó.</td></tr></table>")
A("<p>Las vistas muestran solo los entregables en los que usted participa. Para consultar los de todas las personas use "
  f"{boton('Búsqueda')} (apartado 2.2).</p>")""")
rep("""A("<div class='dos'>" + figura("e_19_inicio_completados", "Vista <i>Completados</i>.") +
  figura("e_22_filtro_estado", "Filtro por estado.") + "</div>")""",
"""A(figura("n_filtro_estado", "Filtro por estado en la vista <i>En los que participo</i>.", ancho=80))""")
rep("""A(h(2, "inicio-admin", "2.2 Vista Todos (administradores)"))
A(figura("e_20_inicio_todos_admin", "Vista <i>Todos</i>: un administrador ve los entregables de todas las personas.", ancho=92))""",
"""A(h(2, "inicio-buscar", "2.2 Búsqueda de entregables"))
A("<p>Se abre con el botón " + boton('Búsqueda') + " de la vista general. Muestra <b>todos</b> los entregables registrados, de "
  "todas las personas, del más reciente al más antiguo. Es solo de consulta: desde aquí se abren los archivos y la carpeta "
  "de cada entregable en SharePoint; para actuar sobre un entregable use la vista general.</p>")
A(figura("n_buscar", "Búsqueda de entregables.",
         [(1623, 145), (1838, 145), (23, 219), (411, 219), (1575, 219), (1271, 327), (1271, 373)]))
A(leyenda([
    ("Vista General", "Vuelve a la pantalla de inicio."),
    ("Información", "Abre este manual en el apartado de la vista general."),
    ("Buscar", "Filtra por nombre, código, descripción, proyecto, responsable, supervisor o editores."),
    ("Categoría, Estado y Sección", "Filtros adicionales. Se pueden combinar."),
    ("Limpiar filtros", "Quita la búsqueda y los filtros."),
    ("Versiones", "Lista las versiones del entregable, de la más nueva a la más antigua; la vigente se marca <i>(vigente)</i>. "
     "Al elegir una se abre su archivo."),
    ("Ver en SharePoint (biblioteca)", "Abre la carpeta del entregable en la biblioteca de SharePoint, con todas sus versiones."),
]))
A(figura("n_buscar_versiones", "Lista de versiones de un entregable: al elegir una se abre su archivo.", ancho=85))""")
rep("<div class='version'>Versión 1.0</div>", "<div class='version'>Versión 1.1</div>")
rep("Noviembre de 2026</div>", "Diciembre de 2026</div>")
open(p, "w", encoding="utf-8").write(s)
print("ok")
