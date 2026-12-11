# D. srcCrear (fecha de vencimiento), OPPScreateFolderProy, scrEditorPdf, scrTrazabilidad y navegación al editor

Fuente analizada (solo lectura): `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\*.pa.yaml`, el paquete `D:\FLUJOS OPPS\backup final\app\OPP-S__version_20261026T175905Z.msapp` (se leyó en memoria con `unzip -p`, sin extraerlo), `D:\FLUJOS OPPS\backup final\flujos\*.json`, `D:\FLUJOS OPPS\backup final\sharepoint\listas\...` y el historial de ejecuciones de OPPScreateFolderProy (consultado en modo solo lectura con `pa_list_runs` y `pa_get_run`). No se cambió nada en Power Platform ni en SharePoint.

Archivos que generé (todos en `D:\ClaudeTemp\OPPS-final\analisis\`):
- `D_crear_otras.md`: este informe.
- `D_srcCrear_propuesto.pa.yaml`: la pantalla **srcCrear completa** con los cambios ya aplicados, en el mismo formato `Screens:` y con CRLF, lista para pegar en Studio. Se generó con reemplazos exactos sobre el original. El parser YAML no da errores y la comparación estructural muestra solo las 20 diferencias previstas (ver 1.8).
- `_D_tmp\srcCrear.diff`: diff unificado entre el original y la propuesta. `_D_tmp\build_srcCrear.js` y `_D_tmp\validar_srcCrear.js` son los scripts que generan y validan la propuesta.

---

## 0. Resumen

- **Selector de fecha.** La fecha de vencimiento se elige en `srcCrear` › `Container1` › **`DatePicker1`** (`ModernDatePicker@1.0.2`). En el YAML no tiene valor por defecto ni límites. Este control **no tiene `StartYear`/`EndYear`**. Según la plantilla dentro del .msapp, sus propiedades equivalentes son `DefaultDate` (entrada), `SelectedDate` (salida), `StartDate` y `EndDate` (límites del rango) e `IsEditable`. Hoy los límites valen `Date(1900, 1, 1)` y `Date(Year(Today())+100, 12, 31)`, es decir, no hay tope.
- **Cálculo de DiasFaltantes.** Se calcula **solo** en `DatePicker1.OnChange` con `DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)` y se guarda en `varDiasFaltantes`. La única validación de fecha es un mínimo de 5 días: si es menor, vacía el selector. **No hay máximo.** En SharePoint, 4 de los 5 proyectos existentes tienen 22, 52, 53 y 67 días.
- **Envío al flujo.** `btnGuardarCrear.OnSelect` envía a `OPPScreateFolderProy.Run` el valor `Text(DatePicker1.SelectedDate)` (texto que depende del idioma del usuario) y `Text(varDiasFaltantes)`.
- **Cómo guarda el flujo los campos.**
  - `Fecha_vencimiento` = `@triggerBody()?['text_5']`
  - `Dias_Faltantes` = `@triggerBody()?['text_6']`
  - `Recibido_OPPS` = `formatDateTime(utcNow(),'yyyy-MM-dd')`, en fecha **UTC**.
  - `Estado` = `"Pendiente por asignar especialista"` (literal)
  - `Seguimiento` = `"Entregado al Supervisor en OPPS."` (literal, en un `Update_item` posterior)
  - El asunto del correo empieza con `"[OPPS]"` y el enlace usa `sourcetime=1790943392747`, distinto del enlace del BRIEF.
- **Las ejecuciones de OPPScreateFolderProy terminan en "Failed".** Lo verifiqué: las **10 últimas ejecuciones** fallan. Revisé dos acción por acción y en ambas falla `Get_files_(properties_only)` con `NotFound`. La causa es que la carpeta se crea con `utcNow()` y luego se busca con `addHours(utcNow(),-5)` un minuto después. El ítem, el correo y `Seguimiento` sí se completan.
- **scrEditorPdf y scrTrazabilidad.** No usan `varUserUnidad`. No contienen nombres de símbolos, asuntos de correo ni enlaces a la app. Aun así, los cambios del BRIEF las afectan de forma indirecta:
  - `pdfZoom` es una variable global de scrEditorPdf. El nuevo zoom del editor **no** debe reutilizarla.
  - scrTrazabilidad muestra una "foto" de `DiasFaltantes` y de `FechaVencimiento` tomada en cada cambio de estado.
  - `OPPStrazabilidad` se dispara con **cualquier** modificación de OPPSproyectos, incluida la actualización diaria de `Dias_Faltantes`.
  - Los SVG históricos conservan los nombres antiguos de los símbolos.
- **Entradas al editor.** Hay **3** llamadas `Navigate(scrEditorImagenFinal_2, ...)`: `scrInicio.Button2` (galería de adjuntos, imágenes), `scrInicio.Button5_1` (reemplazo de un adjunto rechazado) y `scrEditorPdf.btnEditarPagina_3` (una página de PDF). La sección 4 detalla cada una.
- **Propuesta para la fecha** (sección 1.8):
  - `DefaultDate` = hoy + 21.
  - `StartDate` = hoy + 5 (mantiene la regla actual) y `EndDate` = hoy + 21.
  - `OnChange` valida el rango 5 a 21 con `Notify`.
  - `Label1` calcula los días en vivo desde el selector.
  - Nueva etiqueta de ayuda `lblAyudaFechaCrear`.
  - `btnGuardarCrear` vuelve a validar el rango con `Notify` y envía los días calculados en el momento.

---

## 1. srcCrear: fecha de vencimiento, DiasFaltantes y creación

### 1.1 Cómo se llega a srcCrear y cómo funciona la pantalla

La única entrada es `scrInicio.pa.yaml` › `btnActualizarInicio_2` (texto "Crear nuevo proyecto"), en las líneas 178-192:

```yaml
                        OnSelect: |-
                          =Refresh(OPPSproyectos);


                          Set(crearOtraPlanta,false);


                          Set(crearPlanta,true);
                          Set(AgregarEncargado,false);
                          Set(VerPlanta,false);


                          Set(varProyectoApp,0);

                          Navigate(srcCrear);
```

Como `crearPlanta = true`, srcCrear se abre con el panel `ctnEncargadoCrear` ("1. Supervisor encargado", `Visible: =crearPlanta`) y oculta el formulario: `Container1.Visible: =If(ctnEncargadoCrear.Visible=true,false,true)`. El usuario debe pulsar `btnCrearEncargado`. Ese botón ejecuta `OPPScreateSupEncargados.Run(...)`, guarda la respuesta en `varIDOPPSINI`, oculta el panel y **reinicia el formulario, incluido `Reset(DatePicker1)`**. Después se llena el formulario y se pulsa `btnGuardarCrear` ("Crear planta").

Tras la creación, `Timer1` sube los adjuntos con `OPPSpreCreateMultiples` y muestra `ctnNuevoCrear`, con las opciones "Crear nuevo" y "Volver a la vista general".

`srcCrear.OnVisible` (líneas 14-27) **no** reinicia `DatePicker1`, `varDiasFaltantes` ni `varErrorFecha`:

```yaml
      OnVisible: |-
        =
        NewForm(Form1);
        Set(gblLookupSup, {Id: 0, Value: ""});
        Set(gblLookupOpps, {Id: 0, Value: ""});
        Set(gblLookupIni, {Id: 0, Value: ""});
        Set(gblEncargadoLookup, {Id: 0, Value: ""});

        Set(
            gblEstadoCrear,
            "Rellena los datos, adjunta los archivos y pulsa Crear planta."
        );
        Refresh(OPPSencargados);
        Refresh(OPPSproyectos)
```

### 1.2 Control de fecha: `DatePicker1`

Ubicación: `srcCrear` › `ctnRaizCrear` › `ctnCuerpoCrear` › `Container1` (`GroupContainer@1.5.0`, `Variant: GridLayout`, `LayoutGridColumns: =26`, `LayoutGridRows: =16`). Este es el bloque literal del YAML (líneas 298-327):

```yaml
                        - DatePicker1:
                            Control: ModernDatePicker@1.0.2
                            Properties:
                              LayoutGridColumnEnd: =6
                              LayoutGridColumnStart: =1
                              LayoutGridRowEnd: =16
                              LayoutGridRowStart: =14
                              OnChange: |-
                                =Set(
                                    varDiasFaltantes,
                                    DateDiff(
                                        Today(),
                                        DatePicker1.SelectedDate,
                                        TimeUnit.Days
                                    )
                                );

                                If(
                                    varDiasFaltantes < 5,
                                    Set(
                                        varErrorFecha,
                                        "La fecha de vencimiento debe ser mayor a 5 días a partir de hoy."
                                    );
                                    Reset(DatePicker1);
                                    Set(varDiasFaltantes, Blank()),
                                    Set(varErrorFecha, Blank())
                                )
                              Placeholder: ="Seleccione la fecha de vencimiento."
                              X: =633
                              Y: =490
```

**Valores efectivos verificados en el .msapp** (`Controls\233.json`, reglas de `DatePicker1`; el YAML omite los valores por defecto):

```
StartDate [Data] = "Date(1900, 1, 1)"
EndDate [Data] = "Date(Year(Today())+100, 12, 31)"
Placeholder [Data] = "\"Seleccione la fecha de vencimiento.\""
DateTimeZone [Data] = "DateTimeZone.Local"
Format [Data] = "DatePickerFormat.LongAbbreviated"
StartOfWeek [Data] = "StartOfWeek.Sunday"
IsEditable [Data] = "false"
ValidationState [Data] = "ValidationState.None"
```

**Definición de la plantilla `modernDatePicker` 1.0.2** (en `References\Templates.json` del .msapp; copia literal):

```xml
<property name="DefaultDate" localizedName="##DatePicker_DefaultDate##" datatype="date" defaultValue="" isExpr="true" direction="in" isPrimaryInputProperty="true">
<property name="SelectedDate" localizedName="##DatePicker_SelectedDate##" datatype="date" defaultValue="" isExpr="true" direction="out" supportsAutomation="true">
<property name="StartDate" localizedName="##DatePicker_StartDate##" datatype="date" defaultValue="Date(1900, 1, 1)" isExpr="true" direction="in" editable="true">
<property name="EndDate" localizedName="##DatePicker_EndDate##" datatype="date" defaultValue="Date(Year(Today())+100, 12, 31)" isExpr="true" direction="in" editable="true">
<property name="IsEditable" localizedName="##DatePicker_IsEditable##" datatype="Boolean" direction="in" defaultValue="false" isExpr="true" editable="true">
```

Conclusiones:
- `StartYear` y `EndYear` no existen en este control (son del DatePicker clásico). Sus equivalentes son **`StartDate`/`EndDate`**.
- El valor por defecto se fija con **`DefaultDate`**. Hoy está vacío, así que el selector arranca sin fecha.
- `IsEditable = false`: el usuario no puede escribir la fecha, solo elegirla en el calendario.
- **No verificado:** el efecto visual exacto de `StartDate`/`EndDate` en el calendario (por ejemplo, días deshabilitados) requiere probarlo en Studio. Por eso la propuesta valida también en `OnChange` y en el botón.

### 1.3 Cálculo y presentación de DiasFaltantes

- Cálculo: solo en `DatePicker1.OnChange` (literal en 1.2). `varDiasFaltantes` y `varErrorFecha` **solo se usan en srcCrear**; lo comprobé con grep en todas las pantallas.
- `Label1` (líneas 328-365), con `Color: =RGBA(184, 0, 0, 1)`:

```yaml
                              Text: |-
                                =If(
                                    !IsBlank(varErrorFecha),
                                    varErrorFecha & " Fecha mínima permitida: " &
                                    Text(
                                        DateAdd(
                                            Today(),
                                            5,
                                            TimeUnit.Days
                                        ),
                                        "dd/mm/yyyy"
                                    ),
                                    If(
                                        IsBlank(varDiasFaltantes),
                                        "No ha seleccionado una fecha de vencimiento.",
                                        varDiasFaltantes
                                    )
                                )
```

- Etiquetas fijas: `Label1_1.Text: ="Días faltantes hasta la fecha de vencimiento."` y `Label1_2.Text: ="Fecha de vencimiento."`.
- Los botones que hacen `Reset(DatePicker1)` son `icoActualizarCrear` (que tiene `Visible: =false`), `btnLimpiarCrear`, `btnCrearEncargado`, `btnCrearNueva` y `btnNoCrearNueva`. **Ninguno limpia `varDiasFaltantes` ni `varErrorFecha`**, así que `Label1` puede mostrar un valor anterior después de "Limpiar". Ejemplo, `btnLimpiarCrear.OnSelect` (líneas 192-208):

```yaml
                        OnSelect: |-
                          =Reset(TextInput1);
                          Reset(TextInput1_1);
                          Reset(ComboBox1);
                          Reset(ComboBox1_1);
                          Reset(ComboBox1_2);
                          Reset(DatePicker1);
                          ResetForm(Form1);
                          NewForm(Form1);


                          Set(gblLookupSup, {Id: 0, Value: ""});
                          Set(gblLookupOpps, {Id: 0, Value: ""});
                          Set(gblLookupIni, {Id: 0, Value: ""});


                          Set(gblEstadoCrear, "Formulario en blanco.")
```

### 1.4 `btnGuardarCrear` (copia literal)

`DisplayMode` (líneas 224-227). La validación está comentada, así que el botón siempre queda habilitado:

```yaml
                        DisplayMode: |-
                          =//If(IsBlank(TextInput1.Text)||IsBlank(TextInput1_1.Text)||IsBlank(ComboBox1.Selected)||IsBlank(ComboBox1_1.Selected)||IsBlank(DatePicker1.SelectedDate)||IsBlank(ComboBox1_2.Selected)||CountRows(DataCardValue912.Attachments)=0,DisplayMode.Disabled)

                          DisplayMode.Edit
```

`OnSelect` tal como está en el archivo (línea 231):

```yaml
                        OnSelect: "=If(\r\n    IsBlank(TextInput1.Text) ||\r\n    IsBlank(TextInput1_1.Text) ||\r\n    IsBlank(ComboBox1.Selected) ||\r\n    IsBlank(ComboBox1_1.Selected) ||\r\n    IsBlank(DatePicker1.SelectedDate) ||\r\n    IsBlank(ComboBox1_2.Selected) ||\r\n    CountRows(DataCardValue912.Attachments) = 0,\r\n\r\n    Notify(\r\n        \"Debe completar todos los campos requeridos antes de continuar.\",\r\n        NotificationType.Error\r\n    ),\r\n\r\n    Set(\r\n        varRespFolder,\r\n        OPPScreateFolderProy.Run(\r\n            \"new\",\r\n            TextInput1.Text,\r\n            TextInput1_1.Text,\r\n            ComboBox1.Selected.ID,\r\n            ComboBox1_1.Selected.ID,\r\n            Text(DatePicker1.SelectedDate),\r\n            Text(varDiasFaltantes),\r\n            ComboBox1_2.Selected.Value\r\n        )\r\n    );\r\n\r\n    Set(varRutaFolder, varRespFolder.rutafolder);\r\n    Set(varIDProy, Value(varRespFolder.idproy));\r\n\r\n    Set(varTimerStart, false);\r\n    Set(varTimerStart, true);\r\n\r\n    Set(verLoading,true);\r\n    \r\n    \r\n\r\n)"
```

La misma fórmula una vez decodificada por el parser YAML:

```
=If(
    IsBlank(TextInput1.Text) ||
    IsBlank(TextInput1_1.Text) ||
    IsBlank(ComboBox1.Selected) ||
    IsBlank(ComboBox1_1.Selected) ||
    IsBlank(DatePicker1.SelectedDate) ||
    IsBlank(ComboBox1_2.Selected) ||
    CountRows(DataCardValue912.Attachments) = 0,

    Notify(
        "Debe completar todos los campos requeridos antes de continuar.",
        NotificationType.Error
    ),

    Set(
        varRespFolder,
        OPPScreateFolderProy.Run(
            "new",
            TextInput1.Text,
            TextInput1_1.Text,
            ComboBox1.Selected.ID,
            ComboBox1_1.Selected.ID,
            Text(DatePicker1.SelectedDate),
            Text(varDiasFaltantes),
            ComboBox1_2.Selected.Value
        )
    );

    Set(varRutaFolder, varRespFolder.rutafolder);
    Set(varIDProy, Value(varRespFolder.idproy));

    Set(varTimerStart, false);
    Set(varTimerStart, true);

    Set(verLoading,true);
    
    

)
```

**Correspondencia de argumentos con el desencadenador del flujo** (`triggers.manual.inputs.schema.properties` del JSON):

| # | Argumento en la app | Parámetro del flujo | Título |
|---|---|---|---|
| 1 | `"new"` | `text` | EditCreate |
| 2 | `TextInput1.Text` | `text_1` | Nombre |
| 3 | `TextInput1_1.Text` | `text_2` | Descripcion |
| 4 | `ComboBox1.Selected.ID` | `text_3` | SupervisorOPPS |
| 5 | `ComboBox1_1.Selected.ID` | `text_4` | EncargadoINI |
| 6 | `Text(DatePicker1.SelectedDate)` | `text_5` | FechaVencimiento |
| 7 | `Text(varDiasFaltantes)` | `text_6` | DiasFaltantes |
| 8 | `ComboBox1_2.Selected.Value` | `text_7` | ConceptualFinal |

Los 8 parámetros son `type: string` y todos son `required`.

### 1.5 Fórmulas relacionadas: `Timer1` (subida de adjuntos)

Líneas 1082-1107 (`Duration: =4000`, `Start: =varTimerStart`, `Visible: =false`):

```yaml
            OnTimerEnd: |
              =ForAll(
                  DataCardValue912.Attachments,
                  OPPSpreCreateMultiples.Run(
                      varIDProy
                      ,
                      varRutaFolder,
                      {
                          name: ThisRecord.Name,
                          contentBytes: ThisRecord.Value
                      }
                  )
              );
              Notify("Se ha registrado con éxito su planta arquitectónica.", NotificationType.Success);
              Set(crearOtraPlanta,true);
              Set(varIDProy, Blank());
              Set(varRutaFolder, Blank());
              Set(varRespFolder, Blank());
              Set(varTimerStart, false);
              Set(verLoading,false);
            OnTimerStart: |
              =Set(verLoading,true);
```

La propuesta de la sección 1.8 no toca nada de esto.

### 1.6 Validaciones que existen hoy

1. `DatePicker1.OnChange`: si `varDiasFaltantes < 5`, guarda el error, hace `Reset(DatePicker1)` y deja `varDiasFaltantes` en blanco. Exactamente 5 días se acepta, aunque el mensaje dice "mayor a 5".
2. `btnGuardarCrear.OnSelect`: comprueba que estén llenos el nombre, la descripción, `ComboBox1`, `ComboBox1_1`, la fecha, `ComboBox1_2` y al menos un adjunto. Si falta algo: `Notify(... NotificationType.Error)`.
3. `btnCrearEncargado.DisplayMode: =If(IsBlank(cmbPersonaNueva.Selected.Mail), DisplayMode.Disabled, DisplayMode.Edit)`.
4. `DataCardValue912`: `MaxAttachments: =15` y `MaxAttachmentSize: =64`.
5. **No hay**:
   - límite superior de fecha;
   - comprobación de que `OPPScreateFolderProy.Run` respondió bien. Si `varRespFolder` llega vacío, `Timer1` igual llama a `OPPSpreCreateMultiples` con un ID y una ruta vacíos;
   - comprobación de nombres duplicados.

### 1.7 Problemas de la lógica actual que la propuesta debe evitar

- **Dependencia de `OnChange`.** Si se añade un `DefaultDate` y el usuario no toca el selector, `OnChange` no se ejecuta. Entonces `varDiasFaltantes` queda vacío o con un valor anterior, `Label1` mostraría "No ha seleccionado..." y al flujo llegaría `Text(varDiasFaltantes)` vacío o desfasado. Por eso la propuesta calcula los días **en vivo** a partir de `DatePicker1.SelectedDate`, tanto en `Label1` como en el botón.
- **`Reset(DatePicker1)` dentro de `OnChange`.** Con un `DefaultDate`, ese `Reset` devolvería el selector en silencio a hoy + 21 en lugar de dejarlo vacío. Además, no pude verificar si un `Reset` dispara de nuevo `OnChange` en este control moderno. La propuesta quita el `Reset` de `OnChange`: muestra `Notify` y el error en rojo, y el botón bloquea la creación.
- **Datos reales.** Los registros de OPPSproyectos (`elementos.json`) confirman que hoy no hay tope:

| ID | No | Recibido_OPPS | Fecha_vencimiento | Dias_Faltantes | Estado |
|---|---|---|---|---|---|
| 144 | Proyecto 1_Conceptual_20_10_2026_09_19 | 2026-10-20T05:00:00Z | 2026-10-29T05:00:00Z | "9" | En revisión |
| 145 | Proyecto 2_Conceptual_20_10_2026_09_20 | 2026-10-20T05:00:00Z | 2026-12-11T05:00:00Z | "52" | Completado |
| 146 | Proyecto 3_Final_20_10_2026_09_21 | 2026-10-20T05:00:00Z | 2026-11-11T05:00:00Z | "22" | Completado |
| 147 | Plano_Conceptual_26_10_2026_13_42 | 2026-10-26T05:00:00Z | 2026-12-18T05:00:00Z | "53" | En revisión |
| 148 | Plano Prueba_Conceptual_26_10_2026_13_48 | 2026-10-26T05:00:00Z | 2027-01-01T05:00:00Z | "67" | En revisión |

En los 5 casos, `Dias_Faltantes` coincide con `Fecha_vencimiento - Recibido_OPPS`, así que las fechas se interpretaron bien. Sin embargo, `Dias_Faltantes` **nunca se actualizó** después de la creación. Por ejemplo, el ID 144 sigue con "9" y hoy, 2026-10-26, le quedarían 3 días.

### 1.8 Propuesta exacta (YAML) para limitar la fecha a 21 días

La pantalla completa ya aplicada está en **`D:\ClaudeTemp\OPPS-final\analisis\D_srcCrear_propuesto.pa.yaml`**. Validación de ese archivo:
- `yaml.parseDocument`: 0 errores y 0 avisos.
- Comparación estructural con el original: 20 diferencias, todas previstas: `DatePicker1.DefaultDate`, `.EndDate`, `.StartDate` (añadidas); `DatePicker1.OnChange`, `Label1.Color`, `Label1.Text`, `btnGuardarCrear.OnSelect` (cambiadas); y el control nuevo `lblAyudaFechaCrear` con sus propiedades.
- La nueva etiqueta ocupa la fila 16-17, columnas 1-14 de `Container1`. Comprobé que **no se solapa** con ningún control: esa fila estaba libre y `Form1` ocupa las columnas 14-27.

**Decisiones de diseño:**
- Rango permitido de **5 a 21 días**. Se mantiene el mínimo actual de 5 días y se añade el máximo de 3 semanas.
- `DefaultDate` = hoy + 21, el máximo, conforme al BRIEF: "Los días faltantes ... serán creados con un máximo de 3 semanas".
- `StartDate`/`EndDate` limitan el calendario, que no admite escritura porque `IsEditable` es `false`.
- `Label1` y `btnGuardarCrear` calculan los días **en vivo** desde `DatePicker1.SelectedDate`, sin depender de `OnChange`. Así no hace falta tocar los 5 botones que hacen `Reset(DatePicker1)`.
- `btnGuardarCrear` envía `Text(wDias)` en lugar de `Text(varDiasFaltantes)` y además deja `varDiasFaltantes` sincronizado con lo enviado.
- Se mantiene `Text(DatePicker1.SelectedDate)` para no cambiar el formato que ya reciben SharePoint y el correo. Ver la sección opcional 1.9.

**Diff exacto** (`--- backup/srcCrear.pa.yaml`, `+++ analisis/D_srcCrear_propuesto.pa.yaml`; también está en `_D_tmp\srcCrear.diff`):

```diff
@@ -228,7 +228,59 @@
                         Fill: =RGBA(0, 62, 108, 1)
                         Font: =Font.'Segoe UI'
                         HoverFill: =RGBA(16, 110, 190, 1)
-                        OnSelect: "=If(\r\n    IsBlank(TextInput1.Text) ||\r\n ... (línea original completa en 1.4) ... \r\n)"
+                        OnSelect: |-
+                          =With(
+                              {
+                                  wDias: DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)
+                              },
+                              If(
+                                  IsBlank(TextInput1.Text) ||
+                                  IsBlank(TextInput1_1.Text) ||
+                                  IsBlank(ComboBox1.Selected) ||
+                                  IsBlank(ComboBox1_1.Selected) ||
+                                  IsBlank(DatePicker1.SelectedDate) ||
+                                  IsBlank(ComboBox1_2.Selected) ||
+                                  CountRows(DataCardValue912.Attachments) = 0,
+
+                                  Notify(
+                                      "Debe completar todos los campos requeridos antes de continuar.",
+                                      NotificationType.Error
+                                  ),
+
+                                  wDias < 5 || wDias > 21,
+
+                                  Notify(
+                                      "La fecha de vencimiento no puede superar 3 semanas (21 días) ni ser menor a 5 días. Elija una fecha entre el " &
+                                      Text(DateAdd(Today(), 5, TimeUnit.Days), "dd/mm/yyyy") & " y el " &
+                                      Text(DateAdd(Today(), 21, TimeUnit.Days), "dd/mm/yyyy") & ".",
+                                      NotificationType.Error
+                                  ),
+
+                                  Set(varDiasFaltantes, wDias);
+
+                                  Set(
+                                      varRespFolder,
+                                      OPPScreateFolderProy.Run(
+                                          "new",
+                                          TextInput1.Text,
+                                          TextInput1_1.Text,
+                                          ComboBox1.Selected.ID,
+                                          ComboBox1_1.Selected.ID,
+                                          Text(DatePicker1.SelectedDate),
+                                          Text(wDias),
+                                          ComboBox1_2.Selected.Value
+                                      )
+                                  );
+
+                                  Set(varRutaFolder, varRespFolder.rutafolder);
+                                  Set(varIDProy, Value(varRespFolder.idproy));
+
+                                  Set(varTimerStart, false);
+                                  Set(varTimerStart, true);
+
+                                  Set(verLoading, true)
+                              )
+                          )
                         PressedColor: =RGBA(255, 255, 255, 1)
                         PressedFill: =RGBA(16, 110, 190, 1)
                         RadiusBottomLeft: =6
@@ -298,6 +350,8 @@
                         - DatePicker1:
                             Control: ModernDatePicker@1.0.2
                             Properties:
+                              DefaultDate: =DateAdd(Today(), 21, TimeUnit.Days)
+                              EndDate: =DateAdd(Today(), 21, TimeUnit.Days)
                               LayoutGridColumnEnd: =6
                               LayoutGridColumnStart: =1
                               LayoutGridRowEnd: =16
@@ -313,16 +367,17 @@
                                 );
 
                                 If(
-                                    varDiasFaltantes < 5,
+                                    !IsBlank(DatePicker1.SelectedDate) &&
+                                    (varDiasFaltantes < 5 || varDiasFaltantes > 21),
                                     Set(
                                         varErrorFecha,
-                                        "La fecha de vencimiento debe ser mayor a 5 días a partir de hoy."
+                                        "La fecha de vencimiento debe estar entre 5 y 21 días (máximo 3 semanas) a partir de hoy."
                                     );
-                                    Reset(DatePicker1);
-                                    Set(varDiasFaltantes, Blank()),
+                                    Notify(varErrorFecha, NotificationType.Error),
                                     Set(varErrorFecha, Blank())
                                 )
                               Placeholder: ="Seleccione la fecha de vencimiento."
+                              StartDate: =DateAdd(Today(), 5, TimeUnit.Days)
                               X: =633
                               Y: =490
                         - Label1:
@@ -332,7 +387,15 @@
                               BorderColor: =RGBA(0, 0, 0, 0)
                               BorderStyle: =BorderStyle.None
                               BorderThickness: =2
-                              Color: =RGBA(184, 0, 0, 1)
+                              Color: |-
+                                =With(
+                                    {wDias: DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)},
+                                    If(
+                                        IsBlank(DatePicker1.SelectedDate) || wDias < 5 || wDias > 21,
+                                        RGBA(184, 0, 0, 1),
+                                        RGBA(0, 62, 108, 1)
+                                    )
+                                )
                               DisabledBorderColor: =RGBA(0, 0, 0, 0)
                               DisabledColor: =RGBA(161, 159, 157, 1)
                               FocusedBorderThickness: =4
@@ -344,25 +407,40 @@
                               LayoutGridRowStart: =14
                               Size: =10
                               Text: |-
-                                =If(
-                                    !IsBlank(varErrorFecha),
-                                    varErrorFecha & " Fecha mínima permitida: " &
-                                    Text(
-                                        DateAdd(
-                                            Today(),
-                                            5,
-                                            TimeUnit.Days
-                                        ),
-                                        "dd/mm/yyyy"
-                                    ),
+                                =With(
+                                    {wDias: DateDiff(Today(), DatePicker1.SelectedDate, TimeUnit.Days)},
                                     If(
-                                        IsBlank(varDiasFaltantes),
+                                        IsBlank(DatePicker1.SelectedDate),
                                         "No ha seleccionado una fecha de vencimiento.",
-                                        varDiasFaltantes
+                                        wDias < 5,
+                                        "La fecha de vencimiento debe ser mayor a 5 días a partir de hoy. Fecha mínima permitida: " &
+                                        Text(DateAdd(Today(), 5, TimeUnit.Days), "dd/mm/yyyy"),
+                                        wDias > 21,
+                                        "La fecha de vencimiento no puede superar 3 semanas (21 días). Fecha máxima permitida: " &
+                                        Text(DateAdd(Today(), 21, TimeUnit.Days), "dd/mm/yyyy"),
+                                        wDias & " días"
                                     )
                                 )
                               X: =40
                               Y: =40
+                        - lblAyudaFechaCrear:
+                            Control: Label@2.5.1
+                            Properties:
+                              BorderColor: =RGBA(0, 0, 0, 0)
+                              Color: =RGBA(96, 94, 92, 1)
+                              Font: =Font.'Segoe UI'
+                              Italic: =true
+                              LayoutGridColumnEnd: =14
+                              LayoutGridColumnStart: =1
+                              LayoutGridRowEnd: =17
+                              LayoutGridRowStart: =16
+                              PaddingBottom: =0
+                              PaddingTop: =0
+                              Size: =10
+                              Text: |-
+                                ="Plazo máximo: 3 semanas (21 días); mínimo: 5 días. Elija entre el " &
+                                Text(DateAdd(Today(), 5, TimeUnit.Days), "dd/mm/yyyy") & " y el " &
+                                Text(DateAdd(Today(), 21, TimeUnit.Days), "dd/mm/yyyy") & "."
                         - Label1_1:
                             Control: Label@2.5.1
                             Properties:
```

Notas sobre la compatibilidad:
- `Italic` y `PaddingTop`/`PaddingBottom` ya se usan en controles `Label@2.5.1` de esta misma app: en `scrTrazabilidad.lblConteoRegTraza` y en `srcCrear.Title1`.
- El cambio de color de `Label1` (rojo solo si hay error, azul `RGBA(0, 62, 108, 1)` si la fecha es válida) es **opcional**. Si se prefiere, se puede dejar `Color: =RGBA(184, 0, 0, 1)`.
- La fórmula usa la misma sintaxis invariante del archivo: `,` separa argumentos y `;` encadena acciones.
- Con el `Reset(DatePicker1)` que ya hacen `btnLimpiarCrear`, `btnCrearEncargado`, `btnCrearNueva`, `btnNoCrearNueva` e `icoActualizarCrear`, el selector vuelve a hoy + 21. No hace falta modificar esos botones.

**Pruebas sugeridas en Studio, antes de publicar:**
1. Abrir srcCrear desde "Crear nuevo proyecto" y pulsar "Crear encargado". El selector debe mostrar hoy + 21, `Label1` debe decir "21 días" y la etiqueta de ayuda debe mostrar el rango.
2. Abrir el calendario y comprobar que los días anteriores a hoy + 5 y posteriores a hoy + 21 no se pueden elegir. Este punto no se pudo verificar sin Studio.
3. Crear un proyecto sin tocar la fecha. En SharePoint debe quedar `Dias_Faltantes` = "21" y el correo debe decir "Días Restantes 21".
4. Elegir hoy + 10 y crear. Debe quedar "10".
5. Si el calendario permitiera elegir fuera del rango, deben aparecer el `Notify` en `OnChange`, `Label1` en rojo y el `Notify` del botón, y el flujo **no** debe ejecutarse.

### 1.9 Cambios opcionales (no incluidos en el YAML generado)

- **Formato de fecha independiente del idioma.** Hoy se envía `Text(DatePicker1.SelectedDate)`; sin formato, Power Fx usa el formato corto del idioma del usuario, por ejemplo "11/16/2026" en inglés o "16/11/2026" en español. **No pude ver la cadena real que se envía**: `pa_get_run` solo devuelve estados, no las entradas del desencadenador. Los 5 registros quedaron bien guardados. Para que la fecha sea inequívoca de cara al nuevo flujo diario, recomiendo:
  - En la app: `Text(DatePicker1.SelectedDate, "yyyy-mm-dd")`.
  - En el correo de OPPScreateFolderProy, cambiar `@{triggerBody()?['text_5']}` por `@{formatDateTime(triggerBody()?['text_5'],'dd/MM/yyyy')}`. Si no se cambia el flujo, el correo mostraría "2026-11-16", que no rompe nada pero cambia el aspecto.
- `Label1_2.Text: ="Fecha de vencimiento (máx. 3 semanas)."` como refuerzo visual.
- `DatePicker1.ValidationState` con `ValidationState.Error` cuando la fecha esté fuera de rango. **No verificado:** en el .msapp solo aparece `ValidationState.None`, así que no lo incluí.
- Control del lado servidor en OPPScreateFolderProy para rechazar `text_6` mayor que 21. No es necesario mientras la app sea el único cliente del desencadenador PowerAppV2.

---

## 2. Flujo OPPScreateFolderProy (`OPPScreateFolderProy__2d9882a8-baf7-4f4b-b873-23247cb1ed29.json`)

`state: "Started"`, `lastModifiedTime: "2026-10-07T18:42:27.103692Z"`. El desencadenador es `manual` (`kind: "PowerAppV2"`). La tabla `be121953-9e1f-452d-b92a-fb760c3d72aa` es OPPSproyectos y la biblioteca `d0f1b4ee-a9ec-4044-83d3-edec01daae65` es OPPSrepositorio.

### 2.1 Expresiones exactas de los campos solicitados

Acción `Create_item` (`PostItem`, conexión `shared_sharepointonline-2`, de tipo `"source": "Invoker"`, es decir, se ejecuta como el usuario de la app):

```json
"item/No": "@concat(\r\n    triggerBody()?['text_1'],\r\n    '_',\r\n    triggerBody()?['text_7'],\r\n    '_',\r\n    formatDateTime(\r\n        addHours(\r\n            utcNow(),\r\n            -5\r\n        ),\r\n        'dd_MM_yyyy_HH_mm'\r\n    )\r\n)",
"item/Descripcion": "@triggerBody()?['text_2']",
"item/Recibido_OPPS": "@formatDateTime(\r\n    utcNow(),\r\n    'yyyy-MM-dd'\r\n)",
"item/Estado/Value": "Pendiente por asignar especialista",
"item/Fecha_vencimiento": "@triggerBody()?['text_5']",
"item/Dias_Faltantes": "@triggerBody()?['text_6']",
"item/Supervisor_OPPS/Id": "@triggerBody()?['text_3']",
"item/Encargado_INI/Id": "@triggerBody()?['text_4']",
"item/ConceptualFinal/Value": "@triggerBody()?['text_7']"
```

Acción `Update_item` (`PatchItem`, conexión `shared_sharepointonline-1`, de tipo `"source": "Embedded"`, es decir, la cuenta del propietario del flujo). Se ejecuta después de `Get_item_EncargadoINI` y `Get_item_Supervisor`:

```json
"id": "@outputs('Create_item')?['body/ID']",
"item/Seguimiento": "Entregado al Supervisor en OPPS."
```

Resumen campo por campo:

| Campo | Cómo se guarda | Observación |
|---|---|---|
| Fecha_vencimiento | `@triggerBody()?['text_5']` | Texto de la app (`Text(DatePicker1.SelectedDate)`) que interpreta el conector de SharePoint. La columna es DateTime y en los datos aparece como `T05:00:00Z`, es decir, medianoche en Panamá. |
| Dias_Faltantes | `@triggerBody()?['text_6']` | Columna de **texto** (`TypeAsString: Text`). Es el valor calculado en la app y no se recalcula. |
| Recibido_OPPS | `@formatDateTime(utcNow(), 'yyyy-MM-dd')` | Fecha **UTC**. Entre las 19:00 y las 23:59 de Panamá guarda el día siguiente, mientras que la app calcula los días con `Today()` local. Puede haber un día de diferencia. |
| Seguimiento | `"Entregado al Supervisor en OPPS."` | Literal, en `Update_item`, con la conexión del propietario. |
| Estado | `"Pendiente por asignar especialista"` | Literal en `Create_item`. |

### 2.2 Orden de las acciones (`runAfter`)

`Create_item` → `Create_new_folder` → `Update_file_properties` (ProyID de la carpeta) → `Respond_to_a_Power_App_or_flow` (`rutafolder` = `@{outputs('Create_new_folder')?['body/{FullPath}']}`, `idproy` = `@{outputs('Create_item')?['body/ID']}`) → `Get_item_Supervisor` y `Get_item_EncargadoINI` en paralelo → `Update_item` (Seguimiento) → `Send_an_email_(V2)` → `Delay` (1 minuto) → `Get_files_(properties_only)` → `For_each` › `Update_file_properties_ProyID`.

### 2.3 Correo (relevante para el cambio 2 del BRIEF)

```json
"emailMessage/To": "@{outputs('Get_item_EncargadoINI')?['body/Encargado/Email']};@{outputs('Get_item_Supervisor')?['body/Encargado/Email']}",
"emailMessage/Subject": "[OPPS] Nueva Planta Arquitectónica Asignada para Revisión - @{triggerBody()?['text_1']}",
"emailMessage/Importance": "Normal"
```

- El asunto empieza con **`[OPPS]`** y habría que cambiarlo a `[ESI]`. Queda por confirmar si el usuario considera "cambio de estado" este correo de creación, que fija el estado inicial.
- El cuerpo muestra "Fecha de Vencimiento" = `@{triggerBody()?['text_5']}` y "Días Restantes" = `@{triggerBody()?['text_6']}`.
- El enlace del cuerpo es `https://apps.powerapps.com/play/e/9abd7fc3-6832-e290-b7fb-b9274ab38415/a/de1315a7-d3c1-4c5d-9a23-28e31de2af5c?tenantId=e9d094df-e4a7-405f-aeaf-13ec2fb28cef&amp;hint=2f329e50-62df-4be8-b5a8-5a0b2d672141&amp;sourcetime=1790943392747`. Solo difiere del enlace del BRIEF en `sourcetime` (el del BRIEF es `1793037381608`).
- Hay una errata de CSS en la celda de "Descripción": `border:1px solid #d9cd9d9;`.

### 2.4 Hallazgo verificado: todas las ejecuciones recientes terminan en "Failed"

- `pa_list_runs` (top 10) devuelve las 10 ejecuciones en `"status": "Failed"`, con `"error": "An action failed. No dependent actions succeeded."` y una duración de unos 60-70 segundos, igual que el `Delay`. La más reciente empezó a las 2026-10-26T18:48:06Z.
- `pa_get_run` de `08584085663987288006589252037CU24` (2026-10-26) y de `08584091009116031224438352594CU13` (2026-10-20) da el mismo resultado: todas las acciones `Succeeded` excepto `"Get_files_(properties_only)"`, que queda `"Failed"` con código `"NotFound"`. `For_each` y `Update_file_properties_ProyID` quedan `Skipped`.
- Causa: la carpeta se crea con `"parameters/path": "@concat(triggerBody()?['text_1'],'_',triggerBody()?['text_7'],'_',formatDateTime(utcNow(),'dd_MM_yyyy_HH_mm'))"`, en hora UTC. Después se busca con `"folderPath": "@concat(\n    triggerBody()?['text_1'],\n    '_',\n    triggerBody()?['text_7'],\n    '_',\n    formatDateTime(\n        addHours(\n            utcNow(),\n            -5\n        ),\n        'dd_MM_yyyy_HH_mm'\n    )\n)"`, en hora UTC-5 y calculada **después** del `Delay`. Lo confirma el respaldo: el ítem se llama `Plano_Conceptual_26_10_2026_13_42` pero la carpeta es `archivos\OPPSrepositorio\Plano_Conceptual_26_10_2026_18_42`.
- Impacto funcional: es **bajo**, porque `OPPSpreCreateMultiples`, llamado desde `Timer1`, ya asigna `item/ProyID/Id` a todos los archivos de la carpeta. Pero cada creación queda registrada como fallida.
- Corrección sugerida, para quien edite los flujos: usar `@outputs('Create_new_folder')?['body/{FullPath}']` como `folderPath`, o eliminar `Get_files_(properties_only)` y `For_each`.

---

## 3. scrEditorPdf y scrTrazabilidad

### 3.1 Resultado de las búsquedas en las pantallas exportadas

| Búsqueda | scrEditorPdf | scrTrazabilidad | Dónde aparece en otras pantallas |
|---|---|---|---|
| `varUserUnidad` | 0 | 0 | `App.pa.yaml` (1), `scrInicio.pa.yaml` (19) y `scrEditorImagenFinal_2.pa.yaml` (3: `btnConfEnviar_2.OnSelect`, `Button1.OnSelect` y `btnConfEnviar_3.OnSelect`, como argumento de `OPPSpdf.Run`) |
| Nombres de símbolos ("Cámara", "Lector", "Exterior", "Interior", "PTZ") | 0 | 0 | Solo en `scrEditorImagenFinal_2`: la tabla de símbolos con `Nom: "Cámara fija - Exterior"` en la línea 1427 y `Nom: "Cámara fija - Interior"` en la 1433 |
| Asuntos de correo (`[OPPS]`, `Subject`, `SendEmail`) o enlace `apps.powerapps.com` | 0 | 0 | Ninguna pantalla. Todos los correos los envían los flujos. |
| `Back(` o `StartScreen` | 0 | 0 | No existen en la app. Al no haber `StartScreen`, la app arranca en la primera pantalla de `_EditorState.ScreensOrder`, que es `scrInicio`. |

### 3.2 scrEditorPdf

**Cómo se llega:**

1. **Desde `scrInicio`**, por la ruta `btnAdjuntosInicio` → `Container6` → `Gallery5` → **`Button2`**, cuando el archivo **no** es png, jpg, jpeg ni svg. Requisitos previos:
   - En `Gallery2`, `btnAdjuntosInicio.OnSelect` (líneas 928-946) fija `varAttch`, `varIDproySeleccionado = ThisItem.ID`, `varIdentifierProySeleccionado`, invierte `verContainerAttchments`, pone `InicioTimerGetPDF` en false y fija `varDisplayMode`:
     ```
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
   - `Button2.DisplayMode` (líneas 1929-1941):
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
     En consecuencia, **INI y Admin** tienen el botón "Editar" deshabilitado y no pueden abrir scrEditorPdf ni el editor; solo "Ver" (`Button2_1`, que hace `Launch`).
   - La rama PDF de `Button2.OnSelect` (línea 1948) es:
     ```
     Set(InicioTimerGetPDF, true);
         Navigate(
             scrEditorPdf,
             ScreenTransition.Fade,
             {
                 varDisplayNamePDF: ThisItem.'Full Path',
                 varProyIDeditadoPDF: varIDproySeleccionado,
                 varIdGetPDF: ThisItem.ID,
                 InicioTimerPDF: InicioTimerGetPDF
             }
         );
     ```
     Antes de la condición, la fórmula ejecuta `Set(timerSCRInicio,false);`.
2. **Desde `scrEditorImagenFinal_2`** › **`Button1`** ("Editar otra pág y enviar", `Visible: =If(Lower(Label4_4.Text)="pdf", true , false )`, donde `Label4_4.Text: =PDForIMG`). Después de `OPPSpdf.Run(...)` navega así (líneas 1985-1993):
   ```
                                            Navigate(
                                                scrEditorPdf,
                                                ScreenTransition.Fade,
                                                {
                                                    varDisplayNamePDF: Label10.Text,
                                                    varProyIDeditadoPDF: varProyIDeditado,
                                                    varIdGetPDF: varIdentifier,
                                                    InicioTimerPDF: true
                                                }
                                            );
   ```
   Aquí `Label10.Text: =rutaPdfPrev`.

**Qué hace al abrirse** (`OnVisible`, líneas 15-28; `OnHidden: =Set(InicioTimerGetPDF,false)`):

```yaml
      OnVisible: |-
        =Set(InicioTimerGetPDF,false);
        Set(InicioTimerGetPDF,true);

        Set(varIDproySeleccionado,Blank());

        Set(pdfZoom,80);

        Set(gblPdfDoc, Blank());
        Set(gblPdfNombre, "documento");
        Set(gblPdfId, "");
        Set(pagPdf, 1);
        Set(gblPdfPaginas, 1);
        Set(gblEstadoPdf, "Carga un PDF para empezar.")
```

- `Timer6` (`Start: =InicioTimerGetPDF`, `Duration: =2500`): en `OnTimerStart` hace `Set(PdfRutaFinal, LookUp(OPPSrepositorio, 'Full Path' = Label5.Text, 'Full Path'))`, con `Label5.Text: =varDisplayNamePDF`. En `OnTimerEnd` llama a `OPPSgetPdf.Run(PdfRutaFinal, "id")` y hace `Set(pdfZoom,pdfZoom+1);`.
- `Timer2` (`Start: =If(pdfZoom=81,true)`, `OnTimerEnd: =Set(pdfZoom,pdfZoom+1);`) es el "truco" que obliga a redibujar el visor.
- La variable de contexto `InicioTimerPDF` se pasa pero **no se usa** en scrEditorPdf. `Timer6` usa la variable global `InicioTimerGetPDF`.

**Salidas:**
- `btnInicioPdf_3`: `Navigate(scrInicio,ScreenTransition.Fade)` y luego reinicios (`Set(pdfZoom,0)`, `Reset(Gallery5)`, `Reset(Gallery2)`, etc.).
- `btnEditarPagina_3`: va al editor (ver 4.3).

**Impacto de los cambios del BRIEF:**
- **Cambio 3 (zoom en el editor).** scrEditorPdf usa la **variable global `pdfZoom`**: `PdfViewer_3.Zoom: =pdfZoom`, `Icon3.OnSelect: =Set(pdfZoom,pdfZoom+10)`, `Icon1.OnSelect: =Set(pdfZoom,pdfZoom-10)`, `Timer2.Start: =If(pdfZoom=81,true)`, y `btnEditarPagina_3`/`btnInicioPdf_3` hacen `Set(pdfZoom,0)`. Hoy el editor no tiene ninguna variable de zoom: busqué "zoom" en `scrEditorImagenFinal_2` y hay 0 coincidencias. El nuevo zoom del editor **debe usar una variable distinta**, por ejemplo `gblZoomImg`, y reiniciarla en el `OnVisible` del editor. Así se cubren las tres entradas sin tocar scrInicio ni scrEditorPdf.
- **Cambios 4 y 7 (símbolos y copia del editor).** scrEditorPdf solo depende de que exista la pantalla `scrEditorImagenFinal_2`, cuyo nombre está escrito literalmente en `btnEditarPagina_3`, y de las variables de contexto que le pasa. Si la copia del editor también debe abrir páginas de PDF, habrá que duplicar o parametrizar ese `Navigate`.
- **Cambios 1, 2, 5 y 6:** sin impacto directo. `varUserUnidad` no aparece en esta pantalla. El acceso depende de `Button2.DisplayMode` en scrInicio.
- Observación sin relación con el BRIEF: `gblPdfIdEdit`, `gblPdfPagEdit`, `gblFullPathPDFImg` y `gblPdfNombreEdit` se asignan en `btnEditarPagina_3` pero **ninguna otra pantalla las lee**; lo comprobé con grep. El `Refresh(OPPSrepositorio)` sí es útil según su comentario.

### 3.3 scrTrazabilidad

**Cómo se llega:** solo desde `scrInicio` › `Gallery2` › **`btnTrazabilidadInicio`** ("Ver trazabilidad"). El botón no tiene `Visible` ni `DisplayMode`, así que lo ven todos los usuarios. Líneas 976-978:

```yaml
                                                      OnSelect: |-
                                                        =Set(varProyTraza, ThisItem);
                                                        Navigate(scrTrazabilidad, ScreenTransition.None)
```

**Salida:** `btnVolverTraza.OnSelect` (líneas 87-89):

```yaml
                        OnSelect: |-
                          =Set(varProyTraza, Blank());
                          Navigate(scrInicio, ScreenTransition.None)
```

**Datos:**
- `OnVisible`: `=Refresh('OPP-S trazabilidad'); Reset(cmbEstadoTraza); Reset(dpFechaTraza);`.
- `galRegistrosTraza.Items` filtra `'OPP-S trazabilidad'` por `ProyectoID = varProyTraza.ID`, por `cmbEstadoTraza` y por `dpFechaTraza`. Este último es otro `ModernDatePicker@1.0.2`, sin límites, que compara `FechaCambioTexto = Text(dpFechaTraza.SelectedDate, "yyyy-mm-dd")`.
- `htmlDatosTraza.HtmlText` incluye, entre otras, estas filas (literal):
  ```
  {k: "Recibido por OPPS", v: Text(r.RecibidoOPPS, "dd/mm/yyyy")},
  {k: "Devuelto por OPPS", v: Text(r.DevueltoOPPS, "dd/mm/yyyy")},
  {k: "Fecha de vencimiento", v: Text(r.FechaVencimiento, "dd/mm/yyyy")},
  {k: "Días faltantes", v: r.DiasFaltantes},
  ```
- En la lista 'OPP-S trazabilidad', `FechaVencimiento` es DateTime y `DiasFaltantes` es texto. La llenan las acciones `Datos_registro_trazabilidad` y `Crear_registro_trazabilidad` del flujo **OPPStrazabilidad** con `"FechaVencimiento": "@body('Obtener_proyecto')?['Fecha_vencimiento']"` y `"DiasFaltantes": "@body('Obtener_proyecto')?['Dias_Faltantes']"`. Es una "foto" del valor en el momento del cambio de estado.

**Impacto de los cambios del BRIEF:**
- **Cambio 1 (flujo diario de Dias_Faltantes):**
  - El desencadenador de OPPStrazabilidad es `When_an_item_is_created_or_modified` (`GetOnUpdatedItems`, tabla `be121953-...`), revisa cada minuto y no tiene condiciones de desencadenador. Por eso, **cada actualización diaria disparará una ejecución por proyecto**.
  - Aun así, **no** debería crear registros nuevos, porque `Condicion_cambio_de_Estado` exige:
    ```json
    {"and":[{"or":[{"equals":["@outputs('Obtener_cambios_del_proyecto')?['body/ColumnHasChanged/Estado']",true]},{"equals":["@outputs('Obtener_cambios_del_proyecto')?['body/SinceVersionExisted']",false]}]},{"not":{"equals":["@coalesce(triggerBody()?['Estado']?['Value'], '')",""]}}]}
    ```
  - Riesgos:
    - Ejecuciones de más.
    - Si un cambio de estado y la actualización diaria caen en la misma ventana de un minuto, el registro tomará `"ModificadoPor": "@triggerBody()?['Editor']?['Email']"` y `"FechaCambio": "@triggerBody()?['Modified']"` de la **última versión**, que sería la del flujo. Conviene programar el flujo diario a una hora sin actividad.
    - Si el flujo diario cambiara `Estado` (como hace el flujo manual `OPPSdiasfaltantes` con "Vencido" y "Próximo a vencer", valores que no están en el Choice), crearía registros de trazabilidad.
  - Efecto positivo: con `Dias_Faltantes` al día, las "fotos" de scrTrazabilidad mostrarán los días reales en cada cambio de estado. Hoy muestran el valor de la creación; por ejemplo, el registro 63 del proyecto 148 muestra `"DiasFaltantes":"67"`.
- **Cambio 4 (símbolos):** no requiere cambios en scrTrazabilidad. `galAdjTraza` muestra los SVG guardados (`Image: ... ThisItem.AbsoluteUri`). En el editor, `Nom` es el "texto de la leyenda (se copia a colFormas.Texto)" y se dibuja dentro del SVG desde `lblSvg_3`. Por eso los **SVG históricos conservarán "Cámara fija - Exterior/Interior"** y solo las ediciones nuevas mostrarán "Cámara fija", "Cámara PTZ" y "Lector biométrico".
- **Cambios 5 y 6 (visibilidad para OPPS y filtro de Admin):** `btnTrazabilidadInicio` usa `ThisItem` de `Gallery2`, así que el filtro de Admin solo cambia qué proyectos aparecen y la trazabilidad sigue funcionando. Hoy no hay ninguna restricción por unidad para ver la trazabilidad.
- **Cambio 2:** sin impacto, porque no hay correos en esta pantalla.
- Observación estética sin relación con el BRIEF: el `Switch` de `lblEstadoRegTraza.Color` no incluye `"Pendiente de aprobación posterior a rechazo"`, que es un valor válido del Choice. Ese estado usa el color por defecto `RGBA(12, 59, 94, 1)`.

---

## 4. Navegación: todas las llamadas `Navigate` y todas las entradas al editor de imágenes

### 4.1 Mapa completo de `Navigate` (14 llamadas en 13 líneas, en todas las pantallas)

`scrInicio.Button2.OnSelect` contiene dos llamadas (la rama de imagen y la de PDF) y `scrEditorImagenFinal_2.btnInicioImg_3.OnSelect` también contiene dos.

| Pantalla de origen | Control.propiedad (línea) | Destino |
|---|---|---|
| scrInicio | `btnActualizarInicio_2.OnSelect` (192) | `Navigate(srcCrear)` |
| scrInicio | `btnTrazabilidadInicio.OnSelect` (978) | `Navigate(scrTrazabilidad, ScreenTransition.None)` |
| scrInicio | `Button2.OnSelect` (1948), en `Container6` › `Container7` › `Gallery5` | `Navigate(scrEditorImagenFinal_2, ...)` **o** `Navigate(scrEditorPdf, ...)` según la extensión |
| scrInicio | `Button5_1.OnSelect` (2857), en `ctnConfirmarReemplazo` › `Container11` | `Navigate(scrEditorImagenFinal_2, ...)` |
| srcCrear | `Icon2.OnSelect` (107) | `Navigate(scrInicio)` |
| srcCrear | `btnNoCrearNueva.OnSelect` (1227) | `Navigate(scrInicio,ScreenTransition.Fade)` |
| scrEditorImagenFinal_2 | `btnInicioImg_3.OnSelect` (929 y 952, dos veces en la misma fórmula) | `Navigate(scrInicio,ScreenTransition.Fade)` / `Navigate(scrInicio)` |
| scrEditorImagenFinal_2 | `btnConfEnviar_2.OnSelect` (1879) | `Navigate(scrInicio)` |
| scrEditorImagenFinal_2 | `Button1.OnSelect` (1985) | `Navigate(scrEditorPdf, ...)` |
| scrEditorPdf | `btnInicioPdf_3.OnSelect` (408) | `Navigate(scrInicio,ScreenTransition.Fade)` |
| scrEditorPdf | `btnEditarPagina_3.OnSelect` (446) | `Navigate(scrEditorImagenFinal_2, ...)` |
| scrTrazabilidad | `btnVolverTraza.OnSelect` (89) | `Navigate(scrInicio, ScreenTransition.None)` |

`App.pa.yaml` no contiene ningún `Navigate`. Ni `srcCrear` ni `scrTrazabilidad` navegan al editor.

### 4.2 Entrada 1 al editor: `scrInicio` › `Gallery5` › `Button2.OnSelect` (imágenes)

Literal decodificado:

```
=Set(timerSCRInicio,false);
If(
    Lower(
        Last(
            Split(
                ThisItem.'Full Path',
                "."
            )
        ).Value
    ) in ["png", "jpg", "jpeg", "svg"],
Set(InicioTimerEdicionGuardado, true);
    
    Set(varTimerRecargarIMG, true);
    Navigate(
        scrEditorImagenFinal_2,
        ScreenTransition.Fade,
        {
            varDisplayName: ThisItem.'Full Path',
            varProyIDeditado: varIDproySeleccionado,
            varIdentifier: ThisItem.ID,
            PDForIMG:""
        }
    ),
Set(InicioTimerGetPDF, true);
   
    
    Navigate(
        scrEditorPdf,
        ScreenTransition.Fade,
        {
            varDisplayNamePDF: ThisItem.'Full Path',
            varProyIDeditadoPDF: varIDproySeleccionado,
            varIdGetPDF: ThisItem.ID,
            InicioTimerPDF: InicioTimerGetPDF
        }
        
    );
    
)
```

- Variables globales fijadas justo antes: `timerSCRInicio = false`, `InicioTimerEdicionGuardado = true` y `varTimerRecargarIMG = true`.
- Contexto que se pasa: `varDisplayName`, `varProyIDeditado`, `varIdentifier` y `PDForIMG = ""`.
- Requisito previo: `btnAdjuntosInicio.OnSelect` (ver 3.2) fija `varIDproySeleccionado`, `varDisplayMode` y `verContainerAttchments`. El botón está sujeto a `Button2.DisplayMode`.

### 4.3 Entrada 2 al editor: `scrEditorPdf` › `btnEditarPagina_3.OnSelect` (página de PDF)

Literal decodificado:

```
=Set(gblPdfIdEdit, LabelIdentifier.Text);
Set(InicioTimerEdicionGuardado,true);
Set(gblPdfPagEdit, If(PdfViewer_3.CurrentPage= 0,1,PdfViewer_3.CurrentPage)); 
Set(pdfZoom,0);
// Nombre del PNG que el flujo genera para esta pagina:
// <base del pdf>_<pagina>.png. Se guarda aparte porque el
// editor lo necesita como varDisplayName y no puede
// derivarlo si el LookUp de abajo no encuentra el archivo.
Set(
    gblPdfImgNombre,
    "/" &
    Left(
        PdfRutaFinal,
        Len(PdfRutaFinal) -
        Len(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value
        ) - 1
    ) &
    "/" &
    Substitute(
        Substitute(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value,
            ".pdf",
            ""
        ),
        ".PDF",
        ""
    ) &
    "/" &
    Substitute(
        Substitute(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value,
            ".pdf",
            ""
        ),
        ".PDF",
            ""
    ) &
    "_" &
    Text(
        If(
            PdfViewer_3.CurrentPage = 0,
            1,
            PdfViewer_3.CurrentPage
        )
    ) &
    ".png"
);

// El PNG de la pagina puede haberse creado despues de la
// ultima lectura de la biblioteca. Sin este Refresh el
// LookUp devuelve blanco, OPPSgetImg se llama sin ruta y
// el editor se queda esperando.
Refresh(OPPSrepositorio);

Set(
    gblFullPathPDFImg,
    LookUp(
        OPPSrepositorio,
        NameFilter = gblPdfImgNombre,
        'Full Path'
    )
);
Set(gblPdfNombreEdit, gblPdfNombre);
Set(
    gblEstadoPdf,
    "Editando la página " & PdfViewer_3.CurrentPage & " de " & gblPdfNombre & "."
);


Set(gblPdfDoc,Blank());

// Timer5 del editor reintenta el Refresh de la biblioteca
// cada 15 s mientras no haya imagen. Solo arranca con esta
// variable, que hasta ahora se ponia unicamente en la ruta
// de imagen (scrInicio).
Set(varTimerRecargarIMG, true);

Navigate(scrEditorImagenFinal_2, ScreenTransition.Fade,

{
    PDFIdentifier:gblPdfImgNombre,
    PDForIMG:"pdf",rutaPdfPrev:PdfRutaFinal,
   
    varDisplayName: gblPdfImgNombre,

    varProyIDeditado: varProyIDeditadoPDF,
    varIdentifier: varIdGetPDF
    }


);
```

- Variables globales fijadas antes: `gblPdfIdEdit`, `InicioTimerEdicionGuardado = true`, `gblPdfPagEdit`, `pdfZoom = 0`, `gblPdfImgNombre`, `gblFullPathPDFImg` (antes hace `Refresh(OPPSrepositorio)`), `gblPdfNombreEdit`, `gblEstadoPdf`, `gblPdfDoc = Blank()` y `varTimerRecargarIMG = true`.
- Contexto que se pasa: `PDFIdentifier`, `PDForIMG = "pdf"`, `rutaPdfPrev`, `varDisplayName`, `varProyIDeditado` (igual a `varProyIDeditadoPDF`) y `varIdentifier` (igual a `varIdGetPDF`).
- El botón tiene `DisplayMode: =If(gblPdfDoc = Blank(),DisplayMode.Disabled,DisplayMode.Edit)`.

### 4.4 Entrada 3 al editor: `scrInicio` › `ctnConfirmarReemplazo` › `Button5_1.OnSelect` (reemplazo de un adjunto rechazado)

Literal decodificado:

```
=Set(verCtnReemplazo,false);

Set(varEdición,true);

Set(InicioTimerEdicionGuardado, true);
    
    Set(varTimerRecargarIMG, true);
    Navigate(
        scrEditorImagenFinal_2,
        ScreenTransition.Fade,
        {
            varDisplayName: varRutaReemplazo,
            varProyIDeditado: varIDproySeleccionado,
            varIdentifier: varIDimgReemplazo,
            PDForIMG:""
        }
    );

Set(verCtnReemplazo,false);
Set(verContainerComentarios,false);
Set(varDisplayMode,DisplayMode.Edit);
```

Cadena previa, verificada:
1. En `Gallery2`, `btnAccion2Inicio.OnSelect`, rama `"COMENTARIOS"`, fija `varIDproySeleccionado = ThisItem.ID`, `varProyEstado = ThisItem.Estado.Value`, `Set(varEditarRechazado, varUserUnidad = "OPPS" && ThisItem.Estado.Value = "Comentarios rechazados")` y `Set(verContainerComentarios, true)`.
2. En `Gallery5_1`, `Button2_6.OnSelect` (texto "Modificar" cuando `varEditarRechazado=true && varProyEstado="Comentarios rechazados"`), dentro de `If(varEditarRechazado=true && varProyEstado="Comentarios rechazados" , ...)`, fija (literal, líneas 1297-1301):
   ```
   Set(verCtnReemplazo,true);
   Set(varIdentifierReemplazo,ThisItem.Identifier);
   Set(varIDimgReemplazo,ThisItem.ID);
   Set(varRutaReemplazo,ThisItem.'Full Path');
   Set(varNombreReemplazar,ThisItem.'File name with extension');
   ```
3. En `ctnConfirmarReemplazo` (`Visible: =verCtnReemplazo`), el usuario pulsa `Button5_1` ("Editar").

Variables globales fijadas justo antes del `Navigate`: `verCtnReemplazo = false`, **`varEdición = true`**, `InicioTimerEdicionGuardado = true` y `varTimerRecargarIMG = true`.

### 4.5 Qué consume el editor de cada entrada (para la copia del cambio 7)

- **Variables de contexto:**
  - `varDisplayName` → `Label4_2.Text`.
  - `PDFIdentifier` → `Label4_3.Text`.
  - `PDForIMG` → `Label4_4.Text`; también define el tamaño del lienzo en `OnVisible`: `If(Lower(PDForIMG) = "pdf", Set(gblLienzoW, 1224); Set(gblLienzoH, 1584), Set(gblLienzoW, 1600); Set(gblLienzoH, 1200))`.
  - `rutaPdfPrev` → `Label10.Text`.
  - `varProyIDeditado` y `varIdentifier` → los usan `OPPSpdf.Run(...)` y los filtros.
- **Variables globales:**
  - `InicioTimerEdicionGuardado`, que en `OnVisible` se traduce en `If(InicioTimerEdicionGuardado = true, Set(inicioTimer, true))`.
  - `varTimerRecargarIMG`, en `Timer5.Start`.
  - `varEdición`, en `txtNombreDestino_2.DisplayMode` y en el sufijo `.svg` o `_img.svg` de `btnConfEnviar_2`.
- **Referencias cruzadas:** ninguna otra pantalla referencia controles del editor. El editor sí referencia `Gallery2` y `Gallery5` de scrInicio, con `Reset(...)` en `btnInicioImg_3`.
- **Para la copia:** si debe recibir las mismas entradas, hay que duplicar o redirigir las 3 llamadas de 4.2, 4.3 y 4.4. Si debe admitir PDF, también la salida `Button1` → `scrEditorPdf`. Además, las variables de contexto son propias de cada pantalla: la copia **no** hereda las de `scrEditorImagenFinal_2`.

### 4.6 Observación sobre `varEdición` (defecto previo, no forma parte del BRIEF; a confirmar)

`varEdición` solo se pone en `true`: en `scrInicio.Button5_1` y en `scrEditorImagenFinal_2.btnInicioImg_3`, que hace `Set(varEdición,true);` al volver al inicio. **Nunca se pone en `false`**, ni siquiera en `App.OnStart`.

Consecuencia: en una misma sesión, después de salir una vez del editor con "< Pantalla de Inicio", las siguientes ediciones que entren por `Button2` o por `btnEditarPagina_3` tendrán `txtNombreDestino_2` deshabilitado (`=If(varEdición=true, DisplayMode.Disabled, DisplayMode.Edit)`) y guardarán como `b & ".svg"` en lugar de `b & "_img.svg"`.

Si el usuario confirma que no es intencional, la corrección mínima es añadir `Set(varEdición, false);` antes de los `Navigate` de 4.2 y 4.3.

---

## 5. Riesgos y observaciones

1. **`StartDate`/`EndDate`:** su existencia está verificada en la plantilla, pero su efecto visual en el calendario no está probado. Por eso la propuesta también valida en `OnChange` y en el botón.
2. **`Text(DatePicker1.SelectedDate)`:** depende del idioma del usuario y no pude ver el valor real enviado. Ver la recomendación ISO en 1.9.
3. **`Recibido_OPPS` en UTC:** entre las 19:00 y las 23:59 de Panamá registra el día siguiente. Esto importa para el flujo diario si cuenta "semanas transcurridas" desde `Recibido_OPPS`.
4. **OPPScreateFolderProy:** todas las ejecuciones terminan en "Failed" por `Get_files_(properties_only)` (`NotFound`), por el desfase entre UTC y UTC-5 y el `Delay`. El impacto funcional es bajo, pero genera ruido.
5. **OPPStrazabilidad:** se ejecutará cada día por cada proyecto modificado por el nuevo flujo. Hay un caso raro (ventana de un minuto) en que `ModificadoPor`/`FechaCambio` quedarían con los datos del flujo.
6. **`OPPSdiasfaltantes`:** existe y está `Started`, con desencadenador manual (`"kind": "Button"`). Escribe `item/Estado/Value` "Vencido" y "Próximo a vencer" (valores que no están en el Choice) y hace `@sub(items('For_each')?['Dias_Faltantes'],1)` sobre una columna de texto. **No conviene reutilizarlo tal cual**; la decisión corresponde a quien diseñe el flujo nuevo.
7. **Proyectos existentes:** 4 de 5 tienen más de 21 días (22, 52, 53 y 67). El nuevo límite solo aplica a proyectos nuevos; el flujo diario debe decidir qué hacer con ellos.
8. **Mínimo de 5 días frente al aviso de "falta una semana":** un proyecto creado con entre 5 y 7 días entra en la última semana desde el primer día.
9. **Zoom del editor:** no debe reutilizar `pdfZoom`, porque rompería el visor PDF (`Timer2.Start: =If(pdfZoom=81,true)`).
10. **`varUserUnidad`:** se obtiene con `LookUp(OPPSencargados, Email = Lower(User().Email), Seccion.Value)` y devuelve **solo la primera fila**. Un usuario que sea a la vez OPPS y Admin tendrá una sola de las dos unidades, lo que afecta a los cambios 5 y 6. Además, en el flujo normal los Admin no pueden abrir el editor ni scrEditorPdf: `btnAdjuntosInicio` deja `varDisplayMode` en `Disabled` para quien no es OPPS, y eso deshabilita `Gallery5.Button2`.
11. **`varEdición`:** nunca se reinicia (ver 4.6).
12. **`btnGuardarCrear`:** no comprueba la respuesta del flujo antes de arrancar `Timer1`. Es un defecto previo y la propuesta no lo cambia.

## 6. Preguntas abiertas

1. ¿Se mantiene el mínimo de 5 días? La propuesta lo conserva y añade el máximo de 21.
2. ¿La fecha por defecto debe ser hoy + 21 (la propuesta) o vacía, para obligar a elegirla?
3. ¿Se cambia el envío de la fecha a ISO (`"yyyy-mm-dd"`) y se formatea en el correo del flujo?
4. ¿El correo de creación de OPPScreateFolderProy ("Nueva Planta Arquitectónica Asignada...") también debe empezar con `[ESI]`?
5. ¿Qué se hace con los proyectos existentes que superan 21 días?
6. ¿Es intencional que `btnInicioImg_3` ponga `varEdición` en `true`?
7. Para la copia del editor (cambio 7): ¿desde cuáles de las 3 entradas debe abrirse, y debe admitir también páginas de PDF?
