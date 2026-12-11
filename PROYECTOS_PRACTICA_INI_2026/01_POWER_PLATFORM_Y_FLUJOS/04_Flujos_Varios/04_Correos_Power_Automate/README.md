# Correos por Power Automate (conector Mail) — cambio en OPP-S y Gestión de Entregables

## Qué es

El 23/11/2026 el usuario pidió: «haz que todo lo envíe power automate, tanto para OPPS como para Entregables.
absolutamente todo». Antes, los correos salían por Office 365 Outlook con la cuenta de trabajo propietaria.

Se cambiaron **17 acciones SendEmailV2** (Outlook) por **SendEmailV3 del conector Mail**. Mail envía como «Microsoft
Power Automate». El cambio tocó 11 flujos de IN_Prod:

- **OPP-S**: OPPSconsolidadoPDF, OPPSfinalizarRevisión, OPPScreateEncargado, OPPScreateFolderProy,
  OPPSdiasFaltantesDiario y OPPSdiasfaltantes.
- **Gestión de Entregables**: ENTnotificarEstado, ENTnotificarComentario, ENTnotificarEquipo, ENTrecordatorioSemanal
  y ENTreemplazarArchivo.

Esta subcarpeta guarda el **método y el resultado del cambio**. Los flujos completos y vigentes de cada app están en
sus proyectos: `..\..\01_…OPP-S` y `..\..\02_Gestion_Entregables_v2`.

## Adaptaciones (Mail no es igual a Outlook)

- **No hay importancia.** Donde era High, el asunto lleva «IMPORTANTE - » después de [ESI]/[Entregables]. La excepción
  es el aviso URGENTE de OPPSdiasfaltantes.
- **Un solo adjunto.**
  - OPPSfinalizarRevisión pone los informes como enlaces en el cuerpo.
  - OPPSconsolidadoPDF adjunta solo el documento final y pone los informes como enlaces.
  - Su respaldo `_sin_informe` va sin adjunto y con un enlace al adjunto del proyecto (para PDF de más de 10 MB).
- Cada envío tiene `retryPolicy` fija de PT1M ×10.
- **Corrección de las 17:17 UTC**: Mail V3 rechaza `cc: null` con un 400. Se cambió por `''` en 5 flujos (los de
  `modificado_cc`). Se descubrió porque falló el correo «Completado» del ciclo del manual. La corrida se reenvió y
  salió bien (19:54 UTC).
- **Límites por conexión**: 100 llamadas cada 24 h y 5 cada 5 min. En 30 días se midieron 102 correos, con un máximo
  de 34 en un día y 4 en 5 min (`DOCUMENTACION\envios_30d.json`).
- Cada correo trae un enlace de baja que no se puede quitar. Si alguien lo usa, deja de recibir los correos de Power
  Automate.

## Versión incluida

`ENTREGABLE\flujos_resultado\*.json`: los 11 flujos tal como se publicaron el 23/11/2026. Para los 5 corregidos por
`cc`, es la versión de `modificado_cc`. El 11/12/2026 se comprobó que los 6 OPPS son idénticos a la versión viva del
03/12/2026. Las fechas de `pa_list_flows` del 11/12 (16:36–17:17 UTC del 23/11) coinciden con esta publicación.

## FUENTE

| Archivo | Para qué |
|---|---|
| `descargar.mjs` | Solo lectura: descarga todos los OPPS* y ENT* y lista sus acciones de correo |
| `inventario.py` | Inventario de las acciones SendEmailV2 |
| `transformar.py` | Hace el cambio de Outlook V2 a Mail V3 con las adaptaciones (importancia, adjuntos, reintentos) |
| `diff.py` | Diferencias entre el original y el modificado |
| `verificar.mjs` | Compara lo publicado con `modificado/` y confirma que ningún flujo usa SendEmailV2 |
| `volumen.mjs` | Cuenta los correos de 30 días y los picos por día y por 5 min |

## Regla para flujos nuevos

En OPP-S y Entregables use **Mail SendEmailV3**: `request/to`, `request/cc` (nunca `null`), `subject`, `text`,
`files`, `filenames`. No use Outlook. Si el volumen crece, reparta los flujos en una segunda conexión Mail.
