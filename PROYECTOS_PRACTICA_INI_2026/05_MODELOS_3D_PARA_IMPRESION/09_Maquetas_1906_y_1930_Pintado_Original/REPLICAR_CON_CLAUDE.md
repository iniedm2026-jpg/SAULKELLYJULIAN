# Replicar o continuar con Claude Code: Maquetas 1906 y 1930 (pintado original, por placas)

## Contexto mínimo
El usuario pintó cada maqueta armada en Bambu Studio: `DATOS/<año>/*ENSAMBLADA*.3mf`. Los scripts relacionan cada
objeto de ese 3MF con su STL original (`DATOS/<año>/*READY FINAL*.zip`). Después colocan cada pieza en su propia placa
de la H2S, girándola solo en Z, y generan:
- un 3MF con 30 placas;
- 30 3MF individuales;
- vistas previas y un Excel de verificación.

**Las mallas pintadas se copian byte a byte**: solo cambian las transformaciones y la configuración de placas.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`, numpy, matplotlib y openpyxl. Están en el Python global. pip suele fallar por el proxy
  corporativo.
- Bambu Studio en `C:\Program Files\Bambu Studio\bambu-studio.exe` para laminar (`--slice 1 --outputdir ...`).
- Git Bash para los `slice_all*.sh`. Tienen rutas `D:\Maqueta\...` escritas dentro: ajústalas. Pon `TEMP`/`TMP` en D:,
  porque C: está casi lleno.

## Pasos exactos
1. Prepara una carpeta de trabajo, por ejemplo `D:\ClaudeTemp\maqueta1930`, con:
   - `zip_in\`: los 30 STL descomprimidos de `DATOS\1930\MAQUETA 1930 READY FINAL.zip`;
   - `3mf_in\`: `DATOS\1930\MAQUETA_1930_ENSAMBLADA_FINAL.3mf` descomprimido (es un ZIP);
   - `scripts\`: copia de `FUENTE\_trabajo\scripts`.
2. Cadena de la **1930**. Todos los scripts reciben la carpeta de trabajo como primer argumento:
   ```
   py scripts\analyze.py   D:\ClaudeTemp\maqueta1930   :: fase 1: objeto del 3MF <-> STL (out\match.json)
   py scripts\plan.py      D:\ClaudeTemp\maqueta1930   :: fases 2-5: giro en Z y posición por placa (out\plan.json)
   py scripts\build.py     D:\ClaudeTemp\maqueta1930   :: fases 5-6: 3MF de 30 placas + 30 3MF individuales
   py scripts\validate.py  D:\ClaudeTemp\maqueta1930   :: fase 7: validación contra STL y ensamblado (out\validacion.json)
   py scripts\preview.py   D:\ClaudeTemp\maqueta1930   :: miniaturas y vistas desarmada/reensamblada
   bash scripts/slice_all.sh                          :: laminado de comprobación con la CLI de Bambu
   py scripts\qa_table.py  D:\ClaudeTemp\maqueta1930 <carpeta_destino>   :: Excel de validación
   ```
3. Cadena de la **1906**: usa `FUENTE\_trabajo_1906\scripts`, con `3mf_in` = `MAQUETA_1906_ENSAMBLADA14 (1).3mf`
   descomprimido y `zip_in` = `MAQUETA 1906 READY FINAL_puzzle_3x10.zip`.
   - **`analyze1906.py`:** correspondencia triángulo a triángulo de los 32 objetos con los 30 STL.
   - **`prepare1906.py`:** une los fragmentos de c2_r1 y c3_r1, restaura la micro-isla de c2_r4 y deja el resultado
     en `3mf_src\`.
   - Después siguen `plan.py`, `build.py`, `validate1906.py`, `preview.py`, `slice_all_1906.sh` y
     `qa1906.py <work> <destino>`.
   - Revisa el orden exacto y los argumentos en la cabecera de cada script.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\maqueta (C: está lleno; TEMP/TMP en D: para la CLI de Bambu). Lee README.md y
REPLICAR_CON_CLAUDE.md de "<ruta>\09_Maquetas_1906_y_1930_Pintado_Original". El pintado de las maquetas lo hizo el
usuario sobre el 3MF armado (DATOS); NO repintes ni modifiques mallas: las mallas pintadas se copian byte a byte y
solo cambian las transformaciones y las placas. Quiero <cambio: p. ej. resolver las 5 piezas de 1906 que se salen de
la cama de la H2S / otra impresora / otro perfil>. Usa los scripts de FUENTE (py con numpy/matplotlib/openpyxl, sin
pip), valida con validate*.py y laminando cada 3MF con la CLI de Bambu Studio, y entrega en una carpeta nueva con
otro nombre.
```

## Decisiones de diseño y lecciones aprendidas
- **No tocar el pintado del usuario:**
  - Los `.model` se copian byte a byte.
  - Cuando hay que fusionar fragmentos, los atributos de triángulo (`paint_color`, `face_property`) se pasan
    literalmente.
- **Una pieza por placa:** las piezas miden 220–290 × 283–356 mm y la placa de la H2S, 340 × 320 mm.
  - Se prefieren giros de 0/90/180/270°.
  - Si no caben, se prueban otros ángulos en Z.
  - Siempre se maximiza el hueco cuadrado libre para la torre de purga.
- **1906 venía con problemas en el 3MF armado:**
  - 32 objetos para 30 piezas: c2_r1 y c3_r1 tenían una isla separada que Bambu había desplazado.
  - A c2_r4 le faltaban 8 triángulos.
  - Ver la pestaña «Casos especiales».
- **Decodificador `paint_color`:**
  - La cadena hex se lee del último carácter al primero.
  - Nibble: bits 0–1 = lados divididos. En las hojas, bits 2–3 = estado (`0b11` → estado extendido = siguiente
    nibble + 3).
  - Los hijos se recorren en orden inverso.
- **Limitación conocida:** 5 piezas de 1906 (c1_r5, c2_r3, c2_r9, c3_r2, c3_r7) no caben enteras en la H2S. Ni el
  proyecto 08 ni este lo resuelven sin escalar o cortar, y el usuario no permitió cambiar la geometría.

## Cómo verificar que quedó bien
- En `out\validacion.json`, cada pieza debe tener:
  - `faltan = 0` y `sobran = 0`;
  - `escala = [1, 1, 1]` y `det = 1`;
  - `atributos_identicos = true`, `dentro_placa = true` y `desv_max_mm` ≈ 1e-4.
- `cli_test\ind_*\result.json` debe dar «Success» en todas las piezas que caben.
- `VISTA_PREVIA_MAQUETA_REENSAMBLADA.png` coincide con la maqueta armada.
