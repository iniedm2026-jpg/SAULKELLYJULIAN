; pre_impresion.g - Calibración antes de cada impresión
; Modix BIG-METER V4 IDEX (FabLab). Subir a Files > System (0:/sys/).
; Se llama desde el G-code inicial de Cura:
;   M98 P"0:/sys/pre_impresion.g" B{material_bed_temperature_layer_0}
; Ejecuta pre_impresion_pasos.g (IDEX auto + bed compensation).
; Si cualquier paso se cancela o no termina, cancela la impresión.

var cama = 0
if exists(param.B)
  set var.cama = param.B

if !exists(global.preImpOk)
  global preImpOk = false
set global.preImpOk = false

M98 P"0:/sys/pre_impresion_pasos.g" B{var.cama}

; Cancel en un mensaje solo detiene la macro donde está, no la impresión.
; Por eso se revisa aquí: abort cancela también el archivo de impresión.
if !global.preImpOk
  abort "Calibración antes de imprimir cancelada o incompleta: se cancela la impresión."

G90 ; coordenadas absolutas
