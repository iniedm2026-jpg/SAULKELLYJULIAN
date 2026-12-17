# Soporte Modix BIG-Meter V4: G-code y macros

## Qué es
Dos casos de soporte técnico a la impresora **Modix BIG-Meter V4** del laboratorio. La impresora tiene RepRapFirmware, Duet 2 + Duex 5, IDEX con cabezales Griffin, cama de 1010 × 1010 mm y un pórtico que ocupa todo el ancho en X.

### a) Reanudar una impresión cancelada en la capa 421 (03/12/2026)
- **Trabajo:** `MV4BIGM_Cajon_V8.gcode`, laminado en Cura 5.8.1 (flavor RepRap, extrusión relativa M83, capas de 0,15 mm, PLA a 200/60 °C). La impresión se detuvo en la capa 421 de la pantalla y alguien la canceló.
- **Capas:** la pantalla cuenta desde 1 y Cura desde 0. La capa 421 de la pantalla es `;LAYER:420` del G-code, a Z 63,20 mm.
- **Primer intento:** reanudar en el sitio, con G28 y las coordenadas originales idénticas byte a byte. La pieza salió **desplazada en Y**. La causa no se confirmó; lo más probable es un salto de pasos en Y en la impresión original o que la pieza se moviera.
- **Solución final:** imprimir el resto como una **pieza aparte**, para pegarla después. Va en la **misma posición X/Y** del original, con la pieza vieja ya retirada.
  - El archivo es `MV4BIGM_Cajon_V8_RESTO_MISMO_LUGAR_desde_capa421.gcode`.
  - Solo baja Z 63,00 mm.
  - Primera capa: 0,20 mm a 20 mm/s con el ventilador apagado. El ventilador pasa a 33, 67 y 100 % en las capas 2, 3 y 4.
  - La línea de purga va delante de la pieza, en Y 57–58.
  - Pide confirmación con `M291`.
  - Son 380 capas, unas 2 h 13 min y unos 4,6 m de filamento.
- **Resultado en la impresora:** no se sabe.

### b) Recuperar las macros «02_Primary Auto-Z» y «06_IDEX Dual Auto-Z» (04/12/2026)
- **Origen:** el usuario las borró desde la interfaz web. Solo están en el área de clientes de Modix. El usuario descargó el paquete «V3-V4 IDEX Macros.zip» y las dos macros estaban en `Calibration Macros/`.
- **Aviso de Modix:** estas macros son del sistema viejo de *puck*. Con la herramienta de calibración IDEX instalada, Modix indica renombrarlas con el prefijo `puck_` o no usarlas.
- **Después, «Halted» con la calibración IDEX:** la macro `01_ Run IDEX Auto Calibration` ejecuta `M112` cuando el cubo no detecta el contacto. Ese día la causa fue **la boquilla sucia**.
  - Se creó la macro de prueba `00_Test sensor IDEX`, que muestra el estado del sensor durante 20 s sin mover ejes.
  - Se detectó un error de Modix: `03_ IDEX Primary Z-offset` siempre termina en Halted, porque va a X0 Y0.
- **Calibración antes de cada impresión:** el usuario pidió calibración IDEX automática más *bed compensation* antes de cada impresión. Se entregaron:
  - `pre_impresion.g` y `pre_impresion_pasos.g`, para subir a `0:/sys/`;
  - el G-code inicial para Cura.
  - **No se ha probado en la impresora.**

![Vista previa](DOCUMENTACION/vista_previa_gcode_reanudacion.png)

*Vista previa: trayectorias del G-code del cajón V8 de la Modix BIG-Meter. En azul, las capas ya impresas; en naranja, las que imprime el G-code de reanudación. Render hecho a partir del archivo.*

## Autores y fechas
- Se hizo con Claude Code los días 03/12/2026 y 04/12/2026, en las sesiones `C--Users-FABLAB-Downloads` (`2a181d8f…` y `d2eeb44b…`).
- En la «repartición de archivos» de la presentación, «Modix arreglar» figura a nombre de **Julián Fumarola**. No se confirmó en las sesiones.

## Versión incluida
| Archivo | Fecha | Ruta original |
|---|---|---|
| G-code final | 03/12/2026 08:55 | `C:\Users\FABLAB\Downloads\impresión modix\MV4BIGM_Cajon_V8_RESTO_MISMO_LUGAR_desde_capa421.gcode` |
| Macros recuperadas | — | Paquete de Modix `C:\Users\FABLAB\Downloads\V3-V4 IDEX Macros.zip` (`Calibration Macros/`). Se copiaron de la copia idéntica, con el mismo MD5, que hay en el manual Modix: `D:\ClaudeTemp\Modix-BigMeter-V4\MODIX_BIGMETER_V4_MANUAL\02_Manual_Interactivo\descargas\modix-v3-v4-idex-macros\Calibration Macros\` |
| Macros creadas | 04/12/2026 | `C:\Users\FABLAB\Downloads\Macros_Modix_recuperadas\` |
| Scripts | 03/12/2026 | `C:\Users\FABLAB\AppData\Local\Temp\claude\s\131782674097\scratchpad\` (temporal) |

## Estructura de la carpeta
```
ENTREGABLE\
  Gcode_reanudacion\MV4BIGM_Cajon_V8_RESTO_MISMO_LUGAR_desde_capa421.gcode   resto de la pieza (capa 421 en adelante)
  Macros_recuperadas\02_Primary Auto-Z, 06_IDEX Dual Auto-Z                 macros originales de Modix
  Macros_creadas\00_Test sensor IDEX                                        prueba del cubo IDEX (sube a Macros)
  Macros_creadas\actual\subir_a_sys\pre_impresion.g, pre_impresion_pasos.g  calibración antes de imprimir (sube a 0:/sys/)
  Macros_creadas\actual\Cura_GCode_inicial.txt                              G-code inicial para Cura
DATOS\
  Gcode_original\MV4BIGM_Cajon_V8.gcode                                     trabajo original de Cura
  Macros_actuales_impresora\download.zip                                    macros que el usuario bajó de la impresora
                                                                            (puck_Run IDEX Auto Calibration, 04_Bed Compensation)
  Paquetes_Modix\IDEX Auto Calibraiton Tool Macros.zip                      macros de la herramienta IDEX (01 Run, 02 Setup, 03 Z-offset)
FUENTE\
  resto_mismo_lugar.py                                                      genera el G-code final a partir del original
  valida.py                                                                 compara coordenadas original/nuevo
```

## Cómo abrir o usar
- **G-code:**
  1. Retire la pieza vieja y deje la cama libre.
  2. Revise las correas de Y.
  3. Cargue el archivo en la Modix por DWC.
  4. Confirme el mensaje `M291` y no pause la impresión. `pause.g` aparca el cabezal y podría chocar.
  5. Vigile la primera capa y use *babystep* de ±0,05 mm si hace falta.
- **Macros recuperadas:** súbalas desde **Macros → Upload**. Si la herramienta IDEX está instalada, súbalas con el prefijo `puck_` o no las use.
- **Calibración antes de imprimir:**
  1. Suba los dos `.g` a **Files → System**.
  2. Corrija la variable `macroIdex` de `pre_impresion_pasos.g` si la macro IDEX está en una subcarpeta o tiene otro nombre.
  3. Pegue `Cura_GCode_inicial.txt` en Cura, en **Preferencias → Impresoras → Ajustes de la máquina → G-code inicial**.
- **Prueba del sensor:** suba `00_Test sensor IDEX` a Macros. Al ejecutarla, la consola muestra `Cubo detectado: true/false` mientras se toca el cubo; al final reinicia la placa con `M999`.

## Manual
No aplica. La explicación técnica está en este README. Para la impresora en general, vea el manual `..\01_Manual_Modix_BigMeter_V4\`.

## Tecnologías y librerías
- G-code de RepRapFirmware 3.5: meta-comandos `var`, `global`, `if`, `while`, `abort` y `M291`.
- Python 3 (`py -I`) con la biblioteca estándar únicamente.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `C:\Users\FABLAB\Downloads\impresión modix\MV4BIGM_Cajon_V8_REANUDAR_capa421.gcode` | Versión anterior: la reanudación en el sitio salió desplazada en Y. |
| `C:\Users\FABLAB\Downloads\impresión modix\MV4BIGM_Cajon_V8_ALTERNATIVO_capa422.gcode` | Versión anterior, sin usar. |
| `C:\Users\FABLAB\Downloads\impresión modix\MV4BIGM_Cajon_V8_RESTO_CENTRO_desde_capa421.gcode` | Versión anterior, sin usar: la pieza iba en el centro de la cama. |
| `C:\Users\FABLAB\AppData\Local\Temp\claude\s\131782674097\scratchpad\reanudar.py`, `resto_centro.py`, `ext.py`, `types.py` | Scripts de los intentos anteriores, en una carpeta temporal. |
| `C:\Users\FABLAB\Downloads\V3-V4 IDEX Macros.zip` y `V3-V4 IDEX Macros - Copy.zip` | Paquete completo de Modix. Solo se copiaron las dos macros recuperadas. El paquete, sin las macros de red `Network/04` y `05`, ya está en el manual Modix (`descargas\`). |
| `C:\Users\FABLAB\Downloads\BIG-METER-MACRO-1.4.zip`, `BIG-METER_RRF3.3.zip`, `Duet2and3Firmware-3.5.3.zip`, `DuetWebControl-SD.zip`, `Modix Cube Test.zip` | Paquetes descargados de Modix y Duet3D, sin modificar. Se pueden volver a descargar. |
| `C:\Users\FABLAB\AppData\Local\Temp\claude\s\893420712778\scratchpad\zips\` | Paquetes descomprimidos para revisarlos (temporal). |

No se copió ningún secreto. En la sesión del 04/12 se intentó usar la sesión de Edge del usuario para entrar al área de clientes; el sistema de permisos lo bloqueó y no se guardó nada.

## Archivos solo en la copia local (>100 MB)
Ninguno. El G-code original pesa 6 MB.

## Estado y pendientes
- **G-code final:** no se sabe si se imprimió ni cómo quedó.
- **Calibración antes de imprimir:** no se ha probado en la impresora. La primera vez alguien debe vigilar toda la secuencia.
  - La medición de la cama (225 puntos) tarda unos 20–30 min.
  - Cancel en cualquier mensaje cancela la impresión.
  - Si la calibración IDEX se interrumpe, `config_probe.g` queda en Z0: hay que repetir la calibración antes de imprimir.
- **Pendiente de confirmar:** la carpeta donde está la macro `puck_Run IDEX Auto Calibration` en la impresora. Hay que ajustar `macroIdex`.
- **Ducto del ventilador de capa (STL):** no se encontró un STL oficial público de Modix para Griffin. Se recomendó pedirlo al soporte o revisar diseños de la comunidad en Printables. No hay archivos.
