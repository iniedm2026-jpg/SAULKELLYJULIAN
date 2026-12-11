# -*- coding: utf-8 -*-
"""PP-5 (18/11): cambios sobre la versión PUBLICADA de OPP-S (app_actual/20261112T160133Z).

  1. Tipos de diseño: "Diseño conceptual", "Diseño final ACP" y "Diseño final contratista" (srcCrear y la etiqueta de
     tipo en scrInicio).
  2. Eliminar un proyecto nuevo (scrInicio, botón en la tarjeta; flujo OPPSeliminarProyecto).
  3. scrInicio muestra por defecto todo lo que no está completado, primero los nuevos y los rechazados.
  4. Informe adjunto junto a los comentarios: en cada edición (scrEditorImagenFinal_2, panel de envío) y en cada
     revisión (scrInicio, confirmación de "Enviar y guardar"); flujo OPPSinformeAdjunto. Los informes se ven como
     enlaces debajo de cada comentario en el panel de comentarios.

Cada cambio reemplaza un texto que debe aparecer exactamente una vez (si la app cambió, se detiene).
Salida: pp5/borradores/<pantalla>.pa.yaml
"""
import os
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

BASE = "D:/ClaudeTemp/OPPS-final/app_actual/20261112T160133Z/Src"
OUT = "D:/ClaudeTemp/OPPS-final/pp5/borradores"


def leer(p):
    with open(f"{BASE}/{p}.pa.yaml", encoding="utf-8") as f:
        return f.read()


def bloque(t, control, siguiente):
    """Devuelve (ini, fin) del bloque YAML del control (desde '- control:' hasta '- siguiente:')."""
    a = t.index(f"- {control}:\n")
    b = t.index(f"- {siguiente}:\n", a)
    if t.count(f"- {control}:\n") != 1:
        raise SystemExit(f"{control} aparece más de una vez")
    return a, b


def en_bloque(t, control, siguiente, cambios):
    a, b = bloque(t, control, siguiente)
    return t[:a] + u.reemplazar(t[a:b], cambios, control) + t[b:]


# ------------------------------------------------------------------------------------------------ srcCrear (punto 1)
def src_crear(t):
    return u.reemplazar(t, [
        ('Text: ="Conceptual o Final."',
         'Text: ="Tipo de diseño."'),
        ('InputTextPlaceholder: ="Seleccione si la planta arquitectónica es conceptual o final."',
         'InputTextPlaceholder: ="Seleccione Diseño conceptual, Diseño final ACP o Diseño final contratista."'),
        ('''                                =Table(
                                    {Value: "Conceptual"},
                                    {Value: "Final"}
                                )''',
         '''                                =Table(
                                    {Value: "Diseño conceptual"},
                                    {Value: "Diseño final ACP"},
                                    {Value: "Diseño final contratista"}
                                )'''),
    ], "srcCrear")


# ------------------------------------------------------------------------------------------------ scrInicio
I48 = " " * 48

BTN_ELIMINAR = '''                                                - btnEliminarInicio:
                                                    Control: Classic/Button@2.2.0
                                                    Properties:
                                                      BorderColor: =RGBA(184, 0, 0, 1)
                                                      Color: =If(varEliminarProyID = ThisItem.ID, RGBA(255, 255, 255, 1), RGBA(184, 0, 0, 1))
                                                      Fill: =If(varEliminarProyID = ThisItem.ID, RGBA(184, 0, 0, 1), RGBA(255, 255, 255, 1))
                                                      FillPortions: =1
                                                      Font: =Font.'Segoe UI'
                                                      Height: =32
                                                      HoverColor: =RGBA(255, 255, 255, 1)
                                                      HoverFill: =RGBA(164, 38, 44, 1)
                                                      LayoutMinHeight: =16
                                                      LayoutMinWidth: =120
                                                      OnSelect: |-
                                                        =// Proyecto nuevo: el primer clic pide confirmar y el segundo lo elimina. OPPSeliminarProyecto vuelve a
                                                        // revisar que siga nuevo y lo envía, con su carpeta del repositorio, a la papelera de reciclaje.
                                                        If(
                                                            varEliminarProyID <> ThisItem.ID,
                                                            Set(varEliminarProyID, ThisItem.ID),
                                                            With(
                                                                {resp: OPPSeliminarProyecto.Run(Text(ThisItem.ID))},
                                                                Set(varEliminarProyID, Blank());
                                                                Notify(
                                                                    resp.mensaje,
                                                                    If(
                                                                        resp.resultado = "eliminado",
                                                                        NotificationType.Success,
                                                                        NotificationType.Error
                                                                    )
                                                                );
                                                                Refresh(OPPSproyectos);
                                                                Refresh(OPPSrepositorio);
                                                                Reset(Gallery2)
                                                            )
                                                        )
                                                      RadiusBottomLeft: =6
                                                      RadiusBottomRight: =6
                                                      RadiusTopLeft: =6
                                                      RadiusTopRight: =6
                                                      Size: =10
                                                      Text: =If(varEliminarProyID = ThisItem.ID, "Confirmar eliminación", "Eliminar proyecto")
                                                      Tooltip: |-
                                                        =If(
                                                            varEliminarProyID = ThisItem.ID,
                                                            "Pulse otra vez para eliminar el proyecto y sus archivos (quedan en la papelera de reciclaje).",
                                                            "Eliminar este proyecto nuevo"
                                                        )
                                                      Visible: |-
                                                        =// Solo proyectos nuevos (sin especialista OPP-S ni comentarios), para su Encargado INI o un Admin.
                                                        ThisItem.Estado.Value = "Pendiente por asignar especialista" &&
                                                        IsBlank(ThisItem.Encargado_OPPS.Value) &&
                                                        CountRows(ThisItem.Comentarios) = 0 &&
                                                        (
                                                            varEsAdmin ||
                                                            Lower(ThisItem.'Encargado_INI: Email'.Value) = Lower(User().Email)
                                                        )
'''

INFORMES_COMENTARIO = ''' &
                                // Informes adjuntos al comentario (de la edición y de la revisión): se abren con un clic.
                                With(
                                    {
                                        informes: LookUp(
                                            OPPScomentarios,
                                            ID = Value(ThisItem.ComentariosImagen.Value)
                                        ).Attachments
                                    },
                                    If(
                                        CountRows(informes) = 0,
                                        "",
                                        "<hr><b>Informes adjuntos:</b><br>" &
                                        Concat(
                                            informes,
                                            "<a href=""" & AbsoluteUri & """ target=""_blank"">" & DisplayName & "</a>",
                                            "<br>"
                                        )
                                    )
                                )'''

INFORME_REVISION = '''                  - lblInformeRevision:
                      Control: Label@2.5.1
                      Properties:
                        Color: =RGBA(12, 59, 94, 1)
                        Font: =Font.'Segoe UI'
                        FontWeight: =FontWeight.Semibold
                        LayoutGridColumnEnd: =4
                        LayoutGridColumnStart: =1
                        LayoutGridRowEnd: =7
                        LayoutGridRowStart: =6
                        PaddingLeft: =12
                        Size: =11
                        Text: ="Informe de revisión (opcional):"
                  - attInformeRevision:
                      Control: Attachments@2.3.0
                      Properties:
                        AddAttachmentText: ="Adjuntar informe"
                        BorderColor: =RGBA(214, 221, 224, 1)
                        BorderStyle: =BorderStyle.Solid
                        BorderThickness: =1
                        Color: =RGBA(50, 49, 48, 1)
                        Fill: =RGBA(245, 245, 245, 1)
                        Font: =Font.'Segoe UI'
                        ItemColor: =RGBA(0, 0, 0, 1)
                        ItemFill: =RGBA(232, 244, 252, 1)
                        LayoutGridColumnEnd: =14
                        LayoutGridColumnStart: =4
                        LayoutGridRowEnd: =7
                        LayoutGridRowStart: =6
                        MaxAttachments: =1
                        MaxAttachmentSize: =64
                        MaxAttachmentsText: ="Se adjunta un informe por revisión."
                        NoAttachmentsColor: =RGBA(161, 159, 157, 1)
                        NoAttachmentsText: ="Sin informe adjunto."
                        Size: =10
                        Tooltip: ="Informe que acompaña a los comentarios de esta revisión (queda con cada comentario evaluado)."
'''

LLAMADA_INFORME_REVISION = '''                              Set(varFinalizarOPPS, false);
                              // Informe de revisión (opcional): OPPSinformeAdjunto lo agrega a los comentarios evaluados en esta
                              // revisión (los aprobados en una revisión anterior no se vuelven a evaluar).
                              If(
                                  !IsEmpty(attInformeRevision.Attachments),
                                  OPPSinformeAdjunto.Run(
                                      "revision",
                                      Concat(
                                          Filter(
                                              colImagenesAExportar,
                                              !IsBlank(IDComentario) &&
                                              Coalesce(LookUp(colRevision, ID = IDRep, AprobadoRechazado), "") <> "Aprobar"
                                          ),
                                          Text(IDComentario),
                                          ","
                                      ),
                                      Text(varIDproySeleccionado),
                                      {
                                          name: First(attInformeRevision.Attachments).Name,
                                          contentBytes: First(attInformeRevision.Attachments).Value
                                      }
                                  )
                              );
                              OPPSguardadofinal.Run('''


def scr_inicio(t):
    t = u.reemplazar(t, [
        # 1. La etiqueta de tipo cabe con los nombres nuevos ("Diseño final contratista").
        ('''                                                Text: =Coalesce(ThisItem.ConceptualFinal.Value, "Sin tipo")
                                                Width: =110''',
         '''                                                Text: =Coalesce(ThisItem.ConceptualFinal.Value, "Sin tipo")
                                                Width: =165'''),
        # 3. Por defecto, todo lo que no está completado; primero los nuevos y los rechazados.
        ('InputTextPlaceholder: ="Filtro por estado."',
         'InputTextPlaceholder: ="Estado (todos menos Completado)"'),
        ('''                                        (
                                            IsBlank(Combobox2.Selected.Value) ||
                                            Estado.Value = Combobox2.Selected.Value
                                        ) &&
                                        Year(Created) =
                                            If(
                                                IsBlank(Combobox2_1.Selected.Value),
                                                Year(Today()),
                                                Value(Combobox2_1.Selected.Value)
                                            )
                                    ),
                                    // Primero las plantas activas y, entre ellas, las que vencen antes.
                                    // (Dias_Faltantes es texto: al ordenarlo, "9" quedaba después de "52").
                                    If(Estado.Value = "Completado", 1000000, 0) +
''',
         '''                                        // Sin estado elegido: todo lo que no está completado, de cualquier año (salvo que se elija
                                        // uno). Los completados se ven eligiendo "Completado" (del año elegido o del actual).
                                        If(
                                            IsBlank(Combobox2.Selected.Value),
                                            Estado.Value <> "Completado",
                                            Estado.Value = Combobox2.Selected.Value
                                        ) &&
                                        (
                                            (IsBlank(Combobox2_1.Selected.Value) && Estado.Value <> "Completado") ||
                                            Year(Created) =
                                                If(
                                                    IsBlank(Combobox2_1.Selected.Value),
                                                    Year(Today()),
                                                    Value(Combobox2_1.Selected.Value)
                                                )
                                        )
                                    ),
                                    // Primero los nuevos y los rechazados; después las demás plantas activas y, entre ellas, las que
                                    // vencen antes. (Dias_Faltantes es texto: al ordenarlo, "9" quedaba después de "52").
                                    If(
                                        Estado.Value = "Completado", 2000000,
                                        Estado.Value in ["Pendiente por asignar especialista", "Comentarios rechazados"], 0,
                                        1000000
                                    ) +
'''),
        # 2. Botón para eliminar un proyecto nuevo (en la fila de acciones, donde estaría "Sin acciones pendientes").
        ('''                                                      Text: ="Sin acciones pendientes para su unidad."
                                                      Visible: =!btnAccion1Inicio.Visible
''',
         '''                                                      Text: ="Sin acciones pendientes para su unidad."
                                                      Visible: =!btnAccion1Inicio.Visible && !btnEliminarInicio.Visible
''' + BTN_ELIMINAR),
        # 4. Informes adjuntos debajo de cada comentario del panel de comentarios.
        ('''                                        Comentario
                                    )
                                )
                              Width: =314
                              X: =11
                              Y: =235''',
         '''                                        Comentario
                                    )
                                )''' + INFORMES_COMENTARIO + '''
                              Width: =314
                              X: =11
                              Y: =235'''),
        # 4. Informe de revisión en la confirmación de "Enviar y guardar" (panel 60 px más alto).
        ('''            Height: =486
            PaddingBottom: =8
            PaddingTop: =8
            Visible: =varFinalizarOPPS''',
         '''            Height: =546
            PaddingBottom: =8
            PaddingTop: =8
            Visible: =varFinalizarOPPS'''),
        ('''                  Height: =486
                  LayoutGridColumns: =13''',
         '''                  Height: =546
                  LayoutGridColumns: =13'''),
        ('''                        LayoutGridRowEnd: =7
                        LayoutGridRowStart: =2
                        Size: =12''',
         '''                        LayoutGridRowEnd: =6
                        LayoutGridRowStart: =2
                        Size: =12'''),
        ("                  - Container10:\n",
         INFORME_REVISION + "                  - Container10:\n"),
        ('''                              Set(varFinalizarOPPS, false);
                              OPPSguardadofinal.Run(''',
         LLAMADA_INFORME_REVISION),
        ('''                              Set(varDisplayMode, Blank())
                          );
                        PressedBorderColor: =RGBA(0, 69, 120, 1)''',
         '''                              Set(varDisplayMode, Blank());
                              Reset(attInformeRevision)
                          );
                        PressedBorderColor: =RGBA(0, 69, 120, 1)'''),
    ], "scrInicio")
    return t


# ------------------------------------------------------------------------------------------------ editor (punto 4)
INFORME_EDICION = '''                  - ctnInformeEdicion_2:
                      Control: GroupContainer@1.5.0
                      Variant: AutoLayout
                      Properties:
                        FillPortions: =0
                        Height: =50
                        LayoutAlignItems: =LayoutAlignItems.Center
                        LayoutDirection: =LayoutDirection.Horizontal
                        LayoutGap: =8
                      Children:
                        - lblInformeEdicion_2:
                            Control: Label@2.5.1
                            Properties:
                              Color: =RGBA(0, 48, 84, 1)
                              Font: =Font.'Segoe UI'
                              FontWeight: =FontWeight.Semibold
                              Height: =30
                              Size: =11
                              Text: ="Informe (opcional):"
                              Width: =150
                        - attInformeEdicion_2:
                            Control: Attachments@2.3.0
                            Properties:
                              AddAttachmentText: ="Adjuntar informe"
                              BorderColor: =RGBA(214, 221, 224, 1)
                              BorderStyle: =BorderStyle.Solid
                              BorderThickness: =1
                              Color: =RGBA(50, 49, 48, 1)
                              Fill: =RGBA(245, 245, 245, 1)
                              FillPortions: =1
                              Font: =Font.'Segoe UI'
                              Height: =48
                              ItemColor: =RGBA(0, 0, 0, 1)
                              ItemFill: =RGBA(232, 244, 252, 1)
                              LayoutMinHeight: =16
                              LayoutMinWidth: =16
                              MaxAttachments: =1
                              MaxAttachmentSize: =64
                              MaxAttachmentsText: ="Se adjunta un informe por edición."
                              NoAttachmentsColor: =RGBA(161, 159, 157, 1)
                              NoAttachmentsText: ="Sin informe adjunto."
                              Size: =10
                              Tooltip: ="Informe que acompaña al comentario de esta edición."
'''

I52 = " " * 52
LLAMADA_INFORME_EDICION = f'''{I52}    Label4_4.Text
{I52});

{I52}// Informe adjunto (opcional): OPPSinformeAdjunto lo agrega al comentario de esta edición en cuanto
{I52}// OPPSpdf lo crea.
{I52}If(
{I52}    !IsEmpty(attInformeEdicion_2.Attachments),
{I52}    OPPSinformeAdjunto.Run(
{I52}        "edicion",
{I52}        r & If(rechazo, Last(Split(imgFullPath2, "/")).Value, b & sufijo),
{I52}        Text(varProyIDeditado),
{I52}        {{
{I52}            name: First(attInformeEdicion_2.Attachments).Name,
{I52}            contentBytes: First(attInformeEdicion_2.Attachments).Value
{I52}        }}
{I52}    )
{I52});

{I52}Set(gblRutaDestino, r);'''


def editor(t):
    t = u.reemplazar(t, [
        ('''                  Fill: =RGBA(255, 255, 255, 1)
                  Height: =555
''',
         '''                  Fill: =RGBA(255, 255, 255, 1)
                  Height: =615
'''),
        ("                  - ctnConfBotones_2:\n",
         INFORME_EDICION + "                  - ctnConfBotones_2:\n"),
    ], "scrEditorImagenFinal_2")
    viejo_run = f'''{I52}    Label4_4.Text
{I52});

{I52}Set(gblRutaDestino, r);'''
    fin = f'''{I52}Reset(galEditadas_3)
{" " * 48})'''
    fin_nuevo = f'''{I52}Reset(galEditadas_3);
{I52}Reset(attInformeEdicion_2)
{" " * 48})'''
    for control, siguiente in (("btnConfEnviar_2", "Button1"), ("Button1", "lblSvg_3")):
        t = en_bloque(t, control, siguiente, [(viejo_run, LLAMADA_INFORME_EDICION), (fin, fin_nuevo)])
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    for nombre, fn in (("srcCrear", src_crear), ("scrInicio", scr_inicio), ("scrEditorImagenFinal_2", editor)):
        t = fn(leer(nombre))
        _, ctr, prob = u.validar(t, nombre)
        errs = u.validar_esquema(u.cargar(t))
        print(f"{nombre}: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
        for p in prob + errs:
            print("   -", p)
        if prob or errs:
            raise SystemExit(1)
        with open(f"{OUT}/{nombre}.pa.yaml", "w", encoding="utf-8", newline="\n") as f:
            f.write(t)


if __name__ == "__main__":
    main()
