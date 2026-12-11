# -*- coding: utf-8 -*-
"""Genera la nueva versión de srcCrear: fecha de vencimiento entre 5 y 21 días (máximo 3 semanas).

Basado en la propuesta del análisis D (sección 1.8), más el envío de la fecha en formato ISO.
"""
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

ORIGEN = "D:/FLUJOS OPPS/backup final/app/pantallas_version_20261026T175905Z/srcCrear.pa.yaml"

DIAS_VIVOS = "{wDias: DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)}"


def construir():
    t = open(ORIGEN, encoding="utf-8").read()
    cambios = []

    # 1) btnGuardarCrear: valida el plazo y envía los días calculados al momento.
    ini = t.index("                        OnSelect: \"=If(\\r\\n    IsBlank(TextInput1.Text) ||")
    fin = t.index("\n", ini) + 1
    cambios.append((
        t[ini:fin],
        "                        OnSelect: |-\n"
        "                          =With(\n"
        "                              {\n"
        "                                  // Días hasta la fecha elegida, calculados al momento (no dependen de OnChange).\n"
        "                                  wDias: DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)\n"
        "                              },\n"
        "                              If(\n"
        "                                  IsBlank(TextInput1.Text) ||\n"
        "                                  IsBlank(TextInput1_1.Text) ||\n"
        "                                  IsBlank(ComboBox1.Selected) ||\n"
        "                                  IsBlank(ComboBox1_1.Selected) ||\n"
        "                                  IsBlank(DatePicker1.SelectedDate) ||\n"
        "                                  IsBlank(ComboBox1_2.Selected) ||\n"
        "                                  CountRows(DataCardValue912.Attachments) = 0,\n"
        "\n"
        "                                  Notify(\n"
        "                                      \"Debe completar todos los campos requeridos antes de continuar.\",\n"
        "                                      NotificationType.Error\n"
        "                                  ),\n"
        "\n"
        "                                  // Plazo permitido: de 5 a 21 días (máximo 3 semanas).\n"
        "                                  wDias < 5 || wDias > 21,\n"
        "\n"
        "                                  Notify(\n"
        "                                      \"La fecha de vencimiento debe estar entre 5 y 21 días (máximo 3 semanas). Elija una fecha entre el \" &\n"
        "                                      Text(DateAdd(Today(), 5, TimeUnit.Days), \"dd/mm/yyyy\") & \" y el \" &\n"
        "                                      Text(DateAdd(Today(), 21, TimeUnit.Days), \"dd/mm/yyyy\") & \".\",\n"
        "                                      NotificationType.Error\n"
        "                                  ),\n"
        "\n"
        "                                  Set(varDiasFaltantes, wDias);\n"
        "\n"
        "                                  Set(\n"
        "                                      varRespFolder,\n"
        "                                      OPPScreateFolderProy.Run(\n"
        "                                          \"new\",\n"
        "                                          TextInput1.Text,\n"
        "                                          TextInput1_1.Text,\n"
        "                                          ComboBox1.Selected.ID,\n"
        "                                          ComboBox1_1.Selected.ID,\n"
        "                                          // Fecha ISO: SharePoint la interpreta igual sin importar el idioma del usuario.\n"
        "                                          Text(DatePicker1.SelectedDate, \"yyyy-mm-dd\"),\n"
        "                                          Text(wDias),\n"
        "                                          ComboBox1_2.Selected.Value\n"
        "                                      )\n"
        "                                  );\n"
        "\n"
        "                                  Set(varRutaFolder, varRespFolder.rutafolder);\n"
        "                                  Set(varIDProy, Value(varRespFolder.idproy));\n"
        "\n"
        "                                  Set(varTimerStart, false);\n"
        "                                  Set(varTimerStart, true);\n"
        "\n"
        "                                  Set(verLoading, true)\n"
        "                              )\n"
        "                          )\n",
    ))

    # 2) DatePicker1: por defecto hoy + 21; el calendario solo ofrece de hoy + 5 a hoy + 21.
    cambios.append((
        "                        - DatePicker1:\n"
        "                            Control: ModernDatePicker@1.0.2\n"
        "                            Properties:\n"
        "                              LayoutGridColumnEnd: =6\n",
        "                        - DatePicker1:\n"
        "                            Control: ModernDatePicker@1.0.2\n"
        "                            Properties:\n"
        "                              DefaultDate: =DateAdd(Today(), 21, TimeUnit.Days)\n"
        "                              EndDate: =DateAdd(Today(), 21, TimeUnit.Days)\n"
        "                              LayoutGridColumnEnd: =6\n",
    ))
    cambios.append((
        "                                If(\n"
        "                                    varDiasFaltantes < 5,\n"
        "                                    Set(\n"
        "                                        varErrorFecha,\n"
        "                                        \"La fecha de vencimiento debe ser mayor a 5 días a partir de hoy.\"\n"
        "                                    );\n"
        "                                    Reset(DatePicker1);\n"
        "                                    Set(varDiasFaltantes, Blank()),\n"
        "                                    Set(varErrorFecha, Blank())\n"
        "                                )\n"
        "                              Placeholder: =\"Seleccione la fecha de vencimiento.\"\n"
        "                              X: =633\n",
        "                                // Respaldo de StartDate/EndDate: avisa si la fecha queda fuera de 5 a 21 días.\n"
        "                                If(\n"
        "                                    !IsBlank(DatePicker1.SelectedDate) &&\n"
        "                                    (varDiasFaltantes < 5 || varDiasFaltantes > 21),\n"
        "                                    Set(\n"
        "                                        varErrorFecha,\n"
        "                                        \"La fecha de vencimiento debe estar entre 5 y 21 días (máximo 3 semanas) a partir de hoy.\"\n"
        "                                    );\n"
        "                                    Notify(varErrorFecha, NotificationType.Error),\n"
        "                                    Set(varErrorFecha, Blank())\n"
        "                                )\n"
        "                              Placeholder: =\"Seleccione la fecha de vencimiento.\"\n"
        "                              StartDate: =DateAdd(Today(), 5, TimeUnit.Days)\n"
        "                              X: =633\n",
    ))

    # 3) Label1: días calculados en vivo desde el selector; rojo solo si la fecha no es válida.
    cambios.append((
        "                              BorderThickness: =2\n"
        "                              Color: =RGBA(184, 0, 0, 1)\n"
        "                              DisabledBorderColor: =RGBA(0, 0, 0, 0)\n"
        "                              DisabledColor: =RGBA(161, 159, 157, 1)\n"
        "                              FocusedBorderThickness: =4\n"
        "                              Font: =Font.'Segoe UI'\n"
        "                              FontWeight: =FontWeight.Bold\n"
        "                              LayoutGridColumnEnd: =13\n"
        "                              LayoutGridColumnStart: =6\n"
        "                              LayoutGridRowEnd: =16\n"
        "                              LayoutGridRowStart: =14\n",
        "                              BorderThickness: =2\n"
        "                              Color: |-\n"
        "                                =With(\n"
        f"                                    {DIAS_VIVOS},\n"
        "                                    If(\n"
        "                                        IsBlank(DatePicker1.SelectedDate) || wDias < 5 || wDias > 21,\n"
        "                                        RGBA(184, 0, 0, 1),\n"
        "                                        RGBA(0, 62, 108, 1)\n"
        "                                    )\n"
        "                                )\n"
        "                              DisabledBorderColor: =RGBA(0, 0, 0, 0)\n"
        "                              DisabledColor: =RGBA(161, 159, 157, 1)\n"
        "                              FocusedBorderThickness: =4\n"
        "                              Font: =Font.'Segoe UI'\n"
        "                              FontWeight: =FontWeight.Bold\n"
        "                              LayoutGridColumnEnd: =13\n"
        "                              LayoutGridColumnStart: =6\n"
        "                              LayoutGridRowEnd: =16\n"
        "                              LayoutGridRowStart: =14\n",
    ))
    cambios.append((
        "                                =If(\n"
        "                                    !IsBlank(varErrorFecha),\n"
        "                                    varErrorFecha & \" Fecha mínima permitida: \" &\n"
        "                                    Text(\n"
        "                                        DateAdd(\n"
        "                                            Today(),\n"
        "                                            5,\n"
        "                                            TimeUnit.Days\n"
        "                                        ),\n"
        "                                        \"dd/mm/yyyy\"\n"
        "                                    ),\n"
        "                                    If(\n"
        "                                        IsBlank(varDiasFaltantes),\n"
        "                                        \"No ha seleccionado una fecha de vencimiento.\",\n"
        "                                        varDiasFaltantes\n"
        "                                    )\n"
        "                                )\n"
        "                              X: =40\n"
        "                              Y: =40\n",
        "                                =With(\n"
        f"                                    {DIAS_VIVOS},\n"
        "                                    If(\n"
        "                                        IsBlank(DatePicker1.SelectedDate),\n"
        "                                        \"No ha seleccionado una fecha de vencimiento.\",\n"
        "                                        wDias < 5,\n"
        "                                        \"La fecha de vencimiento debe ser al menos 5 días a partir de hoy. Fecha mínima permitida: \" &\n"
        "                                        Text(DateAdd(Today(), 5, TimeUnit.Days), \"dd/mm/yyyy\"),\n"
        "                                        wDias > 21,\n"
        "                                        \"La fecha de vencimiento no puede superar 3 semanas (21 días). Fecha máxima permitida: \" &\n"
        "                                        Text(DateAdd(Today(), 21, TimeUnit.Days), \"dd/mm/yyyy\"),\n"
        "                                        wDias & \" días\"\n"
        "                                    )\n"
        "                                )\n"
        "                              X: =40\n"
        "                              Y: =40\n"
        "                        - lblAyudaFechaCrear:\n"
        "                            Control: Label@2.5.1\n"
        "                            Properties:\n"
        "                              BorderColor: =RGBA(0, 0, 0, 0)\n"
        "                              Color: =RGBA(96, 94, 92, 1)\n"
        "                              Font: =Font.'Segoe UI'\n"
        "                              Italic: =true\n"
        "                              LayoutGridColumnEnd: =14\n"
        "                              LayoutGridColumnStart: =1\n"
        "                              LayoutGridRowEnd: =17\n"
        "                              LayoutGridRowStart: =16\n"
        "                              PaddingBottom: =0\n"
        "                              PaddingTop: =0\n"
        "                              Size: =10\n"
        "                              Text: |-\n"
        "                                =\"Plazo máximo: 3 semanas (21 días); mínimo: 5 días. Elija entre el \" &\n"
        "                                Text(DateAdd(Today(), 5, TimeUnit.Days), \"dd/mm/yyyy\") & \" y el \" &\n"
        "                                Text(DateAdd(Today(), 21, TimeUnit.Days), \"dd/mm/yyyy\") & \".\"\n",
    ))

    # 4) Rótulo del selector.
    cambios.append((
        "                              Text: =\"Fecha de vencimiento.\"\n",
        "                              Text: =\"Fecha de vencimiento (máximo 3 semanas).\"\n",
    ))

    # 5) ComboBox1_1 (encargado INI) buscaba en ComplianceAssetId, una columna de sistema vacía: al
    #    escribir no encontraba a nadie. Busca por el nombre que muestra, igual que ComboBox1.
    cambios.append((
        "                              SearchFields: =[\"ComplianceAssetId\"]\n",
        "                              SearchFields: =[\"NombreEncargadoINI\"]\n",
    ))
    return u.reemplazar(t, cambios, "srcCrear")


if __name__ == "__main__":
    salida = sys.argv[1]
    t = construir()
    doc, ctr, prob = u.validar(t, "crear")
    prob += u.validar_esquema(doc)
    open(salida, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{salida}: {len(ctr)} controles, {len(prob)} problemas")
    for p in prob:
        print("  -", p)
