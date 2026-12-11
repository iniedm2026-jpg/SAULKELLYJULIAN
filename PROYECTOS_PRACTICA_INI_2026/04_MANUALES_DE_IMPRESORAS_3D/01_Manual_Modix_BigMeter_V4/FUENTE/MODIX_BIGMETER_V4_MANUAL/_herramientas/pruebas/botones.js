// Pulsa cada tipo de botón visible en las vistas principales y comprueba que produce algún efecto
// (cambio del DOM, de ruta, descarga, copia, impresión o lectura en voz alta). Se evalúa con evaluar_en_navegador.mjs.
const RUTAS = ['#/', '#/indice', '#/cap/mant-husillos', '#/cap/seguridad', '#/guias', '#/guia/cargar-t1', '#/diagnostico', '#/diagnostico/no-sale-filamento',
  '#/comandos', '#/comandos/M119', '#/componentes', '#/materiales', '#/defectos', '#/calendario', '#/bitacora', '#/verificar', '#/videos', '#/fotos',
  '#/referencias', '#/herramientas-galeria', '#/checklists', '#/marcadores', '#/historial', '#/acerca', '#/asistente?q=lubricar%20husillos',
  '#/cap/dwc', '#/cap/calibracion', '#/cap/modos-idex', '#/cap/finales'];
const cont = { desc: 0, copia: 0, impr: 0, voz: 0 };
window.print = () => { cont.impr++; };
MDX.download = () => { cont.desc++; };
try { navigator.clipboard.writeText = async () => { cont.copia++; }; } catch (e) { /* */ }
const execOrig = document.execCommand.bind(document); document.execCommand = (c, ...a) => { if (c === 'copy') cont.copia++; return execOrig(c, ...a); };
if (window.speechSynthesis) { window.speechSynthesis.speak = () => { cont.voz++; }; window.speechSynthesis.cancel = () => {}; }
const visible = (b) => { const r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(b).visibility !== 'hidden'; };
const firma = (b) => (b.tagName + '|' + [...b.attributes].filter((a) => /^data-|^id$|^class$/.test(a.name)).map((a) => a.name + (a.name === 'class' || a.name === 'id' ? '=' + a.value : '')).sort().join(',') + '|' + (b.dataset.say ? '' : b.textContent.trim().replace(/\d+/g, '#').slice(0, 24)));
const SEL = '#main button, #main [role="button"], #main summary, #main input[type="checkbox"], #main select';
const cerrar = async () => { document.querySelectorAll('.modal-backdrop, .lightbox, .cmdk').forEach((m) => m.remove()); document.body.classList.remove('modal-open', 'nav-open'); };
const informe = { probados: 0, sinEfecto: [], porRuta: {} };
for (const ruta of RUTAS) {
  location.hash = '#/__vacio__'; await dormir(80); location.hash = ruta; await dormir(450);
  const vistos = new Set(); const lista = [];
  [...document.querySelectorAll(SEL)].forEach((b, i) => { if (!visible(b)) return; const f = firma(b); if (vistos.has(f)) return; vistos.add(f); lista.push({ i, f, txt: (b.getAttribute('aria-label') || b.title || b.textContent || '').trim().slice(0, 40) }); });
  let n = 0;
  for (const item of lista.slice(0, 45)) {
    location.hash = '#/__vacio__'; await dormir(60); location.hash = ruta; await dormir(320);
    const b = [...document.querySelectorAll(SEL)][item.i]; if (!b || firma(b) !== item.f) continue;
    const antes = { h: location.hash, ...cont, tema: document.documentElement.getAttribute('data-theme') };
    let mut = 0; const mo = new MutationObserver((l) => { mut += l.length; }); mo.observe(document.body, { subtree: true, childList: true, attributes: true, characterData: true });
    if (b.tagName === 'SELECT') { b.selectedIndex = (b.selectedIndex + 1) % Math.max(b.options.length, 1); b.dispatchEvent(new Event('change', { bubbles: true })); } else b.click();
    await dormir(220); mo.disconnect();
    const efecto = mut > 0 || location.hash !== antes.h || cont.desc !== antes.desc || cont.copia !== antes.copia || cont.impr !== antes.impr || cont.voz !== antes.voz;
    n++; informe.probados++;
    if (!efecto) informe.sinEfecto.push(ruta + ' → ' + item.txt + ' [' + item.f.slice(0, 80) + ']');
    await cerrar();
  }
  informe.porRuta[ruta] = n;
}
informe.contadores = cont;
return informe;
