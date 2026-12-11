/* =====================================================================
   Actividades del calendario interactivo de mantenimiento (MDX.mant).
   fuente: MODIX = instrucción o frecuencia publicada por Modix;
           COMP  = ficha del fabricante del componente;
           ACP   = recomendación propuesta para el entorno de la ACP (no es requisito del fabricante).
   fuenteTxt indica de dónde sale la frecuencia. Detalle en los capítulos 21 a 29.
   ===================================================================== */

/* ---------- Antes de cada impresión ---------- */
MDX.mant({ id: 'a-limpiar-cama', n: 'Limpiar la lámina PEI con IPA antes de calentar la cama', comp: 'Cama y PEI', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/guia/limpiar-cama',
  obs: 'IPA de 90 % o más, con la cama fría. No usar acetona.' });
MDX.mant({ id: 'a-engranaje', n: 'Revisar y limpiar los engranajes de tracción de ambos extrusores', comp: 'Extrusores', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/guia/limpiar-extrusores',
  obs: 'Sin restos de filamento entre los dientes; cepillo de latón.' });
MDX.mant({ id: 'a-boquillas', n: 'Boquillas limpias y sin plástico sobre el bloque calefactor', comp: 'Hotends y boquillas', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/guia/limpiar-boquillas',
  obs: 'Plástico por encima del bloque indica fuga: no imprimir y aplicar el apriete en caliente.' });
MDX.mant({ id: 'a-ventiladores', n: 'Ventiladores de disipador en marcha y ventilador de capa bien posicionado', comp: 'Ventiladores', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-plan/antes-imprimir',
  obs: 'El ventilador del disipador arranca al superar unos 45 °C.' });
MDX.mant({ id: 'a-bltouch', n: 'BLTouch: pin ligeramente visible y LED rojo encendido', comp: 'Sensores', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-sensores/bltouch',
  obs: 'Si no se cumple, no imprimir y reportar.' });
MDX.mant({ id: 'a-ptfe-filamento', n: 'Tubos PTFE sin enredos; filamento correcto, suficiente y sin nudos', comp: 'Filamento y PTFE', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-extrusores/recorrido',
  obs: 'Revisar también el paso por los detectores de atasco.' });
MDX.mant({ id: 'a-homing', n: 'Presencia del operador durante la referencia de ejes y la primera capa', comp: 'General', grupo: 'antes', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: antes de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-plan/antes-imprimir',
  obs: 'Modix no recomienda iniciar la referencia ni la impresión de forma remota.' });

/* ---------- Después de cada impresión ---------- */
MDX.mant({ id: 'd-pei', n: 'Retirar la pieza correctamente e inspeccionar la lámina PEI', comp: 'Cama y PEI', grupo: 'despues', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Pre-printing checklist y guía de la lámina PEI: después de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-plan/despues-imprimir',
  obs: 'Sin palancas metálicas contra el PEI. Anotar rayones, burbujas o zonas brillantes.' });
MDX.mant({ id: 'd-fallas', n: 'Después de una falla: revisar BLTouch, movimiento libre y referencia de ejes', comp: 'General', grupo: 'despues', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Pre-printing checklist: después de una impresión fallida', aut: 'OPERADOR', proc: '#/cap/mant-plan/despues-imprimir',
  obs: 'Si hubo choque, aplicar también la actividad de reparación «después de un choque».' });
MDX.mant({ id: 'd-limpieza-residuos', n: 'Retirar purgas y residuos del área de cabezales y cama', comp: 'General', grupo: 'despues', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Pre-printing checklist: después de cada impresión', aut: 'OPERADOR', proc: '#/cap/mant-plan/despues-imprimir',
  obs: 'Evitar que caigan restos hacia husillos y guías Z.' });
MDX.mant({ id: 'd-guardar-filamento', n: 'Guardar el filamento en recipiente hermético con desecante', comp: 'Filamento y PTFE', grupo: 'despues', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP por la humedad de Panamá; Modix asocia la humedad con filamento quebradizo y atascos', aut: 'OPERADOR', proc: '#/cap/mant-plan/clima-panama',
  obs: 'Recomendación propuesta, no requisito del fabricante.' });
MDX.mant({ id: 'd-bitacora', n: 'Registrar horas de impresión e incidencias en la bitácora', comp: 'General', grupo: 'despues', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: necesaria para las actividades por horas', aut: 'OPERADOR', proc: '#/cap/mant-plan/registro',
  obs: 'Actualizar también el contador de horas del calendario.' });

/* ---------- Semanal ---------- */
MDX.mant({ id: 's-inspeccion-general', n: 'Inspección visual general: cables, cadenas portacables, correas y tornillos visibles', comp: 'General', grupo: 'semanal', dias: 7, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP por polvo y humedad; Modix no fija una revisión semanal', aut: 'OPERADOR', proc: '#/cap/mant-plan/clima-panama',
  obs: 'Anotar también la humedad del local si hay termohigrómetro.' });
MDX.mant({ id: 's-limpieza-exterior', n: 'Limpieza de residuos del interior y de los paneles', comp: 'Estructura', grupo: 'semanal', dias: 7, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija frecuencia de limpieza del cerramiento', aut: 'OPERADOR', proc: '#/cap/mant-estructura/limpieza',
  obs: 'Sin disolventes ni aire comprimido hacia guías, husillos o electrónica.' });
MDX.mant({ id: 's-ventilador-caja', n: 'Comprobar desde fuera el ventilador y las rejillas de la caja electrónica', comp: 'Electrónica', grupo: 'semanal', dias: 7, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix advierte que el filtro tapado causa sobrecalentamiento, sin intervalo', aut: 'OPERADOR', proc: '#/cap/mant-electronica/caja',
  obs: 'Solo inspección exterior; no abrir la caja.' });

/* ---------- Mensual ---------- */
MDX.mant({ id: 'm-respaldo', n: 'Respaldo de las carpetas de sistema y macros', comp: 'Software y respaldo', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija frecuencia de respaldo', aut: 'TECNICO', proc: '#/guia/respaldo',
  obs: 'Respaldar también antes de cualquier cambio de configuración o firmware.' });
MDX.mant({ id: 'm-filtro-caja', n: 'Limpiar el filtro de aire de la caja electrónica', comp: 'Electrónica', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Modix: «de vez en cuando», sin intervalo; propuesta ACP mensual', aut: 'TECNICO', proc: '#/cap/mant-electronica/ventilador-filtro',
  obs: 'Con el equipo aislado de la red. Antes si el local tiene polvo.' });
MDX.mant({ id: 'm-corrosion', n: 'Inspección de corrosión en guías lineales y husillos Z', comp: 'Husillos Z', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP por el clima húmedo de Panamá; Modix indica lubricar antes de plazo si hay corrosión', aut: 'OPERADOR', proc: '#/cap/mant-husillos/frecuencia',
  obs: 'Recomendación propuesta, no requisito del fabricante. Si hay manchas, lubricar sin esperar al trimestre.' });
MDX.mant({ id: 'm-guias-inspeccion', n: 'Inspección de guías lineales: ruido, juego y estado del aceite', comp: 'Guías lineales', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix fija la lubricación cada 3 meses o por síntomas', aut: 'OPERADOR', proc: '#/cap/mant-guias/inspeccion',
  obs: 'Ruido de rozamiento o desplazamientos de capa adelantan la lubricación.' });
MDX.mant({ id: 'm-extrusores-limpieza', n: 'Limpieza a fondo de extrusores y del recorrido del filamento', comp: 'Extrusores', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix pide revisar el engranaje antes de cada impresión, sin limpieza periódica fija', aut: 'OPERADOR', proc: '#/cap/mant-extrusores/engranajes',
  obs: 'Incluye polvo de filamento en la entrada de los detectores de atasco.' });
MDX.mant({ id: 'm-sensores-limpieza', n: 'Limpieza e inspección de BLTouch, finales de carrera y detectores de atasco', comp: 'Sensores', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija intervalo de limpieza de sensores', aut: 'OPERADOR', proc: '#/cap/mant-sensores/mapa',
  obs: 'Sin desconectar sensores. Pincel seco; sin disolventes.' });
MDX.mant({ id: 'm-sellos-puertas', n: 'Sellos, puertas, imanes y bisagras', comp: 'Estructura', grupo: 'mensual', dias: 30, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija intervalo', aut: 'OPERADOR', proc: '#/cap/mant-estructura/sellos',
  obs: 'Reinsertar a mano los tramos de sello salidos.' });

/* ---------- Trimestral ---------- */
MDX.mant({ id: 't-tornillos', n: 'Prisioneros de motores X, Y y Z; engranaje del extrusor; poleas de husillos Z; cabezal firme contra Y', comp: 'General', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: cada 3 meses', aut: 'TECNICO', proc: '#/guia/mant-trimestral',
  obs: 'Prisionero de cada polea sobre la cara plana del eje.' });
MDX.mant({ id: 't-guias', n: 'Limpieza y lubricación de las guías lineales', comp: 'Guías lineales', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: cada 3 meses, o antes ante ruido, desplazamientos de capa recurrentes o corrosión', aut: 'OPERADOR', proc: '#/guia/limpiar-guias',
  obs: 'Mobil Vactra Oil No. 2 SLC, pocas gotas; retirar el exceso. El carro no debe salir del riel.' });
MDX.mant({ id: 't-husillos', n: 'Limpieza y lubricación de los cuatro husillos de bolas Z', comp: 'Husillos Z', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: cada 3 meses, o antes ante ruido, problemas de nivelación o corrosión', aut: 'OPERADOR', proc: '#/guia/lubricar-husillos',
  obs: 'Pocas gotas en la unión tuerca-husillo; recorrido completo de Z; retirar el exceso. No retirar la tuerca.' });
MDX.mant({ id: 't-rodamientos', n: 'Rodamientos de soporte Z y correas cerradas de 200 mm', comp: 'Husillos Z', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP junto a la revisión trimestral de prisioneros de Modix; criterios de montaje de Modix', aut: 'TECNICO', proc: '#/cap/mant-husillos/rodamientos',
  obs: 'Rodamientos al ras de su alojamiento; correa horizontal, tensa, sin sobretensar.' });
MDX.mant({ id: 't-correas', n: 'Correas X, Y y U: tensión, dientes y desgaste', comp: 'Correas y poleas', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'ACP', fuenteTxt: 'Modix indica que las correas se estiran con el tiempo, sin intervalo; propuesta ACP trimestral', aut: 'MIXTO', proc: '#/guia/revisar-correas',
  obs: 'Correas X: flecha de 30 a 45 mm con unos 500 g, similar en ambas.' });
MDX.mant({ id: 't-sensores-prueba', n: 'Prueba funcional de sensores', comp: 'Sensores', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix define las pruebas pero no su periodicidad', aut: 'TECNICO', proc: '#/cap/mant-sensores/verificacion',
  obs: 'Nunca desactivar ni puentear un sensor.' });
MDX.mant({ id: 't-ventiladores', n: 'Ventiladores de cabezales y de la caja: ruido y estado de las aspas', comp: 'Ventiladores', grupo: 'trimestral', dias: 90, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix indica reemplazar el ventilador ruidoso o con aspas dañadas, sin intervalo', aut: 'MIXTO', proc: '#/cap/mant-electronica/ventiladores-cabezal',
  obs: 'Limpiar pelusa con pincel, con el equipo apagado.' });

/* ---------- Semestral ---------- */
MDX.mant({ id: 'sm-boquillas', n: 'Reemplazo de boquillas', comp: 'Hotends y boquillas', grupo: 'semestral', dias: 180, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: cada 3 a 6 meses; se programa el límite de 6 meses', aut: 'TECNICO', proc: '#/guia/cambiar-boquilla',
  obs: 'Con uso intenso o materiales abrasivos, reemplazar a los 3 meses o según desgaste.' });
MDX.mant({ id: 'sm-estructura', n: 'Tornillería del bastidor, bisagras de puertas y tapa, resortes de gas', comp: 'Estructura', grupo: 'semestral', dias: 180, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija intervalo para la estructura', aut: 'TECNICO', proc: '#/cap/mant-estructura/tornilleria',
  obs: 'No sobreapretar en tuercas en T.' });
MDX.mant({ id: 'sm-nivelacion', n: 'Nivelación del equipo y estado de las ruedas niveladoras', comp: 'Estructura', grupo: 'semestral', dias: 180, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija intervalo', aut: 'TECNICO', proc: '#/cap/mant-estructura/nivelacion',
  obs: 'Si se corrige la nivelación, repetir inclinación y compensación de la cama.' });
MDX.mant({ id: 'sm-cableado', n: 'Inspección de cableado y conectores por el técnico', comp: 'Electrónica', grupo: 'semestral', dias: 180, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija intervalo', aut: 'TECNICO', proc: '#/cap/mant-electronica/conectores',
  obs: 'Con el equipo aislado de la red.' });

/* ---------- Anual ---------- */
MDX.mant({ id: 'an-revision-general', n: 'Revisión técnica integral del equipo', comp: 'General', grupo: 'anual', dias: 365, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix no fija revisión anual', aut: 'TECNICO', proc: '#/cap/mant-plan/programa',
  obs: 'Incluye todas las actividades trimestrales y semestrales.' });
MDX.mant({ id: 'an-alimentacion', n: 'Cables de alimentación, tomacorrientes y conexión a tierra', comp: 'Electrónica', grupo: 'anual', dias: 365, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; requisitos de instalación de Modix (15 A o más por cable, sin regletas)', aut: 'TECNICO', proc: '#/cap/mant-electronica/alimentacion',
  obs: 'Coordinar con el personal eléctrico de la instalación.' });
MDX.mant({ id: 'an-calibracion-completa', n: 'Secuencia completa de calibración: BLTouch, inclinación, Z offset, compensación e IDEX', comp: 'Calibración', grupo: 'anual', dias: 365, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix exige calibrar después de intervenciones, no por tiempo', aut: 'TECNICO', proc: '#/guia/calibrar-bltouch',
  obs: 'Orden: BLTouch, inclinación, Z offset, compensación, offsets IDEX.' });
MDX.mant({ id: 'an-repuestos', n: 'Inventario de repuestos e insumos', comp: 'General', grupo: 'anual', dias: 365, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP', aut: 'MIXTO', proc: '#/cap/mant-plan/insumos',
  obs: 'Boquillas, aceite Mobil Vactra No. 2 SLC, correas GT2, PTFE, fusibles, IPA, paños.' });

/* ---------- Por horas de impresión ---------- */
MDX.mant({ id: 'h-100-boquilla', n: 'Inspección de desgaste de boquilla con materiales abrasivos', comp: 'Hotends y boquillas', grupo: 'horas', dias: null, horas: 100,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: cada 100 h con fibra de carbono o de vidrio', aut: 'OPERADOR', proc: '#/cap/mant-hotends/desgaste',
  obs: 'Recomendación propuesta, no requisito del fabricante. Considerar boquillas endurecidas.' });
MDX.mant({ id: 'h-250-inspeccion', n: 'Inspección visual de guías, husillos y correas', comp: 'General', grupo: 'horas', dias: null, horas: 250,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: cada 250 h de impresión', aut: 'OPERADOR', proc: '#/cap/mant-plan/por-horas',
  obs: 'Recomendación propuesta, no requisito del fabricante.' });
MDX.mant({ id: 'h-500-guias', n: 'Limpieza y lubricación de guías lineales por uso', comp: 'Guías lineales', grupo: 'horas', dias: null, horas: 500,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: cada 500 h o 3 meses (Modix), lo que ocurra primero', aut: 'OPERADOR', proc: '#/guia/limpiar-guias',
  obs: 'Recomendación propuesta; no sustituye la frecuencia trimestral de Modix.' });
MDX.mant({ id: 'h-500-husillos', n: 'Limpieza y lubricación de husillos Z por uso', comp: 'Husillos Z', grupo: 'horas', dias: null, horas: 500,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: cada 500 h o 3 meses (Modix), lo que ocurra primero', aut: 'OPERADOR', proc: '#/guia/lubricar-husillos',
  obs: 'Recomendación propuesta; no sustituye la frecuencia trimestral de Modix.' });
MDX.mant({ id: 'h-1000-transmision', n: 'Revisión de correas, poleas locas y rodamientos de soporte', comp: 'Correas y poleas', grupo: 'horas', dias: null, horas: 1000,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP: cada 1000 h de impresión', aut: 'TECNICO', proc: '#/cap/mant-correas/poleas-locas',
  obs: 'Recomendación propuesta, no requisito del fabricante.' });

/* ---------- Según desgaste o condición ---------- */
MDX.mant({ id: 'w-boquilla', n: 'Reemplazar la boquilla: orificio agrandado, plástico que se enrosca o atascos recurrentes', comp: 'Hotends y boquillas', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: reemplazar ante estos síntomas', aut: 'TECNICO', proc: '#/guia/cambiar-boquilla',
  obs: 'Apriete en caliente y calibración de offsets después del cambio.' });
MDX.mant({ id: 'w-pei', n: 'Reactivar o reemplazar la lámina PEI cuando pierde adherencia o está dañada', comp: 'Cama y PEI', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Meter PEI sheet: según estado de la superficie', aut: 'MIXTO', proc: '#/cap/cama',
  obs: 'Lijado suave con 3M 7445 o lana de acero 000/0000; nunca papel de lija.' });
MDX.mant({ id: 'w-correa', n: 'Reemplazar la correa con dientes faltantes, daños o pérdida de elasticidad', comp: 'Correas y poleas', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Troubleshoot – Layer shift: según estado de la correa', aut: 'TECNICO', proc: '#/cap/mant-correas/desgaste',
  obs: 'Después del cambio: tensión, alineación y calibración XY del IDEX si es Y o U.' });
MDX.mant({ id: 'w-ventilador', n: 'Reemplazar el ventilador ruidoso o con aspas dañadas', comp: 'Ventiladores', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · General Troubleshooting: según estado', aut: 'TECNICO', proc: '#/cap/mant-electronica/ventiladores-cabezal',
  obs: 'Con el equipo aislado de la red.' });
MDX.mant({ id: 'w-lubricacion-condicion', n: 'Lubricación anticipada de guías y husillos ante ruido, capas desplazadas, problemas de nivelación o corrosión', comp: 'Husillos Z', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Maintenance: lubricar ante estas señales sin esperar los 3 meses', aut: 'OPERADOR', proc: '#/cap/mant-husillos/falta-lubricacion',
  obs: 'Si el síntoma persiste después de lubricar, aplicar el diagnóstico correspondiente.' });
MDX.mant({ id: 'w-bltouch', n: 'Revisar o reemplazar el BLTouch si el pin no se ve o el LED no enciende', comp: 'Sensores', grupo: 'desgaste', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Pre-printing checklist: según estado del sensor', aut: 'TECNICO', proc: '#/cap/mant-sensores/bltouch',
  obs: 'Después del cambio: calibración del BLTouch y secuencia de calibración de la cama.' });

/* ---------- Después de reparaciones ---------- */
MDX.mant({ id: 'r-boquilla', n: 'Después de cambiar una boquilla: apriete en caliente, offsets IDEX y Z offset', comp: 'Hotends y boquillas', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Hotend tightening y guías de calibración: después de cada cambio', aut: 'TECNICO', proc: '#/guia/cambiar-boquilla',
  obs: 'Apriete a 270 °C o más (sin filamento), suave, unos 2 N·m.' });
MDX.mant({ id: 'r-hotend-pid', n: 'Después de cambiar calentador, bloque o sensor: ajuste PID', comp: 'Hotends y boquillas', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Primary hotend test and PID tune: después del cambio', aut: 'TECNICO', proc: '#/guia/pid-hotend',
  obs: 'Ajustar con el ventilador de capa en el valor habitual de impresión.' });
MDX.mant({ id: 'r-crash', n: 'Después de mover el hotend o el extrusor: recalibrar el detector de choque', comp: 'Sensores', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Crash Detector Calibration: obligatorio tras cambiar la posición del hotend o del extrusor', aut: 'TECNICO', proc: '#/cap/mant-sensores/choque',
  obs: 'Sin recalibración el sensor inductivo puede dañarse.' });
MDX.mant({ id: 'r-z', n: 'Después de intervenir el eje Z o la cama: inclinación y compensación de la cama', comp: 'Husillos Z', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · V4 Automatic tilt calibration y Auto bed compensation: después de intervenir Z', aut: 'TECNICO', proc: '#/guia/bed-tilt',
  obs: 'Continuar con Z offset y offsets IDEX.' });
MDX.mant({ id: 'r-correas', n: 'Después de ajustar correas o poleas: referencia, calibración XY del IDEX y pieza de prueba', comp: 'Correas y poleas', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP basada en las guías de calibración IDEX de Modix', aut: 'TECNICO', proc: '#/guia/idex-xy',
  obs: 'Registrar la flecha medida de cada correa X.' });
MDX.mant({ id: 'r-choque', n: 'Después de un choque del cabezal: revisar BLTouch, boquilla, disipador y detector de choque', comp: 'Sensores', grupo: 'reparacion', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Pre-printing checklist y Crash Detector Calibration: después de una falla o choque', aut: 'TECNICO', proc: '#/cap/mant-plan/eventos',
  obs: 'No imprimir hasta completar la revisión.' });

/* ---------- Después de traslados ---------- */
MDX.mant({ id: 'tr-antes', n: 'Preparación antes de mover la impresora', comp: 'Estructura', grupo: 'traslado', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP; Modix advierte que la máquina armada puede no pasar entre locales', aut: 'TECNICO', proc: '#/cap/mant-estructura/traslado',
  obs: 'Retirar filamento, enfriar, desconectar los cables de alimentación, asegurar puertas y tapa; al menos dos personas.' });
MDX.mant({ id: 'tr-mecanica', n: 'Después del traslado: nivelación, tornillería, correas, guías y husillos', comp: 'Estructura', grupo: 'traslado', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP', aut: 'TECNICO', proc: '#/cap/mant-estructura/traslado',
  obs: 'Revisar también cadenas portacables y conectores visibles.' });
MDX.mant({ id: 'tr-electrica', n: 'Después del traslado: alimentación con cada cable a toma de 15 A o más, sin regletas', comp: 'Electrónica', grupo: 'traslado', dias: null, horas: null,
  fuente: 'MODIX', fuenteTxt: 'Modix · Power supply (V4): requisito de conexión', aut: 'TECNICO', proc: '#/cap/mant-electronica/alimentacion',
  obs: 'Tomacorrientes con tierra o PDU si la instalación la tiene.' });
MDX.mant({ id: 'tr-calibracion', n: 'Después del traslado: prueba de sensores, secuencia completa de calibración e impresión de prueba', comp: 'Calibración', grupo: 'traslado', dias: null, horas: null,
  fuente: 'ACP', fuenteTxt: 'Propuesta ACP basada en el orden de calibración de Modix', aut: 'TECNICO', proc: '#/cap/mant-plan/eventos',
  obs: 'Registrar el traslado y los valores de calibración en la bitácora.' });
