# B — Pantalla de inicio (`scrInicio`) y `App.OnStart`: análisis y propuesta

Análisis de solo lectura del respaldo del 26-oct-2026 (versión publicada 2026-10-26 17:59 UTC). No se cambió nada en Power Platform ni en SharePoint. Los números de línea se refieren a los archivos originales salvo que se indique otra cosa.

**Fuentes revisadas**

| Fuente | Qué se usó |
|---|---|
| `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\scrInicio.pa.yaml` (2867 líneas) | Árbol de controles y todas las fórmulas citadas |
| `...\pantallas_version_20261026T175905Z\App.pa.yaml` (32 líneas) | `App.OnStart` |
| `...\pantallas_version_20261026T175905Z\scrEditorImagenFinal_2.pa.yaml` | Usos de `varUserUnidad` fuera de Inicio |
| `D:\FLUJOS OPPS\backup final\app\OPP-S__version_20261026T175905Z.msapp`, leído sin extraer | `Controls\119.json` (propiedades efectivas de scrInicio, incluidas las que el YAML omite por ser valores por defecto), `Properties.json` (límite de filas y marcas de la app), `References\DataSources.json` (qué filtros admite el conector de SharePoint por columna), `References\Templates.json` (propiedades del control `modernCombobox` 1.1.2), `AppCheckerResult.sarif` (avisos del comprobador guardados con esta versión, `LastSavedDateTimeUTC` 10/26/2026 17:59:03) |
| `D:\FLUJOS OPPS\backup final\sharepoint\listas\OPPSencargados\` y `...\OPPSproyectos\` | Esquema (`esquema_campos.json`), elementos (`elementos.json`, `*_con_esquema.csv`) |
| `D:\FLUJOS OPPS\backup final\flujos\OPPScreateSupEncargados__0bc40847-....json`, `OPPScreateFolderProy__2d9882a8-....json`, `OPPSpdf__d63c89fb-....json`, `OPPSdiasfaltantes__1eae07e6-....json` | Efectos de los flujos que se llaman desde Inicio o que escriben los datos que Inicio cuenta |
| `D:\FLUJOS OPPS\backup final\app\app_metadatos.json` | Propietario de la app |

**Archivos generados en `D:\ClaudeTemp\OPPS-final\analisis\`** (propuesta, no aplicada ni probada en Studio):
- `B_scrInicio_propuesta.pa.yaml`: pantalla completa con los cambios de la sección 4.
- `B_App_propuesta.pa.yaml`: `App` con el `OnStart` propuesto.

---

## Resumen

1. **Botones de la barra.** `btnActualizarInicio_1` es **"Actualizar biblioteca OPP-S"**: vuelve a leer las listas y limpia el estado. `btnActualizarInicio_2` es **"Crear nuevo proyecto"**: es la única entrada a `srcCrear`. Hoy ninguno de los dos tiene `Visible`, así que los ve todo el mundo.
2. **Hay un conflicto con el cambio 5.** Si `btnActualizarInicio_2` queda visible solo para OPPS, los usuarios INI ya no podrán crear proyectos. Los 5 proyectos que existen hoy (IDs 144–148) los creó `caejaen@pancanal.com`, que figura como **INI** en OPPSencargados (ID 1) y es el propietario de la app. Hay que confirmarlo antes de aplicar el cambio (sección 7).
3. **`Gallery2.Items` no usa `varUserUnidad`.** Filtra por el correo del usuario en `Supervisor_OPPS`, `Encargado_OPPS` o `Encargado_INI`, por estado (`Combobox2`) y por año de creación (`Combobox2_1`, por defecto el año actual), y ordena por `Dias_Faltantes`. Esa columna es de **texto**, así que el orden es alfabético: con los datos actuales sale "22, 52, 53, 67, 9" y el proyecto con 9 días queda al final. El problema ya existe; la propuesta lo conserva a propósito para no cambiar lo que ven los usuarios que no son Admin.
4. **Avisos de delegación (`AppCheckerResult.sarif`).** `Gallery2.Items` tiene 6 avisos y `lblEstadoInicio_1.Text` tiene 12. Las dos consultas se resuelven en el dispositivo sobre las primeras **500** filas de OPPSproyectos (`DefaultConnectedDataSourceMaxGetRowsCount = 500`). Hoy la lista tiene 5 elementos, así que no se nota.
5. **Contadores "próximas a vencer" y "vencidas".** Cuentan `Estado.Value = "Próximo a vencer"` y `"Vencido"`, pero ninguno de esos dos valores es opción del Choice `Estado`, que tiene 6 opciones. Hoy marcan 0. Solo el flujo manual `OPPSdiasfaltantes` escribe esos valores, y al hacerlo pisa el estado del proceso.
6. **Usuario solo Admin, hoy.** La app no falla, pero queda en **solo lectura**: no ve proyectos de otras personas y sí ve "Crear nuevo proyecto". En la lista solo le salen los proyectos donde su correo aparece en uno de los tres roles (hoy, ninguno).
7. **Usuario con varias filas en OPPSencargados.** `varUserUnidad` toma la `Seccion` de la **primera** fila que devuelve SharePoint, que normalmente es la de menor ID. Si esa fila es la de Admin, el usuario pierde todas las acciones de OPPS o de INI. Si es la de OPPS, una comprobación `varUserUnidad = "Admin"` nunca se cumple. Además, el flujo `OPPScreateSupEncargados`, que se llama desde `btnCrearEncargado_1` en Inicio, **reescribe `Seccion`** en la primera fila con ese correo. Eso puede quitarle el rol Admin a alguien sin avisar (sección 3.4).
8. **Propuesta, detección de roles.** Se añaden `varEsAdmin` y `varEsOPPS`, calculadas con `LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "…", ID)`. La consulta se puede delegar, no depende del orden de las filas y se calcula en `App.OnStart` y en `scrInicio.OnVisible`.
9. **Propuesta, combo nuevo.** `btnActualizarInicio_2` pasa a tener `Visible: =varEsOPPS`. Se agrega `cmbPersonaAdminInicio` (`ModernCombobox@1.1.2`), visible solo si `varEsAdmin`, al lado de los dos filtros. Lista "(Mis proyectos)" más las personas que aparecen en algún proyecto como supervisor, especialista, encargado INI o creador.
10. **Propuesta, lista y contadores.** `Gallery2.Items` y `lblEstadoInicio_1.Text` pasan a ser `If(varEsAdmin && !IsBlank(varPersonaAdmin.Correo), <vista Admin>, <fórmula original>)`. Un script comprobó que la rama "no Admin" es **idéntica carácter por carácter** a la fórmula de hoy, salvo la sangría. La rama Admin delega a SharePoint el filtro por persona.

---

## 1. Árbol de controles de la zona superior

`scrInicio` no tiene `StartScreen`; es la primera pantalla de `_EditorState.pa.yaml › ScreensOrder`, así que su `OnVisible` también se ejecuta al abrir la app.

En el árbol, los valores sin marca salen del YAML. Los marcados como *efectiva* salen de `Controls\119.json`, porque el YAML omite los valores por defecto. En los contenedores de diseño automático, un control con `FillPortions` mayor que 0 crece con el espacio libre y su `Width` no se usa.

```text
scrInicio (Screen)                                          OnVisible / OnHidden (líneas 14-23)
└─ ctnRaizInicio_1      GroupContainer@1.5.0, Variant AutoLayout (vertical)
   │                    Width =Parent.Width · Height =Parent.Height · Padding 12 · LayoutGap 12
   ├─ HeaderContainerInicio_1   GroupContainer@1.5.0 AutoLayout (horizontal) · Height 75 · FillPortions 0
   │  └─ HeaderInicio_1        Header@0.0.44 · Title ="OPP-S - Vista general" · Logo =logoblue
   │                           (efectiva: Width =Parent.Width, IsProfilePictureVisible = true, UserName = User().FullName)
   ├─ ctnPieInicio_1            GroupContainer@1.5.0 AutoLayout (horizontal) · Height 56 · FillPortions 0
   │  │                         LayoutGap 8 · PaddingLeft/Right 10 · LayoutAlignItems Center · (efectiva: LayoutOverflowX Hide)
   │  ├─ lblEstadoInicio_1      Label@2.5.1 · FillPortions 1 · Height 38 · (efectiva: LayoutMinWidth 150)
   │  ├─ btnActualizarInicio_1  Classic/Button@2.2.0 · "Actualizar biblioteca OPP-S" · FillPortions 0.3 · Width 120 · (efectiva: LayoutMinWidth 160)
   │  ├─ btnActualizarInicio_2  Classic/Button@2.2.0 · "Crear nuevo proyecto"        · FillPortions 0.14 · Width 150 · (efectiva: LayoutMinWidth 160)
   │  ├─ Combobox2              ModernCombobox@1.1.2 · filtro por estado · Width 200 · FillPortions 0 (efectiva) · LayoutMinWidth 16
   │  └─ Combobox2_1            ModernCombobox@1.1.2 · filtro por año    · Width 160 · FillPortions 0 (efectiva) · LayoutMinWidth 16
   └─ Container2                GroupContainer@1.5.0 ManualLayout · (efectiva: FillPortions 1)
      └─ Container3             GroupContainer@1.5.0 GridLayout 16 × 8 · Width/Height = Parent
         └─ Gallery2            Gallery@2.15.0 · Variant BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0
                                ocupa columnas 1-17 y filas 1-9 (todo el contenedor) · TemplateSize 180
```

El resto de hijos directos de `scrInicio` son ventanas superpuestas y un temporizador: `Rectangle5_2`, `RectangleComentarios`, `RectangleConfirmarFinalizar`, `Rectangle5_3` (velos), `Timer4`, `ctnComentarios` (comentarios por imagen, con `Gallery5_1`), `Container6` (adjuntos, con `Gallery5`), `ctnEncargadoCrear_1` (asignar especialista), `ctnConfirmarFinalizar` y `ctnConfirmarReemplazo`.

**Ancho de la barra `ctnPieInicio_1`.** El diseño mide 1366 px de ancho (`Properties.json`). La barra ocupa 1366 − 24 = 1342 px. La suma de mínimos y anchos fijos es 150 + 160 + 160 + 200 + 160 = 830 px; con 4 separaciones de 8 px y 20 px de relleno da 882 px. El espacio sobrante se reparte en proporción 1 : 0,3 : 0,14 entre la etiqueta y los dos botones, así que la etiqueta se lleva casi todo.

**Qué hace cada botón**

| Control | Texto | Qué hace (`OnSelect`, líneas) |
|---|---|---|
| `btnActualizarInicio_1` | "Actualizar biblioteca OPP-S" | (144-161) Vuelve a leer `OPPSproyectos`, `OPPSencargados`, `OPPScomentarios` y `OPPScomentarios_1`. Hace `Reset(Gallery2)` y `Reset(Gallery5_1)`, cierra la ventana de comentarios, vacía `colRevision`, borra `varIDproySeleccionado` y alterna `varLimpiarCombo`. **No** reinicia `Combobox2` ni `Combobox2_1`. `gblEstadoInicio` aparece como variable sin uso en el comprobador. `varLimpiarCombo` no la lee ninguna propiedad de la app (revisadas las 14 984 reglas de `Controls\*.json`). |
| `btnActualizarInicio_2` | "Crear nuevo proyecto" | (178-192) Hace `Refresh(OPPSproyectos)` y pone `crearOtraPlanta = false` y `crearPlanta = true`; en `srcCrear` esto muestra `ctnEncargadoCrear`. `AgregarEncargado`, `VerPlanta` y `varProyectoApp` aparecen como variables sin uso en el comprobador. Termina con `Navigate(srcCrear)`. Es la **única** llamada `Navigate(srcCrear)` de toda la app. |

**Filtros** (copia literal, líneas 200-224):

```yaml
                  - Combobox2:
                      Control: ModernCombobox@1.1.2
                      Properties:
                        InputTextPlaceholder: ="Filtro por estado."
                        ItemDisplayText: =ThisItem.Value
                        Items: |
                          =Choices(OPPSproyectos.Estado)
                        LayoutMinHeight: =16
                        LayoutMinWidth: =16
                        SelectMultiple: =false
                        Width: =200
                  - Combobox2_1:
                      Control: ModernCombobox@1.1.2
                      Properties:
                        InputTextPlaceholder: ="Año de creación."
                        ItemDisplayText: =ThisItem.Value
                        Items: |-
                          =ForAll(
                              Sequence(25, 2026, 1),
                              {Value: Text(Value)}
                          )
                        LayoutMinHeight: =16
                        LayoutMinWidth: =16
                        SelectMultiple: =false
                        Width: =160
```

- `Combobox2` ofrece las 6 opciones del Choice `Estado` según `esquema_campos.json`: Pendiente por asignar especialista, En revisión, Pendiente aprobación, Comentarios rechazados, Pendiente de aprobación posterior a rechazo y Completado. Tiene `FillInChoice="FALSE"`.
- `Combobox2_1` ofrece los años 2026 a 2050 (`Sequence(25, 2026, 1)`). Si no hay año elegido, `Gallery2` usa `Year(Today())`.
- Ninguno de los dos se reinicia con `Timer4` ni con `btnActualizarInicio_1`. Según `Controls\119.json`, los dos tienen `IsSearchable = true` y `AccessibleLabel = ""`.

---

## 2. Fórmulas actuales (copia literal)

### 2.1 `Gallery2.Items` completa (líneas 250-272)

```yaml
                              Items: |-
                                =Sort(
                                    Filter(
                                        OPPSproyectos,
                                        (
                                            Lower('Encargado_INI: Email'.Value) = Lower(User().Email) ||
                                            Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) ||
                                            Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)
                                        ) &&
                                        (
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
                                    Dias_Faltantes,
                                    SortOrder.Ascending
                                )
```

Qué hace:
- **Participación.** Comprueba si el correo del usuario está en `Encargado_INI`, `Supervisor_OPPS` o `Encargado_OPPS`. Las tres columnas son búsquedas a OPPSencargados con la columna proyectada `Email`. Usa `Lower(...)` en ambos lados. Para `Encargado_OPPS` usa `in`, que busca una subcadena, aunque la búsqueda es de un solo valor (`Mult="FALSE"` en el esquema).
- **Estado y año.** Combina `Combobox2` y `Combobox2_1` como se describe en la sección 1.
- **Orden.** `Sort(..., Dias_Faltantes, SortOrder.Ascending)` ordena una columna **de texto**. Con los datos de hoy, `caejaen` y `est-kreyes` ven los 5 proyectos de 2026 en este orden: 146 ("22"), 145 ("52"), 147 ("53"), 148 ("67"), 144 ("9").
- **No depende de `varUserUnidad`.**

### 2.2 Textos del encabezado

`HeaderInicio_1` (líneas 58-65):

```yaml
                  - HeaderInicio_1:
                      Control: Header@0.0.44
                      Properties:
                        AlignInContainer: =AlignInContainer.Center
                        Fill: |
                          =RGBA(0,60,109,1)
                        Logo: =logoblue
                        Title: ="OPP-S - Vista general"
```

`lblEstadoInicio_1.Text` (líneas 97-134). Contiene "Bienvenido(a)…", "Plantas asignadas", "Plantas próximas a vencer" y "Plantas vencidas":

```yaml
                        Text: |-
                          ="Bienvenido(a) " & User().FullName & " "&" "&" "&" "&" "&" "&
                          " | Plantas asignadas: " &
                          CountRows(
                              Filter(
                                  OPPSproyectos,
                                  (
                                      User().Email = 'Supervisor_OPPS: Email'.Value ||
                                      User().Email in 'Encargado_OPPS: Email'.Value ||
                                      User().Email = 'Encargado_INI: Email'.Value
                                  ) &&
                                  Estado.Value <> "Completado"
                              )
                          ) &" "&" "&" "&" "&" "&
                          " | Plantas próximas a vencer: " &
                          CountRows(
                              Filter(
                                  OPPSproyectos,
                                  (
                                      User().Email = 'Supervisor_OPPS: Email'.Value ||
                                      User().Email in 'Encargado_OPPS: Email'.Value ||
                                      User().Email = 'Encargado_INI: Email'.Value
                                  ) &&
                                  Estado.Value = "Próximo a vencer"
                              )
                          ) &" "&" "&" "&" "&" "&
                          " | Plantas vencidas: " &
                          CountRows(
                              Filter(
                                  OPPSproyectos,
                                  (
                                      User().Email = 'Supervisor_OPPS: Email'.Value ||
                                      User().Email in 'Encargado_OPPS: Email'.Value ||
                                      User().Email = 'Encargado_INI: Email'.Value
                                  ) &&
                                  Estado.Value = "Vencido"
                              )
                          )
```

Qué cuenta:
- No aplica los filtros de estado ni de año, así que los números no tienen por qué coincidir con los de la lista.
- Compara `User().Email = ...` **sin** `Lower`, a diferencia de `Gallery2`. Como el filtro no se delega, la comparación se hace en el dispositivo; si `User().Email` llegara con mayúsculas, los contadores podrían no coincidir con la lista. Hoy todos los correos guardados están en minúsculas. No se pudo comprobar cómo devuelve el correo `User()`.
- Hoy marca **3** asignadas (144, 147 y 148, los que no están completados) para `caejaen` y para `est-kreyes`, y **0** para `est-jfumarola` y `cpitti`. Las próximas a vencer y vencidas marcan **0** para todos (punto 5 del resumen).

### 2.3 `btnActualizarInicio_1` y `btnActualizarInicio_2` completos (líneas 135-199)

```yaml
                  - btnActualizarInicio_1:
                      Control: Classic/Button@2.2.0
                      Properties:
                        BorderColor: =RGBA(0, 62, 108, 1)
                        Color: =RGBA(0, 62, 108, 1)
                        Fill: =RGBA(255, 255, 255, 1)
                        FillPortions: =0.3
                        Font: =Font.'Segoe UI'
                        Height: =38
                        OnSelect: |-
                          =Refresh(OPPSproyectos);
                          Refresh(OPPSencargados);
                          Refresh(OPPScomentarios);
                          Refresh(OPPScomentarios_1);
                          Reset(Gallery2);
                          Reset(Gallery5_1);

                          Set(gblEstadoInicio, "Lista de pantallas actualizada.");


                          Set(verContainerComentarios,false);

                          Clear(colRevision);

                          Set(varIDproySeleccionado,Blank());

                          Set(varLimpiarCombo,!varLimpiarCombo);
                        RadiusBottomLeft: =6
                        RadiusBottomRight: =6
                        RadiusTopLeft: =6
                        RadiusTopRight: =6
                        Size: =11
                        Text: ="Actualizar biblioteca OPP-S"
                        Width: =120
                  - btnActualizarInicio_2:
                      Control: Classic/Button@2.2.0
                      Properties:
                        BorderColor: =RGBA(0, 62, 108, 1)
                        Color: =RGBA(0, 62, 108, 1)
                        Fill: =RGBA(255, 255, 255, 1)
                        FillPortions: =0.14
                        Font: =Font.'Segoe UI'
                        Height: =38
                        OnSelect: |-
                          =Refresh(OPPSproyectos);


                          Set(crearOtraPlanta,false);


                          Set(crearPlanta,true);
                          Set(AgregarEncargado,false);
                          Set(VerPlanta,false);


                          Set(varProyectoApp,0);

                          Navigate(srcCrear);
                        RadiusBottomLeft: =6
                        RadiusBottomRight: =6
                        RadiusTopLeft: =6
                        RadiusTopRight: =6
                        Size: =11
                        Text: ="Crear nuevo proyecto"
                        Width: =150
```

Propiedades efectivas que el YAML no muestra (`Controls\119.json`):

| Propiedad | `btnActualizarInicio_1` | `btnActualizarInicio_2` |
|---|---|---|
| `Visible` | `true` | `true` |
| `DisplayMode` | `DisplayMode.Edit` | `DisplayMode.Edit` |
| `AlignInContainer` | `AlignInContainer.SetByContainer` | `AlignInContainer.SetByContainer` |
| `LayoutMinWidth` / `LayoutMinHeight` | 160 / 40 | 160 / 40 |
| `TabIndex` | 0 | 0 |

### 2.4 Todas las fórmulas que usan `varUserUnidad`

En `scrInicio.pa.yaml` hay 20 apariciones en 19 líneas, repartidas en 13 propiedades. En `App.pa.yaml` hay 1 y en `scrEditorImagenFinal_2.pa.yaml` hay 3. En `srcCrear`, `scrEditorPdf` y `scrTrazabilidad` no aparece.

**Definición: `App.OnStart` (`App.pa.yaml`, líneas 9-32)**

```yaml
App:
  Properties:
    OnStart: |-
      =Set(verContainerAttchments,false);
      Set(verContainerComentarios,false);


      Set(verRotation,270);
      Set(timerSCRInicio,false);
      Set(timerSCRInicio,true);
      //búsqueda de la unidad del usuario.
      Set(
          varUserUnidad,
          LookUp(
              OPPSencargados,
              Email = Lower(User().Email),
              Seccion.Value
          )
      );



      Clear(colRevision);
    Theme: =PowerAppsTheme
```

**Usos en `scrInicio`**

| # | Control (ruta) | Propiedad | Líneas |
|---|---|---|---|
| 1 | `Gallery2 › ctnTarjetaInicio › ctnColEstadoInicio › ctnFilaAcciones1Inicio › btnAccion1Inicio` | `OnSelect` | 727 (una sola línea, entre comillas y con `\n`) |
| 2 | ídem `btnAccion1Inicio` | `Text` | 733-762 |
| 3 | `… › ctnFilaAcciones1Inicio › btnAccion2Inicio` | `OnSelect` | 804-867 |
| 4 | `… › ctnColEstadoInicio › ctnFilaAcciones2Inicio › btnAdjuntosInicio` | `OnSelect` | 928-946 |
| 5 | ídem `btnAdjuntosInicio` | `Text` | 952-961 |
| 6 | `Gallery2 › lblAccionesInicio` (oculto) | `Text` | 990-1019 |
| 7 | `ctnComentarios › Container7_1 › Gallery5_1 › HtmlText1` | `HtmlText` | 1200-1241 |
| 8 | `… › Gallery5_1 › Combobox3` | `DefaultSelectedItems` | 1341-1363 |
| 9 | ídem `Combobox3` | `DisplayMode` | 1364-1384 |
| 10 | `… › Gallery5_1 › Label14` | `Visible` (solo en un comentario) | 1463-1465 |
| 11 | `ctnComentarios › Container7_1 › Button3` | `DisplayMode` | 1570-1589 |
| 12 | `ctnComentarios › Container7_1 › Label11` | `Text` | 1687-1701 |
| 13 | `Container6 › Container7 › Gallery5 › Button2` | `DisplayMode` | 1929-1941 |

Cada fórmula aparece completa a continuación, tal como se ve en la barra de fórmulas de Studio. La n.º 1 está guardada en el YAML como cadena entre comillas; aquí se muestra decodificada, sin otros cambios.

1) `btnAccion1Inicio.OnSelect`
```
=With(
    {codigo: First(Split(lblAccionesInicio.Text, "|")).Value},
    Switch(
        codigo,

        "ASIGNAR",
        Reset(Gallery5_1);
        Set(varIDproySeleccionado, ThisItem.ID);
        Set(verAgregarEncargado, true),

        "FINALIZAR",
        Set(varIDproySeleccionado, ThisItem.ID);
        Reset(Gallery5_1);
        OPPSfinalizarRevisión.Run(varIDproySeleccionado);
        Notify(
            "Se ha confirmado la culminación de la revisión. Todas las partes involucradas serán notificadas vía email.",
            NotificationType.Success
        );
        Refresh(OPPScomentarios);
        Refresh(OPPSproyectos);
        Reset(Gallery2);
        Reset(Gallery5_1);
        Set(varIDproySeleccionado, Blank()),

        "COMENTARIOS",
        Reset(Gallery5_1);
        Set(varAttch, ThisItem.Attachments);
        Set(varIdentifierProySeleccionado, ThisItem.Identifier);
        Set(varIDproySeleccionado, ThisItem.ID);
        Set(varEmailINI, ThisItem.Encargado_INI.Value);
        Set(varEmailSUPOPPS, ThisItem.Supervisor_OPPS.Value);
        Set(varEmailENCARGADOOPPS, ThisItem.Encargado_OPPS.Value);
        Set(varProyEstado, ThisItem.Estado.Value);
        Set(verContainerAttchments, false);
        Refresh(OPPScomentarios);
        Refresh(OPPScomentarios_1);
        
        ClearCollect(
            colRevision,
            AddColumns(
                Filter(
                    OPPSrepositorio,
                    ProyID.Value = Text(ThisItem.ID) &&
                    !IsBlank(ComentariosImagen)
                ),
                AprobadoRechazado,
                LookUp(OPPScomentarios_1, ID = ComentariosImagen.Id, AprobadoRechazado.Value),
                EstadoAnterior,
                LookUp(OPPScomentarios_1, ID = ComentariosImagen.Id, EstadoAnterior),
                Reevaluado,
                false
            )
        );
        Set(
            varDisplayMode,
            If(
                varUserUnidad = "INI" && ThisItem.Estado.Value <> "Comentarios rechazados",
                DisplayMode.Edit,
                DisplayMode.Disabled
            )
        );
        Set(
            varEditarRechazado,
            varUserUnidad = "OPPS" && ThisItem.Estado.Value = "Comentarios rechazados"
        );
        Set(verContainerComentarios, true);
        Reset(Gallery5_1);
        
        
        ,

        "CONSOLIDADO",
        Reset(Gallery5_1);
With(
    {
        docFinal: LookUp(
            ThisItem.Attachments,
            StartsWith(DisplayName, ThisItem.No & "_Consolidado.")
        )
    },
    If(
        IsBlank(docFinal.AbsoluteUri),
        Notify(
            "El documento consolidado aún no está disponible para este proyecto.",
            NotificationType.Warning
        ),
        Launch(docFinal.AbsoluteUri)
    )
)
    )
)
```

2) `btnAccion1Inicio.Text`
```
=With(
    {codigo: First(Split(lblAccionesInicio.Text, "|")).Value},
    Switch(
        codigo,
        "ASIGNAR", "Asignar especialista",
        "FINALIZAR",
        If(
            ThisItem.Estado.Value = "Comentarios rechazados",
            "Reenviar a aprobación",
            "Finalizar revisión"
        ),
        "COMENTARIOS",
        If(
            varUserUnidad = "INI" &&
            ThisItem.Estado.Value in [
                "Pendiente aprobación",
                "Pendiente de aprobación posterior a rechazo",
                "Pendiente a aprobación posterior a rechazo",
                "Pendiente de nueva aprobación posterior a rechazo"
            ],
            "Aprobar / rechazar",
            varUserUnidad = "OPPS" && ThisItem.Estado.Value = "Comentarios rechazados",
            "Corregir rechazados",
            "Ver comentarios"
        ),
        "CONSOLIDADO", "Ver consolidado",
        ""
    )
)
```

3) `btnAccion2Inicio.OnSelect`
```
=With(
    {codigo: Last(Split(lblAccionesInicio.Text, "|")).Value},
    Switch(
        codigo,

        "FINALIZAR",
        Reset(Gallery5_1);
        Set(varIDproySeleccionado, ThisItem.ID);
        OPPSfinalizarRevisión.Run(varIDproySeleccionado);
        Notify(
            "Se ha confirmado la culminación de la revisión. Todas las partes involucradas serán notificadas vía email.",
            NotificationType.Success
        );
        Refresh(OPPScomentarios);
        Refresh(OPPSproyectos);
        Reset(Gallery2);
        Reset(Gallery5_1);
        Set(varIDproySeleccionado, Blank()),

        "COMENTARIOS",
        Reset(Gallery5_1);
        Set(varAttch, ThisItem.Attachments);
        Set(varIdentifierProySeleccionado, ThisItem.Identifier);
        Set(varIDproySeleccionado, ThisItem.ID);
        Set(varEmailINI, ThisItem.Encargado_INI.Value);
        Set(varEmailSUPOPPS, ThisItem.Supervisor_OPPS.Value);
        Set(varEmailENCARGADOOPPS, ThisItem.Encargado_OPPS.Value);
        Set(varProyEstado, ThisItem.Estado.Value);
        Set(verContainerAttchments, false);
        Refresh(OPPScomentarios);
        Refresh(OPPScomentarios_1);
        Reset(Gallery5_1);
        ClearCollect(
            colRevision,
            AddColumns(
                Filter(
                    OPPSrepositorio,
                    ProyID.Value = Text(ThisItem.ID) &&
                    !IsBlank(ComentariosImagen)
                ),
                AprobadoRechazado,
                LookUp(OPPScomentarios_1, ID = ComentariosImagen.Id, AprobadoRechazado.Value),
                EstadoAnterior,
                LookUp(OPPScomentarios_1, ID = ComentariosImagen.Id, EstadoAnterior),
                Reevaluado,
                false
            )
        );
        Set(
            varDisplayMode,
            If(
                varUserUnidad = "INI" && ThisItem.Estado.Value <> "Comentarios rechazados",
                DisplayMode.Edit,
                DisplayMode.Disabled
            )
        );
        Set(
            varEditarRechazado,
            varUserUnidad = "OPPS" && ThisItem.Estado.Value = "Comentarios rechazados"
        );
        Set(verContainerComentarios, true)
    )
)
```

4) `btnAdjuntosInicio.OnSelect`
```
=Set(varAttch, ThisItem.Attachments);
Set(varIDproySeleccionado, ThisItem.ID);
Set(varIdentifierProySeleccionado, ThisItem.Identifier);
Set(verContainerAttchments, !verContainerAttchments);
Set(InicioTimerGetPDF, false);
If(
    varUserUnidad = "OPPS",
    Set(
        varDisplayMode,
        If(
            ThisItem.Estado.Value = "En revisión" ||
            ThisItem.Estado.Value = "Comentarios rechazados",
            DisplayMode.Edit,
            DisplayMode.View
        )
    ),
    Set(varDisplayMode, DisplayMode.Disabled)
)
```

5) `btnAdjuntosInicio.Text`
```
=If(
    varUserUnidad = "OPPS" &&
    (
        ThisItem.Estado.Value = "En revisión" ||
        ThisItem.Estado.Value = "Comentarios rechazados"
    ),
    "Editar adjuntos",
    "Ver adjuntos"
)
```

6) `lblAccionesInicio.Text`. Calcula los códigos de acción; `btnAccion1Inicio` y `btnAccion2Inicio` toman el texto antes y después de `|`.
```
=With(
    {
        est: ThisItem.Estado.Value,
        hayCom: CountRows(ThisItem.Comentarios) > 0,
        conEsp: !IsBlank(ThisItem.Encargado_OPPS.Value),
        enAprob: ThisItem.Estado.Value in [
            "Pendiente aprobación",
            "Pendiente de aprobación posterior a rechazo",
            "Pendiente a aprobación posterior a rechazo",
            "Pendiente de nueva aprobación posterior a rechazo"
        ]
    },
    Switch(
        true,
        varUserUnidad = "OPPS" && est = "Pendiente por asignar especialista" && !conEsp,
        "ASIGNAR|",
        varUserUnidad = "OPPS" && est = "En revisión",
        "FINALIZAR|" & If(hayCom, "COMENTARIOS", ""),
        varUserUnidad = "OPPS" && est = "Comentarios rechazados",
        "COMENTARIOS|FINALIZAR",
        varUserUnidad = "INI" && enAprob && hayCom,
        "COMENTARIOS|",
        est = "Completado",
        "CONSOLIDADO|" & If(hayCom, "COMENTARIOS", ""),
        hayCom,
        "COMENTARIOS|",
        "|"
    )
)
```

7) `HtmlText1.HtmlText`
```
=If(
    varUserUnidad = "OPPS" &&
    varProyEstado = "Comentarios rechazados",

    If(
        Combobox3.Selected.Value = "Rechazar",

        "Comentario de rechazo: " &
        Coalesce(
            LookUp(
                OPPScomentarios,
                ID = Value(ThisItem.ComentariosImagen.Value),
                ComentarioRechazado
            ),
            ""
        ),

        If(
            Combobox3.Selected.Value = "Aprobar",

            LookUp(
                OPPScomentarios,
                ID = Value(ThisItem.ComentariosImagen.Value),
                Comentario
            ),

            "Comentario adjunto pendiente de evaluación: " &
            LookUp(
                OPPScomentarios,
                ID = Value(ThisItem.ComentariosImagen.Value),
                Comentario
            )
        )
    ),

    LookUp(
        OPPScomentarios,
        ID = Value(ThisItem.ComentariosImagen.Value),
        Comentario
    )
)
```

8) `Combobox3.DefaultSelectedItems`
```
=With(
    {
        previo: LookUp(
            OPPScomentarios_1,
            ID = ThisItem.ComentariosImagen.Id,
            AprobadoRechazado.Value
        )
    },
    If(
        varUserUnidad = "INI" &&
        varProyEstado in [
            "Pendiente aprobación",
            "Pendiente de aprobación posterior a rechazo",
            "Pendiente a aprobación posterior a rechazo",
            "Pendiente de nueva aprobación posterior a rechazo"
        ] &&
        Coalesce(previo, "") <> "Aprobar",
        // Pendiente de evaluar en esta revisión: inicia vacío para obligar a elegir
        Filter(Choices(OPPScomentarios.AprobadoRechazado), false),
        Filter(Choices(OPPScomentarios.AprobadoRechazado), Value = previo)
    )
)
```

9) `Combobox3.DisplayMode`
```
=// INI solo evalúa lo que no fue aprobado en la revisión anterior
If(
    varUserUnidad = "INI" &&
    varProyEstado in [
        "Pendiente aprobación",
        "Pendiente de aprobación posterior a rechazo",
        "Pendiente a aprobación posterior a rechazo",
        "Pendiente de nueva aprobación posterior a rechazo"
    ] &&
    Coalesce(
        LookUp(
            OPPScomentarios_1,
            ID = ThisItem.ComentariosImagen.Id,
            AprobadoRechazado.Value
        ),
        ""
    ) <> "Aprobar",
    DisplayMode.Edit,
    DisplayMode.Disabled
)
```

10) `Label14.Visible`. `varUserUnidad` solo aparece dentro de un comentario; la propiedad vale `true`.
```
=//If(varUserUnidad="OPPS",true,false)
true
```

11) `Button3.DisplayMode`
```
=// Solo se habilita cuando todas las ediciones pendientes de esta revisión fueron evaluadas
If(
    varUserUnidad = "INI" &&
    varProyEstado in [
        "Pendiente aprobación",
        "Pendiente de aprobación posterior a rechazo",
        "Pendiente a aprobación posterior a rechazo",
        "Pendiente de nueva aprobación posterior a rechazo"
    ] &&
    CountRows(Gallery5_1.AllItems) > 0 &&
    IsEmpty(
        Filter(
            Gallery5_1.AllItems As G,
            G.lblRevisionListo.Text <> "Listo"
        )
    ),
    DisplayMode.Edit,
    DisplayMode.Disabled
)
```

12) `Label11.Text`
```
=If(
    varUserUnidad = "INI" &&
    varProyEstado in [
        "Pendiente de aprobación posterior a rechazo",
        "Pendiente a aprobación posterior a rechazo",
        "Pendiente de nueva aprobación posterior a rechazo"
    ],
    "Evalúe solo las ediciones que no fueron aprobadas en la revisión anterior. Las ya aprobadas quedan bloqueadas.",
    varUserUnidad = "INI" && varProyEstado = "Pendiente aprobación",
    "Seleccione Aprobar o Rechazar en cada una de las ediciones realizadas.",
    varEditarRechazado,
    "Comentarios devueltos y realizados por parte del Encargado de INI.",
    "Detalle de cada edición realizada por parte del especialista y su comentario."
)
```

13) `Button2.DisplayMode` (botón "Editar" de la ventana de adjuntos)
```
=// OPPS no puede editar mientras el proyecto está pendiente de aprobación por INI
If(
    varUserUnidad = "OPPS" &&
    LookUp(OPPSproyectos, ID = varIDproySeleccionado, Estado.Value) in [
        "Pendiente aprobación",
        "Pendiente de aprobación posterior a rechazo",
        "Pendiente a aprobación posterior a rechazo",
        "Pendiente de nueva aprobación posterior a rechazo","Completado"
    ],
    DisplayMode.Disabled,
    varDisplayMode
)
```

**Usos fuera de Inicio (`scrEditorImagenFinal_2.pa.yaml`).** En los tres casos `varUserUnidad` se pasa como parámetro `unidad` (`text_9`) a `OPPSpdf.Run`. El flujo lo escribe en `OPPScomentarios.UnidadComentario`, un Choice con las opciones OPPS e INI y `FillInChoice="FALSE"`.

`btnConfEnviar_2.OnSelect` (línea 1879, guardada como cadena entre comillas; fragmento decodificado):
```
            OPPSpdf.Run(
                b & If(varEdición=true,".svg","_img.svg"),
                First(colEditadas).Svg,
                If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                r,
                varProyIDeditado,
                varIdentifier,
                Lower(User().Email),
                RichTextEditor1.HtmlText,
                varUserUnidad,
                Label4_4.Text
            );
```

`Button1.OnSelect` (líneas 1951-1963):
```yaml
                                            OPPSpdf.Run(
                                                b & "_img.svg",
                                                First(colEditadas).Svg,
                                                If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                                                If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                                                r,
                                                varProyIDeditado,
                                                varIdentifier,
                                                Lower(User().Email),
                                                RichTextEditor1.HtmlText,
                                                varUserUnidad,
                                                Label4_4.Text
                                            );
```

`btnConfEnviar_3.OnSelect` (líneas 2732-2738):
```yaml
                                    OPPSpdf.Run(
                                        b & ".svg",
                                        First(colEditadas).Svg,
                                        If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                                        If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                                        r,varProyIDeditado,varIdentifier,Lower(User().Email),RichTextEditor1.HtmlText,varUserUnidad,Label4_4.Text
                                    );
```

### 2.5 Otras fórmulas de Inicio que la propuesta toca o de las que depende

`scrInicio.OnHidden` / `OnVisible` (líneas 14-23):

```yaml
      OnHidden: |-
        =Set(timerSCRInicio,false);
        Set(verContainerComentarios,false);
        Set(verAgregarEncargado,false);

        Set(varDisplayMode,"1");
      OnVisible: |-
        =If(lblEstadoInicio_1.Visible=true,Set(timerSCRInicio,true));
        Set(timerSCRInicio,false);
        Set(timerSCRInicio,true);
```

`Timer4` (líneas 1071-1098). Mientras Inicio está visible se dispara cada 15 s, vuelve a leer las listas y hace `Reset(Gallery2)`. **No** reinicia ningún combo.

```yaml
      - Timer4:
          Control: Timer@2.1.0
          Properties:
            BorderColor: =RGBA(0, 120, 212, 1)
            BorderStyle: =BorderStyle.None
            Color: =RGBA(255, 255, 255, 1)
            DisabledBorderColor: =RGBA(242, 242, 241, 0)
            DisabledColor: =RGBA(161, 159, 157, 1)
            DisabledFill: =RGBA(242, 242, 241, 0)
            Duration: =15000
            Fill: =RGBA(0, 120, 212, 1)
            Font: =Font.'Segoe UI'
            HoverBorderColor: =RGBA(16, 110, 190, 1)
            HoverColor: =RGBA(255, 255, 255, 1)
            HoverFill: =RGBA(16, 110, 190, 1)
            OnTimerStart: |-
              =Refresh(OPPSproyectos);
              Refresh(OPPSencargados);
              Refresh(OPPScomentarios);
              Reset(Gallery2);
            PressedBorderColor: =RGBA(16, 110, 190, 1)
            PressedColor: =RGBA(255, 255, 255, 1)
            PressedFill: =RGBA(16, 110, 190, 1)
            Repeat: =true
            Start: =timerSCRInicio
            Visible: =false
            X: =524
            Y: =24
```

---

## 3. Qué pasa hoy con un usuario Admin o con varias filas en OPPSencargados

### 3.1 Cómo se calcula hoy la unidad del usuario

- `App.OnStart` usa `LookUp(OPPSencargados, Email = Lower(User().Email), Seccion.Value)`, que devuelve la `Seccion` de la **primera** fila que coincide. El conector de SharePoint resuelve esta consulta en el servidor: `Email` admite `eq` según `DataSources.json` y el comprobador no marca ningún aviso en `App.OnStart`.
- La comparación en el servidor no distingue mayúsculas de minúsculas.
- Sin un orden explícito, SharePoint devuelve normalmente las filas por ID ascendente, así que con varias filas gana la de **menor ID**. Esto es lo habitual, pero no se comprobó con una ejecución.
- Datos de hoy (`OPPSencargados_con_esquema.csv`): 4 filas con 4 correos distintos y ninguna con `Admin`.
  - ID 1, INI, `caejaen@pancanal.com`
  - ID 2, OPPS, `est-jfumarola@pancanal.com`
  - ID 6, OPPS, `est-kreyes@pancanal.com`
  - ID 7, OPPS, `cpitti@pancanal.com`
- **Hoy nadie tiene varias filas.**
- `Properties.json` incluye la marca `usenonblockingonstartrule: true`. Por su nombre, `App.OnStart` no bloquea la carga de la primera pantalla, así que las variables de `OnStart` pueden no existir todavía cuando Inicio se dibuja. No se comprobó en ejecución.

### 3.2 Usuario con una sola fila y `Seccion = "Admin"` (`varUserUnidad = "Admin"`)

- **`Gallery2`.** No mira la unidad. Muestra solo los proyectos donde el correo del Admin está en uno de los tres roles. Los selectores de `srcCrear` (`ComboBox1` filtra `Seccion.Value = "OPPS"`, `ComboBox1_1` filtra `"INI"`) no ofrecen filas Admin, así que un Admin que solo tiene esa fila normalmente **no ve ningún proyecto**. Con los filtros vacíos, la lista queda en blanco para el año actual.
- **Encabezado.** "Bienvenido(a) … | Plantas asignadas: 0 | Plantas próximas a vencer: 0 | Plantas vencidas: 0".
- **Barra superior.** Ve los dos botones, incluido **"Crear nuevo proyecto"**, y puede crear proyectos.
- **Acciones en cada tarjeta, si tuviera proyectos.** "Admin" no cumple ninguna rama de OPPS ni de INI en `lblAccionesInicio.Text`:

| Estado del proyecto | Código que calcula `lblAccionesInicio` | Lo que ve el Admin |
|---|---|---|
| Pendiente por asignar especialista | `"\|"`, o `"COMENTARIOS\|"` si hay comentarios | "Sin acciones pendientes para su unidad." (o "Ver comentarios") |
| En revisión | `"COMENTARIOS\|"` si hay comentarios; si no, `"\|"` | "Ver comentarios" o ninguna acción |
| Pendiente aprobación (y variantes) | `"COMENTARIOS\|"` si hay comentarios | "Ver comentarios" (no "Aprobar / rechazar") |
| Comentarios rechazados | `"COMENTARIOS\|"` | "Ver comentarios" (no "Corregir rechazados") |
| Completado | `"CONSOLIDADO\|COMENTARIOS"` o `"CONSOLIDADO\|"` | "Ver consolidado" y, si hay comentarios, "Ver comentarios" |
| Cualquiera | — | "Ver adjuntos" (`btnAdjuntosInicio`) y "Ver trazabilidad" (`btnTrazabilidadInicio`) |

- **Ventanas.**
  - Comentarios: `Combobox3` y `Button3` están en `DisplayMode.Disabled` porque solo se activan para INI. `varEditarRechazado` vale `false`, así que `Button2_6` solo abre el archivo.
  - Adjuntos: `btnAdjuntosInicio.OnSelect` pone `varDisplayMode = DisplayMode.Disabled`, y por eso `Button2` ("Editar") queda desactivado. El Admin no llega al editor y `OPPSpdf` no recibe "Admin", que no es opción de `UnidadComentario`.
- **Conclusión.** No hay errores de fórmula. El Admin es un observador de solo lectura de sus propios proyectos, que normalmente son ninguno. No puede revisar los proyectos de otras personas, que es justo lo que pide el cambio 6.

### 3.3 Usuario con varias filas (por ejemplo, OPPS y Admin)

| Caso | `varUserUnidad` hoy | Efecto |
|---|---|---|
| La fila OPPS tiene menor ID que la Admin | "OPPS" | Todo lo de OPPS funciona. Una comprobación `varUserUnidad = "Admin"` **nunca** se cumple: un combo de Admin basado en `varUserUnidad` no aparecería. |
| La fila Admin tiene menor ID | "Admin" | **Pierde todo lo de OPPS**: "Asignar especialista", "Finalizar revisión" o "Reenviar a aprobación", "Corregir rechazados", "Editar adjuntos" y "Editar" en adjuntos. Sigue viendo sus proyectos, porque `Gallery2` filtra por correo y no por fila. |
| INI y Admin | "INI" o "Admin", según el ID | Igual que arriba, con las acciones de INI ("Aprobar / rechazar", `Combobox3`, `Button3`). |

`Gallery2` y el encabezado no cambian entre estos casos, porque buscan por correo y la columna proyectada `Email` vale lo mismo en las dos filas.

### 3.4 Qué se rompe o puede romperse

1. **El rol Admin no se detecta de forma fiable** con `varUserUnidad`; depende del orden de las filas.
2. **El flujo `OPPScreateSupEncargados` reescribe `Seccion`.** Se llama desde `scrInicio › ctnEncargadoCrear_1 › Container4 › btnCrearEncargado_1.OnSelect` con `OPPScreateSupEncargados.Run(cmbPersonaNueva_1.Selected.Mail, Lower(User().Email))`.
   - `Get_items_OPPS` usa `"$filter": "Email eq '@{triggerBody()?['text']}'"` y `"$top": 1`. Si encuentra la fila, `Update_item` (dentro de `For_each_2`) escribe `"item/Seccion/Value": "OPPS"`. **Si el especialista elegido es un Admin y su primera fila es la Admin, pierde el rol Admin.**
   - `Get_items_INI` hace lo mismo con el correo de quien asigna. `Update_item_1` escribe `"item/Seccion/Value": "@if(equals(items('For_each_3')?['Seccion']?['Value'], 'OPPS'), 'OPPS', 'INI')"`. Si la primera fila de quien asigna es la Admin, **pasa a ser INI**. Hoy solo asigna quien tiene `varUserUnidad = "OPPS"`, es decir, alguien cuya primera fila es OPPS. Por eso solo ocurre si se cambia la prioridad de `varUserUnidad` (B2 en la sección 4.1) sin respetar la regla de la sección 7.
3. **`varUserUnidad` llega a otros flujos.** Si un usuario con `varUserUnidad = "Admin"` llegara al editor, `OPPSpdf` intentaría escribir "Admin" en `UnidadComentario`, cuyas opciones son OPPS e INI. Hoy no puede llegar, por lo explicado en 3.2.
4. **"Crear nuevo proyecto" está visible para todos**, incluidos Admin e INI.

---

## 4. Propuesta de cambios exactos

### 4.0 Resumen de cambios

| Dónde | Cambio | Afecta a quien no es Admin |
|---|---|---|
| `App.OnStart` | Se añaden `varEsAdmin` y `varEsOPPS`; `varUserUnidad` queda igual | No: dos consultas ligeras más al abrir la app |
| `scrInicio.OnVisible` | Se recalculan `varEsAdmin` y `varEsOPPS`; para Admin se construye `colPersonasAdmin` | No: dos consultas ligeras al entrar a Inicio |
| `btnActualizarInicio_2.Visible` | `=varEsOPPS` (cambio 5) | **Sí, a propósito**: deja de verse para INI y para quien solo es Admin |
| `ctnPieInicio_1 › cmbPersonaAdminInicio` (nuevo) | Combo de personas, `Visible: =varEsAdmin` | No: no se ve y no ocupa espacio en un contenedor de diseño automático |
| `Gallery2.Items` | `If(<Admin con persona elegida>, <vista Admin>, <fórmula original>)` | No (demostración en 4.4) |
| `lblEstadoInicio_1.Text` | `If(<Admin con persona elegida>, <contadores de esa persona>, <texto original>)` | No |

Variables y colecciones nuevas, sin choques de nombre con la app actual (comprobado con grep):
- `varEsAdmin` y `varEsOPPS` (booleanas).
- `varPersonaAdmin`: registro `{Correo, Nombre}` que fija el combo.
- `colPersonasAdmin`: colección con las personas del combo.

Los fragmentos usan la sangría exacta de los `.pa.yaml`. `B_scrInicio_propuesta.pa.yaml` y `B_App_propuesta.pa.yaml` ya los tienen aplicados.

### 4.1 (b) Detección robusta del rol Admin (y del rol OPPS)

**Expresión.** Se usa `!IsBlank(LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "Admin", ID))`.
- Pregunta por **el rol**, no por "la primera fila", así que funciona con cualquier número de filas y en cualquier orden.
- Se puede delegar: según `DataSources.json`, `Email` admite `eq`/`startswith`, `Seccion` (Choice) admite `eq` y la tabla admite `and`. El comprobador tampoco marca avisos en `srcCrear` para `Filter(OPPSencargados, Seccion.Value = "OPPS")`.
- Se usa `LookUp(..., ID)` en lugar de `CountRows`/`IsEmpty(Filter(...))` para no provocar avisos de delegación. Con `Filter(OPPSencargados, Email = … && Seccion.Value = "Admin")` el resultado sería el mismo.

**Dónde se inicializa: en los dos sitios.**
- En `App.OnStart`, para que la variable exista en toda la app.
- En `scrInicio.OnVisible`, porque:
  1. con `usenonblockingonstartrule: true` no conviene depender del orden de ejecución de `OnStart`;
  2. Inicio es la primera pantalla, así que su `OnVisible` corre al abrir la app;
  3. el rol se actualiza cada vez que el usuario vuelve a Inicio.
- Las dos asignaciones calculan lo mismo a partir de la lista, así que no importa cuál termine primero.

`App.OnStart` propuesto. El bloque original de `varUserUnidad` queda **sin cambios** y las dos variables se añaden debajo:

```yaml
App:
  Properties:
    OnStart: |-
      =Set(verContainerAttchments,false);
      Set(verContainerComentarios,false);


      Set(verRotation,270);
      Set(timerSCRInicio,false);
      Set(timerSCRInicio,true);
      //búsqueda de la unidad del usuario.
      Set(
          varUserUnidad,
          LookUp(
              OPPSencargados,
              Email = Lower(User().Email),
              Seccion.Value
          )
      );
      // Roles del usuario. Un mismo correo puede tener varias filas en OPPSencargados
      // (p. ej. OPPS y Admin): cada rol se consulta por separado (consultas delegables).
      Set(
          varEsAdmin,
          !IsBlank(
              LookUp(
                  OPPSencargados,
                  Email = Lower(User().Email) && Seccion.Value = "Admin",
                  ID
              )
          )
      );
      Set(
          varEsOPPS,
          !IsBlank(
              LookUp(
                  OPPSencargados,
                  Email = Lower(User().Email) && Seccion.Value = "OPPS",
                  ID
              )
          )
      );



      Clear(colRevision);
    Theme: =PowerAppsTheme
```

En Studio, el objeto `App` no se pega como YAML. Hay que seleccionar **App › OnStart** y pegar esta fórmula:

```
=Set(verContainerAttchments,false);
Set(verContainerComentarios,false);


Set(verRotation,270);
Set(timerSCRInicio,false);
Set(timerSCRInicio,true);
//búsqueda de la unidad del usuario.
Set(
    varUserUnidad,
    LookUp(
        OPPSencargados,
        Email = Lower(User().Email),
        Seccion.Value
    )
);
// Roles del usuario. Un mismo correo puede tener varias filas en OPPSencargados
// (p. ej. OPPS y Admin): cada rol se consulta por separado (consultas delegables).
Set(
    varEsAdmin,
    !IsBlank(
        LookUp(
            OPPSencargados,
            Email = Lower(User().Email) && Seccion.Value = "Admin",
            ID
        )
    )
);
Set(
    varEsOPPS,
    !IsBlank(
        LookUp(
            OPPSencargados,
            Email = Lower(User().Email) && Seccion.Value = "OPPS",
            ID
        )
    )
);



Clear(colRevision);
```

`scrInicio.OnVisible` propuesto. Reemplaza las líneas 20-23; las tres primeras líneas no cambian. Incluye la carga de `colPersonasAdmin` de la sección 4.3:

```yaml
      OnVisible: |-
        =If(lblEstadoInicio_1.Visible=true,Set(timerSCRInicio,true));
        Set(timerSCRInicio,false);
        Set(timerSCRInicio,true);
        // Roles del usuario: se recalculan en cada entrada a Inicio y no dependen de App.OnStart.
        // Un mismo correo puede tener varias filas en OPPSencargados (p. ej. OPPS y Admin).
        Set(
            varEsAdmin,
            !IsBlank(
                LookUp(
                    OPPSencargados,
                    Email = Lower(User().Email) && Seccion.Value = "Admin",
                    ID
                )
            )
        );
        Set(
            varEsOPPS,
            !IsBlank(
                LookUp(
                    OPPSencargados,
                    Email = Lower(User().Email) && Seccion.Value = "OPPS",
                    ID
                )
            )
        );
        // Personas con proyectos para el filtro de Admin (solo se calcula si el usuario es Admin).
        // La primera opción, "(Mis proyectos)", devuelve la vista normal del Admin.
        If(
            varEsAdmin,
            ClearCollect(
                colPersonasAdmin,
                {Correo: "", Nombre: "(Mis proyectos)"}
            );
            Collect(
                colPersonasAdmin,
                Sort(
                    ForAll(
                        Filter(
                            Distinct(
                                Ungroup(
                                    ForAll(
                                        OPPSproyectos As p,
                                        {
                                            Personas: Table(
                                                {Correo: Lower(p.'Supervisor_OPPS: Email'.Value)},
                                                {Correo: Lower(p.'Encargado_OPPS: Email'.Value)},
                                                {Correo: Lower(p.'Encargado_INI: Email'.Value)},
                                                {Correo: Lower(p.'Created By'.Email)}
                                            )
                                        }
                                    ),
                                    Personas
                                ),
                                Correo
                            ),
                            !IsBlank(Value)
                        ) As c,
                        {
                            Correo: c.Value,
                            Nombre: Coalesce(
                                LookUp(OPPSencargados, Email = c.Value, Encargado.DisplayName),
                                LookUp(OPPSproyectos, 'Created By'.Email = c.Value, 'Created By'.DisplayName),
                                c.Value
                            )
                        }
                    ),
                    Nombre,
                    SortOrder.Ascending
                )
            );
            // Si la persona elegida ya no aparece en ningún proyecto, se quita el filtro.
            If(
                !IsBlank(varPersonaAdmin.Correo) &&
                IsBlank(LookUp(colPersonasAdmin, Correo = varPersonaAdmin.Correo, Correo)),
                Set(varPersonaAdmin, Blank())
            )
        )
```

**Alternativa sin variables** (no verificada en esta app): fórmulas con nombre en `App.Formulas`, por ejemplo `nfEsAdmin = !IsBlank(LookUp(OPPSencargados, Email = Lower(User().Email) && Seccion.Value = "Admin", ID));`. Siempre están al día y no dependen del orden de `OnStart`, pero no se revisó si esta versión de Studio las acepta en el YAML, así que no se incluyen en la propuesta.

**B2 (opcional): fijar la unidad de trabajo de un Admin que también es OPPS o INI.** Para aplicarlo, borre de `App.OnStart` el bloque original `Set(varUserUnidad, …)` y pegue este **después** de `Set(varEsOPPS, …)`, porque depende de `varEsAdmin` y `varEsOPPS`.
- Para quien no es Admin, la rama `else` es la consulta de hoy.
- Para un Admin con una sola fila, devuelve "Admin", igual que hoy.
- Para Admin + OPPS devuelve "OPPS", y para Admin + INI devuelve "INI", sin importar el orden de las filas.
- **No lo aplique sin antes** corregir `OPPScreateSupEncargados` o cumplir la regla de la sección 7: con B2, un Admin + OPPS cuya fila Admin tenga menor ID podría asignar especialistas, y el flujo convertiría su fila Admin en INI (sección 3.4).

```yaml
      Set(
          varUserUnidad,
          If(
              varEsAdmin,
              Coalesce(
                  If(varEsOPPS, "OPPS"),
                  LookUp(
                      OPPSencargados,
                      Email = Lower(User().Email) && Seccion.Value = "INI",
                      Seccion.Value
                  ),
                  "Admin"
              ),
              LookUp(
                  OPPSencargados,
                  Email = Lower(User().Email),
                  Seccion.Value
              )
          )
      );
```

### 4.2 (a) `btnActualizarInicio_2` visible solo para integrantes de OPPS

Se añade una sola línea: `Visible: =varEsOPPS`, entre `Text` y `Width`. El bloque completo propuesto queda así:

```yaml
                  - btnActualizarInicio_2:
                      Control: Classic/Button@2.2.0
                      Properties:
                        BorderColor: =RGBA(0, 62, 108, 1)
                        Color: =RGBA(0, 62, 108, 1)
                        Fill: =RGBA(255, 255, 255, 1)
                        FillPortions: =0.14
                        Font: =Font.'Segoe UI'
                        Height: =38
                        OnSelect: |-
                          =Refresh(OPPSproyectos);


                          Set(crearOtraPlanta,false);


                          Set(crearPlanta,true);
                          Set(AgregarEncargado,false);
                          Set(VerPlanta,false);


                          Set(varProyectoApp,0);

                          Navigate(srcCrear);
                        RadiusBottomLeft: =6
                        RadiusBottomRight: =6
                        RadiusTopLeft: =6
                        RadiusTopRight: =6
                        Size: =11
                        Text: ="Crear nuevo proyecto"
                        Visible: =varEsOPPS
                        Width: =150
```

- `varEsOPPS` es verdadera si el correo tiene **alguna** fila con `Seccion = "OPPS"`, aunque también tenga otras. Mientras la variable está vacía, por ejemplo en el primer instante de carga, el botón no se ve; es el valor seguro.
- Al ocultarse, la etiqueta y `btnActualizarInicio_1` ocupan su espacio, porque es un contenedor de diseño automático.
- Si el Admin también debe poder crear proyectos, use `Visible: =varEsOPPS || varEsAdmin`.
- **Atención:** con este cambio **INI deja de poder crear proyectos**. Hoy todos los proyectos los creó `caejaen@pancanal.com`, que es INI. El flujo `OPPScreateFolderProy` crea el elemento con la conexión del usuario que lo invoca (`Create_item` usa `shared_sharepointonline-2`, con `"source": "Invoker"`), así que la columna "Creado por" es quien pulsó "Crear planta".

### 4.3 (c) Combo de personas, visible solo para Admin

Se inserta en `ctnPieInicio_1`, justo después de `Combobox2_1`. En el original, eso es después de la línea 224 y antes de `- Container2:`.

```yaml
                  - cmbPersonaAdminInicio:
                      Control: ModernCombobox@1.1.2
                      Properties:
                        AccessibleLabel: ="Filtrar proyectos por persona (solo Admin)"
                        DefaultSelectedItems: |-
                          =If(
                              IsBlank(varPersonaAdmin.Correo),
                              Filter(colPersonasAdmin, IsBlank(Correo)),
                              Filter(colPersonasAdmin, Correo = varPersonaAdmin.Correo)
                          )
                        InputTextPlaceholder: ="Persona con proyectos (Admin)."
                        ItemDisplayText: |-
                          =ThisItem.Nombre &
                          If(IsBlank(ThisItem.Correo), "", " (" & ThisItem.Correo & ")")
                        Items: =colPersonasAdmin
                        LayoutMinHeight: =16
                        LayoutMinWidth: =16
                        OnChange: =Set(varPersonaAdmin, Self.Selected)
                        SelectMultiple: =false
                        Visible: =varEsAdmin
                        Width: =260
```

**Comportamiento**
- **Origen de la lista.** `Items` es la colección `colPersonasAdmin`, que se arma en `scrInicio.OnVisible` (fragmento de 4.1) y solo si `varEsAdmin`.
  - Primero una opción **"(Mis proyectos)"** con `Correo` vacío, que devuelve la vista normal del Admin.
  - Después, ordenadas por nombre, todas las personas que aparecen en algún proyecto como `Supervisor_OPPS`, `Encargado_OPPS`, `Encargado_INI` o creador (`'Created By'`).
  - El nombre sale de `OPPSencargados.Encargado.DisplayName`. Si la persona no está en esa lista, sale de `'Created By'.DisplayName`, y si tampoco, se muestra el correo.
- **Lista con los datos de hoy:** "(Mis proyectos)", "caejaen - Carlos Jaen (caejaen@pancanal.com)" y "est-kreyes - Kelly Reyes (est-kreyes@pancanal.com)". `est-jfumarola` y `cpitti` no tienen proyectos y no aparecen.
- **Selección estable.** `OnChange` guarda la elección en `varPersonaAdmin`, y la lista y el encabezado leen esa variable, no el control. `DefaultSelectedItems` vuelve a marcar la persona guardada si el control se reinicia, por ejemplo cuando `OnVisible` reconstruye la colección. Si la persona deja de tener proyectos, `OnVisible` borra `varPersonaAdmin`. `Timer4` y `btnActualizarInicio_1` no reinician el combo.
- **Búsqueda.** `IsSearchable` vale `true` por defecto en la plantilla `modernCombobox` 1.1.2 (`Templates.json`), y el texto que se busca es el que muestra `ItemDisplayText`: nombre y correo. **No se pudo verificar sin Studio** si busca "contiene" o "empieza por". Con "empieza por", basta escribir el alias, porque los nombres de este directorio empiezan por él ("est-kreyes - Kelly Reyes"). Si se necesita "contiene" en nombre y correo con seguridad, use `Classic/ComboBox@2.4.0` con `DisplayFields: =["Nombre","Correo"]`, `SearchFields: =["Nombre","Correo"]` e `IsSearchable: =true`. Ese tipo de control ya se usa en esta pantalla (`cmbPersonaNueva_1`) y su búsqueda por defecto es `Search(...)`.
- **Ancho.** Solo para Admin, la barra necesita 882 + 260 + 8 = 1150 px como mínimo, o 982 px si el Admin no es OPPS y el botón de crear está oculto. Cabe en los 1342 px de la barra. Para los demás usuarios el combo no existe a efectos de diseño.
- **Limitación.** El `ForAll` sobre `OPPSproyectos` no se delega: solo recorre las primeras 500 filas (por ID), igual que hoy `Gallery2`. Si la lista pasa de 500 proyectos, las personas que solo aparezcan en proyectos posteriores no saldrán en el combo. La alternativa escalable es armar la lista desde `OPPSencargados` y comprobar cada persona con un `LookUp` delegable sobre `OPPSproyectos`, pero así se pierden los creadores que no estén en OPPSencargados.

### 4.4 (d) Nueva `Gallery2.Items`

Reemplaza las líneas 250-272:

```yaml
                              Items: |-
                                =If(
                                    varEsAdmin && !IsBlank(varPersonaAdmin.Correo),
                                    // Solo Admin con una persona elegida en cmbPersonaAdminInicio: proyectos donde
                                    // esa persona es Supervisor OPP-S, Especialista OPP-S, Encargado INI o creador.
                                    // El Filter interno es delegable; estado y año se aplican igual que en la original.
                                    Sort(
                                        Filter(
                                            Filter(
                                                OPPSproyectos,
                                                'Supervisor_OPPS: Email'.Value = varPersonaAdmin.Correo ||
                                                'Encargado_OPPS: Email'.Value = varPersonaAdmin.Correo ||
                                                'Encargado_INI: Email'.Value = varPersonaAdmin.Correo ||
                                                'Created By'.Email = varPersonaAdmin.Correo
                                            ),
                                            (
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
                                        Dias_Faltantes,
                                        SortOrder.Ascending
                                    ),
                                    // Cualquier otro usuario (y Admin sin persona elegida): fórmula original, sin cambios.
                                    Sort(
                                        Filter(
                                            OPPSproyectos,
                                            (
                                                Lower('Encargado_INI: Email'.Value) = Lower(User().Email) ||
                                                Lower('Supervisor_OPPS: Email'.Value) = Lower(User().Email) ||
                                                Lower(User().Email) in Lower('Encargado_OPPS: Email'.Value)
                                            ) &&
                                            (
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
                                        Dias_Faltantes,
                                        SortOrder.Ascending
                                    )
                                )
```

**Demostración de que, para cualquier usuario que no sea Admin, el resultado es EXACTAMENTE el de hoy**

1. La fórmula es `If(C, A, B)`, con `C = varEsAdmin && !IsBlank(varPersonaAdmin.Correo)`. **B** es la fórmula original completa: mismo origen, mismo filtro, mismo `Sort`. Al construir la propuesta, el script comparó B, sin los 4 espacios de sangría añadidos, con la fórmula original: son **idénticas carácter por carácter** (resultado en la sección 8).
2. Para un usuario que no es Admin, `varEsAdmin` es `false`, porque el `LookUp` no encuentra una fila Admin con su correo. Mientras la variable aún no se calcula, vale vacío (`Blank`), y `Blank && …` también da `false`. En los dos casos C es falsa y `If` devuelve B.
3. `varPersonaAdmin` solo se modifica en `cmbPersonaAdminInicio.OnChange`, y ese control tiene `Visible: =varEsAdmin`. Aunque un no Admin tuviera algo en esa variable, C exige `varEsAdmin`.
4. Un Admin que no ha elegido persona, o que elige "(Mis proyectos)" (con `Correo` vacío), también recibe B: ve lo mismo que hoy.
5. En B no cambia nada que afecte la delegación ni el límite de filas: el `Filter` sigue siendo el mismo y se resuelve igual, en el dispositivo y sobre las primeras 500 filas. El orden alfabético de `Dias_Faltantes` también se mantiene.

**Rama Admin (A)**
- El `Filter` interior compara los tres correos proyectados y `'Created By'.Email` **con `=` y sin `Lower`**. Según `DataSources.json`, `'Supervisor_OPPS: Email'.Value` (`Supervisor_OPPS/Email`), `'Encargado_OPPS: Email'.Value`, `'Encargado_INI: Email'.Value` y `'Created By'.Email` (`Author/EMail`) admiten `eq`, y la tabla admite `or`. Por eso **debería delegarse** y la comparación en SharePoint no distingue mayúsculas de minúsculas. Lo apoya el comprobador: en `lblEstadoInicio_1.Text` marca `in`, `||` y `&&`, pero ninguno de los `=` sobre estas mismas columnas proyectadas.
- El `Filter` exterior aplica estado y año con **las mismas expresiones** de la fórmula original, sobre los proyectos de esa persona.
- El orden es el mismo: `Dias_Faltantes` ascendente, como texto. Así el Admin ve la lista igual que la vería esa persona.
- **Ejemplo con los datos de hoy:** con "est-kreyes - Kelly Reyes" y año 2026 salen los 5 proyectos (144-148), en el mismo orden de 2.1.
- **Creador:** la línea `'Created By'.Email = varPersonaAdmin.Correo` es opcional. Si no se quiere contar al creador, quítela aquí, en `lblEstadoInicio_1.Text` y en la línea `{Correo: Lower(p.'Created By'.Email)}` de `scrInicio.OnVisible`.

### 4.5 Delegación: hoy y con la propuesta

| Fórmula | Hoy (`AppCheckerResult.sarif`) | Con la propuesta |
|---|---|---|
| `App.OnStart` (`varUserUnidad`) | Sin avisos | Igual. `varEsAdmin` y `varEsOPPS`: `Email eq … and Seccion eq …`, delegables según el conector; no se esperan avisos |
| `Gallery2.Items` | 6 avisos `app-SuggestRemoteExecutionHint`: `Lower`, `=`, `\|\|` ×2, `&&` ×2. Todo se filtra en el dispositivo sobre las **primeras 500 filas** de OPPSproyectos | **Rama no Admin:** mismos avisos y mismo límite (sin empeorar). **Rama Admin:** el filtro por persona se delega; probablemente aparezcan avisos en el `Filter` exterior (`Year`, `IsBlank(...) \|\| ...`), que solo afecta a los proyectos de esa persona y no a las primeras 500 filas de la lista (mejora) |
| `lblEstadoInicio_1.Text` | 12 avisos: `in` ×3 (`app-SuggestRemoteExecutionHint-InOpRhs`), `\|\|` ×6, `&&` ×3. Todo en el dispositivo, primeras 500 filas | **Rama no Admin:** igual. **Rama Admin:** el filtro por persona se delega y los conteos se hacen en el dispositivo (`Estado` solo admite `eq`, así que `<> "Completado"` no se delega). `CountRows` nunca se delega en SharePoint |
| `colPersonasAdmin` (en `OnVisible`) | No existe | `ForAll` sobre OPPSproyectos no se delega (primeras 500 filas); los `LookUp` por persona sí. **Solo se ejecuta para Admin** |

Límite de filas actual: `DefaultConnectedDataSourceMaxGetRowsCount = 500` en `Properties.json`. Hoy OPPSproyectos tiene 5 elementos. En Inicio hay otros avisos que la propuesta no toca: `btnAccion1Inicio.DisplayMode`/`OnSelect`, `btnAccion2Inicio.DisplayMode`/`OnSelect`, `Label3_1.Text`, `Button3.OnSelect` y `Gallery5_1.Items`.

No se puede ejecutar el comprobador de Studio sin abrir la app, así que la columna "Con la propuesta" es una deducción a partir de las capacidades del conector guardadas en el `.msapp`. Hay que confirmarla en Studio.

### 4.6 (Opcional) Vista Admin en solo lectura

Si un Admin también es OPPS o INI, mientras mira los proyectos de otra persona verá las acciones de su unidad sobre proyectos que no son suyos. Por ejemplo, "Finalizar revisión" para OPPS, porque `lblAccionesInicio` solo mira la unidad y no si el usuario está asignado. Si eso no se desea, sin tocar las 13 fórmulas de 2.4:
- En `App.OnStart`, después de calcular `varUserUnidad`, añada `Set(varUserUnidadPropia, varUserUnidad);`.
- Use este `OnChange` para `cmbPersonaAdminInicio`:

```yaml
                        OnChange: |-
                          =Set(varPersonaAdmin, Self.Selected);
                          // Mientras se ve a otra persona, la app queda en solo lectura
                          Set(
                              varUserUnidad,
                              If(IsBlank(Self.Selected.Correo), varUserUnidadPropia, "Admin")
                          )
```

Con "Admin", todas las fórmulas de 2.4 dejan los controles en solo lectura, como se describe en 3.2. Este cambio no se incluyó en los archivos de propuesta.

---

## 5. Contadores del encabezado con el combo de Admin

**Recomendación: sí deben seguir al combo**, y solo cuando un Admin elige a una persona. Si la lista muestra los proyectos de esa persona y el encabezado sigue con los números del Admin (normalmente 0), los dos no cuadran. Para que se vea que no son los números del Admin, el texto cambia "Bienvenido(a) …" por **"Vista Admin: <nombre>"**. Los criterios son los mismos que los contadores originales:
- sin filtro de estado ni de año;
- "asignadas" = no completadas;
- "próximas a vencer" y "vencidas" según `Estado`.

La participación se define igual que en la rama Admin de `Gallery2`, con creador incluido.

`lblEstadoInicio_1.Text` propuesto. Reemplaza las líneas 97-134. La rama de los demás usuarios es el texto original; el script comprobó que es idéntica carácter por carácter.

```yaml
                        Text: |-
                          =If(
                              varEsAdmin && !IsBlank(varPersonaAdmin.Correo),
                              // Vista Admin: contadores de la persona elegida en cmbPersonaAdminInicio,
                              // con los mismos criterios de estado que los contadores originales.
                              With(
                                  {
                                      proyPersona: Filter(
                                          OPPSproyectos,
                                          'Supervisor_OPPS: Email'.Value = varPersonaAdmin.Correo ||
                                          'Encargado_OPPS: Email'.Value = varPersonaAdmin.Correo ||
                                          'Encargado_INI: Email'.Value = varPersonaAdmin.Correo ||
                                          'Created By'.Email = varPersonaAdmin.Correo
                                      )
                                  },
                                  "Vista Admin: " & varPersonaAdmin.Nombre & " "&" "&" "&
                                  " | Plantas asignadas: " &
                                  CountRows(Filter(proyPersona, Estado.Value <> "Completado")) &" "&" "&" "&
                                  " | Plantas próximas a vencer: " &
                                  CountRows(Filter(proyPersona, Estado.Value = "Próximo a vencer")) &" "&" "&" "&
                                  " | Plantas vencidas: " &
                                  CountRows(Filter(proyPersona, Estado.Value = "Vencido"))
                              ),
                              // Resto de usuarios (y Admin sin persona elegida): texto original, sin cambios.
                              "Bienvenido(a) " & User().FullName & " "&" "&" "&" "&" "&" "&
                              " | Plantas asignadas: " &
                              CountRows(
                                  Filter(
                                      OPPSproyectos,
                                      (
                                          User().Email = 'Supervisor_OPPS: Email'.Value ||
                                          User().Email in 'Encargado_OPPS: Email'.Value ||
                                          User().Email = 'Encargado_INI: Email'.Value
                                      ) &&
                                      Estado.Value <> "Completado"
                                  )
                              ) &" "&" "&" "&" "&" "&
                              " | Plantas próximas a vencer: " &
                              CountRows(
                                  Filter(
                                      OPPSproyectos,
                                      (
                                          User().Email = 'Supervisor_OPPS: Email'.Value ||
                                          User().Email in 'Encargado_OPPS: Email'.Value ||
                                          User().Email = 'Encargado_INI: Email'.Value
                                      ) &&
                                      Estado.Value = "Próximo a vencer"
                                  )
                              ) &" "&" "&" "&" "&" "&
                              " | Plantas vencidas: " &
                              CountRows(
                                  Filter(
                                      OPPSproyectos,
                                      (
                                          User().Email = 'Supervisor_OPPS: Email'.Value ||
                                          User().Email in 'Encargado_OPPS: Email'.Value ||
                                          User().Email = 'Encargado_INI: Email'.Value
                                      ) &&
                                      Estado.Value = "Vencido"
                                  )
                              )
                          )
```

Notas:
- **Ejemplo.** Con "est-kreyes - Kelly Reyes" el texto sería "Vista Admin: est-kreyes - Kelly Reyes | Plantas asignadas: 3 | Plantas próximas a vencer: 0 | Plantas vencidas: 0".
- **Ancho.** `lblEstadoInicio_1` ya se queda corto para el texto original (`Size` 12, negrita, alto 38). Con el combo de Admin visible la etiqueta se estrecha un poco más; el texto de la vista Admin es más corto que el original.
- **Contadores siempre en 0.** "Próximas a vencer" y "vencidas" seguirán en 0 mientras `Estado` no tenga esos valores; el cambio 1, el flujo diario, sigue pendiente. Para el usuario que pidió el cambio sería más útil calcularlos a partir de `Dias_Faltantes` o `Fecha_vencimiento`, pero eso **cambia lo que ven todos** y no forma parte de este encargo. Debe coordinarse con el análisis del flujo diario (`E_dias_faltantes.md`). Ojo: `OPPSdiasfaltantes`, `Update_item` y `Update_item_1` escriben `"item/Estado/Value": "Próximo a vencer"` y `"Vencido"`. Eso **reemplaza** el estado del proceso, y las acciones de `lblAccionesInicio` dejarían de aparecer.

---

## 6. Plan de prueba en Studio (antes de publicar)

1. **Pegar los cambios.**
   - Pegue el `OnStart` en App.
   - Reemplace la pantalla con `B_scrInicio_propuesta.pa.yaml`, o aplique los fragmentos de la sección 4.
   - Compruebe que no hay errores de fórmula. En el comprobador, los avisos nuevos de delegación deben aparecer solo en las ramas Admin y en `scrInicio.OnVisible` (`ForAll`).
2. **Como OPPS** (por ejemplo `est-kreyes`):
   - "Crear nuevo proyecto" se ve y el combo no.
   - La lista, el orden y el encabezado son iguales a la versión publicada.
3. **Como INI** (`caejaen`):
   - "Crear nuevo proyecto" **no** se ve; confirme que se acepta así (sección 7).
   - La lista y el encabezado no cambian.
4. **Como Admin** (agregue una fila de prueba con `Seccion = Admin`):
   - El combo se ve, con "(Mis proyectos)" marcado y la vista normal.
   - Al elegir a `est-kreyes` salen los 5 proyectos de 2026 y "Vista Admin: …". Los filtros de estado y año siguen funcionando.
   - "(Mis proyectos)" devuelve la vista normal.
   - La elección se mantiene después de 15 s (`Timer4`) y al volver de "Ver trazabilidad".
   - La búsqueda funciona escribiendo parte del nombre o del correo.
5. **Varias filas** (OPPS + Admin): `varEsAdmin` y `varEsOPPS` deben ser verdaderas, y el combo y "Crear nuevo proyecto" deben verse. **No** use "Crear encargado" con ese usuario mientras `OPPScreateSupEncargados` no esté corregido, salvo que su fila Admin tenga un ID mayor que la de OPPS.

---

## 7. Riesgos y preguntas abiertas

**Riesgos**
- **INI no podrá crear proyectos** cuando `btnActualizarInicio_2` sea solo para OPPS. Hoy el único creador es `caejaen` (INI, propietario de la app).
- **`OPPScreateSupEncargados` puede quitar el rol Admin.** Toma la primera fila por correo (`$top 1`) y reescribe `Seccion` (sección 3.4). Mientras no se corrija el flujo (por ejemplo, filtrando por `Email` y `Seccion` y sin modificar la `Seccion` de filas existentes), aplique esta **regla de operación**: a quien sea Admin y además OPPS o INI, créele la fila Admin **después** de su fila de trabajo, para que tenga un ID mayor. Una persona que **solo** es Admin y es elegida como especialista pasará a OPPS. Que SharePoint devuelva "menor ID primero" es lo habitual, pero no se comprobó.
- **Comportamiento del `ModernCombobox` sin verificar.** No se pudo comprobar sin Studio cómo busca (contiene o empieza por) ni si conserva la selección cuando cambia `Items`. La propuesta lo mitiga con `varPersonaAdmin` y `DefaultSelectedItems`.
- **Columna "Creado por".** Se usa como `'Created By'` (nombre para mostrar en `DataSources.json`: `"Author": "Created By"`). Hasta ahora la app no la usaba en ninguna fórmula.
- **Límite de 500 filas** en el `ForAll` de `colPersonasAdmin` y en la rama no Admin (como hoy).
- **Avisos de delegación nuevos** en las ramas Admin: son esperados y no cambian lo que ven los demás usuarios.
- **Problemas que la propuesta no corrige** para no cambiar lo que ven los no Admin:
  - el orden alfabético de `Dias_Faltantes`. Si se quisiera arreglar para todos, bastaría ordenar por un número, por ejemplo `Sort(..., Value(Coalesce(Dias_Faltantes, "0")), SortOrder.Ascending)` en las dos ramas (la app ya usa `Value(Coalesce(ThisItem.Dias_Faltantes, "0"))` en `Subtitle3_10`), pero cambiaría el orden que ven todos;
  - los contadores que dependen de valores de `Estado` que no existen;
  - `=` sin `Lower` en el encabezado;
  - `varLimpiarCombo` sin lectores.

**Preguntas abiertas**
1. ¿Se confirma que "Crear nuevo proyecto" (`btnActualizarInicio_2`) debe ocultarse a INI, incluido `caejaen`? ¿O la petición se refería a "Actualizar biblioteca OPP-S" (`btnActualizarInicio_1`)? ¿El Admin debe verlo?
2. ¿Quien creó el proyecto debe contar como persona que "participa", en el filtro y en los contadores?
3. Un Admin sin persona elegida, ¿debe ver solo sus proyectos (propuesta actual, como hoy) o todos?
4. ¿Habrá Admin que también sean OPPS o INI? Si es así, ¿se aplica B2? ¿La vista Admin debe ser de solo lectura (4.6)? ¿Quién corrige `OPPScreateSupEncargados`?
5. ¿Se redefinen "próximas a vencer" y "vencidas" según `Dias_Faltantes` o `Fecha_vencimiento` junto con el flujo diario?

---

## 8. Validación de los archivos de propuesta

Un script en Python (PyYAML 6.0.3) aplicó los fragmentos sobre copias de `scrInicio.pa.yaml` y `App.pa.yaml`. Antes de reemplazar, comprobó el contenido de cada línea de anclaje. Después:
- volvió a leer los dos archivos como YAML;
- verificó que ningún otro control o propiedad cambió;
- comparó las ramas no Admin con las fórmulas originales;
- revisó que paréntesis, llaves y corchetes estén balanceados (sin contar cadenas ni comentarios).

Resultado:

```text
Controles nuevos: ['cmbPersonaAdminInicio']
Orden de hijos de ctnPieInicio_1 (propuesta): ['lblEstadoInicio_1', 'btnActualizarInicio_1', 'btnActualizarInicio_2', 'Combobox2', 'Combobox2_1', 'cmbPersonaAdminInicio']
Gallery2.Items: rama no-Admin idéntica a la original = True
lblEstadoInicio_1.Text: rama no-Admin idéntica a la original = True
Fórmulas revisadas (delimitadores balanceados): App.OnStart, Gallery2.Items, btnActualizarInicio_2.Visible, cmbPersonaAdminInicio.AccessibleLabel, cmbPersonaAdminInicio.DefaultSelectedItems, cmbPersonaAdminInicio.InputTextPlaceholder, cmbPersonaAdminInicio.ItemDisplayText, cmbPersonaAdminInicio.Items, cmbPersonaAdminInicio.LayoutMinHeight, cmbPersonaAdminInicio.LayoutMinWidth, cmbPersonaAdminInicio.OnChange, cmbPersonaAdminInicio.SelectMultiple, cmbPersonaAdminInicio.Visible, cmbPersonaAdminInicio.Width, lblEstadoInicio_1.Text, scrInicio.OnVisible
App.Theme sin cambios = True
App.OnStart contiene el bloque original de varUserUnidad = True
diff scrInicio (+añadidas/-quitadas): (205, 55)
diff App (+añadidas/-quitadas): (22, 0)
PROBLEMAS:
ninguno
```

No se probó en Power Apps Studio. La sintaxis de Power Fx (`Ungroup`, `Distinct`, `'Created By'`, `As`) y el comportamiento del combo moderno deben confirmarse con el plan de la sección 6.
