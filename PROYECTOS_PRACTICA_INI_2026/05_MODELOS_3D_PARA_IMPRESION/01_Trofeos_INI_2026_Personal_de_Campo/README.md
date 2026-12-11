# Trofeos «Día del Personal de Campo INI 2026» (4 trofeos)

## Qué es
Maqueta de impresión 3D multicolor con los 4 trofeos del Día del Personal de Campo INI 2026 (Canal de Panamá):
**Baloncesto**, **Juegos recreativos** (saco), **Búsqueda del tesoro** (cofre con llave) y **Just Dance**. La imagen
de referencia es `DATOS/Image 1.jpg`.

El modelo base salió de Bambu MakerLab («Image to 3D v2»). Con Claude se corrigió la malla y la pintura. El archivo que
se imprime es el **3MF corregido**, no los STL paramétricos que se generaron al principio con `FUENTE/trofeos.py`.

## Autores y fechas
- Trabajo de los tres practicantes (Julián Fumarola, Saúl Barría y Kelly Reyes). En la presentación de la práctica
  figura en «Impresiones 3D para la división», dentro de los trabajos en conjunto. No consta quién llevó cada sesión.
- Correcciones con Claude Code: 29/10/2026 (carpeta `D:\modelar stl`).
- La v2 se volvió a guardar desde Bambu Studio el 13/11/2026 a las 07:42. Ese mismo día, otra sesión solo buscó dónde
  estaba la maqueta.

## Versión incluida
- `ENTREGABLE/Trofeos_Corregido_Final_v2.3mf`: versión vigente (v2), original en
  `D:\modelar stl\Trofeos_Corregido_Final_v2.3mf` (11,5 MB, guardado el 13/11/2026 con Bambu Studio 02.08.04.57).
- Existe una copia equivalente en `C:\Users\FABLAB\Downloads\Trofeos_Corregido_Final_v22.3mf` (13/11, 07:43). Su malla
  es idéntica byte a byte (lo comprobé con el hash de la malla) y solo cambia el empaquetado. No se copió.

## Estructura de la carpeta
| Carpeta | Contenido |
|---|---|
| `ENTREGABLE/` | `Trofeos_Corregido_Final_v2.3mf` (proyecto de Bambu Studio listo para laminar) |
| `FUENTE/` | `trofeos.py` (generador paramétrico en Blender de la serie de STL), `render.py` (vistas previas), `logo_estrella.json` (contorno del logo) |
| `DATOS/` | `Image 1.jpg` (imagen de referencia de los 4 trofeos) y el logo de la ACP en PNG |
| `DOCUMENTACION/capturas_de_correcciones/` | Capturas con las que el usuario pidió las correcciones (cofre sin huecos, cabezas unidas al cuerpo, etc.) |

## Cómo abrir o usar
1. Abre `ENTREGABLE/Trofeos_Corregido_Final_v2.3mf` en Bambu Studio y acepta cargar la configuración del proyecto.
2. Impresora: **Bambu Lab H2S, boquilla 0,4 mm, «0.20mm Standard @BBL H2S», PLA Basic**.
3. Los 4 trofeos forman un solo objeto (`quant_1`, 4 cuerpos). El conjunto mide **99,9 × 29,0 × 52,8 mm** a escala 1.
4. Pintura reducida a 3 filamentos: **ranura 1 = azul, ranura 2 = crema, ranura 6 = rojo**. Comprueba el AMS antes de
   imprimir. El proyecto conserva la lista original de 12 colores, pero solo se usan esas 3 ranuras.

## Manual
No tiene manual.

## Tecnologías y librerías
Bambu Studio 02.08.04.57 (y su CLI para validar el laminado), Blender 5.0 por script con el solver booleano MANIFOLD
y Python 3.12 con numpy. El formato de pintura de Bambu (`paint_color`) se escribió directamente en el 3MF.

## Correcciones hechas sobre el modelo de la IA (según la memoria del proyecto)
- Se niveló el modelo, que venía inclinado 0,49° y solo apoyaba una base.
- Se reconstruyeron las bases planas y simétricas, con la trasera azul lisa.
- Placa crema con letras en Verdana Bold y el logo oficial en relieve de 0,4 mm.
- El balón es ahora una esfera exacta con costuras estándar.
- Pintura reducida de 12 a 3 filamentos.
- **v2:**
  - Cofre sin agujeros: se rellenaron 5 huecos y se tapó la ranura entre la tapa y la caja.
  - La pared trasera de la tapa se engrosó 0,3 mm, con un espesor mínimo de 0,55 mm.
  - Las cabezas de los trofeos 2 y 4 se bajaron hasta apoyar en el cuerpo.
  - La llave y el aro con el balón quedaron unidos con postes ocultos.

## Archivos no incluidos
| Ruta original | Motivo |
|---|---|
| `D:\modelar stl\Trofeos_Corregido_Final.3mf` | Versión anterior (v1) |
| `D:\modelar stl\Trofeos_Letras_Corregidas.3mf`, `Trofeos_Logo_Corregido.3mf` (≈ 60 MB c/u) | Pasos intermedios del 29/10 |
| `C:\Users\FABLAB\Downloads\Trofeos_Corregido_Final.3mf` y `.stl` (30/10) | Copias de la v1 |
| `D:\modelar stl\STL\` (4 trofeos en STL por colores + `vista_previa.png`, 16 MB) | Primer enfoque, generado con `FUENTE/trofeos.py`. El usuario imprime el 3MF de MakerLab, no estos STL. Se regeneran con el script |
| Scripts de corrección del 3MF (`prep_malla`, `balon`, `placas_letras`, `ensambla`, `pintura_final`, `escribe_3mf_final`, `arreglos`, `nucleo`, `tapones`, `huecos`, `gcode_pared`) | **Perdidos.** Estaban en la carpeta temporal de la sesión del 29/10, ya borrada, y la transcripción de esa sesión ya no está en el PC. Solo queda la memoria del proyecto |

No hay secretos en este proyecto.

## Archivos solo en la copia local (>100 MB)
Ninguno.

## Estado y pendientes
- Terminado. La presentación de la práctica muestra los trofeos impresos y entregados, pero las sesiones no dicen
  con qué archivo exacto se imprimieron.
- Pendiente conocido, que no se pidió corregir: por detrás, el borde entre el torso y el saco del trofeo 2 sigue
  dentado.
