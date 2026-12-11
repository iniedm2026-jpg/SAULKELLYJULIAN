"""scrCrearEnt v2: registro del entregable (categoría, supervisor y editores con sección, archivo V1)."""
from pa import *

CATS = "Table(\n" + ",\n".join(f'    {{Categoria: "{c}", Sigla: "{s}", Etiqueta: "{s} - {c}"}}' for c, s in CATEGORIAS) + "\n)"
SECC = opciones(SECCIONES)
# Sección conocida de una persona: la última que se le asignó en algún entregable.
def seccion_de(correo):
    return f"Filter({SECC}, Value = First(Sort(Filter(ENTencargados, Email = {correo} && EntregableID > 0), ID, SortOrder.Descending)).Seccion.Value)"

PERSONAS = "Office365Users.SearchUser({searchTerm: Self.SearchText, top: 25})"
RESET = """Reset(txtNombreCrearEnt);
Reset(txtDescCrearEnt);
Reset(txtProyectoCrearEnt);
Reset(cmbCategoriaCrearEnt);
Reset(cmbMiSeccionCrearEnt);
Reset(cmbSupervisorCrearEnt);
Reset(cmbSecSupCrearEnt);
Reset(cmbEditorCrearEnt);
Reset(cmbSecEdCrearEnt);
Reset(txtMensajeCrearEnt);
ResetForm(frmArchivoCrearEnt);
NewForm(frmArchivoCrearEnt);
Clear(colEditoresNuevoEnt)"""

ON_VISIBLE = """Set(varYo, Lower(User().Email));
Set(varYoNombre, User().FullName);
Refresh(ENTencargados);
""" + RESET + """;
Set(verCargandoCrearEnt, false);
Set(verCreadoEnt, false);
Set(varTimerCrearEnt, false);
Set(varRespCrearEnt, Blank())"""

def validar_y_enviar(enviar):
    return f"""If(
    IsBlank(Trim(txtNombreCrearEnt.Text)),
    Notify("Escriba el nombre del entregable.", NotificationType.Error),
    IsBlank(cmbCategoriaCrearEnt.Selected.Categoria),
    Notify("Elija la categoría del entregable.", NotificationType.Error),
    IsBlank(cmbMiSeccionCrearEnt.Selected.Value),
    Notify("Elija su sección.", NotificationType.Error),
    IsBlank(cmbSupervisorCrearEnt.Selected.Mail),
    Notify("Elija el supervisor.", NotificationType.Error),
    Lower(cmbSupervisorCrearEnt.Selected.Mail) = varYo,
    Notify("El supervisor debe ser otra persona.", NotificationType.Error),
    IsBlank(cmbSecSupCrearEnt.Selected.Value),
    Notify("Elija la sección del supervisor.", NotificationType.Error),
    CountRows(dcvArchivoCrearEnt.Attachments) <> 1,
    Notify("Adjunte un único archivo para la versión V1.", NotificationType.Error),
    Set(varEnviarAlCrearEnt, {enviar});
    Set(verCargandoCrearEnt, true);
    Set(varTimerCrearEnt, false);
    Set(varTimerCrearEnt, true)
)"""

AGREGAR_EDITOR = """With(
    {p: cmbEditorCrearEnt.Selected, s: cmbSecEdCrearEnt.Selected.Value},
    If(
        IsBlank(p.Mail),
        Notify("Elija la persona.", NotificationType.Error),
        IsBlank(s),
        Notify("Elija la sección de la persona.", NotificationType.Error),
        Lower(p.Mail) = varYo,
        Notify("Usted ya es el responsable del entregable.", NotificationType.Warning),
        Lower(p.Mail) = Lower(cmbSupervisorCrearEnt.Selected.Mail),
        Notify("Esa persona es el supervisor.", NotificationType.Warning),
        !IsBlank(LookUp(colEditoresNuevoEnt, Email = Lower(p.Mail))),
        Notify("Esa persona ya está en la lista de editores.", NotificationType.Warning),
        Collect(colEditoresNuevoEnt, {Email: Lower(p.Mail), Nombre: p.DisplayName, Seccion: s});
        Reset(cmbEditorCrearEnt);
        Reset(cmbSecEdCrearEnt)
    )
)"""

TIMER = """IfError(
    Set(
        varRespCrearEnt,
        ENTcrearEntregable.Run(
            Trim(txtNombreCrearEnt.Text),
            txtDescCrearEnt.Text,
            cmbCategoriaCrearEnt.Selected.Categoria,
            Trim(txtProyectoCrearEnt.Text),
            varYo,
            varYoNombre,
            cmbMiSeccionCrearEnt.Selected.Value,
            Lower(cmbSupervisorCrearEnt.Selected.Mail),
            cmbSupervisorCrearEnt.Selected.DisplayName,
            cmbSecSupCrearEnt.Selected.Value,
            JSON(colEditoresNuevoEnt, JSONFormat.Compact),
            If(varEnviarAlCrearEnt, "Sí", "No"),
            txtMensajeCrearEnt.Text,
            {
                name: First(dcvArchivoCrearEnt.Attachments).Name,
                contentBytes: First(dcvArchivoCrearEnt.Attachments).Value
            }
        )
    );
    Refresh(ENTentregables);
    Set(verCreadoEnt, true),
    Notify("No fue posible registrar el entregable: " & FirstError.Message, NotificationType.Error)
);
Set(varTimerCrearEnt, false);
Set(verCargandoCrearEnt, false)"""

NOMBRE_FINAL = """With(
    {n: First(dcvArchivoCrearEnt.Attachments).Name},
    With(
        {ext: If(CountRows(Split(n, ".")) > 1, Last(Split(n, ".")).Value, "")},
        If(
            CountRows(dcvArchivoCrearEnt.Attachments) = 0,
            "Todavía no ha adjuntado el archivo.",
            "Se guardará como:  " & Coalesce(cmbCategoriaCrearEnt.Selected.Sigla, "[SIGLA]") & "_" &
            If(IsBlank(ext), n, Left(n, Len(n) - Len(ext) - 1)) & "_" & Text(Now(), "dd_mm_yyyy_hh_mm_ss") &
            If(IsBlank(ext), "", "." & ext)
        )
    )
)"""


def titulo(nombre, texto):
    return lbl(nombre, texto, 14, AZUL_T, "Semibold", Height="36")


def etiqueta(nombre, texto):
    return lbl(nombre, texto, 11, TEXTO, "Semibold", Height="26")


def ayuda(nombre, texto):
    return lbl(nombre, texto, 10, GRIS_T, AutoHeight="true", Height="30")


def form_archivo():
    hijos = [
        C("dckArchivoCrearEnt", "Label@2.5.1", {"AutoHeight": "true", "Color": TEXTO, "Font": "Font.'Segoe UI'", "FontWeight": "FontWeight.Semibold",
                                                 "Height": "34", "PaddingLeft": "0", "Text": '"Archivo de la versión V1"', "Width": "Parent.Width - 60", "Wrap": "false", "Y": "10"},
          MetadataKey="FieldName"),
        C("dcvArchivoCrearEnt", "Attachments@2.3.0", {
            "AddAttachmentText": '"Adjuntar archivo"', "BorderColor": "If(IsBlank(Parent.Error), Parent.BorderColor, Color.Red)", "BorderStyle": "BorderStyle.None",
            "Color": TEXTO, "DisplayMode": "Parent.DisplayMode", "Fill": FONDO, "Font": "Font.'Segoe UI'", "Height": "200", "ItemColor": BLANCO,
            "ItemFill": "RGBA(0, 120, 212, 1)", "Items": "Parent.Default", "MaxAttachmentSize": "64", "MaxAttachments": "1",
            "MaxAttachmentsText": '"Solo se permite un archivo por versión."', "NoAttachmentsColor": "RGBA(161, 159, 157, 1)",
            "NoAttachmentsText": '"No ha adjuntado el archivo del entregable."', "PaddingBottom": "5", "PaddingLeft": "5", "PaddingRight": "5", "PaddingTop": "5",
            "Tooltip": "Parent.DisplayName", "Width": "Parent.Width", "Y": "dckArchivoCrearEnt.Y + dckArchivoCrearEnt.Height + 5"}, MetadataKey="FieldValue"),
        C("dceArchivoCrearEnt", "Label@2.5.1", {"AutoHeight": "true", "Color": "RGBA(168, 0, 0, 1)", "Font": "Font.'Segoe UI'", "Height": "10", "Live": "Live.Assertive",
                                                 "PaddingBottom": "0", "PaddingLeft": "0", "PaddingRight": "0", "PaddingTop": "0", "Text": "Parent.Error",
                                                 "Visible": "Parent.DisplayMode=DisplayMode.Edit", "Width": "Parent.Width - 60", "X": "30",
                                                 "Y": "dcvArchivoCrearEnt.Y + dcvArchivoCrearEnt.Height"}, MetadataKey="ErrorMessage"),
        C("dcsArchivoCrearEnt", "Label@2.5.1", {"Align": "Align.Center", "Font": "Font.'Segoe UI'", "Height": "dckArchivoCrearEnt.Height", "Text": '"*"',
                                                 "Visible": "And(Parent.Required, Parent.DisplayMode=DisplayMode.Edit)", "Width": "30", "Wrap": "false", "Y": "dckArchivoCrearEnt.Y"},
          MetadataKey="FieldRequired"),
    ]
    dc = C("dcArchivoCrearEnt", "TypedDataCard@1.0.7", {"BorderColor": FONDO, "DataField": '"{Attachments}"', "Default": "ThisItem.Attachments",
                                                       "DisplayName": "DataSourceInfo([@ENTentregables],DataSourceInfo.DisplayName,Attachments)",
                                                       "Required": "false", "Update": "dcvArchivoCrearEnt.Attachments", "Width": "Parent.Width", "X": "0", "Y": "0"},
           hijos, variant="ClassicAttachmentsEdit")
    return C("frmArchivoCrearEnt", "Form@2.4.4", {"BorderColor": FONDO, "DataSource": "ENTentregables"}, [dc], variant="Classic", Layout="Vertical")


def generar():
    barra = cnt("ctnBarraCrearEnt", [
        C("icoVolverCrearEnt", "Classic/Icon@2.5.0", {"Color": "RGBA(0, 120, 212, 1)", "Height": "40", "HoverColor": AZUL_H, "Icon": "Icon.BackArrow",
                                                     "OnSelect": "Navigate(scrInicioEnt, ScreenTransition.Fade)", "Tooltip": '"Volver a la vista general"', "Width": "40"}),
        lbl("lblTituloCrearEnt", '"Nuevo entregable: usted queda como ingeniero responsable"', 14, AZUL_T, "Semibold", FillPortions="1", Height="40"),
        btn("btnLimpiarCrearEnt", '"Limpiar"', RESET, primario=False, ancho=110, Tooltip='"Vaciar el formulario sin guardar"'),
        btn("btnGuardarCrearEnt", '"Guardar en edición"', validar_y_enviar("false"), primario=False, ancho=190,
            DisplayMode="If(verCargandoCrearEnt, DisplayMode.Disabled, DisplayMode.Edit)",
            Tooltip='"Registra el entregable en estado En edición (usted y los editores siguen trabajando)"'),
        btn("btnEnviarCrearEnt", '"Guardar y enviar a revisión"', validar_y_enviar("true"), ancho=240,
            DisplayMode="If(verCargandoCrearEnt, DisplayMode.Disabled, DisplayMode.Edit)",
            Tooltip='"Registra el entregable y lo envía al supervisor para su revisión"'),
    ], dir="Horizontal", fill=BLANCO, pad=10, gap=8, FillPortions="0", Height="62", align="LayoutAlignItems.Center")

    editores_gal = C("galEditoresCrearEnt", "Gallery@2.15.0", {
        "BorderColor": "RGBA(0, 0, 0, 0)", "Fill": FONDO, "FillPortions": "0", "Items": "colEditoresNuevoEnt", "TemplatePadding": "2", "TemplateSize": "40",
        "Height": "Min(CountRows(colEditoresNuevoEnt), 5) * 44 + 4", "Visible": "!IsEmpty(colEditoresNuevoEnt)"}, [
        lbl("lblEditorGalCrearEnt", 'ThisItem.Nombre & "  (" & ThisItem.Seccion & ")   ·   " & ThisItem.Email', 11, TEXTO, X="10", Y="4", Width="Parent.TemplateWidth - 60", Height="32"),
        C("icoQuitarEdCrearEnt", "Classic/Icon@2.5.0", {"Color": ROJO, "Height": "30", "Width": "30", "Icon": "Icon.Trash", "OnSelect": "Remove(colEditoresNuevoEnt, ThisItem)",
                                                       "Tooltip": '"Quitar de la lista"', "X": "Parent.TemplateWidth - 44", "Y": "5"}),
    ], variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")

    datos = cnt("ctnDatosCrearEnt", [
        titulo("lblSec1CrearEnt", '"1. Datos del entregable"'),
        etiqueta("lblNombreCrearEnt", '"Nombre del entregable *"'),
        txt("txtNombreCrearEnt", '"Ej.: Planta de distribución eléctrica edificio 704"'),
        etiqueta("lblCategoriaCrearEnt", '"Categoría *"'),
        cmb("cmbCategoriaCrearEnt", CATS, ["Etiqueta"], '"Diseño conceptual (DC), Diseño de plano final (DPF), Especificación (E), Plano final y especificaciones (PFE) o Informe técnico (IT)"'),
        etiqueta("lblDescCrearEnt", '"Descripción"'),
        txt("txtDescCrearEnt", '"Alcance, contenido u observaciones del entregable"', multi=True),
        etiqueta("lblProyectoCrearEnt", '"Proyecto o referencia (opcional)"'),
        txt("txtProyectoCrearEnt", '"Ej.: número de contrato, proyecto o solicitud"'),
        etiqueta("lblMiSeccionCrearEnt", '"Mi sección *"'),
        cmb("cmbMiSeccionCrearEnt", SECC, ["Value"], '"INIEDM, INIEEE o INIESM"', DefaultSelectedItems=seccion_de("varYo")),
        titulo("lblSec2CrearEnt", '"2. Supervisor"'),
        ayuda("lblAyudaSupCrearEnt", '"Persona que revisará el entregable y podrá aprobarlo, devolverlo con observaciones o enviarlo a gerencia."'),
        etiqueta("lblSupervisorCrearEnt", '"Supervisor *"'),
        cmb("cmbSupervisorCrearEnt", PERSONAS, ["DisplayName", "Mail"], '"Escriba el nombre o el correo del supervisor"', Tooltip='"Directorio de Office 365"'),
        etiqueta("lblSecSupCrearEnt", '"Sección del supervisor *"'),
        cmb("cmbSecSupCrearEnt", SECC, ["Value"], '"INIEDM, INIEEE o INIESM"', DefaultSelectedItems=seccion_de("Lower(cmbSupervisorCrearEnt.Selected.Mail)")),
        titulo("lblSec3CrearEnt", '"3. Editores (opcional)"'),
        ayuda("lblAyudaEdCrearEnt", '"Personas que trabajarán en la edición del archivo: podrán cargar nuevas versiones y enviarlo a revisión. También se pueden agregar después desde el detalle."'),
        cnt("ctnEditorCrearEnt", [
            cmb("cmbEditorCrearEnt", PERSONAS, ["DisplayName", "Mail"], '"Persona"', FillPortions="3", Tooltip='"Directorio de Office 365"'),
            cmb("cmbSecEdCrearEnt", SECC, ["Value"], '"Sección"', FillPortions="1", DefaultSelectedItems=seccion_de("Lower(cmbEditorCrearEnt.Selected.Mail)")),
            btn("btnAgregarEdCrearEnt", '"Agregar"', AGREGAR_EDITOR, ancho=100),
        ], dir="Horizontal", radio=0, gap=8, FillPortions="0", Height="40", align="LayoutAlignItems.Center"),
        editores_gal,
        titulo("lblSec4CrearEnt", '"4. Mensaje para el supervisor (opcional)"'),
        txt("txtMensajeCrearEnt", '"Se incluye en el correo y queda como motivo del envío"', multi=True),
    ], fill=BLANCO, pad=16, gap=4, FillPortions="3", LayoutOverflowY="LayoutOverflow.Scroll")

    archivo = cnt("ctnArchivoCrearEnt", [
        titulo("lblSecArchCrearEnt", '"5. Archivo (versión V1)"'),
        ayuda("lblAyudaArchCrearEnt", '"Adjunte un único archivo (PDF, DWG, DOCX, XLSX u otro). Se guarda en el repositorio con la sigla de la categoría, el nombre y la fecha y hora exactas. Las versiones siguientes se cargan desde el detalle y las anteriores se conservan."'),
        form_archivo(),
        lbl("lblNombreFinalCrearEnt", NOMBRE_FINAL, 11, AZUL, "Semibold", AutoHeight="true", Height="40"),
        lbl("lblCarpetaCrearEnt", '"Carpeta del entregable:  " & Coalesce(cmbCategoriaCrearEnt.Selected.Sigla, "[SIGLA]") & "_" & Coalesce(Trim(txtNombreCrearEnt.Text), "[Nombre]") & "_" & Text(Now(), "dd_mm_yyyy_hh_mm")',
            10, GRIS_T, AutoHeight="true", Height="30"),
        lbl("lblFlujoCrearEnt", '"Recorrido:  usted (responsable) y los editores editan  →  el supervisor revisa  →  aprueba, devuelve con observaciones o lo envía a gerencia  →  Completado. Cada paso se notifica por correo y hay recordatorio semanal mientras esté pendiente."',
            10, TEXTO, AutoHeight="true", Height="50"),
    ], fill=BLANCO, pad=16, gap=8, FillPortions="2", LayoutOverflowY="LayoutOverflow.Scroll")

    cuerpo = cnt("ctnCuerpoCrearEnt", [datos, archivo], dir="Horizontal", radio=0, gap=12)
    raiz = cnt("ctnRaizCrearEnt", [cabecera("CrearEnt", '"Gestión de Entregables - Nuevo entregable"'), barra, cuerpo],
               fill=FONDO, radio=0, pad=12, gap=12, Height="Parent.Height", Width="Parent.Width")
    timer = C("tmrCrearEnt", "Timer@2.1.0", {"Duration": "500", "OnTimerEnd": TIMER, "Start": "varTimerCrearEnt", "Visible": "false"})
    cargando = lbl("lblCargandoCrearEnt", '"Registrando el entregable y guardando la versión V1 en el repositorio. Se notificará por correo a los participantes."', 15, "RGBA(12, 59, 94, 1)", "Bold",
                   Align="Align.Center", BorderColor="RGBA(12, 59, 94, 1)", BorderThickness="2", Fill=BLANCO, Height="130", Width="480",
                   Visible="verCargandoCrearEnt", X="Parent.Width/2-Self.Width/2", Y="Parent.Height/2-Self.Height/2")
    creado = cnt("ctnCreadoEnt", [
        lbl("lblTitCreadoEnt", '"Entregable registrado"', 16, VERDE, "Bold", Height="36"),
        lbl("lblDetCreadoEnt", '"Código: " & varRespCrearEnt.codigo & Char(10) & "Archivo: " & varRespCrearEnt.archivonombre & Char(10) & If(varEnviarAlCrearEnt, "Se envió a revisión al supervisor.", "Quedó en edición: puede seguir trabajándolo y enviarlo a revisión desde el detalle.")',
            11, TEXTO, AutoHeight="true", Height="70"),
        cnt("ctnBotCreadoEnt", [
            btn("btnVerCreadoEnt", '"Ver entregable"', "Set(varEnt, LookUp(ENTentregables, ID = Value(varRespCrearEnt.id)));\nSet(verCreadoEnt, false);\nNavigate(scrDetalleEnt, ScreenTransition.Fade)", ancho=150),
            btn("btnOtroCreadoEnt", '"Registrar otro"', RESET + ";\nSet(verCreadoEnt, false)", primario=False, ancho=150),
            btn("btnVolverCreadoEnt", '"Volver al inicio"', "Set(verCreadoEnt, false);\nNavigate(scrInicioEnt, ScreenTransition.Fade)", primario=False, ancho=150),
        ], dir="Horizontal", radio=0, gap=10, FillPortions="0", Height="44", align="LayoutAlignItems.Center"),
    ], fill=BLANCO, pad=18, gap=8, Visible="verCreadoEnt", Width="560", Height="250", X="(Parent.Width - Self.Width) / 2", Y="(Parent.Height - Self.Height) / 2",
        BorderColor=VERDE, BorderThickness="2", DropShadow="DropShadow.Bold")
    return pantalla("scrCrearEnt", {"Fill": FONDO, "LoadingSpinnerColor": "RGBA(0, 120, 212, 1)", "OnVisible": ON_VISIBLE},
                    [raiz, timer, rect_overlay("rectOverlayCrearEnt", "verCargandoCrearEnt || verCreadoEnt"), cargando, creado])
