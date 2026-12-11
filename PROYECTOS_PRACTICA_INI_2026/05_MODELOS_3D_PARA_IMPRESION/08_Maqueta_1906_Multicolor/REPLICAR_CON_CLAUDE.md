# Replicar o continuar con Claude Code: Maqueta 1906 multicolor (v3)

## Contexto mínimo
Hay 30 piezas STL de una maqueta topográfica (c1–c3 × r1–r10) que **no se pueden modificar**: ni geometría, ni escala,
ni remallado. Se colorean para Bambu Studio en crema, rojo, azul y verde:
- el **rojo** en 3 franjas horizontales de capa completa, de 1 mm;
- el azul y el verde como zonas locales pintadas, sacadas de fotos registradas sobre la malla.

La salida es un 3MF por pieza y un ensamblaje. El encargo original está en `DOCUMENTACION/PROMPT.txt`.

> Existe una versión posterior (21/10/2026) con el pintado propio del usuario: proyecto 09. Si te piden «la maqueta
> 1906 para imprimir», confirma cuál de las dos quieren.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`, numpy, OpenCV, Pillow y matplotlib. Están en el Python global. pip suele fallar por el proxy
  corporativo.
- Bambu Studio en `C:\Program Files\Bambu Studio\bambu-studio.exe`. La CLI se usó para re-guardar (`--export-3mf`) y
  laminar (`--slice`). La v3 se validó con la 02.08.02.61; hoy el PC tiene la 02.08.04.57.
- **El disco C: se llenó el 02/10/2026.** Lanza la CLI de Bambu con `TEMP` y `TMP` apuntando a D: (por ejemplo
  `D:\ClaudeTemp\1906\tmp_bambu`) y manda la salida de los comandos a archivos en D:.

## Pasos exactos (regenerar la v3)
1. Prepara la carpeta de trabajo con la estructura que esperan los scripts, que se ejecutan con la carpeta `work` como
   directorio actual:
   ```
   D:\ClaudeTemp\1906\work\
     scripts\   <- FUENTE\work\scripts
     tpl\       <- FUENTE\work\tpl
     an\        <- FUENTE\work\an (masks.npz, heightmap_0.5.npz)
     stl\       <- ENTREGABLE\MAQUETA_1906_MULTICOLOR_FINAL\STL_ORIGINALES\*.stl
   ```
2. Pinta y escribe los proyectos desde `D:\ClaudeTemp\1906\work`:
   ```
   py scripts\produce3.py paint      :: pintura por pieza (pool de 8 procesos) -> cache3\*.pkl
   py scripts\produce3.py write      :: 3MF por pieza -> deliver3\3MF_POR_PIEZA\
   py scripts\produce3.py assembly   :: deliver3\ENSAMBLAJE\MAQUETA_1906_ENSAMBLADA.3mf
   ```
3. Valida:
   ```
   py scripts\validate_cli3.py reopen   :: re-guarda con la CLI de Bambu y compara
   py scripts\validate_cli3.py slice    :: lamina con la CLI de Bambu y analiza el G-code
   py scripts\validate_geom.py
   ```
4. Genera el informe, las tablas y la copia del código en `deliver3\VALIDACION` con `py scripts\report3.py`.
5. Empaqueta con `scripts\finalize3.py`. Usa `BASE = ..` (la carpeta padre de `work`) y crea o actualiza el ZIP y la
   carpeta extraída: revísalo antes de ejecutarlo.

Las franjas rojas (`RED_BANDS`) y el margen `EPS` están en `colormodel.py` y `paint3.py`.

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\1906 (C: está lleno; pon TEMP/TMP en D: al usar la CLI de Bambu). Lee README.md y
REPLICAR_CON_CLAUDE.md de "<ruta>\08_Maqueta_1906_Multicolor" y el LEEME.md del paquete. Las 30 piezas STL NO se
pueden modificar (ni escala, ni reparación, ni remallado): solo cambia color y datos de Bambu Studio. Quiero
<cambio: p. ej. franjas rojas a otras alturas / perfil de boquilla 0.2 / quitar el verde>. Usa FUENTE\work\scripts
(produce3.py, paint3.py, write3mf.py, validate_cli3.py) con py, sin pip. Valida re-guardando y laminando con la CLI
de Bambu Studio y comprueba capa por capa que el rojo cae solo en las capas previstas. Entrega un ZIP nuevo con otro
nombre y no sobrescribas la v3.
```

## Decisiones de diseño y lecciones aprendidas
- **Aclaraciones del usuario (01/10):**
  - El rojo tiene **1 mm de espesor vertical**.
  - El rojo es una franja horizontal de **capa completa**, como un corte de color (dibujo de ejemplo en
    `DOCUMENTACION/`).
  - El azul y el verde son zonas locales.
- **Error de la v2:** usar solo `layer_config_ranges.xml` hace que el rojo **no se vea** en la vista de preparación de
  Bambu, solo al laminar. El usuario lo vio crema.
- **Solución de la v3:**
  1. Las franjas también se **pintan** en la superficie, en la zona [a+0,1; b+0,1).
  2. Se mantienen los rangos de altura con el extrusor 2 (object id = índice 1-based).
  3. `top/bottom_color_penetration_layers = 1`. Con 5/3, el rojo se extendía hasta 1 mm por debajo de cada franja.
- **Margen de seguridad `EPS = 0,02 mm` (paint3.py):** sin él, una hoja roja quedó a 1e-5 mm del plano de corte en
  c1_r10 y dejó rojo en la capa 93.
- **Codificación de `paint_color`, verificada laminando cubos:**
  - División de 1 lado (especial s): hijos = [(m,r2,r0),(r0,r1,m)], con r = rot(s) y m = mid(r1,r2).
  - División de 2 lados: [(r1,r2,mb),(ma,r1,mb),(r0,ma,mb)].
  - División de 3 lados: [(v0,m01,m20),(m01,v1,m12),(m12,v2,m20),(m01,m12,m20)].
- **Orientación respecto a la panorámica:** r10 a la izquierda y c3 arriba.
- **Referencia vertical común:** todas las bases están en Z ≈ −24,3898 mm. Se aplica +24,39 mm a todas las piezas.
- **Entrega:** si la carpeta extraída está abierta en otro programa y no se puede renombrar, se actualiza en el sitio.

## Cómo verificar que quedó bien
- `VALIDACION/INFORME_VALIDACION.md` muestra:
  - 30 piezas únicas;
  - STL idénticos por SHA-256;
  - desviación de vértices de 0,0 mm y matrices sin escala.
- Al laminar con 0,2 mm, las capas 88–92, 101–105 y 120–124 salen completas en rojo y no hay rojo en otras capas.
- Al abrir un `piece_cX_rY.3mf`, las franjas rojas se ven ya en la vista de preparación.
