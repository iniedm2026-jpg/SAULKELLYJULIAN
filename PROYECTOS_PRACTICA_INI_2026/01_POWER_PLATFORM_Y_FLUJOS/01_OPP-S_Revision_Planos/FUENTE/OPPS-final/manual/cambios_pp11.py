# -*- coding: utf-8 -*-
"""PP-10/PP-11 (24/11/2026): cambios del manual OPP-S sobre manual_antes_pp11.py.
  - Crear proyecto: ventana «1. Supervisor y especialista encargados» (especialista opcional).
  - Roles, flujo y Asignar especialista: el especialista puede elegirse al crear.
  - Inicio OPPS: botón «Símbolos del editor».
  - B9 nuevo: pantalla «Símbolos del editor» (crear, editar, activar/desactivar y qué pasa con lo ya colocado).
Uso: py -I cambios_pp11.py  (lee manual_antes_pp11.py y escribe manual.py)"""
BASE = "D:/ClaudeTemp/OPPS-final/manual"
s = open(f"{BASE}/manual_antes_pp11.py", encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)


# 1.2 Roles
rep("""<td>Recibe la planta, asigna al especialista "
  "que hará la revisión y da seguimiento al proyecto.</td>""",
    """<td>Recibe la planta, asigna al especialista "
  "que hará la revisión (si INI no lo eligió al crear el proyecto) y da seguimiento al proyecto.</td>""")
rep("""<td>Persona de OPPS asignada por el supervisor.</td>""",
    """<td>Persona de OPPS elegida por INI al crear el proyecto (opcional) o asignada después por el supervisor.</td>""")

# 1.3 Nota tras la tabla de estados
rep("""<td>Nadie (solo consulta)</td></tr></table>")
""", """<td>Nadie (solo consulta)</td></tr></table>")
A(nota(f"Si el encargado INI elige al especialista al crear el proyecto, el proyecto pasa directamente a {E_REV} y el supervisor "
       "no tiene que asignarlo."))
""")

# A2 Crear
rep("""El registro se hace en dos pasos: primero se "
  "elige al supervisor de OPPS y luego""", """El registro se hace en dos pasos: primero se "
  "elige al supervisor de OPPS (y, si ya se sabe, al especialista) y luego""")
rep("""A(h(2, "ini-crear-sup", "Paso 1. Supervisor encargado"))
A(pasos([
    "En la ventana <b>1. Supervisor encargado</b>, escriba en el buscador parte del usuario o del nombre del supervisor de OPPS "
    "(directorio de Office 365) y elíjalo de la lista.",
    "Verifique el correo mostrado en <i>Correo del colaborador elegido</i>. La sección queda en <b>OPPS</b>.",
    f"Pulse {boton('Crear encargado')}. Si la persona aún no está registrada como encargada, la aplicación la agrega; luego se muestra el formulario.",
]))
A("<div class='dos'>" + figura("ini_05_crear_supervisor", "Ventana para elegir al supervisor.") +
  figura("ini_06_crear_supervisor_elegido", "Supervisor elegido, listo para continuar.") + "</div>")""",
    """A(h(2, "ini-crear-sup", "Paso 1. Supervisor y especialista encargados"))
A(pasos([
    "En la ventana <b>1. Supervisor y especialista encargados</b>, escriba en el primer buscador parte del usuario o del nombre del "
    "supervisor de OPPS (directorio de Office 365) y elíjalo de la lista. La sección queda en <b>OPPS</b>.",
    "Si ya sabe quién hará la revisión, elija también al <b>Especialista de OPPS (opcional)</b> en el segundo buscador. Si lo deja vacío, "
    "el supervisor lo asignará después (apartado B2).",
    f"Verifique los correos que se muestran debajo y pulse {boton('Crear encargado')}. Si las personas aún no están registradas como "
    "encargadas, la aplicación las agrega; luego se muestra el formulario.",
]))
A("<div class='dos'>" + figura("ini_05b_crear_sup_esp", "Ventana para elegir al supervisor y, si se desea, al especialista.") +
  figura("ini_06b_crear_sup_esp_elegido", "Supervisor y especialista elegidos, listos para continuar.") + "</div>")""")
rep("""    ("Supervisor OPPS", "Se completa con el supervisor elegido en el paso 1; puede cambiarse."),""",
    """    ("Supervisor OPPS", "Se completa con el supervisor elegido en el paso 1; puede cambiarse. Si eligió especialista, a su lado aparece "
                        "<i>Especialista por parte de OPPS (opcional)</i>, que también puede cambiarse o quitarse con la X."),""")
rep("""    f"Pulse {boton('Crear planta')}. Mientras se guarda aparece el mensaje <i>Guardando su registro. El supervisor encargado será notificado.</i>",""",
    """    f"Pulse {boton('Crear planta')}. Mientras se guarda aparece el mensaje <i>Guardando su registro…</i>, que indica a quién se notificará.",""")
rep("""    f"El proyecto aparece en la pantalla de inicio con el estado {E_PEND} y el supervisor OPPS recibe un correo.",""",
    """    f"El proyecto aparece en la pantalla de inicio con el estado {E_PEND} y el supervisor OPPS recibe un correo. Si eligió especialista, "
    f"al terminar de subir los documentos el proyecto queda asignado: pasa a {E_REV} y el supervisor, el especialista y el encargado INI "
    "reciben el correo de asignación.",""")

# Portadilla de la parte B
rep("""Corrección de rechazados · Trazabilidad</p></div>")""", """Corrección de rechazados · Trazabilidad · Símbolos del editor</p></div>")""")

# B1: botón Símbolos del editor
rep("""A(f"<p>En todos los estados están disponibles {boton('Ver en SharePoint')} y {boton('Ver trazabilidad')} (apartado A4).</p>")""",
    """A(f"<p>En todos los estados están disponibles {boton('Ver en SharePoint')} y {boton('Ver trazabilidad')} (apartado A4). En la barra superior, "
  f"los usuarios de OPPS (y Admin) tienen además {boton('Símbolos del editor')}, que abre la pantalla para crear y editar los símbolos del "
  "editor de imágenes (apartado B9).</p>")
A(figura("opps_29_inicio_boton_simbolos", "Botón <b>Símbolos del editor</b> en la barra de la pantalla de inicio de OPPS.", [(234, 37)], ancho=60))""")

# B2: nota especialista elegido al crear
rep("""  figura("opps_04_asignar_elegido", "Especialista elegido.") + "</div>")
""", """  figura("opps_04_asignar_elegido", "Especialista elegido.") + "</div>")
A(nota(f"Si el encargado INI eligió al especialista al crear el proyecto, el proyecto ya llega {E_REV} con el especialista asignado "
       "y este paso no es necesario."))
""")

# B4: los símbolos salen de la pantalla Símbolos del editor
rep("""    ("Símbolos", "Lector de acceso (Prox.), Contacto magnético, Cámara fija, Cámara PTZ, Teclado de alarma, Sirena de Puerta de Emergencia, "
                 "Sensor de presencia y Lector biométrico. Elija uno y toque la imagen para colocarlo."),""",
    """    ("Símbolos", "Símbolos activos de la pantalla <i>Símbolos del editor</i> (apartado B9). Al inicio son: Lector de acceso (Prox.), Contacto "
                 "magnético, Cámara fija, Cámara PTZ, Teclado de alarma, Sirena de Puerta de Emergencia, Sensor de presencia y Lector biométrico. "
                 "Elija uno y toque la imagen para colocarlo."),""")

# B9 nuevo, al final de la parte B (antes del índice)
B9 = open(f"{BASE}/seccion_b9.py", encoding="utf-8").read()
rep("""# ====================================================================================================
indice = """, B9 + """
# ====================================================================================================
indice = """)

open(f"{BASE}/manual.py", "w", encoding="utf-8").write(s)
print("manual.py actualizado")
