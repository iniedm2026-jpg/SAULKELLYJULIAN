---
name: opps-pp16-adjuntos-opps
description: "PP-16 OPP-S (26/11/2026): OPPS agrega adjuntos PDF/JPG/PNG en «Editar adjuntos» (En revisión o Comentarios rechazados) con el flujo de INI; nombre _Adjuntado_OPPS; registro en 'OPP-S trazabilidad'; solo scrInicio"
metadata:
  node_type: memory
  type: project
  originSessionId: d737e975-ab2e-4ace-bc7a-4e12c43083d6
  modified: 2026-11-26T23:13:32.812Z
---

Pedido 2026-11-26: que la persona de OPPS pueda agregar un adjunto y editarlo en revisión, con el mismo proceso que cuando INI crea la planta, pero sin crear una planta.
- El usuario pidió ver el plan antes de hacerlo.
- Decidió: el botón va en «En revisión» y en «Comentarios rechazados»; un nombre repetido se bloquea, como la regla del editor; el nombre lleva «_Adjuntado_OPPS» al final; queda un registro en la pantalla de Trazabilidad.

**Proceso de creación que se reutiliza** (sin tocar flujos)
- `OPPSpreCreateMultiples(IDproy, RutaFolder, {name, contentBytes})` sube el archivo y le pone ProyID, editcreate=create, IMG/PDF y AdjuntosPreliminar=Pendiente.
- `OPPScreateMultiples` se dispara solo cuando el archivo está Pendiente y es .pdf. Convierte el PDF con Adobe en PNG por página, en una subcarpeta, con NameFilter. Así lo edita scrEditorPdf.
- RutaFolder tiene la forma «OPPSrepositorio/<carpeta>», sin barra final. Se vio en el historial de ejecuciones.
- Los flujos usan conexiones Embedded, así que «Created By» es el dueño del flujo y no la persona de OPPS. Por eso quién agregó el archivo se guarda en Trazabilidad.

**Cambio en scrInicio** (pp16/generar.py, sobre la publicada 20261126T223344Z)
- btnAgregarAdjOPPS va en Container7, columnas 10-11. Combobox1 pasó de terminar en la columna 12 a la 10; es la única línea existente que cambió.
- Ventana ctnAgregarAdjOPPS: frmAgregarAdjOPPS es un formulario nuevo sobre 'OPP-S trazabilidad'. Tiene una tarjeta Title oculta (ClassicTextualEdit) y la de adjuntos.
- btnSubirAdjOPPS valida, en este orden: que haya archivos, OPPS y estado, extensión pdf/jpg/jpeg/png, carpeta del proyecto, nombres repetidos entre los elegidos y nombre que ya existe en el proyecto (colAdjOPPSExist por ProyID.Id).
- Después de validar hace SubmitForm. En OnSuccess: Patch(LastSubmit) con Estado «Adjunto agregado por OPPS», ModificadoPor, Seguimiento, TipoAdjuntos «Adjuntados por OPPS» y AdjuntosJSON (Adjunto→Nombre nuevo); luego ForAll con OPPSpreCreateMultiples. Si falla el registro, no se sube nada.
- tmrAdjOPPS refresca la biblioteca cada 10 s, hasta 6 veces o hasta que aparezcan los archivos.
- Los flujos de consolidado y finalizar revisión buscan en trazabilidad por estados reales, así que este registro no los afecta.

**Entrega:** D:\FLUJOS OPPS\OPP-S entrega final\01_App_pantallas\PP-16_26-11\scrInicio.pa.yaml (219.330 bytes). Respaldo previo de la app 223344Z y de los 16 flujos (flujos_antes_PP-16) en las dos carpetas de respaldo del 26/11.

**Pruebas** (pp16/prueba)
- verificar_pfx: 0 errores. PaYaml: OK.
- bind16 es una copia de PfxBind con OPPSproyectos, 'OPP-S trazabilidad', el formulario y el flujo. Las 18 fórmulas nuevas dan 0 errores, y detecta errores metidos a propósito.
- logica.py usa mut/ (PfxMut16 con Notify y el flujo simulados) y prueba 9 casos de Subir más el registro. timer.py prueba el temporizador.

**Pendiente de comprobar en real:** que los usuarios OPPS tengan permiso para crear elementos en 'OPP-S trazabilidad'. Hasta hoy solo escribían ahí los flujos.

**How to apply:** si se toca scrInicio otra vez, partir de la publicada. Ver [[opps-entrega-final]] y [[opps-proyecto-ids]].
