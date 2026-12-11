// Pruebas de extremo a extremo de «Planos y modelos 3D» en Chrome o Edge sin ventana, abriendo el HTML como con doble
// clic (file://), con ratón y teclado reales (protocolo DevTools). Resultado en pruebas\RESULTADOS_PRUEBAS.txt y capturas
// en «planos modelos 3D\capturas».
// Uso (desde fuente\):  node pruebas\planos3d_e2e.mjs
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { launch } from '../herramientas/cdp.mjs';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const raiz = path.resolve(aqui, '..', '..');
const html = path.join(raiz, 'PLANOS_MODELOS_3D.html');
const url = pathToFileURL(html).href;
const capturas = path.join(raiz, 'capturas'); fs.mkdirSync(capturas, { recursive: true });
const datos = path.join(aqui, 'datos');
const res = [], omitidas = []; let seccion = '';
const ok = (n, c, d = '') => { res.push({ s: seccion, n, c: !!c, d }); console.log(`${c ? 'OK   ' : 'FALLO'} ${n}${d ? ' · ' + d : ''}`); };
const sec = s => { seccion = s; console.log('\n== ' + s); };
const b64 = f => fs.readFileSync(f).toString('base64');
const t0 = Date.now();

// plano de ejemplo: mismas constantes que herramientas\crear_ejemplo_soporte.py
const S = (72 / 25.4) / 5, PX = 330, PZ = 235, AX = 330, AY = 655;
const P = (x, z) => [PX + x * S, PZ + z * S], A = (x, y) => [AX + x * S, AY - y * S];

const b = await launch({ width: 1600, height: 900 });
const ev = (e, o) => b.eval(e, o);
const pant = async p => ev(`P3D.PLN.aPantallaPagina(${p[0]}, ${p[1]})`);
const dibujado = () => b.waitFor('P3D.PLN.estadoVisor().renderizado', 20000).then(() => b.sleep(150));
const enfocarPlano = async (x0, y0, x1, y1) => { await ev(`P3D.PLN.enfocarCaja(${x0}, ${y0}, ${x1}, ${y1}, {margen: 0.02, minimo: 0.01})`); await b.sleep(300); await ev('P3D.PLN.esperarDibujo()'); };
const herr = async t => { await ev(`P3D.PLN.usarHerramienta('${t}')`); await b.sleep(80); };
const arrastrar = async (p, q) => { const [x0, y0] = await pant(p), [x1, y1] = await pant(q); await b.drag(x0, y0, x1, y1, 10); await b.sleep(400); };
const clicPlano = async p => { const [x, y] = await pant(p); await b.click(x, y); await b.sleep(350); };
const esperarDialogo = () => b.waitFor(`!!document.querySelector('.p3d-dlg')`, 8000);
const aceptarDialogo = async (valores = {}) => {
  await esperarDialogo();
  await ev(`(()=>{const v=${JSON.stringify(valores)};for(const [k,x] of Object.entries(v)){const i=document.getElementById('dlg-'+k);if(!i)continue;if(i.type==='checkbox')i.checked=!!x;else i.value=x;}document.querySelector('.p3d-dlg button[type=submit]').click();})()`);
  await b.sleep(400);
};
const ultimo = () => ev(`(()=>{const e=P3D.S.P.elementos[P3D.S.P.elementos.length-1];return e?JSON.parse(JSON.stringify(e)):null})()`);
const tam3d = id => ev(`(()=>{const I=P3D.V3D.internos(),T=I.THREE;const ms=P3D.V3D.mallasDe('${id}');if(!ms.length)return null;const s=P3D.V3D.cajaDe(ms).getSize(new T.Vector3());return [s.x,s.y,s.z].map(v=>+v.toFixed(2))})()`);
const cerca = (a, e, tol) => Math.abs(a - e) <= tol * Math.max(1, Math.abs(e));
// punto de la pantalla donde un clic real cae sobre el elemento (se prueban vértices de sus mallas)
const puntoSobre = (id, prefijo = '') => ev(`(()=>{const I=P3D.V3D.internos(),T=I.THREE;const ms=(I.elementoAMallas.get(${JSON.stringify(id)})||[]).map(x=>x.malla);
  const r=P3D.V3D.lienzo3d().getBoundingClientRect();const v=new T.Vector3();
  for(const m of ms){const pos=m.geometry.attributes.position;const paso=Math.max(1,Math.floor(pos.count/80));
    for(let i=0;i<pos.count;i+=paso){v.fromBufferAttribute(pos,i).applyMatrix4(m.matrixWorld);
      const c=new T.Box3().setFromObject(m).getCenter(new T.Vector3());v.lerp(c,0.15);
      const [x,y]=P3D.V3D.aPantalla(v.toArray());if(x<r.left+60||x>r.right-140||y<r.top+70||y>r.bottom-60)continue;
      const el=document.elementFromPoint(x,y);if(el!==P3D.V3D.lienzo3d())continue;
      const h=P3D.V3D.elegir(x,y);if(h&&h.elementoId===${JSON.stringify(id)})return [x,y];}}
  return null})()`);
const errores = () => b.logs.filter(l => /\[exception\]|\[error\]|log:error/.test(l) && !/favicon|DevTools/.test(l));

try {
  // ------------------------------------------------------------ A. inicio
  sec('A. Apertura (file://, sin servidor ni Internet)');
  await b.goto(url);
  await b.waitFor('window.P3D && P3D.listo', 90000);
  ok('Se abre con doble clic (file://) y arranca', true, url.slice(0, 60) + '…');
  ok('Pantalla de bienvenida con ejemplos', await ev(`!document.querySelector('.p3d-bienvenida').hidden && document.querySelectorAll('.p3d-bv-tarjeta').length >= 5`));
  ok('Todo el código va dentro del HTML (three.js, pdf.js, aplicación)', await ev(`document.querySelectorAll('script[data-mod]').length >= 35 && !!document.querySelector('script[data-mod="pdfjs/pdf.worker.min.mjs"]')`));
  await b.shot(path.join(capturas, '01_bienvenida.png'));

  // ------------------------------------------------------------ B. ejemplo del soporte
  sec('B. Ejemplo del soporte');
  await ev(`P3D.acciones.ejemplo('soporte')`);
  await b.waitFor('P3D.S.P && P3D.S.P.elementos.length === 12', 30000);
  await ev('P3D.esperarCarga()'); await dibujado();
  const est = JSON.parse(await ev(`JSON.stringify(P3D.V3D.estadisticas())`));
  ok('12 elementos y 9 sólidos generados desde el plano', est.mallas === 9 && est.elegibles === 9, JSON.stringify(est));
  const disp = JSON.parse(await ev(`JSON.stringify({v:(()=>{const r=P3D.V3D.lienzo3d().getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})(),p:(()=>{const r=document.querySelector('.pp-area').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})()})`));
  ok('Modelo 3D a la izquierda y plano a la derecha, sin solaparse', disp.v[2] <= disp.p[0] && disp.v[2] - disp.v[0] > 500 && disp.p[2] - disp.p[0] > 400, JSON.stringify(disp));
  const placa = await tam3d('e-placa'), col = await tam3d('e-columna'), perno = await tam3d('e-perno-1'), cart = await tam3d('e-cartela-derecha');
  ok('Placa base 400 × 20 × 250 mm (extrusión con 4 agujeros)', cerca(placa[0], 400, 0.005) && cerca(placa[1], 20, 0.005) && cerca(placa[2], 250, 0.005), JSON.stringify(placa));
  ok('Columna Ø114,3 × 300 mm (tubo: hueco interior)', cerca(col[0], 114.3, 0.01) && cerca(col[1], 300, 0.005), JSON.stringify(col));
  ok('Perno Ø20 × 120 mm (revolución del alzado)', cerca(perno[0], 20, 0.02) && cerca(perno[1], 120, 0.005) && cerca(perno[2], 20, 0.02), JSON.stringify(perno));
  ok('Cartela 122,85 × 150 × 12 mm (polígono del alzado)', cerca(cart[0], 122.85, 0.005) && cerca(cart[1], 150, 0.005) && cerca(cart[2], 12, 0.005), JSON.stringify(cart));
  await b.shot(path.join(capturas, '02_ejemplo_soporte.png'));
  // modelado automático de una vista: una pieza por zona cerrada
  const det = await ev(`(async()=>{const ids=await P3D.acciones.detectarPiezas('v-planta',{prof:10,desde:400,huecos:true,globos:true});const T=P3D.V3D.internos().THREE;
    return JSON.stringify(ids.map(id=>{const e=P3D.ST.elemento(id);const s=P3D.V3D.cajaDe(P3D.V3D.mallasDe(id)).getSize(new T.Vector3());return {f:e.trazo.forma,h:(e.trazo.huecos||[]).length,x:Math.round(s.x),z:Math.round(s.z)}}))})()`);
  const dz = JSON.parse(det);
  ok('«Detectar piezas» en la planta: placa 400 × 250 y brida 200 × 200, cada una con sus 4 agujeros', dz.some(z => z.h === 4 && cerca(z.x, 400, 0.01) && cerca(z.z, 250, 0.01)) && dz.some(z => z.h === 4 && cerca(z.x, 200, 0.02) && cerca(z.z, 200, 0.02)),
    `${dz.length} zonas: ${dz.map(z => `${z.x}×${z.z}${z.h ? '/' + z.h + 'h' : ''}`).join(', ')}`);
  ok('  los agujeros no se convierten en piezas', !dz.some(z => z.f === 'circulo'));
  await ev(`P3D.ST.deshacer()`); await b.sleep(300);
  ok('  Ctrl+Z deshace toda la detección', await ev(`P3D.S.P.elementos.length === 12`));

  // ------------------------------------------------------------ C. clic en el 3D → plano a la derecha
  sec('C. Clic en una pieza del modelo 3D → su ubicación en el plano (sin ocultar el 3D)');
  for (const [id, tipo] of [['e-columna', 'contorno'], ['e-brida', 'contorno'], ['e-cartela-izquierda', 'contorno'], ['e-perno-2', 'contorno']]) {
    const p = await puntoSobre(id);
    if (!p) { ok(`Clic sobre ${id}`, false, 'no se encontró un punto visible'); continue; }
    await b.click(p[0], p[1]); await b.sleep(500); await dibujado();
    const r = JSON.parse(await ev(`JSON.stringify({sel:P3D.S.sel&&P3D.S.sel.id,v:P3D.PLN.estadoVisor(),lienzo:(()=>{const r=P3D.V3D.lienzo3d().getBoundingClientRect();return [r.left,r.top,r.width,r.height]})(),visible:document.elementFromPoint(${p[0]},${p[1]})===P3D.V3D.lienzo3d()})`));
    const s = r.v.sitio, a = r.v.area;
    const dentro = s && s.pantalla && s.pantalla[0] >= a[0] - 2 && s.pantalla[2] <= a[0] + a[2] + 2 && s.pantalla[1] >= a[1] - 2 && s.pantalla[3] <= a[1] + a[3] + 2;
    ok(`Clic real en ${id} → plano centrado en su ${tipo}`, r.sel === id && s && s.tipo === tipo && dentro && r.v.renderizado, `sitio ${JSON.stringify(s && s.pantalla && s.pantalla.map(Math.round))} en área ${JSON.stringify(a.map(Math.round))}`);
    ok(`  el modelo 3D sigue visible y del mismo tamaño`, r.visible && r.lienzo[2] === disp.v[2] - disp.v[0], JSON.stringify(r.lienzo));
  }
  await b.shot(path.join(capturas, '03_clic_en_perno_plano_a_la_derecha.png'));
  // pieza sin ubicación propia → la del conjunto
  ok('Pieza sin ubicación propia → se señala la del conjunto (como en el simulador)', await ev(`(()=>{const r=P3D.ST.sitiosDe(P3D.ST.elemento('e-perno-2'));return r.sitios.length>0 && (r.propio || r.de.id==='e-pernos')})()`));
  // fichas de ubicaciones: llamada y lista de partes
  await ev(`P3D.ST.seleccionar('e-pernos',{origen:'arbol'})`); await b.sleep(400); await dibujado();
  const chips = await ev(`[...document.querySelectorAll('.pp-sitio')].map(x=>x.querySelector('.pp-sitio-tipo').textContent)`);
  ok('Conjunto «5 PERNO DE ANCLAJE»: globo y fila de la lista de partes', chips.includes('Llamada (globo)') && chips.includes('Lista de partes'), chips.join(', '));
  await ev(`[...document.querySelectorAll('.pp-sitio')].find(x=>/Lista/.test(x.textContent)).click()`); await b.sleep(400); await dibujado();
  const vl = JSON.parse(await ev(`JSON.stringify(P3D.PLN.estadoVisor().sitio)`));
  const txtLista = await ev(`(async()=>{const c=${JSON.stringify(vl.caja)};const t=await P3D.PLN.textosPagina('p-soporte',1);return t.filter(o=>(o.y0+o.y1)/2>c[1]&&(o.y0+o.y1)/2<c[3]&&(o.x0+o.x1)/2>c[0]&&(o.x0+o.x1)/2<c[2]).map(o=>o.str).join(' ')})()`);
  ok('La fila resaltada es la del ítem 5', /^5 4 PERNO DE ANCLAJE/.test(txtLista), txtLista.slice(0, 60));
  await b.shot(path.join(capturas, '04_lista_de_partes.png'));

  // ------------------------------------------------------------ D. clic en el plano → pieza en 3D; árbol
  sec('D. Plano → 3D y árbol → plano');
  await ev(`P3D.ST.seleccionar(null)`); await ev(`P3D.PLN.ajustar()`); await dibujado();
  await ev(`P3D.PLN.verTodo(true)`);
  const g4 = P(150 / S - 0, -95 / S); // centro del globo 4 de la planta: (PX+150, PZ-95)
  await clicPlano([PX + 150, PZ - 95]);
  ok('Clic en el globo 4 del plano → selecciona la brida en 3D', await ev(`P3D.S.sel && P3D.S.sel.id === 'e-brida' && P3D.V3D.internos().mallaAInfo.size > 0`));
  void g4;
  await clicPlano(P(-150, 110));
  ok('Clic dentro del contorno de la placa → selecciona la placa', await ev(`P3D.S.sel && P3D.S.sel.id === 'e-placa'`));
  await ev(`P3D.PLN.verTodo(false)`);
  await ev(`[...document.querySelectorAll('.p3d-fila')].find(f=>f.dataset.id==='e-columna').click()`); await b.sleep(500); await dibujado();
  ok('Clic en el árbol → plano en la columna', await ev(`P3D.S.sel.id==='e-columna' && P3D.PLN.estadoVisor().sitio.tipo==='contorno'`));

  // ------------------------------------------------------------ E. modelar desde un plano nuevo
  sec('E. Modelar desde el plano: vistas, escala, origen y trazado');
  await ev(`window.__p3dSinAviso = true; P3D.S.sucio = false; P3D.ST.nuevo()`); await ev('P3D.esperarCarga()');
  await ev(`P3D.agregarPlanoArchivo('plano_soporte_ejemplo.pdf', Uint8Array.from(atob('${b64(path.join(datos, 'plano_soporte_ejemplo.pdf'))}'), c => c.charCodeAt(0)))`);
  await dibujado();
  ok('Plano PDF añadido; rótulo de la hoja leído del cajetín (M-0001)', await ev(`P3D.S.P.planos.length===1 && P3D.S.P.planos[0].paginas[0].hoja==='M-0001'`), await ev(`P3D.S.P.planos[0].paginas[0].hoja`));
  // vista de planta
  await enfocarPlano(140, 110, 520, 400);
  await herr('vista');
  await arrastrar([PX - 250 * S - 30, PZ - 140 * S - 34], [PX + 250 * S + 30, PZ + 140 * S + 34]);
  await esperarDialogo();
  const nDet = await ev(`document.getElementById('dlg-n').value`), tipoDet = await ev(`document.getElementById('dlg-tipo').value`);
  ok('Escala «ESCALA 1:5» detectada en el texto del plano', nDet === '5', 'N = ' + nDet);
  ok('Tipo propuesto: planta', tipoDet === 'planta');
  await aceptarDialogo({ nombre: 'Planta' });
  const vP = JSON.parse(await ev(`JSON.stringify(P3D.S.P.vistas[0])`));
  ok('Vista creada con 1:5 (1,7639 mm por punto)', cerca(vP.mmPorUnidad, 5 * 25.4 / 72, 1e-6) && vP.escalaTexto === '1:5', vP.mmPorUnidad.toFixed(6));
  ok('Tras crear la vista se activa la herramienta Origen', await ev(`P3D.PLN.herramientaActual()==='origen'`));
  await clicPlano(P(0, 0));
  const oP = JSON.parse(await ev(`JSON.stringify(P3D.S.P.vistas[0].origen)`));
  ok('Origen de la planta en el centro de la placa', Math.hypot(oP[0] - PX, oP[1] - PZ) < 0.6, JSON.stringify(oP.map(v => +v.toFixed(2))));
  // rectángulo de la placa
  await herr('rect');
  await arrastrar(P(-200, -125), P(200, 125));
  let e = await ultimo();
  let t = await tam3d(e.id);
  ok('Rectángulo → pieza extruida de 400 × 250 mm', e.trazo && cerca(t[0], 400, 0.006) && cerca(t[2], 250, 0.006), JSON.stringify(t));
  // profundidad desde la ficha (teclado real)
  await ev(`(()=>{const i=[...document.querySelectorAll('.p3d-ficha input')].find(x=>/Espesor/.test(x.title));i.focus();i.select();})()`);
  await b.send('Input.insertText', { text: '20' }); await b.key('Enter', 'Enter', 13); await b.sleep(400);
  t = await tam3d(e.id);
  ok('Profundidad escrita en la ficha → 20 mm de espesor', cerca(t[1], 20, 0.001), JSON.stringify(t));
  // la flecha del teclado suma 1 mm
  await ev(`(()=>{const i=[...document.querySelectorAll('.p3d-ficha input')].find(x=>/Espesor/.test(x.title));i.focus();})()`);
  await b.key('ArrowUp', 'ArrowUp', 38); await b.sleep(300);
  t = await tam3d(e.id);
  ok('Flecha ↑ en el campo → 21 mm', cerca(t[1], 21, 0.001), JSON.stringify(t));
  await b.key('ArrowDown', 'ArrowDown', 40); await b.sleep(300);
  const placaId = e.id;
  // contorno automático de la brida (con sus agujeros)
  await ev(`document.querySelector('.pp-area').focus()`);
  await enfocarPlano(250, 160, 410, 310);
  await herr('varita');
  await clicPlano(P(0, -40));
  await b.sleep(500);
  e = await ultimo();
  const areaEsp = 200 * 200 - 4 * Math.PI * 9 * 9;
  const areaW = await ev(`(()=>{const e=P3D.ST.elemento('${e.id}');const v=P3D.ST.vista(e.trazo.vistaId);return 0})()`);
  void areaW;
  const medW = JSON.parse(await ev(`(async()=>{const G=await import(window.__p3dModulo('app/geometria.js'));const e=P3D.ST.elemento('${e.id}');return JSON.stringify({m:G.medidasTrazo(P3D.ST.vista(e.trazo.vistaId),e.trazo),h:(e.trazo.huecos||[]).length,f:e.trazo.forma,n:(e.trazo.puntos||[]).length})})()`));
  ok('Contorno automático de la brida: cuadrado de 200 mm con 4 agujeros', e.id !== placaId && medW.h === 4 && cerca(medW.m.ancho, 200, 0.02) && cerca(medW.m.alto, 200, 0.02) && cerca(medW.m.area, areaEsp, 0.03),
    `${medW.n} vértices, ${medW.h} huecos, ${medW.m.ancho.toFixed(1)} × ${medW.m.alto.toFixed(1)} mm, área ${medW.m.area.toFixed(0)} (esperada ${areaEsp.toFixed(0)})`);
  await b.shot(path.join(capturas, '05_contorno_automatico_brida.png'));
  // contorno automático dentro de un agujero de la brida (planta): círculo de Ø18
  await enfocarPlano(PX + 50 * S, PZ + 50 * S, PX + 90 * S, PZ + 90 * S);
  await clicPlano(P(70, 70));
  e = await ultimo();
  const dW = await ev(`(()=>{const e=P3D.ST.elemento('${e.id}');return e.trazo.forma==='circulo'?2*e.trazo.radio*P3D.ST.vista(e.trazo.vistaId).mmPorUnidad:-1})()`);
  ok('Contorno automático dentro de un agujero → círculo de Ø18 mm', cerca(dW, 18, 0.04), dW.toFixed(2) + ' mm');
  await ev(`P3D.ST.quitarElemento('${e.id}')`);
  await enfocarPlano(250, 160, 410, 310);
  // círculo de la columna
  await herr('circulo');
  await arrastrar(P(0, 0), P(57.15, 0));
  e = await ultimo();
  const radio = await ev(`(()=>{const e=P3D.ST.elemento('${e.id}');return e.trazo.radio*P3D.ST.vista(e.trazo.vistaId).mmPorUnidad})()`);
  ok('Círculo → Ø114,3 mm', e.trazo.forma === 'circulo' && cerca(radio * 2, 114.3, 0.015), (radio * 2).toFixed(2) + ' mm');
  // alzado frontal
  await enfocarPlano(140, 420, 520, 780);
  await herr('vista');
  await arrastrar([AX - 250 * S - 30, AY - 360 * S - 10], [AX + 250 * S + 30, AY + 100 * S]);
  await esperarDialogo();
  ok('Segunda vista: se propone «Alzado frontal» con escala 1:5', (await ev(`document.getElementById('dlg-tipo').value`)) === 'frontal' && (await ev(`document.getElementById('dlg-n').value`)) === '5');
  await aceptarDialogo({});
  await clicPlano(A(0, 0));
  // polígono de la cartela (clic real en cada vértice y en el primero para cerrar)
  await herr('poligono');
  for (const p of [A(57.15, 20), A(180, 20), A(57.15, 170), A(57.15, 20)]) await clicPlano(p);
  await b.sleep(300);
  e = await ultimo();
  ok('Polígono de 3 vértices cerrado con clic en el primero', e.trazo && e.trazo.puntos.length === 3, (e.trazo && e.trazo.puntos.length) + ' vértices');
  t = await tam3d(e.id);
  ok('Cartela trazada en alzado: 122,85 × 150 mm', cerca(t[0], 122.85, 0.01) && cerca(t[1], 150, 0.01), JSON.stringify(t));
  // perno por revolución
  await herr('rect');
  await arrastrar(A(150, -80), A(170, 40));
  e = await ultimo();
  await ev(`(()=>{const s=[...document.querySelectorAll('.p3d-ficha select')].find(x=>[...x.options].some(o=>o.value==='revolucion'));s.value='revolucion';s.dispatchEvent(new Event('change'))})()`); await b.sleep(400);
  t = await tam3d(e.id);
  ok('Rectángulo + «Revolución» → perno Ø20 × 120 mm', cerca(t[0], 20, 0.03) && cerca(t[1], 120, 0.01) && cerca(t[2], 20, 0.03), JSON.stringify(t));
  const pernoId = e.id;
  // calibración con dos puntos sobre la cota 400 (en la planta)
  await enfocarPlano(140, 110, 520, 400);
  await ev(`P3D.ST.actualizarVista(P3D.S.P.vistas[0].id, {mmPorUnidad: 1, sinEscala: true}, false)`);
  await herr('escala');
  const yCota = PZ + 125 * S + 26;
  await clicPlano([PX - 200 * S, yCota]); await clicPlano([PX + 200 * S, yCota]);
  await aceptarDialogo({ mm: '400', todas: false });
  const kCal = await ev(`P3D.S.P.vistas[0].mmPorUnidad`);
  ok('Calibración con la cota de 400 mm → 1,7639 mm por punto', cerca(kCal, 5 * 25.4 / 72, 0.005), kCal.toFixed(5) + ' (clics redondeados al píxel)');
  // medir
  await herr('medir');
  await clicPlano(P(-100, -100)); await clicPlano(P(100, -100));
  const msg = await ev(`[...document.querySelectorAll('.p3d-aviso')].map(x=>x.textContent).join(' | ')`);
  const dm = (msg.match(/Distancia: ([\d.,]+) mm/) || [])[1];
  ok('Medir entre dos agujeros de la brida → 200 mm (±1 %)', dm && cerca(parseFloat(dm.replace('.', '').replace(',', '.')), 200, 0.01), 'medido ' + dm + ' mm');
  await ev(`[...document.querySelectorAll('.p3d-aviso button')].forEach(()=>{})`);
  // ubicación (zona) sobre el globo 1 para la placa
  await ev(`P3D.ST.seleccionar('${placaId}', {origen:'arbol'})`); await b.sleep(300);
  await enfocarPlano(120, 110, 220, 170);
  await herr('zona');
  await arrastrar([PX - 175 - 13, PZ - 95 - 13], [PX - 175 + 13, PZ - 95 + 13]);
  const ubZ = JSON.parse(await ev(`JSON.stringify(P3D.ST.elemento('${placaId}').ubicaciones)`));
  ok('Ubicación marcada sobre el globo 1 (con el texto leído del PDF)', ubZ.length === 1 && ubZ[0].tipo === 'llamada' && ubZ[0].texto === '1', JSON.stringify(ubZ.map(u => u.tipo + ':' + u.texto)));
  // búsqueda del código en el texto del PDF
  await ev(`P3D.ST.actualizarElemento('${placaId}', {codigo:'1', nombre:'PLACA BASE'})`);
  const busq = ev(`P3D.acciones.buscarCodigo('${placaId}')`);
  await esperarDialogo();
  const nEnc = await ev(`document.querySelectorAll('.p3d-dlg input[type=checkbox]').length`);
  await aceptarDialogo({}); await busq;
  const ubB = JSON.parse(await ev(`JSON.stringify(P3D.ST.elemento('${placaId}').ubicaciones.map(u=>u.tipo))`));
  ok('«Buscar 1» encuentra el otro globo y la fila de la lista (no la cantidad «1» de otras filas)', nEnc === 2 && ubB.filter(x => x === 'llamada').length === 2 && ubB.includes('lista'), `${nEnc} nuevas · ${ubB.join(', ')}`);
  // deshacer y rehacer con el teclado
  await ev(`document.activeElement && document.activeElement.blur(); P3D.PLN.usarHerramienta('mano')`);
  const antes = ubB.length;
  await b.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'z', code: 'KeyZ', windowsVirtualKeyCode: 90, modifiers: 2 }); await b.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'z', code: 'KeyZ', windowsVirtualKeyCode: 90, modifiers: 2 }); await b.sleep(300);
  const tras = await ev(`P3D.ST.elemento('${placaId}').ubicaciones.length`);
  await b.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'y', code: 'KeyY', windowsVirtualKeyCode: 89, modifiers: 2 }); await b.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'y', code: 'KeyY', windowsVirtualKeyCode: 89, modifiers: 2 }); await b.sleep(300);
  const reh = await ev(`P3D.ST.elemento('${placaId}').ubicaciones.length`);
  ok('Ctrl+Z deshace la búsqueda y Ctrl+Y la rehace', tras === 1 && reh === antes, `${antes} → ${tras} → ${reh}`);
  // edición de vértices: se arrastra una esquina de la placa 10 mm
  await ev(`P3D.ST.seleccionar('${placaId}', {origen:'trazo'})`);
  await enfocarPlano(140, 110, 520, 400);
  await herr('editar');
  await arrastrar(P(200, 125), P(210, 125));
  t = await tam3d(placaId);
  ok('Arrastrar un vértice en el plano modifica el sólido (≈ +10 mm)', cerca(t[0], 410, 0.01), JSON.stringify(t));
  await b.shot(path.join(capturas, '06_modelado_desde_el_plano.png'));
  // planos en 3D, rayos X, explosión
  await herr('mano');
  await ev(`P3D.UI.dom.bPlanos3d.click()`); await b.sleep(2500);
  ok('«Planos en 3D»: cada vista dibujada en el espacio', await ev(`P3D.V3D.internos().gPlanos.children.length === 2 && P3D.V3D.internos().gPlanos.visible`));
  await ev(`P3D.V3D.vistaPredefinida('iso')`); await b.sleep(800);
  await b.shot(path.join(capturas, '07_planos_en_3d.png'));
  await ev(`P3D.UI.dom.bPlanos3d.click(); P3D.ST.seleccionar('${pernoId}',{origen:'3d'}); P3D.UI.dom.bRayos.click()`); await b.sleep(500);
  ok('Rayos X con selección: el resto, transparente', await ev(`(()=>{let t=0,o=0;P3D.V3D.internos().raiz.traverse(m=>{if(m.isMesh&&m.material&&!m.material.userData.__resaltado){t++;if(m.material.transparent&&m.material.opacity<0.2)o++}});return t>0&&o===t})()`));
  await ev(`P3D.UI.dom.bRayos.click(); P3D.acciones.explosion(0.6)`); await b.sleep(300);
  ok('Explosión separa las piezas y vuelve a su sitio', await ev(`(()=>{const m=P3D.V3D.mallasDe('${pernoId}')[0];const a=m.position.clone();P3D.acciones.explosion(0);const d=a.distanceTo(m.position);return d>1})()`));

  // ------------------------------------------------------------ F. modelos 3D adjuntos
  sec('F. Adjuntar modelos 3D');
  const stl = 'solid c\n' + [[0, 0, 0, 10, 0, 0, 10, 10, 0], [0, 0, 0, 10, 10, 0, 0, 10, 0], [0, 0, 10, 10, 10, 10, 10, 0, 10], [0, 0, 10, 0, 10, 10, 10, 10, 10]].map(v => `facet normal 0 0 0\nouter loop\nvertex ${v.slice(0, 3).join(' ')}\nvertex ${v.slice(3, 6).join(' ')}\nvertex ${v.slice(6).join(' ')}\nendloop\nendfacet`).join('\n') + '\nendsolid c\n';
  const obj = 'o 12A_eje\nv 0 0 0\nv 50 0 0\nv 50 10 0\nv 0 10 0\nf 1 2 3 4\no tapa\nv 0 0 5\nv 20 0 5\nv 20 20 5\nf 5 6 7\n';
  const importar = (nombre, contenidoB64) => ev(`(async()=>{const r=await P3D.importarArchivos([{nombre:${JSON.stringify(nombre)},bytes:Uint8Array.from(atob('${contenidoB64}'),c=>c.charCodeAt(0))}]);return r.length})()`);
  const n0 = await ev(`P3D.S.P.elementos.length`);
  ok('STL importado', (await importar('cubo.stl', Buffer.from(stl).toString('base64'))) === 1);
  ok('OBJ importado; «12A_eje» toma el código 12A', (await importar('piezas.obj', Buffer.from(obj).toString('base64'))) === 1 && await ev(`P3D.S.P.elementos.some(e=>e.codigo==='12A')`));
  const glb = await ev(`(async()=>{const T=P3D.V3D.internos().THREE;const {GLTFExporter}=await import(window.__p3dModulo('three/addons/exporters/GLTFExporter.js'));const g=new T.Group();const m=new T.Mesh(new T.BoxGeometry(1,2,3),new T.MeshStandardMaterial());m.name='CAJA';g.add(m);const r=await new GLTFExporter().parseAsync(g,{binary:true});return P3D.PRY ? btoa(String.fromCharCode(...new Uint8Array(r))) : ''})()`);
  ok('GLB importado (metros → mm)', (await importar('caja.glb', glb)) === 1 && cerca((await ev(`(()=>{const m=P3D.S.P.modelos.find(x=>x.nombre==='caja.glb');const T=P3D.V3D.internos().THREE;return P3D.V3D.cajaModelo(m.id).getSize(new T.Vector3()).y})()`)), 2000, 0.001));
  const tStep = Date.now();
  const nStep = await importar('prueba_caja_eje.step', b64(path.join(datos, 'prueba_caja_eje.step')));
  const stepInfo = JSON.parse(await ev(`(()=>{const m=P3D.S.P.modelos.find(x=>x.nombre==='prueba_caja_eje.step');const T=P3D.V3D.internos().THREE;const s=P3D.V3D.cajaModelo(m.id).getSize(new T.Vector3());const piezas=P3D.S.P.elementos.filter(e=>(e.instancias||[]).some(i=>i.modeloId===m.id)).map(e=>e.nombre);return JSON.stringify({s:[s.x,s.y,s.z].map(v=>Math.round(v)),piezas,formato:m.formato})})()`));
  ok('STEP importado con el complemento OpenCascade (caja 100×60×20 y eje Ø20×80)', nStep === 1 && stepInfo.piezas.length >= 2 && stepInfo.s.includes(100) && stepInfo.s.includes(60), `${Date.now() - tStep} ms · ${JSON.stringify(stepInfo)}`);
  ok('Cada objeto de los modelos es una pieza del árbol', (await ev(`P3D.S.P.elementos.length`)) - n0 >= 8);
  await b.shot(path.join(capturas, '08_modelos_adjuntos.png'));

  // ------------------------------------------------------------ G. guardar, abrir y exportar
  sec('G. Guardar, abrir y exportar');
  const antesG = JSON.parse(await ev(`JSON.stringify({el:P3D.S.P.elementos.length,vi:P3D.S.P.vistas.length,mo:P3D.S.P.modelos.length,ub:P3D.S.P.elementos.reduce((s,e)=>s+e.ubicaciones.length,0),tri:P3D.V3D.estadisticas().triangulos})`));
  const p3dB64 = await ev(`(()=>{const u=P3D.PRY.empaquetar();let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)})()`);
  fs.writeFileSync(path.join(os.tmpdir(), 'prueba_planos3d.p3d'), Buffer.from(p3dB64, 'base64'));
  await ev(`P3D.S.sucio=false; P3D.ST.nuevo()`); await ev('P3D.esperarCarga()');
  await ev(`P3D.abrirBytes(Uint8Array.from(atob('${p3dB64}'),c=>c.charCodeAt(0)),{preguntar:false})`); await b.sleep(500);
  const desp = JSON.parse(await ev(`JSON.stringify({el:P3D.S.P.elementos.length,vi:P3D.S.P.vistas.length,mo:P3D.S.P.modelos.length,ub:P3D.S.P.elementos.reduce((s,e)=>s+e.ubicaciones.length,0),tri:P3D.V3D.estadisticas().triangulos})`));
  ok('Guardar (.p3d) y volver a abrir conserva todo', JSON.stringify(antesG) === JSON.stringify(desp), `${JSON.stringify(antesG)} · ${(Buffer.from(p3dB64, 'base64').length / 1024).toFixed(0)} KB`);
  const glbOut = await ev(`(async()=>{const u=await P3D.generarGLB();const n=new DataView(u.buffer).getUint32(12,true);const j=JSON.parse(new TextDecoder().decode(u.subarray(20,20+n)));return JSON.stringify({bytes:u.length,nodos:j.nodes.length,conCodigo:j.nodes.filter(x=>x.extras&&x.extras.p3d&&x.extras.p3d.codigo).length})})()`);
  const gO = JSON.parse(glbOut);
  ok('Exportar GLB con código y nombre de cada pieza en «extras»', gO.bytes > 1000 && gO.conCodigo >= 2, glbOut);
  const vj = JSON.parse(await ev(`JSON.stringify(P3D.PRY.vinculosJSON())`));
  const sitiosV = Object.values(vj.vinculos).flatMap(v => v.sitios);
  ok('Exportar vínculos (formato vinculos_plano.json, coordenadas 0..1)', sitiosV.length > 5 && sitiosV.every(s => s.rect && s.rect.every(v => v >= -0.01 && v <= 1.01)), `${Object.keys(vj.vinculos).length} piezas, ${sitiosV.length} sitios`);
  ok('Exportar vínculos en CSV (separador ; y BOM para Excel)', /^﻿codigo;nombre;conjunto;plano;hoja;pagina;tipo/.test(await ev(`P3D.PRY.vinculosCSV()`)));
  const imp = JSON.parse(await ev(`(()=>{const antes=P3D.S.P.elementos.reduce((s,e)=>s+e.ubicaciones.length,0);const j=P3D.PRY.vinculosJSON();for(const e of P3D.S.P.elementos)e.ubicaciones=[];
    const r=P3D.PRY.importarVinculos(j,P3D.S.P.planos[0].id);return JSON.stringify({antes,despues:P3D.S.P.elementos.reduce((s,e)=>s+e.ubicaciones.length,0),r})})()`));
  ok('Importar vínculos (el JSON exportado) restaura las ubicaciones', imp.antes > 0 && imp.antes === imp.despues, JSON.stringify(imp));
  // visor autónomo: se escribe y se abre
  await ev(`P3D.S.sucio = false; P3D.acciones.ejemplo('soporte')`); await b.waitFor(`P3D.S.P.elementos.length===12`, 20000); await ev('P3D.esperarCarga()');
  const htmlAut = await ev(`P3D.PRY.htmlAutonomo(P3D.PRY.empaquetar(), {titulo: 'Soporte de prueba'})`);
  const rutaAut = path.join(os.tmpdir(), 'visor_autonomo_prueba.html');
  fs.writeFileSync(rutaAut, htmlAut);
  await b.goto(pathToFileURL(rutaAut).href);
  await b.waitFor('window.P3D && P3D.listo && P3D.S.P.elementos.length===12', 60000); await ev('P3D.esperarCarga()'); await b.sleep(800);
  ok('Visor HTML autónomo: un archivo que abre el proyecto en modo visor', await ev(`document.body.classList.contains('modo-visor') && /soporte/i.test(document.title)`), `${(htmlAut.length / 1048576).toFixed(1)} MB`);
  const pa = await puntoSobre('e-brida');
  if (pa) { await b.click(pa[0], pa[1]); await b.sleep(500); await dibujado(); }
  ok('  y al hacer clic en una pieza muestra su plano a la derecha', !!pa && await ev(`P3D.S.sel && P3D.S.sel.id==='e-brida' && P3D.PLN.estadoVisor().sitio.tipo==='contorno'`));
  await b.shot(path.join(capturas, '09_visor_autonomo.png'));
  await b.goto(url); await b.waitFor('window.P3D && P3D.listo', 60000);

  // ------------------------------------------------------------ H. ejemplo del pasamanos
  sec('H. Ejemplo real: pasamanos MG 57 con el plano 5184-0002');
  // el ejemplo lleva el modelo y el plano del pasamanos: no viaja en el kit; sin él, la sección se omite (y se dice)
  if (!fs.existsSync(path.join(raiz, 'ejemplos', 'pasamanos_mg57.js'))) { omitidas.push('H. Ejemplo del pasamanos: falta ejemplos\\pasamanos_mg57.js'); console.log('OMITIDA: no está ejemplos\\pasamanos_mg57.js'); }
  else {
  const tP = Date.now();
  await ev(`P3D.acciones.ejemplo('pasamanos')`);
  await b.waitFor('P3D.S.P && P3D.V3D.estadisticas().mallas > 1000', 120000); await ev('P3D.esperarCarga()');
  const eP = JSON.parse(await ev(`JSON.stringify(P3D.V3D.estadisticas())`));
  ok('Modelo CAD completo: 1 504 mallas, todas elegibles', eP.mallas === 1504 && eP.elegibles === 1504, `${JSON.stringify(eP)} · ${Date.now() - tP} ms`);
  ok('161 elementos del catálogo y 315 ubicaciones', await ev(`P3D.S.P.elementos.length===161 && P3D.S.P.elementos.reduce((s,e)=>s+e.ubicaciones.length,0)===315`));
  // verificación cruzada: el texto del PDF bajo cada ubicación contiene el código
  const cruzar = async () => {
    const filasT = JSON.parse(await ev(`(async()=>{const out=[];for(const e of P3D.S.P.elementos){if(!e.codigo)continue;for(const u of e.ubicaciones){const t=await P3D.PLN.textosPagina(u.planoId,u.pagina);const r=u.rect;
      out.push({c:e.codigo,tipo:u.tipo,pag:u.pagina,tx:t.filter(o=>(o.x0+o.x1)/2>=r[0]-2&&(o.x0+o.x1)/2<=r[2]+2&&(o.y0+o.y1)/2>=r[1]-2&&(o.y0+o.y1)/2<=r[3]+2).map(o=>o.str).join(' ')})}}return JSON.stringify(out)})()`));
    const mal = filasT.filter(f => {
      const cods = f.c.split(/[–-]/).map(x => x.trim()), tx = f.tx.replace(/\s+/g, ' ');
      return !cods.some(c => f.tipo === 'detalle' ? tx.includes(c + '.') : tx.split(' ').includes(c));
    });
    return { total: filasT.length, mal, txt: `${filasT.length - mal.length}/${filasT.length} correctas` + (mal.length ? ' · ' + mal.slice(0, 6).map(f => f.c + '@' + f.pag + ':' + f.tx.slice(0, 30)).join(' | ') : '') };
  };
  const cz = await cruzar();
  ok('Las 315 ubicaciones caen sobre su código en el PDF (verificado con pdf.js)', cz.total === 315 && cz.mal.length === 0, cz.txt);
  // el vinculos_plano.json original del simulador se importa tal cual (emparejado por código y nombre)
  const rutaVin = path.resolve(raiz, '..', 'fuente', 'plano', 'vinculos_plano.json');
  if (fs.existsSync(rutaVin)) {
    const vinB64 = Buffer.from(fs.readFileSync(rutaVin)).toString('base64');
    const ri = JSON.parse(await ev(`(()=>{for(const e of P3D.S.P.elementos)e.ubicaciones=[];const j=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob('${vinB64}'),c=>c.charCodeAt(0))));return JSON.stringify(P3D.PRY.importarVinculos(j,'p-5184'))})()`));
    const cz2 = await cruzar();
    ok('Importar el vinculos_plano.json del simulador 5.8.4: 315 ubicaciones, todas sobre su código', cz2.total === 315 && cz2.mal.length === 0, `${JSON.stringify(ri)} · ${cz2.txt}`);
  }
  for (const [cod, hoja] of [['8', 'M-0002'], ['24C', 'M-0003'], ['10', 'M-0002']]) {
    const id = await ev(`P3D.S.P.elementos.find(e=>e.codigo===${JSON.stringify(cod)}).id`);
    await ev(`P3D.ST.seleccionar(null)`);
    const ids = await ev(`P3D.ST.descendientes(P3D.ST.elemento(${JSON.stringify(id)})).map(x=>x.id).filter(x=>P3D.V3D.mallasDe(x).length)`);
    let pnt = null;
    // se prueba desde varias direcciones hasta que la pieza se ve (muchas quedan tapadas por otras)
    for (const dir of [[1, 0.75, 1.15], [0, 1, 0.001], [1, 0.3, -1], [-1, 0.6, 1], [0, -1, 0.001], [-1, 0.2, -1]]) {
      for (const x of ids) {
        await ev(`(()=>{const T=P3D.V3D.internos().THREE;P3D.V3D.encuadrar(P3D.V3D.cajaDe(P3D.V3D.mallasDe('${x}')), new T.Vector3(${dir}), 0)})()`); await b.sleep(250);
        pnt = await puntoSobre(x); if (pnt) break;
      }
      if (pnt) break;
    }
    if (!pnt) { ok(`Clic real en el ${cod}`, false, 'sin punto visible'); continue; }
    const t1 = Date.now();
    await b.click(pnt[0], pnt[1]); await b.sleep(300); await dibujado();
    const r = JSON.parse(await ev(`JSON.stringify({sel:P3D.S.sel&&P3D.ST.etiqueta(P3D.ST.elemento(P3D.S.sel.id)),v:P3D.PLN.estadoVisor(),hoja:(()=>{const v=P3D.PLN.estadoVisor();return P3D.ST.plano(v.planoId).paginas[v.pagina-1].hoja})()})`));
    ok(`Clic real en una pieza del ${cod} → plano 5184-0002 en ${r.hoja}`, r.sel && r.v.sitio && r.v.renderizado, `${r.sel} · ${r.v.sitio && r.v.sitio.tipo} «${r.v.sitio && r.v.sitio.texto}» · ${Date.now() - t1} ms`);
    void hoja;
  }
  const id24 = await ev(`P3D.S.P.elementos.find(e=>e.codigo==='24C').id`);
  await ev(`P3D.ST.seleccionar(${JSON.stringify(id24)},{origen:'arbol'})`); await b.sleep(400); await dibujado();
  ok('24C desde el árbol → hoja M-0003, globo con línea guía', await ev(`(()=>{const v=P3D.PLN.estadoVisor();return P3D.ST.plano(v.planoId).paginas[v.pagina-1].hoja==='M-0003' && v.sitio.tipo==='llamada' && v.sitio.texto==='24C'})()`));
  await b.shot(path.join(capturas, '10_pasamanos_24C_en_plano.png'));
  const id6d = await ev(`P3D.S.P.elementos.find(e=>e.codigo==='6D').id`);
  await ev(`P3D.ST.seleccionar(${JSON.stringify(id6d)},{origen:'arbol'})`); await b.sleep(600); await dibujado();
  await b.shot(path.join(capturas, '11_pasamanos_tuerca_6D.png'));
  }

  // ------------------------------------------------------------ I. pantalla estrecha
  sec('I. Pantalla estrecha');
  await b.send('Emulation.setDeviceMetricsOverride', { width: 820, height: 1000, deviceScaleFactor: 1, mobile: false }); await b.sleep(1200);
  const est2 = JSON.parse(await ev(`JSON.stringify({v:(()=>{const r=P3D.V3D.lienzo3d().getBoundingClientRect();return [r.left,r.top,r.width,r.height]})(),p:(()=>{const r=document.querySelector('.pp-area').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})(),sx:document.documentElement.scrollWidth})`));
  ok('Modelo arriba y plano debajo, sin desplazamiento horizontal', est2.v[3] > 150 && est2.p[3] > 150 && est2.p[1] >= est2.v[1] + est2.v[3] - 2 && est2.sx <= 820, JSON.stringify(est2));
  await b.shot(path.join(capturas, '12_pantalla_estrecha.png'));
  await b.send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });

  // ------------------------------------------------------------ J. consola
  sec('J. Consola');
  const errs = errores();
  ok('Sin errores ni excepciones en la consola', errs.length === 0, errs.slice(0, 5).join(' | '));
} catch (e) {
  ok('La prueba terminó sin excepciones', false, e.stack || e.message);
} finally {
  await b.close();
}
const bien = res.filter(r => r.c).length;
const txt = ['PLANOS Y MODELOS 3D · RESULTADOS DE LAS PRUEBAS', `Fecha: ${new Date().toISOString()} · ${process.platform} · Node ${process.version} · ${((Date.now() - t0) / 1000).toFixed(0)} s`,
  `Archivo probado: ${html} (abierto como file://, sin servidor)`, `Resultado: ${bien}/${res.length} correctas` + (omitidas.length ? ` · secciones omitidas: ${omitidas.join('; ')}` : ''), ''];
let s0 = '';
for (const r of res) { if (r.s !== s0) { txt.push('', r.s); s0 = r.s; } txt.push(`  ${r.c ? 'OK   ' : 'FALLO'} ${r.n}${r.d ? '\n         ' + r.d : ''}`); }
fs.writeFileSync(path.join(aqui, 'RESULTADOS_PRUEBAS.txt'), txt.join('\r\n') + '\r\n');
console.log(`\n${bien}/${res.length} correctas · ${((Date.now() - t0) / 1000).toFixed(0)} s`);
process.exit(bien === res.length ? 0 : 1);
