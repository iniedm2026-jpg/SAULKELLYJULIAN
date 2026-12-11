---
name: opps-pp18-dxf
description: "PP-18 OPP-S (01/12/2026): símbolos oficiales desde AutoCAD (.dxf) en scrSimbolos vía flujo OPPSdxfASvg + Office Script DxfASvg; respaldo 09_Respaldo_01-12-2026"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-12-01T17:18:08.789Z
---

Pedido 2026-12-01: cargar en «Símbolos del editor» íconos exportados de AutoCAD, que no exporta SVG. «Algo que todos puedan usar, desde OPPS, sin nada externo». El usuario creó el flujo vacío y pidió editarlo. Sigue a [[opps-pp17-grupos-oficiales]].

**Cómo funciona**
- En AutoCAD: Guardar como «AutoCAD 2018 DXF» con «Seleccionar objetos» marcado (Herramientas › Opciones › Opciones DXF) y se elige solo el símbolo.
- scrSimbolos: tmrOfiLeer tiene una rama «.dxf» que llama a `OPPSdxfASvg.Run({name, contentBytes})`. Recibe ok («si»/«no»), svg, mensaje y omitidas. El SVG va a gblOfiSvgTexto, luego Reset(txtOfiSvg) y Select(btnOfiConvertir), igual que un .svg.
- Variables nuevas: gblOfiDxfConv (bloquea Guardar) y gblOfiDxfNota (se añade al mensaje verde).

**Flujo OPPSdxfASvg** (f1e191a5-e399-4ac8-8bef-df92140f7b69)
- Disparador PowerAppV2 con «file». Rechaza archivos de más de unos 4 MB.
- Ejecuta RunScriptProd del script DxfASvg sobre /Plantillas/OPPSzip.xlsx del sitio OPPS, con la conexión de Excel Embedded de caejaen, y responde a la app.

**Script de Office DxfASvg** (01ZI33NMG76QGY2CK4U5GIRCOQHPHYDAGJ)
- Está en OneDrive de caejaen: /Documents/Documents/Office Scripts/. Se creó subiendo el .osts (JSON con body y parameterInfo) con CreateFile.
- Fuente: D:\ClaudeTemp\OPPS-final\pp18\DxfASvg.ts.
- Pasa por: tsc --strict (D:\ClaudeTemp\tsc), Node (probar_local.mjs) y el convertidor real de la app (validar_app.py, que también arma la vista previa con el halo del editor).

**Lecciones**
- El convertidor de la app quita fill blanco y stroke: el editor dibuja con fill blanco y stroke negro. Por eso no hay rectángulo de fondo, que saldría con marco, y las figuras cerradas llevan relleno blanco en una capa previa.
- Las líneas que se tocan se unen en contornos.
- Un DXF R12 trae los sombreados partidos en cientos de SOLID: se avisa que lo guarden como 2018.
- accoreconsole (AutoCAD 2027) genera DXF de prueba solo si se lanza desde PowerShell, con `_.QUIT _Y` al final.
  - La selección con ventana necesita antes `_.ZOOM _E`.
  - SPLINE pide dos Enter más, para las tangentes.
- Los disparadores PowerAppV2 no se pueden llamar con los tokens de aquí (401/403). Se prueban con una copia temporal que recibe la entrada por Compose.
- payaml: pac trae System.Collections.Immutable 10.0.0.14, distinta de la del runtime. Se resolvió cargando las DLL de pac en un AssemblyLoadContext propio (D:\ClaudeTemp\OPPS-final\payaml).
- Primer pegado: PA1001 «YamlInvalidSyntax». La única diferencia con las entregas que pegaban bien era el CRLF; se cambió a LF (newline="\n") y Studio lo aceptó.

**Prueba real del 01/12** (publicada 20261201T160949Z; Studio quitó Y=12 de rctSimColor)
- Al principio fallaba: el conector de Excel le entrega al script el campo file.contentBytes del disparador PowerAppV2 YA DECODIFICADO (texto del DXF). En el historial de ejecuciones se ve en base64.
- Ahora el script acepta las dos formas (detecta «0 / SECTION»). El .osts se resubió con el mismo id. Su salida trae «diag».
- Se probó con «Luz estroboscópica» (cuadrado y rayo con sombreado sólido):
  - la dibujé en el AutoCAD del usuario (2027, interfaz en inglés) por COM;
  - el usuario la guardó como Descargas\Drawing2r.dxf;
  - en la app se convirtió, se creó en Alarma y después quedó Inactiva.
- Capturas cad_01/02/03 (el nombre de la cuenta de AutoCAD está tapado) y dxf_02/03. Manual de 40 págs., subido a SharePoint.
- El usuario aclaró que el editor ya estaba capturado; la prueba que pidió era solo la creación desde AutoCAD.

**AutoCAD (COM y cuadros Win32)**
- GetActiveObject("AutoCAD.Application"), Documents.Add() y SendCommand. SAVEAS bloquea: se lanza en otro proceso.
- El campo del nombre de archivo es un Edit (id 1001) dentro del combo 13006, así que GetDlgItem no lo encuentra.
- El menú Tools solo abre con Alt+L.
- ERROR mío: un BM_CLICK en Save con el campo sin cambiar guardó Drawing2.dwg en Descargas. Lo moví a pp18\autocad. Siempre leer el campo antes de pulsar Save. Cancelar «Saveas Options» para no cambiar opciones del usuario.

**Capturas del proceso en AutoCAD (01/12, tarde).** Se abrió acad.exe y se usó el Drawing1 vacío del arranque. Capturas: cad_01, 02a (lista de tipos), 02, 02b (menú Tools), 03, 04b (recorte de la línea de comandos), 05a (ventana) y 05 («3 found»).
- Selección: SendKeys «W/coordenadas» NO sirve, porque cancela SAVEAS y escribe comandos sueltos (se activaron NAVSWHEEL y el estilo «Wireframe (Fast)»). Sí funcionan dos clics de ratón (SetCursorPos + mouse_event) y luego Enter.
- «Select objects» estaba desmarcado: se marcó para la captura y se restauró después.
- Manual de 41 págs., subido a SharePoint.

**Firefox (perfil_ff)**
- La URL de OP-PS es /a/de1315a7-…. La de 3d28b61a es Entregables (el usuario lo notó).
- Una pestaña en segundo plano no se dibuja: usar browsingContext.activate.
- Tras publicar, la primera carga puede ser la versión en caché: recargar.

**Entrega:** D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-18_01-12, con scrSimbolos.pa.yaml, «DXF de prueba» y «Script de Office».
- Respaldo previo: 09_Respaldo_01-12-2026, con copia en …\Respaldo OPP-S 01-12-2026.
