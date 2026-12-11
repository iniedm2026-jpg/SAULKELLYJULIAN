/* Actividades de mantenimiento (cap. 24).
   fuente: 'oficial' (wiki H2S «Periodic maintenance», consultada 02-12-2026) | 'acp' (sugerencia institucional)
   dias / horas: intervalo programado. tipo: 'programada' | 'evento' (checklist sin calendario)
   verificado: false → se muestra en gris (pendiente de verificación). */
var H2S = window.H2S = window.H2S || {};

H2S.maintGroups = [
  { id: 'antes', t: 'Antes de cada impresión' }, { id: 'despues', t: 'Después de cada impresión' },
  { id: 'semanal', t: 'Semanal' }, { id: 'mensual', t: 'Mensual' }, { id: 'trimestral', t: 'Trimestral / por horas' },
  { id: 'desgaste', t: 'Por consumo o desgaste' }, { id: 'reparacion', t: 'Después de una reparación' }, { id: 'transporte', t: 'Después de transportar' }
];

H2S.maintActivities = [
  // Evento: antes / después
  { id: 'pre-check', g: 'antes', tipo: 'evento', nombre: 'Checklist antes de imprimir', fuente: 'acp', frecuencia: 'Cada impresión', verificado: true, cap: '26.1' },
  { id: 'post-check', g: 'despues', tipo: 'evento', nombre: 'Checklist después de imprimir', fuente: 'acp', frecuencia: 'Cada impresión', verificado: true, cap: '26.2' },
  // Semanal
  { id: 'placa-lavado', g: 'semanal', tipo: 'programada', dias: 7, nombre: 'Lavado de la placa con agua y detergente', componente: 'Placa de impresión', fuente: 'acp', frecuencia: 'Semanal (sugerencia ACP)', verificado: true, cap: '19.4' },
  { id: 'residuos', g: 'semanal', tipo: 'programada', dias: 7, nombre: 'Vaciar el recipiente de residuos de purga', componente: 'Salida de residuos', fuente: 'acp', frecuencia: 'Semanal (sugerencia ACP)', verificado: true, cap: '19.6' },
  { id: 'extrusor', g: 'semanal', tipo: 'programada', dias: 7, nombre: 'Revisar y limpiar el engranaje del extrusor', componente: 'Extrusor', fuente: 'oficial', frecuencia: 'Semanal según la sección de consumibles; la tabla indica 3 meses (discrepancia oficial)', verificado: false, cap: '19.9' },
  { id: 'humedad-almacen', g: 'semanal', tipo: 'programada', dias: 7, nombre: 'Revisar humedad del almacenamiento y desecantes', componente: 'Almacén de filamentos', fuente: 'acp', frecuencia: 'Semanal (sugerencia ACP por el clima de Panamá)', verificado: true, cap: '17.8' },
  // Mensual
  { id: 'eje-x', g: 'mensual', tipo: 'programada', dias: 30, nombre: 'Limpiar y lubricar con aceite la guía lineal del eje X', componente: 'Guía lineal X', fuente: 'oficial', frecuencia: 'Cada mes', verificado: true, cap: '20.5' },
  { id: 'inspeccion-visual', g: 'mensual', tipo: 'programada', dias: 30, nombre: 'Inspección visual de correas, cables, PTFE y protector de silicona', componente: 'General', fuente: 'acp', frecuencia: 'Mensual (sugerencia ACP)', verificado: true, cap: '19.11' },
  { id: 'respaldo-perfiles', g: 'mensual', tipo: 'programada', dias: 30, nombre: 'Respaldar perfiles y proyectos aprobados', componente: 'Bambu Studio', fuente: 'acp', frecuencia: 'Mensual (sugerencia ACP)', verificado: true, cap: '22.5' },
  { id: 'ams-desecante', g: 'mensual', tipo: 'programada', dias: 28, nombre: 'Cambiar o regenerar el desecante del AMS 2 Pro', componente: 'AMS', fuente: 'oficial', frecuencia: 'Cada 4–6 semanas o al saturarse el indicador (si hay AMS)', verificado: true, cap: '19.13' },
  { id: 'vision', g: 'mensual', tipo: 'programada', dias: 14, nombre: 'Motion Accuracy Calibration con Vision Encoder', componente: 'Calibración', fuente: 'oficial', frecuencia: 'Cada 2 semanas (solo si existe el accesorio)', verificado: true, cap: '10.8' },
  // Trimestral / horas
  { id: 'eje-y', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Lubricar con aceite las varillas del eje Y', componente: 'Varillas Y', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '20.6' },
  { id: 'eje-z', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Grasa en husillos Z y aceite en varillas lisas Z', componente: 'Eje Z', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '20.7' },
  { id: 'exterior', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Limpiar exterior, pantalla, cama y cabezal', componente: 'General', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '19.3' },
  { id: 'camaras', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Limpiar cámaras (Toolhead, Live View, BirdsEye)', componente: 'Cámaras', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '19.8' },
  { id: 'marco', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Limpiar marco superior, sensores de llama, paneles y forros', componente: 'Cámara de impresión', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '19.3' },
  { id: 'ventilacion', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Limpiar ventilador auxiliar, cubierta del filtro, rejilla y ventilador de escape', componente: 'Ventilación', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '19.7' },
  { id: 'purga', g: 'trimestral', tipo: 'programada', dias: 90, nombre: 'Limpiar residuos del limpiador de boquilla y del paso de los forros', componente: 'Sistema de purga', fuente: 'oficial', frecuencia: 'Cada 3 meses', verificado: true, cap: '19.6' },
  { id: 'filtro', g: 'trimestral', tipo: 'programada', dias: 60, horas: 1440, nombre: 'Reemplazar el filtro de carbón activado', componente: 'Filtro de aire', fuente: 'oficial', frecuencia: 'Cada 1440 h de impresión o 60 días', verificado: true, cap: '19.7' },
  { id: 'correas', g: 'trimestral', tipo: 'programada', nombre: 'Verificar la tensión de correas', componente: 'Correas', fuente: 'oficial', frecuencia: 'Sin frecuencia publicada: la impresora la monitorea durante la calibración', verificado: false, cap: '20.8' },
  // Desgaste / consumo
  { id: 'cold-pull', g: 'desgaste', tipo: 'evento', nombre: 'Cold pull del hotend', componente: 'Hotend', fuente: 'oficial', frecuencia: 'Cada 5 bobinas sin fibra o 2 con fibra de carbono', verificado: true, cap: '18.5' },
  { id: 'cuchilla', g: 'desgaste', tipo: 'evento', nombre: 'Revisar la cuchilla del cortador', componente: 'Cortador', fuente: 'oficial', frecuencia: 'Cada 3–5 bobinas (1–2 con abrasivos); reemplazo a las 10–15 bobinas (discrepancia oficial)', verificado: false, cap: '19.9' },
  { id: 'silicona', g: 'desgaste', tipo: 'evento', nombre: 'Reemplazar limpiador de boquilla o protector de silicona', componente: 'Consumibles', fuente: 'oficial', frecuencia: 'Si están dañados', verificado: true, cap: '19.5' },
  { id: 'placa-reemplazo', g: 'desgaste', tipo: 'evento', nombre: 'Reemplazar la placa de impresión', componente: 'Placa', fuente: 'acp', frecuencia: 'Al perder adhesión o presentar daños', verificado: true, cap: '11.12' },
  // Reparación / transporte
  { id: 'post-reparacion', g: 'reparacion', tipo: 'evento', nombre: 'Calibración completa e impresión de prueba tras una reparación', componente: 'General', fuente: 'acp', frecuencia: 'Después de cada reparación', verificado: true, cap: '10.10' },
  { id: 'post-transporte', g: 'transporte', tipo: 'evento', nombre: 'Retirar seguros, inspeccionar y recalibrar tras un traslado', componente: 'General', fuente: 'acp', frecuencia: 'Después de cada traslado', verificado: true, cap: '24.9' }
];
