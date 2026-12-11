// Vínculos de las piezas con el plano PDF incluido en la aplicación.
// - Clic real sobre una pieza del modelo → ficha → «Ver en plano» → hoja correcta, centrada y ampliada en su llamada.
// - El resaltado sigue sobre el mismo punto del plano al ampliar, desplazar y cambiar el tamaño de la ventana.
// - «Volver al modelo» conserva la selección y la cámara.
// - Verificación cruzada de todos los vínculos: el texto que pdf.js lee dentro de cada zona resaltada contiene el
//   código (llamadas y filas) o el rótulo (vistas). Los vínculos se extrajeron con PyMuPDF (extraer_vinculos.py).
// Uso (desde fuente\):  node pruebas\plano_e2e.mjs [url del HTML] [carpeta de capturas]
import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const url = process.argv[2] || pathToFileURL(path.resolve('..', 'PASAMANOS_PEDRO_MIGUEL.html')).href;
const capturas = path.resolve(process.argv[3] || path.resolve('..', 'Capturas'));
fs.mkdirSync(capturas, { recursive: true });
const res = []; const ok = (n, c, d = '') => { res.push({ n, c: !!c, d }); console.log(`${c ? 'OK  ' : 'FALLO'} ${n}${d ? ' · ' + d : ''}`); };
const b = await launch({ width: 1600, height: 900 });
try {
  await b.goto(url);
  await b.waitFor('window.PM && PM.modo && PM.modo.actual === "pasamanos" && PM.piezas && PM.piezas.listo', 240000);
  await b.eval(`PM.tutorial.cerrarInvitacion && PM.tutorial.cerrarInvitacion()`);
  await b.sleep(2500);
  ok('El PDF original está incrustado (sin descargas)', await b.eval(`document.getElementById('pm-plano-pdf').textContent.length > 9e6 && !!document.getElementById('pm-pdfjs-lib') && !!document.getElementById('pm-pdfjs-worker')`));
  // clic real sobre un tornillo visible del mecanismo
  await b.eval(`PM.interno().vista('PASAMANOS', 0.01)`); await b.sleep(2500);
  // se acerca la cámara a un tornillo hexagonal del mecanismo y se pulsa con el ratón sobre él (selección propia de la
  // aplicación); se prueban el centro y las esquinas proyectadas de su caja hasta seleccionar el tornillo
  let punto = null;
  for (let k = 0; k < 24 && !punto; k++) {
    const pts = await b.eval(`(()=>{const S=__sim,T=S.THREE;const bs=S.machine.meshes.filter(m=>m.visible&&m.userData.part&&/hex_bolt|hex_cap/.test(m.userData.part.name));
      const m=bs[(${k}*7)%bs.length];const bx=new T.Box3().setFromObject(m),c=bx.getCenter(new T.Vector3());const cm=new T.Box3().setFromObject(S.machine.root).getCenter(new T.Vector3());
      const d=c.clone().sub(cm);d.y=Math.abs(d.y)+0.6;d.normalize();const cam=S.three.camera;PM.run('viewTo',c.clone().addScaledVector(d,0.7),c,0.01);
      window.__pmPrueba={bx,c};return m.userData.part.name})()`);
    await b.sleep(1100);
    const cand = await b.eval(`(()=>{const {bx,c}=window.__pmPrueba,T=__sim.THREE,cam=__sim.three.camera;const ps=[c];for(const x of [bx.min.x,bx.max.x])for(const y of [bx.min.y,bx.max.y])for(const z of [bx.min.z,bx.max.z])ps.push(new T.Vector3(x,y,z).lerp(c,0.25));
      return ps.map(p=>{const q=p.clone().project(cam);return [(q.x+1)/2*innerWidth,(1-q.y)/2*innerHeight]}).filter(([x,y])=>{const el=document.elementFromPoint(x,y);return x>0&&y>0&&x<innerWidth&&y<innerHeight&&!(el&&el.closest('.pm-barra-modo,.rightpanel,.topbar,.pm-ficha-flotante,.pm-invitacion'))})})()`);
    for (const [x, y] of cand) {
      await b.eval(`PM.piezas.limpiar()`); await b.click(x, y); await b.sleep(700);
      const nombre = await b.eval(`(()=>{const f=PM.piezas.ficha();return f&&!f.multiple?f.codigo+' '+f.nombre:''})()`);
      if (/TORNILLO|PERNO/i.test(nombre)) { punto = { x, y, nombre: pts + ' → ' + nombre }; break; }
    }
  }
  ok('Se pulsa con el ratón sobre un tornillo del modelo', !!punto, punto ? punto.nombre : '');
  const sel = await b.eval(`(()=>{const id=PM.plano.nodoSeleccionado();const f=PM.piezas.ficha();return id?{id,codigo:f.codigo,nombre:f.nombre,ficha:!document.querySelector('.pm-ficha-flotante').hidden,boton:!!document.querySelector('[data-pm-accion="verEnPlano"]:not([disabled])')}:null})()`);
  ok('Clic sobre la pieza: queda seleccionada y la ficha muestra nombre y código', !!sel && sel.ficha && /TORNILLO|PERNO/i.test(sel.nombre), sel ? `${sel.codigo} · ${sel.nombre}` : 'sin selección');
  ok('La ficha ofrece «Ver en plano»', !!sel && sel.boton);
  const camAntes = await b.eval(`__sim.three.camera.position.toArray().map(v=>+v.toFixed(3)).join(',')`);
  await b.eval(`document.querySelector('[data-pm-accion="verEnPlano"]').click()`);
  await b.waitFor(`PM.plano.abierto && PM.plano.estado().renderizado`, 120000);
  await b.sleep(800);
  let e = await b.eval(`PM.plano.estado()`);
  const esperado = await b.eval(`PM.plano.vinculoDe(${JSON.stringify(sel && sel.id)}).v.sitios[0]`);
  ok('Abre el visor en la hoja correcta', e.pagina === esperado.pagina, `hoja ${esperado.hoja} (página ${e.pagina})`);
  const centro = [e.area[0] + e.area[2] / 2, e.area[1] + e.area[3] / 2];
  const cx = (e.sitio.pantalla[0] + e.sitio.pantalla[2]) / 2, cy = (e.sitio.pantalla[1] + e.sitio.pantalla[3]) / 2;
  const dest = e.sitio.destinoPantalla || [cx, cy];
  const mx = (Math.min(cx, dest[0]) + Math.max(cx, dest[0])) / 2, my = (Math.min(cy, dest[1]) + Math.max(cy, dest[1])) / 2;
  ok('Centra el punto de la pieza en el visor', Math.abs(mx - centro[0]) < e.area[2] * 0.12 && Math.abs(my - centro[1]) < e.area[3] * 0.12, `desvío ${Math.round(mx - centro[0])}, ${Math.round(my - centro[1])} px`);
  ok('Amplía la zona (escala ≥ 3× la de hoja completa)', e.esc > 3 * Math.min(e.area[2] / e.ancho, e.area[3] / e.alto), `escala ${e.esc.toFixed(2)} px/pt`);
  const txt = await b.eval(`PM.plano.textoEn(${e.pagina}, ${JSON.stringify(e.sitio.rect)})`);
  ok('pdf.js lee el código de la pieza dentro del resaltado', txt.some(t => t === sel.codigo || t.startsWith(sel.codigo)), txt.join(' '));
  const svgOk = async () => b.eval(`(()=>{const e=PM.plano.estado(),c=document.querySelector('.pm-plano-svg .pm-pl-activo'),r=document.querySelector('.pm-plano-area').getBoundingClientRect();if(!c)return null;
    const bx=c.getBBox(),x=r.left+bx.x+bx.width/2,y=r.top+bx.y+bx.height/2,ex=(e.sitio.pantalla[0]+e.sitio.pantalla[2])/2,ey=(e.sitio.pantalla[1]+e.sitio.pantalla[3])/2;return Math.hypot(x-ex,y-ey)})()`);
  ok('El resaltado está sobre la llamada', (await svgOk()) < 3);
  await b.shot(path.join(capturas, 'plano_01_ver_en_plano_tornillo.png'));
  // ampliar con la rueda en otro punto y desplazar arrastrando
  await b.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: e.area[0] + e.area[2] * 0.3, y: e.area[1] + e.area[3] * 0.4, deltaX: 0, deltaY: -600 }); await b.sleep(600);
  await b.drag(e.area[0] + 300, e.area[1] + 300, e.area[0] + 420, e.area[1] + 360); await b.sleep(900);
  const d1 = await svgOk();
  ok('Tras ampliar y desplazar el resaltado sigue sobre la llamada', d1 !== null && d1 < 3, `${d1 && d1.toFixed(2)} px`);
  // cambiar el tamaño de la ventana
  await b.send('Emulation.setDeviceMetricsOverride', { width: 1180, height: 760, deviceScaleFactor: 1, mobile: false }); await b.sleep(1500);
  const d2 = await svgOk();
  ok('Tras cambiar el tamaño del visor el resaltado sigue sobre la llamada', d2 !== null && d2 < 3, `${d2 && d2.toFixed(2)} px`);
  await b.send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false }); await b.sleep(1200);
  // otra ubicación de la lista (vista de detalle o fila de la lista de partes)
  const n = await b.eval(`document.querySelectorAll('.pm-plano-sitio').length`);
  if (n > 1) { await b.eval(`document.querySelectorAll('.pm-plano-sitio')[${n - 1}].click()`); await b.waitFor(`PM.plano.estado().renderizado`, 60000); await b.sleep(800); e = await b.eval(`PM.plano.estado()`); ok('Las demás ubicaciones de la pieza también se señalan', !!e.sitio && (await svgOk()) < 3, e.sitio.tipo + ' en la página ' + e.pagina); }
  // volver al modelo
  await b.eval(`document.querySelector('[data-pm-plano="volver"]').click()`); await b.sleep(800);
  const tras = await b.eval(`({abierto:PM.plano.abierto, id:PM.plano.nodoSeleccionado(), cam:__sim.three.camera.position.toArray().map(v=>+v.toFixed(3)).join(','), modo:PM.modo.actual, herr:PM.herramientas()})`);
  ok('«Volver al modelo» conserva la pieza seleccionada y la cámara', !tras.abierto && tras.id === sel.id && tras.cam === camAntes && tras.modo === 'pasamanos' && tras.herr);
  // pieza sin número propio: se explica y se muestra su conjunto
  await b.eval(`PM.piezas.seleccionar('nodo', '8/otras/4')`); await b.sleep(400);
  const otra = await b.eval(`(()=>{const v=PM.plano.vinculoDe('8/otras/4');return v?{propio:v.propio,codigo:v.v.codigo}:null})()`);
  ok('Una pieza sin número propio remite a su conjunto y lo explica', !!otra && !otra.propio && otra.codigo === '8', otra ? 'conjunto ' + otra.codigo : '');
  // ejemplos documentados
  for (const [id, f] of [['24/24C', 'plano_02_base_del_cilindro_24C.png'], ['10', 'plano_03_contrapeso_modular_10.png'], ['6/6C', 'plano_04_tornillo_6C.png']]) {
    await b.eval(`PM.piezas.seleccionar('nodo', ${JSON.stringify(id)}); PM.plano.verNodo(${JSON.stringify(id)})`);
    await b.waitFor(`PM.plano.estado().renderizado && PM.plano.estado().codigo === ${JSON.stringify(id.split('/').pop())}`, 60000); await b.sleep(900);
    await b.shot(path.join(capturas, f));
  }
  await b.eval(`PM.plano.cerrar()`);
  // verificación cruzada de todos los vínculos con el texto de pdf.js
  const cruz = await b.eval(`(async()=>{await PM.plano.cargar();const V=PM.plano.vinculos,cache={};
    const textos=async p=>{if(cache[p])return cache[p];const pg=await PM.plano.doc.getPage(p),vp=pg.getViewport({scale:1}),tc=await pg.getTextContent();
      return cache[p]=tc.items.filter(it=>it.str&&it.str.trim()).map(it=>{const [x,y]=vp.convertToViewportPoint(it.transform[4],it.transform[5]);const h=Math.hypot(it.transform[2],it.transform[3]);return {s:it.str.trim(),cx:(x+it.width/2)/vp.width,cy:(y-h/2)/vp.height}})};
    let total=0,bien=0;const malos=[];
    for(const [id,v] of Object.entries(V.vinculos))for(const s of v.sitios){total++;const t=await textos(s.pagina);const m=0.004;const [a,b2,c,d]=s.rect;
      const dentro=t.filter(q=>q.cx>=a-m&&q.cx<=c+m&&q.cy>=b2-m&&q.cy<=d+m).map(q=>q.s).join(' ');
      const cods=v.codigo.split(/[–-]/).map(x=>x.trim());
      const okSitio=s.tipo==='titulo'?dentro.replace(/\\s+/g,' ').includes(s.texto.split(' ')[0]):cods.some(cd=>new RegExp('(^|\\\\s)'+cd+'(\\\\s|$)').test(dentro));
      if(okSitio)bien++;else malos.push(v.codigo+' '+s.tipo+' p'+s.pagina+' «'+dentro.slice(0,40)+'»');}
    return {total,bien,malos:malos.slice(0,8)}})()`);
  ok('Verificación cruzada: el texto de pdf.js coincide en todas las ubicaciones', cruz.bien === cruz.total, `${cruz.bien}/${cruz.total}${cruz.malos.length ? ' · ' + cruz.malos.join(' | ') : ''}`);
  const cobertura = await b.eval(`(()=>{const V=PM.plano.vinculos.vinculos;const ids=Object.keys(V);const con=ids.filter(i=>V[i].sitios.length);const llam=ids.filter(i=>V[i].sitios.some(s=>s.tipo==='llamada'&&s.destino));return {n:ids.length,con:con.length,llam:llam.length}})()`);
  ok('Todos los códigos del catálogo tienen ubicación en el plano', cobertura.con === cobertura.n, `${cobertura.con}/${cobertura.n} · ${cobertura.llam} con llamada y línea guía`);
  const errores = b.logs.filter(l => /\[error\]|exception/i.test(l));
  ok('Sin errores de JavaScript', errores.length === 0, errores.slice(0, 3).join(' | '));
  const red = b.logs.filter(l => /https?:\/\//.test(l) && !/127\.0\.0\.1|localhost/.test(l));
  ok('Sin peticiones a Internet', red.length === 0, red.slice(0, 2).join(' | '));
} catch (e) { ok('Ejecución de la prueba', false, e.message); }
finally { await b.close(); }
const fallos = res.filter(r => !r.c).length;
console.log(`\n${res.length - fallos}/${res.length} comprobaciones correctas`);
process.exitCode = fallos ? 1 : 0;
