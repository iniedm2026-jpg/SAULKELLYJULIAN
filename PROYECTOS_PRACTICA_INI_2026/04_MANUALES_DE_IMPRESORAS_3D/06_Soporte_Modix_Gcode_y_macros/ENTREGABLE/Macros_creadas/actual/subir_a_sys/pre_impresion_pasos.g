; pre_impresion_pasos.g - Pasos de la calibración antes de imprimir
; No ejecutar sola: la llama pre_impresion.g. Subir a Files > System (0:/sys/).
;
; Ruta de la macro de Modix "Run IDEX Auto Calibration" en la impresora.
; Si está dentro de una subcarpeta de Macros, o si le cambias el nombre, corrige esta línea:
var macroIdex = "0:/macros/puck_Run IDEX Auto Calibration"

var cama = 0
if exists(param.B)
  set var.cama = param.B

; ---------- 1) Calibración IDEX auto (cama APAGADA y FRÍA) ----------
; Modix: la herramienta se usa con la cama apagada y a temperatura ambiente;
; con la cama caliente se puede dañar y mide mal.
if heat.bedHeaters[0] != -1
  M140 S0 ; si la Duet controla la cama, la apaga

M291 S3 R"Calibración antes de imprimir (1/2)" P"Cama APAGADA en el controlador Autonics y fría. Herramienta IDEX en su base. Boquillas limpias. OK para empezar la calibración IDEX; Cancel cancela la impresión."

G10 P0 S1 R1 ; marca: la macro de Modix deja T0 en 0 °C solo si llega al final
M98 P{var.macroIdex}
if tools[0].active[0] != 0
  abort "La calibración IDEX no terminó: se cancela la impresión. config_probe.g pudo quedar en Z0; vuelve a correr la calibración IDEX antes de imprimir o reiniciar."

M98 P"0:/sys/config_probe.g" ; carga el offset Z nuevo del primario (la macro de Modix solo lo escribe en el archivo)

; ---------- 2) Bed compensation (cama a temperatura de impresión) ----------
M291 S3 R"Calibración antes de imprimir (2/2)" P{"Retira la herramienta IDEX de la cama y déjala en su base. Enciende la cama en el Autonics (Cura: " ^ var.cama ^ " °C) y espera a que llegue. OK para medir la cama; Cancel cancela la impresión."}

if heat.bedHeaters[0] != -1 && var.cama > 0
  M190 S{var.cama} ; si la Duet controla la cama, espera la temperatura

G28 ; re-home con el offset Z nuevo
if result = 2
  abort "Falló el homing: se cancela la impresión."

G29 S2 ; borra la compensación anterior
G29    ; mide y activa la compensación (igual que la macro 04_Bed Compensation)
if result = 2
  abort "Falló la bed compensation (G29): se cancela la impresión."

G90
set global.preImpOk = true
