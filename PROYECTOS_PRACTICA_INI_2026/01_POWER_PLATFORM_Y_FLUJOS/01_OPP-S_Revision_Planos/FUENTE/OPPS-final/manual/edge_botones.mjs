import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
await b.clicXY(1839, 96);
await new Promise(s => setTimeout(s, 1500));
const r = await b.send("Runtime.evaluate", { returnByValue: true, expression: `[...document.querySelectorAll('[aria-label],[title]')].filter(x => { const r = x.getBoundingClientRect(); return r.y < 90 && r.y > 50 && r.x > 1500 && r.width > 0 && r.width < 200; }).map(x => { const r = x.getBoundingClientRect(); return x.tagName + ' ' + Math.round(r.x + r.width/2) + ',' + Math.round(r.y + r.height/2) + ' ' + (x.getAttribute('aria-label')||x.title||'').trim().slice(0,60); })` });
console.log(JSON.stringify(r.result.value || r, null, 1));
b.cerrar();
