"""App.OnStart de Entregables v2 (texto para la barra de fórmulas, sin '=' inicial)."""
ONSTART = """// Usuario actual (correo en minúsculas, igual que en las listas) y si es administrador.
Set(varYo, Lower(User().Email));
Set(varYoNombre, User().FullName);
Set(
    varEsAdmin,
    !IsBlank(LookUp(ENTencargados, Email = Lower(User().Email) && Rol.Value = "Admin" && Activo = true))
);

// Vista general: por defecto, solo lo que le toca a cada persona.
Set(varVistaEnt, "Mis pendientes");
Set(varEnt, Blank());
Set(varComVistosEnt, false);
Set(verComNuevosEnt, false);
Clear(colComNuevosEnt);

// Detalle y registro.
Set(varPopDet, "");
Set(varTabDet, "Comentarios");
Set(varModoComDet, "En la app");
Set(varDestinoGerDet, false);
Set(varSubirYEnviarDet, false);
Set(verCargandoDet, false);
Set(varTimerVerDet, false);
Set(verCargandoCrearEnt, false);
Set(verCreadoEnt, false);
Set(varTimerCrearEnt, false);
Set(varEnviarAlCrearEnt, false);
Clear(colEditoresNuevoEnt);
Clear(colDestDet);

// Variables de la versión anterior (pantalla scrUsuariosEnt de proyectos), por si se conserva.
Set(varUsuarioEmail, Lower(User().Email));
Set(varUsuarioCorreo, Lower(User().Email));
Set(varUsuarioNombre, User().FullName);
Set(varEsEncargado, false);
Set(varEsRevisor, false);
Set(varSoloMios, false);
Set(verPopupEstadoEnt, false);
Set(verPopupReemplazoEnt, false);
Set(verPopupRevisorEnt, false);
Set(verCargandoDetalle, false);
Set(verCargandoNuevoEnt, false);
Set(varTimerReemplazoEnt, false);
Set(varRespEquipo, 1);
Set(verOpcionesProyecto, false);
Set(verCargandoProyecto, false);
Set(verCargandoEquipo, false)
"""
