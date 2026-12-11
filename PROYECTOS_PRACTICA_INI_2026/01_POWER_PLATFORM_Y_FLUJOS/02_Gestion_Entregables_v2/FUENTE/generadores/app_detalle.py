"""scrDetalleEnt v2: detalle, acciones por rol y estado, comentarios, versiones, equipo e historial."""
from pa import *

SECC = opciones(SECCIONES)
REV = '["Pendiente de revisión", "En revisión"]'
EDI = '["En edición", "Con observaciones"]'
PERSONAS = "Office365Users.SearchUser({searchTerm: Self.SearchText, top: 25})"

ROL = """Set(
    varRolEnt,
    With(
        {yo: ";" & varYo & ";", e: varEnt},
        {
            resp: e.EncargadoEmail = varYo,
            editor: yo in e.EditoresEmails,
            sup: e.SupervisorEmail = varYo,
            ger: !IsBlank(e.GerenteEmail) && e.GerenteEmail = varYo,
            turno: yo in e.ResponsableActualEmails,
            revisor: yo in e.ResponsableActualEmails && e.Estado.Value in """ + REV + """,
            edicion: e.Estado.Value in """ + EDI + """,
            abierto: !(e.Estado.Value in ["Completado", "Anulado"]),
            participa: e.EncargadoEmail = varYo || yo in e.EditoresEmails || e.SupervisorEmail = varYo || e.GerenteEmail = varYo || yo in e.InformadosEmails
        }
    )
)"""
RECARGAR = "Set(varEnt, LookUp(ENTentregables, ID = varEnt.ID));\n" + ROL

ON_VISIBLE = """Set(varYo, Lower(User().Email));
Set(varYoNombre, User().FullName);
Set(varEsAdmin, !IsBlank(LookUp(ENTencargados, Email = varYo && Rol.Value = "Admin" && Activo = true)));
Refresh(ENTentregables);
Refresh(ENTencargados);
Refresh(ENTversiones);
Refresh(ENTcomentarios);
Refresh(ENThistorial);
""" + RECARGAR + """;
// Si quien debe revisar lo abre, pasa de "Pendiente de revisión" a "En revisión" (se avisa al equipo).
If(
    varEnt.Estado.Value = "Pendiente de revisión" && varRolEnt.turno,
    Patch(ENTentregables, LookUp(ENTentregables, ID = varEnt.ID), {Estado: {Value: "En revisión"}, FechaEstado: Now(), UltimoCambioPor: varYo});
    """ + RECARGAR.replace("\n", "\n    ") + """
);
// Los comentarios para mí de este entregable quedan como leídos.
ForAll(
    Filter(ENTcomentarios, EntregableID = varEnt.ID && (";" & varYo & ";") in DestinatariosEmails && !((";" & varYo & ";") in Coalesce(LeidoPor, ""))) As c,
    Patch(ENTcomentarios, LookUp(ENTcomentarios, ID = c.ID), {LeidoPor: If(IsBlank(c.LeidoPor), ";", c.LeidoPor) & varYo & ";"})
);
RemoveIf(colComNuevosEnt, EntregableID = varEnt.ID);
Set(varPopDet, "");
Set(varTabDet, "Comentarios");
Set(verCargandoDet, false);
Set(varTimerVerDet, false)"""

CERRAR = "Set(varPopDet, \"\");\n" + RECARGAR

# ---------------------------------------------------------------- acciones (texto Power Fx)
def enviar(mensaje, ger):
    return f"""With(
    {{e: LookUp(ENTentregables, ID = varEnt.ID), ger: {ger}}},
    Patch(
        ENTentregables,
        e,
        {{
            Estado: {{Value: "Pendiente de revisión"}},
            NivelRevision: {{Value: If(ger, "Gerencia", "Supervisor")}},
            ResponsableActualEmails: ";" & If(ger, e.GerenteEmail, e.SupervisorEmail) & ";",
            ResponsableActualNombres: If(ger, e.GerenteNombre, e.SupervisorNombre),
            EnviadoPorEmail: varYo,
            EnviadoPorNombre: varYoNombre,
            FechaEstado: Now(),
            FechaEnvioRevision: Now(),
            ComentarioEstado: {mensaje},
            UltimoCambioPor: varYo
        }}
    )
)"""

ACT_ENVIAR = enviar('If(IsBlank(Trim(txtPopDet.Text)), "Enviado a revisión (versión V" & e.VersionActual & ").", Trim(txtPopDet.Text))',
                    "varDestinoGerDet && !IsBlank(varEnt.GerenteEmail)") + """;
""" + CERRAR + """;
Notify("Entregable enviado a revisión.", NotificationType.Success)"""

ACT_APROBAR = """With(
    {e: LookUp(ENTentregables, ID = varEnt.ID)},
    Patch(
        ENTentregables,
        e,
        {
            Estado: {Value: "Completado"},
            ResponsableActualEmails: "",
            ResponsableActualNombres: "",
            EnviadoPorEmail: varYo,
            EnviadoPorNombre: varYoNombre,
            FechaEstado: Now(),
            FechaAprobacion: Now(),
            ComentarioEstado: If(IsBlank(Trim(txtPopDet.Text)), "Aprobado por " & varYoNombre & If(e.NivelRevision.Value = "Gerencia", " (gerencia).", " (supervisor)."), Trim(txtPopDet.Text)),
            UltimoCambioPor: varYo
        }
    )
);
""" + CERRAR + """;
Notify("Entregable aprobado y completado.", NotificationType.Success)"""

EQ_EMAILS = '";" & e.EncargadoEmail & ";" & If(IsBlank(e.EditoresEmails), "", Mid(e.EditoresEmails, 2))'
EQ_NOMBRES = 'e.EncargadoNombre & If(IsBlank(e.EditoresNombres), "", ", " & e.EditoresNombres)'
ACT_RECHAZAR = """If(
    IsBlank(Trim(txtPopDet.Text)),
    Notify("Escriba las observaciones para el equipo.", NotificationType.Error),
    With(
        {e: LookUp(ENTentregables, ID = varEnt.ID)},
        Patch(
            ENTentregables,
            e,
            {
                Estado: {Value: "Con observaciones"},
                ResponsableActualEmails: """ + EQ_EMAILS + """,
                ResponsableActualNombres: """ + EQ_NOMBRES + """,
                EnviadoPorEmail: varYo,
                EnviadoPorNombre: varYoNombre,
                FechaEstado: Now(),
                ComentarioEstado: Trim(txtPopDet.Text),
                UltimoCambioPor: varYo
            }
        )
    );
    """ + CERRAR.replace("\n", "\n    ") + """;
    Notify("Entregable devuelto con observaciones al equipo.", NotificationType.Success)
)"""

PERSONA_OK = """IsBlank(p.Mail),
        Notify("Elija la persona.", NotificationType.Error),
        IsBlank(s),
        Notify("Elija la sección de la persona.", NotificationType.Error),"""

ACT_GERENCIA = """With(
    {p: cmbPersonaPopDet.Selected, s: cmbSeccionPopDet.Selected.Value, e: LookUp(ENTentregables, ID = varEnt.ID)},
    If(
        """ + PERSONA_OK + """
        Lower(p.Mail) = varYo,
        Notify("Elija a otra persona como gerente.", NotificationType.Error),
        Patch(
            ENTentregables,
            e,
            {
                GerenteEmail: Lower(p.Mail),
                GerenteNombre: p.DisplayName,
                GerenteSeccion: {Value: s},
                NivelRevision: {Value: "Gerencia"},
                Estado: {Value: "Pendiente de revisión"},
                ResponsableActualEmails: ";" & Lower(p.Mail) & ";",
                ResponsableActualNombres: p.DisplayName,
                EnviadoPorEmail: varYo,
                EnviadoPorNombre: varYoNombre,
                FechaEstado: Now(),
                ComentarioEstado: If(IsBlank(Trim(txtPopDet.Text)), "Enviado a gerencia para su aprobación.", Trim(txtPopDet.Text)),
                UltimoCambioPor: varYo
            }
        );
        Patch(
            ENTencargados,
            Defaults(ENTencargados),
            {Title: p.DisplayName, Email: Lower(p.Mail), Rol: {Value: "Gerente"}, Seccion: {Value: s}, EntregableID: e.ID, Activo: true, NotificarAlta: false, AgregadoPor: varYo}
        );
        """ + CERRAR.replace("\n", "\n        ") + """;
        Notify("Enviado a gerencia: " & p.DisplayName & " recibirá el aviso.", NotificationType.Success)
    )
)"""

ACT_INFORMAR = """With(
    {p: cmbPersonaPopDet.Selected, s: cmbSeccionPopDet.Selected.Value, e: LookUp(ENTentregables, ID = varEnt.ID)},
    If(
        """ + PERSONA_OK + """
        (";" & Lower(p.Mail) & ";") in e.InformadosEmails,
        Notify("Esa persona ya fue informada.", NotificationType.Warning),
        Patch(ENTentregables, e, {InformadosEmails: If(IsBlank(e.InformadosEmails), ";", e.InformadosEmails) & Lower(p.Mail) & ";", UltimoCambioPor: varYo});
        Patch(
            ENTencargados,
            Defaults(ENTencargados),
            {Title: p.DisplayName, Email: Lower(p.Mail), Rol: {Value: "Informado"}, Seccion: {Value: s}, EntregableID: e.ID, Activo: true, NotificarAlta: true, AgregadoPor: varYo}
        );
        If(
            !IsBlank(Trim(txtPopDet.Text)),
            Patch(
                ENTcomentarios,
                Defaults(ENTcomentarios),
                {
                    Title: Left(Trim(txtPopDet.Text), 80),
                    EntregableID: e.ID,
                    Codigo: e.Codigo,
                    Comentario: Trim(txtPopDet.Text),
                    AutorEmail: varYo,
                    AutorNombre: varYoNombre,
                    DestinatariosEmails: ";" & Lower(p.Mail) & ";",
                    DestinatariosNombres: p.DisplayName,
                    Modo: {Value: "En la app"},
                    LeidoPor: "",
                    VersionArchivo: e.VersionActual,
                    EstadoEntregable: e.Estado.Value
                }
            )
        );
        """ + CERRAR.replace("\n", "\n        ") + """;
        Notify("Se informó a " & p.DisplayName & " por correo; podrá consultar el entregable.", NotificationType.Success)
    )
)"""

# Recalcula editores, informados y (si está en edición) quién debe actuar, a partir de ENTencargados.
ACT_EQUIPO = """With(
    {
        e2: LookUp(ENTentregables, ID = varEnt.ID),
        eds: Filter(ENTencargados, EntregableID = varEnt.ID && Rol.Value = "Editor" && Activo = true),
        infs: Filter(ENTencargados, EntregableID = varEnt.ID && Rol.Value = "Informado" && Activo = true)
    },
    Patch(
        ENTentregables,
        e2,
        {
            EditoresEmails: If(IsEmpty(eds), "", ";" & Concat(eds, Email & ";")),
            EditoresNombres: Concat(eds, Title, ", "),
            InformadosEmails: If(IsEmpty(infs), "", ";" & Concat(infs, Email & ";")),
            ResponsableActualEmails: If(e2.Estado.Value in """ + EDI + """, ";" & e2.EncargadoEmail & ";" & Concat(eds, Email & ";"), e2.ResponsableActualEmails),
            ResponsableActualNombres: If(e2.Estado.Value in """ + EDI + """, e2.EncargadoNombre & If(IsEmpty(eds), "", ", " & Concat(eds, Title, ", ")), e2.ResponsableActualNombres),
            UltimoCambioPor: varYo
        }
    )
)"""

ACT_EDITOR = """With(
    {p: cmbPersonaPopDet.Selected, s: cmbSeccionPopDet.Selected.Value, e: LookUp(ENTentregables, ID = varEnt.ID)},
    If(
        """ + PERSONA_OK + """
        Lower(p.Mail) = e.EncargadoEmail,
        Notify("Esa persona es el responsable del entregable.", NotificationType.Warning),
        Lower(p.Mail) = e.SupervisorEmail,
        Notify("Esa persona es el supervisor.", NotificationType.Warning),
        (";" & Lower(p.Mail) & ";") in e.EditoresEmails,
        Notify("Esa persona ya es editor.", NotificationType.Warning),
        Patch(
            ENTencargados,
            Defaults(ENTencargados),
            {Title: p.DisplayName, Email: Lower(p.Mail), Rol: {Value: "Editor"}, Seccion: {Value: s}, EntregableID: e.ID, Activo: true, NotificarAlta: true, AgregadoPor: varYo}
        );
        """ + ACT_EQUIPO.replace("\n", "\n        ") + """;
        """ + CERRAR.replace("\n", "\n        ") + """;
        Notify(p.DisplayName & " fue agregado como editor y recibirá un correo.", NotificationType.Success)
    )
)"""

ACT_SUPERVISOR = """With(
    {p: cmbPersonaPopDet.Selected, s: cmbSeccionPopDet.Selected.Value, e: LookUp(ENTentregables, ID = varEnt.ID)},
    If(
        """ + PERSONA_OK + """
        Lower(p.Mail) = e.EncargadoEmail,
        Notify("El responsable no puede ser su propio supervisor.", NotificationType.Error),
        Lower(p.Mail) = e.SupervisorEmail,
        Notify("Esa persona ya es el supervisor.", NotificationType.Warning),
        ForAll(
            Filter(ENTencargados, EntregableID = e.ID && Rol.Value = "Supervisor" && Activo = true) As x,
            Patch(ENTencargados, LookUp(ENTencargados, ID = x.ID), {Activo: false})
        );
        Patch(
            ENTencargados,
            Defaults(ENTencargados),
            {Title: p.DisplayName, Email: Lower(p.Mail), Rol: {Value: "Supervisor"}, Seccion: {Value: s}, EntregableID: e.ID, Activo: true, NotificarAlta: true, AgregadoPor: varYo}
        );
        Patch(
            ENTentregables,
            e,
            {
                SupervisorEmail: Lower(p.Mail),
                SupervisorNombre: p.DisplayName,
                SupervisorSeccion: {Value: s},
                ResponsableActualEmails: If(e.NivelRevision.Value <> "Gerencia" && e.Estado.Value in """ + REV + """, ";" & Lower(p.Mail) & ";", e.ResponsableActualEmails),
                ResponsableActualNombres: If(e.NivelRevision.Value <> "Gerencia" && e.Estado.Value in """ + REV + """, p.DisplayName, e.ResponsableActualNombres),
                UltimoCambioPor: varYo
            }
        );
        """ + CERRAR.replace("\n", "\n        ") + """;
        Notify("Supervisor cambiado a " & p.DisplayName & ".", NotificationType.Success)
    )
)"""

ACT_COMENTARIO = """With(
    {d: Filter(colDestDet, Sel)},
    If(
        IsBlank(Trim(txtPopDet.Text)),
        Notify("Escriba el comentario.", NotificationType.Error),
        IsEmpty(d),
        Notify("Elija al menos un destinatario.", NotificationType.Error),
        Patch(
            ENTcomentarios,
            Defaults(ENTcomentarios),
            {
                Title: Left(Trim(txtPopDet.Text), 80),
                EntregableID: varEnt.ID,
                Codigo: varEnt.Codigo,
                Comentario: Trim(txtPopDet.Text),
                AutorEmail: varYo,
                AutorNombre: varYoNombre,
                DestinatariosEmails: ";" & Concat(d, Email & ";"),
                DestinatariosNombres: Concat(d, Nombre, ", "),
                Modo: {Value: varModoComDet},
                LeidoPor: "",
                VersionArchivo: varEnt.VersionActual,
                EstadoEntregable: varEnt.Estado.Value
            }
        );
        Set(varPopDet, "");
        Set(varTabDet, "Comentarios");
        Notify(
            If(
                varModoComDet = "Correo prioridad alta",
                "Comentario guardado: se enviará por correo con prioridad alta en menos de un minuto.",
                "Comentario guardado: lo verán al entrar a la aplicación."
            ),
            NotificationType.Success
        )
    )
)"""

ACT_ANULAR = """If(
    IsBlank(Trim(txtPopDet.Text)),
    Notify("Escriba el motivo de la anulación.", NotificationType.Error),
    Patch(
        ENTentregables,
        LookUp(ENTentregables, ID = varEnt.ID),
        {
            Estado: {Value: "Anulado"},
            ResponsableActualEmails: "",
            ResponsableActualNombres: "",
            EnviadoPorEmail: varYo,
            EnviadoPorNombre: varYoNombre,
            FechaEstado: Now(),
            ComentarioEstado: Trim(txtPopDet.Text),
            UltimoCambioPor: varYo
        }
    );
    """ + CERRAR.replace("\n", "\n    ") + """;
    Notify("Entregable anulado.", NotificationType.Success)
)"""

ACT_VERSION = """If(
    CountRows(dcvVersionDet.Attachments) <> 1,
    Notify("Adjunte un único archivo.", NotificationType.Error),
    IsBlank(Trim(txtPopDet.Text)),
    Notify("Escriba el motivo de la nueva versión.", NotificationType.Error),
    Set(verCargandoDet, true);
    Set(varTimerVerDet, false);
    Set(varTimerVerDet, true)
)"""

TIMER_VERSION = """IfError(
    ENTreemplazarArchivo.Run(
        Text(varEnt.ID),
        Trim(txtPopDet.Text),
        varYo,
        varYoNombre,
        "",
        {
            name: First(dcvVersionDet.Attachments).Name,
            contentBytes: First(dcvVersionDet.Attachments).Value
        }
    );
    Refresh(ENTentregables);
    Refresh(ENTversiones);
    If(
        varSubirYEnviarDet && (varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion,
        """ + enviar('"Nueva versión V" & e.VersionActual & ": " & Trim(txtPopDet.Text)',
                     'varEnt.NivelRevision.Value = "Gerencia" && !IsBlank(varEnt.GerenteEmail)').replace("\n", "\n        ") + """
    );
    """ + CERRAR.replace("\n", "\n    ") + """;
    Set(varTabDet, "Versiones");
    Notify(If(varSubirYEnviarDet, "Versión cargada y enviada a revisión.", "Versión cargada."), NotificationType.Success),
    Notify("No fue posible cargar la versión: " & FirstError.Message, NotificationType.Error)
);
Set(varTimerVerDet, false);
Set(verCargandoDet, false)"""

DEST_COMENTARIO = """ClearCollect(
    colDestDet,
    ForAll(
        Distinct(Filter(ENTencargados, EntregableID = varEnt.ID && Activo = true && Email <> varYo), Email) As m,
        {
            Email: m.Value,
            Nombre: LookUp(ENTencargados, EntregableID = varEnt.ID && Activo = true && Email = m.Value, Title),
            Rol: Concat(Filter(ENTencargados, EntregableID = varEnt.ID && Activo = true && Email = m.Value), Rol.Value, ", "),
            Sel: true
        }
    )
)"""

TITULOS = {"version": "Subir nueva versión", "enviar": "Enviar a revisión", "aprobar": "Aprobar y completar", "rechazar": "Devolver con observaciones",
           "gerencia": "Enviar a gerencia", "editor": "Agregar editor", "supervisor": "Cambiar supervisor", "comentario": "Agregar comentario",
           "anular": "Anular entregable"}
AYUDAS = {
    "version": "El archivo se guarda en la carpeta del entregable con la sigla, el nombre y la fecha y hora; la versión anterior se conserva. Se avisa por correo a los participantes.",
    "enviar": "El entregable pasa a Pendiente de revisión y se avisa por correo a quien debe revisarlo.",
    "aprobar": "El entregable queda Completado con la versión vigente y se avisa a todos los participantes.",
    "rechazar": "El entregable vuelve al equipo (responsable y editores) en estado Con observaciones. Las observaciones van en el correo.",
    "gerencia": "Enviar para aprobación: el gerente pasa a ser quien revisa (puede aprobar, devolver o cargar versiones). Solo informar: recibe un correo y puede consultar el entregable, sin cambiar el estado.",
    "editor": "La persona podrá cargar nuevas versiones y enviar el entregable a revisión. Recibirá un correo de aviso.",
    "supervisor": "El nuevo supervisor recibirá un correo. Si el entregable está en revisión del supervisor, pasará a revisarlo el nuevo.",
    "comentario": "Elija a quién va dirigido y cómo llega: en la aplicación (le aparece al entrar) o por correo inmediato con prioridad alta.",
    "anular": "El entregable queda Anulado y sin acciones pendientes; su historial y versiones se conservan.",
}
TEXTOS = {"version": "Motivo de la nueva versión *", "enviar": "Mensaje para quien revisa (opcional)", "aprobar": "Comentario de aprobación (opcional)",
          "rechazar": "Observaciones *", "gerencia": "Mensaje para el gerente (opcional)", "comentario": "Comentario *", "anular": "Motivo de la anulación *"}
CONFIRMAR = {"version": "Subir versión", "enviar": "Enviar a revisión", "aprobar": "Aprobar", "rechazar": "Devolver con observaciones", "gerencia": "Enviar para aprobación",
             "editor": "Agregar editor", "supervisor": "Cambiar supervisor", "comentario": "Guardar comentario", "anular": "Anular"}
ACCIONES = {"version": ACT_VERSION, "enviar": ACT_ENVIAR, "aprobar": ACT_APROBAR, "rechazar": ACT_RECHAZAR, "gerencia": ACT_GERENCIA, "editor": ACT_EDITOR,
            "supervisor": ACT_SUPERVISOR, "comentario": ACT_COMENTARIO, "anular": ACT_ANULAR}


def switch_texto(d, defecto='""'):
    return "Switch(\n    varPopDet,\n" + ",\n".join(f'    "{k}", "{v}"' for k, v in d.items()) + f",\n    {defecto}\n)"


def info_html():
    filas = [("Código", "r.Codigo"), ("Nombre", "r.Title"), ("Categoría", 'r.Categoria.Value & " (" & r.Sigla & ")"'), ("Proyecto", 'Coalesce(r.Proyecto, "—")'),
             ("Descripción", 'Substitute(Coalesce(r.Descripcion, "—"), Char(10), "<br>")'),
             ("Estado", f'"<b>" & r.Estado.Value & If(r.NivelRevision.Value = "Gerencia" && r.Estado.Value in {REV}, " (gerencia)", "") & "</b>"'),
             ("Versión vigente", '"V" & r.VersionActual & " · <a href=""" & r.ArchivoURL & """ target=""_blank"">" & r.ArchivoNombre & "</a>"'),
             ("Responsable", 'r.EncargadoNombre & " (" & r.EncargadoSeccion.Value & ")"'),
             ("Supervisor", 'r.SupervisorNombre & " (" & r.SupervisorSeccion.Value & ")"'),
             ("Editores", 'If(IsBlank(r.EditoresNombres), "—", r.EditoresNombres)'),
             ("Gerente", 'If(IsBlank(r.GerenteNombre), "—", r.GerenteNombre & " (" & r.GerenteSeccion.Value & ")")'),
             ("Informados", 'If(IsBlank(r.InformadosEmails), "—", Substitute(Mid(r.InformadosEmails, 2, Len(r.InformadosEmails) - 2), ";", ", "))'),
             ("Enviado por", 'Coalesce(r.EnviadoPorNombre, "—")'),
             ("Debe actuar", '"<b>" & If(IsBlank(r.ResponsableActualNombres), "—", r.ResponsableActualNombres) & "</b>"'),
             ("Motivo / último comentario", 'Substitute(Coalesce(r.ComentarioEstado, "—"), Char(10), "<br>")'),
             ("En este estado desde", 'Text(Coalesce(r.FechaEstado, r.Modified), "dd/mm/yyyy hh:mm") & " (" & DateDiff(Coalesce(r.FechaEstado, r.Modified), Now(), TimeUnit.Days) & " día(s))"'),
             ("Registrado", 'Text(r.Created, "dd/mm/yyyy hh:mm")'),
             ("Aprobado", 'If(IsBlank(r.FechaAprobacion), "—", Text(r.FechaAprobacion, "dd/mm/yyyy hh:mm"))')]
    cuerpo = " &\n        ".join(f'"<tr><td style=\'padding:6px 8px;border:1px solid #e1e1e1;background:#f3f6f9;width:34%;\'>{k}</td><td style=\'padding:6px 8px;border:1px solid #e1e1e1;\'>" & {v} & "</td></tr>"' for k, v in filas)
    return ("With(\n    {r: varEnt},\n    If(\n        IsBlank(r.ID),\n        \"<i>Sin entregable seleccionado.</i>\",\n"
            "        \"<table style='width:100%;border-collapse:collapse;font-family:Segoe UI;font-size:13px;'>\" &\n        " + cuerpo + " &\n        \"</table>\"\n    )\n)")


COM_HTML = """With(
    {cs: Sort(Filter(ENTcomentarios, EntregableID = varEnt.ID), ID, SortOrder.Descending)},
    If(
        IsEmpty(cs),
        "<div style='font-family:Segoe UI;font-size:13px;color:#605E5C;font-style:italic;'>Todavía no hay comentarios en este entregable.</div>",
        Concat(
            cs,
            "<div style='font-family:Segoe UI;font-size:13px;margin:0 0 10px 0;padding:8px 12px;border-left:4px solid " &
            If(Modo.Value = "Correo prioridad alta", "#C19C00", "#003E6C") & ";background:#F7F9FB;'>" &
            "<b>" & AutorNombre & "</b> <span style='color:#605E5C;'>· " & Text(Created, "dd/mm/yyyy hh:mm") & " · V" & VersionArchivo & " · " &
            If(Modo.Value = "Correo prioridad alta", "enviado por correo (prioridad alta)", "dejado en la aplicación") & "</span><br>" &
            "<span style='color:#605E5C;'>Para: " & DestinatariosNombres & "</span>" &
            "<div style='margin-top:6px;'>" & Substitute(Substitute(Comentario, "<", "&lt;"), Char(10), "<br>") & "</div></div>"
        )
    )
)"""

VER_HTML = '''With(
    {vs: Sort(Filter(ENTversiones, EntregableID = varEnt.ID), Version, SortOrder.Descending)},
    If(
        IsEmpty(vs),
        "<div style='font-family:Segoe UI;font-size:13px;color:#605E5C;font-style:italic;'>Sin versiones registradas.</div>",
        Concat(
            vs,
            "<div style='font-family:Segoe UI;font-size:13px;margin:0 0 8px 0;padding:8px 12px;border-left:4px solid " &
            If(Vigente, "#38761D", "#A19F9D") & ";background:#F7F9FB;'>" &
            "<b>V" & Version & "</b>" & If(Vigente, " <span style='color:#38761D;font-weight:bold;'>(vigente)</span>", "") &
            " · <a href=""" & ArchivoURL & """ target=""_blank"">" & ArchivoNombre & "</a><br>" &
            "<span style='color:#605E5C;'>" & Text(Created, "dd/mm/yyyy hh:mm") & " · " & SubidoPorNombre & " · " & Coalesce(EstadoEntregable, "") & "</span><br>" &
            "Motivo: " & Substitute(Coalesce(Motivo, "—"), "<", "&lt;") & "</div>"
        )
    )
)'''

HIS_HTML = """With(
    {hs: Sort(Filter(ENThistorial, EntregableID = varEnt.ID), ID, SortOrder.Descending)},
    If(
        IsEmpty(hs),
        "<div style='font-family:Segoe UI;font-size:13px;color:#605E5C;font-style:italic;'>Sin movimientos registrados todavía (se registran en menos de un minuto).</div>",
        "<table style='width:100%;border-collapse:collapse;font-family:Segoe UI;font-size:12px;'>" &
        "<tr style='background:#003E6C;color:#FFFFFF;'><th style='padding:6px;text-align:left;'>Fecha</th><th style='padding:6px;text-align:left;'>Por</th><th style='padding:6px;text-align:left;'>Cambio</th><th style='padding:6px;text-align:left;'>Antes</th><th style='padding:6px;text-align:left;'>Después</th></tr>" &
        Concat(
            hs,
            "<tr><td style='padding:6px;border-bottom:1px solid #e1e1e1;white-space:nowrap;'>" & FechaEdicionTexto &
            "</td><td style='padding:6px;border-bottom:1px solid #e1e1e1;'>" & ModificadoPor &
            "</td><td style='padding:6px;border-bottom:1px solid #e1e1e1;'><b>" & ColumnaCambiada &
            "</b></td><td style='padding:6px;border-bottom:1px solid #e1e1e1;color:#605E5C;'>" & Substitute(Coalesce(ValorAnterior, ""), "<", "&lt;") &
            "</td><td style='padding:6px;border-bottom:1px solid #e1e1e1;'>" & Substitute(Coalesce(ValorNuevo, ""), "<", "&lt;") & "</td></tr>"
        ) & "</table>"
    )
)"""


def opcion(nombre, texto, activo, onselect, **p):
    return btn(nombre, texto, onselect, primario=False, Fill=f"If({activo}, {AZUL}, {BLANCO})", Color=f"If({activo}, {BLANCO}, {AZUL})", HoverColor=BLANCO, **p)


def form_version():
    hijos = [
        C("dckVersionDet", "Label@2.5.1", {"AutoHeight": "true", "Color": TEXTO, "Font": "Font.'Segoe UI'", "FontWeight": "FontWeight.Semibold", "Height": "34",
                                           "PaddingLeft": "0", "Text": '"Archivo de la nueva versión"', "Width": "Parent.Width - 60", "Wrap": "false", "Y": "10"}, MetadataKey="FieldName"),
        C("dcvVersionDet", "Attachments@2.3.0", {
            "AddAttachmentText": '"Adjuntar archivo"', "BorderColor": "If(IsBlank(Parent.Error), Parent.BorderColor, Color.Red)", "BorderStyle": "BorderStyle.None",
            "Color": TEXTO, "DisplayMode": "Parent.DisplayMode", "Fill": FONDO, "Font": "Font.'Segoe UI'", "Height": "120", "ItemColor": BLANCO,
            "ItemFill": "RGBA(0, 120, 212, 1)", "Items": "Parent.Default", "MaxAttachmentSize": "64", "MaxAttachments": "1",
            "MaxAttachmentsText": '"Solo se permite un archivo por versión."', "NoAttachmentsColor": "RGBA(161, 159, 157, 1)",
            "NoAttachmentsText": '"No ha adjuntado el archivo."', "PaddingBottom": "5", "PaddingLeft": "5", "PaddingRight": "5", "PaddingTop": "5",
            "Tooltip": "Parent.DisplayName", "Width": "Parent.Width", "Y": "dckVersionDet.Y + dckVersionDet.Height + 5"}, MetadataKey="FieldValue"),
        C("dceVersionDet", "Label@2.5.1", {"AutoHeight": "true", "Color": "RGBA(168, 0, 0, 1)", "Font": "Font.'Segoe UI'", "Height": "10", "Live": "Live.Assertive",
                                           "PaddingBottom": "0", "PaddingLeft": "0", "PaddingRight": "0", "PaddingTop": "0", "Text": "Parent.Error",
                                           "Visible": "Parent.DisplayMode=DisplayMode.Edit", "Width": "Parent.Width - 60", "X": "30", "Y": "dcvVersionDet.Y + dcvVersionDet.Height"},
          MetadataKey="ErrorMessage"),
        C("dcsVersionDet", "Label@2.5.1", {"Align": "Align.Center", "Font": "Font.'Segoe UI'", "Height": "dckVersionDet.Height", "Text": '"*"',
                                           "Visible": "And(Parent.Required, Parent.DisplayMode=DisplayMode.Edit)", "Width": "30", "Wrap": "false", "Y": "dckVersionDet.Y"},
          MetadataKey="FieldRequired"),
    ]
    dc = C("dcVersionDet", "TypedDataCard@1.0.7", {"BorderColor": FONDO, "DataField": '"{Attachments}"', "Default": "ThisItem.Attachments",
                                                  "DisplayName": "DataSourceInfo([@ENTentregables],DataSourceInfo.DisplayName,Attachments)",
                                                  "Required": "false", "Update": "dcvVersionDet.Attachments", "Width": "Parent.Width", "X": "0", "Y": "0"},
           hijos, variant="ClassicAttachmentsEdit")
    return C("frmVersionDet", "Form@2.4.4", {"BorderColor": FONDO, "DataSource": "ENTentregables", "Visible": 'varPopDet = "version"', "Height": "190"},
             [dc], variant="Classic", Layout="Vertical")


def accion(nombre, texto, visible, onselect, tooltip, primario=True):
    return btn(nombre, texto, onselect, primario=primario, Visible=visible, Height="38", Tooltip=f'"{tooltip}"', Align="Align.Left", PaddingLeft="14")


def generar():
    barra = cnt("ctnBarraDet", [
        C("icoVolverDet", "Classic/Icon@2.5.0", {"Color": "RGBA(0, 120, 212, 1)", "Height": "40", "HoverColor": AZUL_H, "Icon": "Icon.BackArrow",
                                                "OnSelect": "Navigate(scrInicioEnt, ScreenTransition.Fade)", "Tooltip": '"Volver a la vista general"', "Width": "40"}),
        lbl("lblSiglaDet", "varEnt.Sigla", 13, BLANCO, "Bold", Align="Align.Center", Fill=AZUL, Width="64", Height="34"),
        lbl("lblTituloDet", 'varEnt.Codigo & "   ·   " & varEnt.Title', 14, AZUL_T, "Semibold", FillPortions="1", Height="40"),
        lbl("lblEstadoDet", f'varEnt.Estado.Value & If(varEnt.NivelRevision.Value = "Gerencia" && varEnt.Estado.Value in {REV}, " (gerencia)", "")', 11, BLANCO, "Bold",
            Align="Align.Center", Fill=color_estado("varEnt.Estado.Value"), Width="230", Height="34"),
        btn("btnArchivoDet", '"Archivo vigente (V" & varEnt.VersionActual & ")"', "Launch(varEnt.ArchivoURL)", primario=False, ancho=190,
            DisplayMode="If(IsBlank(varEnt.ArchivoURL), DisplayMode.Disabled, DisplayMode.Edit)"),
        btn("btnSharePointDet", '"Ver en SharePoint"',
            'Launch("https://pancanal.sharepoint.com/sites/ENTgestionEntregables/Lists/ENTentregables/DispForm.aspx?ID=" & varEnt.ID)',
            primario=False, ancho=150, Tooltip='"Abrir el registro de este entregable en la lista de SharePoint"',
            DisplayMode="If(IsBlank(varEnt.ID), DisplayMode.Disabled, DisplayMode.Edit)"),
        btn("btnActualizarDet", '"Actualizar"', "Refresh(ENTentregables);\nRefresh(ENTencargados);\nRefresh(ENTversiones);\nRefresh(ENTcomentarios);\nRefresh(ENThistorial);\n" + RECARGAR,
            primario=False, ancho=110),
    ], dir="Horizontal", fill=BLANCO, pad=10, gap=10, FillPortions="0", Height="62", align="LayoutAlignItems.Center")

    turno = lbl("lblTurnoDet", f"""If(
    !varRolEnt.abierto,
    "Proceso cerrado (" & varEnt.Estado.Value & "). Puede consultar el archivo, las versiones, los comentarios y el historial.",
    varRolEnt.revisor,
    "Le corresponde revisar este entregable: apruébelo, devuélvalo con observaciones" & If(varEnt.NivelRevision.Value <> "Gerencia", " o envíelo a gerencia", "") & ".",
    varRolEnt.turno && varRolEnt.edicion,
    "Le corresponde editarlo: cargue una nueva versión si hace falta y envíelo a revisión cuando esté listo.",
    "Debe actuar: " & Coalesce(varEnt.ResponsableActualNombres, "—") & "."
)""", 11, AZUL_T, "Semibold", AutoHeight="true", Height="44", Fill="If(varRolEnt.turno && varRolEnt.abierto, RGBA(255, 244, 206, 1), RGBA(232, 240, 248, 1))",
        PaddingLeft="10", PaddingRight="10", PaddingTop="6", PaddingBottom="6")

    abrir = lambda modo, extra="": (extra + ";\n" if extra else "") + f'Reset(txtPopDet);\nSet(varPopDet, "{modo}")'
    personas = "Reset(cmbPersonaPopDet);\nReset(cmbSeccionPopDet)"
    acciones = cnt("ctnAccionesDet", [
        accion("btnEnviarRevDet", '"Enviar a revisión"', f"(varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion",
               abrir("enviar", 'Set(varDestinoGerDet, varEnt.NivelRevision.Value = "Gerencia" && !IsBlank(varEnt.GerenteEmail))'), "Enviar el entregable a quien debe revisarlo"),
        accion("btnAprobarDet", '"Aprobar y completar"', "varRolEnt.revisor", abrir("aprobar"), "Aprobar la versión vigente y completar el entregable"),
        accion("btnRechazarDet", '"Devolver con observaciones"', "varRolEnt.revisor", abrir("rechazar"), "Devolverlo al equipo con observaciones", primario=False),
        accion("btnGerenciaDet", '"Enviar a gerencia"', 'varRolEnt.revisor && varEnt.NivelRevision.Value <> "Gerencia"', abrir("gerencia", personas),
               "Enviarlo al gerente para aprobación o solo informarle", primario=False),
        accion("btnVersionDet", '"Subir nueva versión"', "varRolEnt.abierto && (((varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion) || varRolEnt.revisor)",
               abrir("version", "ResetForm(frmVersionDet);\nNewForm(frmVersionDet);\nSet(varSubirYEnviarDet, false)"), "Cargar un archivo nuevo; el anterior se conserva", primario=False),
        accion("btnComentarioDet", '"Agregar comentario"', "varRolEnt.participa || varEsAdmin", abrir("comentario", DEST_COMENTARIO + ';\nSet(varModoComDet, "En la app")'),
               "Dejar un comentario en la app o enviarlo por correo de prioridad alta", primario=False),
        accion("btnEditorDet", '"Agregar editor"', "varRolEnt.abierto && (varRolEnt.resp || varRolEnt.sup || varEsAdmin)", abrir("editor", personas),
               "Agregar una persona que trabajará en la edición", primario=False),
        accion("btnSupervisorDet", '"Cambiar supervisor"', "varRolEnt.abierto && (varRolEnt.resp || varEsAdmin)", abrir("supervisor", personas),
               "Asignar otro supervisor", primario=False),
        accion("btnAnularDet", '"Anular entregable"', "varRolEnt.abierto && (varRolEnt.resp || varEsAdmin)", abrir("anular"), "Cancelar el entregable", primario=False),
        lbl("lblSinAccionesDet", '"No participa en este entregable: solo puede consultarlo."', 10, GRIS_T, Visible="!varRolEnt.participa && !varEsAdmin", Height="30"),
    ], radio=0, gap=6, FillPortions="0", LayoutMinHeight="20", AutoHeight="true" if False else None)
    # Alto del contenedor de acciones: suma de botones visibles.
    acciones[list(acciones)[0]]["Properties"]["Height"] = (
        "(If((varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion, 1, 0) + If(varRolEnt.revisor, 2, 0) + "
        "If(varRolEnt.revisor && varEnt.NivelRevision.Value <> \"Gerencia\", 1, 0) + "
        "If(varRolEnt.abierto && (((varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion) || varRolEnt.revisor), 1, 0) + "
        "If(varRolEnt.participa || varEsAdmin, 1, 0) + If(varRolEnt.abierto && (varRolEnt.resp || varRolEnt.sup || varEsAdmin), 1, 0) + "
        "If(varRolEnt.abierto && (varRolEnt.resp || varEsAdmin), 2, 0) + If(!varRolEnt.participa && !varEsAdmin, 1, 0)) * 44")

    izq = cnt("ctnIzqDet", [
        turno,
        lbl("lblAccTitDet", '"Acciones"', 13, AZUL_T, "Semibold", Height="30"),
        acciones,
        lbl("lblInfoTitDet", '"Información del entregable"', 13, AZUL_T, "Semibold", Height="30"),
        C("htmlInfoDet", "HtmlViewer@2.1.0", {"AutoHeight": "true", "HtmlText": info_html(), "Font": "Font.'Segoe UI'", "DisabledBorderColor": "RGBA(161, 159, 157, 1)"}),
    ], fill=BLANCO, pad=14, gap=8, FillPortions="4", LayoutOverflowY="LayoutOverflow.Scroll")

    def tab(nombre, etiqueta, conteo):
        texto = f'"{etiqueta}"' + (f' & " (" & {conteo} & ")"' if conteo else "")
        return opcion(nombre, texto, f'varTabDet = "{etiqueta}"', f'Set(varTabDet, "{etiqueta}")', FillPortions="1", Height="38")

    eq_items = """SortByColumns(
    AddColumns(
        Filter(ENTencargados, EntregableID = varEnt.ID && Activo = true),
        Orden,
        Switch(Rol.Value, "Responsable", 1, "Supervisor", 2, "Gerente", 3, "Editor", 4, "Informado", 5, 9)
    ),
    "Orden",
    SortOrder.Ascending
)"""
    quitar = ("Patch(ENTencargados, LookUp(ENTencargados, ID = ThisItem.ID), {Activo: false});\n" + ACT_EQUIPO + ";\n" + RECARGAR + ";\n"
              'Notify(ThisItem.Title & " ya no participa como " & Lower(ThisItem.Rol.Value) & ".", NotificationType.Success)')
    equipo = C("galEquipoDet", "Gallery@2.15.0", {
        "BorderColor": "RGBA(0, 0, 0, 0)", "Fill": BLANCO, "Items": eq_items, "TemplatePadding": "2", "TemplateSize": "54",
        "Visible": 'varTabDet = "Equipo"', "Height": "Max(CountRows(Self.AllItems), 1) * 58 + 6", "FillPortions": "0"}, [
        lbl("lblRolEqDet", "ThisItem.Rol.Value", 10, BLANCO, "Bold", Align="Align.Center",
            Fill='Switch(ThisItem.Rol.Value, "Responsable", RGBA(0, 62, 108, 1), "Supervisor", RGBA(0, 120, 212, 1), "Gerente", RGBA(92, 45, 145, 1), "Editor", RGBA(191, 144, 0, 1), RGBA(128, 128, 128, 1))',
            X="8", Y="12", Width="110", Height="28"),
        lbl("lblNombreEqDet", 'ThisItem.Title & "  (" & ThisItem.Seccion.Value & ")"', 11, TEXTO, "Semibold", X="128", Y="4", Width="Parent.TemplateWidth - 260", Height="24"),
        lbl("lblCorreoEqDet", 'ThisItem.Email & "   ·   agregado por " & Coalesce(ThisItem.AgregadoPor, "—") & " el " & Text(ThisItem.Created, "dd/mm/yyyy")', 9, GRIS_T,
            X="128", Y="28", Width="Parent.TemplateWidth - 260", Height="20"),
        btn("btnQuitarEqDet", '"Quitar"', quitar, primario=False, Color=ROJO, borde=ROJO, HoverColor=ROJO, size="10",
            Visible='ThisItem.Rol.Value in ["Editor", "Informado"] && varRolEnt.abierto && (varRolEnt.resp || varRolEnt.sup || varEsAdmin)',
            X="Parent.TemplateWidth - 112", Y="11", Width="100", Height="30", Tooltip='"Quitar a esta persona del entregable"'),
        C("sepEqDet", "Rectangle@2.3.0", {"BorderColor": "RGBA(0, 0, 0, 0)", "Fill": "RGBA(230, 230, 230, 1)", "Height": "1", "Width": "Parent.TemplateWidth", "Y": "Parent.TemplateHeight - 1"}),
    ], variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")

    der = cnt("ctnDerDet", [
        cnt("ctnTabsDet", [
            tab("btnTabComDet", "Comentarios", "CountRows(Filter(ENTcomentarios, EntregableID = varEnt.ID))"),
            tab("btnTabVerDet", "Versiones", "CountRows(Filter(ENTversiones, EntregableID = varEnt.ID))"),
            tab("btnTabEqDet", "Equipo", "CountRows(Filter(ENTencargados, EntregableID = varEnt.ID && Activo = true))"),
            tab("btnTabHisDet", "Historial", None),
        ], dir="Horizontal", radio=0, gap=6, FillPortions="0", Height="44", align="LayoutAlignItems.Center"),
        cnt("ctnContDet", [
            C("htmlComDet", "HtmlViewer@2.1.0", {"AutoHeight": "true", "HtmlText": COM_HTML, "Visible": 'varTabDet = "Comentarios"', "Font": "Font.'Segoe UI'"}),
            C("htmlVerDet", "HtmlViewer@2.1.0", {"AutoHeight": "true", "HtmlText": VER_HTML, "Visible": 'varTabDet = "Versiones"', "Font": "Font.'Segoe UI'"}),
            equipo,
            C("htmlHisDet", "HtmlViewer@2.1.0", {"AutoHeight": "true", "HtmlText": HIS_HTML, "Visible": 'varTabDet = "Historial"', "Font": "Font.'Segoe UI'"}),
        ], radio=0, gap=6, LayoutOverflowY="LayoutOverflow.Scroll"),
    ], fill=BLANCO, pad=14, gap=8, FillPortions="6")

    cuerpo = cnt("ctnCuerpoDet", [izq, der], dir="Horizontal", radio=0, gap=12)
    raiz = cnt("ctnRaizDet", [cabecera("Det", '"Gestión de Entregables - Detalle del entregable"'), barra, cuerpo],
               fill=FONDO, radio=0, pad=12, gap=12, Height="Parent.Height", Width="Parent.Width")

    # ---------------- ventana de acciones
    personas_vis = 'varPopDet in ["gerencia", "editor", "supervisor"]'
    dest_gal = C("galDestPopDet", "Gallery@2.15.0", {
        "BorderColor": "RGBA(0, 0, 0, 0)", "Fill": FONDO, "Items": "colDestDet", "TemplatePadding": "2", "TemplateSize": "40", "FillPortions": "0",
        "Height": "Min(Max(CountRows(colDestDet), 1), 5) * 44 + 4", "Visible": 'varPopDet = "comentario"'}, [
        btn("btnSelDestPopDet", 'If(ThisItem.Sel, "✓", "")', "Patch(colDestDet, ThisItem, {Sel: !ThisItem.Sel})", primario=False,
            Fill=f"If(ThisItem.Sel, {AZUL}, {BLANCO})", Color=BLANCO, X="8", Y="5", Width="30", Height="30", Tooltip='"Incluir o quitar"'),
        lbl("lblDestPopDet", 'ThisItem.Nombre & "   ·   " & ThisItem.Rol & "   ·   " & ThisItem.Email', 11, TEXTO, X="48", Y="4", Width="Parent.TemplateWidth - 56", Height="32",
            OnSelect="Patch(colDestDet, ThisItem, {Sel: !ThisItem.Sel})"),
    ], variant="BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0")
    hay_texto = 'varPopDet in ["version", "enviar", "aprobar", "rechazar", "gerencia", "comentario", "anular"]'
    pop = cnt("ctnPopDet", [
        cnt("ctnPopTitDet", [
            lbl("lblPopTituloDet", switch_texto(TITULOS), 15, AZUL_T, "Bold", FillPortions="1", Height="40"),
            C("icoCerrarPopDet", "Classic/Icon@2.5.0", {"Color": AZUL, "Height": "36", "Width": "36", "Icon": "Icon.Cancel", "OnSelect": 'Set(varPopDet, "")', "Tooltip": '"Cerrar sin guardar"'}),
        ], dir="Horizontal", radio=0, FillPortions="0", Height="44", align="LayoutAlignItems.Center"),
        lbl("lblPopAyudaDet", switch_texto(AYUDAS), 10, GRIS_T, AutoHeight="true", Height="40"),
        lbl("lblPopEntDet", '"Entregable: " & varEnt.Codigo & " - " & varEnt.Title & "   ·   versión vigente V" & varEnt.VersionActual', 10, AZUL_T, "Semibold", Height="26"),
        form_version(),
        lbl("lblPersonaPopDet", 'If(varPopDet = "gerencia", "Gerente *", varPopDet = "editor", "Persona que editará *", "Nuevo supervisor *") & "   y su sección *"', 11, TEXTO, "Semibold",
            Height="26", Visible=personas_vis),
        cnt("ctnPersonaPopDet", [
            cmb("cmbPersonaPopDet", PERSONAS, ["DisplayName", "Mail"], '"Escriba el nombre o el correo"', FillPortions="3", Tooltip='"Directorio de Office 365"'),
            cmb("cmbSeccionPopDet", SECC, ["Value"], '"Sección"', FillPortions="1",
                DefaultSelectedItems=f"Filter({SECC}, Value = First(Sort(Filter(ENTencargados, Email = Lower(cmbPersonaPopDet.Selected.Mail) && EntregableID > 0), ID, SortOrder.Descending)).Seccion.Value)"),
        ], dir="Horizontal", radio=0, gap=8, FillPortions="0", Height="40", align="LayoutAlignItems.Center", Visible=personas_vis),
        lbl("lblDestinoPopDet", '"¿A quién se envía?"', 11, TEXTO, "Semibold", Height="26", Visible='varPopDet = "enviar" && !IsBlank(varEnt.GerenteEmail)'),
        cnt("ctnDestinoPopDet", [
            opcion("btnDestSupPopDet", '"Supervisor: " & varEnt.SupervisorNombre', "!varDestinoGerDet", "Set(varDestinoGerDet, false)", FillPortions="1", Height="36"),
            opcion("btnDestGerPopDet", '"Gerente: " & varEnt.GerenteNombre', "varDestinoGerDet", "Set(varDestinoGerDet, true)", FillPortions="1", Height="36"),
        ], dir="Horizontal", radio=0, gap=8, FillPortions="0", Height="40", align="LayoutAlignItems.Center", Visible='varPopDet = "enviar" && !IsBlank(varEnt.GerenteEmail)'),
        lbl("lblModoPopDet", '"¿Cómo llega el comentario?"', 11, TEXTO, "Semibold", Height="26", Visible='varPopDet = "comentario"'),
        cnt("ctnModoPopDet", [
            opcion("btnModoAppPopDet", '"Dejar en la aplicación"', 'varModoComDet = "En la app"', 'Set(varModoComDet, "En la app")', FillPortions="1", Height="36",
                   Tooltip='"La persona lo verá al entrar a la aplicación"'),
            opcion("btnModoCorreoPopDet", '"Enviar correo ahora (prioridad alta)"', 'varModoComDet = "Correo prioridad alta"', 'Set(varModoComDet, "Correo prioridad alta")',
                   FillPortions="1", Height="36", Tooltip='"Se envía de inmediato por correo con prioridad alta"'),
        ], dir="Horizontal", radio=0, gap=8, FillPortions="0", Height="40", align="LayoutAlignItems.Center", Visible='varPopDet = "comentario"'),
        lbl("lblDestTitPopDet", '"Para (toque para incluir o quitar):"', 11, TEXTO, "Semibold", Height="26", Visible='varPopDet = "comentario"'),
        dest_gal,
        cnt("ctnSubirEnviarPopDet", [
            opcion("btnSubirEnviarPopDet", 'If(varSubirYEnviarDet, "✓ ", "") & "Después de subirla, enviar a revisión"', "varSubirYEnviarDet", "Set(varSubirYEnviarDet, !varSubirYEnviarDet)",
                   FillPortions="1", Height="36"),
        ], dir="Horizontal", radio=0, FillPortions="0", Height="40", align="LayoutAlignItems.Center",
            Visible='varPopDet = "version" && (varRolEnt.resp || varRolEnt.editor) && varRolEnt.edicion'),
        lbl("lblTextoPopDet", switch_texto(TEXTOS), 11, TEXTO, "Semibold", Height="26", Visible=hay_texto),
        txt("txtPopDet", '"Escriba aquí"', multi=True, Visible=hay_texto, Height="110"),
        cnt("ctnBotPopDet", [
            btn("btnCancelarPopDet", '"Cancelar"', 'Set(varPopDet, "")', primario=False, ancho=120),
            btn("btnInformarPopDet", '"Solo informar al gerente"', ACT_INFORMAR, primario=False, ancho=220, Visible='varPopDet = "gerencia"',
                Tooltip='"Le llega un correo y puede consultar el entregable; el estado no cambia"'),
            btn("btnConfirmarPopDet", switch_texto(CONFIRMAR, '"Confirmar"'), "Switch(\n    varPopDet,\n" + ",\n".join(
                f'    "{k}",\n    ' + v.replace("\n", "\n    ") for k, v in ACCIONES.items()) + "\n)", ancho=230,
                DisplayMode="If(verCargandoDet, DisplayMode.Disabled, DisplayMode.Edit)",
                Fill=f'If(varPopDet in ["rechazar", "anular"], {ROJO}, {AZUL})', borde=f'If(varPopDet in ["rechazar", "anular"], {ROJO}, {AZUL})'),
        ], dir="Horizontal", radio=0, gap=10, FillPortions="0", Height="46", align="LayoutAlignItems.Center", LayoutJustifyContent="LayoutJustifyContent.End"),
    ], fill=BLANCO, pad=18, gap=6, Visible='!IsBlank(varPopDet)', Width="760", Height="Min(Parent.Height - 40, 700)",
        X="(Parent.Width - Self.Width) / 2", Y="(Parent.Height - Self.Height) / 2", BorderColor=AZUL, BorderThickness="2", DropShadow="DropShadow.Bold",
        LayoutOverflowY="LayoutOverflow.Scroll")

    timer = C("tmrVersionDet", "Timer@2.1.0", {"Duration": "500", "OnTimerEnd": TIMER_VERSION, "Start": "varTimerVerDet", "Visible": "false"})
    cargando = lbl("lblCargandoDet", '"Guardando la nueva versión en el repositorio y avisando a los participantes..."', 15, "RGBA(12, 59, 94, 1)", "Bold",
                   Align="Align.Center", BorderColor="RGBA(12, 59, 94, 1)", BorderThickness="2", Fill=BLANCO, Height="120", Width="460",
                   Visible="verCargandoDet", X="Parent.Width/2-Self.Width/2", Y="Parent.Height/2-Self.Height/2")
    return pantalla("scrDetalleEnt", {"Fill": FONDO, "LoadingSpinnerColor": "RGBA(0, 120, 212, 1)", "OnVisible": ON_VISIBLE},
                    [raiz, rect_overlay("rectPopDet", "!IsBlank(varPopDet) || verCargandoDet"), pop, timer, cargando])
