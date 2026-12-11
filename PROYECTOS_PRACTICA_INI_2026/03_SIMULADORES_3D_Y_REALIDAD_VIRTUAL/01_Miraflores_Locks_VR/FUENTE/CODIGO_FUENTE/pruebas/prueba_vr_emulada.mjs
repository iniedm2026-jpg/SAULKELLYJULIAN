// Prueba de la realidad virtual con WebXR EMULADO (pruebas/xr_emulado.js): sesión inmersiva, controles por mano,
// menú en la mano, locomoción, giro, caminar en la habitación, puertas, túnel PE-3, recorrido, ajustes guardados,
// reconexión de controles y salida al modo PC. No sustituye la prueba física en el visor (comodidad, rendimiento real).
//   node pruebas/prueba_vr_emulada.mjs [MIRAFLORES_LOCKS.html]
import path from 'node:path';
import url from 'node:url';
import fs from 'node:fs';
import { launch } from './cdp.mjs';

const root = path.resolve(path.dirname(url.fileURLToPath(import.meta.url)), '..');
const html = path.resolve(process.argv[2] || path.join(root, 'MIRAFLORES_LOCKS.html'));
const out = path.join(root, 'pruebas', 'capturas_vr'); fs.mkdirSync(out, { recursive: true });
const b = await launch({ width: 1600, height: 900, port: 9343 });
let ok = 0, mal = 0;
const check = (nombre, cond, extra = '') => { if (cond) ok++; else mal++; console.log(`  ${cond ? 'OK  ' : 'FALLA'} ${nombre}${extra ? ' (' + extra + ')' : ''}`); };
try {
  await b.send('Page.addScriptToEvaluateOnNewDocument', { source: fs.readFileSync(path.join(root, 'pruebas/xr_emulado.js'), 'utf8') });
  await b.goto(url.pathToFileURL(html).href);
  await b.waitFor('window.__mira && window.__mira.ready', 300000);
  console.log('1. Entrada');
  check('Opción «Realidad virtual» en el menú principal', await b.eval(`!!document.querySelector('#menu .m2-op[data-a="vr"]')`));
  await b.eval(`(() => {
    const A = () => window.__mira, V = () => A().vr, E = window.__xrEmu;
    window.__t = {
      // apunta el rayo de la mano m hacia un punto del mundo
      apuntar(m, x, y, z) {
        const vr = V(); vr.rig.updateMatrixWorld(true);
        const p = vr.rig.worldToLocal(A().camera.position.clone().set(x, y, z)), o = vr.ctl(m).ray.position;
        const dx = p.x - o.x, dy = p.y - o.y, dz = p.z - o.z, L = Math.hypot(dx, dy, dz);
        E.manos[m].yaw = Math.atan2(-dx, -dz); E.manos[m].pitch = Math.asin(dy / L);
      },
      centroBoton(texto) {
        const pn = V().menu, bt = pn.botones.find(b => (b.texto || '').startsWith(texto)); if (!bt) return null;
        const u = (bt.x + bt.w / 2) / pn.W, v = 1 - (bt.y + bt.h / 2) / pn.H;
        const w = pn.mesh.localToWorld(A().camera.position.clone().set((u - 0.5) * pn.ancho, (v - 0.5) * pn.alto, 0));
        return [w.x, w.y, w.z];
      },
      botones() { return V().menu.botones.map(b => b.texto); },
      estado() { const a = A(), vr = a.vr, P = a.player; return { activo: vr.activo, modo: vr.modo, pagina: vr.pagina, menu: vr.menuVisible, x: P.pos.x, y: P.pos.y, z: P.pos.z, rigYaw: vr.rig.rotation.y, dentro: !!a.exploracion.inside, escena: a.renderer.scene === a.exploracion.scene ? 'tunel' : 'mundo', rigEn: vr.rig.parent === a.renderer.scene, state: a.state, paused: a.paused }; },
    };
  })()`);
  const S = () => b.eval('window.__t.estado()');
  const pulsar = async (m, i, ms = 120) => { await b.eval(`window.__xrEmu.manos.${m}.botones[${i}] = 1`); await b.sleep(ms); await b.eval(`window.__xrEmu.manos.${m}.botones[${i}] = 0`); await b.sleep(250); };
  const clicMenu = async texto => {
    const c = await b.eval(`window.__t.centroBoton(${JSON.stringify(texto)})`);
    if (!c) { console.log('     botones visibles: ' + JSON.stringify(await b.eval('window.__t.botones()'))); return false; }
    await b.eval(`window.__t.apuntar('right', ${c.join(',')})`); await b.sleep(250);
    await pulsar('right', 0); await b.sleep(150); return true;
  };
  const stick = async (m, x, y, ms) => { await b.eval(`window.__xrEmu.manos.${m}.ejes = [0, 0, ${x}, ${y}]`); await b.sleep(ms); await b.eval(`window.__xrEmu.manos.${m}.ejes = [0, 0, 0, 0]`); await b.sleep(300); };

  await b.eval(`window.__mira.action('vr', {})`);
  await b.waitFor('window.__mira.vr.activo && window.__mira.renderer.r.xr.isPresenting', 30000);
  await b.sleep(2500);
  let s = await S();
  check('Sesión inmersiva iniciada (renderer.xr presentando)', s.activo);
  check('Juego en modo «jugar» a pie, sin pausa', s.state === 'play' && !s.paused && s.modo === 'pie', JSON.stringify({ state: s.state, paused: s.paused, modo: s.modo }));
  check('El rig está en la escena que se dibuja', s.rigEn);
  check('Se pidió una frecuencia de imagen al visor', !!(await b.eval('window.__xrEmu.frecuencia')), (await b.eval('window.__xrEmu.frecuencia')) + ' Hz');
  check('Controles identificados por mano (handedness)', await b.eval(`!!window.__mira.vr.ctl('left') && !!window.__mira.vr.ctl('right') && window.__mira.vr.ctl('left') !== window.__mira.vr.ctl('right')`));
  check('Ayuda inicial abierta en el menú de la mano', s.menu && s.pagina === 'bienvenida');
  await b.shot(path.join(out, 'vr_01_bienvenida.jpg'));
  console.log('2. Menú en la mano');
  check('Gatillo sobre «Entendido» (apuntando con la otra mano)', await clicMenu('Entendido'));
  s = await S();
  check('Pasa a la página principal y guarda que la ayuda ya se vio', s.pagina === 'inicio' && await b.eval(`JSON.parse(localStorage.getItem('miraflores.prefs.v1')).vr.ayudaVista === true`));
  check('Hubo vibración en los controles', (await b.eval('window.__xrEmu.vibraciones')) > 0);
  await b.shot(path.join(out, 'vr_02_menu_inicio.jpg'));
  await pulsar('left', 4); s = await S();
  check('X oculta el menú', !s.menu);
  await pulsar('left', 4); s = await S();
  check('X lo vuelve a mostrar', s.menu);
  await pulsar('left', 4);
  console.log('3. Locomoción (esquema preferido)');
  const muro = "a.camera.position.clone().set(47, 19.5, -120)";            // tramo despejado del muro (mismo que prueba_e2e)
  await b.eval(`(() => { const a = window.__mira; a.vr.colocar({ pos: ${muro}, yaw: 0 }); })()`); await b.sleep(800);
  let s0 = await S();
  await b.eval(`window.__xrEmu.cabeza.yaw = 0`); await b.sleep(300); s0 = await S();
  const yawRig = s0.rigYaw, fx = -Math.sin(yawRig), fz = -Math.cos(yawRig);
  await stick('left', 0, -1, 1500); let s1 = await S();
  const avance = (s1.x - s0.x) * fx + (s1.z - s0.z) * fz;
  check('Joystick izquierdo arriba avanza hacia donde mira', avance > 1.5, `${avance.toFixed(2)} m en 1,5 s`);
  await stick('left', 0, 1, 800); let s2 = await S();
  check('Joystick izquierdo abajo retrocede', (s2.x - s1.x) * fx + (s2.z - s1.z) * fz < -0.5);
  const r0 = (await S()).rigYaw;
  await stick('left', 1, 0, 300); const r1 = (await S()).rigYaw;
  check('Joystick izquierdo a la derecha gira 45° (por pasos)', Math.abs((r0 - r1) - Math.PI / 4) < 0.02, `${((r0 - r1) * 180 / Math.PI).toFixed(1)}°`);
  const s3 = await S();
  await stick('right', 1, 0, 1000); const s4 = await S();
  const rx = Math.cos((await S()).rigYaw), rz = -Math.sin((await S()).rigYaw);
  check('Joystick derecho a los lados: paso lateral', (s4.x - s3.x) * rx + (s4.z - s3.z) * rz > 0.6, `${((s4.x - s3.x) * rx + (s4.z - s3.z) * rz).toFixed(2)} m`);
  check('El giro no cambió la inclinación de la vista', await b.eval(`Math.abs(new (window.__mira.camera.rotation.constructor)().setFromQuaternion(window.__mira.vr.cam.quaternion, 'YXZ').x) < 0.01`));
  console.log('4. Caminar en la habitación');
  await b.eval(`(() => { const a = window.__mira; a.vr.colocar({ pos: ${muro}, yaw: 0 }); })()`); await b.sleep(800);
  const h0 = await S(); await b.eval(`window.__xrEmu.cabeza.z -= 0.5`); await b.sleep(600); const h1 = await S();
  const dHab = Math.hypot(h1.x - h0.x, h1.z - h0.z);
  check('Moverse físicamente 0,5 m mueve al personaje lo mismo', Math.abs(dHab - 0.5) < 0.08, dHab.toFixed(2) + ' m');
  check('La cámara lógica del juego sigue a la cabeza', await b.eval(`(() => { const a = window.__mira, P = a.player; return Math.hypot(a.camera.position.x - P.pos.x, a.camera.position.z - P.pos.z) < 0.05; })()`));
  console.log('5. Esquema convencional y giro continuo');
  await b.eval(`(() => { const v = window.__mira.vr; v.abrirMenu('controles'); })()`); await b.sleep(300);
  check('Botón «Convencional» en Controles', await clicMenu('Convencional'));
  check('Botón «Continuo» en Controles', await clicMenu('Continuo'));
  await pulsar('left', 4);
  const c0 = await S(); await stick('left', 1, 0, 800); const c1 = await S();
  check('Convencional: joystick izquierdo a los lados camina de lado (no gira)', Math.abs(c1.rigYaw - c0.rigYaw) < 0.01 && Math.hypot(c1.x - c0.x, c1.z - c0.z) > 0.4);
  await stick('right', 1, 0, 1000); const c2 = await S();
  check('Convencional: joystick derecho gira de forma continua', c0.rigYaw - c2.rigYaw > 1.0, `${((c0.rigYaw - c2.rigYaw) * 180 / Math.PI).toFixed(0)}° en 1 s`);
  check('Preferencias guardadas (perfil y giro)', await b.eval(`(() => { const p = JSON.parse(localStorage.getItem('miraflores.prefs.v1')).vr; return p.perfil === 'convencional' && p.giro === 'continuo'; })()`));
  await b.eval(`(() => { const v = window.__mira.vr.app; const s = window.__mira.vr; Object.assign(JSON.parse('{}'), {}); })()`);
  await b.eval(`(() => { const v = window.__mira.vr; v.abrirMenu('controles'); })()`); await b.sleep(300);
  await clicMenu('Preferido'); await clicMenu('45°'); await pulsar('left', 4);
  console.log('6. Puerta y túnel PE-3');
  await b.eval(`(() => { const a = window.__mira; a.vr.colocar({ pos: a.camera.position.clone().set(49.85, 15.6, -38.4), yaw: -Math.PI / 2 }); })()`); await b.sleep(900);
  const cen = await b.eval(`window.__mira.puertasMundo[0].centro()`);
  await b.eval(`window.__t.apuntar('right', ${cen.join(',')})`); await b.sleep(500);
  check('Al apuntar a la puerta se indica qué hace el gatillo', /puerta/i.test(await b.eval('window.__mira.vr.textoIndicacion || ""')), await b.eval('window.__mira.vr.textoIndicacion'));
  await pulsar('right', 0); await b.sleep(1800);
  check('Gatillo abre la puerta de PE-3', await b.eval('window.__mira.puertasMundo[0].objetivo === 1'));
  await b.eval(`window.__xrEmu.manos.right.pitch = -0.6`);
  await b.eval(`window.__xrEmu.cabeza.yaw = 0`);
  for (let i = 0; i < 8 && !(await S()).dentro; i++) await stick('left', 0, -1, 500);
  await b.sleep(1200); s = await S();
  check('Al cruzar la puerta se entra al túnel PE-3 (escena, colisiones y rig)', s.dentro && s.escena === 'tunel' && s.rigEn, JSON.stringify({ dentro: s.dentro, escena: s.escena, x: s.x.toFixed(2) }));
  await b.shot(path.join(out, 'vr_03_tunel_pe3.jpg'));
  const t0 = await S(); await stick('left', 0, -1, 2500); const t1 = await S();
  check('Dentro del túnel se camina con colisiones (altura estable)', Math.abs(t1.y - t0.y) < 0.6, `y ${t0.y.toFixed(2)} → ${t1.y.toFixed(2)}`);
  await b.eval(`(() => { const a = window.__mira; a.exploracion.forceExit(); })()`); await b.sleep(800); s = await S();
  check('Vuelta al mundo: el rig pasa a la escena del mundo', !s.dentro && s.escena === 'mundo' && s.rigEn);
  console.log('7. Recorrido guiado y vista aérea');
  await b.eval(`window.__mira.vr.abrirMenu('modos')`); await b.sleep(300);
  check('Menú: Modos de juego → Recorrido guiado', await clicMenu('Recorrido guiado'));
  await b.sleep(1200); s = await S();
  check('Recorrido en plataforma (sin caminar, con rótulo)', s.modo === 'vista' && !!(await b.eval('window.__mira.vr.textoRotulo')));
  await b.shot(path.join(out, 'vr_04_recorrido.jpg'));
  const i0 = await b.eval('window.__mira.vr.vista.i'); await pulsar('right', 0); await b.sleep(900);
  check('Gatillo pasa al siguiente punto', (await b.eval('window.__mira.vr.vista.i')) === i0 + 1);
  await pulsar('right', 5); await b.sleep(1200); s = await S();
  check('B detiene el recorrido y vuelve a pie (mirador)', s.modo === 'pie' && Math.hypot(s.x - 0, s.z) > 0);
  await b.eval(`window.__mira.vr.iniciarAerea()`); await b.sleep(1200);
  check('Vista aérea en plataforma', (await S()).modo === 'vista');
  await pulsar('left', 5); await b.sleep(1200);
  check('Y vuelve al suelo', (await S()).modo === 'pie');
  console.log('8. Esclusas, mano del menú y reconexión');
  await b.eval(`window.__mira.vr.abrirMenu('esclusas')`); await b.sleep(300);
  const bot = await b.eval('window.__t.botones()');
  check('Página de esclusas con botones de compuertas', bot.some(t => t === 'Abrir' || t === 'Cerrar') && bot.some(t => /control manual|automático/i.test(t || '')), bot.join(' | '));
  await b.shot(path.join(out, 'vr_05_esclusas.jpg'));
  await b.eval(`window.__mira.vr.abrirMenu('ajustes')`); await b.sleep(300);
  await clicMenu('Derecha'); await b.sleep(300);
  check('Menú en la mano derecha (guardado)', await b.eval(`JSON.parse(localStorage.getItem('miraflores.prefs.v1')).vr.manoMenu === 'derecha'`));
  await pulsar('right', 4); check('A (derecha) oculta el menú', !(await S()).menu);
  await pulsar('right', 4); check('A lo muestra en la mano derecha', (await S()).menu);
  await b.eval(`(() => { window.__mira.vr.abrirMenu('ajustes'); })()`); await b.sleep(300);
  const cI = await b.eval(`window.__t.centroBoton('Izquierda')`);
  await b.eval(`window.__t.apuntar('left', ${cI.join(',')})`); await b.sleep(250); await pulsar('left', 0);
  check('Se apunta con la mano libre (izquierda) y vuelve a la izquierda', await b.eval(`JSON.parse(localStorage.getItem('miraflores.prefs.v1')).vr.manoMenu === 'izquierda'`));
  await pulsar('left', 4);
  await b.eval(`window.__xrEmu.desconectar('right')`); await b.sleep(600);
  check('Control derecho desconectado: se oculta y no hay errores', await b.eval(`!window.__mira.vr.ctl('right')`));
  await b.eval(`window.__xrEmu.reconectar('right')`); await b.sleep(800);
  check('Control derecho reconectado y vuelve a identificarse', await b.eval(`!!window.__mira.vr.ctl('right') && window.__mira.vr.ctl('right').fuente.handedness === 'right'`));
  console.log('9. Salida al modo PC');
  await b.eval(`window.__mira.vr.salir()`); await b.sleep(1500); s = await S();
  check('Sale de la sesión y el juego queda en pausa en la pantalla', !s.activo && s.paused && !(await b.eval('window.__mira.renderer.r.xr.isPresenting')));
  check('El menú de pausa ofrece volver a entrar en VR', await b.eval(`!document.querySelector('#pausa [data-a="vr"]').classList.contains('oculto')`));
  check('La cámara del modo PC vuelve a su campo de visión', await b.eval(`Math.abs(window.__mira.camera.fov - ${70}) < 0.01 || Math.abs(window.__mira.camera.fov - JSON.parse(localStorage.getItem('miraflores.prefs.v1')).fov) < 0.01`));
  await b.eval(`window.__mira.pause(false)`); await b.sleep(1500);
  await b.shot(path.join(out, 'vr_06_vuelta_a_pc.jpg'));
  const errores = b.logs.filter(l => /\[error\]|excepción/i.test(l));
  check('Consola sin errores', errores.length === 0, errores.slice(0, 3).join(' || '));
  console.log(b.logs.filter(l => /VR /.test(l)).slice(0, 6).join('\n'));
} catch (e) { mal++; console.log('FALLA GENERAL: ' + (e.stack || e)); console.log(b.logs.slice(-15).join('\n')); }
console.log(`RESULTADO: ${ok} OK · ${mal} fallas`);
await b.close();
process.exit(mal ? 1 : 0);
