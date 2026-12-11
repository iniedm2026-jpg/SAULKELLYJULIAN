# Replicar o continuar las versiones para PC de los juegos de Meta Quest con Claude Code

## Contexto mínimo
Tour 360 y Virtual Gallery son apps de Unity para Meta Quest, hechas con XR Interaction Toolkit 3.3.1 y OpenXR. Para
jugarlas en la PC sin visor se agregó a una **copia** de cada proyecto `Assets\ModoEscritorio\` con dos piezas:
- `ModoEscritorio.cs`: solo se compila con el símbolo `MODO_ESCRITORIO`. Mueve un `XRRayInteractor` que sigue al ratón
  y lee el teclado.
- `Editor\CompilarParaPC.cs`: compila por línea de comandos en modo escritorio (sin XR) o en modo VR (OpenXR, para
  Quest Link).

Los simuladores web del visor (los Pasamanos antiguos) no necesitan compilación: se abren con
`herramientas\servidor_local.ps1`. Con doble clic en `index.html` fallan, porque `file://` bloquea los scripts de
módulo.

## Requisitos del equipo
- **Unity 6000.3.7f1** con el módulo Windows (IL2CPP). Está instalado en `C:\Program Files\Unity\Hub\Editor\6000.3.7f1`.
- **Proyectos originales:** `D:\MetaQuest3\MetaQuest_Test\Tour 360` y `...\Galeria-Museo`. **No los modifiques:**
  trabaja sobre una copia, como `D:\ClaudeTemp\Quest_PC_build\<proyecto>`, que ya tiene el modo escritorio.
- **adb**, solo para respaldar o reinstalar en el visor: el de SideQuest está en
  `C:\Users\FABLAB\AppData\Local\Programs\SideQuest\resources\app.asar.unpacked\build\platform-tools\adb.exe`.
- **Disco C: casi lleno (de 0 a 2 GB libres):**
  - compila **un proyecto a la vez** y pon `TEMP` y `TMP` en D:. Dos compilaciones IL2CPP en paralelo hicieron crecer
    `C:\pagefile.sys` hasta 10,7 GB, llenaron C: y fallaron (C1002 out of heap, il2cpp 0xC0000005);
  - la caché de Unity está en `%LOCALAPPDATA%\Unity\cache` (unos 5,6 GB).

## Pasos para reconstruir, ejecutar y probar
1. Copia el proyecto original a D: (sin modificar el original) y pon dentro `FUENTE\Assets\ModoEscritorio\`, con sus
   `.meta`:
   ```powershell
   robocopy "D:\MetaQuest3\MetaQuest_Test\Tour 360" "D:\ClaudeTemp\Quest_PC_build\Tour 360" /E
   robocopy "<esta carpeta>\FUENTE\Assets" "D:\ClaudeTemp\Quest_PC_build\Tour 360\Assets" /E
   ```
   Si la copia ya existe en `D:\ClaudeTemp\Quest_PC_build`, úsala.
2. Compila, de uno en uno:
   ```powershell
   $env:TEMP = 'D:\ClaudeTemp\tmp'; $env:TMP = $env:TEMP
   & "C:\Program Files\Unity\Hub\Editor\6000.3.7f1\Editor\Unity.exe" -batchmode -projectPath "D:\ClaudeTemp\Quest_PC_build\Tour 360" `
     -buildTarget Win64 -executeMethod CompilarParaPC.Compilar -modo escritorio `
     -salida "D:\Respaldo_Quest3_2026-11-25\PARA_PC\Tour 360 - PC (mouse y teclado)\Tour 360.exe" -logFile D:\ClaudeTemp\Quest_PC_build\logs\tour360_escritorio.log
   ```
   - Usa `-modo vr` para la versión con Quest Link.
   - Para Virtual Gallery, cambia el proyecto a `Galeria-Museo` y la salida a `...\Virtual Gallery.exe`.
   - El registro termina con la línea `[CompilarParaPC] modo=… resultado=Succeeded`. La compilación tarda unos
     4 minutos.
   - Las carpetas `*_BurstDebugInformation_DoNotShip` y `*_BackUpThisFolder_ButDontShipItWithYourGame` no se
     distribuyen.
3. Prueba automática sin intervención (modo escritorio):
   ```powershell
   & ".\Tour 360.exe" -autoprueba D:\ClaudeTemp\prueba_t360 -pasos "esperar:3;captura:inicio;boton:<MetodoOnClick>;esperar:2;captura:menu;flecha:0;piso;caminar:2;girar:90;captura:fin;salir"
   ```
   - **Pasos disponibles:** `esperar:s`, `captura:nombre`, `boton:<nombre del método OnClick>`, `desplegable:n`,
     `saltar:<escena>`, `flecha:n`, `piso`, `caminar:s`, `girar:grados`, `mirar:grados` y `salir`.
   - **Resultado:** capturas numeradas en la carpeta indicada; el registro del juego muestra cada `PASO`.
4. Reinstalar los APK en un Quest: necesita la carpeta `APK\` y `DATOS_APP\` del respaldo original (no copiadas).
   Ejecuta `D:\Respaldo_Quest3_2026-11-25\Reinstalar juegos en el Quest.bat`.

## Prompt sugerido
```
Quiero jugar en la PC (sin visor) un juego Unity de Meta Quest hecho con XR Interaction Toolkit. Lee README.md y
REPLICAR_CON_CLAUDE.md de <ruta de esta carpeta>. Trabaja SOLO sobre una copia del proyecto en D: (no toques el
original), agrega FUENTE\Assets\ModoEscritorio y compila con «Unity.exe -batchmode ... -executeMethod
CompilarParaPC.Compilar -modo escritorio -salida <exe>». Compila un proyecto a la vez, con TEMP y TMP en D: (C: está
casi lleno). Prueba el resultado con -autoprueba y revisa las capturas antes de darlo por bueno. Respóndeme en español.
Juego o cambio: <describir aquí>.
```

## Decisiones de diseño
- **Un solo código para todas las apps:** un rayo invisible que sigue al ratón reutiliza todas las interacciones XR
  existentes (botones UI, interactuables, teletransporte), sin tocar las escenas del juego.
- **Activación del modo escritorio:** el símbolo `MODO_ESCRITORIO` lo agrega `CompilarParaPC` solo en ese modo. Así la
  app VR y la del Quest no cambian. En modo escritorio se desactiva `InitManagerOnStart` de XR para Standalone, y el
  valor original se restaura al terminar.
- **Entrada manual:** `XRInputButtonReader` se controla poniendo `manualPerformed` y
  `manualFramePerformed`/`manualFrameCompleted` directamente. Llamar a `QueueManualState` en cada cuadro nunca se
  aplica.
- **Rayos y transparencias:** el rayo del ratón sale del ojo, así que las imágenes de fundido transparentes lo
  bloquean (los rayos de las manos en VR no). Se desactiva `raycastTarget` en los gráficos invisibles que no son
  Selectable.
- **Movimiento:** WASD mueve con el `ContinuousMoveProvider` del juego; Q y E giran; la rueda cambia el FOV entre 25°
  y 80°.

## Lecciones aprendidas y errores a evitar
- Nunca compiles dos proyectos IL2CPP a la vez en este PC. Llenan C: y fallan.
- Madden compuertas está compilado con IL2CPP (código ARM nativo). Sin su proyecto Unity no se puede portar.
- La versión VR con Quest Link no se pudo probar sin activar Link en el visor. Pruébala antes de darla por buena.
- Los APK respaldados se verificaron por MD5 contra los del visor. Conserva ese control si vuelves a respaldar.

## Cómo verificar que quedó bien
1. **Compilación:** el registro de Unity termina con `resultado=Succeeded` y `errores=0`.
2. **Prueba automática:** `-autoprueba` recorre menú → tour → flechas → mapa → cuarto 3D → caminar → regresar, y las
   capturas muestran cada pantalla.
3. **Lanzadores:** abren el juego con doble clic y F1 muestra la ayuda de controles.
