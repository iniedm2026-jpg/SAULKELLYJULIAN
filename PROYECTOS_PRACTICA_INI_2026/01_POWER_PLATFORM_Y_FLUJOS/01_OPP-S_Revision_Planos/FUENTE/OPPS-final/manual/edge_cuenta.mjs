import { conectarEdge } from "./cdp.mjs";
const b = await conectarEdge();
const r = await b.evalPag(`(() => { const e = [...document.querySelectorAll('div,small,span')].filter(x => /^caejaen@pancanal\.com$/i.test((x.innerText||'').trim())).pop(); if (!e) return null; const k = e.getBoundingClientRect(); return {x:k.x+k.width/2, y:k.y+k.height/2}; })()`);
console.log("cuenta:", JSON.stringify(r));
if (r) await b.clicXY(r.x, r.y);
await new Promise(s => setTimeout(s, 15000));
console.log("url:", (await b.evalPag("location.href")).slice(0, 100));
await b.captura("capturas/_estado_edge.png");
b.cerrar();
