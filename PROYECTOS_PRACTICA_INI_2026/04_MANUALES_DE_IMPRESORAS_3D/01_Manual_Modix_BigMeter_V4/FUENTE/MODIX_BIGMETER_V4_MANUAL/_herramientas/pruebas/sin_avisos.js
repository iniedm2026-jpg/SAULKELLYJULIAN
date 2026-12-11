// Comprueba que la portada y el pie no muestren los avisos retirados (versión 1.0, diciembre de 2026)
// y que la sección Referencias conserve sus atribuciones.
const RETIRADOS = ['Documento de trabajo interno', 'funciona sin conexión', 'Material de consulta interna.', 'No es una publicación aprobada oficialmente',
  'Herramienta educativa: no se conecta', 'usados con fines internos de capacitación; consulte la ficha'];
const PIE = 'Manual interactivo Modix BIG-Meter V4 · División de Ingeniería · v' + MDX.version;
const res = {};
const vistas = ['#/', '#/cap/intro', '#/guias', '#/comandos', '#/descargas', '#/referencias', '#/acerca'];
for (const r of vistas) {
  location.hash = r; await dormir(300);
  const pie = document.querySelector('#main footer.footer');
  const malos = RETIRADOS.filter(t => (pie ? pie.innerText : '').includes(t) || document.querySelector('.side-foot').innerText.includes(t));
  if (r === '#/') malos.push(...RETIRADOS.slice(0, 2).filter(t => document.getElementById('main').innerText.includes(t)));
  res[r] = !pie ? 'SIN PIE' : (pie.innerText.trim() !== PIE ? 'PIE: ' + pie.innerText.trim() : (malos.length ? 'AVISO: ' + malos.join(' | ') : 'OK'));
}
location.hash = '#/'; await dormir(300);
const m = document.getElementById('main');
res.portada_sin_hero_note = m.querySelector('.hero-note') ? 'FALLA' : 'OK';
res.portada_sin_recuadro_final = m.querySelector('.notice-int') ? 'FALLA' : 'OK';
res.portada_imagen = (m.querySelector('.hero-img img') || {}).naturalWidth > 0 ? 'OK' : 'FALLA';
res.menu_lateral = document.querySelector('.side-foot').innerText.trim();
location.hash = '#/referencias'; await dormir(300);
res.referencias_atribuciones = /Modix/.test(document.getElementById('main').innerText) && document.querySelectorAll('#main a[href^="http"]').length > 50 ? 'OK' : 'FALLA';
location.hash = '#/'; await dormir(300);
return res;
