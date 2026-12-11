# Remolcador CERRO PANDO: modelo 3D realista del Canal de Panamá

## Qué es
Réplica digital exterior del remolcador **CERRO PANDO**, un tractor azimutal de la Autoridad del Canal de Panamá
construido por Astilleros Armon en 2013 (casco C-723). Se reconstruyó desde cero en Blender con un generador
paramétrico en Python (bpy).

**Fuentes del modelo:**
- la ficha oficial ACP (2026 y anterior);
- el plano lateral oficial, calibrado sobre el modelo;
- fotografías: cuatro del paquete, dos del usuario y ocho de las pruebas de mar de Armon;
- la cámara de la foto oficial, calibrada con 13 puntos.

**Medidas oficiales que cumple:**

| Dato | Valor |
|---|---|
| Eslora sobre defensas | 28,90 m |
| Manga | 13,50 m |
| Calado máximo | 6,18 m |
| Puntal | 5,17 m |
| Hélices | Ø 2800 mm |
| Cabestrante | Ø 450 mm |

**Entregables:**
- `.blend` maestro editable y versión optimizada;
- GLB y FBX, con niveles de detalle (LOD) y colisión, para simuladores, web o Unity;
- STL para impresión en resina (Formlabs Form 3 o Form 4) a escala 1:200, simplificado y robusto: barandillas como
  paneles macizos de 0,6 mm y ningún saliente de menos de 0,6 mm. Hay dos versiones: con el nombre «Pamela Aguilar»
  en relieve y sin él;
- OBJ y STL completos a escala real 1:1 en milímetros (carpeta «Final Jocedeno»).

Encaja también en «modelos 3D para impresión», pero por indicación se deja aquí como proyecto 3D.

## Autores y fechas
- **Fechas:**
  - 25/11/2026: primer modelo, el «Isla Barro Colorado», a partir de un modelo de Sketchfab;
  - 25 y 26/11/2026: cambio al CERRO PANDO desde cero, con el paquete de referencias `CERRO_PANDO_Paquete_Claude_Blender`;
  - 26/11/2026: STL de impresión, versión a escala real, corrección de hélices y escapes.
- **Sesión:** Claude Code `D--remolcador` (`60ce0cae…`).
- **Autor:** no consta cuál practicante lo pidió. El remolcador no aparece en la presentación final de la práctica.

## Versión incluida
Es la versión final del 26/11/2026 y tiene dos partes:
- `CERRO_PANDO_3D`, actualizado el 26/11: hélices tipo Ka de Ø 2800 mm exactos y escapes corregidos con la ficha ACP
  2026.
- `Final Jocedeno`, exportado ese mismo día con `exportar_escala_real.py`.

Ruta original: `D:\remolcador\CERRO_PANDO_3D\` y `D:\remolcador\Final Jocedeno\`.

## Estructura de la carpeta
```
ENTREGABLE\
  CERRO_PANDO_3D\   paquete completo, tal como se entregó. Se mantiene junto porque sus .bat usan rutas relativas.
    Blender\        Cerro_Pando_Master.blend (editable, texturas empaquetadas), Cerro_Pando_Optimizado.blend (LOD y colisión),
                    Cerro_Pando_Master.stl (modelo completo, en cm)
    Export\         Cerro_Pando.glb / .fbx, LOD0-2, Colision.glb
      Impresion_3D\ STL 1:200 simplificados (barco completo y cortado en la flotación) + informes de verificación;
                    Sin_nombre\ (misma versión sin «Pamela Aguilar», en STL y OBJ)
    Scripts\        generador paramétrico (generar_cerro_pando.py + paquete cp\), renders, láminas comparativas,
                    exportar_escala_real.py y los 3 pasos del STL de impresión (stl_1/2/3)
    Texturas\, Renders\ (vistas y comparaciones con plano y fotos), Referencias\ (ficha ACP, planos, fotos, prompt
                    maestro, control de calidad), Documentacion\ (README, INFORME_FIDELIDAD, validación, registros)
    GENERAR_MODELO_WINDOWS.bat, GENERAR_STL_IMPRESION.bat
  Final Jocedeno\   Cerro_Pando_escala_real_mm.stl / .obj / .mtl + 5 texturas CP_*.jpg + LEEME.txt (escala 1:1 en mm)
```

## Cómo abrir o usar
- **Ver y editar:** abre `ENTREGABLE\CERRO_PANDO_3D\Blender\Cerro_Pando_Master.blend` con Blender 4.2 LTS o posterior
  (se generó con la 5.0.1). Para mover el barco entero, mueve el Empty `CERRO_PANDO_ROOT`.
- **Web, Unity o visores:** `Export\Cerro_Pando.glb` (o los LOD) en metros, con +X hacia proa.
- **Impresión 3D en resina:** `Export\Impresion_3D\Cerro_Pando_1-200_simplificado_*.stl`. Para la versión sin
  nombre, usa la carpeta `Sin_nombre\`.
- **CAD o render a escala real:** `Final Jocedeno\Cerro_Pando_escala_real_mm.obj`. El `.mtl` y los `CP_*.jpg` deben ir
  junto al `.obj`. También está el `.stl`, en mm. Al importarlo en Blender, usa `Scale = 0.001`.

## Manual
- `ENTREGABLE\CERRO_PANDO_3D\Documentacion\README.md`: uso, colecciones, piezas móviles, cómo regenerar y cómo
  imprimir.
- `ENTREGABLE\CERRO_PANDO_3D\Documentacion\INFORME_FIDELIDAD.md`: fuentes, criterios, estimaciones y verificaciones.
- `ENTREGABLE\Final Jocedeno\LEEME.txt`: unidades, ejes y tabla de medidas comprobadas.

## Tecnologías y librerías
- **Modelado:** Blender 5.0.1, en modo sin interfaz, con bpy y bmesh (compatible desde la 4.2 LTS).
- **Láminas comparativas:** Python 3 con NumPy y Pillow; la calibración de cámara usa Levenberg-Marquardt en NumPy.
- **STL de impresión:** manifold3d (unión booleana y STL cerrados verificados).
- **Exportadores:** glTF, FBX, OBJ y STL de Blender.

## Archivos no incluidos
| Original | Motivo |
|---|---|
| `D:\remolcador\Remolcador_Canal_Panama\` (unos 46 MB) | **Versión anterior** (25/11): remolcador «Isla Barro Colorado», hecho a partir del modelo de Sketchfab. El usuario pidió cambiarlo por el CERRO PANDO. |
| `D:\remolcador\TUG ART 85-32W.obj`, `.mtl`, `.zip`, `license.txt`, `thumbnail.jpeg` e `images\` | Modelo de terceros de Sketchfab (autor 3dartel, licencia Standard), base solo de la versión anterior. Incluye `images\Remolcadores fotos realistas\`. |
| `D:\remolcador\ASD Tug 3213 Smit Panther Updated with bridge.zip` (653 MB) | Modelo de terceros, no usado en la versión final. |
| `D:\remolcador\CERRO_PANDO_3D.zip` (169 MB) | Copia comprimida del mismo paquete; la carpeta está incluida. |
| `D:\remolcador\CERRO_PANDO_Paquete_Claude_Blender.zip`, `PROMPT_MAESTRO_CLAUDE.txt`, `LEEME_PRIMERO.txt`, `CONTROL_DE_CALIDAD.md`, `01_Referencias\` y `nuevas fotos del remolcador\` | Paquete de instrucciones y referencias; su contenido ya está en `CERRO_PANDO_3D\Referencias\`. No se copiaron `CERRO PANDO.pdf`, que está renombrado como `Ficha_ACP_CERRO_PANDO_2026.pdf`, ni `Designer (20).png`, un boceto hecho con IA que no se usó. |
| `D:\remolcador\Remolcador real.png` y `New folder\` (vacía) | Sueltos o vacíos. |
| `Scripts\__pycache__` | Caché de Python. |

## Archivos solo en la copia local (>100 MB)
Ninguno. El archivo más grande es el STL 1:200 completo, de 15,7 MB.

## Estado y pendientes
- **Terminado y verificado el 26/11/2026:**
  - las medidas oficiales están medidas sobre los archivos exportados;
  - los STL de impresión son cuerpos únicos y cerrados;
  - se comprobó el ZIP, incluida la regeneración desde la copia extraída.
- **Pendiente de confirmar:**
  - la superestructura, los equipos y los detalles salen del plano lateral y de las fotos, porque la ACP no publica
    planos de formas;
  - la manga mide 0,3 mm menos, porque las defensas redondas se aproximan con caras planas.
- **Rótulo de la caseta:** por pedido del usuario, se quitaron los textos pequeños «CANAL DE PANAMÁ» de la caseta.
  En el barco real están sobre el portillo; se podrían reponer en el lugar correcto.
- **Impresión:** no consta en este PC si el STL se llegó a imprimir ni con qué resultado.
