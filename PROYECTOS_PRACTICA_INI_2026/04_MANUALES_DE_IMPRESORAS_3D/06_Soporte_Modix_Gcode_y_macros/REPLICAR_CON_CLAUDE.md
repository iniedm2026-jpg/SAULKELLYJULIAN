# Replicar o continuar con Claude Code: Soporte Modix (G-code y macros)

## Contexto mínimo
Esta carpeta reúne el soporte que se dio a la Modix BIG-Meter V4 del laboratorio (RRF, Duet 2 + Duex 5, IDEX Griffin):
1. **Reanudar una impresión cancelada.** Se imprimió el resto de la pieza como una pieza aparte, en la misma posición X/Y. El script es `FUENTE\resto_mismo_lugar.py`.
2. **Recuperar las macros de calibración** `02_Primary Auto-Z` y `06_IDEX Dual Auto-Z`.
3. **Diagnosticar el «Halted»** de la herramienta IDEX y crear una macro de prueba del sensor.
4. **Crear la calibración antes de cada impresión:** IDEX automática y luego *bed compensation*, llamada desde el G-code inicial de Cura.

## Requisitos del equipo
- Windows con **Python 3.12**, ejecutado como `py -I`. Solo usa la biblioteca estándar.
- **Este PC no está en la red de la impresora.** Los archivos se dejan en una carpeta y el usuario los sube desde otro equipo, por DWC o PanelDue.
- **Área de clientes de Modix** (support.modix3d.com): solo se entra con inicio de sesión. El usuario descarga los paquetes. No hay que copiar cookies ni perfiles de navegador.
- **Cura 5.8.1**, con flavor RepRap y extrusión relativa (M83).

## Pasos para reconstruir, ejecutar y probar
### G-code «resto en la misma posición»
1. Copie el original en una carpeta de trabajo, por ejemplo `D:\ClaudeTemp\modix_gcode\`.
2. Ajuste las constantes de `resto_mismo_lugar.py`:
   - `START`: la capa `;LAYER:` de Cura, que es la capa de la pantalla menos 1;
   - `FIRST_Z`, `LAYER_H`, `PRIME_Y`, `FIRST_F_CAP` y `FAN`.
3. Ejecute:
   ```bash
   py -I resto_mismo_lugar.py MV4BIGM_Cajon_V8.gcode MV4BIGM_Cajon_V8_RESTO_MISMO_LUGAR_desde_capa421.gcode
   ```
4. Valide con `valida.py`. Antes, edite en el script `dz` y el índice `;LAYER:420`; `dx` y `dy` valen 0 porque es la misma posición:
   ```bash
   py -I valida.py MV4BIGM_Cajon_V8.gcode MV4BIGM_Cajon_V8_RESTO_MISMO_LUGAR_desde_capa421.gcode 0 0
   ```
   El resultado tiene que ser `errores de coordenadas: 0`.

### Macros
- Las macros recuperadas son copias exactas del paquete de Modix «V3-V4 IDEX Macros» (`Calibration Macros/`). No hay que regenerarlas.
- `pre_impresion.g` y `pre_impresion_pasos.g` se editan como texto. Ver «Decisiones».

## Prompt sugerido
```
Soy del laboratorio con la Modix BIG-Meter V4 (RepRapFirmware 3.5.3, Duet 2 + Duex 5, IDEX Griffin, cama
1010x1010 fija, pórtico a todo lo ancho en X). Revisa 04_MANUALES_DE_IMPRESORAS_3D\06_Soporte_Modix_Gcode_y_macros
(README.md y REPLICAR_CON_CLAUDE.md). Necesito: <reanudar otra impresión / ajustar pre_impresion.g / revisar un Halted>.
Esta PC no está en la red de la impresora: deja los archivos en C:\Users\FABLAB\Downloads\<carpeta> y yo los subo.
No escribas macros de Modix de memoria (si faltan, dime qué descargar del área de clientes); no copies cookies ni
perfiles de navegador. Antes de reanudar en el sitio, pregúntame si la pieza tiene capas corridas.
Valida el G-code contra el original y explícame los riesgos. Responde en español.
```

## Decisiones de diseño y lecciones aprendidas
- **Capas:** la pantalla y DWC cuentan desde 1, y el `;LAYER:` de Cura desde 0. La capa 421 de la pantalla es `;LAYER:420`.
- **Reanudar en el sitio:**
  - Con `G28` y las coordenadas originales, la pieza se desalinea si la que quedó tiene un salto de pasos o se movió.
  - Hay que preguntar primero. Imprimir el resto aparte y pegarlo fue la alternativa que el usuario aceptó.
- **Seguridad con una pieza en la cama:**
  - Hacer `G1 H2 Z10` antes de todo.
  - Usar `T0 P0` para no ejecutar las macros de cambio de herramienta.
  - Subir Z antes de mover X/Y, porque el pórtico ocupa todo X. Nunca bajar cerca del rango Y de una pieza existente.
  - `pause.g` y el sensor de filamento aparcan el cabezal y pueden chocar contra la pieza.
- **Primera capa de la pieza nueva:** 0,2 mm, 20 mm/s y ventilador apagado. La extrusión se escala por 0,2/0,15.
- **«Halted» de la calibración IDEX:**
  - Lo provoca la macro de Modix con `M112` cuando el cubo no detecta el contacto.
  - Revise primero que la boquilla esté limpia y lea `0:/sys/IAC_log.txt`.
  - La herramienta va conectada en `E2_STOP` de la Duex, cable P-4.
- **Error de Modix:** `03_ IDEX Primary Z-offset` va a X0 Y0 porque usa variables que nunca calcula, así que siempre termina en Halted. No la use: `01_ Run` ya calcula el offset Z.
- **Calibración antes de imprimir:**
  - La herramienta IDEX se usa con la cama **apagada y fría**, regla de Modix.
  - La cama la controla un Autonics de corriente alterna, no la Duet, así que se pide al operador que la encienda.
  - La macro de Modix escribe `config_probe.g` pero no lo aplica hasta reiniciar. Por eso se ejecuta `M98 P"0:/sys/config_probe.g"`.
  - En RRF, Cancel en un `M291` solo detiene la macro actual. Se usa una bandera global más `abort` para cancelar la impresión.
  - Si el G-code inicial no tiene un marcador de temperatura de cama, Cura antepone `M190 S60`. Por eso se pasa `B{material_bed_temperature_layer_0}`.

## Cómo verificar que quedó bien
- `valida.py` da 0 errores de coordenadas, y la extrusión total cambia solo por el grosor de la primera capa.
- El encabezado del G-code muestra 380 capas, `MINZ:0.2` y los límites X 100,6–237,2 e Y 71,9–167,0. Revise también la vista previa en un visor de G-code; Cura sirve para abrirlo.
- **En la impresora:** el primer uso de `pre_impresion.g` debe hacerse con alguien presente. `00_Test sensor IDEX` tiene que alternar entre `true` y `false` al tocar el cubo.
