# Asig_RMCID y Asig_RMCID_Terminado — asignación de correos del buzón RMCID

## Qué es

Dos flujos de IN_Prod.

### Asig_RMCID

Se llamaba «Outlook»; el usuario lo renombró el 12/10/2026.

- **Disparador**: «Cuando llega un correo nuevo (V3)» al buzón RMCID.
- **Conversaciones**: solo procesa el **primer** correo de cada conversación. Para eso busca otros mensajes de la
  conversación en el buzón y en la columna `ConversacionOrigen` de la lista **Asignaciones_RMCID**.
- **Lectura**: lee el mensaje por Graph `/me/messages/{id}` y lo resume con un prompt de AI Builder.
- **A quién asigna**: a la persona **más antigua** con `Ultima_asignacion` de más de 14 días, de la lista de personas
  del sitio InventariodeEquipo. Si nadie cumple, publica una tarjeta en Teams y espera a que el responsable elija. Esa
  acción debe ser de tipo `OpenApiConnectionWebhook`.
- **Correo de asignación** (desde el 16/10): se envía por Graph con los adjuntos del original, incluidas las imágenes
  inline con `contentId`. `Send_an_email_(V2)` no admite imágenes `cid` y quedó solo como respaldo.
- **Registro** (desde el 23/10): el correo se crea como borrador y luego se envía, para guardar
  `ConversacionAsignacion` en Asignaciones_RMCID.
- **Columnas** de Asignaciones_RMCID: Estado (Asignada/Terminada), CorreoAsignado, ConversacionOrigen,
  ConversacionAsignacion, FechaTerminado y ComentarioCierre.

### Asig_RMCID_Terminado

Creado el 23/10/2026.

1. Se dispara con un correo nuevo cuyo asunto contiene «Asignación para» y que no envió la cuenta propietaria.
2. Lee la respuesta (`uniqueBody` en texto).
3. Busca la asignación por `ConversacionAsignacion`, o por remitente más el nombre que aparece en el asunto.
4. Si quien escribe es el asignado, clasifica el texto con el prompt de sistema «AI Classify».
5. Si la respuesta dice que terminó, pone Estado = Terminada y llena FechaTerminado y ComentarioCierre.

## Versión incluida

`ENTREGABLE\`: las dos definiciones vivas, modificadas el 23/10/2026 a las 18:49 y 19:09 UTC y descargadas el
11/12/2026. El Asig_RMCID vivo es idéntico al verificado tras publicar el 23/10.

## FUENTE

- `2026-10-23\` — cambios del 23/10:
  - `modificar_asig.cjs`: primer correo por conversación y registro de conversaciones.
  - `construir_terminado.cjs`: genera Asig_RMCID_Terminado.
  - `columnas_asignaciones.mjs`: crea las columnas de seguimiento.
  - `probar_clasificacion.mjs`: 17 frases de prueba del clasificador.
  - Lecturas de historial y de prompts.

  Importan `../herramientas/flujo_temporal.mjs`, que en este repositorio está en `..\..\_HERRAMIENTAS\`.
- `2026-10-16_adjuntos\modificar.cjs` — envío por Graph con adjuntos e imágenes inline.

## Pendientes y dudas

- La clasificación se probó con 17 frases, pero no hubo una prueba real de extremo a extremo de Asig_RMCID_Terminado.
- El texto de los prompts de AI Builder no tiene copia local: está en AI Builder del entorno.
- El 19/10 un filtro del disparador descartó un reenvío (FW:). Por eso el 23/10 se quitó el filtro RE:/FW: y se pasó a
  la regla del «primer correo de la conversación».
