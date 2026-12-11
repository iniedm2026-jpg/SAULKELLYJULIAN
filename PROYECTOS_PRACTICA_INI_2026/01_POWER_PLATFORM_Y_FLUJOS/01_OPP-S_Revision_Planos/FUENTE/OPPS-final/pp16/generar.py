# -*- coding: utf-8 -*-
"""PP-16 (26/11/2026) sobre la publicada 20261126T223344Z. Solo cambia scrInicio:
OPPS puede agregar adjuntos (PDF, JPG o PNG) a un proyecto «En revisión» o «Comentarios rechazados», desde el panel
«Editar adjuntos». Mismo proceso que al crear la planta: OPPSpreCreateMultiples sube cada archivo a la carpeta del
proyecto (ProyID, editcreate=create, IMG/PDF, Pendiente) y OPPScreateMultiples convierte los PDF en páginas PNG.
- Nombre: <nombre>_Adjuntado_OPPS.<ext>. Si ya existe en la carpeta del proyecto (o se repite), no se sube nada.
- Trazabilidad: antes de subir se crea un registro en 'OPP-S trazabilidad' (Estado «Adjunto agregado por OPPS», quién,
  cuándo, archivos y copia de cada archivo como adjunto del registro). Solo si se guarda se suben los archivos.
Sin cambios en flujos ni listas."""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

PUB = "D:/ClaudeTemp/OPPS-final/app_actual/20261126T223344Z/Src/scrInicio.pa.yaml"
OUT = "D:/ClaudeTemp/OPPS-final/pp16/borradores/scrInicio.pa.yaml"
NL = chr(10)

t = open(PUB, encoding="utf-8").read()
t = NL.join(l for l in t.split(NL) if not l.startswith("#")).lstrip(NL)
ctr_antes = {c[0] for c in u.validar(t, "scrInicio")[1]}


def bloque(t, control):
    a = t.index(f"- {control}:" + NL)
    ind = a - t.rindex(NL, 0, a) - 1
    p = t.index(NL, a) + 1
    while p < len(t):
        fin = t.find(NL, p)
        fin = len(t) if fin < 0 else fin
        ln = t[p:fin]
        if ln.strip() and len(ln) - len(ln.lstrip(" ")) <= ind:
            break
        p = fin + 1
    return a, p


def en_control(t, control, viejo, nuevo):
    a, b = bloque(t, control)
    s = t[a:b]
    if s.count(viejo) != 1:
        raise SystemExit(f"{control}: se esperaba 1 y hay {s.count(viejo)}: {viejo[:100]}")
    return t[:a] + s.replace(viejo, nuevo) + t[b:]


def sangrar(texto, n):
    return NL.join((" " * n + l) if l.strip() else l for l in texto.strip(NL).split(NL)) + NL


# =====================================================================================================================
# 1) Panel «Editar adjuntos» (Container7, cuadrícula de 12 columnas): botón «Agregar adjunto» en las columnas 10 y 11
#    de la primera fila. El filtro (Combobox1) pasa de las columnas 6-11 a las 6-9.
# =====================================================================================================================
t = en_control(t, "Combobox1", " " * 24 + "LayoutGridColumnEnd: =12" + NL, " " * 24 + "LayoutGridColumnEnd: =10" + NL)

BOTON = r'''
- btnAgregarAdjOPPS:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(255, 255, 255, 1)
      Fill: =RGBA(0, 62, 108, 1)
      Font: =Font.'Segoe UI'
      HoverFill: =RGBA(16, 110, 190, 1)
      LayoutGridColumnEnd: =12
      LayoutGridColumnStart: =10
      LayoutGridRowEnd: =2
      LayoutGridRowStart: =1
      OnSelect: |-
        =ResetForm(frmAgregarAdjOPPS);
        Set(varSubiendoAdjOPPS, false);
        Set(verAgregarAdjOPPS, true)
      PaddingLeft: =2
      PaddingRight: =2
      PressedFill: =RGBA(16, 110, 190, 1)
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =10
      Text: ="Agregar adjunto"
      Tooltip: ="Agregar un archivo PDF, JPG o PNG al proyecto (queda registrado en Trazabilidad)"
      Visible: |-
        =// Solo OPPS, con el proyecto «En revisión» o «Comentarios rechazados».
        varUserUnidad = "OPPS" &&
        LookUp(OPPSproyectos, ID = varIDproySeleccionado, Estado.Value) in ["En revisión", "Comentarios rechazados"]
'''
a, b = bloque(t, "Combobox1")
t = t[:b] + sangrar(BOTON, 18) + t[b:]

# =====================================================================================================================
# 2) Ventana «Agregar adjunto» (encima de todo) y temporizador que vuelve a leer la biblioteca tras subir.
# =====================================================================================================================
VENTANA = r'''
- RectangleAgregarAdjOPPS:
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
      Visible: =verAgregarAdjOPPS && verContainerAttchments
      Width: =Parent.Width
- ctnAgregarAdjOPPS:
    Control: GroupContainer@1.5.0
    Variant: ManualLayout
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      BorderThickness: =2
      DropShadow: =DropShadow.Bold
      Fill: =RGBA(255, 255, 255, 1)
      Height: =570
      RadiusBottomLeft: =8
      RadiusBottomRight: =8
      RadiusTopLeft: =8
      RadiusTopRight: =8
      Visible: =verAgregarAdjOPPS && verContainerAttchments
      Width: =640
      X: =Parent.Width/2-Self.Width/2
      Y: =Parent.Height/2-Self.Height/2
    Children:
      - lblTitAgregarAdjOPPS:
          Control: Label@2.5.1
          Properties:
            Color: =RGBA(0, 62, 108, 1)
            Font: =Font.'Segoe UI'
            FontWeight: =FontWeight.Semibold
            Size: =16
            Text: ="Agregar adjunto"
            Width: =Parent.Width - 90
            X: =24
            Y: =14
      - icoCerrarAgregarAdjOPPS:
          Control: Classic/Icon@2.5.0
          Properties:
            Color: =RGBA(96, 94, 92, 1)
            DisplayMode: =If(varSubiendoAdjOPPS, DisplayMode.Disabled, DisplayMode.Edit)
            Height: =32
            HoverColor: =RGBA(184, 0, 0, 1)
            Icon: =Icon.Cancel
            OnSelect: |-
              =Set(verAgregarAdjOPPS, false);
              ResetForm(frmAgregarAdjOPPS)
            Tooltip: ="Cancelar"
            Width: =32
            X: =Parent.Width - Self.Width - 16
            Y: =18
      - lblAyudaAgregarAdjOPPS:
          Control: Label@2.5.1
          Properties:
            Color: =RGBA(50, 49, 48, 1)
            Font: =Font.'Segoe UI'
            Height: =84
            Size: =11
            Text: |-
              ="Archivos PDF, JPG o PNG (hasta 15). Se guardan en la carpeta del proyecto con «_Adjuntado_OPPS» al final " &
              "del nombre y quedan registrados en Trazabilidad. Los PDF se convierten en páginas editables en unos " &
              "minutos, igual que al crear la planta."
            VerticalAlign: =VerticalAlign.Top
            Width: =Parent.Width - 48
            X: =24
            Y: =56
      - frmAgregarAdjOPPS:
          Control: Form@2.4.4
          Variant: Classic
          Layout: Vertical
          Properties:
            BorderColor: =RGBA(245, 245, 245, 1)
            DataSource: ='OPP-S trazabilidad'
            DefaultMode: =FormMode.New
            Height: =300
            OnFailure: |-
              =// No se pudo crear el registro de Trazabilidad: no se sube ningún archivo.
              Set(varSubiendoAdjOPPS, false);
              Notify(
                  "No se pudo registrar el adjunto en Trazabilidad, así que no se subió ningún archivo. " & Self.Error,
                  NotificationType.Error
              )
            OnSuccess: |-
              =// Registro creado en Trazabilidad (con una copia de cada archivo): se completan sus datos y se suben los
              // archivos al proyecto con el mismo flujo que usa INI al crear la planta (los PDF los convierte en páginas
              // OPPScreateMultiples, igual que al crear).
              IfError(
                  Patch(
                      'OPP-S trazabilidad',
                      Self.LastSubmit,
                      {
                          ProyectoID: varIDproySeleccionado,
                          Descripcion: varAdjOPPSProy.Descripcion,
                          Estado: "Adjunto agregado por OPPS",
                          ConceptualFinal: varAdjOPPSProy.ConceptualFinal.Value,
                          Seguimiento: "Adjunto(s) agregado(s) por OPPS con el proyecto «" & varAdjOPPSProy.Estado.Value & "»: " &
                              Concat(colAdjOPPS, Nuevo, ", "),
                          SupervisorOPPS: varAdjOPPSProy.Supervisor_OPPS.Value,
                          EncargadoOPPS: varAdjOPPSProy.Encargado_OPPS.Value,
                          EncargadoINI: varAdjOPPSProy.Encargado_INI.Value,
                          RecibidoOPPS: varAdjOPPSProy.Recibido_OPPS,
                          DevueltoOPPS: varAdjOPPSProy.Devuelto_OPPS,
                          FechaVencimiento: varAdjOPPSProy.Fecha_vencimiento,
                          DiasFaltantes: varAdjOPPSProy.Dias_Faltantes,
                          ComentariosAprobadosRechazados: varAdjOPPSProy.ComentariosAprobadosRechazados.Value,
                          FechaCambio: Now(),
                          FechaCambioTexto: Text(Now(), "yyyy-mm-dd"),
                          FechaHoraCambioTexto: Text(Now(), "yyyy-mm-dd hh:mm"),
                          ModificadoPor: User().Email,
                          TipoAdjuntos: "Adjuntados por OPPS",
                          CantidadAdjuntos: CountRows(colAdjOPPS),
                          AdjuntosJSON: JSON(
                              ForAll(colAdjOPPS, { Adjunto: Original, Nombre: Nuevo, Tipo: "Adjuntado por OPPS" })
                          )
                      }
                  ),
                  Notify("El registro de Trazabilidad se creó, pero sin algunos datos: " & FirstError.Message, NotificationType.Warning)
              );
              ForAll(
                  colAdjOPPS,
                  OPPSpreCreateMultiples.Run(
                      Text(varIDproySeleccionado),
                      varAdjOPPSRuta,
                      {
                          name: Nuevo,
                          contentBytes: Contenido
                      }
                  )
              );
              Notify(
                  "Se agregó " & CountRows(colAdjOPPS) & " adjunto(s) al proyecto y quedó registrado en Trazabilidad. " &
                  "Aparecerá(n) en la lista en unos segundos" &
                  If(IsEmpty(Filter(colAdjOPPS, Ext = "pdf")), ".", "; las páginas de los PDF estarán listas para editar en unos minutos."),
                  NotificationType.Success
              );
              Set(varSubiendoAdjOPPS, false);
              Set(verAgregarAdjOPPS, false);
              ResetForm(Self);
              Set(varAdjOPPSVueltas, 0);
              Set(varTmrAdjOPPS, false);
              Set(varTmrAdjOPPS, true)
            Width: =Parent.Width - 48
            X: =24
            Y: =144
          Children:
            - TituloAdjOPPS_DataCard:
                Control: TypedDataCard@1.0.7
                Variant: ClassicTextualEdit
                Properties:
                  BorderColor: =RGBA(245, 245, 245, 1)
                  DataField: ="Title"
                  Default: =ThisItem.Title
                  DisplayName: =DataSourceInfo([@'OPP-S trazabilidad'],DataSourceInfo.DisplayName,'Title')
                  MaxLength: =DataSourceInfo([@'OPP-S trazabilidad'], DataSourceInfo.MaxLength, 'Title')
                  Required: =false
                  Update: =Coalesce(varAdjOPPSProy.No, "Proyecto " & varIDproySeleccionado)
                  Visible: =false
                  Width: =Parent.Width
                  X: =0
                  Y: =0
                Children:
                  - DataCardKeyAdjOPPS1:
                      Control: Label@2.5.1
                      MetadataKey: FieldName
                      Properties:
                        Font: =Font.'Segoe UI'
                        FontWeight: =FontWeight.Semibold
                        Height: =34
                        Text: =Parent.DisplayName
                        Width: =Parent.Width - 60
                        Wrap: =false
                        Y: =10
                  - DataCardValueAdjOPPS1:
                      Control: Classic/TextInput@2.3.2
                      MetadataKey: FieldValue
                      Properties:
                        Default: =Parent.Default
                        DisplayMode: =Parent.DisplayMode
                        Font: =Font.'Segoe UI'
                        MaxLength: =Parent.MaxLength
                        Width: =Parent.Width - 60
                        X: =30
                        Y: =DataCardKeyAdjOPPS1.Y + DataCardKeyAdjOPPS1.Height + 5
                  - ErrorMessageAdjOPPS1:
                      Control: Label@2.5.1
                      MetadataKey: ErrorMessage
                      Properties:
                        AutoHeight: =true
                        Color: =RGBA(168, 0, 0, 1)
                        Font: =Font.'Segoe UI'
                        Height: =10
                        Live: =Live.Assertive
                        PaddingBottom: =0
                        PaddingLeft: =0
                        PaddingRight: =0
                        PaddingTop: =0
                        Text: =Parent.Error
                        Visible: =Parent.DisplayMode=DisplayMode.Edit
                        Width: =Parent.Width - 60
                        X: =30
                        Y: =DataCardValueAdjOPPS1.Y + DataCardValueAdjOPPS1.Height
                  - StarVisibleAdjOPPS1:
                      Control: Label@2.5.1
                      MetadataKey: FieldRequired
                      Properties:
                        Align: =Align.Center
                        Font: =Font.'Segoe UI'
                        Height: =DataCardKeyAdjOPPS1.Height
                        Text: ="*"
                        Visible: =And(Parent.Required, Parent.DisplayMode=DisplayMode.Edit)
                        Width: =30
                        Wrap: =false
                        Y: =DataCardKeyAdjOPPS1.Y
            - AdjuntosAdjOPPS_DataCard:
                Control: TypedDataCard@1.0.7
                Variant: ClassicAttachmentsEdit
                Properties:
                  BorderColor: =RGBA(245, 245, 245, 1)
                  DataField: ="{Attachments}"
                  Default: =ThisItem.Attachments
                  DisplayName: =DataSourceInfo([@'OPP-S trazabilidad'],DataSourceInfo.DisplayName,Attachments)
                  Fill: =RGBA(255, 255, 255, 1)
                  Required: =false
                  Update: =DataCardValueAdjOPPS2.Attachments
                  Width: =Parent.Width
                  X: =0
                  Y: =1
                Children:
                  - DataCardKeyAdjOPPS2:
                      Control: Label@2.5.1
                      MetadataKey: FieldName
                      Properties:
                        AutoHeight: =true
                        BorderColor: =RGBA(0, 0, 0, 0)
                        BorderStyle: =BorderStyle.None
                        BorderThickness: =2
                        Color: =RGBA(50, 49, 48, 1)
                        DisabledBorderColor: =RGBA(0, 0, 0, 0)
                        DisabledColor: =RGBA(161, 159, 157, 1)
                        FocusedBorderThickness: =4
                        Font: =Font.'Segoe UI'
                        FontWeight: =FontWeight.Semibold
                        Height: =34
                        PaddingLeft: =0
                        Text: =" Archivos a agregar"
                        Width: =Parent.Width - 60
                        Wrap: =false
                        Y: =10
                  - DataCardValueAdjOPPS2:
                      Control: Attachments@2.3.0
                      MetadataKey: FieldValue
                      Properties:
                        AddAttachmentText: ="Adjunte un documento"
                        BorderColor: =If(IsBlank(Parent.Error), Parent.BorderColor, Color.Red)
                        BorderStyle: =BorderStyle.None
                        Color: =RGBA(50, 49, 48, 1)
                        DisabledBorderColor: =RGBA(0, 0, 0, 0)
                        DisabledColor: =RGBA(161, 159, 157, 1)
                        DisabledFill: =RGBA(242, 242, 241, 0)
                        DisplayMode: =If(varSubiendoAdjOPPS, DisplayMode.Disabled, Parent.DisplayMode)
                        Fill: =RGBA(245, 245, 245, 1)
                        Font: =Font.'Segoe UI'
                        Height: =220
                        HoverColor: =RGBA(50, 49, 48, 1)
                        HoverFill: =RGBA(245, 245, 245, 1)
                        ItemColor: =RGBA(0, 0, 0, 1)
                        ItemFill: =RGBA(0, 120, 212, 1)
                        ItemHoverColor: =RGBA(50, 49, 48, 1)
                        ItemHoverFill: =RGBA(245, 245, 245, 1)
                        ItemSpacing: =12
                        Items: =Parent.Default
                        MaxAttachmentSize: =64
                        MaxAttachments: =15
                        MaxAttachmentsText: ="Número máximo de archivos adjuntos alcanzado."
                        NoAttachmentsColor: =RGBA(161, 159, 157, 1)
                        NoAttachmentsText: ="Inserte los archivos PDF, JPG o PNG que desea agregar al proyecto."
                        PaddingBottom: =5
                        PaddingLeft: =If(Self.DisplayMode = DisplayMode.Edit, 5, 0)
                        PaddingRight: =5
                        PaddingTop: =5
                        PressedColor: =RGBA(255, 255, 255, 1)
                        PressedFill: =RGBA(0, 120, 212, 1)
                        Tooltip: =Parent.DisplayName
                        Width: =Parent.Width
                        Y: =DataCardKeyAdjOPPS2.Y + DataCardKeyAdjOPPS2.Height + 5
                  - ErrorMessageAdjOPPS2:
                      Control: Label@2.5.1
                      MetadataKey: ErrorMessage
                      Properties:
                        AutoHeight: =true
                        BorderColor: =RGBA(0, 0, 0, 0)
                        BorderStyle: =BorderStyle.None
                        BorderThickness: =2
                        Color: =RGBA(168, 0, 0, 1)
                        DisabledBorderColor: =RGBA(0, 0, 0, 0)
                        DisabledColor: =RGBA(168, 0, 0, 1)
                        FocusedBorderThickness: =4
                        Font: =Font.'Segoe UI'
                        FontWeight: =FontWeight.Semibold
                        Height: =10
                        Live: =Live.Assertive
                        PaddingBottom: =0
                        PaddingLeft: =0
                        PaddingRight: =0
                        PaddingTop: =0
                        Text: =Parent.Error
                        Visible: =Parent.DisplayMode=DisplayMode.Edit
                        Width: =Parent.Width - 60
                        X: =30
                        Y: =DataCardValueAdjOPPS2.Y + DataCardValueAdjOPPS2.Height
                  - StarVisibleAdjOPPS2:
                      Control: Label@2.5.1
                      MetadataKey: FieldRequired
                      Properties:
                        Align: =Align.Center
                        BorderColor: =RGBA(0, 0, 0, 0)
                        BorderStyle: =BorderStyle.None
                        BorderThickness: =2
                        Color: =RGBA(50, 49, 48, 1)
                        DisabledBorderColor: =RGBA(0, 0, 0, 0)
                        DisabledColor: =RGBA(161, 159, 157, 1)
                        FocusedBorderThickness: =4
                        Font: =Font.'Segoe UI'
                        FontWeight: =FontWeight.Semibold
                        Height: =DataCardKeyAdjOPPS2.Height
                        PaddingLeft: =0
                        Text: ="*"
                        Visible: =And(Parent.Required, Parent.DisplayMode=DisplayMode.Edit)
                        Width: =30
                        Wrap: =false
                        Y: =DataCardKeyAdjOPPS2.Y
      - lblNombresAdjOPPS:
          Control: Label@2.5.1
          Properties:
            Color: =RGBA(0, 62, 108, 1)
            Font: =Font.'Segoe UI'
            Height: =52
            Size: =10
            Text: |-
              ="Se guardará como: " &
              Concat(
                  DataCardValueAdjOPPS2.Attachments As a,
                  With(
                      { ext: Lower(Last(Split(a.Name, ".")).Value) },
                      If(Len(a.Name) > Len(ext) + 1, Left(a.Name, Len(a.Name) - Len(ext) - 1), a.Name) & "_Adjuntado_OPPS." & ext
                  ),
                  ", "
              )
            VerticalAlign: =VerticalAlign.Top
            Visible: =CountRows(DataCardValueAdjOPPS2.Attachments) > 0
            Width: =Parent.Width - 48
            X: =24
            Y: =450
      - btnCancelarAdjOPPS:
          Control: Classic/Button@2.2.0
          Properties:
            BorderColor: =RGBA(0, 62, 108, 1)
            BorderThickness: =1
            Color: =RGBA(0, 62, 108, 1)
            DisplayMode: =If(varSubiendoAdjOPPS, DisplayMode.Disabled, DisplayMode.Edit)
            Fill: =RGBA(255, 255, 255, 1)
            Font: =Font.'Segoe UI'
            Height: =36
            HoverColor: =RGBA(255, 255, 255, 1)
            HoverFill: =RGBA(0, 62, 108, 1)
            OnSelect: |-
              =Set(verAgregarAdjOPPS, false);
              ResetForm(frmAgregarAdjOPPS)
            RadiusBottomLeft: =6
            RadiusBottomRight: =6
            RadiusTopLeft: =6
            RadiusTopRight: =6
            Size: =11
            Text: ="Cancelar"
            Width: =140
            X: =Parent.Width - 24 - 140 - 12 - Self.Width
            Y: =Parent.Height - Self.Height - 20
      - btnSubirAdjOPPS:
          Control: Classic/Button@2.2.0
          Properties:
            BorderColor: =RGBA(0, 62, 108, 1)
            Color: =RGBA(255, 255, 255, 1)
            DisabledColor: =RGBA(255, 255, 255, 1)
            DisabledFill: =RGBA(0, 62, 108, 0.5)
            DisplayMode: =If(varSubiendoAdjOPPS, DisplayMode.Disabled, DisplayMode.Edit)
            Fill: =RGBA(0, 62, 108, 1)
            Font: =Font.'Segoe UI'
            Height: =36
            HoverFill: =RGBA(16, 110, 190, 1)
            OnSelect: |-
              =// Adjuntos que agrega OPPS: mismo proceso que al crear la planta, en la carpeta del proyecto y con
              // "_Adjuntado_OPPS" al final del nombre. Nunca con el nombre de un archivo que ya existe en la carpeta (regla
              // del editor). Primero se registra en Trazabilidad (frmAgregarAdjOPPS); solo si se registra se suben los
              // archivos (frmAgregarAdjOPPS.OnSuccess).
              Set(varSubiendoAdjOPPS, true);
              Refresh(OPPSproyectos);
              Refresh(OPPSrepositorio);
              Set(varAdjOPPSProy, LookUp(OPPSproyectos, ID = varIDproySeleccionado));
              // Archivos del proyecto (por ProyID.Id, que sí se puede filtrar en SharePoint; la ruta se compara aquí).
              ClearCollect(colAdjOPPSExist, Filter(OPPSrepositorio, ProyID.Id = varIDproySeleccionado));
              // Carpeta del proyecto: "OPPSrepositorio/<carpeta>", las dos primeras partes de la ruta de sus archivos (es
              // lo mismo que OPPScreateFolderProy devuelve al crear la planta).
              Set(
                  varAdjOPPSRuta,
                  With(
                      { fp: First(colAdjOPPSExist).'Full Path' },
                      If(
                          CountRows(Split(fp, "/")) < 2,
                          "",
                          First(Split(fp, "/")).Value & "/" & Last(FirstN(Split(fp, "/"), 2)).Value
                      )
                  )
              );
              ClearCollect(
                  colAdjOPPS,
                  ForAll(
                      DataCardValueAdjOPPS2.Attachments As a,
                      With(
                          { ext: Lower(Last(Split(a.Name, ".")).Value) },
                          {
                              Original: a.Name,
                              Contenido: a.Value,
                              Ext: ext,
                              Nuevo: If(Len(a.Name) > Len(ext) + 1, Left(a.Name, Len(a.Name) - Len(ext) - 1), a.Name) &
                                  "_Adjuntado_OPPS." & ext
                          }
                      )
                  )
              );
              With(
                  {
                      malos: Filter(colAdjOPPS, !(Ext in ["pdf", "jpg", "jpeg", "png"])),
                      repetidos: Filter(
                          colAdjOPPS,
                          !IsBlank(LookUp(colAdjOPPSExist, Lower('Full Path') = Lower(varAdjOPPSRuta & "/" & Nuevo)))
                      )
                  },
                  If(
                      IsEmpty(colAdjOPPS),
                      Set(varSubiendoAdjOPPS, false);
                      Notify("Agregue al menos un archivo PDF, JPG o PNG.", NotificationType.Error),

                      varUserUnidad <> "OPPS" ||
                      !(varAdjOPPSProy.Estado.Value in ["En revisión", "Comentarios rechazados"]),
                      Set(varSubiendoAdjOPPS, false);
                      Notify(
                          "Solo OPPS puede agregar adjuntos, con el proyecto «En revisión» o «Comentarios rechazados».",
                          NotificationType.Error
                      ),

                      !IsEmpty(malos),
                      Set(varSubiendoAdjOPPS, false);
                      Notify(
                          "Solo se permiten archivos PDF, JPG o PNG. Quite: " & Concat(malos, Original, ", "),
                          NotificationType.Error
                      ),

                      IsBlank(varAdjOPPSRuta),
                      Set(varSubiendoAdjOPPS, false);
                      Notify("No se encontró la carpeta del proyecto en el repositorio.", NotificationType.Error),

                      CountRows(Distinct(colAdjOPPS, Lower(Nuevo))) < CountRows(colAdjOPPS),
                      Set(varSubiendoAdjOPPS, false);
                      Notify(
                          "Hay archivos que quedarían con el mismo nombre. Debe cambiar el nombre de uno de ellos antes de continuar.",
                          NotificationType.Error
                      ),

                      !IsEmpty(repetidos),
                      Set(varSubiendoAdjOPPS, false);
                      Notify(
                          "Ya existe un archivo con el nombre «" & First(repetidos).Nuevo &
                          "» en la carpeta del proyecto. Debe cambiar el nombre del archivo antes de continuar.",
                          NotificationType.Error
                      ),

                      SubmitForm(frmAgregarAdjOPPS)
                  )
              )
            PressedFill: =RGBA(16, 110, 190, 1)
            RadiusBottomLeft: =6
            RadiusBottomRight: =6
            RadiusTopLeft: =6
            RadiusTopRight: =6
            Size: =11
            Text: =If(varSubiendoAdjOPPS, "Subiendo…", "Subir")
            Width: =140
            X: =Parent.Width - 24 - Self.Width
            Y: =Parent.Height - Self.Height - 20
- tmrAdjOPPS:
    Control: Timer@2.1.0
    Properties:
      Duration: =10000
      OnTimerEnd: |-
        =// Los archivos los sube el flujo en segundo plano: se vuelve a leer la biblioteca cada 10 s (hasta 1 minuto)
        // para que aparezcan en «Archivos Adjuntos».
        Refresh(OPPSrepositorio);
        Set(varAdjOPPSVueltas, varAdjOPPSVueltas + 1);
        ClearCollect(colAdjOPPSExist, Filter(OPPSrepositorio, ProyID.Id = varIDproySeleccionado));
        If(
            varAdjOPPSVueltas >= 6 ||
            IsEmpty(
                Filter(
                    colAdjOPPS,
                    IsBlank(LookUp(colAdjOPPSExist, Lower('Full Path') = Lower(varAdjOPPSRuta & "/" & Nuevo)))
                )
            ),
            Set(varTmrAdjOPPS, false)
        )
      Repeat: =true
      Start: =varTmrAdjOPPS
      Visible: =false
      X: =584
      Y: =24
'''
if not t.endswith(NL):
    t += NL
t += sangrar(VENTANA, 6)

# =====================================================================================================================
# Validación y salida
# =====================================================================================================================
_, ctr, prob = u.validar(t, "scrInicio")
errs = u.validar_esquema(u.cargar(t))
nuevos = sorted({c[0] for c in ctr} - ctr_antes)
print(f"scrInicio: {len(ctr)} controles ({len(nuevos)} nuevos), {len(prob)} problemas, {len(errs)} errores de esquema")
print("  nuevos:", ", ".join(nuevos))
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
open(OUT, "w", encoding="utf-8", newline="").write(t)
print("bytes", len(t.encode("utf-8")), "chars", len(t))
