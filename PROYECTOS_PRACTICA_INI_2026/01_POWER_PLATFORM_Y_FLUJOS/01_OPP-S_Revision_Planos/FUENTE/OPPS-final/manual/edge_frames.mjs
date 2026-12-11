import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const r = await b.send("Runtime.evaluate", { returnByValue: true, expression: `[...document.querySelectorAll('iframe')].map(f => { const k = f.getBoundingClientRect(); let n; try { n = f.contentDocument.querySelectorAll('[data-control-name]').length } catch (e) { n = 'x' } return (f.src||f.name||'').slice(0,80) + ' | ' + Math.round(k.width) + 'x' + Math.round(k.height) + ' | ' + n; })` });
console.log(JSON.stringify(r.result.value, null, 1));
const t = await b.send("Runtime.evaluate", { returnByValue: true, expression: `[...document.querySelectorAll('[data-control-name], [data-control-id], [class*=appmagic]')].length + ' / ' + [...document.querySelectorAll('*')].filter(e => e.innerText === 'Crear nuevo proyecto').map(e => e.tagName + '.' + e.className.toString().slice(0,60) + ' ' + [...e.attributes].map(a => a.name).join(',')).slice(0,3).join(' || ')` });
console.log(t.result.value);
b.cerrar();
