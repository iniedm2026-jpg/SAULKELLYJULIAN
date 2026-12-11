# Cómo replicar o continuar estos proyectos con Claude Code

Este repositorio reúne la última versión de todo lo trabajado con Claude Code durante la práctica de la División de
Ingeniería (INI) de la ACP en 2026. Cada proyecto tiene su propio `REPLICAR_CON_CLAUDE.md` con los pasos exactos.
Esta guía da el contexto común a todos.

## 1. Cómo empezar una sesión nueva

1. Abra una terminal en la carpeta del proyecto, por ejemplo
   `PROYECTOS_PRACTICA_INI_2026\03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL\01_Miraflores_Locks_VR`, y ejecute `claude`.
2. Primer mensaje: pídale que lea `README.md` y `REPLICAR_CON_CLAUDE.md` del proyecto antes de tocar nada.
   Ese archivo trae un **prompt sugerido** listo para pegar.
3. Pida siempre una **copia de respaldo** antes de modificar. Trabaje sobre una copia, no sobre el original entregado.
4. Pida que **verifique** antes de entregar (pruebas, capturas, abrir el archivo) y que distinga lo probado de lo no probado.

Plantilla de primer mensaje:

```text
Lee README.md y REPLICAR_CON_CLAUDE.md de esta carpeta. Es un proyecto ya entregado de la práctica INI 2026 de la ACP.
Haz una copia de respaldo antes de cambiar nada y trabaja en D:\ClaudeTemp\<proyecto>. Responde en español.
Lo que necesito ahora es: <describa el cambio>.
Al terminar dime exactamente qué cambiaste, dónde quedó el archivo y qué probaste.
```

## 2. El equipo donde se hizo (y sus limitaciones)

| Tema | Detalle |
|---|---|
| Sistema | Windows 10 Pro 64 bits, 64 GB de RAM, 2 monitores (principal 1920 × 1200, escala 110 %) |
| Disco C: | Casi lleno (pocos GB libres). **Todo lo pesado y temporal va en `D:\ClaudeTemp\<proyecto>`** |
| Python | 3.12.10 con el lanzador `py` (en Bash, `python` es el alias de la Tienda: no usarlo). Ejecutar scripts que leen datos externos con `py -I` |
| pip | **Bloqueado**: el proxy corporativo rompe la verificación SSL. No desactivar la verificación; trabajar con lo instalado (numpy, pandas, opencv, PyMuPDF, Pillow, openpyxl, python-pptx, matplotlib, plotly…) |
| Node.js | v26; las pruebas de navegador usan un cliente propio del protocolo DevTools (`cdp.mjs`) con Edge sin ventana |
| Navegador | Microsoft Edge (pruebas sin ventana; WebGL con `--use-angle=swiftshader --enable-unsafe-swiftshader`). Firefox real para Canva |
| 3D | Blender 5.0 por script: `blender.exe -b --factory-startup --python script.py -- args`. Validación de STL con `prusa-slicer-console.exe --info`. Laminado de prueba con la CLI de Bambu Studio |
| Video | ffmpeg incluido en `imageio_ffmpeg` (paquete de Python ya instalado) |
| Office | PowerPoint y Word por COM desde PowerShell (exportar PDF), python-pptx para generar decks |
| Android / Quest | SDK, JDK y build-tools que trae Unity (`C:\Program Files\Unity\Hub\Editor\<versión>\Editor\Data\PlaybackEngines\AndroidPlayer`); `adb` de SideQuest |
| CAD | AutoCAD 2027 (COM); Inventor no está instalado: los `.idw`/`.iam` se leen con FreeCAD portable + InventorLoader o con lectores propios |
| Power Platform | Servidores MCP `power-automate` (leer/editar flujos) y `pac-cli`. Las pantallas de Power Apps se entregan como YAML para pegar en Studio |

## 3. Reglas de trabajo que pidió el usuario (respételas)

- Responder **en español**, con tildes correctas. Ser preciso y no cambiar nada que no sea necesario.
- **Respaldo antes de modificar** y nunca borrar ni desinstalar algo existente sin preguntar.
- Flujos de Power Automate: **confirmar con el usuario antes** de publicar (`pa_update_flow`) o de activar o apagar uno (`pa_set_flow_state`).
  Nunca tocar el flujo `Get_Teams_TimeCards_INI-PY`.
- Correos de prueba: solo a la dirección de pruebas que indique el usuario.
- Nunca elegir cuentas ni escribir contraseñas; si un sitio pide iniciar sesión, pedírselo al usuario.
  No intentar saltar verificaciones como «Verify you are human».
- Documentos que salen a la universidad: sin GUID, URL internas, correos ni nombres del personal operativo.
- Al terminar: aviso corto con la **ruta exacta** del entregable; no llenar de documentos extra salvo que se pidan.
- No afirmar haber probado algo que no se ejecutó. Separar las pruebas automáticas, las emuladas y las físicas.

## 4. Organización del repositorio

```text
SAULKELLYJULIAN/
├── README.md                     índice de todos los proyectos
├── REPLICAR_CON_CLAUDE.md        esta guía
├── SUBIR_A_GITHUB.bat            sube o actualiza el repositorio (ver abajo)
├── _HERRAMIENTAS_REPO/           revisión de archivos grandes y secretos, y script de subida
└── PROYECTOS_PRACTICA_INI_2026/
    ├── 01_POWER_PLATFORM_Y_FLUJOS/
    ├── 02_APLICACIONES_DE_ESCRITORIO_Y_WEB/
    ├── 03_SIMULADORES_3D_Y_REALIDAD_VIRTUAL/
    ├── 04_MANUALES_DE_IMPRESORAS_3D/
    ├── 05_MODELOS_3D_PARA_IMPRESION/
    ├── 06_DASHBOARDS_POWER_BI/
    ├── 07_REDES_Y_HARDWARE/
    └── 08_DOCUMENTACION_PRESENTACIONES_Y_VIDEOS/
        └── NN_Proyecto/
            ├── README.md                qué es, versión, cómo usarlo, qué no se incluyó
            ├── REPLICAR_CON_CLAUDE.md   cómo reconstruirlo o continuarlo con Claude
            ├── MANUAL/                  manual de usuario (si tiene)
            ├── ENTREGABLE/              versión final lista para usar
            ├── FUENTE/                  código, scripts y generadores
            ├── DOCUMENTACION/           cambios, pruebas, notas técnicas
            └── DATOS/                   datos de entrada necesarios
```

## 5. Qué NO está en GitHub (y dónde está)

- **Archivos de más de 100 MB**: GitHub no los acepta. Están en la copia local completa `D:\SAULKELLYJULIAN` del PC
  de la práctica y quedan listados en el `.gitignore` y en el README de cada proyecto.
- **Secretos**: llaves de firma (por ejemplo, la del APK de Miraflores VR), contraseñas, tokens y configuraciones
  privadas (por ejemplo, la credencial del puente de Internet de la app Modix). Siguen solo en su ruta original del PC.
  Sin la llave de firma no se puede **actualizar** una app ya instalada en el visor: guárdela aparte en un lugar seguro.
- Transcripciones de Claude (`*.jsonl`), entornos virtuales, `node_modules` y temporales.

## 6. Actualizar el repositorio

1. Copie la nueva versión del proyecto en su carpeta (reemplazando la anterior) y actualice su README.
2. Ejecute `SUBIR_A_GITHUB.bat` en la raíz. El script:
   - revisa archivos grandes y posibles secretos y actualiza `.gitignore` (`_HERRAMIENTAS_REPO\revisar_repo.py --aplicar`);
   - confirma y sube proyecto por proyecto, en lotes pequeños, porque GitHub rechaza envíos de más de 2 GB;
   - la primera vez, Git abre una ventana para iniciar sesión en GitHub: entre con la cuenta dueña del repositorio.
3. Si una subida falla por la red, vuelva a ejecutarlo: continúa donde quedó.
