# -*- coding: utf-8 -*-
"""scrbuscar: combo de versiones que abre el archivo y botón para ver la carpeta del entregable en ENTrepositorio.
Parte de la versión publicada 20261203T210639Z y aplica solo los cambios necesarios (cada reemplazo debe existir una vez)."""
import sys

BASE = ("D:/ClaudeTemp/Entregables/revision_2026-12-04/app/GestionEntregables/"
        "pantallas_publicada_20261203T210639Z/scrbuscar.pa.yaml")
SALIDA = "D:/ClaudeTemp/Entregables/borradores/scrbuscar.pa.yaml"

t = open(BASE, encoding="utf-8").read()
t = t[t.index("Screens:"):]  # sin el comentario de cabecera


def cambiar(viejo, nuevo):
    global t
    n = t.count(viejo)
    assert n == 1, (n, viejo[:80])
    t = t.replace(viejo, nuevo)


# 1) Al entrar y al actualizar también se refrescan las versiones.
cambiar("""        Refresh(ENTcomentarios);
        Set(
            varEsAdmin,""", """        Refresh(ENTcomentarios);
        Refresh(ENTversiones);
        Set(
            varEsAdmin,""")
cambiar("""                          =Refresh(ENTentregables);
                          Refresh(ENTcomentarios)
                        PressedColor: =RGBA(255, 255, 255, 1)""", """                          =Refresh(ENTentregables);
                          Refresh(ENTcomentarios);
                          Refresh(ENTversiones)
                        PressedColor: =RGBA(255, 255, 255, 1)""")

# 2) La galería conserva su búsqueda y filtros; se quita el Switch de varVistaEnt que sobró de la pantalla de inicio
#    (con "Mis pendientes" devolvía true; con otra vista devolvía un texto y vaciaba la búsqueda).
cambiar("""                                  GerenteSeccion.Value = cmbSeccionEnt_1.Selected.Value,

                                  Switch(
                                      varVistaEnt,
                                      "Completados",
                                      "En los que participo",
                                      "Por revisar o aprobar",
                                      "Mis pendientes",
                                      true
                                  )
                              ),""", """                                  GerenteSeccion.Value = cmbSeccionEnt_1.Selected.Value
                              ),""")

# 3) La etiqueta de motivo vuelve a mostrar el motivo (tenía una prueba con el JSON de ENTrepositorio).
cambiar("""                              Height: =150
                              OnSelect: =Select(Parent)
                              Size: =10
                              Text: |-
                                =JSON(
                                    ShowColumns(
                                        ENTrepositorio,
                                        ID,
                                        Name
                                    ),
                                    JSONFormat.IndentFour
                                )
                              Tooltip: =Coalesce(ThisItem.ComentarioEstado, "")
                              VerticalAlign: =VerticalAlign.Top
                              Width: =Parent.TemplateWidth * 0.30
                              X: =179""", """                              Height: =44
                              OnSelect: =Select(Parent)
                              Size: =10
                              Text: |-
                                ="Motivo: " & Coalesce(ThisItem.ComentarioEstado, "—")
                              Tooltip: =Coalesce(ThisItem.ComentarioEstado, "")
                              VerticalAlign: =VerticalAlign.Top
                              Width: =Parent.TemplateWidth * 0.30
                              X: =Parent.TemplateWidth * 0.35
                              Y: =72""")

# 4) "Le toca" baja al pie de la columna derecha, que ahora ocupan las versiones y el botón de SharePoint.
cambiar("""                              Width: =Parent.TemplateWidth * 0.15 - 14
                              X: =Parent.TemplateWidth * 0.85
                              Y: =40""", """                              Width: =Parent.TemplateWidth * 0.33 - 14
                              X: =Parent.TemplateWidth * 0.67
                              Y: =116""")

# 5) El combo de prueba (cmbSeccionEnt_2, filtraba ENTrepositorio por 'Folder path') se reemplaza por:
#    título, combo de versiones (abre el archivo al elegirlo) y botón para ver la carpeta en la biblioteca.
inicio = t.index("                        - cmbSeccionEnt_2:")
fin = t.index("      - rectComNuevosEnt_1:")
nuevo = """                        - lblVersionesTitGalEnt_1:
                            Control: Label@2.5.1
                            Properties:
                              Color: =RGBA(96, 94, 92, 1)
                              Font: =Font.'Segoe UI'
                              FontWeight: =FontWeight.Bold
                              Height: =20
                              OnSelect: =Select(Parent)
                              Size: =9
                              Text: ="VERSIONES   ·   vigente V" & ThisItem.VersionActual
                              Width: =Parent.TemplateWidth * 0.33 - 14
                              X: =Parent.TemplateWidth * 0.67
                              Y: =8
                        - cmbVersionesGalEnt_1:
                            Control: Classic/ComboBox@2.4.0
                            Properties:
                              BorderColor: =RGBA(200, 200, 200, 1)
                              DisplayFields: =["Etiqueta"]
                              Font: =Font.'Segoe UI'
                              Height: =36
                              InputTextPlaceholder: ="Elija una versión para abrirla"
                              Items: |-
                                =AddColumns(
                                    Sort(
                                        Filter(ENTversiones, EntregableID = ThisItem.ID),
                                        Version,
                                        SortOrder.Descending
                                    ),
                                    Etiqueta,
                                    "V" & ThisRecord.Version & If(ThisRecord.Vigente, " (vigente)", "") & "   ·   " & ThisRecord.ArchivoNombre
                                )
                              OnChange: |-
                                =If(
                                    !IsBlank(Self.Selected.ArchivoURL),
                                    Launch(Self.Selected.ArchivoURL)
                                )
                              SearchFields: =["Etiqueta"]
                              SelectMultiple: =false
                              SelectionFill: =RGBA(0, 120, 212, 1)
                              Size: =10
                              Tooltip: ="Cada versión es un archivo del entregable en la biblioteca ENTrepositorio. Al elegirla se abre."
                              Width: =Parent.TemplateWidth * 0.33 - 14
                              X: =Parent.TemplateWidth * 0.67
                              Y: =30
                        - btnSharePointGalEnt_1:
                            Control: Classic/Button@2.2.0
                            Properties:
                              BorderColor: =RGBA(0, 62, 108, 1)
                              Color: =RGBA(0, 62, 108, 1)
                              Fill: =RGBA(255, 255, 255, 1)
                              Font: =Font.'Segoe UI'
                              Height: =32
                              HoverColor: =RGBA(0, 62, 108, 1)
                              HoverFill: =RGBA(232, 240, 248, 1)
                              OnSelect: |-
                                =Launch(
                                    "https://pancanal.sharepoint.com/sites/ENTgestionEntregables/ENTrepositorio/Forms/AllItems.aspx" &
                                    If(IsBlank(ThisItem.CarpetaRuta), "", "?id=" & EncodeUrl(ThisItem.CarpetaRuta))
                                )
                              PressedColor: =RGBA(255, 255, 255, 1)
                              PressedFill: =RGBA(0, 62, 108, 1)
                              RadiusBottomLeft: =6
                              RadiusBottomRight: =6
                              RadiusTopLeft: =6
                              RadiusTopRight: =6
                              Size: =10
                              Text: ="Ver en SharePoint (biblioteca)"
                              Tooltip: ="Abrir la carpeta de este entregable en la biblioteca ENTrepositorio de SharePoint"
                              Width: =Parent.TemplateWidth * 0.33 - 14
                              X: =Parent.TemplateWidth * 0.67
                              Y: =74
"""
t = t[:inicio] + nuevo + t[fin:]
assert "ENTrepositorio," not in t and "cmbSeccionEnt_2" not in t
open(SALIDA, "w", encoding="utf-8", newline="\n").write(t)
print("ok", SALIDA, len(t.splitlines()), "líneas")
