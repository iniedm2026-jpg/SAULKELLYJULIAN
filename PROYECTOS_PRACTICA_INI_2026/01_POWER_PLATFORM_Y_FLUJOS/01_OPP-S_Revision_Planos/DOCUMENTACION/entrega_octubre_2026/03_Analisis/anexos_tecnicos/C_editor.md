# C · Editor de imágenes `scrEditorImagenFinal_2`: análisis profundo (base para zoom y símbolos)

> **Fuente principal:** `D:\FLUJOS OPPS\backup final\app\pantallas_version_20261026T175905Z\scrEditorImagenFinal_2.pa.yaml` (2 969 líneas, versión publicada el 2026-10-26 a las 17:59 UTC). "L.n" = número de línea en ese archivo.
> Los bloques marcados **(literal)** se copiaron de forma automática desde las fuentes por número de línea, sin volver a teclearlos. Los marcados **(PROPUESTA)** son código nuevo sugerido. Los marcados **(PROPUESTA derivada)** son las líneas originales con solo la sustitución indicada, aplicada de forma mecánica.
> Solo lectura: no se modificó nada fuera de `D:\ClaudeTemp\OPPS-final\analisis\`, ni en Power Platform ni en SharePoint.

## Índice
0. Resumen ejecutivo y método
1. Carga de la imagen: entradas, OnVisible, temporizadores y estado global
2. Sistema de coordenadas, rejilla de clics y esquemas de colecciones
3. Dibujo en pantalla y generación de la imagen final
4. Herramientas (secuencia de clics; Recortar y Lápiz en detalle)
5. Símbolos: catálogo, todos los usos de Cod/Nom, cambio de nombre y "Lector biométrico"
6. Deslizadores
7. Diseño de zoom de solo visualización
8. Riesgos, defectos que ya existen y preguntas abiertas

---

## 0. Resumen ejecutivo

1. **Todo sale de un solo SVG.** La etiqueta oculta `lblSvg_3` (en la raíz de la pantalla, de 1×1 y con `Visible: =false`) arma en su propiedad `Text` un SVG con estas capas, en este orden: rectángulo de fondo, imagen base (`<image>` con `preserveAspectRatio='xMidYMid meet'`), cruz del primer punto (si `gblHayP1`), trazos del lápiz (`colTrazos`), formas y símbolos (`colFormas`), rejilla (si `gblVerRejilla`) y leyenda (si `gblVerLeyenda`). `imgLienzo_3.Image` lo muestra como `"data:image/svg+xml;utf8," & EncodeUrl(lblSvg_3.Text)`.
   - Al guardar (`btnGuardarEdicion_3`), `lblSvg_3.Text` se copia a `colEditadas.Svg`.
   - Al enviar (`btnConfEnviar_2`, `Button1` o `btnConfEnviar_3`), ese texto va a `OPPSpdf.Run`, que lo escribe **tal cual** como archivo `.svg` en SharePoint (`CreateFile` con `body = text_1`).
2. **Las coordenadas están en "unidades de lienzo".** El lienzo mide siempre lo mismo: 1600×1200 para imágenes y 1224×1584 para páginas de PDF (`PDForIMG = "pdf"`). La imagen original se encaja dentro (`meet`) y la app nunca conoce su tamaño real.
   - La ventana que se ve y se exporta es `gblRecX`, `gblRecY`, `gblRecW`, `gblRecH` (el `viewBox`).
   - Cada clic se ajusta a una celda de la rejilla de botones (`galFilas_3` × `galCeldas_3` × `btnCelda_3`) y se convierte con `gblRecX + (col + 0.5) * gblRecW / nc`. La posición exacta del puntero dentro de la celda no se usa.
3. **"Recortar" cambia el archivo que se guarda.** Modifica `gblRec*` y, con ello, `width`, `height` y `viewBox` del SVG exportado: solo se guarda la zona recortada. Para deshacerlo hay que usar "Borrar todo", que además borra todas las formas y trazos.
4. **Los símbolos siempre se comparan por `Cod`.** Ninguna `Switch` ni `If` compara por `Nom`. El nombre viaja así: `Nom → gblSimNombre → colFormas.Texto → leyenda`.
   - Cambiar los nombres de las cámaras: basta con cambiar 2 textos `Nom` en `galSimbolos_3.Items` (L.1427 y L.1433).
   - Agregar "Lector biométrico": 1 registro en `Items`, el código nuevo en 5 listas, 2 ramas nuevas en `lblSvg_3` (lienzo y leyenda) y, si se quiere, más altura para `galSimbolos_3`.
5. **Zoom recomendado, como una lupa (§7).**
   - Piezas nuevas: la variable `gblZoom`, un control oculto `rectBaseLienzo_3` que guarda la geometría al 100 %, y dos deslizadores para desplazar la vista.
   - `imgLienzo_3.Width` pasa a ser `rectBaseLienzo_3.Width * gblZoom`; X/Y se desplazan con los deslizadores.
   - **El número de columnas y filas de la rejilla (nc/nf) se calcula siempre sobre la geometría al 100 %**, en los 10 sitios donde hoy se calcula.
   - Resultado: las celdas cubren la misma zona del lienzo a cualquier zoom; `lblSvg_3` deja de depender del tamaño en pantalla, así que el SVG exportado es idéntico con o sin zoom; el primer punto (P1) sigue valiendo después de ampliar o desplazar; y la cantidad de botones de la rejilla no crece.
   - El lápiz (`penTrazos_3`) ya copia la posición y el tamaño de `imgLienzo_3`, así que se amplía y se desplaza solo. Solo hay que fijar la tinta pendiente antes de cambiar el zoom y usar `Size = gblGrosor * gblZoom`.
6. **Defectos que ya existen y que se comprobaron (§8):**
   - El ancho de la caja de la leyenda se calcula mal. En un SVG real la caja mide 60 de ancho y los nombres, de 17 a 22 caracteres, se salen de ella.
   - "Deshacer" nunca borra formas.
   - El icono para borrar una forma mide 1 px de ancho.
   - Los mensajes de `gblEstado` nunca se muestran (el App Checker la marca como variable no usada).
   - La rejilla y la cruz de P1 se guardan en el archivo si están visibles al guardar.
   - Cada cambio de herramienta agrega una capa vacía `<image ... xlink:href=''/>` (el SVG real tiene 2).

### 0.1 Cómo se verificó

| Qué | Fuente | Resultado |
|---|---|---|
| Código completo de la pantalla | YAML, L.1 a L.2969 | leído entero |
| Valores por defecto que el YAML no incluye | `Controls\4.json` dentro de `OPP-S__version_20261026T175905Z.msapp` (extraído al directorio temporal; el respaldo no se tocó) | `galFilas_3.TemplatePadding = 0`; `galCeldas_3.TemplatePadding = 0`; `galCeldas_3.X/Y = 0`; `btnCelda_3.X/Y = 0`; `ctnLienzo_3.LayoutOverflowX/Y = LayoutOverflow.Hide` (recorta a sus hijos); `ctnLienzo_3.FillPortions = 1`; `imgFoto_3.ImagePosition = ImagePosition.Fit`; `penTrazos_3.Mode = PenMode.Draw`; `icoBorrarForma_3.Width = 1`; `galSimbolos_3.ShowScrollbar = true`; `Timer3.Repeat = false`; `Timer3.AutoStart = false` |
| Orden de apilado (Z) dentro de `ctnLienzo_3` | ídem | `imgFoto_3`=1, `imgLienzo_3`=2, `galFilas_3`=3, `penTrazos_3`=4, `lblSinImagen_3`=5 (encima de todo) |
| Errores de fórmula | `AppCheckerResult.sarif` del mismo .msapp | ninguno en `lblSvg_3`, `btnCelda_3` ni en los deslizadores; aviso `app-ErrIncompatibleTypesForEquality` (Text frente a Number) en `btnConfEnviar_2.OnSelect` y `Button1.OnSelect`; `app-UnusedVariables` para `gblEstado`, `gblCW`, `gblCH`, `gblRutaDestino`, `varNombreEnviada`, `rutapreviapdf`, `gblBiblioUrl`, `gblCarpetaActual` |
| Tamaño de pantalla | `Properties.json` | diseño de 1366×768 con `DocumentLayoutScaleToFit = false`: la pantalla se adapta a la ventana (`Width = Max(App.Width, App.MinScreenWidth)`, `MinScreenWidth = 320`) |
| Archivo real generado por el editor | `D:\FLUJOS OPPS\backup final\sharepoint\archivos\OPPSrepositorio\Proyecto 2_Conceptual_20_10_2026_14_20\Solicitud de entrada\Solicitud de entrada_1_img.svg` (57 494 bytes) | confirma el lienzo de 1224×1584, el `viewBox`, las capas, la leyenda y los defectos citados (§3.5) |
| Flujos | `OPPSgetImg`, `OPPSpdf`, `OPPSguardadofinal`, `OPPSconsolidadoPDF` (JSON) | §1.6 y §3.4 |
| **No se puede verificar sin ejecutar la app** | (ninguna) | qué hace el PenInput con su tinta al cambiar de tamaño; el rendimiento real con zoom; si `OnTimerEnd` puede dispararse antes de que responda `OPPSgetImg`; cómo dibuja el motor de Adobe la "B" del símbolo nuevo |

---

## 1. Carga de la imagen, OnVisible y temporizadores

### 1.1 Árbol de controles (lo relevante)

```text
scrEditorImagenFinal_2                      OnVisible (L.14-122)
├─ ctnRaiz_3        AutoLayout vertical, Padding 12, Gap 12, Width/Height = Parent
│  ├─ HeaderContainer1_5 > Header2_5        "Editor de Imágenes - OPPS" (alto 75)
│  └─ ctnCuerpo_3   AutoLayout horizontal, Gap 12 (FillPortions 1)
│     ├─ ctnOrigen_3 (Width 320, scroll Y)  "Editadas en esta sesión", galEditadas_3,
│     │                                     "2. Ajuste fino", galFormas_3, sldX_3, sldY_3,
│     │                                     sldW_3, sldH_3, sldSimTam_3, sldRot_3
│     ├─ ctnLienzoWrap_3 (FillPortions 1)   AutoLayout vertical, Padding 10, Gap 8
│     │  ├─ ctnLienzo_3  ManualLayout, FillPortions 1, LayoutOverflow = Hide (RECORTA)
│     │  │   ├─ imgFoto_3       z=1  respaldo: la imagen sola
│     │  │   ├─ imgLienzo_3     z=2  SVG compuesto (lblSvg_3)
│     │  │   ├─ galFilas_3      z=3  rejilla de clics (filas)
│     │  │   │   └─ galCeldas_3      (celdas de cada fila)
│     │  │   │       └─ btnCelda_3   (botón transparente = celda)
│     │  │   ├─ penTrazos_3     z=4  lápiz (PenInput)
│     │  │   └─ lblSinImagen_3  z=5  "La imagen del proyecto está siendo procesada..."
│     │  ├─ lblDiag_3    alto 72, Visible = gblVerRejilla (¡cambia el alto del lienzo!)
│     │  └─ ctnAcciones_3 alto 46: btnInicioImg_3, btnDeshacer_3, btnLimpiar_3,
│     │                            btnFijarTrazos_3, btnGuardarEdicion_3, btnEnviarPdf_3
│     └─ ctnHerramientas_3 (Width 340, scroll Y) txtTexto_3, galHerramientas_3, galColores_3,
│                                     sldGrosor_3, sldOpacidad_3, sldTam_3, galSimbolos_3,
│                                     lblLeyendaTit_3, btnVerLeyenda_3, galLeyEsquina_3,
│                                     galLeyTam_3, lblRejilla_3, galPrecision_3, btnVerRejilla_3
├─ ctnConfirmar_2   velo, Visible = gblConfirmar > ctnConfCard_2 > ... txtNombreDestino_2,
│                   RichTextEditor1, ctnConfBotones_2 (btnConfCancelar_2, btnConfEnviar_2, Button1)
├─ lblSvg_3         OCULTA, 1x1: arma el SVG (L.2013-2507)
├─ Prueba de ruta_1, Label4, Label4_2     ocultas (depuración / varDisplayName)
├─ ctnAvisoCreacion velo, Visible = varAviso > ctnConfCard_3 (... btnConfEnviar_3)
├─ Label4_3, Label4_4                     ocultas (PDFIdentifier, PDForIMG)
├─ Timer3           carga de la imagen (Start = inicioTimer, 4000 ms)
├─ Timer5           Refresh(OPPSrepositorio) cada 15 s mientras no hay imagen
└─ Label10          oculta (rutaPdfPrev)
```

**Geometría de referencia** (calculada con las fórmulas del YAML, no medida con la app en marcha). Ventana de diseño de 1366×768 con `lblDiag_3` oculto:
- `ctnLienzo_3` mide aproximadamente **638 × 583 px**.
  - Ancho: 1366 − 2·12 − 320 − 340 − 2·12 − 2·10 = 638.
  - Alto: 768 − 2·12 − 75 − 12 − 2·10 − 46 − 8 = 583.
- Con "Ver cuadrícula" activo aparece `lblDiag_3` (72 de alto más 8 de separación) y el lienzo baja a 638 × 503.
- La pantalla se adapta a la ventana, así que con otros tamaños de ventana estos números cambian.

### 1.2 Las 3 formas de llegar a la pantalla (`Navigate`)

**(a)** scrInicio › Container6 › Container7 › Gallery5 › Button2 ("Editar"), `OnSelect` (scrInicio L.1948, decodificado, literal):
```powerfx
=Set(timerSCRInicio,false);
If(
    Lower(
        Last(
            Split(
                ThisItem.'Full Path',
                "."
            )
        ).Value
    ) in ["png", "jpg", "jpeg", "svg"],
Set(InicioTimerEdicionGuardado, true);
    
    Set(varTimerRecargarIMG, true);
    Navigate(
        scrEditorImagenFinal_2,
        ScreenTransition.Fade,
        {
            varDisplayName: ThisItem.'Full Path',
            varProyIDeditado: varIDproySeleccionado,
            varIdentifier: ThisItem.ID,
            PDForIMG:""
        }
    ),
Set(InicioTimerGetPDF, true);
   
    
    Navigate(
        scrEditorPdf,
        ScreenTransition.Fade,
        {
            varDisplayNamePDF: ThisItem.'Full Path',
            varProyIDeditadoPDF: varIDproySeleccionado,
            varIdGetPDF: ThisItem.ID,
            InicioTimerPDF: InicioTimerGetPDF
        }
        
    );
    
)

```
**(b)** scrInicio › ctnConfirmarReemplazo › Container11 › Button5_1 ("Editar"), `OnSelect` (scrInicio L.2857, literal):
```powerfx
=Set(verCtnReemplazo,false);

Set(varEdición,true);

Set(InicioTimerEdicionGuardado, true);
    
    Set(varTimerRecargarIMG, true);
    Navigate(
        scrEditorImagenFinal_2,
        ScreenTransition.Fade,
        {
            varDisplayName: varRutaReemplazo,
            varProyIDeditado: varIDproySeleccionado,
            varIdentifier: varIDimgReemplazo,
            PDForIMG:""
        }
    );

Set(verCtnReemplazo,false);
Set(verContainerComentarios,false);
Set(varDisplayMode,DisplayMode.Edit);
```
**(c)** scrEditorPdf › btnEditarPagina_3, `OnSelect` (scrEditorPdf L.446, literal):
```powerfx
=Set(gblPdfIdEdit, LabelIdentifier.Text);
Set(InicioTimerEdicionGuardado,true);
Set(gblPdfPagEdit, If(PdfViewer_3.CurrentPage= 0,1,PdfViewer_3.CurrentPage)); 
Set(pdfZoom,0);
// Nombre del PNG que el flujo genera para esta pagina:
// <base del pdf>_<pagina>.png. Se guarda aparte porque el
// editor lo necesita como varDisplayName y no puede
// derivarlo si el LookUp de abajo no encuentra el archivo.
Set(
    gblPdfImgNombre,
    "/" &
    Left(
        PdfRutaFinal,
        Len(PdfRutaFinal) -
        Len(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value
        ) - 1
    ) &
    "/" &
    Substitute(
        Substitute(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value,
            ".pdf",
            ""
        ),
        ".PDF",
        ""
    ) &
    "/" &
    Substitute(
        Substitute(
            Last(
                Split(
                    PdfRutaFinal,
                    "/"
                )
            ).Value,
            ".pdf",
            ""
        ),
        ".PDF",
            ""
    ) &
    "_" &
    Text(
        If(
            PdfViewer_3.CurrentPage = 0,
            1,
            PdfViewer_3.CurrentPage
        )
    ) &
    ".png"
);

// El PNG de la pagina puede haberse creado despues de la
// ultima lectura de la biblioteca. Sin este Refresh el
// LookUp devuelve blanco, OPPSgetImg se llama sin ruta y
// el editor se queda esperando.
Refresh(OPPSrepositorio);

Set(
    gblFullPathPDFImg,
    LookUp(
        OPPSrepositorio,
        NameFilter = gblPdfImgNombre,
        'Full Path'
    )
);
Set(gblPdfNombreEdit, gblPdfNombre);
Set(
    gblEstadoPdf,
    "Editando la página " & PdfViewer_3.CurrentPage & " de " & gblPdfNombre & "."
);


Set(gblPdfDoc,Blank());

// Timer5 del editor reintenta el Refresh de la biblioteca
// cada 15 s mientras no haya imagen. Solo arranca con esta
// variable, que hasta ahora se ponia unicamente en la ruta
// de imagen (scrInicio).
Set(varTimerRecargarIMG, true);

Navigate(scrEditorImagenFinal_2, ScreenTransition.Fade,

{
    PDFIdentifier:gblPdfImgNombre,
    PDForIMG:"pdf",rutaPdfPrev:PdfRutaFinal,
   
    varDisplayName: gblPdfImgNombre,

    varProyIDeditado: varProyIDeditadoPDF,
    varIdentifier: varIdGetPDF
    }


);

```

| Variable | (a) Gallery5.Button2 | (b) Button5_1 (reemplazo) | (c) btnEditarPagina_3 (PDF) | Para qué la usa el editor |
|---|---|---|---|---|
| `InicioTimerEdicionGuardado` (global) | true | true | true | En OnVisible: si es true, `inicioTimer = true` y arranca `Timer3` |
| `varTimerRecargarIMG` (global) | true | true | true | `Timer5.Start` |
| `varEdición` (global) | (no la toca) | true | (no la toca) | `txtNombreDestino_2.DisplayMode` y el final del nombre de archivo en `btnConfEnviar_2` |
| `varDisplayName` (contexto) | `ThisItem.'Full Path'` | `varRutaReemplazo` | `gblPdfImgNombre` | `Label4_2.Text`, que Timer3 usa para la ruta, el nombre y el tipo MIME |
| `varProyIDeditado` (contexto) | `varIDproySeleccionado` | `varIDproySeleccionado` | `varProyIDeditadoPDF` | `OPPSpdf.Run` (idproyec) y el control de nombres duplicados |
| `varIdentifier` (contexto) | `ThisItem.ID` | `varIDimgReemplazo` | `varIdGetPDF` | `OPPSpdf.Run` (attachid; el flujo no lo usa) |
| `PDForIMG` (contexto) | `""` | `""` | `"pdf"` | OnVisible (tamaño del lienzo), `Label4_4.Text` (Timer3), `Button1.Visible`, `OPPSpdf.Run` |
| `PDFIdentifier` (contexto) | no se pasa: conserva el valor anterior | no se pasa | `gblPdfImgNombre` | `Label4_3.Text`, que Timer3 usa para la ruta del PDF |
| `rutaPdfPrev` (contexto) | no se pasa | no se pasa | `PdfRutaFinal` | `Label10.Text` (Timer3 y `Button1`) |

### 1.3 `scrEditorImagenFinal_2.OnVisible` completo (L.14–122, literal)
```yaml
OnVisible: |-
  =Set(inicioTimer,false);
  If(
      InicioTimerEdicionGuardado = true,
      Set(inicioTimer, true)
  );

  Set(varAviso,false);



  // Lienzo de trabajo. La ruta PDF trae paginas verticales: con el
  // lienzo 4:3 la pagina cabia (preserveAspectRatio='xMidYMid meet'),
  // pero quedaba como una franja estrecha centrada, con margenes
  // blancos enormes a los lados que la rejilla cubria igual.
  If(
      Lower(PDForIMG) = "pdf",
      Set(gblLienzoW, 1224); Set(gblLienzoH, 1584),
      Set(gblLienzoW, 1600); Set(gblLienzoH, 1200)
  );
  Set(gblAncho, gblLienzoW);
  Set(gblAlto, gblLienzoH);
  Set(gblRecX, 0);
  Set(gblRecY, 0);
  Set(gblRecW, gblLienzoW);
  Set(gblRecH, gblLienzoH);
  Set(gblCelda, 20);
  Set(gblCW, 20);
  Set(gblCH, 20);
  Set(gblVerRejilla, false);
  Set(gblDiag, "Toca una celda para medir la rejilla.");
  Set(gblDiagImg, "");
  Set(gblBase64, "");
  Set(gblNombre, "imagen");
  Set(gblBiblioUrl, "");
  Set(gblBiblioNombre, "");
  Set(gblBiblioMime, "image/png");
  Set(gblConfirmar, false);
  Set(gblRutaDestino, "");
  Set(gblCarpetaActual, "");
  Set(gblBiblioId, "");
  Set(gblHerramienta, "rect");
  Set(gblColor, "#D13438");
  Set(gblGrosor, 8);
  Set(gblOpacidad, 100);
  Set(gblTam, 56);
  Set(gblSel, 0);
  Set(gblContador, 0);
  Set(gblNumero, 0);
  Set(gblHayP1, false);
  Set(gblP1X, 0);
  Set(gblP1Y, 0);
  // Celda del primer toque. Las formas de area se construyen con las
  // esquinas exteriores del bloque que va de esta celda a la del
  // segundo toque, no con los centros de ambas.
  Set(gblP1Col, 0);
  Set(gblP1Fil, 0);
  Set(gblFondoLienzo, "#FFFFFF");
  Set(gblPulso, false);
  // gblFondoEsSvg indica como hay que pintar el fondo del lienzo:
  //   false -> gblBase64 es un data URI  -> se usa <image xlink:href='...'>
  //   true  -> gblBase64 es marcado <svg> -> se anida tal cual dentro del SVG
  // Es la unica pieza que faltaba para que las anotaciones se vean
  // encima de las imagenes que llegan de la biblioteca OPPS.
  Set(gblFondoEsSvg, false);
  Set(gblBiblioRaw, "");
  // ---- Simbolos y leyenda ----
  // gblSimNombre / gblSimColor guardan el simbolo elegido en galSimbolos_3.
  // El nombre se copia a la columna Texto de la forma: la leyenda lo lee de
  // ahi, asi que no hay que repetir la lista de nombres en dos sitios.
  Set(gblSimNombre, "");
  Set(gblSimColor, "#FFD700");
  Set(gblVerLeyenda, true);
  Set(gblLeyEsquina, "ID");
  Set(gblLeyTam, 100);
  Set(gblEstado, "Cargando la imagen del proyecto...");
  ClearCollect(
      colFormas,
      {
          Id: 0,
          Tipo: "",
          X: 0,
          Y: 0,
          W: 0,
          H: 0,
          Color: "",
          Grosor: 0,
          Opacidad: 0,
          Texto: "",
          Num: 0,
          Tam: 0,
          Ang: 0
      }
  );
  Clear(colFormas);
  // RX/RY/RW/RH = ventana de recorte vigente cuando se capturo el
  // trazo. El PenInput cubre solo la parte visible del lienzo, asi que
  // un trazo hay que repintarlo en esa misma caja y no sobre el lienzo
  // entero: si no, con recorte activo sale desplazado y estirado.
  ClearCollect(colTrazos, { Id: 0, Uri: "", RX: 0, RY: 0, RW: 0, RH: 0 });
  Clear(colTrazos);
  If(
      IsEmpty(colEditadas),
      ClearCollect(
          colEditadas,
          { Nombre: "", Uri: "", Svg: "", Formas: "", Cuando: Now() }
      );
      Clear(colEditadas)
  )
```

Qué deja preparado, en orden:

| Grupo | Variables y valor inicial | Comentario |
|---|---|---|
| Temporizador | `inicioTimer = false` y luego `true` si `InicioTimerEdicionGuardado = true` | el paso de false a true arranca `Timer3` (`Start: =inicioTimer`) |
| Aviso | `varAviso = false` | cierra `ctnAvisoCreacion` |
| Tamaño fijo del lienzo | `gblLienzoW/H` = 1224/1584 si `Lower(PDForIMG) = "pdf"`; si no, 1600/1200. `gblAncho = gblLienzoW`, `gblAlto = gblLienzoH` | en unidades de lienzo |
| Recorte (ventana) | `gblRecX = 0`, `gblRecY = 0`, `gblRecW = gblLienzoW`, `gblRecH = gblLienzoH` | sin recorte |
| Rejilla | `gblCelda = 20`, `gblCW = 20`, `gblCH = 20`, `gblVerRejilla = false`, `gblDiag`, `gblDiagImg` | `gblCW` y `gblCH` solo sirven para diagnóstico (nadie las lee) |
| Imagen | `gblBase64 = ""`, `gblNombre = "imagen"`, `gblBiblioUrl/Nombre/Id = ""`, `gblBiblioMime = "image/png"`, `gblFondoEsSvg = false`, `gblBiblioRaw = ""`, `gblFondoLienzo = "#FFFFFF"` | mientras `gblBase64` está vacío se ve `lblSinImagen_3` |
| Envío | `gblConfirmar = false`, `gblRutaDestino = ""`, `gblCarpetaActual = ""` | |
| Herramienta | `gblHerramienta = "rect"`, `gblColor = "#D13438"`, `gblGrosor = 8`, `gblOpacidad = 100`, `gblTam = 56`, `gblSel = 0`, `gblContador = 0`, `gblNumero = 0` | `Timer3.OnTimerEnd` vuelve a fijar `gblTam` y `gblGrosor` |
| Formas de dos toques | `gblHayP1 = false`, `gblP1X = 0`, `gblP1Y = 0`, `gblP1Col = 0`, `gblP1Fil = 0` | |
| Pulso | `gblPulso = false` | ponerlo en `true` y luego en `false` reinicia los deslizadores que tienen `Reset: =gblPulso` |
| Símbolos y leyenda | `gblSimNombre = ""`, `gblSimColor = "#FFD700"`, `gblVerLeyenda = true`, `gblLeyEsquina = "ID"`, `gblLeyTam = 100` | |
| Estado | `gblEstado = "Cargando la imagen del proyecto..."` | **no se muestra en ningún control** (lo indica el App Checker) |
| Colecciones | `colFormas` (se define su estructura y queda vacía), `colTrazos` (ídem), `colEditadas` (solo si está vacía) | `colEditadas` NO se vacía aquí |

### 1.4 `Timer3` (carga de la imagen): propiedades, `OnTimerStart` y `OnTimerEnd`

Propiedades (L.2789–2914): `Start: =inicioTimer`, `Duration: 4000` (con comentario), `Repeat = false`, `AutoStart = false`, `Visible: =false`.

**`Timer3.OnTimerStart` (L.2906, decodificado, literal):**
```powerfx
=If(
    Lower(Label4_4.Text) = "pdf",
    Set(
        imgFullPath2,
        LookUp(
            OPPSrepositorio,
            NameFilter = Label4_3.Text,
            'Full Path'
        )
    );Set(
        imgFullPath,
        LookUp(
            OPPSrepositorio,
            NameFilter = Label4_3.Text,
            'Full Path'
        )
    );
    Set(rutapreviapdf,Label10.Text);
    
    ,

    
    Set(
        imgFullPath,
        LookUp(
            OPPSrepositorio,
            'Full Path' = Label4_2.Text,
            'Full Path'
        )
    );
    Set(
        imgFullPath2,
        LookUp(
            OPPSrepositorio,
            'Full Path' = Label4_2.Text,
            'Full Path'
        )
    )
);





// OJO: aqui va el Identifier.
//
// En srcEditorImagenFinal_2.yaml (la version que funciona) esto
// se asignaba dos veces: primero Identifier y justo despues
// 'Full Path', que era la que quedaba. O sea, OPPSgetImg.Run
// recibia la ruta. Al separar imgFullPath para el destino se
// dejo aqui el Identifier, y OPPSgetImg paso a recibir otra
// cosa: devuelve un contenido cuyo <svg> no declara el mismo
// tamano que el dibujo, gblAncho/gblAlto salen mal y el fondo
// deja de coincidir con el sistema de coordenadas donde se
// dibujan las formas. De ahi el corrimiento en diagonal.
Set(
    gblBiblioId,
    imgFullPath
);

// Esta carga automatica es ahora la UNICA via de entrada de la
// imagen: el panel de seleccion manual (adjunto + biblioteca) se
// elimino de esta pantalla. Hay que dejar puestas estas
// variables, que OnTimerEnd si lee:
//
//   gblBiblioMime   -> prefijo data: cuando el flujo devuelve
//                      base64 en vez de marcado <svg>.
//   gblBiblioNombre -> nombre del archivo y textos de estado.
//   gblBiblioUrl    -> ruta del archivo, para referencia.
Set(
    gblBiblioUrl,
    imgFullPath
);
Set(
    gblBiblioNombre,
    First(
        Split(
            Label4_2.Text,
            "."
        )
    ).Value
);
Set(
    gblBiblioMime,
    With(
        {
            ext: Lower(
                Last(
                    Split(
                        Label4_2.Text,
                        "."
                    )
                ).Value
            )
        },
        Switch(
            ext,
            "svg",  "image/svg+xml",
            "jpg",  "image/jpeg",
            "jpeg", "image/jpeg",
            "image/png"
        )
    )
);

// ---- Descarga del archivo -------------------------------
// Esto vivia en OnTimerEnd. Se adelanta aqui para que, entre
// OnTimerStart y OnTimerEnd, gblBase64 este ya cargado.
// El lienzo tiene tamano fijo (gblLienzoW x gblLienzoH), asi que
// aqui no se mide nada; solo hace falta que el contenido haya
// llegado antes de montarlo.
// El flujo se invocaba dos veces seguidas con el mismo
// argumento. Se deja una sola llamada.
Set(
    gblEstado,
    "Cargando " & gblBiblioNombre & " ..."
);
Set(
    gblBiblioResp,
    OPPSgetImg.Run(gblBiblioId)
);
// 1) Texto que devuelve el flujo, sin espacios sobrantes
//    y sin el prologo <?xml ... ?> (no es valido anidado).
Set(
    gblBiblioRaw,
    Trim(gblBiblioResp.imgsvg)
);
Set(
    gblBiblioRaw,
    If(
        StartsWith(
            gblBiblioRaw,
            "<?xml"
        ) && Find(
            "<svg",
            gblBiblioRaw
        ) > 0,
        Mid(
            gblBiblioRaw,
            Find(
                "<svg",
                gblBiblioRaw
            )
        ),
        gblBiblioRaw
    )
);
// 2) Que clase de contenido llego. OPPSgetImg devuelve
//    marcado <svg>; si algun dia devuelve base64 o un
//    data URI, tambien queda cubierto.
Set(
    gblFondoEsSvg,
    StartsWith(
        gblBiblioRaw,
        "<svg"
    )
);
// 3) gblBase64 = fondo del lienzo.
//    SVG -> se guarda el marcado (lblSvg_2 lo anida).
//    data URI -> tal cual.
//    base64 puro -> se le anade el prefijo data:.
Set(
    gblBase64,
    Switch(
        true,
        IsBlank(gblBiblioRaw),
        "",
        gblFondoEsSvg,
        gblBiblioRaw,
        StartsWith(
            gblBiblioRaw,
            "data:"
        ),
        gblBiblioRaw,
        "data:" & gblBiblioMime & ";base64," & Substitute(
            Substitute(
                Substitute(
                    gblBiblioRaw,
                    Char(13),
                    ""
                ),
                Char(10),
                ""
            ),
            " ",
            "+"
        )
    )
);
Set(
    gblNombre,
    Substitute(
        Substitute(
            Last(
                Split(
                    gblBiblioNombre,
                    "/"
                )
            ).Value,
            ".pdf",
            ""
        ),
        ".PDF",
        ""
    )
)
```

**`Timer3.OnTimerEnd` (L.2808–2905, literal):**
```yaml
OnTimerEnd: |+
  =
  // 4) Tamano del lienzo. FIJO, no se detecta nada.
  //    El flujo no puede devolver alto y ancho, y adivinarlos
  //    leyendo el marcado fallaba en cuanto llegaba base64 o un
  //    <svg> sin width/height. Ahora el lienzo mide siempre lo
  //    mismo y es la imagen la que se encaja dentro, con margen
  //    arriba y abajo o a los lados segun su proporcion.
  Set(
      gblAncho,
      gblLienzoW
  );
  Set(
      gblAlto,
      gblLienzoH
  );
  Set(
      gblDiagImg,
      "lienzo fijo " & gblAncho & " x " & gblAlto &
      " | esSvg " & gblFondoEsSvg &
      " | bytes " & Len(gblBase64)
  );
  Set(
      gblRecX,
      0
  );
  Set(
      gblRecY,
      0
  );
  Set(
      gblRecW,
      gblAncho
  );
  Set(
      gblRecH,
      gblAlto
  );
  Set(
      gblTam,
      Max(
          Round(
              gblAlto / 18,
              0
          ),
          12
      )
  );
  Set(
      gblGrosor,
      Max(
          Round(
              gblAlto / 200,
              0
          ),
          2
      )
  );
  Clear(colFormas);
  Clear(colTrazos);
  Reset(penTrazos_3);
  Set(
      gblSel,
      0
  );
  Set(
      gblContador,
      0
  );
  Set(
      gblNumero,
      0
  );
  Set(
      gblHayP1,
      false
  );
  Set(
      gblPulso,
      true
  );
  Set(
      gblPulso,
      false
  );
  Set(
      gblEstado,
      If(
          IsBlank(gblBase64),
          "OPPSgetImg no devolvió contenido para " & gblBiblioNombre & ". Revisa la salida imgsvg del flujo.",
          If(
              gblFondoEsSvg,
              "SVG de biblioteca ",
              "Imagen de biblioteca "
          ) & gblAncho & " x " & gblAlto & " px. Ya puedes anotar: elige herramienta y toca el lienzo."
      )
  );

```

Qué ocurre, paso a paso:
1. **Ruta del archivo.**
   - Si `Label4_4.Text` (= `PDForIMG`) es "pdf": `imgFullPath` e `imgFullPath2` toman el valor de `LookUp(OPPSrepositorio, NameFilter = Label4_3.Text, 'Full Path')`, y `rutapreviapdf = Label10.Text`.
   - Si no: las dos toman `LookUp(OPPSrepositorio, 'Full Path' = Label4_2.Text, 'Full Path')`.
2. **Datos del archivo.** `gblBiblioId = imgFullPath` y `gblBiblioUrl = imgFullPath`. `gblBiblioNombre` = la parte de `Label4_2.Text` anterior al primer ".". `gblBiblioMime` se deduce de la extensión (svg, jpg o jpeg; en otro caso png).
3. **Llamada al flujo** (una sola vez): `Set(gblBiblioResp, OPPSgetImg.Run(gblBiblioId))`.
4. `gblBiblioRaw = Trim(gblBiblioResp.imgsvg)`, sin la cabecera `<?xml ...?>` si la trae.
5. `gblFondoEsSvg = StartsWith(gblBiblioRaw, "<svg")`.
6. `gblBase64` puede quedar como:
   - "" si no llegó nada;
   - el código SVG tal cual;
   - un data URI tal cual;
   - o `"data:" & gblBiblioMime & ";base64," & ...` (el base64 sin saltos de línea y con los espacios cambiados por "+").
7. `gblNombre` = el último tramo de `gblBiblioNombre`, sin ".pdf" ni ".PDF".
8. **A los 4 segundos se ejecuta `OnTimerEnd`:**
   - `gblAncho/gblAlto = gblLienzoW/H` y `gblRec*` = lienzo completo.
   - `gblTam = Max(Round(gblAlto / 18, 0), 12)`: 67 en imagen, 88 en PDF.
   - `gblGrosor = Max(Round(gblAlto / 200, 0), 2)`: 6 en imagen, 8 en PDF.
   - Vacía `colFormas` y `colTrazos`, hace `Reset(penTrazos_3)` y reinicia `gblSel`, `gblContador`, `gblNumero` y `gblHayP1`.
   - Lanza el pulso `gblPulso` y pone un `gblEstado` (que no se ve).

Sin verificar: si `OPPSgetImg` tarda más de 4 s, `OnTimerEnd` podría ejecutarse antes de que `gblBase64` tenga valor. Como `OnTimerEnd` no depende del contenido (el lienzo tiene tamaño fijo), el único efecto previsible es un mensaje de `gblEstado` distinto, que de todos modos no se ve. La imagen aparecería igual en cuanto llegue la respuesta.

### 1.5 `Timer5` (L.2930–2949, literal)
```yaml
OnTimerEnd: |-
  =// Refrescar la biblioteca repinta la pantalla entera y vuelve a
  // medir el lienzo. Si eso cae en medio de un rectangulo de dos
  // toques, el primer punto y el segundo se toman sobre rejillas
  // distintas. Solo se refresca cuando no hay nada que editar.
  If(
      IsBlank(gblBase64) && !gblConfirmar && !varAviso,
      Refresh(OPPSrepositorio)
  )
PressedBorderColor: =RGBA(16, 110, 190, 1)
PressedColor: =RGBA(255, 255, 255, 1)
PressedFill: =RGBA(16, 110, 190, 1)
Repeat: =true
Start: |-
  =// Se detiene mientras hay imagen en el lienzo; vuelve al pulsar
  // 'Borrar todo' o al salir de la pantalla.
  varTimerRecargarIMG &&
  IsBlank(gblBase64) &&
  !gblConfirmar &&
  !varAviso
```
`Duration: =15000`, `Repeat: =true`. Solo refresca `OPPSrepositorio` mientras no hay imagen. Es útil en la ruta PDF, donde el PNG de la página puede no existir todavía.

### 1.6 Flujo `OPPSgetImg` (acciones, literal)
Se dispara desde Power Apps (PowerApps V2) con un parámetro `text` ("FileRuta"). Sus acciones:
```json
{
  "Condition_Image_or_SVG": {
    "actions": {
      "Respond_to_a_Power_App_or_flow_SVG": {
        "type": "Response",
        "kind": "PowerApp",
        "inputs": {
          "schema": {
            "type": "object",
            "properties": {
              "imgsvg": {
                "title": "imgSvg",
                "type": "string",
                "x-ms-content-hint": "TEXT",
                "x-ms-dynamically-added": true
              }
            },
            "additionalProperties": {}
          },
          "statusCode": 200,
          "body": {
            "imgsvg": "@{outputs('Get_file_content_using_path')?['body']}"
          }
        }
      }
    },
    "runAfter": {
      "Get_file_content_using_path": [
        "Succeeded"
      ]
    },
    "else": {
      "actions": {
        "Respond_to_a_Power_App_or_flow_Image": {
          "type": "Response",
          "kind": "PowerApp",
          "inputs": {
            "schema": {
              "type": "object",
              "properties": {
                "imgsvg": {
                  "title": "imgSvg",
                  "type": "string",
                  "x-ms-content-hint": "TEXT",
                  "x-ms-dynamically-added": true
                }
              },
              "additionalProperties": {}
            },
            "statusCode": 200,
            "body": {
              "imgsvg": "@{outputs('Get_file_content_using_path')?['body']['$content']}"
            }
          }
        }
      }
    },
    "expression": {
      "and": [
        {
          "equals": [
            "@last(\r\n    split(\r\n        triggerBody()?['text'],\r\n        '.'\r\n    )\r\n)",
            "svg"
          ]
        }
      ]
    },
    "type": "If"
  },
  "Get_file_content_using_path": {
    "runAfter": {},
    "type": "OpenApiConnection",
    "inputs": {
      "parameters": {
        "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
        "path": "@triggerBody()?['text']",
        "inferContentType": true
      },
      "host": {
        "apiId": "/providers/Microsoft.PowerApps/apis/shared_sharepointonline",
        "connectionName": "shared_sharepointonline-1",
        "operationId": "GetFileContentByPath"
      },
      "authentication": "@parameters('$authentication')"
    }
  }
}
```
Lee el archivo a partir de su ruta (`GetFileContentByPath` en el sitio OPPS) y responde con `imgsvg`:
- si la extensión es `svg`, el contenido como texto;
- en otro caso, `$content` (base64).

No devuelve ni ancho ni alto; por eso el lienzo tiene tamaño fijo.

### 1.7 Estado global que viene de otras pantallas

| Elemento | Dónde se fija | Efecto en el editor |
|---|---|---|
| `InicioTimerEdicionGuardado` | scrInicio (Button2, Button5_1) y scrEditorPdf (btnEditarPagina_3). El editor lo pone en false en `btnInicioImg_3` | si no vale true al entrar, **Timer3 no arranca y la imagen no se carga** |
| `varTimerRecargarIMG` | los mismos | arranca `Timer5` |
| `varEdición` | se pone en `true` en scrInicio.Button5_1 y en el propio `btnInicioImg_3`; **ninguna pantalla la vuelve a poner en false** (comprobado con grep) | desde el primer regreso a Inicio, `txtNombreDestino_2` queda deshabilitado y `btnConfEnviar_2` nombra el archivo `b & ".svg"` en vez de `b & "_img.svg"` (deducido del código) |
| `varUserUnidad` | App.OnStart | parámetro `unidad` de `OPPSpdf.Run` |
| `varIDproySeleccionado` | scrInicio | se pasa como `varProyIDeditado`; el editor lo deja en Blank al salir |
| `imgFullPath`, `imgFullPath2` | Timer3 (en esta pantalla) | carpeta de destino (`r`) del archivo editado |
| Variables de contexto | `Navigate` (§1.2) | ver la tabla de §1.2. `PDFIdentifier` y `rutaPdfPrev` no se pasan desde scrInicio y conservan su último valor |
| `OPPSrepositorio`, `OPPSproyectos` | SharePoint | `LookUp`, `Filter` y `Refresh` |
| `Gallery5`, `Gallery2` (scrInicio) | (nada) | `btnInicioImg_3` les hace `Reset` (el App Checker lo marca como `CrossScreenEventDependencies`) |
| `gblBiblioId`, `gblNombre` | scrEditorPdf (btnInicioPdf_3) también las deja en Blank | el editor las vuelve a calcular al cargar |

### 1.8 Etiquetas ocultas que hacen de puente para las variables de contexto

| Control | `Text` | Quién la lee |
|---|---|---|
| `Label4_2` | `=varDisplayName` | Timer3 (ruta, nombre y tipo MIME) |
| `Label4_3` | `=PDFIdentifier` | Timer3 (ruta del PDF) |
| `Label4_4` | `=PDForIMG` | Timer3, `Button1.Visible` y el último parámetro de `OPPSpdf.Run` |
| `Label10` | `=rutaPdfPrev` | Timer3 (`rutapreviapdf`) y `Button1` (`varDisplayNamePDF`) |
| `Label4`, `Prueba de ruta_1` | `=gblBiblioId` | nadie (depuración) |

---

## 2. Sistema de coordenadas

### 2.1 Tres espacios de coordenadas

| Espacio | Unidades | Rango | Dónde aparece |
|---|---|---|---|
| Pantalla | píxeles de Power Apps | el tamaño de `imgLienzo_3` | X/Y/Width/Height de los controles |
| **Lienzo** (el que se guarda) | "unidades de lienzo" = píxeles del SVG exportado | de 0 a `gblAncho` por de 0 a `gblAlto` (1600×1200 o 1224×1584) | `colFormas`, `colTrazos`, `gblRec*`, `gblP1*` y el viewBox |
| Imagen original | píxeles del archivo | la app no lo conoce | solo dentro del `<image>` de fondo, encajado con `xMidYMid meet` |

Cómo se pasa de uno a otro:
- **De pantalla a lienzo:** `k = gblRecW / imgLienzo_3.Width`, que es igual a `gblRecH / imgLienzo_3.Height` porque las proporciones coinciden.
- **De lienzo a imagen original:** se usaría la escala `m = Min(gblAncho / ancho_original, gblAlto / alto_original)`, con márgenes centrados. La app no puede calcularla (el flujo no devuelve el tamaño) y tampoco la necesita, porque lo que se exporta es el lienzo.

### 2.2 Controles del lienzo: posición y tamaño exactos (literal)

`ctnLienzoWrap_3` y `ctnLienzo_3` (L.534–560):
```yaml
- ctnLienzoWrap_3:
    Control: GroupContainer@1.5.0
    Variant: AutoLayout
    Properties:
      Fill: =RGBA(255, 255, 255, 1)
      LayoutAlignItems: =LayoutAlignItems.Stretch
      LayoutDirection: =LayoutDirection.Vertical
      LayoutGap: =8
      PaddingBottom: =10
      PaddingLeft: =10
      PaddingRight: =10
      PaddingTop: =10
      RadiusBottomLeft: =8
      RadiusBottomRight: =8
      RadiusTopLeft: =8
      RadiusTopRight: =8
    Children:
      - ctnLienzo_3:
          Control: GroupContainer@1.5.0
          Variant: ManualLayout
          Properties:
            Fill: =RGBA(58, 58, 58, 1)
            RadiusBottomLeft: =6
            RadiusBottomRight: =6
            RadiusTopLeft: =6
            RadiusTopRight: =6
          Children:
```
`imgFoto_3` (L.561–585) e `imgLienzo_3` (L.586–607):
```yaml
- imgFoto_3:
    Control: Image@2.2.3
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      Height: =imgLienzo_3.Height
      Image: |-
        =// Capa de respaldo: la imagen sola, sin anotaciones.
        // Queda debajo de imgLienzo_3 y solo se ve mientras no
        // haya recorte (con recorte no coincidiria el encuadre).
        If(
            IsBlank(gblBase64),
            "",
            If(
                gblFondoEsSvg,
                "data:image/svg+xml;utf8," & EncodeUrl(gblBase64),
                gblBase64
            )
        )
      Visible: |-
        =!IsBlank(gblBase64) &&
        gblRecX = 0 && gblRecY = 0 &&
        gblRecW = gblAncho && gblRecH = gblAlto
      Width: =imgLienzo_3.Width
      X: =imgLienzo_3.X
      Y: =imgLienzo_3.Y
- imgLienzo_3:
    Control: Image@2.2.3
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      Height: =Self.Width * gblRecH / Max(gblRecW, 1)
      Image: |-
        =// SVG compuesto = fondo + trazos + formas + rejilla + leyenda.
        // Esta es la capa que hace visibles las ediciones:
        // debe apuntar SIEMPRE a lblSvg_3.Text, nunca a gblBase64.
        If(
            IsBlank(gblBase64),
            "",
            "data:image/svg+xml;utf8," & EncodeUrl(lblSvg_3.Text)
        )
      ImagePosition: =ImagePosition.Fill
      Width: |-
        =Min(
            Parent.Width,
            Parent.Height * gblRecW / Max(gblRecH, 1)
        )
      X: =(Parent.Width - Self.Width) / 2
      Y: =(Parent.Height - Self.Height) / 2
```
`galFilas_3` y `galCeldas_3`, solo sus propiedades (L.608–651):
```yaml
- galFilas_3:
    Control: Gallery@2.15.0
    Variant: BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      DisplayMode: =If(IsBlank(gblBase64), DisplayMode.Disabled, DisplayMode.Edit)
      Height: =imgLienzo_3.Height
      Items: |-
        =Sequence(
            Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1)
        )
      ShowScrollbar: =false
      TemplateSize: |-
        =imgLienzo_3.Height /
        Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1)
      Visible: =gblHerramienta <> "pen"
      Width: =imgLienzo_3.Width
      X: =imgLienzo_3.X
      Y: =imgLienzo_3.Y
    Children:
      - galCeldas_3:
          Control: Gallery@2.15.0
          Variant: BrowseLayout_Horizontal_TwoTextOneImageVariant_ver5.0
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            Height: |-
              =imgLienzo_3.Height /
              Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1)
            Items: |-
              =With(
                  { f: ThisItem.Value },
                  ForAll(
                      Sequence(
                          Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1)
                      ),
                      { Col: ThisRecord.Value, Fil: f }
                  )
              )
            ShowScrollbar: =false
            TemplateSize: |-
              =imgLienzo_3.Width /
              Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1)
            Width: =imgLienzo_3.Width
          Children:
```
`penTrazos_3` y `lblSinImagen_3` (L.855–883):
```yaml
- penTrazos_3:
    Control: PenInput@2.3.0
    Properties:
      BorderColor: =RGBA(255, 255, 255, 0.6)
      BorderThickness: =1
      Color: =ColorValue(gblColor)
      Height: =imgLienzo_3.Height
      ShowControls: =false
      Size: =gblGrosor
      Visible: =gblHerramienta = "pen" && !IsBlank(gblBase64)
      Width: =imgLienzo_3.Width
      X: =imgLienzo_3.X
      Y: =imgLienzo_3.Y
- lblSinImagen_3:
    Control: Label@2.5.1
    Properties:
      Align: =Align.Center
      Color: =RGBA(12, 59, 94, 1)
      Font: =Font.'Segoe UI'
      FontWeight: =FontWeight.Semibold
      Height: =60
      Size: =14
      Text: |-
        ="La imagen del proyecto está siendo procesada." &
        Char(10) &
        "Por favor, espere mientras finaliza la carga."
      Visible: =IsBlank(gblBase64)
      Width: =Parent.Width
      Y: =(Parent.Height - Self.Height) / 2
```

Resumen (nc y nf se explican en §2.3):

| Control | X | Y | Width | Height | Visible |
|---|---|---|---|---|---|
| `imgLienzo_3` | `(Parent.Width - Self.Width) / 2` | `(Parent.Height - Self.Height) / 2` | `Min(Parent.Width, Parent.Height * gblRecW / Max(gblRecH, 1))` | `Self.Width * gblRecH / Max(gblRecW, 1)` | siempre (con `Image` = "" si no hay imagen) |
| `imgFoto_3` | `imgLienzo_3.X` | `imgLienzo_3.Y` | `imgLienzo_3.Width` | `imgLienzo_3.Height` | imagen cargada y sin recorte |
| `galFilas_3` | `imgLienzo_3.X` | `imgLienzo_3.Y` | `imgLienzo_3.Width` | `imgLienzo_3.Height` | `gblHerramienta <> "pen"` |
| `galCeldas_3` | 0 | 0 | `imgLienzo_3.Width` | `imgLienzo_3.Height / nf` | la de su galería |
| `btnCelda_3` | 0 | 0 | `imgLienzo_3.Width / nc` | `imgLienzo_3.Height / nf` | la de su galería |
| `penTrazos_3` | `imgLienzo_3.X` | `imgLienzo_3.Y` | `imgLienzo_3.Width` | `imgLienzo_3.Height` | `gblHerramienta = "pen" && !IsBlank(gblBase64)` |
| `lblSinImagen_3` | 0 | `(Parent.Height - Self.Height) / 2` | `Parent.Width` | 60 | `IsBlank(gblBase64)` |

- `imgLienzo_3` mantiene exactamente la proporción `gblRecW : gblRecH` y se centra en `ctnLienzo_3`. Los demás controles copian su posición y tamaño.
- Las dos galerías tienen `TemplatePadding = 0` (comprobado en el .msapp). Por eso nf filas por `TemplateSize` dan justo el alto de la imagen, y la rejilla la cubre sin desfasarse.
- La rejilla dibujada en el SVG y la rejilla de botones usan los mismos nc y nf.

### 2.3 Rejilla de clics: cómo un clic se convierte en coordenadas

**Definiciones.** Estas fórmulas se repiten tal cual en 10 sitios: `galFilas_3.Items`, `galFilas_3.TemplateSize`, `galCeldas_3.Height`, `galCeldas_3.Items`, `galCeldas_3.TemplateSize`, `btnCelda_3.Height`, `btnCelda_3.Width`, `btnCelda_3.OnSelect`, `lblSvg_3.Text` (rejilla) y `lblRejilla_3.Text`.
- `nc = Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1)` (columnas)
- `nf = Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1)` (filas)
- `gblCelda` vale 20, 30 o 40 px de pantalla (se elige en `galPrecision_3`). La celda real en pantalla mide `imgLienzo_3.Width / nc`, que es igual o algo mayor que `gblCelda`.

`btnCelda_3` completo (L.652–854, literal):
```yaml
- btnCelda_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      BorderThickness: =0
      Color: =RGBA(0, 0, 0, 0)
      Fill: =RGBA(0, 0, 0, 0)
      Height: |-
        =imgLienzo_3.Height /
        Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1)
      HoverFill: =RGBA(255, 255, 255, 0.25)
      OnSelect: |-
        =With(
            {
                nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),
                nf: Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1),
                col: ThisItem.Col - 1,
                fil: ThisItem.Fil - 1
            },
            Set(gblCW, imgLienzo_3.Width / nc);
            Set(gblCH, imgLienzo_3.Height / nf);
            Set(
                gblDiag,
                "col " & col & " fila " & fil &
                " | celda real " & Round(imgLienzo_3.Width / nc, 2) &
                " x " & Round(imgLienzo_3.Height / nf, 2) &
                " px | TW " & Round(Parent.TemplateWidth, 2) &
                " TH " & Round(Parent.TemplateHeight, 2) &
                " | lienzo " & Round(imgLienzo_3.Width, 0) & " x " &
                Round(imgLienzo_3.Height, 0) &
                " | rejilla " & nc & " x " & nf
            );
            With(
                {
                    // Centro de la celda tocada. Es el punto
                    // correcto para lo que es un marcador:
                    // texto, numero, simbolo, y los extremos
                    // de una linea o una flecha.
                    px: gblRecX + (col + 0.5) * gblRecW / nc,
                    py: gblRecY + (fil + 0.5) * gblRecH / nf,

                    // Esquinas EXTERIORES del bloque de celdas
                    // que va desde la primera tocada hasta
                    // esta. Es lo que hay que usar en las
                    // formas de area (rectangulo, elipse) y en
                    // el recorte.
                    //
                    // Antes iban de centro a centro: la esquina
                    // superior izquierda caia media celda mas
                    // abajo y mas a la derecha de donde se
                    // habia empezado, y la figura salia una
                    // celda mas pequena que la seleccion. Media
                    // celda son unos 20 px de imagen, siempre
                    // en la misma diagonal: ese era el
                    // corrimiento hacia abajo y a la derecha.
                    sx1: gblRecX +
                         Min(gblP1Col, col) * gblRecW / nc,
                    sx2: gblRecX +
                         (Max(gblP1Col, col) + 1) * gblRecW / nc,
                    sy1: gblRecY +
                         Min(gblP1Fil, fil) * gblRecH / nf,
                    sy2: gblRecY +
                         (Max(gblP1Fil, fil) + 1) * gblRecH / nf
                },
            Switch(
            true,

            gblHerramienta = "text",
            Set(gblContador, gblContador + 1);
            Collect(
                colFormas,
                {
                    Id: gblContador, Tipo: "text",
                    X: px, Y: py, W: 0, H: 0,
                    Color: gblColor, Grosor: gblGrosor,
                    Opacidad: gblOpacidad,
                    Texto: txtTexto_3.Text, Num: 0, Tam: gblTam
                }
            );
            Set(gblSel, gblContador);
            Set(gblPulso, true);
            Set(gblPulso, false),

            gblHerramienta = "number",
            Set(gblContador, gblContador + 1);
            Set(gblNumero, gblNumero + 1);
            Collect(
                colFormas,
                {
                    Id: gblContador, Tipo: "number",
                    X: px, Y: py, W: 0, H: 0,
                    Color: gblColor, Grosor: gblGrosor,
                    Opacidad: gblOpacidad,
                    Texto: "", Num: gblNumero, Tam: gblTam
                }
            );
            Set(gblSel, gblContador);
            Set(gblPulso, true);
            Set(gblPulso, false),

            // Simbolos: un solo toque. Nacen del tamano de
            // una celda de la rejilla y guardan su nombre
            // en Texto para que la leyenda lo lea.
            // X e Y son el CENTRO del simbolo.
            gblHerramienta in [
                "lector", "contacto", "camara", "camaraI",
                "teclado", "sirena", "presencia"
            ],
            Set(gblContador, gblContador + 1);
            Collect(
                colFormas,
                {
                    Id: gblContador,
                    Tipo: gblHerramienta,
                    X: px, Y: py,
                    W: Round(gblRecW / nc, 0),
                    H: Round(gblRecH / nf, 0),
                    Color: gblSimColor,
                    Grosor: gblGrosor,
                    Opacidad: gblOpacidad,
                    Texto: gblSimNombre,
                    Num: 0, Tam: gblTam, Ang: 0
                }
            );
            Set(gblSel, gblContador);
            Set(gblHayP1, false);
            Set(gblEstado, gblSimNombre & " colocado.");
            Set(gblPulso, true);
            Set(gblPulso, false),

            !gblHayP1,
            Set(gblP1X, px);
            Set(gblP1Y, py);
            // Se guarda tambien la CELDA, no solo el punto:
            // en el segundo toque hace falta saber de que
            // celda a que celda va la seleccion para poder
            // tomar sus esquinas exteriores.
            Set(gblP1Col, col);
            Set(gblP1Fil, fil);
            Set(gblHayP1, true);
            Set(gblEstado, "Primer punto fijado. Toca la esquina opuesta."),

            gblHerramienta = "crop",
            Set(gblRecX, sx1);
            Set(gblRecY, sy1);
            Set(gblRecW, Max(sx2 - sx1, 80));
            Set(gblRecH, Max(sy2 - sy1, 80));
            Set(gblHayP1, false);
            Set(gblEstado, "Recorte aplicado. 'Borrar todo' lo deshace."),

            true,
            Set(gblContador, gblContador + 1);
            Collect(
                colFormas,
                {
                    Id: gblContador,
                    Tipo: gblHerramienta,
                    // Rectangulo y elipse cubren el bloque de
                    // celdas completo, borde a borde. Linea y
                    // flecha van de centro a centro, que es lo
                    // que se espera de un trazo.
                    X: If(
                        gblHerramienta in ["rect", "ellipse"],
                        sx1,
                        gblP1X
                    ),
                    Y: If(
                        gblHerramienta in ["rect", "ellipse"],
                        sy1,
                        gblP1Y
                    ),
                    W: If(
                        gblHerramienta in ["rect", "ellipse"],
                        sx2 - sx1,
                        px - gblP1X
                    ),
                    H: If(
                        gblHerramienta in ["rect", "ellipse"],
                        sy2 - sy1,
                        py - gblP1Y
                    ),
                    Color: gblColor, Grosor: gblGrosor,
                    Opacidad: gblOpacidad,
                    Texto: "", Num: 0, Tam: gblTam
                }
            );
            Set(gblSel, gblContador);
            Set(gblHayP1, false);
            Set(gblEstado, "Forma " & gblContador & " creada.");
            Set(gblPulso, true);
            Set(gblPulso, false)
            )
            )
        )
      PressedFill: =RGBA(255, 255, 255, 0.45)
      RadiusBottomLeft: =0
      RadiusBottomRight: =0
      RadiusTopLeft: =0
      RadiusTopRight: =0
      Text: =""
      Width: |-
        =imgLienzo_3.Width /
        Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1)
```

**Fórmulas de conversión** (`col` y `fil` empiezan en 0):
- **Centro de la celda tocada.** Se usa para marcadores, texto, número, símbolos y los extremos de líneas y flechas: `px = gblRecX + (col + 0.5) * gblRecW / nc` y `py = gblRecY + (fil + 0.5) * gblRecH / nf`.
- **Esquinas exteriores del bloque de celdas entre P1 y P2.** Se usan para rectángulo, elipse y recorte: `sx1 = gblRecX + Min(gblP1Col, col) * gblRecW / nc` y `sx2 = gblRecX + (Max(gblP1Col, col) + 1) * gblRecW / nc`. `sy1` y `sy2` se calculan igual, con fil, nf y gblRecH.
- **Ojo:** P1 también se guarda como **número de celda** (`gblP1Col`, `gblP1Fil`). Si nc o nf cambian entre el primer y el segundo toque, `sx1` y `sy1` se calculan con los números de celda de otra rejilla. Esto pasa al cambiar `gblCelda`, al mostrar u ocultar `lblDiag_3` con "Ver cuadrícula" o al cambiar el tamaño de la ventana. Es clave para el zoom (§7).

### 2.4 Ejemplo con números (ventana de 1366×768 sin cuadrícula; cálculo, no medición)

| Ruta | Lienzo | `imgLienzo_3` (px) | nc × nf | Celda en pantalla | Celda en lienzo | k (lienzo por px) | Símbolo nuevo (W×H) |
|---|---|---|---|---|---|---|---|
| Imagen | 1600×1200 | 638 × 478,5 | 31 × 23 | 20,6 × 20,8 | 51,6 × 52,2 | 2,51 | 52 × 52 |
| PDF | 1224×1584 | 450,5 × 583 | 22 × 29 | 20,5 × 20,1 | 55,6 × 54,6 | 2,72 | 56 × 55 |

El SVG real (§3.5, ruta PDF) tiene símbolos de 52 unidades (`points='0,-26 26,26 -26,26'`, `r='26'`). Encaja con una ventana algo mayor, con nc ≈ 24 y nf ≈ 31.

### 2.5 Estructura de `colFormas`

Se crea en OnVisible (L.90–108) con las columnas `Id, Tipo, X, Y, W, H, Color, Grosor, Opacidad, Texto, Num, Tam, Ang`.

| Columna | Tipo de dato | Significado | Quién la escribe |
|---|---|---|---|
| `Id` | número | correlativo `gblContador` | `btnCelda_3` (Collect) |
| `Tipo` | texto | `rect`, `ellipse`, `line`, `arrow`, `text`, `number` o el código de un símbolo (`lector`, `contacto`, `camara`, `camaraI`, `teclado`, `sirena`, `presencia`) | `btnCelda_3` |
| `X`, `Y` | número (lienzo) | rect y ellipse: esquina superior izquierda (`sx1`, `sy1`). line y arrow: punto de inicio (centro de P1). text: punto de anclaje del texto (centro de la celda). number y símbolos: **centro** | `btnCelda_3`; `sldX_3` y `sldY_3` (Patch) |
| `W`, `H` | número (lienzo; puede ser negativo) | rect y ellipse: tamaño. line y arrow: distancia hasta el punto final (`px - gblP1X`). text y number: 0. Símbolos: tamaño (una celda al crearse) | `btnCelda_3`; `sldW_3` y `sldH_3`; `sldSimTam_3` (W y H a la vez) |
| `Color` | texto "#RRGGBB" | `gblColor` (formas) o `gblSimColor` (símbolos) | `btnCelda_3`; `rectColor_3` (Patch a la forma seleccionada, sea del tipo que sea) |
| `Grosor` | número | ancho del trazo en rect, ellipse, line y arrow, y escala de la punta de flecha. Los símbolos no lo usan al dibujarse | `btnCelda_3`; `sldGrosor_3` |
| `Opacidad` | número de 10 a 100 | se convierte en `op` (`stroke-opacity` / `fill-opacity`) | `btnCelda_3`; `sldOpacidad_3` |
| `Texto` | texto | text: el texto. **Símbolos: el nombre para la leyenda (copia de `Nom`)**. Resto: "" | `btnCelda_3`; `txtTexto_3.OnChange` |
| `Num` | número | número correlativo (`gblNumero`) de las formas number | `btnCelda_3` |
| `Tam` | número | tamaño de letra de text y number (el radio del círculo es `rn = Tam / 1.6`) | `btnCelda_3`; `sldTam_3` |
| `Ang` | número (grados) | giro de `camara`, `camaraI` y `sirena`. Los registros de text, number y formas no la llevan (queda en blanco y se usa `Coalesce(..., 0)`) | `btnCelda_3` (en símbolos, 0); `sldRot_3` |

Quién borra registros:
- `icoBorrarForma_3` (`Remove(colFormas, ThisItem)`), aunque el icono mide 1 px de ancho.
- `btnDeshacer_3`, en una rama que nunca se alcanza (§4.5).
- `btnLimpiar_3` y `Timer3.OnTimerEnd` (`Clear`).

### 2.6 Estructura de `colTrazos`

Se crea en OnVisible (L.113): `{ Id: 0, Uri: "", RX: 0, RY: 0, RW: 0, RH: 0 }`.

| Columna | Significado |
|---|---|
| `Id` | `CountRows(colTrazos) + 1` (puede repetirse después de borrar) |
| `Uri` | `Mid(JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData), 2, Len - 2)`, es decir, un data URI PNG de TODO el PenInput. **Queda en "" si el lápiz estaba vacío** (comprobado: hay 2 capas `xlink:href=''` en el SVG real) |
| `RX, RY, RW, RH` | la ventana `gblRec*` vigente al fijar. El PNG se estira (`preserveAspectRatio='none'`) para ocupar esa caja en unidades de lienzo |

- **Quién agrega trazos** (el mismo `Collect` está copiado 4 veces):
  - `btnDeshacer_3`, que luego lo quita;
  - `btnFijarTrazos_3`;
  - `btnGuardarEdicion_3`, solo si la herramienta es "pen";
  - `btnHerramienta_3`, al elegir cualquier herramienta distinta de "pen".
- **Quién la vacía:** `btnLimpiar_3`, OnVisible y `Timer3.OnTimerEnd`.

### 2.7 Estructura de `colEditadas`

Se crea en OnVisible (L.115–122) **solo si está vacía**: `{ Nombre: "", Uri: "", Svg: "", Formas: "", Cuando: Now() }`.

| Columna | Valor (en `btnGuardarEdicion_3`) | Para qué se usa |
|---|---|---|
| `Nombre` | `gblNombre & "-" & AAAA-MM-DD-HH-MM-SS & ".svg"` | solo se muestra en `galEditadas_3` (el nombre real del archivo sale de `txtNombreDestino_2`) |
| `Uri` | `imgLienzo_3.Image` (data URI del SVG) | miniatura `imgEditada_3` |
| `Svg` | `lblSvg_3.Text` | **contenido del archivo que se envía** (`First(colEditadas).Svg`) |
| `Formas` | `JSON(colFormas, JSONFormat.Compact)` | no se usa en ningún sitio |
| `Cuando` | `Now()` | no se usa |

- Admite como mucho 1 registro: `btnGuardarEdicion_3.DisplayMode` se deshabilita cuando `CountRows(colEditadas) >= 1`.
- Se borra con `icoQuitarEditada_3`, `btnInicioImg_3`, `btnConfEnviar_2` y `Button1`.

---

## 3. Dibujo en pantalla y generación de la imagen final

### 3.1 Capas en pantalla
- **`imgFoto_3` (z1):** la imagen base sola (`gblBase64`, o el data URI del SVG de la biblioteca), con `ImagePosition.Fit`. Solo se ve si no hay recorte. Sirve de respaldo visual mientras carga el SVG completo.
- **`imgLienzo_3` (z2):** `"data:image/svg+xml;utf8," & EncodeUrl(lblSvg_3.Text)` con `ImagePosition.Fill`. **Es la capa que muestra todas las ediciones.**
- **`galFilas_3` (z3):** botones transparentes. Solo se notan al pasar el ratón (`HoverFill` blanco al 25 %) y al pulsar (`PressedFill` al 45 %); no dibujan nada.
- **`penTrazos_3` (z4):** la tinta del lápiz mientras no se ha fijado.

Ningún otro control dibuja formas: **lo que se ve en el lienzo es exactamente el SVG que se guardaría**, más la tinta del lápiz aún sin fijar.

### 3.2 `lblSvg_3` completo (L.2013–2507, literal)
```yaml
- lblSvg_3:
    Control: Label@2.5.1
    Properties:
      Height: =1
      Size: =1
      Text: |-
        =If(
            IsBlank(gblBase64),
            "",
            "<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' " &
            "width='" & Round(gblRecW, 0) & "' height='" & Round(gblRecH, 0) &
            "' viewBox='" & Round(gblRecX, 0) & " " & Round(gblRecY, 0) & " " &
            Round(gblRecW, 0) & " " & Round(gblRecH, 0) & "'>" &

            If(
                gblFondoLienzo = "none",
                "",
                "<rect x='" & Round(gblRecX, 0) & "' y='" & Round(gblRecY, 0) &
                "' width='" & Round(gblRecW, 0) & "' height='" & Round(gblRecH, 0) &
                "' fill='" & gblFondoLienzo & "'/>"
            ) &

            // ======================== FONDO ========================
            // Un unico camino para svg, png y jpg: siempre una capa
            // <image> que ocupa la caja COMPLETA del lienzo y se encaja
            // dentro con preserveAspectRatio='xMidYMid meet'. Lo que
            // sobra queda como margen (arriba y abajo, o a los lados)
            // del color de gblFondoLienzo, que se pinto justo antes.
            //
            // Antes el marcado <svg> de la biblioteca se anidaba tal
            // cual como primera capa. Un <svg> dentro de otro decide su
            // tamano con sus propios atributos width/height, o con su
            // ausencia, y cada motor lo resuelve a su manera: el visor
            // del editor lo pintaba de una forma y el que genera el
            // archivo final de otra. Las formas coincidian al dibujar y
            // salian corridas en el resultado. Metido en <image> el
            // encaje esta definido igual en todos los motores, y ya no
            // hace falta adivinar el tamano original del archivo.
            //
            // El marcado <svg> se pasa como data URI codificado. Sin
            // EncodeUrl romperia el atributo xlink:href (ese era el
            // motivo por el que se habia optado por anidarlo).
            "<image x='0' y='0' width='" & Round(gblAncho, 0) &
            "' height='" & Round(gblAlto, 0) &
            "' preserveAspectRatio='xMidYMid meet' xlink:href='" &
            If(
                gblFondoEsSvg,
                "data:image/svg+xml;utf8," & EncodeUrl(gblBase64),
                gblBase64
            ) &
            "'/>" &

            If(
                !gblHayP1,
                "",
                With(
                    {
                        mx: Round(gblP1X, 0),
                        my: Round(gblP1Y, 0),
                        mr: Round(Max(gblRecW, gblRecH) / 60, 0),
                        mg: Max(Round(Max(gblRecW, gblRecH) / 400, 0), 1)
                    },
                    "<circle cx='" & mx & "' cy='" & my & "' r='" & mr &
                    "' fill='none' stroke='#00E5FF' stroke-width='" & mg & "'/>" &
                    "<line x1='" & (mx - mr) & "' y1='" & my & "' x2='" & (mx + mr) &
                    "' y2='" & my & "' stroke='#00E5FF' stroke-width='" & mg & "'/>" &
                    "<line x1='" & mx & "' y1='" & (my - mr) & "' x2='" & mx &
                    "' y2='" & (my + mr) & "' stroke='#00E5FF' stroke-width='" & mg & "'/>"
                )
            ) &

            Concat(
                colTrazos,
                // Cada trazo se repinta en la ventana que estaba activa
                // al capturarlo. Los trazos antiguos (sin RW/RH) caen al
                // lienzo completo, que es donde se tomaron.
                With(
                    {
                        tx: If(ThisRecord.RW > 0, ThisRecord.RX, 0),
                        ty: If(ThisRecord.RW > 0, ThisRecord.RY, 0),
                        tw: If(ThisRecord.RW > 0, ThisRecord.RW, gblAncho),
                        th: If(ThisRecord.RH > 0, ThisRecord.RH, gblAlto),
                        u:  ThisRecord.Uri
                    },
                    "<image x='" & Round(tx, 0) & "' y='" & Round(ty, 0) &
                    "' width='" & Round(tw, 0) & "' height='" & Round(th, 0) &
                    "' preserveAspectRatio='none' xlink:href='" & u & "'/>"
                ),
                ""
            ) &

            Concat(
                colFormas,
                With(
                    {
                        tp: ThisRecord.Tipo,
                        tx: ThisRecord.Texto,
                        nu: ThisRecord.Num,
                        col: ThisRecord.Color,
                        x1: Round(ThisRecord.X, 0),
                        y1: Round(ThisRecord.Y, 0),
                        x2: Round(ThisRecord.X + ThisRecord.W, 0),
                        y2: Round(ThisRecord.Y + ThisRecord.H, 0),
                        rx: Round(Min(ThisRecord.X, ThisRecord.X + ThisRecord.W), 0),
                        ry: Round(Min(ThisRecord.Y, ThisRecord.Y + ThisRecord.H), 0),
                        rw: Round(Abs(ThisRecord.W), 0),
                        rh: Round(Abs(ThisRecord.H), 0),
                        cx: Round(ThisRecord.X + ThisRecord.W / 2, 0),
                        cy: Round(ThisRecord.Y + ThisRecord.H / 2, 0),
                        ax: Round(Abs(ThisRecord.W) / 2, 0),
                        ay: Round(Abs(ThisRecord.H) / 2, 0),
                        gr: Round(ThisRecord.Grosor, 0),
                        tm: Round(ThisRecord.Tam, 0),
                        rn: Round(ThisRecord.Tam / 1.6, 0),
                        ang: Round(Degrees(Atan2(ThisRecord.W, ThisRecord.H)), 0),
                        esc: Round(Max(ThisRecord.Grosor, 2) / 2, 0),
                        // --- valores para los simbolos (X e Y son su centro) ---
                        s: Round(Max(Abs(ThisRecord.W), 4), 0),
                        sh: Round(Max(Abs(ThisRecord.H), 4), 0),
                        rot: Round(Coalesce(ThisRecord.Ang, 0), 0),
                        bw: Max(Round(Max(Abs(ThisRecord.W), 8) / 12, 0), 1),
                        op: If(
                            ThisRecord.Opacidad >= 100,
                            "1",
                            "0." & Right("00" & Round(ThisRecord.Opacidad, 0), 2)
                        )
                    },
                    Switch(
                        tp,

                        "rect",
                        "<rect x='" & rx & "' y='" & ry & "' width='" & rw & "' height='" & rh &
                        "' fill='none' stroke='" & col & "' stroke-width='" & gr &
                        "' stroke-opacity='" & op & "'/>",

                        "ellipse",
                        "<ellipse cx='" & cx & "' cy='" & cy & "' rx='" & ax & "' ry='" & ay &
                        "' fill='none' stroke='" & col & "' stroke-width='" & gr &
                        "' stroke-opacity='" & op & "'/>",

                        "line",
                        "<line x1='" & x1 & "' y1='" & y1 & "' x2='" & x2 & "' y2='" & y2 &
                        "' stroke='" & col & "' stroke-width='" & gr &
                        "' stroke-linecap='round' stroke-opacity='" & op & "'/>",

                        "arrow",
                        "<line x1='" & x1 & "' y1='" & y1 & "' x2='" & x2 & "' y2='" & y2 &
                        "' stroke='" & col & "' stroke-width='" & gr &
                        "' stroke-linecap='round' stroke-opacity='" & op & "'/>" &
                        "<polygon points='0,-3 6,0 0,3' fill='" & col &
                        "' fill-opacity='" & op & "' transform='translate(" & x2 & "," & y2 &
                        ") rotate(" & ang & ") scale(" & esc & ")'/>",

                        "text",
                        "<text x='" & x1 & "' y='" & y1 &
                        "' font-family='Segoe UI, Arial, sans-serif' font-size='" & tm &
                        "' font-weight='bold' fill='" & col & "' fill-opacity='" & op &
                        "' dominant-baseline='central'>" & EncodeHTML(tx) & "</text>",

                        "number",
                        "<circle cx='" & x1 & "' cy='" & y1 & "' r='" & rn & "' fill='" & col &
                        "' fill-opacity='" & op & "' stroke='#FFFFFF' stroke-width='3'/>" &
                        "<text x='" & x1 & "' y='" & y1 &
                        "' font-family='Segoe UI, Arial, sans-serif' font-size='" & tm &
                        "' font-weight='bold' fill='#FFFFFF' text-anchor='middle'" &
                        " dominant-baseline='central'>" & nu & "</text>",

                        // ---------------- Simbolos ----------------
                        // Todos se dibujan centrados en (X, Y) y con el borde negro
                        // proporcional al tamano, para que se vean igual de bien
                        // en una celda de rejilla que agrandados.

                        "lector",
                        "<rect x='" & Round(ThisRecord.x1 - s / 2, 0) &
                        "' y='" & Round(ThisRecord.y1 - sh / 2, 0) &
                        "' width='" & s & "' height='" & sh &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw & "'/>",

                        "contacto",
                        "<rect x='" & Round(ThisRecord.x1 - s / 2, 0) &
                        "' y='" & Round(ThisRecord.y1 - sh / 2, 0) &
                        "' width='" & s & "' height='" & sh &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw & "'/>",

                        "camara",
                        "<polygon points='0," & Round(-sh / 2, 0) & " " &
                        Round(s / 2, 0) & "," & Round(sh / 2, 0) & " " &
                        Round(-s / 2, 0) & "," & Round(sh / 2, 0) &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw &
                        "' transform='translate(" & x1 & "," & y1 &
                        ") rotate(" & rot & ")'/>",

                        // Mismo triangulo que "camara". Se distingue por
                        // el color, que viene de Col en galSimbolos_3.
                        "camaraI",
                        "<polygon points='0," & Round(-sh / 2, 0) & " " &
                        Round(s / 2, 0) & "," & Round(sh / 2, 0) & " " &
                        Round(-s / 2, 0) & "," & Round(sh / 2, 0) &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw &
                        "' transform='translate(" & x1 & "," & y1 &
                        ") rotate(" & rot & ")'/>",

                        "teclado",
                        "<circle cx='" & x1 & "' cy='" & y1 & "' r='" & Round(s / 2, 0) &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw & "'/>",

                        "sirena",
                        // Estrella de 5 puntas: 10 vertices alternando radio
                        // exterior (s/2) e interior (19 % de s).
                        "<polygon points='" &
                        Concat(
                            Sequence(10, 0),
                            With(
                                {
                                    a: Radians(-90 + ThisRecord.Value * 36 + rot),
                                    rr: If(
                                        Mod(ThisRecord.Value, 2) = 0,
                                        s / 2,
                                        s * 19 / 100
                                    )
                                },
                                Round(x1 + rr * Cos(a), 0) & "," &
                                Round(y1 + rr * Sin(a), 0)
                            ),
                            " "
                        ) &
                        "' fill='" & col & "' fill-opacity='" & op &
                        "' stroke='#000000' stroke-width='" & bw & "'/>",

                        "presencia",
                        // Anillo: el centro queda transparente porque el color
                        // se pinta como TRAZO de un circulo intermedio, no como
                        // relleno. Los dos bordes negros son otros dos circulos.
                        With(
                            { ro: Round(s / 2, 0), ri: Round(s / 4, 0) },
                            "<circle cx='" & x1 & "' cy='" & y1 &
                            "' r='" & Round((ro + ri) / 2, 0) &
                            "' fill='none' stroke='" & col &
                            "' stroke-opacity='" & op &
                            "' stroke-width='" & Max(ro - ri, 1) & "'/>" &
                            "<circle cx='" & x1 & "' cy='" & y1 & "' r='" & ro &
                            "' fill='none' stroke='#000000' stroke-width='" & bw & "'/>" &
                            "<circle cx='" & x1 & "' cy='" & y1 & "' r='" & ri &
                            "' fill='none' stroke='#000000' stroke-width='" & bw & "'/>"
                        ),

                        ""
                    )
                ),
                ""
            ) &

            If(
                !gblVerRejilla,
                "",
                With(
                    {
                        nc: Max(RoundDown(imgLienzo_3.Width / gblCelda, 0), 1),
                        nf: Max(RoundDown(imgLienzo_3.Height / gblCelda, 0), 1),
                        gl: Max(Round(gblRecW / Max(imgLienzo_3.Width, 1), 0), 1)
                    },
                    Concat(
                        Sequence(nc + 1, 0),
                        "<line x1='" & Round(gblRecX + Value * gblRecW / nc, 0) &
                        "' y1='" & Round(gblRecY, 0) &
                        "' x2='" & Round(gblRecX + Value * gblRecW / nc, 0) &
                        "' y2='" & Round(gblRecY + gblRecH, 0) &
                        "' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='" & gl & "'/>",
                        ""
                    ) &
                    Concat(
                        Sequence(nf + 1, 0),
                        "<line x1='" & Round(gblRecX, 0) &
                        "' y1='" & Round(gblRecY + Value * gblRecH / nf, 0) &
                        "' x2='" & Round(gblRecX + gblRecW, 0) &
                        "' y2='" & Round(gblRecY + Value * gblRecH / nf, 0) &
                        "' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='" & gl & "'/>",
                        ""
                    )
                )
            ) &

            // ======================= LEYENDA =======================
            // Una fila por tipo de simbolo colocado. El nombre sale de la
            // columna Texto de la primera forma de ese tipo.
            // Todas las medidas se calculan sobre gblRecW, es decir sobre el
            // ancho de lo que se esta mostrando: asi la leyenda ocupa siempre
            // la misma proporcion y se ve del mismo tamano en pantalla, sea la
            // imagen de 800 o de 4000 px, y no cambia si agrandas los simbolos.
            If(
                !gblVerLeyenda,
                "",
                With(
                    {
                        sim: Distinct(
                            Filter(
                                colFormas,
                                Tipo in [
                                    "lector", "contacto", "camara", "camaraI",
                                    "teclado", "sirena", "presencia"
                                ]
                            ),
                            Tipo
                        )
                    },
                    If(
                        CountRows(sim) = 0,
                        "",
                        With(
                            {
                                n: CountRows(sim),
                                fh: Max(Round(gblRecW * gblLeyTam / 3000, 0), 10),
                                pd: Max(Round(gblRecW * gblLeyTam / 12000, 0), 3),
                                bl: Max(Round(gblRecW / 900, 0), 1)
                            },
                            With(
                                {
                                    fs: Max(Round(fh * 58 / 100, 0), 7),
                                    ic: Max(Round(fh * 68 / 100, 0), 8),
                                    lh: n * fh + pd * 2,
                                    largo: Max(
                                        sim,
                                        Len(
                                            LookUp(
                                                colFormas,
                                                Tipo = ThisRecord.Tipo,
                                                Texto
                                            )
                                        )
                                    )
                                },
                                With(
                                    {
                                        lw: pd * 3 + ic +
                                            Round(largo * fs * 56 / 100, 0)
                                    },
                                    With(
                                        {
                                            lx: If(
                                                gblLeyEsquina = "ID" ||
                                                gblLeyEsquina = "SD",
                                                Round(gblRecX + gblRecW - lw - pd, 0),
                                                Round(gblRecX + pd, 0)
                                            ),
                                            ly: If(
                                                gblLeyEsquina = "SI" ||
                                                gblLeyEsquina = "SD",
                                                Round(gblRecY + pd, 0),
                                                Round(gblRecY + gblRecH - lh - pd, 0)
                                            )
                                        },
                                        "<rect x='" & lx & "' y='" & ly &
                                        "' width='" & lw+15 & "' height='" & lh &
                                        "' rx='" & pd &
                                        "' fill='#FFFFFF' fill-opacity='0.60'" &
                                        " stroke='#000000' stroke-width='" & bl+2 & "'/>" &
                                        Concat(
                                            Sequence(n, 0),
                                            With(
                                                {
                                                    cod: Index(sim, ThisRecord.Value + 1).Value,
                                                    iy: ly + pd +
                                                        Round(
                                                            ThisRecord.Value * fh + fh / 2,
                                                            0
                                                        ),
                                                    icx: lx + pd + Round(ic / 2, 0),
                                                    h: Round(ic / 2, 0),
                                                    b: Max(Round(ic / 12, 0), 1)
                                                },
                                                With(
                                                    {
                                                        cc: LookUp(
                                                            colFormas,
                                                            Tipo = cod,
                                                            Color
                                                        ),
                                                        nm: LookUp(
                                                            colFormas,
                                                            Tipo = cod,
                                                            Texto
                                                        )
                                                    },
                                                    Switch(
                                                        cod,

                                                        "lector",
                                                        "<rect x='" & (icx - h) &
                                                        "' y='" & (iy - h) &
                                                        "' width='" & (h * 2) &
                                                        "' height='" & (h * 2) &
                                                        "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "contacto",
                                                        "<rect x='" & (icx - h) &
                                                        "' y='" & (iy - h) &
                                                        "' width='" & (h * 2) &
                                                        "' height='" & (h * 2) &
                                                        "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "camara",
                                                        "<polygon points='" & icx & "," &
                                                        (iy - h) & " " & (icx + h) & "," &
                                                        (iy + h) & " " & (icx - h) & "," &
                                                        (iy + h) & "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "camaraI",
                                                        "<polygon points='" & icx & "," &
                                                        (iy - h) & " " & (icx + h) & "," &
                                                        (iy + h) & " " & (icx - h) & "," &
                                                        (iy + h) & "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "teclado",
                                                        "<circle cx='" & icx & "' cy='" & iy &
                                                        "' r='" & h & "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "sirena",
                                                        "<polygon points='" &
                                                        Concat(
                                                            Sequence(10, 0),
                                                            With(
                                                                {
                                                                    a: Radians(
                                                                        -90 +
                                                                        ThisRecord.Value * 36
                                                                    ),
                                                                    rr: If(
                                                                        Mod(ThisRecord.Value, 2) = 0,
                                                                        h,
                                                                        h * 38 / 100
                                                                    )
                                                                },
                                                                Round(icx + rr * Cos(a), 0) &
                                                                "," &
                                                                Round(iy + rr * Sin(a), 0)
                                                            ),
                                                            " "
                                                        ) & "' fill='" & cc &
                                                        "' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        "presencia",
                                                        "<circle cx='" & icx & "' cy='" & iy &
                                                        "' r='" & Round(h * 3 / 4, 0) &
                                                        "' fill='none' stroke='" & cc &
                                                        "' stroke-width='" &
                                                        Max(Round(h / 2, 0), 1) & "'/>" &
                                                        "<circle cx='" & icx & "' cy='" & iy &
                                                        "' r='" & h &
                                                        "' fill='none' stroke='#000000' stroke-width='" &
                                                        b & "'/>" &
                                                        "<circle cx='" & icx & "' cy='" & iy &
                                                        "' r='" & Round(h / 2, 0) &
                                                        "' fill='none' stroke='#000000' stroke-width='" &
                                                        b & "'/>",

                                                        ""
                                                    ) &
                                                    "<text x='" & (lx + pd * 2 + ic) &
                                                    "' y='" & iy &
                                                    "' font-family='Segoe UI, Arial, sans-serif'" &
                                                    " font-size='" & fs &
                                                    "' fill='#000000' dominant-baseline='central'>" &
                                                    EncodeHTML(nm) & "</text>"
                                                )
                                            ),
                                            ""
                                        )
                                    )
                                )
                            )
                        )
                    )
                )
            ) &

            "</svg>"
        )
      Visible: =false
      Width: =1
```

Orden de las capas dentro del SVG:
1. `<rect>` de fondo con el color `gblFondoLienzo`, del tamaño de la ventana.
2. `<image>` de fondo, a lienzo completo y con `meet`.
3. Cruz cian de P1 (si `gblHayP1`).
4. Trazos (`colTrazos`).
5. Formas y símbolos (`colFormas`, en el orden en que se crearon).
6. Rejilla cian (si `gblVerRejilla`).
7. Leyenda (si `gblVerLeyenda` y hay símbolos).

### 3.3 viewBox y escalas
- **Elemento raíz:** `width = Round(gblRecW)`, `height = Round(gblRecH)` y `viewBox = "Round(gblRecX) Round(gblRecY) Round(gblRecW) Round(gblRecH)"`.
  - Por eso 1 unidad de lienzo equivale a 1 px del archivo exportado.
  - Recortar consiste solo en mover y achicar la ventana del viewBox. Las formas siguen en coordenadas absolutas del lienzo; lo que cae fuera de la ventana no se ve ni se exporta.
- **Fondo:** ocupa siempre de `0,0` a `gblAncho×gblAlto`, con `preserveAspectRatio='xMidYMid meet'`. Los márgenes (arriba y abajo, o a los lados) quedan del color `gblFondoLienzo`.
- **En pantalla:** `imgLienzo_3` reduce ese SVG por un factor `1/k` (k ≈ 2,5 a 2,7 en 1366×768). Por eso los símbolos de 52 unidades se ven de unos 20 px.
- **Lo único de `lblSvg_3` que depende del tamaño en pantalla es la rejilla** (`nc`, `nf` y `gl` usan `imgLienzo_3.Width/Height`). La cruz de P1 (`Max(gblRecW, gblRecH) / 60`) y la leyenda (`gblRecW * gblLeyTam / 3000`, etc.) dependen solo de `gblRec*`. Esto define qué hay que tocar para que el zoom no altere el archivo (§7).

### 3.4 Guardar y enviar

**`btnFijarTrazos_3` (L.1027–1056, literal).** Solo está habilitado con la herramienta "pen":
```yaml
- btnFijarTrazos_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(0, 62, 108, 1)
      DisplayMode: =If(gblHerramienta = "pen", DisplayMode.Edit, DisplayMode.Disabled)
      Fill: =RGBA(255, 255, 255, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      OnSelect: |-
        =Collect(
            colTrazos,
            {
                Id: CountRows(colTrazos) + 1,
                Uri: With(
                    { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                    Mid(j, 2, Len(j) - 2)
                ),
                RX: gblRecX, RY: gblRecY,
                RW: gblRecW, RH: gblRecH
            }
        );
        Reset(penTrazos_3);
        Set(gblEstado, "Trazos fijados como capa.")
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Fijar trazos"
```
**`btnGuardarEdicion_3` (L.1057–1115, literal).** Fija los trazos si la herramienta es "pen" y guarda una copia del SVG:
```yaml
- btnGuardarEdicion_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(0, 62, 108, 1)
      DisplayMode: |-
        =If(
            IsBlank(gblBase64) || CountRows(colEditadas) >= 1,
            DisplayMode.Disabled,
            DisplayMode.Edit
        )
      Fill: =RGBA(255, 255, 255, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      OnSelect: |
        =//guardado de trazos
        If(btnFijarTrazos_3.DisplayMode=DisplayMode.Edit,Collect(
            colTrazos,
            {
                Id: CountRows(colTrazos) + 1,
                Uri: With(
                    { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                    Mid(j, 2, Len(j) - 2)
                ),
                RX: gblRecX, RY: gblRecY,
                RW: gblRecW, RH: gblRecH
            }
        );
        Reset(penTrazos_3););
        //guardado
        Collect(
            colEditadas,
            {
                Nombre:
        gblNombre & "-" &
        Year(Now()) & "-" &
        Text(Month(Now()), "00") & "-" &
        Text(Day(Now()), "00") & "-" &
        Text(Hour(Now()), "00") & "-" &
        Text(Minute(Now()), "00") & "-" &
        Text(Second(Now()), "00") &
        ".svg",
                Uri: imgLienzo_3.Image,
                Svg: lblSvg_3.Text,
                Formas: JSON(colFormas, JSONFormat.Compact),
                Cuando: Now()
            }
        );
        Set(
            gblEstado,
            "Guardadas " & CountRows(colEditadas) &
            " de 2. Pulsa 'Enviar a OPPSpdf' cuando termines."
        );
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Guardar edición (" & CountRows(colEditadas) & "/1)"
```
**`btnEnviarPdf_3` (L.1116–1139, literal).** Abre la confirmación:
```yaml
- btnEnviarPdf_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(255, 255, 255, 1)
      DisplayMode: =If(CountRows(colEditadas) >= 1, DisplayMode.Edit, DisplayMode.Disabled)
      Fill: =RGBA(0, 62, 108, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      HoverFill: =RGBA(16, 110, 190, 1)
      OnSelect: |-
        =If(
            CountRows(galEditadas_3.AllItems) > 1 ,
            Set(varAviso, true),
            Set(gblConfirmar, true)
        );

        Reset(txtNombreDestino_2)
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Enviar a OPPSpdf"
```
Como solo puede haber 1 edición, `CountRows(galEditadas_3.AllItems) > 1` nunca se cumple. Por eso siempre abre `ctnConfirmar_2` (`gblConfirmar = true`), y la rama de `varAviso` / `ctnAvisoCreacion` prácticamente nunca se alcanza.

**`btnConfEnviar_2.OnSelect`, botón "Enviar" (L.1879, decodificado, literal):**
```powerfx
=Set(varEditarRechazado,false);
Set(verContainerAttchments,false);

If(
    IsBlank(txtNombreDestino_2.Text) || IsBlank(Trim(txtNombreDestino_2.Text)),
    Notify(
        "Favor de completar/corregir el campo del Nombre del archivo",
        NotificationType.Error
    ),
    
    Set(varNombreEnviada,galEditadas_3);

    With(
        {
            b: With(
                { n: Trim(txtNombreDestino_2.Text) },
                If(
                    IsBlank(n),
                    gblNombre,
                    If(
                        EndsWith(Lower(n), ".svg"),
                        Left(n, Len(n) - 4),
                        n
                    )
                )
            ),
            r: Left(
                imgFullPath2,
                Len(imgFullPath2) - Len(Last(Split(imgFullPath2, "/")).Value)
            )
        },

        If(
            CountRows(
                Filter(
                    OPPSrepositorio,
                    ProyID.Value = varProyIDeditado &&
                    Lower('File name with extension') =
                    Lower(
                        b & If(varEdición=true,".svg","_img.svg")
                    )
                )
            ) > 0,

            Notify(
                "Ya existe un archivo con ese nombre. Debe cambiar el nombre antes de continuar.",
                NotificationType.Error
            ),

            OPPSpdf.Run(
                b & If(varEdición=true,".svg","_img.svg"),
                First(colEditadas).Svg,
                If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                r,
                varProyIDeditado,
                varIdentifier,
                Lower(User().Email),
                RichTextEditor1.HtmlText,
                varUserUnidad,
                Label4_4.Text
            );

            Set(gblRutaDestino, r);
            Set(gblConfirmar, false);

            Set(
                gblEstado,
                "Enviadas " & CountRows(colEditadas) &
                " imagen(es) a OPPSpdf como " & b & ".svg"
            );

            Notify(
                "Archivo editado creado en la carpeta asociada.",
                NotificationType.Success
            );

            Set(gblNombre,Blank());
            Set(imgFullPath,Blank());
            Set(imgFullPath2,Blank());

            Navigate(scrInicio);

            Clear(colEditadas);

            Reset(galEditadas_3)
        )
    )
)
```
**`Button1`, botón "Editar otra pág y enviar"; solo visible si `Label4_4.Text` = "pdf" (L.1886–2012, literal):**
```yaml
- Button1:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =btnConfEnviar_2.BorderColor
      Color: =btnConfEnviar_2.BorderColor
      DisabledBorderColor: =RGBA(0, 0, 0, 0)
      DisabledColor: =RGBA(161, 159, 157, 1)
      DisabledFill: =RGBA(242, 242, 241, 0)
      Fill: =RGBA(255, 255, 255, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      Height: =btnConfEnviar_2.Height
      HoverBorderColor: =RGBA(0, 0, 0, 0)
      HoverColor: =RGBA(255, 255, 255, 1)
      HoverFill: =RGBA(16, 110, 190, 1)
      LayoutMinHeight: =16
      LayoutMinWidth: =10
      OnSelect: |-
        =Set(varEditarRechazado,false);
        Set(verContainerAttchments,false);

        If(
            IsBlank(txtNombreDestino_2.Text) || IsBlank(Trim(txtNombreDestino_2.Text)),
            Notify(
                "Favor de completar/corregir el campo del Nombre del archivo",
                NotificationType.Error
            ),

            Set(varNombreEnviada,galEditadas_3);

            With(
                {
                    b: With(
                        { n: Trim(txtNombreDestino_2.Text) },
                        If(
                            IsBlank(n),
                            gblNombre,
                            If(
                                EndsWith(Lower(n), ".svg"),
                                Left(n, Len(n) - 4),
                                n
                            )
                        )
                    ),
                    r: Left(
                        imgFullPath2,
                        Len(imgFullPath2) - Len(Last(Split(imgFullPath2, "/")).Value)
                    )
                },

                If(
                    CountRows(
                        Filter(
                            OPPSrepositorio,
                            ProyID.Value = varProyIDeditado &&
                            Lower('File name with extension') =
                            Lower(b & "_img.svg")
                        )
                    ) > 0,

                    Notify(
                        "Ya existe un archivo con ese nombre. Debe cambiar el nombre antes de continuar.",
                        NotificationType.Error
                    ),

                    OPPSpdf.Run(
                        b & "_img.svg",
                        First(colEditadas).Svg,
                        If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                        If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                        r,
                        varProyIDeditado,
                        varIdentifier,
                        Lower(User().Email),
                        RichTextEditor1.HtmlText,
                        varUserUnidad,
                        Label4_4.Text
                    );

                    Set(gblRutaDestino, r);
                    Set(gblConfirmar, false);

                    Set(
                        gblEstado,
                        "Enviadas " & CountRows(colEditadas) &
                        " imagen(es) a OPPSpdf como " & b & ".svg"
                    );

                    Notify(
                        "Archivo editado creado en la carpeta asociada.",
                        NotificationType.Success
                    );

                    Set(gblNombre,Blank());
                    Set(imgFullPath,Blank());
                    Set(imgFullPath2,Blank());

                    Reset(galEditadas_3);

                    Navigate(
                        scrEditorPdf,
                        ScreenTransition.Fade,
                        {
                            varDisplayNamePDF: Label10.Text,
                            varProyIDeditadoPDF: varProyIDeditado,
                            varIdGetPDF: varIdentifier,
                            InicioTimerPDF: true
                        }
                    );

                    Clear(colEditadas);

                    Reset(galEditadas_3)
                )
            )
        )
      PressedBorderColor: =RGBA(0, 69, 120, 1)
      PressedColor: =RGBA(255, 255, 255, 1)
      PressedFill: =RGBA(16, 110, 190, 1)
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Editar otra pág y enviar"
      Visible: =If(Lower(Label4_4.Text)="pdf", true , false )
      Width: =btnConfEnviar_2.Width
```
**`btnConfEnviar_3`, botón "Confirmar y enviar" del aviso (L.2689–2756, literal):**
```yaml
- btnConfEnviar_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(255, 255, 255, 1)
      DisplayMode: |-
        =If(
            CountRows(colEditadas) >= 1,
            DisplayMode.Edit,
            DisplayMode.Disabled
        )
      Fill: =RGBA(0, 62, 108, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      Height: =38
      HoverFill: =RGBA(16, 110, 190, 1)
      OnSelect: |-
        =If(IsBlank(txtNombreDestino_3) || IsBlank(Trim(txtNombreDestino_3.Text)),Notify(
                "Favor de completar/corregir el campo del Nombre del archivo",
                NotificationType.Error
            ),


        With(
            {
                b: With(
                    { n: Trim(txtNombreDestino_3.Text) },
                    If(
                        IsBlank(n),
                        gblNombre,
                        If(
                            EndsWith(Lower(n), ".svg"),
                            Left(n, Len(n) - 4),
                            n
                        )
                    )
                ),
                r: Left(
            imgFullPath,
            Len(imgFullPath) - Len(Last(Split(imgFullPath, "/")).Value)
        ) 

            },
            OPPSpdf.Run(
                b & ".svg",
                First(colEditadas).Svg,
                If(CountRows(colEditadas) > 1, b & "-2.svg", ""),
                If(CountRows(colEditadas) > 1, Last(colEditadas).Svg, ""),
                r,varProyIDeditado,varIdentifier,Lower(User().Email),RichTextEditor1.HtmlText,varUserUnidad,Label4_4.Text
            );
            Set(gblRutaDestino, r);
            Set(varAviso, false);
            Set(
                gblEstado,
                "Enviadas " & CountRows(colEditadas) &
                " imagen(es) a OPPSpdf como " & b & ".svg"
            );
            Notify(
                "Archivo editado creado en la carpeta asociada.",
                NotificationType.Success
            )
        ))
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Confirmar y enviar"
```

Diferencias entre los tres botones:

| | `btnConfEnviar_2` | `Button1` | `btnConfEnviar_3` |
|---|---|---|---|
| Nombre del archivo | `b & ".svg"` si `varEdición = true`; si no, `b & "_img.svg"` | siempre `b & "_img.svg"` | siempre `b & ".svg"` |
| Carpeta | `imgFullPath2` | `imgFullPath2` | `imgFullPath` |
| Después de enviar | vuelve a Inicio | va a scrEditorPdf | se queda en el editor |
| ¿Borra `colEditadas`? | sí | sí | no |

**Qué hace `OPPSpdf` con el SVG (literal del JSON).**

Condición exterior:
```json
{
  "and": [
    {
      "endsWith": [
        "@triggerBody()?['text']",
        ".pdf"
      ]
    }
  ]
}
```
En la rama `else`, la condición interior comprueba si hay una segunda imagen:
```json
{
  "and": [
    {
      "greater": [
        "@length(triggerBody()?['text_3'])",
        0
      ]
    }
  ]
}
```
Con una sola edición `text_3` = "", así que se va por la rama `else` y se ejecuta `Create_file_2`:
```json
{
  "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
  "folderPath": "/@{triggerBody()?['text_4']}",
  "name": "@triggerBody()?['text']",
  "body": "@triggerBody()?['text_1']"
}
```
Después vienen `Create_item` (crea el comentario en OPPScomentarios), `Update_file_properties_1` (marca el archivo) y `Update_item` (agrega el comentario al proyecto):
```json
{
  "dataset": "https://pancanal.sharepoint.com/sites/OPPS",
  "table": "d0f1b4ee-a9ec-4044-83d3-edec01daae65",
  "id": "@outputs('Create_file_2')?['body/ItemId']",
  "item/ProyID/Id": "@triggerBody()?['text_5']",
  "item/editcreate": "editado",
  "item/ImgPDF": "IMG",
  "item/ComentariosImagen/Id": "@outputs('Create_item')?['body/ID']"
}
```

Conclusiones:
- **El archivo .svg que queda en SharePoint es, byte a byte, `First(colEditadas).Svg`, es decir, `lblSvg_3.Text` en el momento de pulsar "Guardar edición".**
- El flujo no usa `text_6` (attachid) ni `text_10` (pdf).
- Si alguna vez llegaran 2 ediciones, la rama verdadera (`Create_file_2_1`) solo crearía el SEGUNDO archivo (`text_2`/`text_3`), no el primero. Es un defecto latente; hoy no puede ocurrir.

Más adelante, `OPPSguardadofinal` inserta el código de cada .svg **directamente** dentro de un HTML (`base64ToString(...$content)` cuando el nombre termina en `.svg`) y lo guarda como `<No>_Consolidado_<fecha>.html` (acción `Create_file_1`, contenido `varHTML`) en la biblioteca `3c81d773-0665-4319-a183-aeea95ed40b2` (OPPSadjuntosFinales). `OPPSconsolidadoPDF` se dispara cuando se crea un archivo en esa misma biblioteca y lo convierte a PDF con Adobe (`Convertir_HTML_a_PDF`, `CreatePDFFromStaticHtml`). Por eso cualquier elemento nuevo, como la "B" del lector biométrico, tiene que ser SVG válido dentro de un HTML. El patrón `<text ... text-anchor='middle' dominant-baseline='central'>` ya lo usa el tipo `number`.

### 3.5 Prueba: un SVG real generado por este editor (literal, salvo el base64 abreviado y los saltos de línea añadidos entre elementos; el archivo original es una sola línea)
Archivo `Solicitud de entrada_1_img.svg` (ruta PDF, lienzo de 1224×1584):
```xml
<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' width='1224' height='1584' viewBox='0 0 1224 1584'>
<rect x='0' y='0' width='1224' height='1584' fill='#FFFFFF'/>
<image x='0' y='0' width='1224' height='1584' preserveAspectRatio='xMidYMid meet' xlink:href='data:image/png;base64,...[55618 caracteres]'/>
<image x='0' y='0' width='1224' height='1584' preserveAspectRatio='none' xlink:href=''/>
<image x='0' y='0' width='1224' height='1584' preserveAspectRatio='none' xlink:href=''/>
<rect x='510' y='446' width='204' height='198' fill='none' stroke='#D13438' stroke-width='8' stroke-opacity='1'/>
<line x1='1097' y1='668' x2='1097' y2='965' stroke='#D13438' stroke-width='8' stroke-linecap='round' stroke-opacity='1'/>
<text x='587' y='817' font-family='Segoe UI, Arial, sans-serif' font-size='39' font-weight='bold' fill='#D13438' fill-opacity='1' dominant-baseline='central'></text>
<text x='417' y='699' font-family='Segoe UI, Arial, sans-serif' font-size='39' font-weight='bold' fill='#D13438' fill-opacity='1' dominant-baseline='central'>Proyecto</text>
<polygon points='0,-26 26,26 -26,26' fill='#D13438' fill-opacity='1' stroke='#000000' stroke-width='4' transform='translate(944,1114) rotate(0)'/>
<circle cx='944' cy='1312' r='26' fill='#0078D4' fill-opacity='1' stroke='#000000' stroke-width='4'/>
<rect x='8' y='8' width='60' height='78' rx='8' fill='#FFFFFF' fill-opacity='0.60' stroke='#000000' stroke-width='3'/>
<polygon points='27,21 38,43 16,43' fill='#D13438' stroke='#000000' stroke-width='2'/>
<text x='45' y='32' font-family='Segoe UI, Arial, sans-serif' font-size='18' fill='#000000' dominant-baseline='central'>C&#225;mara fija - Exterior</text>
<circle cx='27' cy='63' r='11' fill='#0078D4' stroke='#000000' stroke-width='2'/>
<text x='45' y='63' font-family='Segoe UI, Arial, sans-serif' font-size='18' fill='#000000' dominant-baseline='central'>Teclado de alarma</text></svg>
```
Qué se ve en él:
1. `viewBox='0 0 1224 1584'`: no hay recorte.
2. Dos capas de trazos vacías (`xlink:href=''`).
3. Un rectángulo, una línea, dos textos (uno vacío), una cámara (`polygon` que se puede girar) y un teclado (`circle`).
4. La leyenda en la esquina superior izquierda (`gblLeyEsquina = "SI"`, tamaño "Peq.", de ahí `font-size='18'`). Su **caja mide 60 de ancho**, mientras que los nombres "Cámara fija - Exterior" y "Teclado de alarma" ocupan unos 200: es el defecto de `largo` (§5.6).

---

## 4. Herramientas

### 4.1 `galHerramientas_3` y `btnHerramienta_3` (L.1190–1256, literal)
```yaml
- galHerramientas_3:
    Control: Gallery@2.15.0
    Variant: BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0
    Properties:
      BorderColor: =RGBA(0, 0, 0, 0)
      FillPortions: =0
      Height: =124
      Items: |-
        =Table(
            { Cod: "rect",    Nom: "Rectángulo" },
            { Cod: "ellipse", Nom: "Elipse" },
            { Cod: "line",    Nom: "Línea" },
            { Cod: "arrow",   Nom: "Flecha" },
            { Cod: "text",    Nom: "Texto" },
            { Cod: "number",  Nom: "Número" },
            { Cod: "crop",    Nom: "Recortar" },
            { Cod: "pen",     Nom: "Lápiz" }
        )
      ShowScrollbar: =false
      TemplatePadding: =3
      TemplateSize: =38
      WrapCount: =3
    Children:
      - btnHerramienta_3:
          Control: Classic/Button@2.2.0
          Properties:
            BorderColor: =RGBA(0, 62, 108, 1)
            Color: =If(gblHerramienta = ThisItem.Cod, RGBA(255, 255, 255, 1), RGBA(0, 62, 108, 1))
            Fill: =If(gblHerramienta = ThisItem.Cod, RGBA(0, 62, 108, 1), RGBA(255, 255, 255, 1))
            Font: =Font.'Segoe UI'
            Height: =34
            OnSelect: |-
              =Set(gblHerramienta, ThisItem.Cod);
              Set(gblHayP1, false);
              Set(
                  gblEstado,
                  Switch(
                      ThisItem.Cod,
                      "text",   "Escribe el texto abajo y toca donde colocarlo.",
                      "number", "Toca donde poner el siguiente numero.",
                      "crop",   "Toca dos esquinas para recortar.",
                      "pen",    "Dibuja a mano y pulsa 'Fijar trazos'.",
                      "Toca dos puntos, inicio y fin de la forma."
                  )
              );
              If(gblHerramienta <> "pen",
              Collect(
                  colTrazos,
                  {
                      Id: CountRows(colTrazos) + 1,
                      Uri: With(
                          { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                          Mid(j, 2, Len(j) - 2)
                      ),
                      RX: gblRecX, RY: gblRecY,
                      RW: gblRecW, RH: gblRecH
                  }
              );
              Reset(penTrazos_3);
              Set(gblEstado, "Trazos fijados como capa."))
            RadiusBottomLeft: =6
            RadiusBottomRight: =6
            RadiusTopLeft: =6
            RadiusTopRight: =6
            Size: =10
            Text: =ThisItem.Nom
            Width: =Parent.TemplateWidth - 6
```
Al elegir una herramienta:
- `gblHerramienta = Cod`.
- `gblHayP1 = false`: se cancela un primer punto pendiente.
- Se pone un mensaje en `gblEstado`, que no se ve.
- **Si la herramienta nueva no es "pen"**, la tinta del lápiz se fija en `colTrazos` (aunque esté vacía, lo que crea una capa `xlink:href=''`) y se hace `Reset(penTrazos_3)`.

`galSimbolos_3.OnSelect` también cambia `gblHerramienta`, pero **no** fija la tinta (§4.4).

### 4.2 Qué hace cada clic según la herramienta (`btnCelda_3.OnSelect`, `Switch(true, ...)` en este orden)

| Herramienta (Cod) | Toques | Qué se guarda en `colFormas` | Notas |
|---|---|---|---|
| Texto (`text`) | 1 | `Tipo "text"`; X/Y = centro de la celda; W = H = 0; `Texto = txtTexto_3.Text`; `Tam = gblTam` | `txtTexto_3` se ve con esta herramienta o cuando hay una forma de texto seleccionada, y su `OnChange` cambia el `Texto` de esa forma. El texto arranca en el punto de anclaje y se centra en vertical (`dominant-baseline='central'`). Puede quedar vacío (en el SVG real hay un `<text>` vacío) |
| Número (`number`) | 1 | `Tipo "number"`; centro; `Num = gblNumero + 1`; `Tam` | círculo de radio `Tam / 1.6` con borde blanco y el número centrado. `gblNumero` vuelve a 0 con "Borrar todo" y al cargar |
| Símbolos (7 códigos) | 1 | `Tipo = gblHerramienta`; centro; W/H = una celda (`Round(gblRecW / nc, 0)`, `Round(gblRecH / nf, 0)`); `Color = gblSimColor`; `Texto = gblSimNombre`; `Ang = 0` | también pone `gblHayP1 = false` |
| Rectángulo (`rect`), Elipse (`ellipse`) | 2 | Primer toque: `gblP1X/Y` (centro), `gblP1Col/Fil` y `gblHayP1 = true` (aparece la cruz cian en el SVG). Segundo toque: X/Y = `sx1/sy1` y W/H = `sx2 - sx1`, `sy2 - sy1` (el bloque completo de celdas) | |
| Línea (`line`), Flecha (`arrow`) | 2 | Segundo toque: X/Y = centro de P1; W/H = centro actual menos centro de P1 (pueden ser negativos) | la punta de flecha es un `polygon` con `rotate(Degrees(Atan2(W, H)))` y `scale(Max(Grosor, 2) / 2)` |
| Recortar (`crop`) | 2 | nada en `colFormas`; cambia `gblRec*` | ver §4.3 |
| Lápiz (`pen`) | trazo a mano | nada en `colFormas`; va a `colTrazos` al fijar | ver §4.4 |

Después de crear una forma, `gblSel = gblContador` (la forma queda seleccionada) y se lanza el pulso `gblPulso`, de modo que los deslizadores de §6 toman sus valores.

**Ojo:** como la forma nueva queda seleccionada, si después se mueve `sldGrosor_3`, `sldOpacidad_3` o `sldTam_3`, o se toca un color, cambia esa forma y también el valor por defecto para las siguientes.

### 4.3 Recortar en detalle
La rama del recorte dentro de `btnCelda_3.OnSelect` (L.794–800, literal):
```yaml
gblHerramienta = "crop",
Set(gblRecX, sx1);
Set(gblRecY, sy1);
Set(gblRecW, Max(sx2 - sx1, 80));
Set(gblRecH, Max(sy2 - sy1, 80));
Set(gblHayP1, false);
Set(gblEstado, "Recorte aplicado. 'Borrar todo' lo deshace."),
```
Todo lo que depende de `gblRec*` y, por tanto, cambia al recortar:
1. **Archivo exportado:** `width`, `height`, `viewBox` y el `<rect>` de fondo de `lblSvg_3`. Solo se guarda la zona recortada (se pierde el resto).
2. **Proporción de `imgLienzo_3`** (Width/Height): cambian nc y nf de la rejilla, y también k. El recorte "amplía" en pantalla, porque una ventana más chica ocupa el mismo espacio.
3. **Conversión de clics** (`px`, `py`, `sx*` y `sy*` usan `gblRecX/Y/W/H`): se puede recortar sobre un recorte.
4. `imgFoto_3` se oculta (su `Visible` exige la ventana completa).
5. **Tamaño inicial de los símbolos nuevos** (`gblRecW / nc`): con recorte nacen más pequeños en unidades de lienzo.
6. Los trazos que se fijan durante el recorte guardan `RX..RH` = el recorte.
7. La leyenda se coloca en la esquina de la ventana y su tamaño depende de `gblRecW`.
8. La cruz de P1 y el grosor de las líneas de la rejilla dependen de `gblRec*`.

Además:
- No cambia `colFormas`: las formas que quedan fuera siguen existiendo y vuelven a verse al deshacer el recorte.
- Cada lado mide como mínimo 80 unidades (`Max(..., 80)`). Por eso, si se toca cerca del borde, la ventana puede salirse del lienzo.
- Para deshacerlo solo existe `btnLimpiar_3` ("Borrar todo", L.1009–1020), que además borra formas y trazos. No hay forma de deshacer solo el recorte.

### 4.4 Lápiz en detalle
- **Al elegir "Lápiz":** `galFilas_3` se oculta (`Visible: =gblHerramienta <> "pen"`) y aparece `penTrazos_3` encima de `imgLienzo_3`, en la misma posición y con el mismo tamaño. Usa `Color = ColorValue(gblColor)`, `Size = gblGrosor` (px de pantalla), `ShowControls = false` y un borde blanco al 60 %.
- **Cuándo se fija la tinta** (hasta entonces queda dentro del PenInput):
  - con `btnFijarTrazos_3`;
  - con `btnHerramienta_3`, al elegir cualquier herramienta que no sea pen;
  - con `btnGuardarEdicion_3`, si la herramienta es pen;
  - con `btnDeshacer_3`, que la fija y la quita en el acto: en la práctica la descarta.
- **Al fijar:** `Uri` = el PNG de todo el PenInput y `RX..RH` = `gblRec*`. En el SVG se dibuja debajo de las formas, estirado a esa caja (`preserveAspectRatio='none'`). Queda bien alineada **porque el PenInput cubre exactamente la ventana `gblRec*`** (la misma caja que `imgLienzo_3`).
- **Grosor real:** un trazo de `gblGrosor` px de pantalla mide `gblGrosor × k` unidades de lienzo (unas 2,5 veces más). Es decir, sale más grueso que una línea con el mismo `Grosor`, que se dibuja en unidades de lienzo. Así funciona hoy.
- **Caso límite (deducido del código):** si con tinta sin fijar se elige un **símbolo**, la tinta no se fija, porque `galSimbolos_3.OnSelect` no lo hace. El PenInput se oculta con la tinta dentro y esta se fija en el siguiente evento de fijado, con el `gblRec*` de ese momento. Si entretanto hubo un recorte, la tinta queda desplazada.

### 4.5 "Deshacer" y "Borrar todo" (L.965–1026, literal)
```yaml
- btnDeshacer_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(0, 62, 108, 1)
      Fill: =RGBA(255, 255, 255, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      OnSelect: |-
        =Collect(
            colTrazos,
            {
                Id: CountRows(colTrazos) + 1,
                Uri: With(
                    { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                    Mid(j, 2, Len(j) - 2)
                ),
                RX: gblRecX, RY: gblRecY,
                RW: gblRecW, RH: gblRecH
            }
        );
        Reset(penTrazos_3);
        Set(gblEstado, "Trazos fijados como capa.");
        If(
            !IsEmpty(colTrazos),
            Remove(colTrazos, Last(colTrazos)),
            If(!IsEmpty(colFormas), Remove(colFormas, Last(colFormas)))
        );
        Set(gblSel, 0);
        Set(gblHayP1, false)
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Deshacer"
- btnLimpiar_3:
    Control: Classic/Button@2.2.0
    Properties:
      BorderColor: =RGBA(0, 62, 108, 1)
      Color: =RGBA(0, 62, 108, 1)
      Fill: =RGBA(255, 255, 255, 1)
      FillPortions: =1
      Font: =Font.'Segoe UI'
      OnSelect: |-
        =Clear(colFormas);
        Clear(colTrazos);
        Reset(penTrazos_3);
        Set(gblSel, 0);
        Set(gblNumero, 0);
        Set(gblHayP1, false);
        Set(gblRecX, 0);
        Set(gblRecY, 0);
        Set(gblRecW, gblAncho);
        Set(gblRecH, gblAlto);
        Set(gblEstado, "Lienzo limpio y recorte deshecho.")
      RadiusBottomLeft: =6
      RadiusBottomRight: =6
      RadiusTopLeft: =6
      RadiusTopRight: =6
      Size: =11
      Text: ="Borrar todo"
```
Cómo funciona `btnDeshacer_3` según el código (no se probó con la app en marcha):
1. Primero AGREGA un registro a `colTrazos` con la tinta actual, aunque esté vacía.
2. En ese momento `colTrazos` nunca está vacía, así que siempre ejecuta `Remove(colTrazos, Last(colTrazos))` y quita justo lo que acaba de agregar.

**Resultado: descarta la tinta sin fijar, pero nunca borra la última forma ni el último trazo fijado.** Las formas solo se pueden quitar con "Borrar todo", porque el icono de papelera de `galFormas_3` mide 1 px de ancho.

### 4.6 Texto (`txtTexto_3`, L.1169–1189, literal)
```yaml
- txtTexto_3:
    Control: Classic/TextInput@2.3.2
    Properties:
      BorderColor: =RGBA(200, 200, 200, 1)
      Default: =""
      Font: =Font.'Segoe UI'
      Height: =34
      HintText: ="Texto a colocar sobre la imagen"
      LayoutMinWidth: =200
      OnChange: |-
        =If(
            gblSel > 0 && LookUp(colFormas, Id = gblSel, Tipo) = "text",
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Texto: txtTexto_3.Text }
            )
        )
      Size: =11
      Tooltip: ="Ingrese el texto."
      Visible: =If(gblHerramienta="text" || galFormas_3.Selected.Tipo ="text",true,false)
```

---

## 5. Símbolos

### 5.1 `galSimbolos_3` completo (L.1396–1516, literal)
```yaml
- galSimbolos_3:
    Control: Gallery@2.15.0
    Variant: BrowseLayout_Vertical_TwoTextOneImageVariant_ver5.0
    Properties:
      BorderColor: =RGBA(220, 220, 220, 1)
      BorderThickness: =1
      Fill: =RGBA(250, 250, 250, 1)
      FillPortions: =0
      Height: =296
      Items: |-
        =// Cod  = tipo de forma que se guarda en colFormas.Tipo
        // Nom  = texto de la leyenda (se copia a colFormas.Texto)
        // Col  = color de relleno
        // Icono = dibujo para la miniatura de esta lista, en un
        //         lienzo de 44 x 44. El dibujo sobre la imagen y el
        //         de la leyenda se generan en lblSvg_3.
        Table(
            {
                Cod: "lector",
                Nom: "Lector de acceso (Prox.)",
                Col: "#FFD700",
                Icono: "<rect x='7' y='7' width='30' height='30' fill='#FFD700' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "contacto",
                Nom: "Contacto magnético",
                Col: "#22B14C",
                Icono: "<rect x='7' y='7' width='30' height='30' fill='#22B14C' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "camara",
                Nom: "Cámara fija - Exterior",
                Col: "#D13438",
                Icono: "<polygon points='22,8 36,34 8,34' fill='#D13438' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "camaraI",
                Nom: "Cámara fija - Interior",
                Col: "#00eeff",
                Icono: "<polygon points='22,8 36,34 8,34' fill='#00eeff' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "teclado",
                Nom: "Teclado de alarma",
                Col: "#0078D4",
                Icono: "<circle cx='22' cy='22' r='13' fill='#0078D4' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "sirena",
                Nom: "Sirena de Puerta de Emergencia",
                Col: "#8B2FC9",
                Icono: "<polygon points='22,6 26,17 37,17 28,24 31,35 22,29 13,35 16,24 7,17 18,17' fill='#8B2FC9' stroke='#000000' stroke-width='2'/>"
            },
            {
                Cod: "presencia",
                Nom: "Sensor de presencia",
                Col: "#FFFFFF",
                Icono: "<circle cx='22' cy='22' r='12' fill='none' stroke='#FFFFFF' stroke-width='7'/><circle cx='22' cy='22' r='15' fill='none' stroke='#000000' stroke-width='2'/><circle cx='22' cy='22' r='8' fill='none' stroke='#000000' stroke-width='2'/>"
            }
        )
      OnSelect: |-
        =Set(gblHerramienta, ThisItem.Cod);
        Set(gblSimNombre, ThisItem.Nom);
        Set(gblSimColor, ThisItem.Col);
        Set(gblHayP1, false);
        Set(
            gblEstado,
            "Toca una celda para colocar: " & ThisItem.Nom
        )
      TemplatePadding: =2
      TemplateSize: =46
      Width: =Parent.Width-200
    Children:
      - rectSelSim_3:
          Control: Rectangle@2.3.0
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            Fill: |-
              =If(
                  gblHerramienta = ThisItem.Cod,
                  RGBA(0, 62, 108, 0.16),
                  RGBA(0, 0, 0, 0)
              )
            Height: =Parent.TemplateHeight
            OnSelect: =Select(Parent)
            Width: =Parent.TemplateWidth
      - imgSimIcono_3:
          Control: Image@2.2.3
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            Height: =44
            Image: |-
              ="data:image/svg+xml;utf8," &
              EncodeUrl(
                  "<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 44 44'>" &
                  ThisItem.Icono &
                  "</svg>"
              )
            OnSelect: =Select(Parent)
            Width: =28
            X: =12
            Y: =2
      - lblSimNom_3:
          Control: Label@2.5.1
          Properties:
            Color: |-
              =If(
                  gblHerramienta = ThisItem.Cod,
                  RGBA(0, 62, 108, 1),
                  RGBA(50, 49, 48, 1)
              )
            Font: =Font.'Segoe UI'
            FontWeight: =FontWeight.Semibold
            Height: =44
            OnSelect: =Select(Parent)
            PaddingLeft: =6
            Size: =9
            Text: =ThisItem.Nom
            Width: =Parent.TemplateWidth - 52
            X: =52
            Y: =1
```

| Cod | Nom | Col | Icono (miniatura de 44×44) | Cómo se dibuja en el lienzo (`lblSvg_3`) | ¿Gira? (`sldRot_3`) |
|---|---|---|---|---|---|
| `lector` | Lector de acceso (Prox.) | #FFD700 | cuadrado | `<rect>` centrado de W×H | no |
| `contacto` | Contacto magnético | #22B14C | cuadrado | `<rect>` centrado | no |
| `camara` | Cámara fija - Exterior | #D13438 | triángulo | `<polygon>` triangular con `translate` y `rotate(Ang)` | sí |
| `camaraI` | Cámara fija - Interior | #00eeff | triángulo | igual que `camara`; solo cambia el color | sí |
| `teclado` | Teclado de alarma | #0078D4 | círculo | `<circle>` de radio W/2 | no |
| `sirena` | Sirena de Puerta de Emergencia | #8B2FC9 | estrella de 5 puntas | `<polygon>` de 10 vértices que se puede girar | sí |
| `presencia` | Sensor de presencia | #FFFFFF | anillo | 3 círculos: el anillo de color y 2 bordes negros | no |

- **Al elegir un símbolo** (`OnSelect` de la galería): `gblHerramienta = Cod`, `gblSimNombre = Nom`, `gblSimColor = Col` y `gblHayP1 = false`.
- **Cómo se resalta el elegido:** `rectSelSim_3.Fill` y `lblSimNom_3.Color` comparan `gblHerramienta = ThisItem.Cod`.

### 5.2 Todos los sitios que usan Cod, Nom o Col

| # | Control.Propiedad | Líneas | Qué usa | (a) Cambio de nombre | (b) Agregar `biometrico` |
|---|---|---|---|---|---|
| 1 | `galSimbolos_3.Items` | 1405–1455 | Cod, Nom, Col, Icono | **cambiar 2 `Nom`** | **agregar el registro** |
| 2 | `galSimbolos_3.OnSelect` | 1456–1464 | Cod en `gblHerramienta`, Nom en `gblSimNombre`, Col en `gblSimColor` | nada | nada |
| 3 | `rectSelSim_3.Fill`, `lblSimNom_3.Color` | 1473–1478, 1501–1506 | `gblHerramienta = ThisItem.Cod` | nada | nada |
| 4 | `imgSimIcono_3.Image` | 1487–1493 | `ThisItem.Icono` | nada | nada (usa el Icono nuevo) |
| 5 | `lblSimNom_3.Text` | 1513 | `ThisItem.Nom` | nada (se actualiza solo) | nada |
| 6 | `btnCelda_3.OnSelect` | 756–780 | lista de 7 códigos; `Tipo = gblHerramienta`, `Texto = gblSimNombre`, `Color = gblSimColor` | nada | **agregar a la lista** |
| 7 | `sldSimTam_3.DisplayMode` | 459–467 | lista de 7 códigos | nada | **agregar** |
| 8 | `sldSimTam_3.OnChange` | 480–491 | lista de 7 códigos | nada | **agregar** |
| 9 | `sldRot_3.DisplayMode` / `OnChange` | 511–516 / 520–529 | `["camara", "camaraI", "sirena"]` | nada | nada (un cuadrado no necesita girar) |
| 10 | `lblLeyendaTit_3.Text` | 1525–1538 | lista de 7 códigos | nada | **agregar** |
| 11 | `lblSvg_3.Text`: `Switch(tp, ...)` de las formas | 2140–2265 (símbolos en 2185–2262) | una rama por código | nada | **rama nueva** |
| 12 | `lblSvg_3.Text`: `sim` de la leyenda | 2312–2321 | lista de 7 códigos | nada | **agregar** |
| 13 | `lblSvg_3.Text`: `Switch(cod, ...)` de la leyenda | 2401–2485 | una rama por código | nada | **rama nueva** |
| 14 | `lblSvg_3.Text`: texto de la leyenda `nm` | 2395–2399, 2486–2491 | `LookUp(colFormas, Tipo = cod, Texto)` (copia de Nom) | nada (se actualiza solo en formas nuevas) | nada |
| 15 | `lblSvg_3.Text`: ancho `largo` | 2338–2347 | `Len(Texto)`, con un defecto | nada | nada (corrección opcional en §5.6) |
| 16 | `lblForma_3.Text` (lista "Ajuste fino") | 293–296 | muestra `Tipo` (el código, por ejemplo "camaraI"), no el nombre | nada (mejora opcional) | nada (mejora opcional) |
| 17 | `gblEstado` | 778, 1461–1464 | `Nom` en mensajes | nada (no se muestran) | nada |
| 18 | `rectColor_3.OnSelect` | 1291–1300 | puede cambiar el color de un símbolo seleccionado; la leyenda toma el color de la PRIMERA forma de ese tipo (`cc`) | nada | nada |

Fuera de esta pantalla no hay ningún uso. Se buscó "Cámara", "camaraI", "Lector de acceso", "Contacto magn", "Teclado de alarma", "Sirena de Puerta" y "Sensor de presencia" en todas las pantallas, flujos y listas del respaldo. Solo aparecen en este YAML y como texto ya incluido dentro de SVG o HTML guardados, que son archivos que no cambian.

### 5.3 ¿Alguna `Switch` o `If` compara por `Nom`? **No.**
- Todas las comparaciones son por código: `gblHerramienta in [...]`, `Tipo in [...]`, `Switch(tp, ...)`, `Switch(cod, ...)`, `Tipo = cod` y `gblHerramienta = ThisItem.Cod`.
- `Nom` solo se lee en tres sitios: `lblSimNom_3.Text`, `Set(gblSimNombre, ThisItem.Nom)` y un mensaje de `gblEstado`. Un grep de `.Nom` devuelve L.1255, 1458, 1463, 1513, 1588, 1622 y 1681; las de 1255, 1588, 1622 y 1681 son de otras galerías.
- `colFormas` se vacía en cada visita (OnVisible y OnTimerEnd) y no se vuelve a cargar desde ningún sitio, así que no quedan datos viejos con los nombres anteriores.

### 5.4 (a) Cambio de nombre: cambios exactos
Solo cambia `galSimbolos_3.Items`. Registros de las dos cámaras, antes (L.1425–1436, literal):
```yaml
{
    Cod: "camara",
    Nom: "Cámara fija - Exterior",
    Col: "#D13438",
    Icono: "<polygon points='22,8 36,34 8,34' fill='#D13438' stroke='#000000' stroke-width='2'/>"
},
{
    Cod: "camaraI",
    Nom: "Cámara fija - Interior",
    Col: "#00eeff",
    Icono: "<polygon points='22,8 36,34 8,34' fill='#00eeff' stroke='#000000' stroke-width='2'/>"
},
```
Después (PROPUESTA derivada):
```yaml
{
    Cod: "camara",
    Nom: "Cámara fija",
    Col: "#D13438",
    Icono: "<polygon points='22,8 36,34 8,34' fill='#D13438' stroke='#000000' stroke-width='2'/>"
},
{
    Cod: "camaraI",
    Nom: "Cámara PTZ",
    Col: "#00eeff",
    Icono: "<polygon points='22,8 36,34 8,34' fill='#00eeff' stroke='#000000' stroke-width='2'/>"
},
```
- **No** hay que cambiar los `Cod` (`camara` y `camaraI`): son claves internas que se usan en 7 sitios, entre ellos las listas de `sldRot_3`. La "I" de `camaraI` ya no significará "Interior", pero el usuario no la ve, salvo en `lblForma_3` (fila 16 de la tabla; como mejora opcional se puede mostrar `Texto` en los símbolos).
- Si se quiere, se puede actualizar también el comentario de L.2208–2209.
- **Resultado:** los símbolos que se coloquen después del cambio muestran el nombre nuevo en la lista y en la leyenda. Los .svg ya guardados conservan el texto viejo, que forma parte del archivo.

### 5.5 (b) "Lector biométrico" (cuadrado rosado con una "B"): cambios exactos (PROPUESTA)

**1. Registro nuevo en `galSimbolos_3.Items`.** Se sugiere ponerlo justo después de `lector`; el orden solo cambia la paleta, porque ninguna lógica usa la posición:
```powerfx
                                    {
                                        Cod: "biometrico",
                                        Nom: "Lector biométrico",
                                        Col: "#FF69B4",
                                        Icono: "<rect x='7' y='7' width='30' height='30' fill='#FF69B4' stroke='#000000' stroke-width='2'/><text x='22' y='22' font-family='Segoe UI, Arial, sans-serif' font-size='20' font-weight='bold' fill='#000000' text-anchor='middle' dominant-baseline='central'>B</text>"
                                    },
```
- **Color:** `#FF69B4` (rosa intenso), distinto de los 7 que ya existen.
- **"B" negra:** el contraste negro sobre #FF69B4 es de unos 7,9:1, y el blanco sobre #FF69B4 solo de unos 2,6:1 (cálculo WCAG).
- **Si se prefiere otro rosa:** hay que cambiarlo en `Col` y en `Icono`. El lienzo y la leyenda lo toman de `Col` a través de `colFormas.Color`.

**2. Las 5 listas de códigos** (PROPUESTA derivada: es el código original con `"biometrico"` agregado al final de la lista). Las listas de `sldRot_3` no se tocan.

`sldSimTam_3.DisplayMode` (L.459–467):
```powerfx
If(
    gblSel > 0 &&
    LookUp(colFormas, Id = gblSel, Tipo) in [
        "lector", "contacto", "camara", "camaraI",
        "teclado", "sirena", "presencia", "biometrico"
    ],
    DisplayMode.Edit,
    DisplayMode.Disabled
)
```
`sldSimTam_3.OnChange` (L.480–491):
```powerfx
If(
    gblSel > 0 &&
    LookUp(colFormas, Id = gblSel, Tipo) in [
        "lector", "contacto", "camara", "camaraI",
        "teclado", "sirena", "presencia", "biometrico"
    ],
    Patch(
        colFormas,
        LookUp(colFormas, Id = gblSel),
        { W: sldSimTam_3.Value, H: sldSimTam_3.Value }
    )
)
```
`btnCelda_3.OnSelect`, condición de los símbolos (L.756–759):
```powerfx
gblHerramienta in [
    "lector", "contacto", "camara", "camaraI",
    "teclado", "sirena", "presencia", "biometrico"
],
```
`lblLeyendaTit_3.Text` (L.1525–1538):
```powerfx
Text: |-
  ="Leyenda (" &
  CountRows(
      Distinct(
          Filter(
              colFormas,
              Tipo in [
                  "lector", "contacto", "camara", "camaraI",
                  "teclado", "sirena", "presencia", "biometrico"
              ]
          ),
          Tipo
      )
  ) & ")"
```
`lblSvg_3.Text`, símbolos de la leyenda (L.2312–2321):
```powerfx
sim: Distinct(
    Filter(
        colFormas,
        Tipo in [
            "lector", "contacto", "camara", "camaraI",
            "teclado", "sirena", "presencia", "biometrico"
        ]
    ),
    Tipo
)
```

**3. Rama nueva en el `Switch(tp, ...)` de las formas de `lblSvg_3`.** Se puede insertar, por ejemplo, después de la rama `"contacto"`, que termina en L.2197. Usa las variables del `With`: `x1`, `y1`, `s`, `sh`, `col`, `op` y `bw`:
```powerfx
                              "biometrico",
                              "<rect x='" & Round(x1 - s / 2, 0) &
                              "' y='" & Round(y1 - sh / 2, 0) &
                              "' width='" & s & "' height='" & sh &
                              "' fill='" & col & "' fill-opacity='" & op &
                              "' stroke='#000000' stroke-width='" & bw & "'/>" &
                              "<text x='" & x1 & "' y='" & y1 &
                              "' font-family='Segoe UI, Arial, sans-serif' font-size='" &
                              Max(Round(Min(s, sh) * 70 / 100, 0), 6) &
                              "' font-weight='bold' fill='#000000' fill-opacity='" & op &
                              "' text-anchor='middle' dominant-baseline='central'>B</text>",
```
Nota: las ramas `lector` y `contacto` escriben `ThisRecord.x1`. Dentro del cuerpo del `With`, `ThisRecord` es el registro del propio `With`, así que equivale a `x1`: el App Checker no marca error y la app está publicada. En la rama nueva se usa `x1` directamente, que no deja lugar a dudas.

**4. Rama nueva en el `Switch(cod, ...)` de la leyenda de `lblSvg_3`.** Se puede poner, por ejemplo, después de `"contacto"`, que termina en L.2420. Usa las variables `icx`, `iy`, `h`, `b` y `cc`:
```powerfx
                                                              "biometrico",
                                                              "<rect x='" & (icx - h) &
                                                              "' y='" & (iy - h) &
                                                              "' width='" & (h * 2) &
                                                              "' height='" & (h * 2) &
                                                              "' fill='" & cc &
                                                              "' stroke='#000000' stroke-width='" &
                                                              b & "'/>" &
                                                              "<text x='" & icx & "' y='" & iy &
                                                              "' font-family='Segoe UI, Arial, sans-serif' font-size='" &
                                                              Max(Round(h * 3 / 2, 0), 6) &
                                                              "' font-weight='bold' fill='#000000' text-anchor='middle'" &
                                                              " dominant-baseline='central'>B</text>",
```
Comprobación de tamaños:
- En el lienzo, un símbolo de 52 lleva una letra de 36 (una mayúscula de unos 25 de alto), que cabe con holgura.
- En la leyenda "Peq." del lienzo PDF, `h = 11`: un cuadro de 22 con una letra de 17.

**5. (Opcional) `galSimbolos_3.Height`.** Hoy mide `296`. Con 7 elementos de 46 más 2 de relleno harían falta unos 336, así que ya aparece la barra de desplazamiento (`ShowScrollbar = true`). Con 8 elementos harían falta unos 384, por lo que conviene `Height: =390` para verlos todos sin desplazar. `ctnHerramientas_3` ya tiene desplazamiento vertical, así que el diseño no se rompe.

**6. No hace falta tocar:** `sldRot_3`, `galSimbolos_3.OnSelect`, `rectSelSim_3`, `lblSimNom_3`, `imgSimIcono_3`, el texto y el color de la leyenda (`nm` y `cc` sirven para cualquier código), `btnGuardarEdicion_3` ni el envío.

### 5.6 Defecto de la leyenda (ancho de la caja) y cómo corregirlo (opcional)
Código actual (L.2338–2347, literal):
```yaml
largo: Max(
    sim,
    Len(
        LookUp(
            colFormas,
            Tipo = ThisRecord.Tipo,
            Texto
        )
    )
)
```
Por qué falla:
- Dentro de `LookUp(colFormas, Tipo = ThisRecord.Tipo, Texto)`, `ThisRecord` es el registro del propio `LookUp`, no el de `sim` (cuya única columna es `Value`).
- Por eso la condición siempre se cumple y devuelve el `Texto` de la **primera forma** de `colFormas`, sea o no un símbolo.
- Si la primera forma es un rectángulo, `largo = 0` y la caja mide `pd*3 + ic + 15`. Lo confirma el SVG real: `width='60'` con textos de 17 a 22 caracteres.

Corrección (PROPUESTA):
```powerfx
                                          largo: Max(
                                              sim As s,
                                              Len(
                                                  LookUp(
                                                      colFormas,
                                                      Tipo = s.Value,
                                                      Texto
                                                  )
                                              )
                                          )
```
Qué cambia a la vista: la caja blanca de la leyenda pasa a cubrir los nombres, así que en los archivos nuevos será más ancha que ahora. No depende del cambio de nombres; se puede aplicar o no.

---

## 6. Deslizadores (9)

Panel izquierdo, "2. Ajuste fino" (L.310–533, literal):
```yaml
- lblAjusteX_2:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Posición X: " &
        If(gblSel > 0, Text(Round(sldX_3.Value, 0)), "-")
- sldX_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =LookUp(colFormas, Id = gblSel, X)
      DisplayMode: =If(gblSel > 0, DisplayMode.Edit, DisplayMode.Disabled)
      Height: =26
      Max: =gblAncho
      OnChange: |-
        =// Solo escribe si el valor cambio de verdad. Al crear una
        // forma, gblPulso resetea el deslizador y eso dispara
        // OnChange; sin esta guarda se reescribe la forma recien
        // creada con el valor que el deslizador tuviera.
        If(
            gblSel > 0 &&
            sldX_3.Value <> LookUp(colFormas, Id = gblSel, X),
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { X: sldX_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 120, 212, 1)
- lblAjusteY_2:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Posición Y: " &
        If(gblSel > 0, Text(Round(sldY_3.Value, 0)), "-")
- sldY_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =LookUp(colFormas, Id = gblSel, Y)
      DisplayMode: =If(gblSel > 0, DisplayMode.Edit, DisplayMode.Disabled)
      Height: =26
      Max: =gblAlto
      OnChange: |-
        =If(
            gblSel > 0 &&
            sldY_3.Value <> LookUp(colFormas, Id = gblSel, Y),
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Y: sldY_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 120, 212, 1)
- lblAjusteW_2:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Ancho / desp. X: " &
        If(gblSel > 0, Text(Round(sldW_3.Value, 0)), "-")
- sldW_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =LookUp(colFormas, Id = gblSel, W)
      DisplayMode: =If(gblSel > 0, DisplayMode.Edit, DisplayMode.Disabled)
      Height: =26
      Max: =gblAncho
      Min: =-gblAncho
      OnChange: |-
        =If(
            gblSel > 0 &&
            sldW_3.Value <> LookUp(colFormas, Id = gblSel, W),
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { W: sldW_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 120, 212, 1)
- lblAjusteH_2:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Alto / desp. Y: " &
        If(gblSel > 0, Text(Round(sldH_3.Value, 0)), "-")
- sldH_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =LookUp(colFormas, Id = gblSel, H)
      DisplayMode: =If(gblSel > 0, DisplayMode.Edit, DisplayMode.Disabled)
      Height: =26
      Max: =gblAlto
      Min: =-gblAlto
      OnChange: |-
        =If(
            gblSel > 0 &&
            sldH_3.Value <> LookUp(colFormas, Id = gblSel, H),
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { H: sldH_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 120, 212, 1)
- lblSimTam_3:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Tamaño del símbolo: " &
        If(gblSel > 0, Text(Round(sldSimTam_3.Value, 0)), "-")
- sldSimTam_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =Abs(LookUp(colFormas, Id = gblSel, W))
      DisplayMode: |-
        =// Solo para simbolos. Antes se habilitaba para CUALQUIER
        // forma seleccionada, y como al dibujar una forma esta se
        // autoselecciona y gblPulso resetea todos los deslizadores,
        // este tomaba Default = Abs(W) del rectangulo recien hecho,
        // lo recortaba a su Max, eso contaba como cambio y disparaba
        // su OnChange, que reescribia W y H. La forma se veia bien un
        // instante y luego su segunda esquina saltaba. Ademas igualaba
        // W y H, asi que todo rectangulo acababa cuadrado.
        If(
            gblSel > 0 &&
            LookUp(colFormas, Id = gblSel, Tipo) in [
                "lector", "contacto", "camara", "camaraI",
                "teclado", "sirena", "presencia"
            ],
            DisplayMode.Edit,
            DisplayMode.Disabled
        )
      Height: =26
      Max: =Max(gblAncho, gblAlto)
      Min: =8
      OnChange: |-
        =// Cambia ancho y alto a la vez: los simbolos se mantienen
        // cuadrados. Para deformarlos, usa los deslizadores de
        // Ancho y Alto de arriba.
        //
        // La condicion repite la de DisplayMode: un deslizador
        // deshabilitado igualmente dispara OnChange cuando Reset lo
        // devuelve a Default, asi que la guarda tiene que estar
        // tambien aqui.
        If(
            gblSel > 0 &&
            LookUp(colFormas, Id = gblSel, Tipo) in [
                "lector", "contacto", "camara", "camaraI",
                "teclado", "sirena", "presencia"
            ],
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { W: sldSimTam_3.Value, H: sldSimTam_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 62, 108, 1)
- lblRotacion_3:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Rotación: " &
        If(gblSel > 0, Text(Round(sldRot_3.Value, 0)) & " grados", "-")
- sldRot_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =Coalesce(LookUp(colFormas, Id = gblSel, Ang), 0)
      DisplayMode: |-
        =// Solo gira el triangulo de camara y la estrella de sirena.
        If(
            gblSel > 0 &&
            LookUp(colFormas, Id = gblSel, Tipo) in ["camara", "camaraI", "sirena"],
            DisplayMode.Edit,
            DisplayMode.Disabled
        )
      Height: =26
      Max: =355
      OnChange: |-
        =If(
            gblSel > 0 &&
            LookUp(colFormas, Id = gblSel, Tipo) in ["camara", "camaraI", "sirena"] &&
            sldRot_3.Value <> Coalesce(LookUp(colFormas, Id = gblSel, Ang), 0),
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Ang: sldRot_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      Tooltip: ="Gira el triángulo de cámara y la estrella de sirena."
      ValueFill: =RGBA(0, 62, 108, 1)
```
Panel derecho (L.1302–1386, literal):
```yaml
- lblGrosor_3:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Grosor de línea: " & gblGrosor
- sldGrosor_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =gblGrosor
      Height: =25
      Max: =Max(Round(gblAlto / 25, 0), 10)
      Min: =1
      OnChange: |-
        =Set(gblGrosor, sldGrosor_3.Value);
        If(
            gblSel > 0,
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Grosor: sldGrosor_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 62, 108, 1)
- lblOpacidad_3:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Opacidad: " & gblOpacidad & " %"
- sldOpacidad_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =100
      Height: =25
      Min: =10
      OnChange: |-
        =Set(gblOpacidad, sldOpacidad_3.Value);
        If(
            gblSel > 0,
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Opacidad: sldOpacidad_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      ValueFill: =RGBA(0, 62, 108, 1)
- lblTamano_3:
    Control: Label@2.5.1
    Properties:
      Color: =RGBA(50, 49, 48, 1)
      Font: =Font.'Segoe UI'
      Height: =22
      Size: =11
      Text: |-
        ="Tamaño del texto y numeración: " & gblTam
- sldTam_3:
    Control: Classic/Slider@2.1.0
    Properties:
      Default: =gblTam
      Height: =25
      Max: =Max(Round(gblAlto / 4, 0), 40)
      Min: =8
      OnChange: |-
        =Set(gblTam, sldTam_3.Value);
        If(
            gblSel > 0,
            Patch(
                colFormas,
                LookUp(colFormas, Id = gblSel),
                { Tam: sldTam_3.Value }
            )
        )
      RailFill: =RGBA(220, 220, 220, 1)
      Reset: =gblPulso
      ValueFill: =RGBA(0, 62, 108, 1)
```

| # | Control | Qué controla | Mín. / Máx. | Default | Reset | Cuándo está habilitado | OnChange |
|---|---|---|---|---|---|---|---|
| 1 | `sldX_3` | `X` de la forma seleccionada (lienzo) | 0 / `gblAncho` | X de `gblSel` | `gblPulso` | `gblSel > 0` | Patch de X si cambió |
| 2 | `sldY_3` | `Y` | 0 / `gblAlto` | Y | `gblPulso` | `gblSel > 0` | Patch de Y si cambió |
| 3 | `sldW_3` | `W` (ancho, o desplazamiento en X de línea y flecha) | `-gblAncho` / `gblAncho` | W | `gblPulso` | `gblSel > 0` | Patch de W si cambió |
| 4 | `sldH_3` | `H` | `-gblAlto` / `gblAlto` | H | `gblPulso` | `gblSel > 0` | Patch de H si cambió |
| 5 | `sldSimTam_3` | tamaño del símbolo (W = H) | 8 / `Max(gblAncho, gblAlto)` | `Abs(W)` | `gblPulso` | símbolo seleccionado (lista de 7) | Patch de W y H (con la misma condición) |
| 6 | `sldRot_3` | `Ang` (giro) | 0 / 355 | `Coalesce(Ang, 0)` | `gblPulso` | `camara`, `camaraI`, `sirena` | Patch de Ang si cambió |
| 7 | `sldGrosor_3` | `gblGrosor` y el `Grosor` de la forma seleccionada; también el `Size` del lápiz | 1 / `Max(Round(gblAlto / 25, 0), 10)` (48 / 63) | `gblGrosor` | `gblPulso` | siempre | Set y Patch si hay selección |
| 8 | `sldOpacidad_3` | `gblOpacidad` y la `Opacidad` de la forma seleccionada | 10 / 100 | 100 (no refleja la forma seleccionada) | no tiene (`Reset = false`) | siempre | Set y Patch si hay selección |
| 9 | `sldTam_3` | `gblTam` y `Tam` (texto y número) | 8 / `Max(Round(gblAlto / 4, 0), 40)` (300 / 396) | `gblTam` | `gblPulso` | siempre | Set y Patch si hay selección |

Todos trabajan en unidades de lienzo, así que el zoom no los afecta. Los dos deslizadores nuevos para desplazar la vista (§7) **no** deben llevar `Reset: =gblPulso`.

---

## 7. Diseño de zoom de solo visualización

### 7.1 Requisitos
1. No tocar `gblRecX/Y/W/H` (eso es "Recortar" y define el archivo), ni `colFormas`, ni `colTrazos`, salvo el fijado normal de la tinta.
2. `lblSvg_3.Text` tiene que ser idéntico con y sin zoom, para que el archivo exportado no cambie.
3. Herramientas, rejilla, lápiz, leyenda, recorte y guardado deben funcionar igual con zoom.
4. La rejilla de clics tiene que seguir alineada con la imagen ampliada, aunque `ctnLienzo_3` recorte lo que sobresale (`LayoutOverflow.Hide`, comprobado).
5. Al 100 %, todo debe comportarse exactamente como hoy.

### 7.2 Opciones que se evaluaron

| Opción | Idea | Ventajas | Problemas | Decisión |
|---|---|---|---|---|
| **G1: lupa pura** | Se amplía `imgLienzo_3`. La rejilla tiene el MISMO nc × nf que al 100 %, con celdas Z veces más grandes en pantalla | archivo idéntico; P1 sigue valiendo tras ampliar y desplazar; la cantidad de botones no cambia; los símbolos nacen del mismo tamaño; pocos cambios | la precisión del clic no mejora al ampliar (la celda mide en el lienzo lo mismo que al 100 %) | **Recomendada** |
| G3: precisión fina | Se amplía `imgLienzo_3` y nc/nf crecen con el zoom (celdas de `gblCelda` px) | clics más precisos al ampliar | los botones se multiplican por Z² (al 400 % se pasa de 31 × 23 = 713 a 127 × 95 = 12 065 en 1366×768); hay que cancelar P1 al cambiar el zoom; los símbolos nacerían Z veces más chicos (habría que usar el nc del 100 %); la rejilla del SVG cambiaría con el zoom (y el archivo también, si se guarda con "Ver cuadrícula" activo) | No (solo si se pide precisión, y limitando a 200 %) |
| G2: rejilla solo en la parte visible | Galerías del tamaño de la zona visible, con origen desplazado | precisión fina sin aumentar el costo | obliga a reescribir `btnCelda_3.OnSelect` (P1 en coordenadas de lienzo), la rejilla del SVG pasaría a depender de la vista y el lápiz necesitaría su propia ventana | No (mucho riesgo) |
| Desplazamiento nativo | Contenedor AutoLayout con `LayoutOverflowX/Y = Scroll` y dentro un ManualLayout del tamaño ampliado | rueda del ratón y barras de desplazamiento nativas | hay que mover 5 controles a otro contenedor; no se puede leer ni fijar la posición del desplazamiento; en pantallas táctiles, arrastrar compite con el lápiz y con los botones de la rejilla | No |

### 7.3 Piezas nuevas
- **Variable global `gblZoom`:** 1 = 100 %, en pasos de 0,5, hasta 4.
- **Desplazamiento:** dos deslizadores nuevos, `sldPanX_3` y `sldPanY_3`, con valores de 0 a 100 % (50 = centrado). Se lee directamente su `.Value`, para que la imagen se mueva mientras se arrastra (en el Slider clásico `Value` cambia durante el arrastre; no se comprobó en esta app).
- **Control oculto `rectBaseLienzo_3`:** guarda la geometría del lienzo al 100 % (la fórmula que hoy tiene `imgLienzo_3`). Así no hay que repetir `Min(...)` ni dividir `imgLienzo_3.Width / gblZoom`, cosa que podría dar un `RoundDown` distinto por errores de redondeo.
- **Fila nueva `ctnZoom_3` debajo del lienzo**, con `icoZoomMenos_3`, `lblZoom_3`, `icoZoomMas_3`, `btnZoomRestablecer_3`, `lblPanH_3`, `sldPanX_3`, `lblPanV_3` y `sldPanY_3`. Sigue el mismo estilo que el zoom que ya existe en scrEditorPdf (`Icon.ZoomIn` / `Icon.ZoomOut`).
- **Nombres libres** (comprobado en las 6 pantallas): `rectBaseLienzo_3`, `ctnZoom_3`, `icoZoomMenos_3`, `lblZoom_3`, `icoZoomMas_3`, `btnZoomRestablecer_3`, `lblPanH_3`, `sldPanX_3`, `lblPanV_3`, `sldPanY_3` y `gblZoom`.

### 7.4 Lista completa de cambios por control

| # | Control | Propiedad | Hoy | Nuevo | ¿Necesario? |
|---|---|---|---|---|---|
| 1 | `scrEditorImagenFinal_2` | `OnVisible` | (no existe) | agregar `Set(gblZoom, 1); Reset(sldPanX_3); Reset(sldPanY_3);` | Sí |
| 2 | `rectBaseLienzo_3` (nuevo, dentro de `ctnLienzo_3`) | todas | (no existe) | ver §7.5 | Sí |
| 3 | `imgLienzo_3` | `Width` | `Min(Parent.Width, Parent.Height * gblRecW / Max(gblRecH, 1))` | `rectBaseLienzo_3.Width * Coalesce(gblZoom, 1)` | Sí |
| 4 | `imgLienzo_3` | `X` | `(Parent.Width - Self.Width) / 2` | centrado si cabe; si no, `-(Self.Width - Parent.Width) * sldPanX_3.Value / 100` | Sí |
| 5 | `imgLienzo_3` | `Y` | `(Parent.Height - Self.Height) / 2` | igual, con `sldPanY_3` | Sí |
| 6 | `imgLienzo_3` | `Height`, `Image`, `ImagePosition` | (igual) | sin cambios | No |
| 7 | `imgFoto_3` | todas | (igual) | sin cambios (copia la caja de `imgLienzo_3`) | No |
| 8 | `galFilas_3` | `Items`, `TemplateSize` | nf con `imgLienzo_3.Height` | nf con `rectBaseLienzo_3.Height` | Sí |
| 9 | `galFilas_3` | `X`, `Y`, `Width`, `Height`, `Visible`, `DisplayMode` | (igual) | sin cambios (siguen a `imgLienzo_3`) | No |
| 10 | `galCeldas_3` | `Height`, `Items`, `TemplateSize` | nc/nf con `imgLienzo_3` | nc/nf con `rectBaseLienzo_3` | Sí |
| 11 | `btnCelda_3` | `Height`, `Width` | igual que el anterior | igual que el anterior | Sí |
| 12 | `btnCelda_3` | `OnSelect` | `nc` y `nf` con `imgLienzo_3` | `nc` y `nf` con `rectBaseLienzo_3` (solo esas 2 líneas) | Sí |
| 13 | `btnCelda_3` | `OnSelect`, rama `crop` | (no existe) | agregar `Set(gblZoom, 1); Reset(sldPanX_3); Reset(sldPanY_3);` | Opcional |
| 14 | `penTrazos_3` | `Size` | `gblGrosor` | `gblGrosor * Coalesce(gblZoom, 1)` | Recomendado |
| 15 | `penTrazos_3` | `X`, `Y`, `Width`, `Height`, `Visible` | (igual) | sin cambios (siguen a `imgLienzo_3`) | No |
| 16 | `lblSvg_3` | `Text` (bloque de la rejilla, L.2273–2278) | `nc`, `nf` y `gl` con `imgLienzo_3` | con `rectBaseLienzo_3` | **Sí** (si no, el archivo cambia con el zoom cuando la cuadrícula está visible) |
| 17 | `lblRejilla_3` | `Text` | nc/nf con `imgLienzo_3` | con `rectBaseLienzo_3` | Recomendado (solo informativo) |
| 18 | `lblDiag_3` | `Text` | (no existe) | agregar el porcentaje de zoom (§7.5) | Opcional |
| 19 | `ctnLienzoWrap_3` | `Children` | (no existe) | insertar `ctnZoom_3` entre `ctnLienzo_3` y `lblDiag_3` | Sí |
| 20 | `ctnZoom_3` y sus 8 hijos (nuevos) | todas | (no existe) | ver §7.5 | Sí |
| 21 | `btnLimpiar_3` | `OnSelect` | (no existe) | agregar `Set(gblZoom, 1); Reset(sldPanX_3); Reset(sldPanY_3)` | Opcional |
| 22 | `Timer3` | `OnTimerEnd` | (no existe) | agregar `Set(gblZoom, 1)` | Opcional |
| 23 | `btnFijarTrazos_3`, `btnGuardarEdicion_3`, `btnDeshacer_3`, `btnHerramienta_3`, `galSimbolos_3`, leyenda, deslizadores, confirmación, flujos | (todas) | (igual) | **sin cambios** | No |

### 7.5 Fórmulas concretas (PROPUESTA, en formato pa.yaml)

**OnVisible:** agregar después de `Set(gblVerRejilla, false);` (L.43):
```powerfx
        // ---- Zoom de solo vista: no toca gblRec*, colFormas ni el SVG ----
        Set(gblZoom, 1);
        Reset(sldPanX_3);
        Reset(sldPanY_3);
```

**`rectBaseLienzo_3`:** primer hijo de `ctnLienzo_3`, antes de `imgFoto_3` (con la misma sangría que `imgFoto_3`, 30 espacios):
```yaml
- rectBaseLienzo_3:
    Control: Rectangle@2.3.0
    Properties:
      Fill: =RGBA(0, 0, 0, 0)
      Height: =Self.Width * gblRecH / Max(gblRecW, 1)
      Visible: =false
      Width: |-
        =// Tamano del lienzo al 100 % (la formula que tenia imgLienzo_3.Width).
        // La rejilla de clics y la del SVG se calculan sobre este tamano, asi
        // que no cambian al ampliar y el archivo exportado tampoco.
        Min(
            Parent.Width,
            Parent.Height * gblRecW / Max(gblRecH, 1)
        )
```

**`imgLienzo_3`** (`Height`, `Image` e `ImagePosition` no cambian):
```yaml
Width: =rectBaseLienzo_3.Width * Coalesce(gblZoom, 1)
X: |-
  =If(
      Self.Width <= Parent.Width,
      (Parent.Width - Self.Width) / 2,
      -(Self.Width - Parent.Width) * sldPanX_3.Value / 100
  )
Y: |-
  =If(
      Self.Height <= Parent.Height,
      (Parent.Height - Self.Height) / 2,
      -(Self.Height - Parent.Height) * sldPanY_3.Value / 100
  )
```

**`galFilas_3`** (PROPUESTA derivada de L.615–622):
```yaml
Items: |-
  =Sequence(
      Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1)
  )
ShowScrollbar: =false
TemplateSize: |-
  =imgLienzo_3.Height /
  Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1)
```
**`galCeldas_3`** (PROPUESTA derivada de L.633–649):
```yaml
Height: |-
  =imgLienzo_3.Height /
  Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1)
Items: |-
  =With(
      { f: ThisItem.Value },
      ForAll(
          Sequence(
              Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1)
          ),
          { Col: ThisRecord.Value, Fil: f }
      )
  )
ShowScrollbar: =false
TemplateSize: |-
  =imgLienzo_3.Width /
  Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1)
```
**`btnCelda_3.Height`** (PROPUESTA derivada de L.659–661) y **`btnCelda_3.Width`** (de L.852–854):
```yaml
Height: |-
  =imgLienzo_3.Height /
  Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1)
Width: |-
  =imgLienzo_3.Width /
  Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1)
```
**`btnCelda_3.OnSelect`:** solo cambian las dos primeras líneas del `With`. Se muestra el principio (PROPUESTA derivada de L.663–670); el resto de la fórmula queda igual:
```yaml
OnSelect: |-
  =With(
      {
          nc: Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1),
          nf: Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1),
          col: ThisItem.Col - 1,
          fil: ThisItem.Fil - 1
      },
```
- Todo lo demás se mantiene: `px`, `py`, `sx*`, `sy*` y el tamaño de los símbolos usan `gblRecW / nc`, que no depende del zoom.
- `gblCW`, `gblCH` y `gblDiag` usan `imgLienzo_3.Width / nc`: el tamaño de la celda en pantalla, ya ampliado. Son solo diagnóstico.
- Opcional, en la rama `crop`: después de `Set(gblHayP1, false);` (L.799), agregar `Set(gblZoom, 1); Reset(sldPanX_3); Reset(sldPanY_3);`.

**`penTrazos_3`:**
```yaml
Size: =gblGrosor * Coalesce(gblZoom, 1)
```

**`lblSvg_3.Text`, bloque de la rejilla** (PROPUESTA derivada de L.2270–2298):
```powerfx
If(
    !gblVerRejilla,
    "",
    With(
        {
            nc: Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1),
            nf: Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1),
            gl: Max(Round(gblRecW / Max(rectBaseLienzo_3.Width, 1), 0), 1)
        },
        Concat(
            Sequence(nc + 1, 0),
            "<line x1='" & Round(gblRecX + Value * gblRecW / nc, 0) &
            "' y1='" & Round(gblRecY, 0) &
            "' x2='" & Round(gblRecX + Value * gblRecW / nc, 0) &
            "' y2='" & Round(gblRecY + gblRecH, 0) &
            "' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='" & gl & "'/>",
            ""
        ) &
        Concat(
            Sequence(nf + 1, 0),
            "<line x1='" & Round(gblRecX, 0) &
            "' y1='" & Round(gblRecY + Value * gblRecH / nf, 0) &
            "' x2='" & Round(gblRecX + gblRecW, 0) &
            "' y2='" & Round(gblRecY + Value * gblRecH / nf, 0) &
            "' stroke='#00E5FF' stroke-opacity='0.45' stroke-width='" & gl & "'/>",
            ""
        )
    )
) &
```

**`lblRejilla_3.Text`** (PROPUESTA derivada de L.1631–1643):
```yaml
Text: |-
  =// Estaba comentada y apuntaba a imgLienzo_1, que no existe
  // en esta pantalla (el control se llama imgLienzo_2).
  With(
      {
          nc: Max(RoundDown(rectBaseLienzo_3.Width / gblCelda, 0), 1),
          nf: Max(RoundDown(rectBaseLienzo_3.Height / gblCelda, 0), 1)
      },
      "Rejilla " & nc & " x " & nf & " celdas de " &
      Round(imgLienzo_3.Width / nc, 1) & " x " &
      Round(imgLienzo_3.Height / nf, 1) & " px"
  )
Visible: =gblVerRejilla
```

**`lblDiag_3.Text` (opcional):** en la primera línea del texto, justo antes del primer `& Char(10) &`, agregar `& "  | zoom " & Text(Coalesce(gblZoom, 1) * 100, "0") & "%"`.

**`ctnZoom_3`** (nuevo): va en `ctnLienzoWrap_3.Children`, entre `ctnLienzo_3` y `lblDiag_3`, con la misma sangría que `ctnLienzo_3` (24 espacios):
```yaml
- ctnZoom_3:
    Control: GroupContainer@1.5.0
    Variant: AutoLayout
    Properties:
      FillPortions: =0
      Height: =34
      LayoutAlignItems: =LayoutAlignItems.Center
      LayoutDirection: =LayoutDirection.Horizontal
      LayoutGap: =6
    Children:
      - icoZoomMenos_3:
          Control: Classic/Icon@2.5.0
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            Color: =RGBA(0, 62, 108, 1)
            DisabledColor: =RGBA(200, 200, 200, 1)
            DisplayMode: |-
              =If(
                  IsBlank(gblBase64) || Coalesce(gblZoom, 1) <= 1,
                  DisplayMode.Disabled,
                  DisplayMode.Edit
              )
            Height: =30
            Icon: =Icon.ZoomOut
            OnSelect: |-
              =// La tinta sin fijar se fija ANTES de redimensionar el lapiz:
              // el PenInput no reescala su tinta al cambiar de tamano.
              If(
                  gblHerramienta = "pen" && !IsBlank(penTrazos_3.Image),
                  Collect(
                      colTrazos,
                      {
                          Id: CountRows(colTrazos) + 1,
                          Uri: With(
                              { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                              Mid(j, 2, Len(j) - 2)
                          ),
                          RX: gblRecX, RY: gblRecY,
                          RW: gblRecW, RH: gblRecH
                      }
                  );
                  Reset(penTrazos_3)
              );
              Set(gblZoom, Max(Coalesce(gblZoom, 1) - 0.5, 1))
            Tooltip: ="Alejar (solo vista: no cambia la imagen guardada)"
            Width: =30
      - lblZoom_3:
          Control: Label@2.5.1
          Properties:
            Align: =Align.Center
            Color: =RGBA(0, 62, 108, 1)
            Font: =Font.'Segoe UI'
            FontWeight: =FontWeight.Semibold
            Height: =30
            Size: =10
            Text: =Text(Coalesce(gblZoom, 1) * 100, "0") & " %"
            Width: =52
      - icoZoomMas_3:
          Control: Classic/Icon@2.5.0
          Properties:
            BorderColor: =RGBA(0, 0, 0, 0)
            Color: =RGBA(0, 62, 108, 1)
            DisabledColor: =RGBA(200, 200, 200, 1)
            DisplayMode: |-
              =If(
                  IsBlank(gblBase64) || Coalesce(gblZoom, 1) >= 4,
                  DisplayMode.Disabled,
                  DisplayMode.Edit
              )
            Height: =30
            Icon: =Icon.ZoomIn
            OnSelect: |-
              =If(
                  gblHerramienta = "pen" && !IsBlank(penTrazos_3.Image),
                  Collect(
                      colTrazos,
                      {
                          Id: CountRows(colTrazos) + 1,
                          Uri: With(
                              { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                              Mid(j, 2, Len(j) - 2)
                          ),
                          RX: gblRecX, RY: gblRecY,
                          RW: gblRecW, RH: gblRecH
                      }
                  );
                  Reset(penTrazos_3)
              );
              Set(gblZoom, Min(Coalesce(gblZoom, 1) + 0.5, 4))
            Tooltip: ="Acercar (solo vista: no cambia la imagen guardada)"
            Width: =30
      - btnZoomRestablecer_3:
          Control: Classic/Button@2.2.0
          Properties:
            BorderColor: =RGBA(0, 62, 108, 1)
            Color: =RGBA(0, 62, 108, 1)
            DisplayMode: =If(IsBlank(gblBase64), DisplayMode.Disabled, DisplayMode.Edit)
            Fill: =RGBA(255, 255, 255, 1)
            Font: =Font.'Segoe UI'
            Height: =30
            OnSelect: |-
              =If(
                  gblHerramienta = "pen" && !IsBlank(penTrazos_3.Image),
                  Collect(
                      colTrazos,
                      {
                          Id: CountRows(colTrazos) + 1,
                          Uri: With(
                              { j: JSON(penTrazos_3.Image, JSONFormat.IncludeBinaryData) },
                              Mid(j, 2, Len(j) - 2)
                          ),
                          RX: gblRecX, RY: gblRecY,
                          RW: gblRecW, RH: gblRecH
                      }
                  );
                  Reset(penTrazos_3)
              );
              Set(gblZoom, 1);
              Reset(sldPanX_3);
              Reset(sldPanY_3)
            RadiusBottomLeft: =6
            RadiusBottomRight: =6
            RadiusTopLeft: =6
            RadiusTopRight: =6
            Size: =10
            Text: ="Restablecer"
            Tooltip: ="Volver al 100 % (imagen completa)"
            Width: =90
      - lblPanH_3:
          Control: Label@2.5.1
          Properties:
            Color: =RGBA(50, 49, 48, 1)
            Font: =Font.'Segoe UI'
            Height: =30
            Size: =10
            Text: ="Horiz."
            Width: =44
      - sldPanX_3:
          Control: Classic/Slider@2.1.0
          Properties:
            Default: =50
            DisplayMode: |-
              =If(
                  imgLienzo_3.Width > ctnLienzo_3.Width + 1,
                  DisplayMode.Edit,
                  DisplayMode.Disabled
              )
            FillPortions: =1
            Height: =26
            Max: =100
            Min: =0
            RailFill: =RGBA(220, 220, 220, 1)
            Tooltip: ="Desplaza la vista ampliada a izquierda o derecha"
            ValueFill: =RGBA(0, 62, 108, 1)
      - lblPanV_3:
          Control: Label@2.5.1
          Properties:
            Color: =RGBA(50, 49, 48, 1)
            Font: =Font.'Segoe UI'
            Height: =30
            Size: =10
            Text: ="Vert."
            Width: =40
      - sldPanY_3:
          Control: Classic/Slider@2.1.0
          Properties:
            Default: =50
            DisplayMode: |-
              =If(
                  imgLienzo_3.Height > ctnLienzo_3.Height + 1,
                  DisplayMode.Edit,
                  DisplayMode.Disabled
              )
            FillPortions: =1
            Height: =26
            Max: =100
            Min: =0
            RailFill: =RGBA(220, 220, 220, 1)
            Tooltip: ="Desplaza la vista ampliada hacia arriba (izquierda) o hacia abajo (derecha)"
            ValueFill: =RGBA(0, 62, 108, 1)
```
Los deslizadores de desplazamiento no tienen `OnChange` ni `Reset: =gblPulso`: la X y la Y de `imgLienzo_3` leen su `Value` directamente.

Notas para implementarlo:
- **Fijar la tinta:** el bloque es el mismo de `btnFijarTrazos_3`, con una condición extra, `!IsBlank(penTrazos_3.Image)`, para no crear capas vacías. En el SVG real las capas vacías tienen `Uri` = "", y `IsBlank` considera "" como vacío. Si la condición no funcionara como se espera, lo peor que puede pasar es una capa vacía, como ocurre hoy.
- **La fila nueva quita 42 px de alto a `ctnLienzo_3`** (34 de la fila más 8 de separación). En 1366×768:
  - en la ruta de imagen no cambia nada, porque lo que limita es el ancho (638 × 478,5);
  - en la ruta PDF el lienzo pasa de 450,5 × 583 a 418 × 541, nc × nf pasa de 22 × 29 a 20 × 27, y los símbolos nuevos nacen de unos 61 × 59 en vez de 56 × 55.
  - Nada de lo que se guarda depende de esto. Si se quiere que al 100 % no cambie nada, la misma fila puede ir arriba en `ctnHerramientas_3`, aunque es menos cómodo.
- **Pasos:** 100, 150, 200, 250, 300, 350 y 400 %. Máximo 400 % (o 300 % si se usan tabletas; ver §7.6).
- **Otra forma de desplazar:** iconos de flecha que cambien unas variables `gblPanX` y `gblPanY`. En ese caso X/Y leerían las variables, y los deslizadores tendrían `Default` = la variable y `OnChange` = `Set`. Con esa variante la imagen se movería cuando se dispare `OnChange` (normalmente al soltar el deslizador; no se comprobó), no mientras se arrastra.

### 7.6 Qué pasa con `penTrazos_3` (el lápiz) al ampliar
1. **Posición y tamaño:** su `X/Y/Width/Height` ya son los de `imgLienzo_3` (L.861–867). Con este diseño crece y se desplaza junto con la imagen sin tocarlo. `ctnLienzo_3` recorta lo que sobresale, así que solo se dibuja sobre la parte visible.
2. **Alineación al fijar:** el PNG capturado corresponde a todo el control, es decir, a toda la ventana `gblRec*` ampliada, y se coloca en `RX..RH = gblRec*`. Los 4 bloques de fijado que ya existen siguen siendo correctos sin cambios.
3. **Cambiar el zoom con tinta sin fijar:** el control cambia de tamaño. No está comprobado qué hace un PenInput con su tinta al redimensionarse; lo esperable es que la deje en la misma posición en píxeles, sin escalarla, y quedaría desalineada. Por eso los 3 controles de zoom fijan la tinta antes de cambiar `gblZoom`.
4. **Desplazar con tinta sin fijar:** solo cambian X e Y, y la tinta se mueve con el control (es lo esperable; no se comprobó con la app en marcha). No hace falta fijarla.
5. **Grosor:** sin cambiar nada, un trazo hecho al 400 % mediría un cuarto en unidades de lienzo. Con `Size = gblGrosor * gblZoom`, el trazo final mide lo mismo que uno hecho al 100 %, como ocurre hoy.
6. **Tamaño del lienzo interno:** el PenInput y su PNG crecen con Z².
   - Al 400 % mide unos 2552 × 1914 px en una ventana de 1366×768, y unos 4549 × 3412 px en una de 1920×1080.
   - Eso supone más memoria y un PNG más pesado dentro del SVG y del parámetro que se envía al flujo.
   - En iPad/Safari, los lienzos de más de unos 16,7 Mpx pueden fallar (no se comprobó con el PenInput de Power Apps). Si se usan tabletas, hay que probarlo y, si hace falta, limitar el zoom a 300 % o no permitir más de 200 % con la herramienta "pen".
7. **Alternativa** (si el punto 6 diera problemas): hacer el lápiz del tamaño de la parte visible.
   - Posición y tamaño: `X = Max(imgLienzo_3.X, 0)` y `Width = Min(imgLienzo_3.X + imgLienzo_3.Width, Parent.Width) - Max(imgLienzo_3.X, 0)`; lo mismo para Y.
   - En los 4 bloques de fijado: `RX = gblRecX + (penTrazos_3.X - imgLienzo_3.X) * gblRecW / imgLienzo_3.Width` y `RW = penTrazos_3.Width * gblRecW / imgLienzo_3.Width`; lo mismo para RY y RH.
   - Al 100 % equivale a lo actual. Pero entonces también habría que fijar la tinta antes de cada desplazamiento, y eso obliga a usar variables y `OnChange` en lugar de leer `sldPanX_3.Value` en vivo. Son más cambios y más riesgo, así que no se recomienda como primera opción.
8. Con la herramienta "pen" la rejilla está oculta, así que los botones no interfieren con la tinta.
9. El borde blanco de 1 px del PenInput se dibuja alrededor de todo el control ampliado y casi no se ve; es solo estético.

### 7.7 Por qué no rompe nada (razonamiento)
- **Al 100 %** (`gblZoom = 1`):
  - `imgLienzo_3.Width = rectBaseLienzo_3.Width`, que es la fórmula de hoy.
  - Como `Width ≤ Parent.Width` y `Height ≤ Parent.Height`, X e Y caen en la rama centrada, también como hoy.
  - `rectBaseLienzo_3.Width/Height = imgLienzo_3.Width/Height`, así que nc, nf y `gl` no cambian. El `Size` del lápiz tampoco.
- **Archivo exportado:** después del cambio, `lblSvg_3.Text` solo depende de `gblRec*`, `gblAncho/gblAlto`, las colecciones, las opciones y `rectBaseLienzo_3` (tamaño al 100 %). Nunca de `gblZoom` ni del desplazamiento. Guardar al 400 % o al 100 % produce el mismo texto. Además, los `Items` de las galerías no cambian con el zoom, así que no se vuelven a crear botones.
- **Clics:** nc y nf no cambian con el zoom, y las galerías cubren toda la imagen ampliada en su misma posición. Por eso la celda (col, fil) corresponde a la misma zona de la imagen a cualquier zoom, y `px`, `py`, `sx` y `sy` dan los mismos valores.
- **P1:** `gblP1Col/gblP1Fil` siguen valiendo tras ampliar y desplazar (es la misma rejilla). Se puede marcar P1, ampliar o desplazar, y luego marcar P2.
- **Recorte:** usa la misma rejilla, así que funciona con zoom. El resultado se ve ampliado según `gblZoom`; por eso se sugiere volver al 100 % en la rama `crop`.
- **Rejilla visible:** las líneas del SVG usan los mismos nc y nf, así que quedan alineadas con los botones. En pantalla se ven más gruesas (escaladas por Z), pero en el archivo no cambian.
- **Leyenda:** solo depende de `gblRec*`; con zoom solo se ve más grande.
- **Deslizadores de ajuste, guardado y envío:** trabajan en unidades de lienzo o con `lblSvg_3.Text`, así que no cambian.
- **Costo:** la cantidad de botones no cambia con el zoom (por ejemplo, 31 × 23 = 713 en 1366×768, ruta de imagen).

### 7.8 Pruebas sugeridas
1. Al 100 %: comparar `lblRejilla_3` y la posición de un símbolo con la versión actual, en la ruta de imagen y en la ruta PDF.
2. Colocar un símbolo al 200 % sobre un detalle del plano y pulsar Restablecer: debe seguir sobre el mismo detalle.
3. Rectángulo: marcar P1 al 100 %, ampliar a 300 % y desplazar, marcar P2: debe cubrir el bloque esperado.
4. Recortar con zoom: el `viewBox` exportado debe ser el recorte.
5. Lápiz: dibujar al 200 %, desplazar, seguir dibujando, "Fijar trazos" y Restablecer: los trazos deben quedar alineados y con un grosor parecido al de 100 %.
6. Lápiz: dibujar al 100 % sin fijar y pulsar "+": la tinta debe fijarse antes y quedar alineada.
7. "Ver cuadrícula" al 300 %: las líneas deben coincidir con la celda que se resalta al pasar el ratón.
8. Guardar la misma edición al 100 % y al 300 % (en dos sesiones) y comparar `Len(First(colEditadas).Svg)` o el archivo: deben ser iguales.
9. Leyenda en las 4 esquinas y en los 3 tamaños, con zoom.
10. Salir a Inicio y volver: el zoom debe estar en 100 % y la vista centrada.
11. Lector biométrico: colocarlo, cambiarle el tamaño con `sldSimTam_3`, revisar la leyenda ("Lector biométrico", cuadrado rosado con B) y el PDF consolidado (la B debe salir centrada con el motor de Adobe).
12. Nombres nuevos: la leyenda de los símbolos nuevos debe decir "Cámara fija" y "Cámara PTZ".
13. Tableta (si se usan): lápiz al 300 y 400 %.

---

## 8. Riesgos, defectos que ya existen y preguntas abiertas

### 8.1 Defectos que ya existen (no los introduce el cambio, pero conviene conocerlos)
| # | Defecto | Dónde | Cómo se comprobó |
|---|---|---|---|
| 1 | El ancho de la caja de la leyenda se calcula con el `Texto` de la primera forma, no con el del símbolo | `lblSvg_3` L.2338–2347 | SVG real: caja de 60 con textos largos (§3.5) |
| 2 | "Deshacer" nunca borra formas; solo descarta la tinta sin fijar | `btnDeshacer_3` L.973–994 | lectura del código |
| 3 | El icono para borrar una forma mide 1 px de ancho y no se puede usar | `icoBorrarForma_3.Width: =1` L.308 | YAML y .msapp |
| 4 | Los mensajes de estado (`gblEstado`) no se muestran en ningún control | toda la pantalla | App Checker (`app-UnusedVariables`) |
| 5 | La rejilla cian y la cruz de P1 se guardan en el archivo si están visibles al guardar | `lblSvg_3` L.2065–2082 y 2270–2298 | lectura del código |
| 6 | Cada cambio de herramienta (que no sea pen) agrega una capa de trazo, vacía si no se dibujó nada | `btnHerramienta_3` | SVG real: 2 `<image ... xlink:href=''/>` |
| 7 | Elegir un símbolo con tinta sin fijar no la fija: queda oculta hasta otro evento | `galSimbolos_3.OnSelect` | lectura del código |
| 8 | "Ver cuadrícula" cambia el alto del lienzo (`lblDiag_3`) y con ello nc/nf; si hay un P1 pendiente, P2 usa otra rejilla | `lblDiag_3.Visible` | lectura del código |
| 9 | Se compara Text con Number al buscar nombres duplicados (`ProyID.Value = varProyIDeditado`) | `btnConfEnviar_2`, `Button1` | App Checker (`ErrIncompatibleTypesForEquality`); no se comprobó si llega a detectar duplicados |
| 10 | `varEdición` nunca vuelve a false | scrInicio y el editor | grep |
| 11 | Si llegaran 2 imágenes, `OPPSpdf` solo crearía la segunda | rama verdadera de `Condition` | JSON del flujo (hoy no puede ocurrir: como mucho hay 1 edición) |
| 12 | `ctnConfCard_3.Visible = gblConfirmar` está dentro de `ctnAvisoCreacion` (cuyo Visible es `varAviso`): si alguna vez se activara el aviso, solo se vería el velo | L.2595 | lectura del código (rama que casi nunca se alcanza) |

### 8.2 Riesgos del cambio
- **Que quede alguno de los 10 sitios de nc/nf sin cambiar.** Si `btnCelda_3.OnSelect` y las galerías usan rejillas distintas, con zoom los clics caen en otro lugar. Para comprobarlo, buscar `/ gblCelda` en el YAML final: no debe quedar ninguna aparición de `imgLienzo_3.Width / gblCelda` ni de `imgLienzo_3.Height / gblCelda`. Hoy hay 13, repartidas en 10 propiedades: L.617, 622, 635, 641, 649, 661, 666, 667, 854, 1636, 1637, 2275 y 2276. A ellas se suma `Max(imgLienzo_3.Width, 1)` en L.2277 (`gl`).
- **`gblZoom` vacío antes de que corra OnVisible:** está cubierto con `Coalesce(gblZoom, 1)`.
- **Rendimiento y memoria del PenInput al 400 %** (§7.6).
- **La fila de zoom reduce el lienzo en 42 px.** El efecto es inofensivo y está descrito en §7.5.
- **Sangría al insertar los controles nuevos en el YAML:** los hijos de `ctnLienzo_3` van a 30 espacios y los de `ctnLienzoWrap_3`, a 24.

### 8.3 Preguntas abiertas
1. ¿Qué tono exacto de rosado? Se propone `#FF69B4`, con la "B" en negro.
2. ¿Zoom máximo de 400 % o de 300 %? ¿Pasos de 50 %?
3. ¿La fila de zoom va debajo del lienzo (recomendado) o en el panel derecho (sin cambio de geometría al 100 %)?
4. ¿Hay que volver al 100 % al recortar y al pulsar "Borrar todo"?
5. ¿Se corrige ya el ancho de la leyenda? (cambia el aspecto de los archivos nuevos)
6. ¿Se muestra el nombre del símbolo en la lista "Ajuste fino" en lugar del código?
7. ¿Se usa la app en tabletas con lápiz? Eso define el límite de zoom con la herramienta Lápiz.
8. ¿Hace falta además más precisión de clic al ampliar (opción G3, limitada a 200 %)?
