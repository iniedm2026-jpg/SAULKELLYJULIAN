# -*- coding: utf-8 -*-
"""PP-18 (01/12/2026): «Símbolos del editor» acepta el .dxf exportado de AutoCAD además del .svg.
El DXF lo convierte el flujo OPPSdxfASvg (Office Script DxfASvg) y el SVG que devuelve sigue el camino de siempre
(cuadro del código → convertidor → vista previa → Crear). Solo cambia scrSimbolos; el editor no se toca.
Base: la publicada 20261201T122528Z.  Uso: py -I generar_simbolos.py"""
import os
import re

BASE = "D:/ClaudeTemp/OPPS-final/app_actual/20261201T122528Z/Src/scrSimbolos.pa.yaml"
SALIDA = "D:/FLUJOS OPPS/OPP-S entrega final/01_App_pantallas/PP-18_01-12/scrSimbolos.pa.yaml"
s = open(BASE, encoding="utf-8").read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120])
    s = s.replace(a, b)


# 1) OnVisible: variables nuevas.
rep("""        Set(gblOfiLeerArch, false);
""", """        Set(gblOfiLeerArch, false);
        Set(gblOfiDxfConv, false);
        Set(gblOfiDxfNota, "");
""")

# 2) Textos del formulario del símbolo oficial.
rep("""                            Properties:
                              Color: =RGBA(50, 49, 48, 1)
                              Font: =Font.'Segoe UI'
                              Height: =66
                              Size: =10
                              Text: |-
                                ="Cargue el archivo .svg del símbolo (o pegue su código). Se ajusta solo, igual que los símbolos estándar: queda en blanco y negro, con el grosor y el halo blanco del editor, y se ve desde 2 px. Para que se convierta bien, el dibujo debe estar en negro sobre blanco, sin imágenes incrustadas, y exportado como «SVG simple» (Inkscape) o con «atributos de presentación» (Illustrator)."
""", """                            Properties:
                              Color: =RGBA(50, 49, 48, 1)
                              Font: =Font.'Segoe UI'
                              Height: =84
                              Size: =10
                              Text: |-
                                ="Cargue el archivo .dxf exportado de AutoCAD (Guardar como › «AutoCAD 2018 DXF», con «Seleccionar objetos» marcado en Herramientas › Opciones › Opciones DXF, y elija solo el símbolo) o el archivo .svg del símbolo (o pegue su código). Se ajusta solo, igual que los símbolos estándar: queda en blanco y negro, con el grosor y el halo blanco del editor, y se ve desde 2 px. Un .svg debe estar en negro sobre blanco, sin imágenes incrustadas, y exportado como «SVG simple» (Inkscape) o con «atributos de presentación» (Illustrator)."
""")
rep('''                              Text: ="Dibujo del símbolo (archivo .svg)"''',
    '''                              Text: ="Dibujo del símbolo (archivo .dxf de AutoCAD o .svg)"''')
rep('''                                                Text: =" Archivo .svg"''', '''                                                Text: =" Archivo .dxf o .svg"''')
rep('''                                                AddAttachmentText: ="Elegir el archivo .svg"''',
    '''                                                AddAttachmentText: ="Elegir el archivo .dxf o .svg"''')
rep('''                                                OnRemoveFile: =Set(gblOfiLeerArch, false)''',
    '''                                                OnRemoveFile: |-
                                                  =Set(gblOfiLeerArch, false);
                                                  Set(gblOfiDxfNota, "")''')
# La miniatura solo tiene sentido con un .svg.
rep('''                                    Visible: =!IsEmpty(DataCardValueOfiArch.Attachments)
                                    Width: =90''', '''                                    Visible: =!IsEmpty(DataCardValueOfiArch.Attachments) && EndsWith(Lower(Last(DataCardValueOfiArch.Attachments).Name), ".svg")
                                    Width: =90''')

# 3) Lectura del archivo: rama nueva para el .dxf (flujo OPPSdxfASvg).
rep("""              =Set(gblOfiLeerArch, false);
              If(
                  IsEmpty(DataCardValueOfiArch.Attachments),
                  false,
                  !EndsWith(Lower(Last(DataCardValueOfiArch.Attachments).Name), ".svg"),
                  Set(gblOfiMsgError, true);
                  Set(gblOfiMsg, "El archivo debe ser .svg."),
""", """              =Set(gblOfiLeerArch, false);
              Set(gblOfiDxfNota, "");
              If(
                  IsEmpty(DataCardValueOfiArch.Attachments),
                  false,
                  // .dxf de AutoCAD: lo convierte a SVG el flujo OPPSdxfASvg (Office Script DxfASvg); el SVG sigue el camino de siempre.
                  EndsWith(Lower(Last(DataCardValueOfiArch.Attachments).Name), ".dxf"),
                  Set(gblOfiMsgError, false);
                  Set(gblOfiMsg, "Convirtiendo el dibujo de AutoCAD… puede tardar hasta un minuto.");
                  Set(gblOfiDxfConv, true);
                  Set(
                      gblOfiDxfRes,
                      IfError(
                          OPPSdxfASvg.Run(
                              {
                                  name: Last(DataCardValueOfiArch.Attachments).Name,
                                  contentBytes: Last(DataCardValueOfiArch.Attachments).Value
                              }
                          ),
                          {
                              ok: "no",
                              svg: "",
                              mensaje: "No se pudo convertir el archivo en este momento. Inténtelo de nuevo en unos minutos.",
                              omitidas: ""
                          }
                      )
                  );
                  Set(gblOfiDxfConv, false);
                  If(
                      gblOfiDxfRes.ok = "si" && !IsBlank(gblOfiDxfRes.svg),
                      Set(gblOfiDxfNota, If(IsBlank(gblOfiDxfRes.omitidas), "", "Del dibujo de AutoCAD no se incluyó: " & gblOfiDxfRes.omitidas & "."));
                      Set(gblOfiSvgTexto, gblOfiDxfRes.svg);
                      Reset(txtOfiSvg);
                      Select(btnOfiConvertir),
                      Set(gblOfiMsgError, true);
                      Set(gblOfiMsg, gblOfiDxfRes.mensaje)
                  ),
                  !EndsWith(Lower(Last(DataCardValueOfiArch.Attachments).Name), ".svg"),
                  Set(gblOfiMsgError, true);
                  Set(gblOfiMsg, "El archivo debe ser .dxf (AutoCAD) o .svg."),
""")

# 4) Mensaje: agrega lo que no se incluyó del DXF (cotas, coberturas…) cuando la conversión salió bien.
rep('''                              Text: =gblOfiMsg
                              Visible: =!IsBlank(gblOfiMsg)''', '''                              Text: =gblOfiMsg & If(!gblOfiMsgError && !IsBlank(gblOfiDxfNota), " " & gblOfiDxfNota, "")
                              Visible: =!IsBlank(gblOfiMsg)''')

# 5) Mientras convierte, no se puede guardar.
rep('''                                    DisplayMode: =If(gblOfiGuardando, DisplayMode.Disabled, DisplayMode.Edit)''',
    '''                                    DisplayMode: =If(gblOfiGuardando || gblOfiDxfConv, DisplayMode.Disabled, DisplayMode.Edit)''')

# 6) Al limpiar el código del símbolo (nuevo, editar, descartar…) también se limpia la nota del DXF.
n = s.count('Set(gblOfiSvgTexto, "");')
s = s.replace('Set(gblOfiSvgTexto, "");', 'Set(gblOfiSvgTexto, ""); Set(gblOfiDxfNota, "");')
print("limpiezas del código del símbolo:", n)

# Comprobaciones: todo contenedor, galería, formulario y tarjeta con Variant (PA1011).
for m in re.finditer(r"\n( +)- (\w+):\n +Control: (GroupContainer|Gallery|Form|TypedDataCard)@[^\n]*\n(?! +Variant:)", s):
    raise SystemExit(f"Falta Variant en {m.group(2)}")
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
open(SALIDA, "w", encoding="utf-8", newline="\n").write(s)  # LF, como las pantallas que se pegaron bien (con CRLF el pegado falla)
print("listo:", SALIDA, len(s.encode("utf-8")), "bytes")
