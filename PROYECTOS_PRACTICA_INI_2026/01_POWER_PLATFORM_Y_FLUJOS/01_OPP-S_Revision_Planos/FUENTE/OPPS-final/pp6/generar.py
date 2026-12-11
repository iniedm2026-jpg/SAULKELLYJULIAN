# -*- coding: utf-8 -*-
"""PP-6 (19/11): cambios sobre la versión PUBLICADA de OPP-S (app_actual/20261119T190015Z).

  1. scrInicio: "Eliminar proyecto" abre un cuadro de confirmación (ctnConfirmarEliminar) y ahí se confirma.
     La miniatura de la tarjeta no toma los informes que ahora se guardan en los adjuntos del proyecto.
  2. scrTrazabilidad: apartado "Informe(s) enviado(s) en este paso" con los informes del registro
     (los flujos los guardan en el registro de trazabilidad de su paso); la galería de adjuntos no los repite.

Cada cambio reemplaza un texto que debe aparecer exactamente una vez (si la app cambió, se detiene).
Salida: pp6/borradores/<pantalla>.pa.yaml
"""
import os
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

BASE = "D:/ClaudeTemp/OPPS-final/app_actual/20261119T190015Z/Src"
OUT = "D:/ClaudeTemp/OPPS-final/pp6/borradores"


def leer(p):
    with open(f"{BASE}/{p}.pa.yaml", encoding="utf-8") as f:
        return f.read()


def bloque(t, control, siguiente):
    a = t.index(f"- {control}:\n")
    b = t.index(f"- {siguiente}:\n", a)
    if t.count(f"- {control}:\n") != 1:
        raise SystemExit(f"{control} aparece más de una vez")
    return a, b


def en_bloque(t, control, siguiente, cambios):
    a, b = bloque(t, control, siguiente)
    return t[:a] + u.reemplazar(t[a:b], cambios, control) + t[b:]


# ------------------------------------------------------------------------------------------------ scrInicio
I = " " * 54  # sangría de las propiedades de btnEliminarInicio

CONFIRMAR_ELIMINAR = '''      - RectangleConfirmarEliminar:
          Control: Rectangle@2.3.0
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            BorderStyle: =BorderStyle.None
            BorderThickness: =2
            DisabledFill: =RGBA(0, 0, 0, 0.25)
            Fill: =RGBA(0, 0, 0, 0.25)
            FocusedBorderThickness: =4
            Height: =Parent.Height
            HoverFill: =RGBA(0, 0, 0, 0.25)
            PressedFill: =RGBA(0, 0, 0, 0.25)
            Visible: =verCtnEliminar
            Width: =Parent.Width
      - ctnConfirmarEliminar:
          Control: GroupContainer@1.5.0
          Variant: ManualLayout
          Properties:
            BorderColor: =RGBA(184, 0, 0, 1)
            BorderThickness: =2
            DropShadow: =DropShadow.Bold
            Fill: =RGBA(255, 255, 255, 1)
            Height: =240
            RadiusBottomLeft: =8
            RadiusBottomRight: =8
            RadiusTopLeft: =8
            RadiusTopRight: =8
            Visible: =verCtnEliminar
            Width: =560
            X: =Parent.Width/2-Self.Width/2
            Y: =Parent.Height/2-Self.Height/2
          Children:
            - lblTitEliminar:
                Control: Label@2.5.1
                Properties:
                  Color: =RGBA(184, 0, 0, 1)
                  Font: =Font.'Segoe UI'
                  FontWeight: =FontWeight.Semibold
                  Height: =40
                  Size: =16
                  Text: ="Eliminar proyecto"
                  Width: =Parent.Width - 90
                  X: =24
                  Y: =14
            - icoCerrarEliminar:
                Control: Classic/Icon@2.5.0
                Properties:
                  Color: =RGBA(96, 94, 92, 1)
                  DisplayMode: =If(varEliminando, DisplayMode.Disabled, DisplayMode.Edit)
                  Height: =32
                  HoverColor: =RGBA(184, 0, 0, 1)
                  Icon: =Icon.Cancel
                  OnSelect: |-
                    =Set(verCtnEliminar, false);
                    Set(varEliminarProy, Blank())
                  Tooltip: ="Cancelar"
                  Width: =32
                  X: =Parent.Width - Self.Width - 16
                  Y: =18
            - lblMsgEliminar:
                Control: Label@2.5.1
                Properties:
                  Color: =RGBA(50, 49, 48, 1)
                  Font: =Font.'Segoe UI'
                  Height: =110
                  Size: =12
                  Text: |-
                    ="¿Seguro que desea eliminar el proyecto " &
                    First(Split(varEliminarProy.No, "_")).Value &
                    If(IsBlank(varEliminarProy.Descripcion), "", " (" & varEliminarProy.Descripcion & ")") &
                    "?" & Char(10) & Char(10) &
                    "El proyecto y su carpeta del repositorio se enviarán a la papelera de reciclaje del sitio, de donde se pueden recuperar."
                  VerticalAlign: =VerticalAlign.Top
                  Width: =Parent.Width - 48
                  X: =24
                  Y: =62
            - btnCancelarEliminar:
                Control: Classic/Button@2.2.0
                Properties:
                  BorderColor: =RGBA(0, 62, 108, 1)
                  BorderThickness: =1
                  Color: =RGBA(0, 62, 108, 1)
                  DisplayMode: =If(varEliminando, DisplayMode.Disabled, DisplayMode.Edit)
                  Fill: =RGBA(255, 255, 255, 1)
                  Font: =Font.'Segoe UI'
                  Height: =36
                  HoverColor: =RGBA(255, 255, 255, 1)
                  HoverFill: =RGBA(0, 62, 108, 1)
                  OnSelect: |-
                    =Set(verCtnEliminar, false);
                    Set(varEliminarProy, Blank())
                  RadiusBottomLeft: =6
                  RadiusBottomRight: =6
                  RadiusTopLeft: =6
                  RadiusTopRight: =6
                  Size: =11
                  Text: ="Cancelar"
                  Width: =140
                  X: =Parent.Width - 24 - 140 - 12 - Self.Width
                  Y: =Parent.Height - Self.Height - 20
            - btnConfirmarEliminar:
                Control: Classic/Button@2.2.0
                Properties:
                  BorderColor: =RGBA(184, 0, 0, 1)
                  Color: =RGBA(255, 255, 255, 1)
                  DisabledColor: =RGBA(255, 255, 255, 1)
                  DisabledFill: =RGBA(184, 0, 0, 0.5)
                  DisplayMode: =If(varEliminando, DisplayMode.Disabled, DisplayMode.Edit)
                  Fill: =RGBA(184, 0, 0, 1)
                  Font: =Font.'Segoe UI'
                  Height: =36
                  HoverColor: =RGBA(255, 255, 255, 1)
                  HoverFill: =RGBA(164, 38, 44, 1)
                  OnSelect: |-
                    =// Proyecto nuevo: OPPSeliminarProyecto vuelve a revisar que siga nuevo y lo envía, con su carpeta del
                    // repositorio, a la papelera de reciclaje.
                    Set(varEliminando, true);
                    With(
                        {resp: OPPSeliminarProyecto.Run(Text(varEliminarProy.ID))},
                        Notify(
                            resp.mensaje,
                            If(
                                resp.resultado = "eliminado",
                                NotificationType.Success,
                                NotificationType.Error
                            )
                        )
                    );
                    Set(varEliminando, false);
                    Set(verCtnEliminar, false);
                    Set(varEliminarProy, Blank());
                    Refresh(OPPSproyectos);
                    Refresh(OPPSrepositorio);
                    Reset(Gallery2)
                  PressedFill: =RGBA(164, 38, 44, 1)
                  RadiusBottomLeft: =6
                  RadiusBottomRight: =6
                  RadiusTopLeft: =6
                  RadiusTopRight: =6
                  Size: =11
                  Text: =If(varEliminando, "Eliminando…", "Eliminar")
                  Width: =140
                  X: =Parent.Width - 24 - Self.Width
                  Y: =Parent.Height - Self.Height - 20
'''


def scr_inicio(t):
    # Miniatura de la tarjeta: primera imagen adjunta del proyecto que no sea un informe.
    t = u.reemplazar(t, [
        ('''                                                                Lower(Last(Split(DisplayName, ".")).Value) in
                                                                ["png", "jpg", "jpeg", "svg"]
''',
         '''                                                                Lower(Last(Split(DisplayName, ".")).Value) in
                                                                ["png", "jpg", "jpeg", "svg"] &&
                                                                !StartsWith(DisplayName, "Informe edición ") &&
                                                                !StartsWith(DisplayName, "Informe corrección ") &&
                                                                !StartsWith(DisplayName, "Informe revisión ")
'''),
    ], "miniatura")
    # Botón de la tarjeta: ya no confirma con un segundo clic; abre el cuadro de confirmación.
    t = en_bloque(t, "btnEliminarInicio", "ctnFilaAcciones2Inicio", [
        (f"{I}Color: =If(varEliminarProyID = ThisItem.ID, RGBA(255, 255, 255, 1), RGBA(184, 0, 0, 1))\n",
         f"{I}Color: =RGBA(184, 0, 0, 1)\n"),
        (f"{I}Fill: =If(varEliminarProyID = ThisItem.ID, RGBA(184, 0, 0, 1), RGBA(255, 255, 255, 1))\n",
         f"{I}Fill: =RGBA(255, 255, 255, 1)\n"),
        (f'''{I}OnSelect: |-
{I}  =// Proyecto nuevo: el primer clic pide confirmar y el segundo lo elimina. OPPSeliminarProyecto vuelve a
{I}  // revisar que siga nuevo y lo envía, con su carpeta del repositorio, a la papelera de reciclaje.
{I}  If(
{I}      varEliminarProyID <> ThisItem.ID,
{I}      Set(varEliminarProyID, ThisItem.ID),
{I}      With(
{I}          {{resp: OPPSeliminarProyecto.Run(Text(ThisItem.ID))}},
{I}          Set(varEliminarProyID, Blank());
{I}          Notify(
{I}              resp.mensaje,
{I}              If(
{I}                  resp.resultado = "eliminado",
{I}                  NotificationType.Success,
{I}                  NotificationType.Error
{I}              )
{I}          );
{I}          Refresh(OPPSproyectos);
{I}          Refresh(OPPSrepositorio);
{I}          Reset(Gallery2)
{I}      )
{I}  )
''',
         f'''{I}OnSelect: |-
{I}  =// Proyecto nuevo: abre el cuadro de confirmación (ctnConfirmarEliminar); la eliminación se confirma allí.
{I}  Set(varEliminarProy, {{ID: ThisItem.ID, No: ThisItem.No, Descripcion: ThisItem.Descripcion}});
{I}  Set(verCtnEliminar, true)
'''),
        (f'{I}Text: =If(varEliminarProyID = ThisItem.ID, "Confirmar eliminación", "Eliminar proyecto")\n',
         f'{I}Text: ="Eliminar proyecto"\n'),
        (f'''{I}Tooltip: |-
{I}  =If(
{I}      varEliminarProyID = ThisItem.ID,
{I}      "Pulse otra vez para eliminar el proyecto y sus archivos (quedan en la papelera de reciclaje).",
{I}      "Eliminar este proyecto nuevo"
{I}  )
''',
         f'{I}Tooltip: ="Eliminar este proyecto nuevo"\n'),
    ])
    if not t.endswith("\n"):
        t += "\n"
    return t + CONFIRMAR_ELIMINAR


# ------------------------------------------------------------------------------------------------ scrTrazabilidad
INFORMES_TRAZA = '''                        - lblInfTitTraza:
                            Control: Label@2.5.1
                            Properties:
                              Color: =RGBA(12, 59, 94, 1)
                              Font: =Font.'Segoe UI'
                              FontWeight: =FontWeight.Bold
                              Height: =30
                              Text: ="Informe(s) enviado(s) en este paso"
                        - htmlInfTraza:
                            Control: HtmlViewer@2.1.0
                            Properties:
                              AutoHeight: =true
                              DisabledBorderColor: =RGBA(161, 159, 157, 1)
                              Font: =Font.'Segoe UI'
                              HtmlText: |-
                                =// Informes (edición, corrección o revisión) que el flujo del paso guardó en este registro.
                                With(
                                    {
                                        jInf: Filter(
                                            ForAll(
                                                Table(ParseJSON(Coalesce(galRegistrosTraza.Selected.AdjuntosJSON, "[]"))) As r,
                                                {
                                                    Adjunto: Text(r.Value.Adjunto),
                                                    Nombre: Text(r.Value.Nombre),
                                                    Tipo: Text(r.Value.Tipo)
                                                }
                                            ),
                                            StartsWith(Tipo, "Informe")
                                        )
                                    },
                                    With(
                                        {
                                            inf: Filter(
                                                galRegistrosTraza.Selected.Attachments,
                                                !IsBlank(LookUp(jInf, Adjunto = DisplayName).Adjunto)
                                            )
                                        },
                                        If(
                                            CountRows(inf) = 0,
                                            "<div style='font-family:Segoe UI;font-size:13px;color:#605E5C;font-style:italic;'>Sin informe en este paso.</div>",
                                            Concat(
                                                inf,
                                                "<div style='font-family:Segoe UI;font-size:13px;padding:6px 10px;margin:0 0 6px 0;border-left:4px solid #003E6C;background:#F7F9FB;'>" &
                                                "<a href=""" & AbsoluteUri & """ target=""_blank"">" &
                                                Substitute(
                                                    Substitute(Coalesce(LookUp(jInf, Adjunto = DisplayName).Nombre, DisplayName), "&", "&amp;"),
                                                    "<",
                                                    "&lt;"
                                                ) &
                                                "</a> <span style='color:#605E5C;'>(" &
                                                LookUp(jInf, Adjunto = DisplayName).Tipo &
                                                ")</span></div>"
                                            )
                                        )
                                    )
                                )
'''


def scr_trazabilidad(t):
    t = u.reemplazar(t, [
        ("                        - lblAdjTitTraza:\n",
         INFORMES_TRAZA + "                        - lblAdjTitTraza:\n"),
        # La galería de adjuntos del registro no repite los informes (van en su propio apartado).
        ('''                                    AddColumns(
                                        galRegistrosTraza.Selected.Attachments,
                                        NombreOriginal,''',
         '''                                    AddColumns(
                                        Filter(
                                            galRegistrosTraza.Selected.Attachments,
                                            !StartsWith(LookUp(jAdj, Adjunto = DisplayName).Tipo, "Informe")
                                        ),
                                        NombreOriginal,'''),
    ], "scrTrazabilidad")
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    for nombre, fn in (("scrInicio", scr_inicio), ("scrTrazabilidad", scr_trazabilidad)):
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
