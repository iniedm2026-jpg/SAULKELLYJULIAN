"""scrInicioEnt v2: vista general con vistas por persona, filtros, tarjetas y comentarios nuevos."""
from pa import *

YO = '(";" & varYo & ";")'
PEND = f"{YO} in ResponsableActualEmails"
PART = f"(EncargadoEmail = varYo || SupervisorEmail = varYo || GerenteEmail = varYo || {YO} in EditoresEmails || {YO} in InformadosEmails)"
REV = '["Pendiente de revisión", "En revisión"]'
VISTAS = [("Mis pendientes", f"!IsBlank(Sigla) && {PEND}"),
          ("Por revisar o aprobar", f"!IsBlank(Sigla) && Estado.Value in {REV} && {PEND}"),
          ("En los que participo", f"!IsBlank(Sigla) && {PART}"),
          ("Completados", f'!IsBlank(Sigla) && Estado.Value = "Completado" && ({PART} || varEsAdmin)'),
          ("Todos", "!IsBlank(Sigla) && varEsAdmin")]

ON_VISIBLE = """Set(varYo, Lower(User().Email));
Set(varYoNombre, User().FullName);
If(IsBlank(varVistaEnt), Set(varVistaEnt, "Mis pendientes"));
Refresh(ENTentregables);
Refresh(ENTcomentarios);
Set(
    varEsAdmin,
    !IsBlank(LookUp(ENTencargados, Email = varYo && Rol.Value = "Admin" && Activo = true))
);
// Comentarios dejados "En la app" para mí que todavía no he visto: se muestran al entrar (una vez por sesión).
ClearCollect(
    colComNuevosEnt,
    Sort(
        Filter(
            ENTcomentarios,
            Modo.Value = "En la app" && (";" & varYo & ";") in DestinatariosEmails && !((";" & varYo & ";") in Coalesce(LeidoPor, ""))
        ),
        ID,
        SortOrder.Descending
    )
);
If(!varComVistosEnt && CountRows(colComNuevosEnt) > 0, Set(verComNuevosEnt, true));
Set(varComVistosEnt, true)"""

ITEMS = """SortByColumns(
    Filter(
        ENTentregables,
        Switch(
            varVistaEnt,
""" + ",\n".join(f'            "{v}", {f}' for v, f in VISTAS) + """,
            false
        ),
        IsBlank(Trim(txtBuscarEnt.Text)) ||
        Lower(Trim(txtBuscarEnt.Text)) in Lower(Title & " " & Codigo & " " & Descripcion & " " & Proyecto & " " & EncargadoNombre & " " & SupervisorNombre & " " & EditoresNombres),
        IsBlank(cmbCategoriaEnt.Selected.Value) || Categoria.Value = cmbCategoriaEnt.Selected.Value,
        IsBlank(cmbEstadoEnt.Selected.Value) || Estado.Value = cmbEstadoEnt.Selected.Value,
        IsBlank(cmbSeccionEnt.Selected.Value) ||
        EncargadoSeccion.Value = cmbSeccionEnt.Selected.Value ||
        SupervisorSeccion.Value = cmbSeccionEnt.Selected.Value ||
        GerenteSeccion.Value = cmbSeccionEnt.Selected.Value
    ),
    "Modified",
    SortOrder.Descending
)"""


def tab(i, vista, filtro):
    nombre = f"btnVista{i}Ent"
    conteo = f'" (" & CountRows(Filter(ENTentregables, {filtro})) & ")"' if i <= 2 else '""'
    p = {"Fill": f'If(varVistaEnt = "{vista}", {AZUL}, {BLANCO})', "Color": f'If(varVistaEnt = "{vista}", {BLANCO}, {AZUL})',
         "HoverColor": BLANCO, "Height": "36", "Tooltip": f'"Ver: {vista}"'}
    if vista == "Todos":
        p["Visible"] = "varEsAdmin"
    return btn(nombre, f'"{vista}" & {conteo}', f'Set(varVistaEnt, "{vista}")', primario=False, ancho=210 if i <= 2 else 180, **p)


def tarjeta():
    W = "Parent.TemplateWidth"
    sel = "Select(Parent)"
    t = []
    t.append(C("rectColorGalEnt", "Rectangle@2.3.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": color_estado("ThisItem.Estado.Value"),
                                                      "Height": "Parent.TemplateHeight", "Width": "8", "OnSelect": sel}))
    t.append(lbl("lblSiglaGalEnt", "ThisItem.Sigla", 12, BLANCO, "Bold", Align="Align.Center", Fill=AZUL, X="20", Y="10", Width="58", Height="28", OnSelect=sel))
    t.append(lbl("lblCodigoGalEnt", '=ThisItem.Codigo & "   ·   Versión vigente V" & ThisItem.VersionActual', 10, "RGBA(12, 59, 94, 1)", "Semibold",
                 X="86", Y="12", Width=f"{W} * 0.34 - 86", Height="24", OnSelect=sel))
    t.append(lbl("lblNombreGalEnt", "ThisItem.Title", 14, "RGBA(12, 59, 94, 1)", "Bold", X="20", Y="42", Width=f"{W} * 0.34 - 20", Height="28", OnSelect=sel))
    t.append(lbl("lblCategoriaGalEnt", 'ThisItem.Categoria.Value & If(IsBlank(ThisItem.Proyecto), "", "   ·   " & ThisItem.Proyecto)', 10, "RGBA(39, 113, 194, 1)",
                 X="20", Y="72", Width=f"{W} * 0.34 - 20", Height="22", OnSelect=sel))
    t.append(lbl("lblDescGalEnt", 'Coalesce(ThisItem.Descripcion, "Sin descripción.")', 10, GRIS_T, X="20", Y="96", Width=f"{W} * 0.34 - 20", Height="44",
                 VerticalAlign="VerticalAlign.Top", OnSelect=sel))
    x2, w2 = f"{W} * 0.35", f"{W} * 0.30"
    t.append(lbl("lblMovTitGalEnt", '"MOVIMIENTO"', 9, GRIS_T, "Bold", X=x2, Y="8", Width=w2, Height="20", OnSelect=sel))
    t.append(lbl("lblEnviadoGalEnt", '"Enviado por: " & Coalesce(ThisItem.EnviadoPorNombre, ThisItem.EncargadoNombre)', 10, TEXTO, X=x2, Y="28", Width=w2, Height="22", OnSelect=sel))
    t.append(lbl("lblRecibidoGalEnt", '"Recibido por: " & If(IsBlank(ThisItem.ResponsableActualNombres), "—", ThisItem.ResponsableActualNombres)', 10, AZUL_T, "Semibold",
                 X=x2, Y="50", Width=w2, Height="22", OnSelect=sel))
    t.append(lbl("lblMotivoGalEnt", '"Motivo: " & Coalesce(ThisItem.ComentarioEstado, "—")', 10, TEXTO, X=x2, Y="72", Width=w2, Height="44",
                 VerticalAlign="VerticalAlign.Top", OnSelect=sel, Tooltip='Coalesce(ThisItem.ComentarioEstado, "")'))
    t.append(lbl("lblDesdeGalEnt", '"Desde " & Text(Coalesce(ThisItem.FechaEstado, ThisItem.Modified), "dd/mm/yyyy hh:mm") & "   ·   " & DateDiff(Coalesce(ThisItem.FechaEstado, ThisItem.Modified), Now(), TimeUnit.Days) & " día(s) en este estado"',
                 9, GRIS_T, X=x2, Y="118", Width=w2, Height="22", OnSelect=sel))
    x3, w3 = f"{W} * 0.66", f"{W} * 0.185"
    t.append(lbl("lblPartTitGalEnt", '"PARTICIPANTES"', 9, GRIS_T, "Bold", X=x3, Y="8", Width=w3, Height="20", OnSelect=sel))
    t.append(lbl("lblRespGalEnt", '"Responsable: " & ThisItem.EncargadoNombre & " (" & ThisItem.EncargadoSeccion.Value & ")"', 10, TEXTO, X=x3, Y="28", Width=w3, Height="22", OnSelect=sel))
    t.append(lbl("lblSupGalEnt", '"Supervisor: " & ThisItem.SupervisorNombre & " (" & ThisItem.SupervisorSeccion.Value & ")"', 10, TEXTO, X=x3, Y="50", Width=w3, Height="22", OnSelect=sel))
    t.append(lbl("lblEdGalEnt", '"Editores: " & If(IsBlank(ThisItem.EditoresNombres), "—", ThisItem.EditoresNombres)', 10, TEXTO, X=x3, Y="72", Width=w3, Height="22",
                 OnSelect=sel, Tooltip='Coalesce(ThisItem.EditoresNombres, "")'))
    t.append(lbl("lblGerGalEnt", '"Gerente: " & If(IsBlank(ThisItem.GerenteNombre), "—", ThisItem.GerenteNombre & " (" & ThisItem.GerenteSeccion.Value & ")")', 10, TEXTO,
                 X=x3, Y="94", Width=w3, Height="22", OnSelect=sel))
    x4, w4 = f"{W} * 0.85", f"{W} * 0.15 - 14"
    t.append(lbl("lblEstadoGalEnt", f'ThisItem.Estado.Value & If(ThisItem.NivelRevision.Value = "Gerencia" && ThisItem.Estado.Value in {REV}, " (gerencia)", "")', 10, BLANCO, "Bold",
                 Align="Align.Center", Fill=color_estado("ThisItem.Estado.Value"), X=x4, Y="8", Width=w4, Height="30", OnSelect=sel))
    t.append(lbl("lblTurnoGalEnt", f'If({YO} in ThisItem.ResponsableActualEmails, If(ThisItem.Estado.Value in {REV}, "Le toca: revisar", "Le toca: editar o enviar"), "")',
                 10, ROJO, "Semibold", Align="Align.Center", X=x4, Y="40", Width=w4, Height="22", OnSelect=sel))
    t.append(btn("btnAbrirGalEnt", '"Abrir"', "Set(varEnt, ThisItem);\nNavigate(scrDetalleEnt, ScreenTransition.Fade)", X=x4, Y="66", Width=w4, Height="34",
                 Tooltip='"Ver el detalle, las versiones, los comentarios y las acciones"'))
    t.append(btn("btnArchivoGalEnt", '"Archivo vigente"', "Launch(ThisItem.ArchivoURL)", primario=False, X=x4, Y="106", Width=w4, Height="30",
                 DisplayMode="If(IsBlank(ThisItem.ArchivoURL), DisplayMode.Disabled, DisplayMode.Edit)", Tooltip='"Abrir el archivo vigente: " & ThisItem.ArchivoNombre', size="10"))
    t.append(C("sepGalEnt", "Rectangle@2.3.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": BLANCO, "Height": "4", "Width": W, "Y": "Parent.TemplateHeight - Self.Height"}))
    return C("galEntregablesEnt", "Gallery@2.15.0", {
        "BorderColor": "RGBA(0, 0, 0, 0)", "Fill": BLANCO, "Items": ITEMS, "LayoutMinHeight": "200",
        "TemplateFill": color_estado("ThisItem.Estado.Value", "0.08"), "TemplatePadding": "6", "TemplateSize": "150"},
        t, variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")


def popup_comentarios():
    leido = '{LeidoPor: If(IsBlank(c.LeidoPor), ";", c.LeidoPor) & varYo & ";"}'
    fila = []
    fila.append(lbl("lblComDeGalEnt", '"De " & ThisItem.AutorNombre & "   ·   " & Text(ThisItem.Created, "dd/mm/yyyy hh:mm") & "   ·   " & ThisItem.Codigo & " - " & LookUp(ENTentregables, ID = ThisItem.EntregableID, Title)',
                    10, AZUL_T, "Semibold", X="12", Y="6", Width="Parent.TemplateWidth - 24", Height="22"))
    fila.append(lbl("lblComTextoGalEnt", "ThisItem.Comentario", 11, TEXTO, X="12", Y="30", Width="Parent.TemplateWidth - 24", Height="50",
                    VerticalAlign="VerticalAlign.Top", Tooltip="ThisItem.Comentario"))
    fila.append(btn("btnComVerGalEnt", '"Ver entregable"', "Set(varEnt, LookUp(ENTentregables, ID = ThisItem.EntregableID));\nSet(verComNuevosEnt, false);\nNavigate(scrDetalleEnt, ScreenTransition.Fade)",
                    X="12", Y="84", Width="150", Height="30", size="10"))
    fila.append(btn("btnComLeidoGalEnt", '"Marcar como leído"', "With(\n    {c: ThisItem},\n    Patch(ENTcomentarios, LookUp(ENTcomentarios, ID = c.ID), " + leido + ");\n    Remove(colComNuevosEnt, c)\n)",
                    primario=False, X="172", Y="84", Width="170", Height="30", size="10"))
    fila.append(C("sepComGalEnt", "Rectangle@2.3.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": "RGBA(225, 225, 225, 1)", "Height": "1", "Width": "Parent.TemplateWidth", "Y": "Parent.TemplateHeight - 1"}))
    gal = C("galComNuevosEnt", "Gallery@2.15.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": BLANCO, "Items": "colComNuevosEnt", "TemplatePadding": "0", "TemplateSize": "122",
                                                   "LayoutMinHeight": "120"}, fila, variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")
    todos = "ForAll(\n    colComNuevosEnt As c,\n    Patch(ENTcomentarios, LookUp(ENTcomentarios, ID = c.ID), " + leido + ")\n);\nClear(colComNuevosEnt);\nSet(verComNuevosEnt, false)"
    return cnt("ctnComNuevosEnt", [
        cnt("ctnComTitEnt", [
            lbl("lblComTitEnt", '"Comentarios nuevos para usted (" & CountRows(colComNuevosEnt) & ")"', 15, AZUL_T, "Bold", FillPortions="1", Height="40"),
            C("icoCerrarComEnt", "Classic/Icon@2.5.0", {"Color": AZUL, "Height": "36", "Width": "36", "Icon": "Icon.Cancel", "OnSelect": "Set(verComNuevosEnt, false)", "Tooltip": '"Cerrar"'}),
        ], dir="Horizontal", radio=0, FillPortions="0", Height="44", align="LayoutAlignItems.Center"),
        lbl("lblComAyudaEnt", '"Se dejaron en la aplicación para usted. Ábralos desde el entregable o márquelos como leídos; seguirán disponibles en el detalle de cada entregable."',
            10, GRIS_T, AutoHeight="true", Height="40"),
        gal,
        cnt("ctnComBotEnt", [
            btn("btnComTodosEnt", '"Marcar todos como leídos"', todos, primario=False, ancho=220),
            btn("btnComCerrarEnt", '"Cerrar"', "Set(verComNuevosEnt, false)", ancho=120),
        ], dir="Horizontal", radio=0, gap=10, FillPortions="0", Height="44", align="LayoutAlignItems.Center", LayoutJustifyContent="LayoutJustifyContent.End"),
    ], fill=BLANCO, pad=16, gap=8, Visible="verComNuevosEnt", Width="780", Height="560",
        X="(Parent.Width - Self.Width) / 2", Y="(Parent.Height - Self.Height) / 2", BorderColor=AZUL, BorderThickness="2",
        DropShadow="DropShadow.Bold")


def generar():
    barra = cnt("ctnBarraInicioEnt", [
        lbl("lblBienvenidaEnt", '"Hola, " & varYoNombre & ".   Tiene " & CountRows(Filter(ENTentregables, ' + VISTAS[0][1] + ')) & " entregable(s) pendiente(s)."',
            12, AZUL_T, "Semibold", FillPortions="1", Height="40"),
        btn("btnComNuevosEnt", '"Comentarios nuevos (" & CountRows(colComNuevosEnt) & ")"', "Set(verComNuevosEnt, true)", primario=False, ancho=220,
            Visible="CountRows(colComNuevosEnt) > 0", Color=ROJO, borde=ROJO, HoverColor=ROJO),
        btn("btnActualizarEnt", '"Actualizar"', "Refresh(ENTentregables);\nRefresh(ENTcomentarios)", primario=False, ancho=120),
        btn("btnNuevoEnt", '"Nuevo entregable"', "Navigate(scrCrearEnt, ScreenTransition.Fade)", ancho=180,
            Tooltip='"Registrar un entregable: archivo, supervisor y editores"'),
    ], dir="Horizontal", fill=BLANCO, pad=10, gap=10, FillPortions="0", Height="60", align="LayoutAlignItems.Center")
    vistas = cnt("ctnVistasEnt", [tab(i + 1, v, f) for i, (v, f) in enumerate(VISTAS)],
                 dir="Horizontal", fill=BLANCO, pad=8, gap=8, FillPortions="0", Height="52", align="LayoutAlignItems.Center")
    filtros = cnt("ctnFiltrosEnt", [
        txt("txtBuscarEnt", '"Buscar por nombre, código, descripción, proyecto o persona"', FillPortions="3"),
        cmb("cmbCategoriaEnt", opciones([c for c, _ in CATEGORIAS]), ["Value"], '"Categoría"', FillPortions="2"),
        cmb("cmbEstadoEnt", opciones(ESTADOS), ["Value"], '"Estado"', FillPortions="2"),
        cmb("cmbSeccionEnt", opciones(SECCIONES), ["Value"], '"Sección"', FillPortions="1"),
        btn("btnLimpiarEnt", '"Limpiar filtros"', "Reset(txtBuscarEnt);\nReset(cmbCategoriaEnt);\nReset(cmbEstadoEnt);\nReset(cmbSeccionEnt)", primario=False, ancho=140),
    ], dir="Horizontal", fill=BLANCO, pad=8, gap=8, FillPortions="0", Height="54", align="LayoutAlignItems.Center")
    lista = cnt("ctnListaEnt", [
        lbl("lblSinResultadosEnt", 'If(varVistaEnt = "Mis pendientes", "No tiene entregables pendientes. Use las otras vistas para ver los demás.", "No hay entregables que coincidan con la vista y los filtros.")',
            12, GRIS_T, "Semibold", Align="Align.Center", Height="60", Visible="IsEmpty(galEntregablesEnt.AllItems)"),
        tarjeta(),
    ], fill=BLANCO, pad=8)
    raiz = cnt("ctnRaizInicioEnt", [cabecera("InicioEnt", '"Gestión de Entregables - Vista general"'), barra, vistas, filtros, lista],
               fill=FONDO, radio=0, pad=12, gap=10, Height="Parent.Height", Width="Parent.Width")
    return pantalla("scrInicioEnt", {"Fill": FONDO, "LoadingSpinnerColor": "RGBA(0, 120, 212, 1)", "OnVisible": ON_VISIBLE},
                    [raiz, rect_overlay("rectComNuevosEnt", "verComNuevosEnt"), popup_comentarios()])
