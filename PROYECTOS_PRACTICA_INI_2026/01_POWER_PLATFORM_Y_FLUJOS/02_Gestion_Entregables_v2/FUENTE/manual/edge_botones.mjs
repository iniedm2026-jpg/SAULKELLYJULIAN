import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const o = await b.offsetApp();
console.log("offset:", JSON.stringify(o));
console.log(await b.evalApp(`[...document.querySelectorAll('button')].filter(x => { const k = x.getBoundingClientRect(); return k.width > 0 && k.y < 90; }).map(x => { const k = x.getBoundingClientRect(); return Math.round(k.x) + ',' + Math.round(k.y) + ' ' + (x.getAttribute('aria-label') || x.title || x.innerText).slice(0, 40); }).join(' | ')`));
b.cerrar();
