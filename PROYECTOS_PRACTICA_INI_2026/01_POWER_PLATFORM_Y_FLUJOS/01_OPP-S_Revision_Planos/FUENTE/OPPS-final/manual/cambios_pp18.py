# -*- coding: utf-8 -*-
"""PP-18 (01/12/2026): B9 — símbolos oficiales desde AutoCAD (.dxf). Lee manual_antes_pp18.py y escribe manual.py."""
BASE = "D:/ClaudeTemp/OPPS-final/manual"
s = open(f"{BASE}/manual_antes_pp18.py", encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)


rep('''A(h(2, "opps-simbolos-oficial", "Crear un símbolo oficial (SVG)"))''',
    '''A(h(2, "opps-simbolos-oficial", "Crear un símbolo oficial (desde AutoCAD o SVG)"))''')
rep('''    "En <b>Archivo .svg</b> pulse <i>Elegir el archivo .svg</i> y busque el archivo. A la derecha se ve el archivo tal como viene y su código "
    "aparece en el cuadro de abajo. También puede pegar el código SVG en ese cuadro (ábralo con el Bloc de notas, copie todo y péguelo).",''',
    '''    "En <b>Archivo .dxf o .svg</b> pulse <i>Elegir el archivo .dxf o .svg</i> y busque el archivo: el <b>.dxf</b> exportado de AutoCAD "
    "(ver <i>Desde AutoCAD</i> más abajo) o un <b>.svg</b>. El código SVG aparece en el cuadro de abajo; con un .svg, a la derecha se ve "
    "además el archivo tal como viene. También puede pegar el código SVG en ese cuadro (ábralo con el Bloc de notas, copie todo y péguelo).",''')
rep('''A("<p><b>Cómo debe ser el archivo .svg.</b>''', '''A(h(2, "opps-simbolos-autocad", "Desde AutoCAD (.dxf)"))
A("<p>Los símbolos dibujados en AutoCAD se cargan directamente, sin programas adicionales. En AutoCAD se guarda solo el símbolo como "
  "<b>DXF</b> y OP-PS lo convierte en el dibujo del símbolo.</p>")
A(pasos([
    "En AutoCAD dibuje o abra el símbolo y use <b>Guardar como</b> (<i>Save As</i>). En <i>Tipo de archivo</i> (<i>Files of type</i>) elija "
    "<b>AutoCAD 2018 DXF (*.dxf)</b>.",
    "En ese mismo cuadro abra <b>Herramientas › Opciones</b> (<i>Tools › Options…</i>), pestaña <b>Opciones DXF</b> (<i>DXF Options</i>): deje "
    "<b>ASCII</b> y marque <b>Seleccionar objetos</b> (<i>Select objects</i>). Pulse Aceptar.",
    "Escriba el nombre (por ejemplo, <i>Luz estroboscopica.dxf</i>) y pulse <i>Guardar</i>. AutoCAD pide seleccionar objetos: seleccione "
    "solo el símbolo (sin rótulos, cotas ni marcos) y pulse Enter.",
    f"En OP-PS, en <i>Símbolos del editor</i>, pulse {boton('Nuevo símbolo oficial (SVG)')} (o <i>Agregar símbolo oficial a este grupo</i>), "
    "escriba el nombre y elija el grupo.",
    "En <b>Archivo .dxf o .svg</b> elija el <b>.dxf</b>. Aparece <i>Convirtiendo el dibujo de AutoCAD…</i>; en unos segundos (hasta un minuto) "
    "el código se llena solo y se muestra la vista previa.",
    f"Revise la vista previa, complete <i>¿Gira?</i> y el orden, y pulse {boton('Crear símbolo oficial')}. El símbolo aparece en la carpeta "
    "de su grupo la próxima vez que se abre el editor.",
]))
A("<p><b>Paso a paso en AutoCAD</b> (la interfaz de las capturas está en inglés; entre paréntesis, el nombre en inglés):</p>")
A(figura("cad_01_simbolo", "1. El símbolo dibujado en AutoCAD, en negro (ejemplo: luz estroboscópica, un cuadrado con un rayo con sombreado sólido).", ancho=72))
A("<div class='dos'>" + figura("cad_02a_tipo_dxf", "2. <b>Guardar como</b> (<i>Save As</i>): en <i>Tipo de archivo</i> (<i>Files of type</i>) elija <b>AutoCAD 2018 DXF (*.dxf)</b>.") +
  figura("cad_02_guardar_como", "Elija la carpeta y escriba el nombre del archivo.", [(208, 453), (208, 485)]) + "</div>")
A("<div class='dos'>" + figura("cad_02b_menu_tools", "3. <b>Herramientas › Opciones</b> (<i>Tools › Options…</i>).", [(612, 145)]) +
  figura("cad_03_opciones_dxf", "Pestaña <b>Opciones DXF</b> (<i>DXF Options</i>): <b>ASCII</b> y <b>Seleccionar objetos</b> (<i>Select objects</i>). Aceptar.",
         [(49, 105), (175, 111)]) + "</div>")
A(figura("cad_04b_linea", "4. Pulse <b>Guardar</b> (<i>Save</i>): AutoCAD pide <b>Seleccionar objetos</b> (<i>Select objects</i>) en la línea de comandos.",
         [(116, 341)], ancho=80))
A("<div class='dos'>" + figura("cad_05a_ventana", "5. Encierre el símbolo con una ventana de selección (dos clics, de izquierda a derecha).") +
  figura("cad_05_seleccionado", "El símbolo queda seleccionado (<i>3 found</i>). Pulse <b>Enter</b>: el DXF se guarda.", [(340, 877)]) + "</div>")
A("<p><b>En OP-PS</b> (pasos 4 a 6 de la lista anterior):</p>")
A(figura("dxf_02_resultado_arriba", "Símbolo oficial nuevo con el .dxf de AutoCAD: el código SVG se generó solo.",
         [(617, 333), (808, 417), (622, 496), (612, 652)]))
A(leyenda([
    ("Nombre (leyenda)", "Texto del panel del editor y de la leyenda."),
    ("Grupo", "Carpeta del editor donde aparecerá."),
    ("Archivo .dxf o .svg", "El archivo exportado de AutoCAD. La X lo quita para elegir otro."),
    ("Código SVG", "Lo llena OP-PS al convertir el .dxf; no hace falta tocarlo."),
]))
A(figura("dxf_03_vista_previa", "Vista previa del símbolo convertido desde AutoCAD, listo para crear.",
         [(612, 532), (865, 631), (617, 731), (612, 790)], ancho=90))
A(leyenda([
    ("Panel del editor", "Cómo se verá su fila en el panel de símbolos."),
    ("Sobre un plano", "El símbolo de 2 a 64 px sobre líneas de un plano."),
    ("Mensaje", "Confirma la conversión (o explica qué corregir) e indica lo que no se incluyó del dibujo."),
    ("Crear símbolo oficial", "Guarda el símbolo en la lista."),
]))
A("<table class='tabla' style='break-inside:avoid'><tr><th>Del dibujo de AutoCAD</th><th>Cómo queda en el símbolo</th></tr>"
  "<tr><td>Líneas, polilíneas (también con arcos), círculos, arcos, elipses y splines</td><td>Trazos negros con el grosor del editor. "
  "Las figuras cerradas (también las formadas por líneas que se tocan) quedan con el interior blanco, como los símbolos estándar.</td></tr>"
  "<tr><td>Sombreados sólidos y sólidos 2D</td><td>Relleno negro.</td></tr>"
  "<tr><td>Textos y textos de líneas múltiples</td><td>Letras negras (Arial, negrita), con su altura, giro y alineación.</td></tr>"
  "<tr><td>Bloques</td><td>Se dibujan con su posición, escala, giro y simetría, aunque estén anidados; también sus atributos visibles.</td></tr>"
  "<tr><td>Cotas, directrices, puntos, coberturas, sombreados de trama y objetos en capas apagadas o inmovilizadas</td><td>No se incluyen; "
  "el mensaje verde indica qué se dejó fuera.</td></tr></table>")
A(nota("Si aparece un mensaje en rojo: un DXF <i>binario</i> o de versión antigua (R12) se vuelve a guardar como <b>AutoCAD 2018 DXF</b> (ASCII); "
       "un dibujo <i>demasiado complejo</i> se simplifica en AutoCAD (menos curvas o textos, sin tramas); y un archivo de más de 4 MB indica que "
       "no se usó <i>Seleccionar objetos</i>.", "imp"))
A("<p><b>Cómo debe ser el archivo .svg.</b>''')
open(f"{BASE}/manual.py", "w", encoding="utf-8").write(s)
print("manual.py actualizado")
