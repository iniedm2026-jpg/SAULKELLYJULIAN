# Juegos de Meta Quest copiados para PC (Tour 360 y Virtual Gallery)

## Qué es
El 25/11/2026 se respaldaron todos los juegos instalados desde «orígenes desconocidos» en el Meta Quest 3 del FabLab.
Luego se prepararon versiones que se juegan **en la PC, sin visor**, con ratón y teclado. Los juegos de Unity se
recompilaron para Windows desde sus proyectos, con un **modo escritorio** propio: un «rayo de mando» invisible sigue
al puntero del ratón, así que botones, flechas, mapa y teletransporte responden igual que con los mandos del Quest.

| Juego del visor | Versión | Tipo | En la PC |
|---|---|---|---|
| Tour 360 (`com.Tour360.VR2`) | 9.2.1 | Unity (OpenXR) | **Sí**, con ratón y teclado; también hay una versión VR con Quest Link. **Incluida aquí.** |
| Virtual Gallery (`com.VirtualGallery.VR1`) | 9.2.1 | Unity (OpenXR) | Sí, con ratón y teclado. **No incluida**, por tamaño (ver abajo). |
| Pasamanos 4.0.1 y 5.4.0 (`local.pasamanos.simulador`, `.v54`) | — | Web (HTML con three.js) | Sí, en el navegador con un servidor local. No incluidos: son versiones anteriores del proyecto `02_Simulador_Pasamanos_Pedro_Miguel`. |
| Madden compuertas (`com.pancanal.madden.compuertas`) | 1.0.0 | Unity IL2CPP | **No:** su proyecto fuente no está en este PC. Solo se respaldó el APK. |
| SideQuest (`quest.side.vr`) | — | Utilidad | No aplica. |

**Tour 360** recorre en 360° el Estacionamiento Corozal y el Túnel Miraflores Este, y tiene cuartos 3D en los que se
puede caminar.

## Autores y fechas
- **Tour 360 y Virtual Gallery:** proyectos Unity que ya estaban en `D:\MetaQuest3\MetaQuest_Test` (Tour 360 y
  Galeria-Museo). La presentación final de la práctica presenta el Tour 360 del túnel de Miraflores como trabajo en
  conjunto de los practicantes. No se puede confirmar quién hizo cada proyecto.
- **Respaldo del visor y versiones para PC:** 25/11/2026, con Claude Code (sesión `C--Users-FABLAB` `1a754e2c…`), a
  pedido del usuario de este PC.

## Versión incluida
- **Compilaciones para Windows del 25/11/2026** (Unity 6000.3.7f1, IL2CPP).
- **Ruta original de lo entregado:** `D:\Respaldo_Quest3_2026-11-25\PARA_PC\`.
- **Copias de compilación:** `D:\ClaudeTemp\Quest_PC_build\`. Son copias de los proyectos Unity con el modo escritorio
  agregado; los originales no se tocaron.

## Estructura de la carpeta
```
ENTREGABLE\PARA_PC\
  Jugar Tour 360 (PC con mouse y teclado).bat
  Jugar Tour 360 (VR con Quest Link).bat
  Tour 360 - PC (mouse y teclado)\      Tour 360.exe + Tour 360_Data\ (734 MB)
  Tour 360 - VR con Quest Link\         Tour 360.exe + Tour 360_Data\ (734 MB)
FUENTE\
  Assets\ModoEscritorio\ModoEscritorio.cs          modo escritorio, igual para Tour 360 y Galeria-Museo
  Assets\ModoEscritorio\Editor\CompilarParaPC.cs   compilación por línea de comandos (-modo escritorio|vr)
  herramientas\servidor_local.ps1                  servidor HTTP local para los simuladores web del visor
  herramientas\reinstalar_en_quest.ps1, Reinstalar juegos en el Quest.bat   reinstalan los APK y sus datos en un Quest
DOCUMENTACION\
  LEEME.txt                    instrucciones originales del respaldo (lista de paquetes y controles)
  logs_compilacion_unity\      registros de las compilaciones de Unity
```

## Cómo abrir o usar
- **Tour 360 en la PC:** doble clic en `ENTREGABLE\PARA_PC\Jugar Tour 360 (PC con mouse y teclado).bat`. No necesita
  visor ni internet.
- **Controles:**
  - arrastrar con el ratón (botón izquierdo o derecho): mirar alrededor;
  - clic: botones, flechas de navegación, mapa y puntos del piso (teletransporte);
  - rueda: acercar o alejar la vista;
  - W A S D o las flechas arriba y abajo: caminar en los cuartos 3D;
  - Q y E o las flechas izquierda y derecha: girar;
  - R: centrar la vista; F1: ayuda;
  - Alt+Enter: ventana o pantalla completa; Alt+F4: salir.
- **Tour 360 en VR desde la PC (opcional):** necesita Meta Horizon Link en la PC y el Quest conectado por cable o por
  Air Link, con Quest Link activo. Luego, doble clic en `Jugar Tour 360 (VR con Quest Link).bat`.

## Manual
No hay manual formal. Las instrucciones están en `DOCUMENTACION\LEEME.txt` y en esta página. El juego muestra la ayuda
de controles con F1.

## Tecnologías y librerías
- **Juegos:** Unity 6000.3.7f1 con IL2CPP para Windows x64 (D3D12), XR Interaction Toolkit 3.3.1 y OpenXR (versión
  VR).
- **Modo escritorio:** C# con el Input System de Unity.
- **Respaldo y reinstalación:** adb (el de SideQuest o un adb portátil) y scripts de PowerShell.

## Archivos no incluidos
| Original | Motivo |
|---|---|
| `D:\Respaldo_Quest3_2026-11-25\PARA_PC\Virtual Gallery - PC (mouse y teclado)\` (1,8 GB, con `sharedassets1.assets` de 1,04 GB) + `Jugar Virtual Gallery (PC con mouse y teclado).bat` | **Presupuesto:** supera por sí sola el límite orientativo de 1,5 GB por proyecto. Se priorizó el Tour 360, que el usuario pidió expresamente («en especial los que son de 360»). Su código del modo escritorio es el mismo que está en `FUENTE`. |
| `D:\Respaldo_Quest3_2026-11-25\PARA_PC\Tour 360 - PC (mouse y teclado).zip` (399 MB) | Es la misma compilación comprimida (se comprobó que tiene los mismos 41 archivos con los mismos tamaños); la carpeta está incluida. |
| `D:\Respaldo_Quest3_2026-11-25\APK\` (unos 2,2 GB: Tour360 559 MB, VirtualGallery 1,28 GB, Madden 166 MB, Pasamanos 20 y 128 MB, SideQuest 25 MB) | Instaladores originales copiados del visor (verificados por MD5). No son versiones para PC y son pesados. |
| `D:\Respaldo_Quest3_2026-11-25\DATOS_APP\` (unos 31 MB) | Datos de cada app en el visor (`/sdcard/Android/data`). Solo sirven para reinstalar en un Quest junto con los APK. |
| `D:\Respaldo_Quest3_2026-11-25\PARA_PC\Pasamanos_Simulador_v4.0.1` y `v5.4.0` (+ sus `.bat`) | Versiones anteriores del simulador del pasamanos (la última es la 5.8.4, en el proyecto 02). |
| `D:\Respaldo_Quest3_2026-11-25\herramientas\adb\` | adb portátil de Google, una herramienta externa. |
| `D:\ClaudeTemp\Quest_PC_build\` (unos 51 GB) | Copias completas de los proyectos Unity con su Library y sus cachés, más `debug_*` (información de depuración IL2CPP y Burst). Pasan de 2 GB y se pueden regenerar. |
| `D:\MetaQuest3\MetaQuest_Test\Tour 360` y `Galeria-Museo` | Proyectos Unity originales: muy grandes y fuera del alcance de esta copia. |
| Madden compuertas en PC | No existe: no hay proyecto fuente en este PC ni en Unity Hub. |

## Archivos solo en la copia local (>100 MB)
- `ENTREGABLE\PARA_PC\Tour 360 - PC (mouse y teclado)\Tour 360_Data\sharedassets1.assets.resS` (276 MB) y
  `sharedassets2.assets.resS` (296 MB)
- `ENTREGABLE\PARA_PC\Tour 360 - VR con Quest Link\Tour 360_Data\sharedassets1.assets.resS` y
  `sharedassets2.assets.resS` (276 y 296 MB)

Sin estos archivos el juego no funciona: en GitHub las compilaciones quedarán incompletas y solo funcionan desde la
copia local.

## Estado y pendientes
- **Tour 360 (PC) probado** con una prueba automática que hace los mismos clics que un usuario. Funcionan el menú, el
  selector de tour, las flechas que cambian la foto 360, el mapa, la entrada al cuarto 3D, caminar y el botón
  Regresar.
- **Virtual Gallery (PC) probada** de la misma forma. Funcionan el inicio, el teletransporte, caminar, los cuadros y
  los botones de vista y de video.
- **Tour 360 VR con Quest Link:** compiló bien, pero **no se probó** porque había que activar Quest Link en el visor.
- **Virtual Gallery VR para PC:** no se compiló.
- **Madden compuertas:** solo queda el APK. Si aparece su proyecto Unity, se puede preparar igual.
