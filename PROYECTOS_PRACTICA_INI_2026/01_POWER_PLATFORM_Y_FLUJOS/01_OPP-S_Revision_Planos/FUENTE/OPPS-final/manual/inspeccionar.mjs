// node inspeccionar.mjs Ctrl1 Ctrl2 ... : posición, texto, imágenes y valores de cada control de la app.
import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
for (const n of process.argv.slice(2)) {
  const sel = `[data-control-name="${n}"]`;
  const r = await b.evalApp(`(() => { try { const e = [...document.querySelectorAll(${JSON.stringify(sel)})];
    return e.map(x => { const k = x.getBoundingClientRect();
      return Math.round(k.x) + ',' + Math.round(k.y) + ' ' + Math.round(k.width) + 'x' + Math.round(k.height) +
        ' txt=' + (x.innerText || '').slice(0, 150).split(String.fromCharCode(10)).join(' | ') +
        ' img=' + [...x.querySelectorAll('img')].map(i => (i.src || '').slice(0, 90)).join(',') +
        ' val=' + [...x.querySelectorAll('textarea,input')].map(i => i.type + ':' + (i.value || '').slice(0, 90)).join(','); }).join(' ## '); } catch (err) { return 'ERR ' + err.message; } })()`);
  console.log(n + ': ' + r);
}
b.cerrar();
