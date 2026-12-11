# Replicar o continuar con Claude Code: Carcasa Pocket NC (WT32-ETH01 + CH341A)

## Contexto mínimo
Caja y tapa para el WT32-ETH01, que hace de router WiFi de la Pocket NC, y el CH341A, que lo alimenta por USB. Se
modificó por CSG (manifold3d) la carcasa original del WT32 (`DATOS/Case (1).stl` y `DATOS/Top Cover.stl`). No se
remodeló desde cero.

## Requisitos del equipo (PC del FabLab)
- Python 3.12 con `py`, numpy, **manifold3d** y matplotlib. Están en el Python global de este PC. pip suele fallar por
  el proxy corporativo.
- Validación: `"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe" --info <stl>`.
- Disco C: casi lleno: trabaja en `D:\ClaudeTemp\carcasa`.

## Scripts (`FUENTE/scripts_recuperados_de_la_sesion/`)
La carpeta temporal se borró. Los scripts se **reconstruyeron desde la transcripción**: heredocs y parches `sed` en
orden. El encabezado de `build5.py` se recompuso como en la sesión: las líneas de `build4.py` hasta
`# ---------------- COVER`. **Leen y escriben rutas absolutas** en `D:/carcasa pocket NC/`: cámbialas a tu carpeta de
trabajo antes de ejecutar.

| Script | Versión |
|---|---|
| `build.py` | v1: ranura en U para el USB y lengüeta en la tapa |
| `build2.py` | v2: ventana cerrada como la del RJ45, 2 pines desde la base y texto «POCKET NC» en la tapa |
| `build3.py` | v3: CH341A de punta a punta, tope solo al final, sin texto. El USB quedaba casi a ras |
| `build4.py` | v4: el USB sobresale 12 mm, a presión. Caja y tapa en un solo STL |
| **`build5.py`** | **Final:** la caja de la v4, 8 mm más alta y con 2 pines a presión para el RJ45 del WT32. Escribe `Caja Pocket NC WT32+CH341A.stl` |
| `stlio.py` | Lectura y escritura de STL y conversión a manifold |
| `check.py`, `asm.py`, `view.py`, `view2.py` | Cortes, montaje y vistas de verificación |

La tapa final se separó del STL combinado de `build4.py` con este paso de la sesión:
```
py -c "import stlio, manifold3d as m3; A=stlio.to_manifold(stlio.load('Carcasa Pocket NC WT32+CH341A.stl')); parts=sorted(A.decompose(), key=lambda p:p.bounding_box()[0]); stlio.save('Tapa Pocket NC WT32+CH341A.stl', stlio.from_manifold(parts[1].translate((-72,0,0))))"
```

## Prompt sugerido
```
Trabaja en D:\ClaudeTemp\carcasa (C: está lleno). Lee README.md y REPLICAR_CON_CLAUDE.md de
"<ruta>\07_Carcasa_Pocket_NC_WT32_CH341A". La caja final se genera con FUENTE\scripts_recuperados_de_la_sesion\build5.py
(py + numpy + manifold3d, sin pip) a partir de DATOS\Case (1).stl y Top Cover.stl; cambia antes las rutas absolutas
'D:/carcasa pocket NC/...' por mi carpeta de trabajo. Quiero <cambio: p. ej. añadir un tope en ... (ver
DOCUMENTACION\haz que tenga un tope.png) / pines del USB a 12,2 mm>. Modela las dos placas dentro y comprueba que no
haya choques entre placas, caja y tapa. Verifica con PrusaSlicer --info y dame la ruta exacta del STL nuevo.
```

## Decisiones de diseño y lecciones aprendidas
- **Ensanchar sin deformar:** se corta por un plano, se desplaza una mitad y se inserta una losa extruida de la sección.
  Así no se estiran los vértices, porque estirarlos puede invertir triángulos finos. La altura se subió igual, cortando
  en z = 15.
- **Ajuste a presión con pines sueltos desde la base**, con un chaflán de entrada de 0,5 mm: 12,1 mm para el USB-A y
  15,9 mm para el RJ45. Al ser pines altos y sueltos, flexan y absorben pequeñas diferencias de medida.
- **El CH341A con su USB mide lo mismo que el WT32 con su RJ45**, unos 61 mm. El usuario lo corrigió en la v3. Por
  eso va de punta a punta, con el tope solo al final.
- **El USB tiene que sobresalir unos 12 mm** para enchufarlo a un cargador. En la v3 quedaba a 0,7 mm y no servía.
- **Altura:** el Dupont hembra con la curva del cable llega a unos 27 mm. Con 22,5 mm por dentro no cabía, así que se
  subió a 30,5 mm sin cambiar la zona de enganche de la tapa.
- **Mapeo de la tapa a coordenadas de la caja:** x_caja = XM − x_tapa, y_caja = y_tapa − 75,
  z_caja = 45,75 + DH − z_tapa, con XM = 137 (con el ensanche).
- **Comprobación en cada versión:** se modelan las placas (PCB, USB, conector de 2 × 8, jumpers, cristal y Dupont)
  dentro de la caja y la tapa montadas, y se mide el volumen de intersección.

## Cómo verificar que quedó bien
- `prusa-slicer-console --info "Caja Pocket NC WT32+CH341A.stl"` devuelve 62 × 63 × 30,5 mm, `manifold = yes` y 1 parte.
- La tapa da 62 × 63 × 4,5 mm, `manifold = yes`.
- La salida de `build5.py` muestra 0 de interferencia de las placas y el Dupont con la caja y la tapa. Solo queda la
  interferencia buscada de los pines a presión.
