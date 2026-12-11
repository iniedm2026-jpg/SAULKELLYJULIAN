---
name: opps-pp12-simbolos-estandar
description: "PP-12 OPP-S (26/11/2026): 22 símbolos estándar en blanco y negro con halo, por carpetas desplegables en el editor; solo cambia scrEditorImagenFinal_2"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T17:45:22.547Z
---

Pedido 2026-11-26: reemplazar los símbolos del editor por los de «D:\Proyectos práctica JFUMAROLA\OPP-S\símbolos sugeridos\símbolos requeridos\símbolos y sus divisiones para su visualización.png».
- Requisitos: sin colores, visibles a 2 px sin perder resolución, que no se confundan con las líneas negras del plano, mejoras 1 a 4 y nada más que los símbolos.
- Categorías: Control de acceso 10, Alarma 10 y Video 2.
- Preparado sobre la publicada 20261124T221611Z. El usuario lo publicó el 26/11 como 20261126T171441Z; los ajustes siguientes están en [[opps-pp13-ajustes-simbolos]].

**Entrega y respaldo**
- Entrega: D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-12_26-11\scrEditorImagenFinal_2.pa.yaml. Es la única pantalla que cambia: no hay listas ni flujos nuevos.
- Respaldo previo (app, 16 flujos, entrega, generadores pp11 y fuentes del manual):
  - D:\FLUJOS OPPS\OPP-S entrega final\07_Respaldo_26-11-2026
  - …\símbolos requeridos\Respaldo OPP-S 26-11-2026

**Diseño**
- Código del símbolo: "s|e:<clave>||#000000|e". Como empieza con "s|", vale en las 34 listas, Timer3 y la leyenda sin tocarlas.
- Plantillas SVG de 100×100 en colSimEst (OnVisible). Marcas: {k} tinta, {n} detalle fino, {t} halo de letras.
- Se dibuja en dos pasadas: halo blanco y luego tinta negra con relleno blanco.
- Grosor del contorno: max(min(1 px, 8 %), Round(s/25)). Grosor del detalle: 5 %. Halo: 1 px por lado (s/4 en los chicos).
- El cuadro se alinea a píxeles y el contorno queda dentro de él.
- Leyenda: los símbolos con letras se dibujan al 70 %.
- Giran: barrera, lazo, sirena, infrarrojo y CCTV.
- galSimbolos_3 usa carpetas: filas EsCat, lblSimCarpeta_3 y gblSimAbiertas; Items ordenados por Ord.
- Los 8 de siempre se excluyen del selector, pero se siguen dibujando. Los de scrSimbolos van en «Otros símbolos».
- Para no crecer, se redujo a la mitad la sangría de lblSvg_3.Text, imgFantasma_3.Image y galSimbolos_3.OnSelect.
  - Resultado: 737.945 bytes, por debajo de los 739.156 de la PP-11, que se pegó bien.
  - La de 762 mil dio PA1001; no se sabe qué límite falla.

**Generadores y pruebas** (D:\ClaudeTemp\OPPS-final\pp12)
- Generadores: estandar.py (plantillas y dibujo en Python), estandar_pfx.py y generar.py.
- prueba/verificar.sh hace todo:
  - 176 casos con el Power Fx igual al de Python;
  - PfxBind;
  - corpus de 67 archivos idéntico a la publicada y en ida y vuelta;
  - archivo sintético de 140 formas idéntico al reabrirlo.
- Catálogo con listas de ejemplo: prueba/eval/catalogo.py.
- pfx_run acepta "simest" en el JSON (respaldo Program.cs.antes_pp12). pfx_bind modela colSimEst, colSimFilas y gblSimAbiertas (respaldo Program.cs.antes_pp12).
- Capturas con Edge sin ventana: prueba/captura.sh, perfil pp12/edgeprof.

**Why:** pedido explícito del usuario. Lo ya colocado debe seguir igual.
**How to apply:** si se toca el editor otra vez, cuidar el tamaño, partir de la publicada y volver a correr verificar.sh. El manual (B4 y B9) aún nombra los 8 símbolos viejos. Ver [[opps-pp11-simbolos]], [[opps-manual-usuario]] y [[opps-entrega-final]].
