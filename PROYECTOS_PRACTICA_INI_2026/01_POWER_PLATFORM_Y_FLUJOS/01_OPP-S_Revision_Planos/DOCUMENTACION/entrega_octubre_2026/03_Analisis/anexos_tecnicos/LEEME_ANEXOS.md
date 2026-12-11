# Anexos técnicos (análisis previos)

Son los análisis detallados que se hicieron **antes** de implementar los cambios. Sirven como documentación técnica: copias literales de fórmulas y JSON, evidencias y alternativas evaluadas.

**Las decisiones finales están en `LEEME_ENTREGA.md`, en la raíz de la entrega.** Cuando un anexo propone algo distinto, manda lo implementado. Diferencias principales:

| Anexo | Tema | Diferencias entre la propuesta y lo implementado |
|---|---|---|
| A_flujos_correo | Correos de cambio de estado | Se implementó tal como se propuso: [ESI], enlace nuevo, botón, tabla reparada y color corregido. |
| B_inicio | Pantalla de inicio, roles y combo Admin | Se agregó la opción "(Todas las personas)". El orden y los contadores pasaron a calcularse por fecha de vencimiento. |
| C_editor | Zoom y símbolos del editor | Se eligió un zoom de solo vista con ventana `gblVis*` y botones − / + / 100 % / desplazamiento, además de la herramienta "Zoom (ver)". No se usó la variante "lupa pura" (G1). |
| D_crear_otras | Límite de 21 días, OPPScreateFolderProy y navegación | La fecha se envía en formato ISO (`yyyy-mm-dd`). Se corrigió la búsqueda del combo INI y el flujo de creación. |
| E_dias_faltantes | Flujo diario | No se creó una lista de avisos: el flujo solo actúa cuando `Dias_Faltantes` cambia. El aviso de última semana se recupera si un día no hubo ejecución. |
| G_arrastre | Mover símbolos con el mouse | Implementado en la pantalla nueva `scrEditorImagenMover`. Las indicaciones aparecen en el panel derecho. |
