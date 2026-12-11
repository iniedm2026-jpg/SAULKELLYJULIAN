# Replicar o continuar con Claude Code: Baloncesto con colores separados

## Contexto mínimo
A partir de `DATOS/Baloncesto 1.3mf` (Bambu Studio, piezas con conectores de corte y color solo como pintura), se
generó `ENTREGABLE/Baloncesto 1 - colores separados.3mf`. En él, cada color es una parte sólida con su filamento dentro
del mismo objeto. La placa con letras y los conectores no se tocaron.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`, numpy 1.26.4, **manifold3d**, lxml y opencv. Están en el Python global de este PC. pip suele
  fallar por el proxy corporativo.
- Bambu Studio 02.08.04.57 en `C:\Program Files\Bambu Studio\bambu-studio.exe`. Hay que usar `--allow-newer-file`,
  porque el original es de la 02.09.01.70.
- Disco C: casi lleno: trabaja en `D:\ClaudeTemp\baloncesto`.

## Scripts (`FUENTE/scripts_recuperados_de_la_sesion/`)
La carpeta temporal original se borró. Los scripts se **reconstruyeron desde la transcripción** reproduciendo en orden:
- las escrituras de archivos (Write/Edit),
- los `cat > archivo <<EOF`,
- los parches `sed -i` y los parches de Python.

Reflejan el estado final, pero no se han vuelto a ejecutar. Esperan la estructura de la sesión: `orig/` (el 3MF original
descomprimido), `work/`, `renders/` y `out/`, con el primer argumento apuntando a la carpeta de los módulos (`tools`).

| Archivo | Función |
|---|---|
| `m3f.py` | Lee y escribe los `.model` del 3MF |
| `geom.py` | Prismas, regiones planas y engrosado de parches |
| `verify.py` | Comprobación por ray casting |
| `render.py`, `zbuf.py` | Vistas previas |
| `do_hoop.py`, `split_hoop.py` | Aro y red: corte por la esfera del balón |
| `split_head.py` | Cabezal: pestaña blanca |
| `split_column.py`, `split_column_r.py`, `split_column_p.py` | Columna: franja roja |
| `finalize_col.py` | Limpieza final de la columna |
| `plate_layout.py` | Placas |
| `build3mf.py` | Arma el 3MF final |
| `make_nothumb.py` | Prepara las miniaturas |
| `an_*.py`, `dbg_*.py`, `stats.py`, `view_*.py`, `zoom.py`, `comp_report.py` | Análisis y depuración |

Secuencia ejecutada en la sesión, desde la carpeta de trabajo:
```
py tools/do_hoop.py tools
py tools/split_hoop.py tools
py tools/split_head.py tools
py tools/split_column_p.py tools 2.4 0.8
py tools/finalize_col.py tools work/column_split_p2.4_0.8.pkl work/column_final.pkl
py tools/plate_layout.py tools orig
py tools/build3mf.py orig work out/Baloncesto_colores_v1.3mf
:: miniaturas: laminar sin miniaturas y reutilizar las que genera Bambu
py tools/make_nothumb.py out/Baloncesto_colores_v1.3mf.stage work/nothumb.3mf
"C:\Program Files\Bambu Studio\bambu-studio.exe" --allow-newer-file --slice 0 --outputdir <dir> --export-3mf thumbs.gcode.3mf work\nothumb.3mf
py tools/build3mf.py orig work out/Baloncesto_colores_separados.3mf thumbs
:: validación final
"C:\Program Files\Bambu Studio\bambu-studio.exe" --allow-newer-file --slice 0 --outputdir <dir> --export-3mf final.gcode.3mf out\Baloncesto_colores_separados.3mf
```

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\baloncesto (C: está lleno). Lee README.md y REPLICAR_CON_CLAUDE.md de
"<ruta>\03_Trofeo_Baloncesto_Colores_Separados". Parte de ENTREGABLE\Baloncesto 1 - colores separados.3mf (y del
original en DATOS). Quiero <cambio: p. ej. clavijas 3 y 4 en azul / otro reparto de placas / otro color>. Sé preciso:
no cambies la placa con letras ni los conectores. Usa py con numpy/manifold3d/lxml (sin pip) y valida laminando todas
las placas con la CLI de Bambu Studio (--allow-newer-file). Guarda un 3MF nuevo con otro nombre y dame la ruta.
```

## Decisiones de diseño y lecciones aprendidas
- **Estructura del 3MF de Bambu:**
  - `3D/3dmodel.model` tiene los objetos con componentes.
  - `3D/Objects/object_N.model` tiene las mallas. Las partes son `type="model"` y los conectores `type="other"`.
  - `Metadata/model_settings.config` tiene partes, placas y extrusor por parte.
  - `Metadata/cut_information.xml` guarda los conectores, con índice de objeto 1-based en el orden de construcción.
  - `project_settings.config` lleva `wipe_tower_x/y`, con una entrada por placa.
- **Partición exacta:** parte A = pieza ∩ R y parte B = pieza − R. La suma de volúmenes da el original exacto.
- **El volumen manda sobre la pintura:** el `extruder` de cada parte (volume) se impone a `wall_filament` y
  `solid_infill_filament` del objeto. Por eso se quitó el naranja de paredes y relleno que tenía el objeto del aro.
- **Placas en modo por objeto:** solo el último objeto de una placa puede superar `extruder_clearance_height_to_rod`.
- **Comprobación:** se hizo por ray casting de unos 40 000 puntos por pieza contra la pintura original.

## Cómo verificar que quedó bien
- La CLI de Bambu Studio lamina las 3 placas con `result.json` → «Success».
- En el 3MF re-exportado, cada parte tiene su `extruder` (1–4), los 10 conectores siguen en `cut_information.xml` y
  `object_7.model` (la placa con letras) es idéntico byte a byte al original.
