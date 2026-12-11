// Escenario «Ver esclusas completas»: barcos en espera fuera de las cámaras y del barrido de las compuertas, un solo
// tránsito activo a la vez, tránsito completo del portacontenedores (vía este, bajada) y del crucero (vía oeste,
// subida) sin cruzar compuertas cerradas, sin escalones de agua bajo el casco, flotando al nivel del agua y sin
// invadir la otra vía. Usa los botones reales de la barra del modo esclusas.
// Uso (desde fuente\):  node pruebas\transitos_e2e.mjs [url del HTML]
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const res = []; const ok = (n, c, d = '') => { res.push({ n, c: !!c, d }); console.log(`${c ? 'OK  ' : 'FALLO'} ${n}${d ? ' · ' + d : ''}`); };
const b = await launch({ width: 1600, height: 900 });
try {
  await b.goto(url);
  await b.waitFor('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.region && PM.region.listo', 240000);
  ok('Inicio en el modo pasamanos sin barcos', await b.eval(`!PM.crucero.grupoBarco.visible && !PM.crucero.grupoMulas.visible && PM.herramientas()`));
  // entrar con el botón real
  await b.eval(`document.querySelector('[data-pm-a="esclusas"]').click()`); await b.sleep(2500);
  ok('«Ver esclusas completas» abre el modo esclusas', await b.eval(`PM.modo.actual === 'esclusas' && !PM.herramientas() && PM.crucero.grupoBarco.visible`));
  const geo = await b.eval(`(()=>{const O=PM.op,c=O.c,P=O.P;return {xs:c.xs,vert:c.vertice,L:c.L,hw:c.hw,centros:{O:c.vias.O.centro,E:c.vias.E.centro},muroFin:P.xMuroFin,muroIni:P.xMuroIni,Lb:O.Lb,manga:{O:PM.crucero.dim.manga,E:32.0},barcos:Object.fromEntries(Object.values(O.barcos).map(B=>[B.via,{x:B.x,dir:B.dir,nombre:B.nombre,estado:B.estado}]))}})()`);
  const barridoMax = geo.xs.G1 + geo.vert + 4, barridoMin = geo.xs.G6 - 4;
  const noseArriba = geo.muroFin + 68 + 12, noseAbajo = geo.muroIni - 82 - 12;
  const E0 = geo.barcos.E, O0 = geo.barcos.O;
  ok('Portacontenedores asignado a la vía este, esperando en el extremo superior', E0.nombre === 'Portacontenedores' && E0.dir < 0 && E0.estado === 'espera' && E0.x - geo.Lb / 2 > Math.max(barridoMax, noseArriba), `popa a ${(E0.x + geo.Lb / 2).toFixed(0)} m, proa a ${(E0.x - geo.Lb / 2).toFixed(0)} m (barrido de G1 hasta ${barridoMax.toFixed(0)} m, morro del muro guía ${noseArriba} m)`);
  ok('Crucero asignado a la vía oeste, esperando en el extremo inferior', O0.nombre === 'Crucero' && O0.dir > 0 && O0.estado === 'espera' && O0.x + geo.Lb / 2 < Math.min(barridoMin, noseAbajo), `proa a ${(O0.x + geo.Lb / 2).toFixed(0)} m (barrido de G6 desde ${barridoMin.toFixed(0)} m, morro ${noseAbajo} m)`);
  ok('Los barcos esperan fuera de las cámaras', E0.x - geo.Lb / 2 > geo.xs.G1 + geo.vert && O0.x + geo.Lb / 2 < geo.xs.G6);
  ok('Mangas compatibles con las cámaras', geo.manga.O / 2 < geo.hw && geo.manga.E / 2 < geo.hw, `semimanga ${geo.manga.O / 2} m / ${geo.manga.E / 2} m · semiancho de cámara ${geo.hw.toFixed(2)} m`);
  ok('Separación entre las vías mayor que la manga', Math.abs(geo.centros.E - geo.centros.O) > Math.max(geo.manga.O, geo.manga.E) + 5, `${(geo.centros.E - geo.centros.O).toFixed(1)} m entre ejes`);
  ok('Estado sencillo «Barco esperando»', await b.eval(`document.querySelector('.pm-barra-b [data-pm-estado] b').textContent === 'Barco esperando'`));

  // muestreo continuo durante un tránsito
  async function transito(id, via) {
    await b.eval(`document.querySelector('[data-pm-barco="${id}"]').click()`); await b.sleep(300);
    await b.eval(`__sim.motion.speed = 2; PM.op.cmd.multiplicador(60)`);
    await b.eval(`document.querySelector('[data-pm-a="iniciar"]').click()`); await b.sleep(600);
    ok(`${id}: «Iniciar tránsito» arranca el tránsito`, await b.eval(`PM.op.transitoActivo() && PM.op.viaActiva === '${via}'`));
    const otro = id === 'crucero' ? 'portacontenedores' : 'crucero';
    ok(`${id}: el otro barco no puede iniciar mientras tanto`, await b.eval(`(()=>{const r=PM.op.cmd.transito('${otro}');return r.ok===false && document.querySelector('[data-pm-barco="${otro}"]').disabled && /tránsito en curso/.test(r.motivo)})()`));
    let otroX0 = null, cruces = 0, escalones = 0, maxEsc = 0, flota = 0, invade = 0, barridoMov = 0, muestras = 0, otroMovido = 0, teleport = 0, xPrev = null, estados = new Set();
    const t0 = Date.now();
    while (Date.now() - t0 < 600000) {
      const s = await b.eval(`(()=>{const O=PM.op,B=O.barcos['${via}'],c=O.c,V=O.vias['${via}'],m=PM.crucero.modelos['${via}'];
        const proa=B.x+B.dir*O.Lb/2,popa=B.x-B.dir*O.Lb/2,x0=Math.min(proa,popa),x1=Math.max(proa,popa);
        const cerr=O.GS.filter(g=>{const k=V.conj[g];return k.a<1-1e-4}).map(g=>[c.xs[g]-1.0,c.xs[g]+c.vertice+1.2]);
        const zs=[];for(let x=x0;x<=x1;x+=5)zs.push(O.nivelEn('${via}',x));
        const mov=O.GS.some(g=>V.conj[g].mov!==0)&&O.GS.some(g=>V.conj[g].mov!==0&&O.barcoEnBarrido('${via}',g,0));
        const otro=Object.values(O.barcos).find(x=>x!==B);
        return {x:B.x,x0,x1,cerr,zmin:Math.min(...zs),zmax:Math.max(...zs),y:m.position.y,yAgua:O.nivelEn('${via}',B.x),z:m.position.z,zc:c.vias['${via}'].centro,mov,otroX:otro.x,otroEsp:O.xEspera(otro),fin:!!(O.auto&&O.auto.pasos[O.auto.paso].fin),corto:PM.ui.estadoTransito().corto,dt:O.mult}})()`);
      muestras++;
      estados.add(s.corto);
      if (s.cerr.some(([a, c2]) => s.x1 > a && s.x0 < c2)) cruces++;
      const esc = s.zmax - s.zmin; if (esc > 0.06) { escalones++; maxEsc = Math.max(maxEsc, esc); }
      if (Math.abs(s.y - s.yAgua) > 1e-3) flota++;
      if (Math.abs(s.z - s.zc) > 1e-3) invade++;
      if (s.mov) barridoMov++;
      if (otroX0 == null) otroX0 = s.otroX;
      if (Math.abs(s.otroX - otroX0) > 0.5) otroMovido++;
      if (xPrev != null && Math.abs(s.x - xPrev) > 40) teleport++;
      xPrev = s.x;
      if (s.fin) break;
      await b.sleep(250);
    }
    // el paso final marca el barco como terminado al empezar (en el fotograma siguiente al de su activación)
    for (let i = 0; i < 20 && !(await b.eval(`PM.op.barcos['${via}'].terminado`)); i++) await b.sleep(100);
    const fin = await b.eval(`(()=>{const O=PM.op,B=O.barcos['${via}'];return {fin:!!(O.auto&&O.auto.pasos[O.auto.paso].fin),x:B.x,term:B.terminado,salida:O.xSalidaBarco(B),pasos:O.vias['${via}'].conj.G2&&O.pasoHabilitado(O.conj('${via}','G2'))&&O.pasoHabilitado(O.conj('${via}','G4'))}})()`);
    ok(`${id}: tránsito completo`, fin.fin && fin.term && Math.abs(fin.x - fin.salida) < 1, `${muestras} muestras · ${((Date.now() - t0) / 1000).toFixed(0)} s · fin ${fin.fin} · terminado ${fin.term} · x ${fin.x.toFixed(1)} / salida ${fin.salida.toFixed(1)}`);
    ok(`${id}: nunca se solapa con una compuerta que no esté abierta del todo`, cruces === 0, `${cruces} muestras con solape`);
    ok(`${id}: sin escalones de agua bajo el casco`, escalones === 0, escalones ? `máx ${maxEsc.toFixed(2)} m` : 'tolerancia 6 cm');
    ok(`${id}: flota al nivel del agua`, flota === 0);
    ok(`${id}: sigue su vía sin invadir la otra`, invade === 0);
    ok(`${id}: ninguna hoja se mueve con el casco en su barrido`, barridoMov === 0);
    ok(`${id}: el otro barco permanece quieto fuera de las cámaras (en espera o ya terminado)`, otroMovido === 0 && (otroX0 - geo.Lb / 2 > barridoMax || otroX0 + geo.Lb / 2 < barridoMin));
    ok(`${id}: sin saltos visibles de posición`, teleport === 0);
    ok(`${id}: pasos peatonales restablecidos al terminar`, fin.pasos);
    ok(`${id}: estados en lenguaje sencillo`, ['Preparando el paso', 'Nivelando agua', 'Abriendo compuertas', 'Entrando', 'Cerrando compuertas', 'Saliendo', 'Restableciendo el paso', 'Tránsito terminado'].every(e => estados.has(e)), [...estados].join(' · '));
  }
  await transito('portacontenedores', 'E');
  ok('Tras el primer tránsito se puede iniciar el segundo', await b.eval(`PM.op.puedeTransito('crucero').ok`));
  ok('El barco que ya cruzó no puede repetir sin reiniciar', await b.eval(`!PM.op.puedeTransito('portacontenedores').ok`));
  await transito('crucero', 'O');
  // pausa / continuar y reiniciar con los botones
  await b.eval(`document.querySelector('[data-pm-a="reiniciar"]').click()`); await b.sleep(500);
  ok('«Reiniciar» recoloca los dos barcos en espera', await b.eval(`Object.values(PM.op.barcos).every(B=>B.estado==='espera'&&Math.abs(B.x-PM.op.xEspera(B))<0.5)`));
  await b.eval(`document.querySelector('[data-pm-barco="portacontenedores"]').click(); document.querySelector('[data-pm-a="iniciar"]').click()`); await b.sleep(1500);
  await b.eval(`document.querySelector('[data-pm-a="pausaB"]').click()`); await b.sleep(400);
  const p1 = await b.eval(`[PM.op.pausado, PM.op.t, PM.op.conj('E','G2').luzT]`); await b.sleep(1500);
  const p2 = await b.eval(`[PM.op.pausado, PM.op.t, PM.op.conj('E','G2').luzT]`);
  ok('«Pausar» detiene la operación', p1[0] && p2[0] && p1[1] === p2[1] && p1[2] === p2[2]);
  await b.eval(`document.querySelector('[data-pm-a="pausaB"]').click()`); await b.sleep(800);
  ok('«Continuar» la reanuda', await b.eval(`!PM.op.pausado`));
  // volver al pasamanos durante un tránsito: estado coherente
  await b.eval(`document.querySelector('[data-pm-a="volver"]').click()`); await b.sleep(2500);
  ok('«Volver al pasamanos» regresa al mecanismo y deja las esclusas en reposo', await b.eval(`PM.modo.actual==='pasamanos' && PM.herramientas() && !PM.op.transitoActivo() && Object.values(PM.op.barcos).every(B=>B.estado==='espera') && !(()=>{for(let p=PM.crucero.grupoBarco;p;p=p.parent)if(!p.visible)return false;return true})() && getComputedStyle(document.querySelector('.pm-barra-b')).display==='none' && !document.querySelector('#pm-panel-avanzado:not([hidden])')`));
  const errores = b.logs.filter(l => /\[error\]|exception/i.test(l));
  ok('Sin errores de JavaScript ni WebGL', errores.length === 0, errores.slice(0, 3).join(' | '));
} catch (e) { ok('Ejecución de la prueba', false, e.message); }
finally { await b.close(); }
const fallos = res.filter(r => !r.c).length;
console.log(`\n${res.length - fallos}/${res.length} comprobaciones correctas`);
process.exitCode = fallos ? 1 : 0;
