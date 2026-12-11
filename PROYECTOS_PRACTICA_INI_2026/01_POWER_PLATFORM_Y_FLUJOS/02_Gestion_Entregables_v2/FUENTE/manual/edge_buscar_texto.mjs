import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const t = process.argv[2];
console.log(await b.evalApp(`(() => { try { return [...document.querySelectorAll('div,span,li,input')].filter(x => ((x.innerText || x.value || '') + '').includes(${JSON.stringify(t)}) && x.querySelectorAll('div,span,li').length < 3).slice(0, 12).map(x => { const k = x.getBoundingClientRect(); return x.tagName + ' [' + (x.getAttribute('role') || '') + '] ' + Math.round(k.x) + ',' + Math.round(k.y) + ' ' + Math.round(k.width) + 'x' + Math.round(k.height) + ' "' + ((x.innerText || x.value) + '').trim().slice(0, 60) + '"'; }).join('\n'); } catch (e) { return 'ERR ' + e.message; } })()`));
b.cerrar();
