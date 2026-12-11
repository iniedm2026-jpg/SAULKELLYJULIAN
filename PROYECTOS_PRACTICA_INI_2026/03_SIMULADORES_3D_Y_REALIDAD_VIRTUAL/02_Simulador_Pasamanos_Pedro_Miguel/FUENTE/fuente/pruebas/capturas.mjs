// Capturas de los estados importantes para la documentación (modo pasamanos, plano, esclusas completas).
// Uso (desde fuente\):  node pruebas\capturas.mjs [url del HTML] [carpeta de salida]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const dir = path.resolve(process.argv[3] || path.resolve('..', 'Capturas'));
fs.mkdirSync(dir, { recursive: true });
const f = n => path.join(dir, n + '.png');
const b = await launch({ width: 1600, height: 900 });
const ev = x => b.eval(x);
const esperar = (c, ms = 240000) => b.waitFor(c, ms, 150);
const hoja = (p, t, dur = 0.01) => ev(`(()=>{const T=__sim.THREE,F=__sim.lock.frame,c=PM.disp.calcular(),h=c.hojas.find(x=>x.id==='MG57');const P=(w,s,y)=>new T.Vector3(h.xh+h.u.x*w+h.n.x*s,y,h.zh+h.u.z*w+h.n.z*s).applyMatrix4(F);__sim.run('viewTo',P(${p}),P(${t}),${dur})})()`);
const local = (p, t) => ev(`(()=>{const T=__sim.THREE,F=__sim.lock.frame;__sim.run('viewTo',new T.Vector3(${p}).applyMatrix4(F),new T.Vector3(${t}).applyMatrix4(F),0.01)})()`);
try {
  await b.goto(url);
  await esperar('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.piezas && PM.piezas.listo && document.querySelector(".pm-invitacion")');
  await b.sleep(3000);
  await b.shot(f('01_inicio_pasamanos_con_invitacion'));
  await ev(`PM.tutorial.cerrarInvitacion()`); await b.sleep(600);
  await b.shot(f('02_inicio_pasamanos'));
  await ev(`document.querySelector('[data-pm-a="vistas"]').click()`); await b.sleep(500); await b.shot(f('03_menu_vistas')); await ev(`document.querySelector('[data-pm-a="vistas"]').click()`);
  await ev(`document.querySelector('[data-pm-a="tecnico"]').click()`); await b.sleep(700); await b.shot(f('04_controles_tecnicos_desplegados')); await ev(`document.querySelector('[data-pm-a="tecnico"]').click()`);
  // escalera y pasamanos
  await hoja('5.5,-3.5,2.6', '2.4,0,0.6'); await b.sleep(1500); await b.shot(f('05_escalera_cad_desplegada'));
  await hoja('2.4,1.6,2.3', '1.1,-0.1,1.45'); await b.sleep(1500); await b.shot(f('34_descanso_de_la_escalera_apoyado_en_el_coronamiento'));
  await ev(`document.querySelector('[data-pm-a="mover"]').click()`); await b.sleep(1500); await b.shot(f('06_aviso_luz_roja'));
  await esperar(`PM.op.conj('O','G2').esc < 0.55`); await b.shot(f('07_escalera_plegandose'));
  await esperar(`PM.op.conj('O','G2').esc <= 1e-4`); await b.sleep(400); await b.shot(f('08_escalera_guardada_sobre_la_hoja'));
  await hoja('5.4,-6.7,1.0', '2.9,0.5,0.3'); await b.sleep(1500); await b.shot(f('25_escalera_recogida_columna_abatida_postes_y_barandas_plegados'));
  await hoja('3.0,4.6,1.2', '3.0,0,0.3'); await b.sleep(1500); await b.shot(f('33_escalera_recogida_vista_lateral_cilindro_columna_y_carro'));
  await ev(`PM.modo.camaraMecanismo(0.01)`); await esperar(`PM.op.recogido(PM.op.conj('O','G2'))`); await b.sleep(1200); await b.shot(f('09_pasamanos_abajo'));
  await hoja('8,-1.6,0.9', '7,0,0.05'); await b.sleep(1500); await b.shot(f('26_pasamanos_a_ras_de_piso'));
  await ev(`document.querySelector('[data-pm-a="mover"]').click()`); await esperar(`PM.op.pasoHabilitado(PM.op.conj('O','G2'))`, 120000); await b.sleep(800);
  // pieza seleccionada con su ficha y acceso al plano
  await ev(`PM.piezas.seleccionar('nodo','8'); PM.piezas.enfocar()`); await b.sleep(2500); await b.shot(f('10_ficha_pieza_brazo_principal'));
  await ev(`PM.plano.verSeleccion()`); await esperar(`PM.plano.estado().renderizado`); await b.sleep(900); await b.shot(f('11_plano_brazo_principal_M-0002'));
  await ev(`PM.plano.cerrar(); PM.piezas.seleccionar('nodo','24/24C'); PM.plano.verSeleccion()`); await esperar(`PM.plano.estado().renderizado && PM.plano.estado().codigo === '24C'`); await b.sleep(900); await b.shot(f('12_plano_base_del_cilindro_24C_M-0003'));
  await ev(`PM.plano.cerrar(); PM.plano.verHoja(2)`); await esperar(`PM.plano.estado().renderizado`); await b.sleep(900); await b.shot(f('13_plano_hoja_completa_M-0002'));
  await ev(`PM.plano.cerrar(); PM.piezas.limpiar()`);
  // desarme
  await ev(`PM.modo.camaraMecanismo(0.01); document.querySelector('[data-pm-a="desarmar"]').click()`); await b.sleep(4000); await b.shot(f('14_mecanismo_desarmado'));
  await ev(`document.querySelector('[data-pm-a="desarmar"]').click()`); await b.sleep(4000);
  // esclusas completas
  await ev(`document.querySelector('[data-pm-a="esclusas"]').click()`); await b.sleep(4500); await b.shot(f('15_esclusas_completas_barcos_esperando'));
  await local('7,2.2,-9', '2,-0.4,-13.5'); await b.sleep(1800); await b.shot(f('27_cilindro_sale_del_muro_y_se_une_al_ojo_de_la_hoja'));
  await local('8,0.3,5', '6,-0.3,19.5'); await b.sleep(1800); await b.shot(f('29_fondo_del_nicho_opaco_isla_central'));
  await local('4.5,-0.3,-15.5', '4.5,-0.5,-21'); await b.sleep(1800); await b.shot(f('30_camara_del_munon_dentro_del_muro'));
  await local('1.6,6.5,-15.0', '0.4,1.4,-16.9'); await b.sleep(1800); await b.shot(f('31_coronamiento_macizo_junto_a_la_escalera'));
  await local('0,4.2,15.5', '0,3.9,22.39'); await b.sleep(1800); await b.shot(f('32_logo_del_canal_en_la_torre_de_control'));
  await local('14,-4,-4', '8,-6,-17'); await b.sleep(1800); await b.shot(f('28_entramado_de_la_hoja_aguas_abajo'));
  await local('560,95,-150', '360,0,45'); await b.sleep(1800); await b.shot(f('16_portacontenedores_espera_extremo_superior_via_este'));
  await local('-560,80,-210', '-730,-8,10'); await b.sleep(1800); await b.shot(f('17_crucero_espera_extremo_inferior_via_oeste'));
  await ev(`PM.irA('miraflores', 0.01)`); await b.sleep(2200); await b.shot(f('18_vista_hacia_miraflores'));
  await ev(`PM.irA('puente', 0.01)`); await b.sleep(2200); await b.shot(f('19_vista_hacia_el_puente_centenario'));
  await ev(`PM.irA('esclusas', 0.01)`); await b.sleep(1500);
  await ev(`document.querySelector('[data-pm-barco="crucero"]').click(); PM.op.cmd.multiplicador(40); document.querySelector('[data-pm-a="iniciar"]').click()`); await b.sleep(2500);
  await b.shot(f('20_transito_crucero_preparando_el_paso_y_portacontenedores_esperando'));
  await esperar(`PM.ui.estadoTransito().corto === 'Entrando'`, 400000); await b.sleep(4000); await b.shot(f('21_transito_crucero_entrando'));
  await esperar(`PM.ui.estadoTransito().corto === 'Nivelando agua' && PM.op.barco.estado === 'detenido'`, 400000); await b.sleep(2500); await b.shot(f('22_transito_nivelando_agua'));
  await ev(`document.querySelector('[data-pm-a="avanzado"]').click()`); await b.sleep(800); await b.shot(f('23_panel_avanzado_plegable')); await ev(`PM.ui.cerrarPanel()`);
  await ev(`document.querySelector('[data-pm-a="volver"]').click()`); await b.sleep(3000); await b.shot(f('24_vuelta_al_pasamanos'));
  const err = b.logs.filter(l => /\[error\]|exception/i.test(l));
  console.log(`Capturas en ${dir}${err.length ? ' · errores: ' + err.slice(0, 2).join(' | ') : ''}`);
} finally { await b.close(); }
