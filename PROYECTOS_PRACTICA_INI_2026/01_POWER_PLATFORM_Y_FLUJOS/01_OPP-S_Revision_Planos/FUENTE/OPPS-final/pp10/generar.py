# -*- coding: utf-8 -*-
"""PP-10 (24/11): especialista OPP-S opcional al crear una planta (srcCrear), sobre la versión PUBLICADA 20261124T135831Z.

  - Ventana "1. Supervisor encargado": además del supervisor, se puede elegir (opcional) al especialista de OPPS.
    Se registra en OPPSencargados con el mismo flujo que usa "Asignar especialista" (OPPScreateSupEncargados).
  - Formulario: junto al supervisor aparece "Especialista por parte de OPPS (opcional)" (se puede cambiar o quitar).
  - Al terminar de subir los adjuntos, si hay especialista, se llama a OPPScreateEncargado (lo mismo que hace el
    supervisor con "Asignar especialista"): guarda el especialista, pasa el proyecto a "En revisión" y envía el correo
    al supervisor, al especialista y al encargado INI. Si no se elige, todo sigue igual que antes.

Ningún flujo cambia. Cada cambio reemplaza un texto que debe aparecer exactamente una vez (si la app cambió, se detiene).
Salida: pp10/borradores/srcCrear.pa.yaml
"""
import os
import re
import sys

sys.path.insert(0, "D:/ClaudeTemp/OPPS-final/scripts")
import yaml_utils as u  # noqa: E402

BASE = "D:/FLUJOS OPPS/OPP-S entrega final/06_Respaldo_24-11-2026/app/OPP-S/pantallas_publicada_20261124T135831Z"
OUT = "D:/ClaudeTemp/OPPS-final/pp10/borradores"


def bloque(t, control, siguiente):
    if t.count(f"- {control}:\n") != 1:
        raise SystemExit(f"{control} aparece más de una vez")
    a = t.index(f"- {control}:\n")
    b = t.index(f"- {siguiente}:\n", a)
    return a, b


def en_bloque(t, control, siguiente, cambios):
    a, b = bloque(t, control, siguiente)
    return t[:a] + u.reemplazar(t[a:b], cambios, control) + t[b:]


def sangrar(texto, n):
    return "\n".join((" " * n + l) if l else l for l in texto.split("\n"))


t = open(f"{BASE}/srcCrear.pa.yaml", encoding="utf-8").read()

# 1. Al entrar a la pantalla, cada planta nueva empieza sin especialista elegido.
t = u.reemplazar(t, [(
    '        Set(gblEncargadoLookup, {Id: 0, Value: ""});\n',
    '        Set(gblEncargadoLookup, {Id: 0, Value: ""});\n'
    '        // Especialista OPP-S opcional: cada planta nueva empieza sin especialista elegido.\n'
    '        Set(varIDEspCrear, Blank());\n'
    '        Reset(cmbEspecialistaNueva);\n',
)], "srcCrear.OnVisible")

# 2. Donde se reinician los combos del formulario, también el del especialista.
patron = re.compile(r"( *)Reset\(ComboBox1_1\);\n")
n = len(patron.findall(t))
if n != 5:
    raise SystemExit(f"Reset(ComboBox1_1) aparece {n} veces (se esperaban 5)")
t = patron.sub(lambda m: f"{m.group(1)}Reset(ComboBox1_1);\n{m.group(1)}Reset(cmbEspecialistaCrear);\n", t)

# 3. Formulario: supervisor a la mitad izquierda; especialista (opcional) a la derecha.
t = en_bloque(t, "Label1_5", "Label1_6", [("LayoutGridColumnEnd: =14", "LayoutGridColumnEnd: =7")])
t = en_bloque(t, "ComboBox1", "ComboBox1_1", [("LayoutGridColumnEnd: =14", "LayoutGridColumnEnd: =7")])

ESP_FORM = '''- lblEspecialistaCrear:
    Control: Label@2.5.1
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      BorderStyle: =BorderStyle.None
      BorderThickness: =2
      Color: =RGBA(50, 49, 48, 1)
      DisabledBorderColor: =RGBA(0, 0, 0, 0)
      DisabledColor: =RGBA(161, 159, 157, 1)
      Fill: =RGBA(255, 255, 255, 1)
      FocusedBorderThickness: =4
      Font: =Font.'Segoe UI'
      FontWeight: =FontWeight.Semibold
      LayoutGridColumnEnd: =14
      LayoutGridColumnStart: =7
      LayoutGridRowEnd: =10
      LayoutGridRowStart: =9
      Text: ="Especialista por parte de OPPS (opcional)."
      X: =28
      Y: =529
- cmbEspecialistaCrear:
    Control: Classic/ComboBox@2.4.0
    Properties:
      BorderColor: =RGBA(245, 245, 245, 1)
      ChevronBackground: =RGBA(245, 245, 245, 1)
      ChevronDisabledBackground: =RGBA(242, 242, 241, 0)
      ChevronDisabledFill: =RGBA(161, 159, 157, 1)
      ChevronFill: =RGBA(50, 49, 48, 1)
      ChevronHoverBackground: =RGBA(245, 245, 245, 1)
      ChevronHoverFill: =RGBA(50, 49, 48, 1)
      Color: =RGBA(50, 49, 48, 1)
      DefaultSelectedItems: |-
        =// Especialista elegido en la ventana inicial (si no se eligió, queda vacío).
        AddColumns(
            Filter(
                OPPSencargados,
                ID = Coalesce(varIDEspCrear, -1) &&
                Seccion.Value = "OPPS"
            ),
            NombreEspecialistaOPPS,
            Encargado.DisplayName
        )
      DisabledBorderColor: =RGBA(0, 0, 0, 0)
      DisabledColor: =RGBA(161, 159, 157, 1)
      DisabledFill: =RGBA(242, 242, 241, 0)
      DisplayFields: =["NombreEspecialistaOPPS"]
      Font: =Font.'Segoe UI'
      HoverBorderColor: =RGBA(16, 110, 190, 1)
      HoverColor: =RGBA(50, 49, 48, 1)
      HoverFill: =RGBA(245, 245, 245, 1)
      InputTextPlaceholder: ="Opcional. Si lo deja vacío, el supervisor lo asignará."
      Items: |-
        =AddColumns(
            Filter(
                OPPSencargados,
                Seccion.Value = "OPPS"
            ),
            NombreEspecialistaOPPS,
            Encargado.DisplayName
        )
      LayoutGridColumnEnd: =13
      LayoutGridColumnStart: =7
      LayoutGridRowEnd: =11
      LayoutGridRowStart: =10
      PressedBorderColor: =RGBA(16, 110, 190, 1)
      PressedColor: =RGBA(255, 255, 255, 1)
      PressedFill: =RGBA(0, 120, 212, 1)
      SearchFields: =["NombreEspecialistaOPPS"]
      SelectMultiple: =false
      SelectionColor: =RGBA(255, 255, 255, 1)
      SelectionFill: =RGBA(0, 120, 212, 1)
      Size: =11
      Tooltip: ="Si elige un especialista, el proyecto pasa directo a revisión y el supervisor no tiene que asignarlo."
      X: =40
      Y: =40
- icoQuitarEspCrear:
    Control: Classic/Icon@2.5.0
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      Color: =RGBA(96, 94, 92, 1)
      DisabledBorderColor: =RGBA(0, 0, 0, 0)
      DisabledColor: =RGBA(225, 223, 221, 1)
      DisabledFill: =RGBA(0, 0, 0, 0)
      FocusedBorderThickness: =4
      HoverBorderColor: =RGBA(0, 0, 0, 0)
      HoverColor: =RGBA(0, 62, 108, 1)
      HoverFill: =RGBA(0, 0, 0, 0)
      Icon: =Icon.Cancel
      LayoutGridColumnEnd: =14
      LayoutGridColumnStart: =13
      LayoutGridRowEnd: =11
      LayoutGridRowStart: =10
      OnSelect: |-
        =Set(varIDEspCrear, Blank());
        Reset(cmbEspecialistaNueva);
        Reset(cmbEspecialistaCrear)
      PaddingBottom: =8
      PaddingLeft: =8
      PaddingRight: =8
      PaddingTop: =8
      PressedBorderColor: =RGBA(0, 0, 0, 0)
      PressedColor: =RGBA(0, 62, 108, 1)
      PressedFill: =RGBA(0, 0, 0, 0)
      Tooltip: ="Quitar el especialista (lo asignará el supervisor)"
      Visible: =!IsBlank(cmbEspecialistaCrear.Selected.ID)
'''
a, _ = bloque(t, "ComboBox1_1", "Label1_7")
ind = len(t[:a]) - len(t[:a].rstrip(" "))
t = t[:a - ind] + sangrar(ESP_FORM, ind) + t[a - ind:]

# 4. Ventana inicial: título, tamaño y el especialista opcional bajo el supervisor.
t = en_bloque(t, "ctnEncargadoCrear", "lblEncTitCrear", [("Height: =276", "Height: =430")])
t = en_bloque(t, "lblEncTitCrear", "lblEncAyudaCrear", [
    ('Text: ="1. Supervisor encargado"', 'Text: ="1. Supervisor y especialista encargados"')])

ESP_POPUP = '''- lblEspTitCrear:
    Control: Label@2.5.1
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      Color: =RGBA(0, 48, 84, 1)
      Font: =Font.'Segoe UI'
      FontWeight: =FontWeight.Semibold
      Height: =28
      Size: =12
      Text: ="Especialista de OPPS (opcional)"
- lblEspAyudaCrear:
    Control: Label@2.5.1
    Properties:
      AutoHeight: =true
      BorderColor: =RGBA(0, 0, 0, 0)
      Color: =RGBA(96, 94, 92, 1)
      Font: =Font.'Segoe UI'
      Height: =40
      Size: =10
      Text: ="Si ya sabe quién hará la revisión, selecciónelo y el supervisor no tendrá que asignarlo. Si lo deja vacío, el supervisor lo asignará después."
- cmbEspecialistaNueva:
    Control: Classic/ComboBox@2.4.0
    Properties:
      BorderColor: =RGBA(220, 220, 220, 1)
      ChevronBackground: =RGBA(245, 245, 245, 1)
      ChevronFill: =RGBA(50, 49, 48, 1)
      Color: =RGBA(50, 49, 48, 1)
      DisplayFields: =["EspecialistaOPPS"]
      Fill: =RGBA(245, 245, 245, 1)
      Font: =Font.'Segoe UI'
      InputTextPlaceholder: ="Opcional. Seleccione al especialista encargado por parte de OPPS."
      Items: |-
        =AddColumns(
            Office365Users.SearchUser({
                searchTerm: Self.SearchText,
                top: 50
            }),
            EspecialistaOPPS,
            First(
                Split(Lower(Mail), "@")
            ).Value
        )
      SearchFields: =["EspecialistaOPPS"]
      SelectMultiple: =false
      SelectionColor: =RGBA(255, 255, 255, 1)
      SelectionFill: =RGBA(0, 120, 212, 1)
      Tooltip: ="Directorio de Office 365"
'''
a, _ = bloque(t, "btnCrearEncargado", "lblEncResumenCrear")
ind = len(t[:a]) - len(t[:a].rstrip(" "))
t = t[:a - ind] + sangrar(ESP_POPUP, ind) + t[a - ind:]

I = " " * 20  # sangría de la fórmula OnSelect de btnCrearEncargado
t = en_bloque(t, "btnCrearEncargado", "lblEncResumenCrear", [(
    f'{I});\n\n{I}Notify("Se ha creado con éxito el Supervisor de OPPS encargado",NotificationType.Success);\n',
    f'{I});\n\n'
    f'{I}// Especialista opcional: se registra en OPPSencargados igual que en "Asignar especialista".\n'
    f'{I}If(\n'
    f'{I}    IsBlank(cmbEspecialistaNueva.Selected.Mail),\n'
    f'{I}    Set(varIDEspCrear, Blank()),\n'
    f'{I}    Set(\n'
    f'{I}        varIDEspCrear,\n'
    f'{I}        Value(\n'
    f'{I}            OPPScreateSupEncargados.Run(\n'
    f'{I}                cmbEspecialistaNueva.Selected.Mail,\n'
    f'{I}                Lower(User().Email)\n'
    f'{I}            ).idopps\n'
    f'{I}        )\n'
    f'{I}    )\n'
    f'{I});\n\n'
    f'{I}Notify(\n'
    f'{I}    If(\n'
    f'{I}        IsBlank(varIDEspCrear),\n'
    f'{I}        "Se ha creado con éxito el Supervisor de OPPS encargado",\n'
    f'{I}        "Se han registrado con éxito el supervisor y el especialista de OPPS encargados"\n'
    f'{I}    ),\n'
    f'{I}    NotificationType.Success\n'
    f'{I});\n',
)])

t = en_bloque(t, "lblEncResumenCrear", "Label2", [(
    '                  Text: "=\\"Correo del colaborador elegido: \\" &\\nCoalesce(Lower(cmbPersonaNueva.Selected.Mail), \\"ninguno\\") "\n',
    '                  Text: |-\n'
    '                    ="Supervisor: " & Coalesce(Lower(cmbPersonaNueva.Selected.Mail), "ninguno") &\n'
    '                    "   ·   Especialista: " & Coalesce(Lower(cmbEspecialistaNueva.Selected.Mail), "ninguno (lo asignará el supervisor)")\n',
)])

# 5. Al terminar de subir los adjuntos: si hay especialista, se asigna como lo haría el supervisor.
J = " " * 14
t = en_bloque(t, "Timer1", "Rectangle5", [(
    f'{J});\n{J}Notify("Se ha registrado con éxito su planta arquitectónica.", NotificationType.Success);\n',
    f'{J});\n'
    f'{J}// Especialista elegido al crear: OPPScreateEncargado (el mismo de "Asignar especialista") lo guarda en el\n'
    f'{J}// proyecto, lo pasa a "En revisión" y envía el correo al supervisor, al especialista y al encargado INI.\n'
    f'{J}If(\n'
    f'{J}    !IsBlank(cmbEspecialistaCrear.Selected.ID) && !IsBlank(varIDProy),\n'
    f'{J}    OPPScreateEncargado.Run(\n'
    f'{J}        Text(cmbEspecialistaCrear.Selected.ID),\n'
    f'{J}        Text(varIDProy)\n'
    f'{J}    )\n'
    f'{J});\n'
    f'{J}Notify(\n'
    f'{J}    If(\n'
    f'{J}        IsBlank(cmbEspecialistaCrear.Selected.ID),\n'
    f'{J}        "Se ha registrado con éxito su planta arquitectónica.",\n'
    f'{J}        "Se ha registrado con éxito su planta arquitectónica y quedó asignada al especialista."\n'
    f'{J}    ),\n'
    f'{J}    NotificationType.Success\n'
    f'{J});\n',
)])

# 6. "Crear nuevo" y "Volver": la siguiente planta empieza sin especialista elegido.
K = " " * 20
t = en_bloque(t, "btnCrearNueva", "btnNoCrearNueva", [(
    f'{K}Set(crearPlanta, true); \n',
    f'{K}Set(crearPlanta, true); \n{K}Set(varIDEspCrear, Blank());\n{K}Reset(cmbEspecialistaNueva);\n',
)])
t = en_bloque(t, "btnNoCrearNueva", "Label6", [(
    f'{K}Navigate(scrInicio,ScreenTransition.Fade);\n',
    f'{K}Navigate(scrInicio,ScreenTransition.Fade);\n{K}Set(varIDEspCrear, Blank());\n',
)])

# 7. Mensaje mientras se guarda.
t = u.reemplazar(t, [(
    '            Text: ="Guardando su registro. El supervisor encargado será notificado."\n',
    '            Text: |-\n'
    '              =If(\n'
    '                  IsBlank(cmbEspecialistaCrear.Selected.ID),\n'
    '                  "Guardando su registro. El supervisor encargado será notificado.",\n'
    '                  "Guardando su registro. El supervisor y el especialista serán notificados."\n'
    '              )\n',
)], "Label6")

# ---- validación
_, ctr, prob = u.validar(t, "srcCrear")
errs = u.validar_esquema(u.cargar(t))
print(f"srcCrear: {len(ctr)} controles, {len(prob)} problemas, {len(errs)} errores de esquema")
for p in prob + errs:
    print("   -", p)
if prob or errs:
    raise SystemExit(1)
os.makedirs(OUT, exist_ok=True)
open(f"{OUT}/srcCrear.pa.yaml", "w", encoding="utf-8", newline="\n").write(t)
print("ok", f"{OUT}/srcCrear.pa.yaml")
