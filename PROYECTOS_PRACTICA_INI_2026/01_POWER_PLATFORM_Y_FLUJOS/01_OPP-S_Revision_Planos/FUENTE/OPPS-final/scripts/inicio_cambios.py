# -*- coding: utf-8 -*-
"""Genera la nueva versión de scrInicio.

Cambios:
  1) OnVisible: roles varEsAdmin / varEsOPPS (cada rol por separado) y, solo para Admin, la colección
     colPersonasAdmin con las personas que crearon proyectos o participan en alguno.
  2) Encabezado: con la vista Admin muestra los contadores de la persona elegida; los contadores de
     "próximas a vencer" y "vencidas" se calculan con la fecha de vencimiento (el flujo diario ya no
     cambia el Estado, que es el que usaban los contadores anteriores y por eso siempre daban 0).
  3) btnActualizarInicio_2 ("Crear nuevo proyecto"): visible solo para integrantes de OPPS.
  4) cmbPersonaAdminInicio (nuevo): combo de personas, visible solo para Admin.
  5) Gallery2: filtro de Admin por persona y orden por fecha de vencimiento (activas primero).
"""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

ORIGEN = "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/scrInicio.pa.yaml"


def construir():
    t = open(ORIGEN, encoding="utf-8").read()
    cambios = []

    # 1) OnVisible: roles del usuario y lista de personas para el filtro de Admin.
    cambios.append((
        "      OnVisible: |-\n"
        "        =If(lblEstadoInicio_1.Visible=true,Set(timerSCRInicio,true));\n"
        "        Set(timerSCRInicio,false);\n"
        "        Set(timerSCRInicio,true);\n"
        "    Children:\n",
        "      OnVisible: |-\n"
        "        =If(lblEstadoInicio_1.Visible=true,Set(timerSCRInicio,true));\n"
        "        Set(timerSCRInicio,false);\n"
        "        Set(timerSCRInicio,true);\n"
        "        // Roles del usuario según OPPSencargados. Un mismo correo puede tener varias filas\n"
        "        // (por ejemplo OPPS y Admin), por eso cada rol se consulta por separado.\n"
        "        Set(\n"
        "            varEsAdmin,\n"
        "            !IsBlank(\n"
        "                LookUp(\n"
        "                    OPPSencargados,\n"
        "                    Email = Lower(User().Email) && Seccion.Value = \"Admin\",\n"
        "                    ID\n"
        "                )\n"
        "            )\n"
        "        );\n"
        "        Set(\n"
        "            varEsOPPS,\n"
        "            !IsBlank(\n"
        "                LookUp(\n"
        "                    OPPSencargados,\n"
        "                    Email = Lower(User().Email) && Seccion.Value = \"OPPS\",\n"
        "                    ID\n"
        "                )\n"
        "            )\n"
        "        );\n"
        "        // Filtro de Admin (cmbPersonaAdminInicio): personas que crearon un proyecto o participan\n"
        "        // en alguno como supervisor OPP-S, especialista OPP-S o encargado INI. Solo para Admin.\n"
        "        If(\n"
        "            varEsAdmin,\n"
        "            ClearCollect(\n"
        "                colPersonasAdmin,\n"
        "                {Correo: \"\", Nombre: \"(Mis proyectos)\"},\n"
        "                {Correo: \"*\", Nombre: \"(Todas las personas)\"}\n"
        "            );\n"
        "            Collect(\n"
        "                colPersonasAdmin,\n"
        "                Sort(\n"
        "                    ForAll(\n"
        "                        Filter(\n"
        "                            Distinct(\n"
        "                                Ungroup(\n"
        "                                    ForAll(\n"
        "                                        OPPSproyectos As p,\n"
        "                                        {\n"
        "                                            Personas: Table(\n"
        "                                                {Correo: Lower(p.'Supervisor_OPPS: Email'.Value)},\n"
        "                                                {Correo: Lower(p.'Encargado_OPPS: Email'.Value)},\n"
        "                                                {Correo: Lower(p.'Encargado_INI: Email'.Value)},\n"
        "                                                {Correo: Lower(p.'Created By'.Email)}\n"
        "                                            )\n"
        "                                        }\n"
        "                                    ),\n"
        "                                    Personas\n"
        "                                ),\n"
        "                                Correo\n"
        "                            ),\n"
        "                            !IsBlank(Value)\n"
        "                        ) As c,\n"
        "                        {\n"
        "                            Correo: c.Value,\n"
        "                            Nombre: Coalesce(\n"
        "                                LookUp(OPPSencargados, Email = c.Value, Encargado.DisplayName),\n"
        "                                LookUp(OPPSproyectos, 'Created By'.Email = c.Value, 'Created By'.DisplayName),\n"
        "                                c.Value\n"
        "                            )\n"
        "                        }\n"
        "                    ),\n"
        "                    Nombre,\n"
        "                    SortOrder.Ascending\n"
        "                )\n"
        "            );\n"
        "            // Si la persona elegida ya no aparece en ningún proyecto, se vuelve a \"(Mis proyectos)\".\n"
        "            If(\n"
        "                !IsBlank(varPersonaAdmin.Correo) &&\n"
        "                IsBlank(LookUp(colPersonasAdmin, Correo = varPersonaAdmin.Correo, Correo)),\n"
        "                Set(varPersonaAdmin, Blank())\n"
        "            ),\n"
        "            // Quien no es Admin nunca queda con un filtro de Admin activo.\n"
        "            Set(varPersonaAdmin, Blank())\n"
        "        )\n"
        "    Children:\n",
    ))

    # 2) Encabezado: vista Admin y contadores por fecha de vencimiento.
    viejo_enc = t[t.index("                        Text: |-\n                          =\"Bienvenido(a) \""):t.index("                  - btnActualizarInicio_1:\n")]
    nuevo_enc = (
        "                        Text: |-\n"
        "                          =With(\n"
        "                              {\n"
        "                                  // Vista Admin: el usuario es Admin y eligió una persona (o \"(Todas las personas)\")\n"
        "                                  // en cmbPersonaAdminInicio. Para los demás usuarios siempre es false.\n"
        "                                  vistaAdmin: varEsAdmin && !IsBlank(varPersonaAdmin.Correo),\n"
        "                                  correo: Lower(User().Email)\n"
        "                              },\n"
        "                              With(\n"
        "                                  {\n"
        "                                      // Plantas no completadas de la persona que se está viendo.\n"
        "                                      activas: Filter(\n"
        "                                          OPPSproyectos,\n"
        "                                          If(\n"
        "                                              vistaAdmin,\n"
        "                                              varPersonaAdmin.Correo = \"*\" ||\n"
        "                                              Lower('Supervisor_OPPS: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                              Lower('Encargado_OPPS: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                              Lower('Encargado_INI: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                              Lower('Created By'.Email) = varPersonaAdmin.Correo,\n"
        "                                              Lower('Supervisor_OPPS: Email'.Value) = correo ||\n"
        "                                              correo in Lower('Encargado_OPPS: Email'.Value) ||\n"
        "                                              Lower('Encargado_INI: Email'.Value) = correo\n"
        "                                          ) &&\n"
        "                                          Estado.Value <> \"Completado\"\n"
        "                                      )\n"
        "                                  },\n"
        "                                  If(\n"
        "                                      vistaAdmin,\n"
        "                                      \"Vista Admin: \" & varPersonaAdmin.Nombre,\n"
        "                                      \"Bienvenido(a) \" & User().FullName\n"
        "                                  ) & \" \"&\" \"&\" \"&\" \"&\" \"&\" \"&\n"
        "                                  \" | Plantas asignadas: \" & CountRows(activas) &\" \"&\" \"&\" \"&\" \"&\" \"&\n"
        "                                  // Próximas a vencer: vencen hoy o dentro de los próximos 7 días.\n"
        "                                  \" | Plantas próximas a vencer: \" &\n"
        "                                  CountRows(\n"
        "                                      Filter(\n"
        "                                          activas,\n"
        "                                          !IsBlank(Fecha_vencimiento) &&\n"
        "                                          DateDiff(Today(), Fecha_vencimiento, TimeUnit.Days) >= 0 &&\n"
        "                                          DateDiff(Today(), Fecha_vencimiento, TimeUnit.Days) <= 7\n"
        "                                      )\n"
        "                                  ) &\" \"&\" \"&\" \"&\" \"&\" \"&\n"
        "                                  // Vencidas: la fecha de vencimiento ya pasó.\n"
        "                                  \" | Plantas vencidas: \" &\n"
        "                                  CountRows(\n"
        "                                      Filter(\n"
        "                                          activas,\n"
        "                                          !IsBlank(Fecha_vencimiento) &&\n"
        "                                          DateDiff(Today(), Fecha_vencimiento, TimeUnit.Days) < 0\n"
        "                                      )\n"
        "                                  )\n"
        "                              )\n"
        "                          )\n"
    )
    cambios.append((viejo_enc, nuevo_enc))

    # 3) Crear nuevo proyecto: solo integrantes de OPPS.
    cambios.append((
        "                        Text: =\"Crear nuevo proyecto\"\n"
        "                        Width: =150\n",
        "                        Text: =\"Crear nuevo proyecto\"\n"
        "                        Visible: |-\n"
        "                          =// Solo integrantes de OPPS (Seccion OPPS en OPPSencargados).\n"
        "                          varEsOPPS\n"
        "                        Width: =150\n",
    ))

    # 4) Combo de Admin, a la derecha de los filtros de estado y año.
    cambios.append((
        "                        Items: |-\n"
        "                          =ForAll(\n"
        "                              Sequence(25, 2026, 1),\n"
        "                              {Value: Text(Value)}\n"
        "                          )\n"
        "                        LayoutMinHeight: =16\n"
        "                        LayoutMinWidth: =16\n"
        "                        SelectMultiple: =false\n"
        "                        Width: =160\n",
        "                        Items: |-\n"
        "                          =ForAll(\n"
        "                              Sequence(25, 2026, 1),\n"
        "                              {Value: Text(Value)}\n"
        "                          )\n"
        "                        LayoutMinHeight: =16\n"
        "                        LayoutMinWidth: =16\n"
        "                        SelectMultiple: =false\n"
        "                        Width: =160\n"
        "                  - cmbPersonaAdminInicio:\n"
        "                      Control: ModernCombobox@1.1.2\n"
        "                      Properties:\n"
        "                        AccessibleLabel: =\"Filtrar proyectos por persona (solo Admin)\"\n"
        "                        DefaultSelectedItems: |-\n"
        "                          =If(\n"
        "                              IsBlank(varPersonaAdmin.Correo),\n"
        "                              Filter(colPersonasAdmin, IsBlank(Correo)),\n"
        "                              Filter(colPersonasAdmin, Correo = varPersonaAdmin.Correo)\n"
        "                          )\n"
        "                        InputTextPlaceholder: =\"Ver proyectos de... (Admin)\"\n"
        "                        IsSearchable: =true\n"
        "                        ItemDisplayText: |-\n"
        "                          =ThisItem.Nombre &\n"
        "                          If(\n"
        "                              IsBlank(ThisItem.Correo) || ThisItem.Correo = \"*\",\n"
        "                              \"\",\n"
        "                              \" (\" & ThisItem.Correo & \")\"\n"
        "                          )\n"
        "                        Items: =colPersonasAdmin\n"
        "                        LayoutMinHeight: =16\n"
        "                        LayoutMinWidth: =16\n"
        "                        OnChange: |-\n"
        "                          =// La elección se guarda: la galería y el encabezado leen varPersonaAdmin.\n"
        "                          Set(varPersonaAdmin, Self.Selected)\n"
        "                        SelectMultiple: =false\n"
        "                        Visible: |-\n"
        "                          =// Solo para usuarios con Seccion Admin en OPPSencargados.\n"
        "                          varEsAdmin\n"
        "                        Width: =260\n",
    ))

    # 5) Galería principal: filtro de Admin y orden por fecha de vencimiento.
    viejo_gal = t[t.index("                              Items: |-\n                                =Sort(\n                                    Filter(\n                                        OPPSproyectos,"):t.index("                              LayoutGridColumnEnd: =17\n")]
    nuevo_gal = (
        "                              Items: |-\n"
        "                                =Sort(\n"
        "                                    Filter(\n"
        "                                        OPPSproyectos,\n"
        "                                        If(\n"
        "                                            varEsAdmin && !IsBlank(varPersonaAdmin.Correo),\n"
        "                                            // Vista Admin (cmbPersonaAdminInicio): proyectos donde la persona elegida es\n"
        "                                            // supervisor OPP-S, especialista OPP-S, encargado INI o creador.\n"
        "                                            // \"(Todas las personas)\" (Correo = \"*\") muestra todos los proyectos.\n"
        "                                            varPersonaAdmin.Correo = \"*\" ||\n"
        "                                            Lower('Supervisor_OPPS: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                            Lower('Encargado_OPPS: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                            Lower('Encargado_INI: Email'.Value) = varPersonaAdmin.Correo ||\n"
        "                                            Lower('Created By'.Email) = varPersonaAdmin.Correo,\n"
        "                                            // Resto de usuarios (y Admin con \"(Mis proyectos)\"): filtro de siempre.\n"
        "                                            Lower('Encargado_INI: Email'.Value) = Lower(User().Email) ||\n"
        "                                            Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) ||\n"
        "                                            Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)\n"
        "                                        ) &&\n"
        "                                        (\n"
        "                                            IsBlank(Combobox2.Selected.Value) ||\n"
        "                                            Estado.Value = Combobox2.Selected.Value\n"
        "                                        ) &&\n"
        "                                        Year(Created) =\n"
        "                                            If(\n"
        "                                                IsBlank(Combobox2_1.Selected.Value),\n"
        "                                                Year(Today()),\n"
        "                                                Value(Combobox2_1.Selected.Value)\n"
        "                                            )\n"
        "                                    ),\n"
        "                                    // Primero las plantas activas y, entre ellas, las que vencen antes.\n"
        "                                    // (Dias_Faltantes es texto: al ordenarlo, \"9\" quedaba después de \"52\").\n"
        "                                    If(Estado.Value = \"Completado\", 1000000, 0) +\n"
        "                                    If(IsBlank(Fecha_vencimiento), 999999, DateDiff(Date(2000, 1, 1), Fecha_vencimiento, TimeUnit.Days)),\n"
        "                                    SortOrder.Ascending\n"
        "                                )\n"
    )
    cambios.append((viejo_gal, nuevo_gal))

    return u.reemplazar(t, cambios, "scrInicio")


if __name__ == "__main__":
    salida = sys.argv[1]
    t = construir()
    doc, ctr, prob = u.validar(t, "inicio")
    prob += u.validar_esquema(doc)
    open(salida, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{salida}: {len(ctr)} controles, {len(prob)} problemas")
    for p in prob:
        print("  -", p)
