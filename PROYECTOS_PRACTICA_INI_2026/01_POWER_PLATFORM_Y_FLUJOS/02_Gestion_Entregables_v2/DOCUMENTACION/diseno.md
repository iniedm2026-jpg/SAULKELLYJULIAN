# Diseño Entregables v2 (notas de trabajo, no se entrega)

Sitio: https://pancanal.sharepoint.com/sites/ENTgestionEntregables (IN_Prod). App GestionEntregables 3d28b61a (publicada 20261020T153915Z), powerfxv1=false.
Respaldo: D:\FLUJOS OPPS\Entregables\00_Respaldo_19-11-2026. Trabajo: D:\ClaudeTemp\Entregables.

## Categorías (sigla)
Diseño conceptual (DC) · Diseño de plano final (DPF) · Especificación (E) · Plano final y especificaciones (PFE) · Informe técnico (IT)

## Secciones
INIEDM · INIEEE · INIESM

## Roles por entregable
Responsable (ingeniero que lo crea y sube el archivo) → Supervisor (lo elige el responsable) → Editores (agregados) → Gerente (lo agrega el supervisor) · Informado (solo ve). Admin = fila de ENTencargados con Rol Admin y Activo.

## Estados
En edición → Pendiente de revisión → En revisión → (Aprobar) Completado | (Rechazar) Con observaciones → (corregir, Enviar a revisión) …  · Anulado
NivelRevision: Supervisor | Gerencia (quién revisa en Pendiente/En revisión).
- Pendiente de revisión → En revisión: automático cuando el revisor actual abre el detalle.
- Supervisor en revisión puede: Aprobar, Rechazar, Enviar a gerencia (aprobación: Nivel Gerencia, Pendiente de revisión) o Solo informar al gerente (Informado).
- Gerente en revisión: Aprobar, Rechazar, Subir versión.
- Con observaciones conserva NivelRevision; "Enviar a revisión" deja elegir Supervisor o Gerente (si hay gerente).
ResponsableActualEmails: En edición/Con observaciones = responsable + editores; Pendiente/En revisión = supervisor o gerente según nivel; Completado/Anulado = vacío.
Listas de correos en texto: ";a@x;b@x;" (minúsculas) para buscar con ";"&yo&";" in campo.

## Nombres de archivo
Carpeta: {SIGLA}_{Nombre}_{dd_MM_yyyy_HH_mm} · Archivo: {SIGLA}_{nombre sin ext}_{dd_MM_yyyy_HH_mm_ss}.{ext} (hora Panamá) · Código: {SIGLA}-{yyyyMMdd}-{HHmmss}

## Listas (cambios)
ENTentregables + Categoria(Choice) Sigla NivelRevision(Choice) EncargadoSeccion SupervisorEmail SupervisorNombre SupervisorSeccion GerenteEmail GerenteNombre GerenteSeccion EditoresEmails(Note) EditoresNombres(Note) InformadosEmails(Note) ResponsableActualEmails(Note) ResponsableActualNombres(Note) EnviadoPorEmail EnviadoPorNombre FechaEstado(DateTime); Estado: choices nuevas.
ENTencargados + EntregableID(Number) Seccion(Choice) NotificarAlta(Boolean); Rol: + Responsable Supervisor Editor Gerente Informado Admin.
ENTcomentarios (nueva): EntregableID Codigo Comentario(Note) AutorEmail AutorNombre DestinatariosEmails(Note) DestinatariosNombres(Note) Modo(Choice En la app|Correo prioridad alta) LeidoPor(Note) Version EstadoEntregable.
ENTversiones, ENThistorial, ENTrepositorio: se reutilizan.

## Flujos
ENTcrearEntregable (actualizar) · ENTreemplazarArchivo (actualizar: nueva versión + correo) · ENTnotificarEstado (actualizar: correo por cada cambio de estado/nivel) · ENTtrazabilidad (actualizar columnas rastreadas) · ENTrecordatorioSemanal (nuevo, diario 7:00, cada 7 días en el mismo estado) · ENTnotificarComentario (nuevo: Modo Correo → prioridad alta) · ENTnotificarEquipo (nuevo: alta de editor/gerente/informado con NotificarAlta).
No se tocan: ENTcrearProyecto, ENTagregarEquipo, ENTsetupSharePoint.

## Pantallas
scrInicioEnt (vista: Mis pendientes / Por revisar / En los que participo / Completados / Todos[admin]; búsqueda, categoría, estado, sección; tarjeta: sigla+nombre, enviado por → recibido por, motivo, responsables con sección, fechas, estado; popup de comentarios nuevos "En la app").
scrCrearEnt (datos, categoría→sigla, mi sección, supervisor+sección, editores+sección, archivo, vista previa del nombre; Guardar en edición / Guardar y enviar a revisión).
scrDetalleEnt (info, acciones por rol/estado, popups: versión, enviar a revisión, aprobar, rechazar, gerencia, editores, supervisor, comentario, anular; galerías equipo, versiones, comentarios, historial).
scrUsuariosEnt queda obsoleta (no se navega a ella).
